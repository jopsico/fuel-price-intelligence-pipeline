"""Indicadores mensais de preço sobre os valores canônicos do histórico."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, localcontext
from functools import lru_cache

import pyarrow as pa

from fpip.quality.iqr import quartile

OBSERVATIONS = "observacoes"
MUNICIPALITIES = "municipios_peso_igual"
BRASIL = ("BRASIL", "BR")
Territory = tuple[str, str]
PriceKey = tuple[str, str, str, str, str]
MONEY = Decimal("0.00000001")
PRICE_STATS = ("media", "mediana", "minimo", "maximo", "q1", "q3", "iqr", "desvio_pop")
PRICE_KEYS = ("execucao", "mes", "nivel", "territorio", "produto", "unidade", "medida")


def price_schema(*, brand: bool = False) -> pa.Schema:
    """Molde Arrow de CD-010 e CD-011 para a carga posterior."""
    fields = [pa.field(name, pa.string(), nullable=False) for name in PRICE_KEYS]
    if brand:
        fields.append(pa.field("bandeira", pa.string(), nullable=False))
    return pa.schema(
        [
            *fields,
            pa.field("ponderacao", pa.string(), nullable=False),
            *(
                pa.field(name, pa.int64(), nullable=False)
                for name in (
                    "n_obs",
                    "n_postos",
                    "n_municipios",
                    "n_dias",
                    "denominador",
                )
            ),
            *((name, pa.decimal128(34, 8)) for name in PRICE_STATS),
            pa.field("baixo_suporte", pa.bool_(), nullable=False),
        ],
        metadata={b"fpip.contract": b"CD-011/v1" if brand else b"CD-010/v1"},
    )


def territories(row: dict) -> tuple[Territory, ...]:
    """Retorna os níveis amostrais sobrepostos com vínculo válido."""
    code = row["cod_municipio"]
    if code is None or row["elegibilidades"]["geografia"]["estado"] != "ELEGIVEL":
        return (BRASIL,)
    return BRASIL, ("REGIAO", row["regiao"]), ("UF", row["uf"]), ("MUNICIPIO", code)


def low_support(count: int, stations: int) -> bool:
    """Aplica os limites operacionais de RB-016."""
    return count < 10 or stations < 3


@lru_cache(maxsize=16_384)
def _ticks(value: Decimal, scale: int) -> int:
    return int(value.scaleb(scale))


@dataclass(slots=True)
class Support:
    """Contagem e dimensões distintas dos contribuintes de uma medida."""

    n: int = 0
    stations: set[str] = field(default_factory=set)
    cities: set[str] = field(default_factory=set)
    days: set[date] = field(default_factory=set)

    def add(self, station: str | None, city: str | None, day: date | None) -> None:
        """Acrescenta uma contribuição, contando só identificadores válidos."""
        self.n += 1
        if station is not None:
            self.stations.add(station)
        if city is not None:
            self.cities.add(city)
        if day is not None:
            self.days.add(day)

    def merge(self, other: "Support") -> None:
        """Une os suportes de grupos cujas contribuições são disjuntas."""
        self.n += other.n
        self.stations.update(other.stations)
        self.cities.update(other.cities)
        self.days.update(other.days)

    def counts(self) -> dict:
        """Projeta as cardinalidades de suporte previstas no contrato."""
        return {
            "n_obs": self.n,
            "n_postos": len(self.stations),
            "n_municipios": len(self.cities),
            "n_dias": len(self.days),
        }


@dataclass(slots=True)
class PriceGroup:
    """Histograma integral e suporte de uma medida no grupo completo."""

    histogram: Counter[int] = field(default_factory=Counter)
    support: Support = field(default_factory=Support)

    def add(self, ticks: int, station: str | None, city: str | None, day: date) -> None:
        """Insere uma observação sem agregar quantis por lote."""
        self.histogram[ticks] += 1
        self.support.add(station, city, day)

    def summary(self, scale: int) -> tuple[dict, Decimal | None]:
        """Calcula quartis tipo 7 e variância populacional por momentos exatos."""
        n = self.support.n
        if not n:
            return dict.fromkeys(PRICE_STATS), None
        values = sorted(self.histogram.items())
        total = sum(value * count for value, count in values)
        squares = sum(value * value * count for value, count in values)
        with localcontext(prec=34, rounding=ROUND_HALF_UP):
            mean = (Decimal(total) / n).scaleb(-scale)
            q1, median, q3 = (quartile(values, n - 1, k) for k in (1, 2, 3))
            # O numerador da variância é inteiro. Não há cancelamento decimal.
            sd = (Decimal(squares * n - total * total) / (n * n)).sqrt()
            stats = (
                mean,
                median.scaleb(-scale),
                Decimal(values[0][0]).scaleb(-scale),
                Decimal(values[-1][0]).scaleb(-scale),
                q1.scaleb(-scale),
                q3.scaleb(-scale),
                (q3 - q1).scaleb(-scale),
                sd.scaleb(-scale),
            )
            return dict(
                zip(PRICE_STATS, (v.quantize(MONEY) for v in stats), strict=True)
            ), mean


def _output(
    key: PriceKey,
    row: dict,
    support: Support,
    stats: dict,
    weighting: str,
    denominator: int,
) -> dict:
    return {
        **row,
        **dict(zip(PRICE_KEYS[2:], key, strict=True)),
        "ponderacao": weighting,
        **support.counts(),
        "denominador": denominator,
        "baixo_suporte": low_support(support.n, len(support.stations)),
        **stats,
    }


class Prices:
    """Acumula todas as observações de uma competência antes de emitir estatísticas."""

    def __init__(self, nominal_scale: int) -> None:
        """Conserva escalas distintas e guarda as relações de abrangência municipal."""
        self.scales = {"nominal": nominal_scale, "real": 8}
        self.regions: dict[str, tuple[Territory, ...]] = {}
        self.territorial: dict[PriceKey, PriceGroup] = defaultdict(PriceGroup)
        self.brands: dict[tuple[PriceKey, str], PriceGroup] = defaultdict(PriceGroup)

    def add(self, row: dict, cuts: tuple[Territory, ...], station: str | None) -> None:
        """Aplica as elegibilidades de medida, território e bandeira independentemente."""
        product, unit = row["produto"], row["unidade"]
        if not row["dia"] or not product or not unit:
            return
        city = cuts[-1][1] if cuts[-1][0] == "MUNICIPIO" else None
        if city is not None:
            self.regions[city] = cuts[:-1]
        states = row["elegibilidades"]
        brand = row["Bandeira"]
        use_brand = bool(
            brand and brand.strip() and "bandeira" not in row["atributos_divergentes"]
        )
        for measure, column, purpose in (
            ("nominal", "venda", "preco"),
            ("real", "venda_real", "correcao"),
        ):
            price = row[column]
            ticks = (
                _ticks(price, self.scales[measure])
                if row["contribuinte_preco"]
                and states[purpose]["estado"] == "ELEGIVEL"
                and price is not None
                and price > 0
                else None
            )
            for level, area in cuts:
                key = (level, area, product, unit, measure)
                group = self.territorial[key]
                if ticks is not None:
                    group.add(ticks, station, city, row["dia"])
                if use_brand:
                    brand_group = self.brands[key, brand]
                    if ticks is not None and states["bandeira"]["estado"] == "ELEGIVEL":
                        brand_group.add(ticks, station, city, row["dia"])

    def price_rows(self, run_id: str, month: str) -> list[dict]:
        """Emite equiponderação municipal onde a dimensão abrange municípios."""
        prefix = {"execucao": run_id, "mes": month}
        output = []
        weighted_support: dict[PriceKey, Support] = defaultdict(Support)
        weighted_sums: Counter[PriceKey] = Counter()
        with localcontext(prec=34, rounding=ROUND_HALF_UP):
            for key, group in sorted(self.territorial.items()):
                level, area, product, unit, measure = key
                stats, mean = group.summary(self.scales[measure])
                output.append(
                    _output(
                        key, prefix, group.support, stats, OBSERVATIONS, group.support.n
                    )
                )
                if level == "MUNICIPIO" and mean is not None:
                    for upper_level, upper_area in self.regions[area]:
                        upper = (upper_level, upper_area, product, unit, measure)
                        weighted_support[upper].merge(group.support)
                        weighted_sums[upper] += mean
            for key in sorted(self.territorial):
                if key[0] == "MUNICIPIO":
                    continue
                support = weighted_support[key]
                n_cities = len(support.cities)
                stats = dict.fromkeys(PRICE_STATS)
                if n_cities:
                    stats["media"] = (weighted_sums[key] / n_cities).quantize(MONEY)
                output.append(
                    _output(key, prefix, support, stats, MUNICIPALITIES, n_cities)
                )
        return sorted(
            output,
            key=lambda row: (
                tuple(row[k] for k in PRICE_KEYS[2:]) + (row["ponderacao"],)
            ),
        )

    def brand_rows(self, run_id: str, month: str) -> list[dict]:
        """Emite distribuições por bandeira literal, sem consolidação de rótulos."""
        return [
            _output(
                key,
                {"execucao": run_id, "mes": month, "bandeira": brand},
                group.support,
                group.summary(self.scales[key[-1]])[0],
                OBSERVATIONS,
                group.support.n,
            )
            for (key, brand), group in sorted(self.brands.items())
        ]
