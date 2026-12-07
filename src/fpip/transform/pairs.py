"""Estimandos nominais de etanol e gasolina e reconciliação de pareamento."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, localcontext

import pyarrow as pa

from fpip.errors import IntegrityError
from fpip.transform.indicators import BRASIL, MONEY, Support, Territory, low_support

PRODUCT_SIDE = {"ETANOL": 0, "GASOLINA": 1}
RATIO = Decimal("0.000000000000001")
PAIR_KEYS = ("execucao", "mes", "nivel", "territorio", "estimando", "unidade")
PAIR_STATES = ("pares", "orfas", "ambiguas", "impedidas", "fora_recorte")

PAIR_SCHEMA = pa.schema(
    [
        *(pa.field(name, pa.string(), nullable=False) for name in PAIR_KEYS),
        ("produto_numerador", pa.string(), False),
        ("produto_denominador", pa.string(), False),
        ("razao", pa.decimal128(34, 15)),
        ("percentual", pa.decimal128(34, 8)),
        *(
            pa.field(name, pa.int64(), nullable=False)
            for name in (
                "n_etanol",
                "n_gasolina",
                "n_pares",
                "orfas_etanol",
                "orfas_gasolina",
                "ambiguas_etanol",
                "ambiguas_gasolina",
                "impedidas_etanol",
                "impedidas_gasolina",
                "fora_recorte_etanol",
                "fora_recorte_gasolina",
                "n_postos",
                "n_municipios",
                "n_dias",
                "postos_pares",
            )
        ),
        ("media_etanol", pa.decimal128(34, 8)),
        ("media_gasolina", pa.decimal128(34, 8)),
        ("inicio", pa.date32()),
        ("fim", pa.date32()),
        ("baixo_suporte", pa.bool_(), False),
    ],
    metadata={b"fpip.contract": b"CD-012/v1"},
)


@dataclass(frozen=True, slots=True)
class Candidate:
    """Preço único potencialmente elegível no estabelecimento e dia."""

    value: Decimal
    cuts: tuple[Territory, ...]

    @property
    def city(self) -> str | None:
        """Identifica o município quando a observação tem vínculo cadastral."""
        level, area = self.cuts[-1]
        return area if level == "MUNICIPIO" else None


@dataclass(slots=True)
class Day:
    """Candidatos por combustível em um CNPJ e dia."""

    ethanol: list[Candidate] = field(default_factory=list)
    gasoline: list[Candidate] = field(default_factory=list)
    blocked: set[int] = field(default_factory=set)

    @property
    def sides(self) -> tuple[list[Candidate], list[Candidate]]:
        """Expõe os dois lados na ordem do numerador e denominador."""
        return self.ethanol, self.gasoline


@dataclass(slots=True)
class PairGroup:
    """Denominadores e razões do estimando posto–dia em um recorte."""

    sides: tuple[Counter, Counter] = field(
        default_factory=lambda: (Counter(), Counter())
    )
    support: Support = field(default_factory=Support)
    ratio_sum: Decimal = Decimal(0)

    def reconcile(self) -> None:
        """Verifica classificação exclusiva dos candidatos e duas contribuições por par."""
        for side in self.sides:
            if (
                side["candidatas"] != sum(side[state] for state in PAIR_STATES)
                or side["pares"] != self.support.n
            ):
                raise IntegrityError(
                    "Os candidatos e pares não reconciliam no recorte."
                )


@dataclass(slots=True)
class Margins:
    """Preços marginais municipais, inclusive sem contraparte de posto e dia."""

    counts: Counter[int] = field(default_factory=Counter)
    sums: Counter[int] = field(default_factory=Counter)
    support: Support = field(default_factory=Support)

    def add(
        self, side: int, amount: Decimal, station: str | None, city: str, day: date
    ) -> None:
        """Inclui o preço elegível no denominador de seu próprio combustível."""
        self.counts[side] += 1
        self.sums[side] += amount
        self.support.add(station, city, day)


class Pairs:
    """Agrega dois estimandos com universos de contribuição próprios."""

    def __init__(self) -> None:
        """Mantém candidatos de uma competência para detectar ambiguidades entre lotes."""
        self.days: dict[tuple[str, date], Day] = defaultdict(Day)
        self.main: dict[Territory, PairGroup] = defaultdict(PairGroup)
        self.margins: dict[str, Margins] = defaultdict(Margins)
        self.ineligible: Counter[int] = Counter()

    def add(self, row: dict, cuts: tuple[Territory, ...], station: str | None) -> None:
        """Separa a elegibilidade marginal da chave de pareamento."""
        side = PRODUCT_SIDE.get(row["produto"])
        if side is None or row["unidade"] != "BRL/L":
            return
        price, day = row["venda"], row["dia"]
        states = row["elegibilidades"]
        valid_price = bool(
            row["contribuinte_preco"]
            and states["preco"]["estado"] == "ELEGIVEL"
            and price is not None
            and price > 0
        )
        if valid_price and day is not None and cuts[-1][0] == "MUNICIPIO":
            city = cuts[-1][1]
            self.margins[city].add(side, price, station, city, day)
        if station is None or day is None:
            self.ineligible[side] += 1
            return
        if valid_price and states["pareamento"]["estado"] in (
            "PENDENTE_CONTRAPARTE",
            "ELEGIVEL",
        ):
            self.days[station, day].sides[side].append(Candidate(price, cuts))
            for cut in cuts:
                self.main[cut].sides[side]["candidatas"] += 1
        else:
            self.ineligible[side] += 1
            if row["disposicao"] not in ("DUPLICATA_EXATA", "REPETICAO_NORMALIZADA"):
                self.days[station, day].blocked.add(side)

    def _classify(self, day: Day, state: str) -> None:
        for side, candidates in enumerate(day.sides):
            for candidate in candidates:
                for cut in candidate.cuts:
                    self.main[cut].sides[side][state] += 1

    def _pairs(self) -> None:
        for (station, date_value), day in sorted(self.days.items()):
            et, gas = day.sides
            if len(et) > 1 or len(gas) > 1:
                self._classify(day, "ambiguas")
            elif day.blocked:
                self._classify(day, "impedidas")
            elif not et or not gas:
                self._classify(day, "orfas")
            else:
                ethanol, gasoline = et[0], gas[0]
                ratio = ethanol.value / gasoline.value
                for side, candidate in enumerate((ethanol, gasoline)):
                    other = (gasoline, ethanol)[side]
                    for cut in candidate.cuts:
                        if cut in other.cuts:
                            group = self.main[cut]
                            group.sides[side]["pares"] += 1
                            if side == 0:
                                group.ratio_sum += ratio
                                group.support.add(station, ethanol.city, date_value)
                                if gasoline.city is not None:
                                    group.support.cities.add(gasoline.city)
                        else:
                            self.main[cut].sides[side]["fora_recorte"] += 1

    def rows(self, run_id: str, month: str) -> list[dict]:
        """Fecha a competência e produz medidas ordenadas por grão."""
        prefix = {
            "execucao": run_id,
            "mes": month,
            "unidade": "BRL/L",
            "produto_numerador": "ETANOL",
            "produto_denominador": "GASOLINA",
        }
        with localcontext(prec=34, rounding=ROUND_HALF_UP):
            self._pairs()
            output = []
            for cut, group in sorted(self.main.items()):
                group.reconcile()
                n = group.support.n
                ratio = group.ratio_sum / n if n else None
                counts = tuple(side["candidatas"] for side in group.sides)
                output.append(_row(prefix, cut, group, counts, group.support, ratio))
            for city, margins in sorted(self.margins.items()):
                cut = ("MUNICIPIO", city)
                group = self.main.get(cut, PairGroup())
                counts = (margins.counts[0], margins.counts[1])
                means = tuple(
                    margins.sums[side] / count if count else None
                    for side, count in enumerate(counts)
                )
                ratio = (
                    means[0] / means[1] if means[0] is not None and means[1] else None
                )
                output.append(
                    _row(prefix, cut, group, counts, margins.support, ratio, means)
                )
        return sorted(output, key=lambda row: tuple(row[key] for key in PAIR_KEYS[2:]))

    def reconciliation(self) -> dict:
        """Expõe a partição exclusiva das observações candidatas em âmbito nacional."""
        group = self.main.get(BRASIL, PairGroup())
        return {
            "pares_completos": group.support.n,
            "municipios_mes_com_ambos": sum(
                m.counts[0] > 0 and m.counts[1] > 0 for m in self.margins.values()
            ),
            **{
                f"{state}_{product.lower()}": group.sides[side][state]
                for side, product in enumerate(PRODUCT_SIDE)
                for state in ("candidatas", *PAIR_STATES)
            },
            **{
                f"inelegiveis_{product.lower()}": self.ineligible[side]
                for side, product in enumerate(PRODUCT_SIDE)
            },
        }


def _row(
    prefix: dict,
    cut: Territory,
    group: PairGroup,
    counts: tuple[int, int],
    support: Support,
    ratio: Decimal | None,
    means: tuple[Decimal | None, Decimal | None] | None = None,
) -> dict:
    ethanol, gasoline = counts
    stats = support.counts()
    paired_stations = len(group.support.stations)
    pairs = group.support.n
    return {
        **prefix,
        "nivel": cut[0],
        "territorio": cut[1],
        "estimando": "posto_dia" if means is None else "municipio_mes",
        "razao": ratio.quantize(RATIO) if ratio is not None else None,
        "percentual": (100 * ratio).quantize(MONEY) if ratio is not None else None,
        "n_etanol": ethanol,
        "n_gasolina": gasoline,
        "n_pares": pairs,
        **{
            f"{state}_{product.lower()}": group.sides[side][state]
            for side, product in enumerate(PRODUCT_SIDE)
            for state in ("orfas", "ambiguas", "impedidas", "fora_recorte")
        },
        "n_postos": stats["n_postos"],
        "n_municipios": stats["n_municipios"],
        "n_dias": stats["n_dias"],
        "postos_pares": paired_stations,
        "media_etanol": means[0].quantize(MONEY)
        if means and means[0] is not None
        else None,
        "media_gasolina": means[1].quantize(MONEY)
        if means and means[1] is not None
        else None,
        "inicio": min(support.days, default=None),
        "fim": max(support.days, default=None),
        "baixo_suporte": low_support(pairs, paired_stations),
    }
