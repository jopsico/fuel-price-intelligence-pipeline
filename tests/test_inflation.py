"""Fatores SGS sintéticos, com oráculo racional independente."""

from decimal import ROUND_HALF_UP, Decimal, localcontext
from fractions import Fraction
from math import prod

from fpip.transform.inflation import BASE, MONTHS, Inflation, real_price

SYNTHETIC_RATES = tuple(("0.93", "-0.17", "1.04", "0.63", "0.001", "0.5") * 3)


def rate_envelopes():
    """Produz uma referência nacional fictícia e completa."""
    return [
        {
            "snapshot": "b" * 64,
            "origem": {"snapshot": "b" * 64, "ordinal": i, "membro": None},
            "registro": {"data": f"01/{month[5:]}/{month[:4]}", "valor": rate},
        }
        for i, (month, rate) in enumerate(zip(MONTHS, SYNTHETIC_RATES, strict=True), 1)
    ]


def test_compounding_uses_only_following_months():
    ipca = Inflation(rate_envelopes())
    for i, month in enumerate(MONTHS):
        reference = prod(
            (1 + Fraction(rate) / 100 for rate in SYNTHETIC_RATES[i + 1 :]),
            start=Fraction(1),
        )
        with localcontext(prec=80, rounding=ROUND_HALF_UP):
            decimal = Decimal(reference.numerator) / Decimal(reference.denominator)
            expected = decimal.quantize(Decimal("0.000000000000001"))
        assert ipca.resolve(month).factor == expected
        assert ipca.resolve(month).rate == Decimal(SYNTHETIC_RATES[i])
    assert ipca.resolve(BASE).internal == 1
    assert ipca.resolve("2025-02").rate < 0
    assert ipca.scale == 3


def test_real_uses_internal_factor_and_quantizes_half_up():
    row = Inflation(rate_envelopes()).resolve("2025-01")
    nominal = Decimal("234567890123.45")
    assert real_price(nominal, row.internal) != real_price(nominal, row.factor)
    assert real_price(Decimal("1.000000005"), Decimal(1)) == Decimal("1.00000001")
    assert real_price(Decimal("0.000000005"), Decimal(1)).as_tuple().exponent == -8


def test_months_missing_duplicate_invalid_and_outside():
    entries = rate_envelopes()
    duplicate = entries[2].copy()
    entries[1]["registro"]["valor"] = "-100"
    entries[4]["registro"]["valor"] = ""
    entries.pop(6)
    entries.extend(
        [
            duplicate,
            {"snapshot": "b" * 64, "registro": {"data": "01/13/2025"}},
            {"snapshot": "b" * 64, "registro": {"data": "01/01/2024"}},
        ]
    )
    ipca = Inflation(entries)
    assert ipca.resolve("2025-01").reasons == ("CADEIA_IPCA_INCOMPLETA",)
    assert ipca.resolve("2025-02").status == "REFERENCIA_INVALIDA"
    assert ipca.resolve("2025-03").status == "AMBIGUO"
    assert ipca.resolve("2025-05").reasons == ("TAXA_AUSENTE",)
    assert ipca.resolve("2025-07").status == "AUSENTE"
    assert ipca.resolve("2024-01").status == "FORA_INTERVALO"
    assert ipca.resolve(None).status == "INCOMPLETO"
    assert ipca.invalid == {"COMPETENCIA_INVALIDA": 1, "COMPETENCIA_FORA_INTERVALO": 1}
    assert ipca.resolve(BASE).factor == 1


def test_empty_snapshot_has_explicit_missing_competences():
    ipca = Inflation([], snapshot="b" * 64)
    assert all(
        row.status == "AUSENTE" and row.factor is None for row in ipca.months.values()
    )
