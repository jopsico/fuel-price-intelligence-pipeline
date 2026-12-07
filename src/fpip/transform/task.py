"""Validação e normalização do conjunto extraído, sem junções."""

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar

import pyarrow as pa
import pyarrow.parquet as pq

from fpip.config import Config
from fpip.core import Artifact, RunContext, Stage, Task, TransformedProducts
from fpip.errors import IntegrityError, PersistenceError, SchemaError, ValidationIssue
from fpip.events import EventLog
from fpip.extract.result import file_hash, verify_artifacts
from fpip.extract.task import ANP_SCHEMA, ORIGIN, ExtractionResult
from fpip.pipeline import execute_task
from fpip.quality.duplicates import PartitionIndex
from fpip.quality.eligibility import USES, Disposition, Origin, eligibility
from fpip.quality.iqr import limits
from fpip.transform.normalize import normalize_row, raw_fields
from fpip.transform.partition import distribute

CD005 = "CD-005/v1"
CD009 = "CD-009/v1"
KEY_TYPE = pa.struct(
    [
        ("cnpj", pa.string()),
        ("produto", pa.string()),
        ("dia", pa.date32()),
        ("unidade", pa.string()),
    ]
)
USE_TYPE = pa.struct([("estado", pa.string()), ("motivos", pa.list_(pa.string()))])


def normalized_schema(scale: int) -> pa.Schema:
    """Aplica os tipos físicos de CD-005 à escala da extração."""
    return pa.schema(
        [field for field in ANP_SCHEMA if field.name != "Valor de Compra"]
        + [
            pa.field("cnpj", pa.string()),
            pa.field("cnpj_estado", pa.string(), nullable=False),
            pa.field("cep", pa.string()),
            pa.field("cep_estado", pa.string(), nullable=False),
            pa.field("produto", pa.string()),
            pa.field("unidade", pa.string()),
            pa.field("dia", pa.date32()),
            pa.field("mes", pa.string()),
            pa.field("venda", pa.decimal128(34, scale)),
            pa.field("bandeira", pa.string()),
            pa.field("municipio_busca", pa.string()),
            pa.field("uf_busca", pa.string()),
            pa.field("chave_negocio", KEY_TYPE),
            pa.field("representante", ORIGIN),
            pa.field("disposicao", pa.string(), nullable=False),
            pa.field("contribuinte_preco", pa.bool_(), nullable=False),
            pa.field("atributos_divergentes", pa.list_(pa.string()), nullable=False),
            pa.field("motivos", pa.list_(pa.string()), nullable=False),
            pa.field(
                "elegibilidades",
                pa.struct([(use, USE_TYPE) for use in USES]),
                nullable=False,
            ),
            pa.field("sinal_iqr", pa.bool_()),
        ],
        metadata={b"fpip.contract": CD005.encode()},
    )


@dataclass(slots=True)
class Metrics:
    """Contagens por finalidade, diagnósticos e reconciliação."""

    counts: Counter
    diagnostics: Counter
    dispositions: Counter
    products: Counter
    units: Counter
    purposes: dict[str, Counter]
    partitions: dict[str, dict]
    quality_rules: ClassVar[dict[str, str]] = {
        "SEM_CONTEUDO": "RB-001",
        "LARGURA_INVALIDA": "RF-003",
        "CNPJ_": "RB-006",
        "CEP_": "RB-006",
        "DATA_": "RB-002",
        "VENDA_": "RB-010",
        "PRODUTO_": "RB-009",
        "UNIDADE_": "RB-009",
        "UF_": "RB-002",
        "MUNICIPIO_": "RB-002",
        "BANDEIRA_AUSENTE": "RB-019",
        "COMPRA_PREENCHIDA": "RB-003",
        "DUPLICATA_EXATA": "RB-004",
        "REPETICAO_NORMALIZADA": "RB-004",
        "CONFLITO_PRECO": "RB-004",
        "DIVERGENCIA_DESCRITIVA": "RB-004",
        "IQR": "RB-010",
    }


@dataclass(frozen=True, slots=True, kw_only=True)
class NormalizationResult(TransformedProducts):
    """Intermediários CD-005/CD-009 e referências para futuras integrações."""

    directory: Path
    extraction: ExtractionResult
    rejected: int


def _origin(row: dict) -> Origin:
    return Origin(row["snapshot"], row["ordinal"], row["membro"])


def _histogram_key(fields) -> tuple[str, str] | None:
    if (
        fields.price is not None
        and fields.day
        and fields.product
        and fields.unit
        and not any(
            reason.startswith(("PRODUTO_", "UNIDADE_")) for reason in fields.issues
        )
    ):
        return fields.product, fields.unit
    return None


def _rows(source: pq.ParquetFile, batch_size: int):
    for batch in source.iter_batches(batch_size=batch_size):
        yield batch.to_pylist()


def _partition(
    path: Path,
    name: str,
    destination: Path,
    schema: pa.Schema,
    config: Config,
    batch_size: int,
    metrics: Metrics,
) -> None:
    histogram: dict[tuple[str, str], Counter[Decimal]] = defaultdict(Counter)
    index = PartitionIndex()
    with pq.ParquetFile(path) as source:
        for batch in _rows(source, batch_size):
            for row in batch:
                raw = raw_fields(row)
                fields = normalize_row(raw, config.start_month, config.end_month)
                index.add(_origin(row), raw, fields)
                key = _histogram_key(fields)
                if key is not None:
                    histogram[key][fields.price] += 1

        decisions = index.decisions()
        partition = Counter(
            chaves_distintas=len(index.by_key),
            grupos_chave_com_representantes_repetidos=len(index.groups),
        )
        del index
        fences = {key: limits(hist) for key, hist in histogram.items()}
        with pq.ParquetWriter(destination, schema) as writer:
            for batch in _rows(source, batch_size):
                for row in batch:
                    _normalize_record(
                        row, config, decisions, fences, metrics, partition
                    )
                writer.write_table(pa.Table.from_pylist(batch, schema=schema))
    metrics.partitions[name] = dict(partition)
    metrics.counts.update(partition)


def _normalize_record(
    row, config, decisions, fences, metrics: Metrics, partition: Counter
) -> None:
    raw = raw_fields(row)
    fields = normalize_row(raw, config.start_month, config.end_month)
    origin = _origin(row)
    choice = decisions.get(origin, Disposition())
    statuses = eligibility(fields, choice)
    reasons = (*fields.issues, *choice.diagnoses)
    key = _histogram_key(fields)
    flagged = None
    if key is not None:
        minimum, maximum = fences[key]
        flagged = fields.price < minimum or fields.price > maximum
        if flagged:
            reasons += ("IQR",)
    metrics.diagnostics.update(reasons)
    metrics.dispositions[choice.status] += 1
    for purpose, state in statuses.items():
        metrics.purposes[purpose][state["estado"]] += 1
    if fields.product:
        metrics.products[fields.product] += 1
    if fields.unit:
        metrics.units[fields.unit] += 1
    partition["normalizados"] += 1
    partition["chaves_completas"] += fields.key is not None
    partition["sinais_iqr"] += flagged is True
    partition["contribuintes_preco"] += statuses["preco"]["estado"] == "ELEGIVEL"
    # Divergência descritiva mantém a origem. A âncora representa somente a medida comum.
    representative = choice.representative
    if representative is None and choice.contributes:
        representative = origin
    row.pop("Valor de Compra")
    row.update(
        cnpj=fields.cnpj,
        cnpj_estado=fields.cnpj_status,
        cep=fields.cep,
        cep_estado=fields.cep_status,
        produto=fields.product,
        unidade=fields.unit,
        dia=fields.day,
        mes=fields.day.isoformat()[:7] if fields.day else None,
        venda=fields.price,
        bandeira=fields.brand,
        municipio_busca=fields.municipality,
        uf_busca=fields.uf,
        chave_negocio=dict(
            zip(
                ("cnpj", "produto", "dia", "unidade"),
                fields.key,
                strict=True,
            )
        )
        if fields.key
        else None,
        representante=representative.record() if representative else None,
        disposicao=choice.status,
        contribuinte_preco=statuses["preco"]["estado"] == "ELEGIVEL",
        atributos_divergentes=list(choice.disputed),
        motivos=list(reasons),
        elegibilidades=statuses,
        sinal_iqr=flagged,
    )


def _artifacts(paths: list[tuple[Path, str]]) -> tuple[Artifact, ...]:
    return tuple(
        Artifact(Path(path.name), file_hash(path), contract) for path, contract in paths
    )


class NormalizeTask(Task[ExtractionResult, NormalizationResult]):
    """Verifica a extração, materializa os contratos e promove a tentativa completa."""

    def __init__(self, *, batch_size: int = 50_000) -> None:
        """Configura o tamanho do lote de leitura."""
        if type(batch_size) is not int or batch_size <= 0:
            raise ValueError("Tamanho de lote deve ser inteiro positivo.")
        self.batch_size = batch_size

    def execute(
        self, context: RunContext, value: ExtractionResult
    ) -> NormalizationResult:
        """Publica a saída intermediária somente após a reconciliação."""
        paths = verify_artifacts(value)
        destination = context.config.output_dir / f"normalization-{context.run_id}"
        if destination.exists():
            raise PersistenceError("Diretório da normalização já existe.")
        try:
            context.config.output_dir.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(
                dir=context.config.output_dir, prefix=".normalize-"
            ) as temp:
                scratch = Path(temp)
                output = scratch / "complete"
                output.mkdir()
                result = self._materialize(
                    context, value, paths, scratch, output, destination
                )
                verify_artifacts(value)
                output.rename(destination)
                return result
        except (OSError, pa.ArrowException, ArithmeticError) as error:
            raise PersistenceError(
                "Falha ao materializar ou converter artefatos CD-005/CD-009."
            ) from error
        except (ValueError, KeyError, TypeError, StopIteration) as error:
            raise SchemaError(
                "Artefato intermediário incompatível com a normalização."
            ) from error

    def _materialize(
        self,
        context: RunContext,
        extraction: ExtractionResult,
        paths: dict[str, Path],
        scratch: Path,
        output: Path,
        destination: Path,
    ) -> NormalizationResult:
        rejected_path = output / "rejected.parquet"
        ingest = distribute(
            extraction,
            paths,
            scratch,
            rejected_path,
            str(context.run_id),
            self.batch_size,
        )
        metrics = Metrics(
            Counter(),
            Counter(),
            Counter(),
            Counter(),
            Counter(),
            {use: Counter() for use in USES},
            {},
        )
        schema = normalized_schema(ingest.decimal_scale)
        items = [(rejected_path, CD009)]
        for name, path in sorted(ingest.paths.items()):
            target = output / f"observations-{name}.parquet"
            _partition(
                path, name, target, schema, context.config, self.batch_size, metrics
            )
            items.append((target, CD005))
        structural = Counter()
        for counts in ingest.by_snapshot.values():
            structural.update(counts)
        rejected = structural["sem_conteudo"] + structural["largura_invalida"]
        count = metrics.counts["normalizados"]
        if (
            structural["estruturais"] != structural["sem_conteudo"] + count
            or extraction.records
            != structural["estruturais"] + sum(ingest.references.values())
            or sum(metrics.dispositions.values()) != count
            or any(
                sum(states.values()) != count for states in metrics.purposes.values()
            )
        ):
            raise IntegrityError("Contagens da normalização não reconciliam.")
        metrics.diagnostics.update(
            {
                "SEM_CONTEUDO": structural["sem_conteudo"],
                "LARGURA_INVALIDA": structural["largura_invalida"],
            }
        )
        manifest = output / "normalization.json"
        artifacts = _artifacts(items)
        manifest.write_text(
            json.dumps(
                {
                    "run_id": str(context.run_id),
                    "extraction_run_id": str(extraction.run_id),
                    "extraction_directory": extraction.directory.name,
                    "extraction_manifest_sha256": file_hash(paths["extraction.json"]),
                    "references": [
                        {
                            "source": item.source,
                            "artifact": item.artifact,
                            "snapshot": item.snapshot,
                            "records": item.records,
                        }
                        for item in extraction.files
                        if item.source != "ANP"
                    ],
                    "nominal_scale": ingest.decimal_scale,
                    "records_extracted": extraction.records,
                    "rejected": rejected,
                    "structural": dict(structural),
                    "by_snapshot": ingest.by_snapshot,
                    "normalized": metrics.counts,
                    "partitions": metrics.partitions,
                    "products": metrics.products,
                    "units": metrics.units,
                    "dispositions": metrics.dispositions,
                    "diagnostics": metrics.diagnostics,
                    "diagnostic_rules": metrics.quality_rules,
                    "eligibility": metrics.purposes,
                    "artifacts": [
                        {
                            "path": artifact.path.as_posix(),
                            "schema": artifact.schema,
                            "sha256": artifact.sha256,
                        }
                        for artifact in artifacts
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        issues = rejected + sum(
            n
            for reason, n in metrics.diagnostics.items()
            if reason not in ("IQR", "SEM_CONTEUDO", "LARGURA_INVALIDA")
        )
        return NormalizationResult(
            context.run_id,
            count,
            (*artifacts, *_artifacts([(manifest, "normalization-manifest/v1")])),
            (ValidationIssue.INVALID_RECORD,) * issues,
            directory=destination,
            extraction=extraction,
            rejected=rejected,
        )


def run_normalization(
    config: Config, extraction: ExtractionResult
) -> NormalizationResult:
    """Executa somente F06.2 com trilha operacional e entrada tipada."""
    from fpip.errors import ConfigError

    if any(
        path.is_relative_to(extraction.directory)
        for path in (config.output_dir, config.log_dir)
    ):
        raise ConfigError("Saída e logs devem ficar fora dos artefatos de extração.")
    context = RunContext(config, EventLog(config.log_dir, config.log_level))
    with context.events:
        return execute_task(
            context, Stage.TRANSFORM, NormalizeTask(), extraction, NormalizationResult
        )
