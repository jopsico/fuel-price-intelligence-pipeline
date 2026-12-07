"""Composição da transformação até o histórico integrado intermediário."""

import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq

from fpip.config import Config
from fpip.core import (
    Artifact,
    ExtractedBatchSet,
    RunContext,
    Stage,
    Task,
    TransformedProducts,
)
from fpip.errors import (
    ConfigError,
    IntegrityError,
    PersistenceError,
    SchemaError,
    ValidationIssue,
)
from fpip.events import EventLog
from fpip.extract.manifest import Source
from fpip.extract.result import file_hash
from fpip.extract.task import ORIGIN, ExtractionResult
from fpip.pipeline import execute_task
from fpip.quality.eligibility import Origin
from fpip.transform.geography import Geography, GeoMatch
from fpip.transform.inflation import BASE, Inflation, real_price
from fpip.transform.normalize import partition_for
from fpip.transform.partition import REJECTED_SCHEMA
from fpip.transform.result import verify_normalization
from fpip.transform.task import NormalizationResult, NormalizeTask, normalized_schema

CD006 = "CD-006/v1"
CD007 = "CD-007/v1"
CD008 = "CD-008-interim/v1"
GEO_FIELDS = (
    ("snapshot_ibge", pa.string()),
    ("data_cadastro", pa.date32()),
    ("cod_municipio", pa.string()),
    ("nome_ibge", pa.string()),
    ("uf_id", pa.string()),
    ("uf", pa.string()),
    ("uf_nome", pa.string()),
    ("regiao_id", pa.string()),
    ("regiao", pa.string()),
    ("regiao_nome", pa.string()),
    ("ramo", pa.string()),
)
GEO_SCHEMA = pa.schema(
    [
        *GEO_FIELDS,
        ("municipio_busca", pa.string()),
        ("uf_busca", pa.string()),
        ("motivos", pa.list_(pa.string())),
        ("origens_referencia", pa.list_(ORIGIN)),
    ],
    metadata={b"fpip.contract": CD006.encode()},
)


def economic_schema(scale: int) -> pa.Schema:
    """Schema da referência mensal com taxa, fator e diagnóstico separados."""
    return pa.schema(
        [
            ("snapshot_bcb", pa.string()),
            ("serie", pa.string()),
            ("mes", pa.string()),
            ("taxa", pa.decimal128(34, scale)),
            ("taxa_original", pa.string()),
            ("base", pa.string()),
            ("fator", pa.decimal128(34, 15)),
            ("estado_tempo", pa.string()),
            ("motivos", pa.list_(pa.string())),
            ("origens_referencia", pa.list_(ORIGIN)),
        ],
        metadata={b"fpip.contract": CD007.encode()},
    )


def integrated_schema(nominal_scale: int, rate_scale: int) -> pa.Schema:
    """Mantém o grão da origem na junção à esquerda antes da carga definitiva."""
    return pa.schema(
        [
            *normalized_schema(nominal_scale),
            *GEO_FIELDS,
            ("origens_grupo", pa.list_(ORIGIN)),
            ("snapshot_bcb", pa.string()),
            ("estado_geo", pa.string()),
            ("metodo_geo", pa.string()),
            ("estado_tempo", pa.string()),
            ("taxa", pa.decimal128(34, rate_scale)),
            ("base", pa.string()),
            ("fator", pa.decimal128(34, 15)),
            ("venda_real", pa.decimal128(34, 8)),
            ("municipio_original", pa.string()),
            ("uf_original", pa.string()),
            ("produto_original", pa.string()),
            ("unidade_original", pa.string()),
        ],
        metadata={b"fpip.contract": CD008.encode()},
    )


@dataclass(frozen=True, slots=True, kw_only=True)
class IntegrationResult(TransformedProducts):
    """Histórico de cada origem e referências para o próximo incremento."""

    directory: Path
    normalization: NormalizationResult


@dataclass(slots=True)
class IntegrationMetrics:
    """Contagens de diagnóstico e reconciliação das duas junções."""

    geographic: Counter = field(default_factory=Counter)
    methods: Counter = field(default_factory=Counter)
    temporal: Counter = field(default_factory=Counter)
    eligibility: dict[str, Counter] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    territorial: Counter = field(default_factory=Counter)
    municipalities: dict[str, set] = field(default_factory=lambda: defaultdict(set))
    keys: set = field(default_factory=set)
    records: int = 0
    before_alias: int = 0
    real_prices: int = 0


def _reference(
    extraction: ExtractionResult, paths: dict[str, Path], source: Source
) -> tuple[str, list[dict]]:
    items = [item for item in extraction.files if item.source == source]
    if len(items) != 1:
        raise IntegrityError("Esperado um snapshot por referência.")
    item = items[0]
    data = json.loads(paths[item.artifact].read_text(encoding="utf-8"))
    if not isinstance(data, list) or len(data) != item.records:
        raise IntegrityError("Contagem da referência difere da extração.")
    for ordinal, row in enumerate(data, 1):
        origin = {"snapshot": item.snapshot, "membro": None, "ordinal": ordinal}
        if (
            row["origem"] != origin
            or any(row[key] != value for key, value in origin.items())
            or row["execucao"] != str(extraction.run_id)
            or row["fonte"] != source
        ):
            raise IntegrityError("Proveniência da referência divergente.")
    return item.snapshot, data


def _write(path: Path, rows: list[dict], schema: pa.Schema) -> None:
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), path)


def _identity(row: dict) -> Origin:
    return Origin(row["snapshot"], row["ordinal"], row["membro"])


def _group_origins(paths: list[Path], dispositions: dict) -> dict[Origin, list[dict]]:
    if not any(
        count for kind, count in dispositions.items() if kind != "REPRESENTANTE"
    ):
        return {}
    parents: dict[Origin, Origin] = {}
    conflicts = {}

    def root(origin: Origin) -> Origin:
        parents.setdefault(origin, origin)
        while origin != parents[origin]:
            parents[origin] = parents[parents[origin]]
            origin = parents[origin]
        return origin

    for path in paths:
        with pq.ParquetFile(path) as source:
            for batch in source.iter_batches(
                columns=["origem", "representante", "chave_negocio", "disposicao"]
            ):
                for row in batch.to_pylist():
                    if row["disposicao"] == "REPRESENTANTE":
                        continue
                    origin = _identity(row["origem"])
                    if row["representante"] is not None:
                        anchor = _identity(row["representante"])
                    elif row["disposicao"] == "CONFLITO_PRECO" and row["chave_negocio"]:
                        key = tuple(row["chave_negocio"].values())
                        anchor = conflicts.setdefault(key, origin)
                    else:
                        continue
                    parents[root(origin)] = root(anchor)

    groups = defaultdict(list)
    for origin in sorted(parents):
        groups[root(origin)].append(origin.record())
    return {origin: groups[root(origin)] for origin in parents}


def _enrich(
    row: dict,
    geography: Geography,
    inflation: Inflation,
    groups: dict,
    metrics: IntegrationMetrics,
) -> None:
    name, uf = row["Municipio"], row["Estado - Sigla"]
    metrics.keys.add((name, uf))
    states = row["elegibilidades"]
    if states["geografia"]["estado"] == "INELEGIVEL":
        geographic, key = GeoMatch("INCOMPLETO"), None
    else:
        geographic, key = geography.resolve(name, uf)
    metrics.geographic[geographic.status] += 1
    if geographic.method:
        metrics.methods[geographic.method] += 1
        metrics.before_alias += geographic.method != "ALIAS_DOCUMENTAL"
    dimension = geography.rows[key] if key is not None else {}
    for field_name, _ in GEO_FIELDS:
        row[field_name] = dimension.get(field_name)
    if key is not None:
        if dimension["uf"] == "CE":
            metrics.territorial["CE"] += 1
            metrics.municipalities["CE"].add(geographic.code)
        if dimension["regiao"] == "NE":
            metrics.territorial["NE"] += 1
            metrics.municipalities["NE"].add(geographic.code)

    temporal = inflation.resolve(row["mes"])
    metrics.temporal[temporal.status] += 1
    geo_reasons = (
        tuple(states["geografia"]["motivos"]) + (f"GEO_{geographic.status}",)
        if key is None
        else ()
    )
    time_reasons = tuple(states["tempo"]["motivos"]) + (
        temporal.reasons if temporal.status != "UNICO" else ()
    )
    correction = tuple(states["correcao"]["motivos"]) + time_reasons + temporal.reasons
    price = None
    if not correction and temporal.internal is not None and row["venda"] is not None:
        price = real_price(row["venda"], temporal.internal)
        metrics.real_prices += 1
    if price is None and not correction:
        correction = ("CORRECAO_INDISPONIVEL",)

    for purpose, reasons in (
        ("geografia", geo_reasons),
        ("tempo", time_reasons),
        ("correcao", correction),
    ):
        status = "INELEGIVEL" if reasons else "ELEGIVEL"
        states[purpose] = {"estado": status, "motivos": list(dict.fromkeys(reasons))}
    for purpose, state in states.items():
        metrics.eligibility[purpose][state["estado"]] += 1

    row.update(
        origens_grupo=groups.get(_identity(row["origem"]), [row["origem"]]),
        estado_geo=geographic.status,
        metodo_geo=geographic.method,
        snapshot_bcb=inflation.snapshot,
        estado_tempo=temporal.status,
        taxa=temporal.rate,
        base=BASE,
        fator=temporal.factor,
        venda_real=price,
        municipio_original=name,
        uf_original=uf,
        produto_original=row["Produto"],
        unidade_original=row["Unidade de Medida"],
        motivos=list(dict.fromkeys([*row["motivos"], *geo_reasons, *correction])),
    )
    metrics.records += 1


def _seal(digest, origin: Origin) -> None:
    digest.update(origin.snapshot.encode("ascii"))
    digest.update(origin.ordinal.to_bytes(8, "big"))
    member = origin.member.encode()
    digest.update(len(member).to_bytes(4, "big"))
    digest.update(member)


def _matches_schema(actual: pa.Schema, expected: pa.Schema) -> bool:
    # Parquet can rename its nested list child from Arrow's item to element.
    return actual.equals(expected) and actual.metadata == expected.metadata


def _partition(
    path: Path,
    target: Path,
    input_schema: pa.Schema,
    output_schema: pa.Schema,
    extraction_id: str,
    origins: dict[str, bytearray],
    geography: Geography,
    inflation: Inflation,
    groups: dict,
    metrics: IntegrationMetrics,
    batch_size: int,
) -> dict:
    before = hashlib.sha256()
    after = hashlib.sha256()
    count = 0
    expected_partition = path.stem.removeprefix("observations-")
    with (
        pq.ParquetFile(path) as source,
        pq.ParquetWriter(target, output_schema) as writer,
    ):
        if not _matches_schema(source.schema_arrow, input_schema):
            raise SchemaError("Schema CD-005 incompatível.")
        for batch in source.iter_batches(batch_size=batch_size):
            rows = batch.to_pylist()
            for row in rows:
                identity = _identity(row)
                ledger = origins.get(identity.snapshot)
                if (
                    ledger is None
                    or type(identity.ordinal) is not int
                    or not 2 <= identity.ordinal < len(ledger)
                    or ledger[identity.ordinal]
                    or not identity.member
                    or row["execucao"] != extraction_id
                    or row["origem"] != identity.record()
                    or partition_for(row["dia"]) != expected_partition
                ):
                    raise IntegrityError(
                        "Origem duplicada, incompatível ou fora da partição CD-005."
                    )
                ledger[identity.ordinal] = 1
                _seal(before, identity)
                _enrich(row, geography, inflation, groups, metrics)
            writer.write_table(pa.Table.from_pylist(rows, schema=output_schema))
            count += len(rows)
        if source.metadata.num_rows != count:
            raise IntegrityError("A leitura alterou a cardinalidade da partição.")

    with pq.ParquetFile(target) as persisted:
        if persisted.metadata.num_rows != count or not _matches_schema(
            persisted.schema_arrow, output_schema
        ):
            raise IntegrityError(
                "Artefato integrado reaberto com contagem ou schema divergente."
            )
        for batch in persisted.iter_batches(
            columns=["snapshot", "ordinal", "membro"], batch_size=batch_size
        ):
            for row in batch.to_pylist():
                _seal(after, _identity(row))
    if before.digest() != after.digest():
        raise IntegrityError("Identidade ou multiplicidade alterada na integração.")
    return {
        "records": count,
        "origin_sha256_before": before.hexdigest(),
        "origin_sha256_after": after.hexdigest(),
    }


class IntegrateTask(Task[NormalizationResult, IntegrationResult]):
    """Integra apenas resultados anteriores e fecha um conjunto intermediário."""

    def __init__(self, *, batch_size: int = 50_000) -> None:
        """Seleciona o tamanho de lote da integração."""
        if type(batch_size) is not int or batch_size <= 0:
            raise ValueError("Tamanho de lote deve ser inteiro positivo.")
        self.batch_size = batch_size

    def execute(
        self, context: RunContext, value: NormalizationResult
    ) -> IntegrationResult:
        """Produz CD-006, CD-007 e CD-008 intermediário com promoção após validação."""
        destination = context.config.output_dir / f"integration-{context.run_id}"
        if destination.exists() or any(
            target.is_relative_to(source)
            for source in (value.directory, value.extraction.directory)
            for target in (context.config.output_dir, context.config.log_dir)
        ):
            raise ConfigError(
                "Destino da integração sobrepõe uma entrada ou tentativa existente."
            )
        try:
            context.config.output_dir.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(
                dir=context.config.output_dir, prefix=".integrate-"
            ) as temp:
                staging = Path(temp) / "complete"
                staging.mkdir()
                result = self._materialize(context, value, destination, staging)
                staging.rename(destination)
                return result
        except (OSError, pa.ArrowException, ArithmeticError) as error:
            raise PersistenceError(
                "Falha ao materializar os contratos da integração."
            ) from error
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            raise SchemaError(
                "Metadados ou referências da integração incompatíveis."
            ) from error

    def _materialize(
        self,
        context: RunContext,
        value: NormalizationResult,
        directory: Path,
        staging: Path,
    ) -> IntegrationResult:
        manifest, inputs, extraction_paths = verify_normalization(value)
        rejected = inputs.pop("rejected.parquet")
        with pq.ParquetFile(rejected) as reject_file:
            if reject_file.metadata.num_rows != value.rejected or not _matches_schema(
                reject_file.schema_arrow, REJECTED_SCHEMA
            ):
                raise IntegrityError("Rejeições CD-009 divergentes da normalização.")
        _, geo_rows = _reference(value.extraction, extraction_paths, Source.IBGE)
        bcb_id, rates = _reference(value.extraction, extraction_paths, Source.BCB)
        geography = Geography(geo_rows)
        inflation = Inflation(rates, snapshot=bcb_id)
        geo_path = staging / "geography.parquet"
        ipca_path = staging / "ipca.parquet"
        _write(geo_path, list(geography.rows.values()), GEO_SCHEMA)
        _write(
            ipca_path,
            [
                {
                    "snapshot_bcb": bcb_id,
                    "serie": "433",
                    "mes": key,
                    "taxa": month.rate,
                    "taxa_original": month.original,
                    "base": BASE,
                    "fator": month.factor,
                    "estado_tempo": month.status,
                    "motivos": list(month.reasons),
                    "origens_referencia": month.origins,
                }
                for key, month in inflation.months.items()
            ],
            economic_schema(inflation.scale),
        )
        groups = _group_origins(list(inputs.values()), manifest["dispositions"])
        current_schema = normalized_schema(manifest["nominal_scale"])
        schema = integrated_schema(manifest["nominal_scale"], inflation.scale)
        metrics = IntegrationMetrics()
        ordinals = {
            item.snapshot: bytearray(item.logical_records + 2)
            for item in value.extraction.files
            if item.source == Source.ANP
        }
        artifacts = [(geo_path, CD006), (ipca_path, CD007)]
        partitions = {}
        for name, path in sorted(inputs.items()):
            target = staging / name.replace("observations-", "integrated-", 1)
            partitions[target.name] = _partition(
                path,
                target,
                current_schema,
                schema,
                str(value.extraction.run_id),
                ordinals,
                geography,
                inflation,
                groups,
                metrics,
                self.batch_size,
            )
            artifacts.append((target, CD008))
        if not (
            metrics.records
            == value.records
            == metrics.geographic.total()
            == metrics.temporal.total()
        ):
            raise IntegrityError("As junções não reconciliam com a entrada.")
        metadata = staging / "integration.json"
        refs = tuple(
            Artifact(Path(path.name), file_hash(path), schema_id)
            for path, schema_id in artifacts
        )
        compact = {
            "run_id": str(context.run_id),
            "normalization_run_id": str(value.run_id),
            "normalization_directory": value.directory.name,
            "normalization_manifest_sha256": file_hash(
                value.directory / "normalization.json"
            ),
            "extraction_run_id": str(value.extraction.run_id),
            "records": metrics.records,
            "partitions": partitions,
            "geography": {
                "states": metrics.geographic,
                "methods": metrics.methods,
                "unique_before_alias": metrics.before_alias,
                "keys": len(metrics.keys),
                "territorial": metrics.territorial,
                "municipalities": {
                    key: len(codes) for key, codes in metrics.municipalities.items()
                },
                "cadastre": geography.metrics(),
                "aliases": geography.alias_table,
            },
            "ipca": {
                "states": metrics.temporal,
                "base": BASE,
                "reference_invalid": inflation.invalid,
                "reference_states": dict(
                    Counter(month.status for month in inflation.months.values())
                ),
                "factors": sum(
                    month.factor is not None for month in inflation.months.values()
                ),
                "real_prices": metrics.real_prices,
            },
            "eligibility": metrics.eligibility,
            "artifacts": [
                {
                    "path": item.path.as_posix(),
                    "sha256": item.sha256,
                    "schema": item.schema,
                }
                for item in refs
            ],
        }
        metadata.write_text(
            json.dumps(compact, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        notes = (metrics.records - metrics.geographic["UNICO"]) + (
            metrics.records - metrics.temporal["UNICO"]
        )
        if any(month.factor is None for month in inflation.months.values()):
            notes += 1
        return IntegrationResult(
            context.run_id,
            metrics.records,
            (
                *refs,
                Artifact(
                    Path(metadata.name), file_hash(metadata), "integration-manifest/v1"
                ),
            ),
            (ValidationIssue.INVALID_RECORD,) * notes,
            directory=directory,
            normalization=value,
        )


class TransformTask(Task[ExtractedBatchSet, IntegrationResult]):
    """Composição da normalização e integração a partir da extração tipada."""

    def execute(
        self, context: RunContext, value: ExtractedBatchSet
    ) -> IntegrationResult:
        """Encadeia CD-004, CD-005 e o histórico integrado sem reler dados brutos."""
        if not isinstance(value, ExtractionResult):
            raise SchemaError("TransformTask requer o contrato completo da extração.")
        return IntegrateTask().execute(context, NormalizeTask().execute(context, value))


def run_integration(config: Config, value: NormalizationResult) -> IntegrationResult:
    """Executa apenas a integração com artefatos já normalizados."""
    if any(
        target.is_relative_to(source)
        for source in (value.directory, value.extraction.directory)
        for target in (config.output_dir, config.log_dir)
    ):
        raise ConfigError("Saída e logs devem ficar fora dos artefatos de entrada.")
    context = RunContext(config, EventLog(config.log_dir, config.log_level))
    with context.events:
        return execute_task(
            context, Stage.TRANSFORM, IntegrateTask(), value, IntegrationResult
        )
