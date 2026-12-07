"""Composição da transformação até os produtos analíticos intermediários."""

import json
from collections import Counter, defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, localcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

import pyarrow as pa
import pyarrow.compute as pc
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
from fpip.extract.result import artifact_path, file_hash
from fpip.pipeline import execute_task
from fpip.quality.eligibility import USES
from fpip.transform.indicators import (
    BRASIL,
    OBSERVATIONS,
    PRICE_KEYS,
    Prices,
    Support,
    price_schema,
    territories,
)
from fpip.transform.integration import (
    CD006,
    CD007,
    CD008,
    GEO_SCHEMA,
    IntegrationResult,
    TransformTask,
    _matches_schema,
    economic_schema,
    integrated_schema,
)
from fpip.transform.normalize import partition_for
from fpip.transform.pairs import PAIR_SCHEMA, Pairs
from fpip.transform.reconcile import (
    QUALITY_SCHEMA,
    QualityMonth,
    metric,
    ordered,
    registry,
    upstream_rows,
)
from fpip.transform.result import read_normalization, verify_normalization

INPUT_MANIFEST = "integration.json"
INPUT_MANIFEST_SCHEMA = "integration-manifest/v1"
PRODUCTS = {
    "DP-02": ("territorial.parquet", price_schema()),
    "DP-03": ("brands.parquet", price_schema(brand=True)),
    "DP-04": ("ethanol_gasoline.parquet", PAIR_SCHEMA),
    "DP-05": ("quality.parquet", QUALITY_SCHEMA),
}
COLUMNS = (
    "origem",
    "snapshot",
    "ordinal",
    "membro",
    "dia",
    "mes",
    "cnpj",
    "cod_municipio",
    "uf",
    "regiao",
    "snapshot_ibge",
    "produto",
    "unidade",
    "venda",
    "venda_real",
    "Bandeira",
    "elegibilidades",
    "contribuinte_preco",
    "atributos_divergentes",
    "disposicao",
    "sinal_iqr",
    "motivos",
    "estado_geo",
    "estado_tempo",
    "snapshot_bcb",
    "taxa",
    "fator",
)


@dataclass(frozen=True, slots=True, kw_only=True)
class AnalyticalResult(TransformedProducts):
    """Referência tipada às cinco famílias e ao histórico de origem."""

    directory: Path
    history: IntegrationResult
    counts: dict[str, int]


def read_integration(
    directory: Path,
    normalization_dir: Path | None = None,
    extraction_dir: Path | None = None,
) -> IntegrationResult:
    """Recupera o encadeamento persistido da F06.3 pela sua identidade."""
    directory = directory.resolve()
    try:
        path = artifact_path(directory, INPUT_MANIFEST)
        doc = json.loads(path.read_text(encoding="utf-8"))
        name = doc["normalization_directory"]
        if Path(name).name != name or not name.startswith("normalization-"):
            raise ValueError("identidade da normalização")
        predecessor = read_normalization(
            normalization_dir or directory.parent / name, extraction_dir
        )
        return IntegrationResult(
            UUID(doc["run_id"]),
            doc["records"],
            (
                *(
                    Artifact(Path(entry["path"]), entry["sha256"], entry["schema"])
                    for entry in doc["artifacts"]
                ),
                Artifact(Path(path.name), file_hash(path), INPUT_MANIFEST_SCHEMA),
            ),
            directory=directory,
            normalization=predecessor,
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SchemaError(
            "Resultado de integração inválido ou indisponível."
        ) from error


def _input(
    history: IntegrationResult, normalization: dict
) -> tuple[dict, dict[str, Path]]:
    entries = {a.path.as_posix(): a for a in history.artifacts}
    paths = {name: artifact_path(history.directory, name) for name in entries}
    if len(paths) != len(history.artifacts) or INPUT_MANIFEST not in paths:
        raise IntegrityError("Conjunto integrado incompleto ou duplicado.")
    if any(file_hash(p) != entries[name].sha256 for name, p in paths.items()):
        raise IntegrityError("Artefato integrado com SHA-256 divergente.")
    doc = json.loads(paths.pop(INPUT_MANIFEST).read_text(encoding="utf-8"))
    normal = history.normalization
    expected = {
        "geography.parquet": CD006,
        "ipca.parquet": CD007,
        **{f"integrated-{key}.parquet": CD008 for key in normalization["partitions"]},
    }
    manifest_entries = {
        entry["path"]: (entry["schema"], entry["sha256"]) for entry in doc["artifacts"]
    }
    if (
        doc["run_id"] != str(history.run_id)
        or doc["normalization_run_id"] != str(normal.run_id)
        or doc["extraction_run_id"] != str(normal.extraction.run_id)
        or doc["normalization_manifest_sha256"]
        != file_hash(normal.directory / "normalization.json")
        or entries[INPUT_MANIFEST].schema != INPUT_MANIFEST_SCHEMA
        or len(manifest_entries) != len(doc["artifacts"])
        or set(expected) != set(paths)
        or manifest_entries
        != {key: (value, entries[key].sha256) for key, value in expected.items()}
        or any(entries[key].schema != value for key, value in expected.items())
        or set(doc["partitions"])
        != {key for key, value in expected.items() if value == CD008}
        or history.records != doc["records"]
        or history.records != normal.records
    ):
        raise IntegrityError(
            "Histórico integrado e contratos de origem não reconciliam."
        )
    return doc, paths


def _reference(path: Path, schema: pa.Schema) -> list[dict]:
    with pq.ParquetFile(path) as source:
        if not _matches_schema(source.schema_arrow, schema):
            raise SchemaError("Schema de referência incompatível.")
        return source.read().to_pylist()


@dataclass(slots=True)
class Observed:
    """Denominadores globais e identidade das origens processadas."""

    ledgers: dict[str, bytearray]
    references: dict[str, tuple[str, str, str]]
    rates: dict[str, tuple]
    by_snapshot: Counter = field(default_factory=Counter)
    states: Counter = field(default_factory=Counter)
    products: Counter = field(default_factory=Counter)
    support: dict = field(default_factory=lambda: defaultdict(Support))
    scope_months: dict = field(default_factory=lambda: defaultdict(set))
    iqr: int = 0

    def observe(self, row: dict, partition: str):
        """Confere identidade, competência e geografia antes de agregar."""
        snap, member, ordinal = row["snapshot"], row["membro"], row["ordinal"]
        ledger = self.ledgers.get(snap)
        day, month = row["dia"], row["mes"]
        if (
            ledger is None
            or not 2 <= ordinal < len(ledger)
            or ledger[ordinal]
            or row["origem"] != {"snapshot": snap, "membro": member, "ordinal": ordinal}
            or partition_for(day) != partition
            or month != (day.isoformat()[:7] if day else None)
        ):
            raise IntegrityError("Origem repetida ou partição integrada incompatível.")
        ledger[ordinal] = 1
        self.by_snapshot[snap] += 1
        cuts = territories(row)
        if len(cuts) > 1 and self.references.get(row["cod_municipio"]) != (
            row["snapshot_ibge"],
            row["uf"],
            row["regiao"],
        ):
            raise IntegrityError("Histórico contém vínculo geográfico incompatível.")
        monthly = self.rates.get(month)
        stored = (row["snapshot_bcb"], row["estado_tempo"], row["taxa"], row["fator"])
        if (monthly is not None and monthly != stored) or (
            monthly is None and row["estado_tempo"] == "UNICO"
        ):
            raise IntegrityError("Histórico contém vínculo econômico incompatível.")
        station = (
            row["cnpj"]
            if row["elegibilidades"]["estabelecimento"]["estado"] == "ELEGIVEL"
            else None
        )
        city = row["cod_municipio"] if len(cuts) > 1 else None
        for cut in (BRASIL, ("UF", "CE"), ("REGIAO", "NE")):
            if cut in cuts:
                self.support[cut].add(station, city, day)
                if month:
                    self.scope_months[cut].add(month)
        for use in USES:
            self.states[use, row["elegibilidades"][use]["estado"]] += 1
        self.states["geography", row["estado_geo"]] += 1
        self.states["ipca", row["estado_tempo"]] += 1
        self.states["disposicao", row["disposicao"]] += 1
        self.products[row["produto"] or "SEM_INFORMACAO"] += 1
        self.iqr += bool(row["sinal_iqr"])
        return cuts, station

    def verify(self, doc: dict, normalization: dict) -> None:
        """Compara os diagnósticos recontados com os manifestos anteriores."""
        expected = Counter(
            {
                (use, state): count
                for use, counts in {
                    **doc["eligibility"],
                    "geography": doc["geography"]["states"],
                    "ipca": doc["ipca"]["states"],
                    "disposicao": normalization["dispositions"],
                }.items()
                for state, count in counts.items()
            }
        )
        if (
            self.states != expected
            or self.by_snapshot.total() != doc["records"]
            or self.iqr != normalization["normalized"].get("sinais_iqr", 0)
        ):
            raise IntegrityError("Diagnósticos e observações divergem dos manifestos.")


def _month_tables(path: Path, schema: pa.Schema, rows: int):
    with pq.ParquetFile(path) as file:
        if rows != file.metadata.num_rows or not _matches_schema(
            file.schema_arrow, schema
        ):
            raise SchemaError(
                "Partição integrada contém schema ou contagem divergente."
            )
        projection = file.read(columns=COLUMNS)
    month = projection["mes"]
    for key in sorted(v.as_py() for v in pc.unique(month) if v.is_valid):
        yield key, projection.filter(pc.equal(month, key))
    if month.null_count:
        yield None, projection.filter(pc.is_null(month))


def _brand_reconciliation(run: str, month: str, prices: list[dict], brands: list[dict]):
    def key(row):
        return tuple(row[name] for name in PRICE_KEYS[2:])

    eligible: Counter = Counter()
    for row in brands:
        eligible[key(row)] += row["n_obs"]
    result = []
    for row in prices:
        if row["ponderacao"] != OBSERVATIONS:
            continue
        total = row["n_obs"]
        included = eligible[key(row)]
        if included > total:
            raise IntegrityError(
                "Contribuições de bandeira excedem o universo de preço."
            )
        if row["nivel"] == "BRASIL":
            for label, n in (
                ("com_bandeira", included),
                ("sem_bandeira_elegivel", total - included),
            ):
                result.append(
                    metric(
                        run,
                        label,
                        n,
                        total,
                        mes=month,
                        fonte="ANP",
                        tarefa="transform",
                        recorte="bandeira",
                        nivel=row["nivel"],
                        territorio=row["territorio"],
                        produto=row["produto"],
                        unidade=row["unidade"],
                        uso=row["medida"],
                    )
                )
    return result


def _consume_table(
    table: pa.Table,
    month: str | None,
    partition: str,
    run: str,
    observed: Observed,
    cadastre: dict,
    scale: int,
    batch_size: int,
) -> tuple[dict[str, list[dict]], dict]:
    quality, prices, pairs = QualityMonth(), Prices(scale), Pairs()
    with localcontext(prec=34, rounding=ROUND_HALF_UP):
        for batch in table.to_batches(max_chunksize=batch_size):
            for row in batch.to_pylist():
                cuts, station = observed.observe(row, partition)
                quality.add(row, cuts, station)
                if month:
                    prices.add(row, cuts, station)
                pairs.add(row, cuts, station)
    territorial = prices.price_rows(run, month) if month else []
    brands = prices.brand_rows(run, month) if month else []
    paired = pairs.rows(run, month) if month else []
    recon = pairs.reconciliation()
    records = quality.rows(run, month, cadastre)
    records.extend(_brand_reconciliation(run, month, territorial, brands))
    records.extend(
        metric(
            run,
            label,
            n,
            mes=month,
            fonte="ANP",
            tarefa="transform",
            recorte="pareamento",
            uso="posto_dia",
        )
        for label, n in recon.items()
    )
    blocks = {"DP-02": territorial, "DP-03": brands, "DP-04": paired}
    for family, rows in blocks.items():
        by_level = Counter(row["nivel"] for row in rows)
        low = Counter(row["nivel"] for row in rows if row["baixo_suporte"])
        records.extend(
            metric(
                run,
                "grupos_baixo_suporte",
                low[level],
                total,
                mes=month,
                fonte="ANP",
                tarefa="transform",
                recorte="indicadores",
                nivel=level,
                uso=family,
            )
            for level, total in by_level.items()
        )
    return {**blocks, "DP-05": ordered(records)}, recon


def _write(writer: pq.ParquetWriter, rows: list[dict]) -> None:
    if rows:
        writer.write_table(pa.Table.from_pylist(rows, schema=writer.schema))


@dataclass(slots=True)
class AnalyticalCounts:
    """Contagens persistidas por família e recorte."""

    rows: Counter = field(default_factory=Counter)
    grains: dict[str, Counter] = field(default_factory=lambda: defaultdict(Counter))
    low: Counter = field(default_factory=Counter)

    def write(self, writers: dict, blocks: dict) -> None:
        """Registra contagens pelo mesmo grão efetivamente gravado."""
        for family, rows in blocks.items():
            _write(writers[family], rows)
            self.rows[family] += len(rows)
            if family == "DP-05":
                self.grains[family].update(row["recorte"] for row in rows)
            else:
                self.low[family] += sum(row["baixo_suporte"] for row in rows)
                self.grains[family].update(
                    "/".join((row["nivel"], row.get("estimando") or row["ponderacao"]))
                    for row in rows
                )


class AnalyticsTask(Task[IntegrationResult, AnalyticalResult]):
    """Consome o histórico e produz quatro artefatos com referência ao DP-01."""

    def __init__(self, *, batch_size: int = 20_000) -> None:
        """Seleciona o tamanho de lote de leitura sem interferir nos agrupamentos."""
        if type(batch_size) is not int or batch_size <= 0:
            raise ValueError("Tamanho de lote deve ser inteiro positivo.")
        self.batch_size = batch_size

    def execute(
        self, context: RunContext, value: IntegrationResult
    ) -> AnalyticalResult:
        """Promove os intermediários somente após verificar a publicação local privada."""
        destination = context.config.output_dir / f"analytics-{context.run_id}"
        inputs = (
            value.directory,
            value.normalization.directory,
            value.normalization.extraction.directory,
        )
        if destination.exists() or any(
            target.is_relative_to(source)
            for target in (context.config.output_dir, context.config.log_dir)
            for source in inputs
        ):
            raise ConfigError(
                "Destino analítico sobrepõe insumo ou tentativa existente."
            )
        try:
            context.config.output_dir.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(
                dir=context.config.output_dir, prefix=".analytics-"
            ) as temp:
                staging = Path(temp) / "complete"
                staging.mkdir()
                product = self._materialize(context, value, destination, staging)
                staging.rename(destination)
                return product
        except (OSError, pa.ArrowException, ArithmeticError) as error:
            raise PersistenceError(
                "Falha ao materializar produtos analíticos."
            ) from error
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            raise SchemaError(
                "Contratos ou metadados analíticos incompatíveis."
            ) from error

    def _materialize(
        self,
        context: RunContext,
        history: IntegrationResult,
        destination: Path,
        staging: Path,
    ) -> AnalyticalResult:
        run = str(context.run_id)
        extraction = history.normalization.extraction
        normalization, prior, _ = verify_normalization(history.normalization)
        doc, inputs = _input(history, normalization)
        geography = _reference(inputs["geography.parquet"], GEO_SCHEMA)
        cadastre = registry(geography)
        with pq.ParquetFile(inputs["ipca.parquet"]) as file:
            rate_scale = file.schema_arrow.field("taxa").type.scale
        rates = _reference(inputs["ipca.parquet"], economic_schema(rate_scale))
        if len({row["mes"] for row in rates}) != len(rates):
            raise IntegrityError("Referência econômica contém competências repetidas.")
        scale = normalization["nominal_scale"]
        schema = integrated_schema(scale, rate_scale)
        observed = Observed(
            {
                item.snapshot: bytearray(item.logical_records + 2)
                for item in extraction.files
                if item.source == Source.ANP
            },
            {
                row["cod_municipio"]: (row["snapshot_ibge"], row["uf"], row["regiao"])
                for row in geography
                if row["ramo"] is not None
            },
            {
                row["mes"]: (
                    row["snapshot_bcb"],
                    row["estado_tempo"],
                    row["taxa"],
                    row["fator"],
                )
                for row in rates
            },
        )
        counters = AnalyticalCounts()
        reconciliation: Counter = Counter()
        months = set()
        with ExitStack() as stack:
            writers = {
                key: stack.enter_context(pq.ParquetWriter(staging / path, contract))
                for key, (path, contract) in PRODUCTS.items()
            }
            for name, item in sorted(doc["partitions"].items()):
                period = Path(name).stem.removeprefix("integrated-")
                for month, table in _month_tables(
                    inputs[name], schema, item["records"]
                ):
                    if month in months:
                        raise IntegrityError(
                            "Competência dividida entre partições semestrais."
                        )
                    months.add(month)
                    blocks, pairs = _consume_table(
                        table,
                        month,
                        period,
                        run,
                        observed,
                        cadastre,
                        scale,
                        self.batch_size,
                    )
                    counters.write(writers, blocks)
                    reconciliation.update(pairs)
            observed.verify(doc, normalization)
            if (
                reconciliation["candidatas_etanol"]
                + reconciliation["candidatas_gasolina"]
                != observed.states["pareamento", "PENDENTE_CONTRAPARTE"]
                + observed.states["pareamento", "ELEGIVEL"]
            ):
                raise IntegrityError(
                    "Candidatos ao pareamento divergem da elegibilidade."
                )
            rows, upstream = upstream_rows(
                run,
                normalization,
                extraction,
                prior["rejected.parquet"],
                observed.by_snapshot,
                observed.ledgers,
            )
            rows.extend(_run_quality(run, observed, rates, cadastre, inputs))
            counters.write(writers, {"DP-05": ordered(rows)})

        counters.rows["DP-01"] = history.records
        counters.grains["DP-01"].update(
            {name: row["records"] for name, row in doc["partitions"].items()}
        )
        artifacts = []
        for key, (name, contract) in PRODUCTS.items():
            path = staging / name
            with pq.ParquetFile(path) as file:
                if file.metadata.num_rows != counters.rows[key] or not _matches_schema(
                    file.schema_arrow, contract
                ):
                    raise IntegrityError(
                        "Produto intermediário reaberto não corresponde à escrita."
                    )
            artifacts.append(
                Artifact(
                    Path(name),
                    file_hash(path),
                    contract.metadata[b"fpip.contract"].decode(),
                )
            )
        metadata = staging / "analytics.json"
        output = {
            "run_id": run,
            "integration_run_id": str(history.run_id),
            "integration_directory": history.directory.name,
            "integration_manifest_sha256": file_hash(
                artifact_path(history.directory, INPUT_MANIFEST)
            ),
            "products": counters.rows,
            "rows_by_grain": counters.grains,
            "low_support": counters.low,
            "upstream": upstream,
            "origins_by_product": observed.products,
            "months": sorted(observed.scope_months[BRASIL]),
            "iqr_flags": observed.iqr,
            "coverage": {area: s.counts() for (_, area), s in observed.support.items()},
            "pairs": reconciliation,
            "history": [
                {
                    "path": artifact.path.as_posix(),
                    "sha256": artifact.sha256,
                    "schema": artifact.schema,
                }
                for artifact in history.artifacts
                if artifact.schema == CD008
            ],
            "artifacts": [
                {
                    "path": artifact.path.as_posix(),
                    "sha256": artifact.sha256,
                    "schema": artifact.schema,
                }
                for artifact in artifacts
            ],
        }
        metadata.write_text(
            json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        return AnalyticalResult(
            context.run_id,
            history.records,
            (
                *artifacts,
                Artifact(
                    Path(metadata.name), file_hash(metadata), "analytics-manifest/v1"
                ),
            ),
            (ValidationIssue.INVALID_RECORD,)
            if sum(
                reconciliation[name]
                for name in (
                    "ambiguas_etanol",
                    "ambiguas_gasolina",
                    "impedidas_etanol",
                    "impedidas_gasolina",
                )
            )
            else (),
            directory=destination,
            history=history,
            counts=dict(counters.rows),
        )


def _run_quality(
    run: str, observed: Observed, rates: list[dict], cadastre: dict, inputs: dict
) -> list[dict]:
    rows = []
    common = {"tarefa": "transform", "recorte": "execucao"}
    rows.extend(
        metric(
            run, "hash_intermediario", 1, 1, uso=name, hash_verificado=True, **common
        )
        for name in inputs
    )
    rows.extend(
        metric(
            run,
            "competencia_ipca",
            1,
            1,
            fonte="BCB",
            mes=row["mes"],
            uso=row["estado_tempo"],
            **common,
        )
        for row in rates
    )
    for (level, area), support in observed.support.items():
        rows.append(
            metric(
                run,
                "cobertura_municipal",
                len(support.cities),
                cadastre[level, area],
                fonte="ANP",
                nivel=level,
                territorio=area,
                n_postos=len(support.stations),
                n_municipios=len(support.cities),
                n_dias=len(support.days),
                n_meses=len(observed.scope_months[level, area]),
                regra="RB-019",
                **common,
            )
        )
    return rows


class AnalyticalTransformTask(Task[ExtractedBatchSet, AnalyticalResult]):
    """Encadeia extração, histórico integrado e cinco famílias intermediárias."""

    def execute(
        self, context: RunContext, value: ExtractedBatchSet
    ) -> AnalyticalResult:
        """Composição da transformação completa para a futura etapa de carga."""
        return AnalyticsTask().execute(context, TransformTask().execute(context, value))


def run_analytics(config: Config, value: IntegrationResult) -> AnalyticalResult:
    """Executa somente os produtos sobre um histórico já integrado."""
    inputs = (
        value.directory,
        value.normalization.directory,
        value.normalization.extraction.directory,
    )
    if any(
        target.is_relative_to(source)
        for target in (config.output_dir, config.log_dir)
        for source in inputs
    ):
        raise ConfigError("Saída e logs devem ficar fora dos artefatos de entrada.")
    context = RunContext(config, EventLog(config.log_dir, config.log_level))
    with context.events:
        return execute_task(
            context, Stage.TRANSFORM, AnalyticsTask(), value, AnalyticalResult
        )
