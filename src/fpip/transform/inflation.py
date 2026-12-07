"""Referência mensal SGS 433 e deflação conforme RB-011/RB-012."""

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, localcontext

from fpip.errors import IntegrityError

BASE = "2026-06"
MONTHS = tuple(
    f"{year}-{month:02}"
    for year, last in ((2025, 12), (2026, 6))
    for month in range(1, last + 1)
)
RATE = re.compile(r"[+-]?[0-9]+(?:\.[0-9]+)?")
DAY = re.compile(r"01/([0-9]{2})/([0-9]{4})")


@dataclass(frozen=True, slots=True)
class Month:
    """Uma competência esperada, com estados explícitos de referência e fator."""

    status: str
    rate: Decimal | None
    original: str | None
    origins: tuple[dict, ...]
    reasons: tuple[str, ...]
    factor: Decimal | None = None
    internal: Decimal | None = None


def _month(raw: object) -> str | None:
    match = DAY.fullmatch(raw) if isinstance(raw, str) else None
    if match:
        try:
            return date(int(match[2]), int(match[1]), 1).isoformat()[:7]
        except ValueError:
            pass
    return None


def _rate(raw: object) -> Decimal | None:
    if isinstance(raw, str) and RATE.fullmatch(raw):
        rate = Decimal(raw)
        if rate > -100:
            return rate
    return None


class Inflation:
    """Valida competências sem imputar taxa ou resolver duplicatas automaticamente."""

    def __init__(self, records: list[dict], *, snapshot: str | None = None) -> None:
        """Constrói uma referência única por competência esperada."""
        snapshots = {row["snapshot"] for row in records}
        if snapshot is not None:
            snapshots.add(snapshot)
        if len(snapshots) != 1:
            raise IntegrityError("A integração temporal exige um snapshot SGS 433.")
        self.snapshot = snapshots.pop()
        self.invalid: Counter = Counter()
        grouped: dict[str, list[dict]] = defaultdict(list)
        for row in records:
            month = _month(row["registro"].get("data"))
            if month not in MONTHS:
                self.invalid[
                    "COMPETENCIA_INVALIDA"
                    if month is None
                    else "COMPETENCIA_FORA_INTERVALO"
                ] += 1
                continue
            grouped[month].append(row)
        self.months = {month: self._resolve(grouped[month]) for month in MONTHS}
        self.scale = max(
            (
                -row.rate.as_tuple().exponent
                for row in self.months.values()
                if row.rate is not None
            ),
            default=0,
        )
        if self.scale > 34:
            raise IntegrityError("Escala da taxa SGS 433 excede a precisão aprovada.")
        for i, month in enumerate(MONTHS):
            original = self.months[month]
            if original.rate is None:
                continue
            suffix = [self.months[key].rate for key in MONTHS[i + 1 :]]
            if any(rate is None for rate in suffix):
                self.months[month] = Month(
                    original.status,
                    original.rate,
                    original.original,
                    original.origins,
                    ("CADEIA_IPCA_INCOMPLETA",),
                )
                continue
            with localcontext(prec=34, rounding=ROUND_HALF_UP):
                internal = Decimal(1)
                for rate in suffix:
                    internal *= 1 + rate / 100
                factor = internal.quantize(Decimal("0.000000000000001"))
            self.months[month] = Month(
                original.status,
                original.rate,
                original.original,
                original.origins,
                (),
                factor,
                internal,
            )

    @staticmethod
    def _resolve(rows: list[dict]) -> Month:
        origins = tuple(row["origem"] for row in rows)
        if not rows:
            return Month("AUSENTE", None, None, origins, ("IPCA_AUSENTE",))
        if len(rows) > 1:
            return Month("AMBIGUO", None, None, origins, ("IPCA_DUPLICADO",))
        raw = rows[0]["registro"].get("valor")
        value = _rate(raw)
        original = raw if isinstance(raw, str) else None
        if value is None:
            reason = "TAXA_AUSENTE" if raw in (None, "") else "TAXA_INVALIDA"
            return Month("REFERENCIA_INVALIDA", None, original, origins, (reason,))
        return Month("UNICO", value, original, origins, ())

    def resolve(self, month: str | None) -> Month:
        """Retorna um resultado escalar para a junção à esquerda."""
        if month is None:
            return Month("INCOMPLETO", None, None, (), ("COMPETENCIA_AUSENTE",))
        if month not in self.months:
            return Month(
                "FORA_INTERVALO", None, None, (), ("COMPETENCIA_FORA_INTERVALO",)
            )
        return self.months[month]


def real_price(nominal: Decimal, internal: Decimal) -> Decimal:
    """Usa o fator interno e quantiza só o preço resultante a oito casas."""
    with localcontext(prec=34, rounding=ROUND_HALF_UP):
        return (nominal * internal).quantize(Decimal("0.00000001"))
