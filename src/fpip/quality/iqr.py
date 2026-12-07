"""Quartis tipo 7 sobre frequências integrais de uma partição."""

from collections import Counter
from decimal import ROUND_HALF_UP, Decimal, localcontext


def quartile(
    values: list[tuple[Decimal | int, int]], last: int, numerator: int
) -> Decimal:
    """Interpola um quartil tipo 7 sobre frequências ordenadas."""

    def at(index: int) -> Decimal:
        for value, count in values:
            if index < count:
                return Decimal(value)
            index -= count
        raise IndexError("Posição fora do histograma.")

    low, remainder = divmod(last * numerator, 4)
    first = at(low)
    return first if remainder == 0 else first + (at(low + 1) - first) * remainder / 4


def limits(histogram: Counter[Decimal]) -> tuple[Decimal, Decimal]:
    """Calcula cercas estritas de 1,5 IQR com interpolação tipo 7."""
    values = sorted(histogram.items())
    last = histogram.total() - 1
    with localcontext(prec=34, rounding=ROUND_HALF_UP):
        q1, q3 = (quartile(values, last, k) for k in (1, 3))
        spread = (q3 - q1) * Decimal("1.5")
        return q1 - spread, q3 + spread
