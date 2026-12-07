"""Carga tipada dos cinco produtos e entrada do ETL integral."""

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq

from fpip.config import Config
from fpip.core import (
    Artifact,
    RunContext,
    RunManifest,
    RunOutcome,
    Task,
    TransformedProducts,
)
from fpip.errors import IntegrityError, PersistenceError, SchemaError
from fpip.events import EventLog
from fpip.extract.result import artifact_path, file_hash
from fpip.extract.task import ExtractTask
from fpip.extract.transport import make_transport
from fpip.load import current
from fpip.load.publish import promote
from fpip.load.schemas import write_csv, write_history
from fpip.pipeline import Pipeline
from fpip.transform.analytics import PRODUCTS, AnalyticalResult, AnalyticalTransformTask
from fpip.transform.integration import CD008, _matches_schema
from fpip.transform.reconcile import QUALITY_KEYS


@dataclass(frozen=True, slots=True, kw_only=True)
class PublishedResult(RunManifest):
    """Manifesto da versão que passou pela promoção local."""

    directory: Path
    counts: dict[str, int]


def _json(path: Path, payload: dict) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(
            payload, stream, ensure_ascii=False, separators=(",", ":"), allow_nan=False
        )
        stream.write("\n")
    if json.loads(path.read_text(encoding="utf-8")) != payload:
        raise IntegrityError("JSON reimportado difere do contrato gravado.")


def _entry(root: Path, path: Path, family: str, schema: str, rows: int) -> dict:
    return {
        "path": path.relative_to(root).as_posix(),
        "product": family,
        "schema": schema,
        "rows": rows,
        "bytes": path.stat().st_size,
        "sha256": file_hash(path),
    }


def _validated(directory, artifacts):
    result = {}
    for item in artifacts:
        name = item.path.as_posix()
        path = artifact_path(directory, name)
        if name in result or file_hash(path) != item.sha256:
            raise IntegrityError("Artefato transformado duplicado ou divergente.")
        result[name] = (path, item.schema)
    return result


def _quality(
    context: RunContext,
    source: Path,
    run: str,
    counts: dict,
    entries: list,
    start: float,
):
    with pq.ParquetFile(source) as data:
        if not _matches_schema(data.schema_arrow, PRODUCTS["DP-05"][1]):
            raise IntegrityError("Schema intermediário da qualidade incompatível.")
        rows = data.read().to_pylist()
    if len(rows) != counts["DP-05"] or any(row["execucao"] != run for row in rows):
        raise IntegrityError("Métricas intermediárias de outra execução ou contagem.")
    metrics = [
        {
            key: format(value, "f") if isinstance(value, Decimal) else value
            for key, value in row.items()
        }
        for row in rows
    ]
    for entry in entries:
        metrics.append(
            {
                "execucao": run,
                "tarefa": "load",
                "recorte": "arquivo",
                "uso": entry["path"],
                "metrica": "integridade",
                "hash_verificado": True,
                "numerador": entry["rows"],
            }
        )
    final_count = len(metrics) + len(counts)
    for family in counts:
        metrics.append(
            {
                "execucao": run,
                "tarefa": "load",
                "recorte": "produto",
                "uso": family,
                "metrica": "linhas_validadas",
                "numerador": final_count if family == "DP-05" else counts[family],
            }
        )
    metrics.sort(key=lambda row: tuple(row.get(name) or "" for name in QUALITY_KEYS))
    keys = {tuple(row.get(name) for name in QUALITY_KEYS) for row in metrics}
    if len(keys) != len(metrics):
        raise IntegrityError("Chave de qualidade publicada mais de uma vez.")
    events = [
        {
            "execucao": run,
            "tarefa": event["task"],
            "instante": event["timestamp"],
            "sequencia": event["sequence"],
            "estado_execucao": event["status"],
            "duracao_s": str(event["duration_s"])
            if event["duration_s"] is not None
            else None,
            "numerador": event["records"],
        }
        for event in context.events.records
    ]
    if events:
        events.append(
            {
                **events[-1],
                "tarefa": "load",
                "instante": datetime.now(UTC).isoformat(),
                "sequencia": events[-1]["sequencia"] + 1,
                "estado_execucao": "prepared",
                "duracao_s": str(context.clock() - start),
                "numerador": counts["DP-01"],
            }
        )
    return {
        "schema": "CD-013/v1",
        "execucao": run,
        "metricas": metrics,
        "tarefas": events,
    }


class LoadTask(Task[TransformedProducts, PublishedResult]):
    """Materializa a versão a partir do resultado tipado da própria tentativa."""

    def __init__(self, root: Path):
        """Captura a versão-base antes do processamento."""
        self.root = root
        self.baseline = current(root)

    def execute(
        self, context: RunContext, value: TransformedProducts
    ) -> PublishedResult:
        """Reabre, confere e promove o conjunto completo."""
        if not isinstance(value, AnalyticalResult) or value.run_id != context.run_id:
            raise SchemaError("Carga exige o resultado analítico da própria tentativa.")
        if context.config.output_dir != self.root:
            raise SchemaError("Destino da carga mudou durante a tentativa.")
        try:
            self.root.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=self.root, prefix=".load-") as temporary:
                staging = Path(temporary) / "complete"
                staging.mkdir()
                return self._load(context, value, staging)
        except (OSError, pa.ArrowException, ValueError, ArithmeticError) as error:
            raise PersistenceError(
                "Falha ao preparar ou promover a versão local."
            ) from error

    def _load(self, context, value, staging):
        start = context.clock()
        run = str(context.run_id)
        sources = _validated(value.directory, value.artifacts)
        metadata = json.loads(sources["analytics.json"][0].read_text(encoding="utf-8"))
        if metadata["run_id"] != run or metadata["products"] != value.counts:
            raise IntegrityError(
                "Manifesto analítico não corresponde ao resultado tipado."
            )
        history = value.history
        available = _validated(history.directory, history.artifacts)
        if metadata["integration_run_id"] != str(history.run_id) or metadata[
            "integration_manifest_sha256"
        ] != file_hash(available["integration.json"][0]):
            raise IntegrityError("Histórico não corresponde à transformação.")
        entries = []
        counts = value.counts.copy()
        prices = staging / "prices"
        prices.mkdir()
        published, integrated = 0, 0
        for name, (source, schema) in sorted(available.items()):
            if schema != CD008:
                continue
            target = prices / name.removeprefix("integrated-")
            rows, received = write_history(source, target, run)
            entries.append(_entry(staging, target, "DP-01", "CD-008/v1", rows))
            published += rows
            integrated += received
        if integrated != counts["DP-01"] or integrated != value.records:
            raise IntegrityError("Cardinalidade do histórico integrado divergente.")
        counts["DP-01"] = published
        for family in ("DP-02", "DP-03", "DP-04"):
            name, schema = PRODUCTS[family]
            target = staging / Path(name).with_suffix(".csv")
            rows = write_csv(sources[name][0], target, family, run)
            if rows != counts[family]:
                raise IntegrityError("Cardinalidade CSV divergente.")
            entries.append(
                _entry(
                    staging,
                    target,
                    family,
                    schema.metadata[b"fpip.contract"].decode(),
                    rows,
                )
            )
        quality = _quality(
            context, sources["quality.parquet"][0], run, counts, entries, start
        )
        counts["DP-05"] = len(quality["metricas"])
        target = staging / "quality.json"
        _json(target, quality)
        entries.append(_entry(staging, target, "DP-05", "CD-013/v1", counts["DP-05"]))
        manifest = staging / "manifest.json"
        extraction = history.normalization.extraction
        contract = {
            "schema": "fpip-manifest/v1",
            "run_id": run,
            "package_version": context.package_version,
            "base_run_id": self.baseline["run_id"] if self.baseline else None,
            "period": [
                context.config.start_month.isoformat()[:7],
                context.config.end_month.isoformat()[:7],
            ],
            "mode": context.config.mode.value,
            "source_manifest_sha256": file_hash(context.config.manifest),
            "snapshots": [
                {
                    "source": item.source.value,
                    "sha256": item.snapshot,
                    "bytes": item.original_bytes,
                    "rows": item.records,
                }
                for item in extraction.files
            ],
            "transformation_sha256": file_hash(sources["analytics.json"][0]),
            "products": counts,
            "upstream": metadata["upstream"],
            "integrated_origins": integrated,
            "history_linked_copies": integrated - published,
            "files": entries,
        }
        _json(manifest, contract)
        artifacts = tuple(
            Artifact(Path(e["path"]), e["sha256"], e["schema"]) for e in entries
        )
        digest = file_hash(manifest)
        pointer = {
            "run_id": run,
            "manifest": f"versions/{run}/manifest.json",
            "sha256": digest,
        }
        destination = promote(self.root, staging, pointer, self.baseline)
        return PublishedResult(
            context.run_id,
            published,
            (*artifacts, Artifact(Path("manifest.json"), digest, "fpip-manifest/v1")),
            directory=destination,
            counts=counts,
        )


def run_pipeline(config: Config) -> RunOutcome:
    """Executa os snapshots configurados, isolando os intermediários por tentativa."""
    context = RunContext(config, EventLog(config.log_dir, config.log_level))
    pipeline = Pipeline(
        ExtractTask(make_transport(config.mode, config)),
        AnalyticalTransformTask(),
        LoadTask(config.output_dir),
    )
    return pipeline.run(
        context, interim=config.output_dir / ".attempts" / str(context.run_id)
    )
