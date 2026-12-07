"""Métricas intermediárias de qualidade, cobertura e destinos exclusivos."""

from collections import Counter, defaultdict
from decimal import ROUND_HALF_UP, Decimal, localcontext
from itertools import pairwise

import pyarrow as pa
import pyarrow.parquet as pq

from fpip.errors import IntegrityError
from fpip.extract.manifest import Source
from fpip.transform.indicators import BRASIL, MONEY, Support, Territory

MISSING = "SEM_INFORMACAO"
QUALITY_KEYS = (
    "execucao",
    "fonte",
    "tarefa",
    "recorte",
    "snapshot",
    "mes",
    "semestre",
    "nivel",
    "territorio",
    "produto",
    "unidade",
    "regra",
    "uso",
    "metrica",
    "motivo_primario",
    "diagnostico",
)
QUALITY_SCHEMA = pa.schema(
    [
        *((name, pa.string()) for name in QUALITY_KEYS),
        ("instante", pa.string()),
        ("sequencia", pa.int64()),
        ("estado_execucao", pa.string()),
        ("duracao_s", pa.string()),
        ("numerador", pa.int64()),
        ("denominador", pa.int64()),
        ("percentual", pa.decimal128(34, 8)),
        ("hash_verificado", pa.bool_()),
        *(
            (name, pa.int64())
            for name in ("n_postos", "n_municipios", "n_dias", "n_meses")
        ),
        ("baixo_suporte", pa.bool_()),
    ],
    metadata={b"fpip.contract": b"CD-013-interim/v1"},
)


def registry(rows: list[dict]) -> dict[Territory, int]:
    """Conta códigos resolvidos por nível dentro da versão geográfica usada."""
    counts: Counter[Territory] = Counter()
    codes = set()
    for row in rows:
        code = row["cod_municipio"]
        if code in codes:
            raise IntegrityError("Dimensão geográfica contém código repetido.")
        codes.add(code)
        if row["ramo"] is not None:
            counts.update(
                (
                    BRASIL,
                    ("REGIAO", row["regiao"]),
                    ("UF", row["uf"]),
                    ("MUNICIPIO", code),
                )
            )
    return dict(counts)


def metric(run: str, name: str, n: int, den: int | None = None, **dimensions) -> dict:
    """Projeta uma métrica com denominador explícito e taxa nula quando zero."""
    with localcontext(prec=34, rounding=ROUND_HALF_UP):
        percentage = (Decimal(100 * n) / den).quantize(MONEY) if den else None
    return {
        "execucao": run,
        "metrica": name,
        "numerador": n,
        "denominador": den,
        "percentual": percentage,
        **dimensions,
    }


def ordered(rows: list[dict]) -> list[dict]:
    """Ordena e confere a chave das métricas da partição emitida."""

    def key(row):
        return tuple(row.get(name) or "" for name in QUALITY_KEYS)

    result = sorted(rows, key=key)
    if any(key(a) == key(b) for a, b in pairwise(result)):
        raise IntegrityError("Chave de métrica de qualidade repetida.")
    return result


class QualityMonth:
    """Diagnósticos por uso e cobertura de todas as origens de uma competência."""

    def __init__(self) -> None:
        """Separa incidências de diagnóstico de destinos primários."""
        self.support: dict[Territory, Support] = defaultdict(Support)
        self.product_support: dict[tuple[str, str, str, str], Support] = defaultdict(
            Support
        )
        self.states: Counter[tuple[str, str]] = Counter()
        self.reasons: Counter[str] = Counter()
        self.iqr_by_uf: Counter[str] = Counter()
        self.diagnosed = 0

    def add(self, row: dict, cuts: tuple[Territory, ...], station: str | None) -> None:
        """Conta cada origem uma vez em cada grão de cobertura."""
        city = cuts[-1][1] if cuts[-1][0] == "MUNICIPIO" else None
        day = row["dia"]
        if len(cuts) == 1:
            cuts = (*cuts, ("MUNICIPIO", MISSING))
        for level, area in cuts:
            self.support[level, area].add(station, city, day)
            key = (level, area, row["produto"] or MISSING, row["unidade"] or MISSING)
            self.product_support[key].add(station, city, day)
        for scope in ("disposicao", "estado_geo", "estado_tempo"):
            self.states[scope, row[scope]] += 1
        for name, outcome in row["elegibilidades"].items():
            self.states[name, outcome["estado"]] += 1
        reasons = set(row["motivos"])
        if row["sinal_iqr"]:
            reasons.add("IQR")
            self.iqr_by_uf[dict(cuts).get("UF", MISSING)] += 1
        self.diagnosed += bool(reasons)
        self.reasons.update(reasons)

    def rows(
        self, run: str, month: str | None, cadastre: dict[Territory, int]
    ) -> list[dict]:
        """Emite incidências, elegibilidades e cobertura municipal pela dimensão IBGE."""
        period = month or MISSING
        population = self.support[BRASIL].n
        common = {
            "fonte": "ANP",
            "tarefa": "transform",
            "recorte": "competencia",
            "mes": period,
            "semestre": f"{month[:4]}-{1 if month[5:] <= '06' else 2}"
            if month
            else MISSING,
        }
        result = [
            metric(run, "origens_com_diagnostico", self.diagnosed, population, **common)
        ]
        result.extend(
            metric(run, state, count, population, uso=use, **common)
            for (use, state), count in self.states.items()
        )
        result.extend(
            metric(run, "incidencias", count, population, diagnostico=reason, **common)
            for reason, count in self.reasons.items()
        )
        for uf, count in self.iqr_by_uf.items():
            key = ("UF", uf) if uf != MISSING else ("MUNICIPIO", MISSING)
            result.append(
                metric(
                    run,
                    "sinais_iqr_por_uf",
                    count,
                    self.support[key].n,
                    nivel="UF",
                    territorio=uf,
                    regra="RB-010",
                    diagnostico="IQR",
                    **common,
                )
            )
        for (level, area), support in self.support.items():
            counts = support.counts()
            counts.pop("n_obs")
            dims = {
                "nivel": level,
                "territorio": area,
                "n_meses": int(bool(month)),
                **counts,
            }
            result.append(
                metric(run, "origens_observadas", support.n, **dims, **common)
            )
            if (level, area) in cadastre:
                result.append(
                    metric(
                        run,
                        "cobertura_municipal",
                        len(support.cities),
                        cadastre[level, area],
                        regra="RB-019",
                        **dims,
                        **common,
                    )
                )
        for (level, area, product, unit), support in self.product_support.items():
            counts = support.counts()
            counts.pop("n_obs")
            result.append(
                metric(
                    run,
                    "origens_observadas",
                    support.n,
                    nivel=level,
                    territorio=area,
                    produto=product,
                    unidade=unit,
                    n_meses=int(bool(month)),
                    **counts,
                    **common,
                )
            )
        return result


def upstream_rows(
    run: str,
    normalization: dict,
    extraction,
    rejected,
    integrated_by_snapshot: Counter,
    integrated_ledgers: dict[str, bytearray],
) -> tuple[list[dict], dict]:
    """Reabre CD-009 e verifica que nenhuma origem tem dois destinos."""
    dest = Counter()
    rejection_reasons = Counter()
    rejection_incidents = Counter()
    primary_totals = Counter()
    with pq.ParquetFile(rejected) as file:
        if file.schema_arrow.metadata.get(b"fpip.contract") != b"CD-009/v1":
            raise IntegrityError("Artefato de rejeição incompatível.")
        for batch in file.iter_batches(
            columns=["snapshot", "ordinal", "motivo_primario", "motivos"]
        ):
            for row in batch.to_pylist():
                snapshot, ordinal = row["snapshot"], row["ordinal"]
                seen = integrated_ledgers.get(snapshot)
                if seen is None or not 2 <= ordinal < len(seen) or seen[ordinal]:
                    raise IntegrityError(
                        "Origem rejeitada repetida ou presente no histórico."
                    )
                seen[ordinal] = 1
                dest[snapshot] += 1
                reason = row["motivo_primario"]
                rejection_reasons[snapshot, reason] += 1
                primary_totals[reason] += 1
                rejection_incidents.update(
                    (snapshot, label) for label in set(row["motivos"])
                )
    if dest.total() != normalization["rejected"]:
        raise IntegrityError("Contagem de rejeições não corresponde à normalização.")
    rows = []
    for item in extraction.files:
        snap, source = item.snapshot, item.source
        dims = {"fonte": source, "recorte": "snapshot", "snapshot": snap}
        rows.append(
            metric(run, "lidas", item.logical_records, tarefa="extract", **dims)
        )
        rows.append(
            metric(
                run,
                "extraidas",
                item.records,
                item.logical_records,
                tarefa="extract",
                **dims,
            )
        )
        rows.append(
            metric(
                run,
                "largura_invalida",
                item.malformed,
                item.logical_records,
                tarefa="extract",
                **dims,
            )
        )
        rows.append(
            metric(
                run,
                "hash_artefato_extraido",
                1,
                1,
                hash_verificado=True,
                tarefa="extract",
                **dims,
            )
        )
        if source == Source.ANP:
            structural = normalization["by_snapshot"][snap]
            if dest[snap] + integrated_by_snapshot[snap] != item.logical_records:
                raise IntegrityError("Destinos ANP não fecham com registros lidos.")
            for name in ("compra_ausente", "complemento_ausente", "bairro_ausente"):
                rows.append(
                    metric(
                        run,
                        name,
                        structural[name],
                        structural["estruturais"],
                        tarefa="normalize",
                        **dims,
                    )
                )
            rows.append(
                metric(
                    run,
                    "rejeitadas",
                    dest[snap],
                    item.logical_records,
                    tarefa="normalize",
                    **dims,
                )
            )
            rows.append(
                metric(
                    run,
                    "integradas",
                    integrated_by_snapshot[snap],
                    item.logical_records,
                    tarefa="integrate",
                    **dims,
                )
            )
    for (snapshot, reason), count in rejection_reasons.items():
        rows.append(
            metric(
                run,
                "rejeicoes_por_motivo_primario",
                count,
                dest[snapshot],
                fonte="ANP",
                tarefa="normalize",
                recorte="snapshot",
                snapshot=snapshot,
                motivo_primario=reason,
            )
        )
    for (snapshot, label), count in rejection_incidents.items():
        rows.append(
            metric(
                run,
                "incidencias_rejeitadas",
                count,
                dest[snapshot],
                fonte="ANP",
                tarefa="normalize",
                recorte="snapshot",
                snapshot=snapshot,
                diagnostico=label,
            )
        )
    return rows, {
        "extraidas": extraction.records,
        "anp_lidas": sum(
            item.logical_records
            for item in extraction.files
            if item.source == Source.ANP
        ),
        "rejeitadas": dest.total(),
        "integradas": integrated_by_snapshot.total(),
        "rejeicoes_primarias": dict(primary_totals),
    }
