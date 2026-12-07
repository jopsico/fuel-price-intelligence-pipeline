"""Regras unitárias de normalização, qualidade e elegibilidade."""

from collections import Counter
from datetime import date
from decimal import Decimal

import pytest

from fpip.extract.readers import ANP_HEADER
from fpip.quality.eligibility import Disposition, eligibility
from fpip.quality.iqr import limits
from fpip.transform.normalize import (
    geographic_search,
    is_empty,
    normalize_cep,
    normalize_cnpj,
    normalize_row,
    parse_day,
    parse_price,
    product_unit,
)


@pytest.mark.parametrize(
    ("raw", "value", "state"),
    [
        (" 00.000.000/0001-91 ", "00000000000191", "VALIDO"),
        ("00000000000191", "00000000000191", "VALIDO"),
        ("00000000000190", "00000000000190", "CNPJ_DV_INVALIDO"),
        ("00000000000000", "00000000000000", "CNPJ_DV_INVALIDO"),
        ("00000000x000191", None, "CNPJ_FORMATO_INVALIDO"),
        ("00X000.000/0001-91", None, "CNPJ_FORMATO_INVALIDO"),
        ("x00.000.000/0001-91", None, "CNPJ_FORMATO_INVALIDO"),
        ("00.000.000/0001-91x", None, "CNPJ_FORMATO_INVALIDO"),
        ("00.000.000/0001-91\n00.000.000/0001-91", None, "CNPJ_FORMATO_INVALIDO"),
        ("０００００００００００１９１", None, "CNPJ_FORMATO_INVALIDO"),
        (" ", None, "CNPJ_AUSENTE"),
    ],
)
def test_cnpj_format_and_check_digits(raw, value, state):
    assert normalize_cnpj(raw) == (value, state)


@pytest.mark.parametrize(
    ("raw", "value", "state"),
    [
        (" 01234-567 ", "01234567", "VALIDO"),
        ("01234567", "01234567", "VALIDO"),
        ("01234 567", None, "CEP_FORMATO_INVALIDO"),
        ("", None, "CEP_AUSENTE"),
    ],
)
def test_cep(raw, value, state):
    assert normalize_cep(raw) == (value, state)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("29/02/2024", date(2024, 2, 29)),
        ("29/02/2025", None),
        ("1/02/2025", None),
        ("31/04/2025", None),
        (" ", None),
    ],
)
def test_civil_date(raw, expected):
    assert parse_day(raw) == expected


@pytest.mark.parametrize(
    ("raw", "value", "state"),
    [
        (" 6,1200 ", Decimal("6.1200"), "VALIDO"),
        ("7", Decimal(7), "VALIDO"),
        ("", None, "VENDA_AUSENTE"),
        ("nan", None, "VENDA_INVALIDA"),
        ("6.19", None, "VENDA_INVALIDA"),
        ("1.000,00", None, "VENDA_INVALIDA"),
        ("-4,19", None, "VENDA_NEGATIVA"),
        ("+0,00", None, "VENDA_ZERO"),
    ],
)
def test_decimal_price(raw, value, state):
    actual, reason = parse_price(raw)
    assert (actual, reason) == (value, state)
    if value is not None:
        assert actual.as_tuple() == value.as_tuple()


@pytest.mark.parametrize(
    "product", ["DIESEL", "DIESEL S10", "ETANOL", "GASOLINA", "GASOLINA ADITIVADA"]
)
def test_liquid_products_have_distinct_names_and_units(product):
    assert product_unit(product.lower(), "R$ / litro") == (product, "BRL/L", ())


@pytest.mark.parametrize("symbol", ["m3", "m³"])
def test_gnv_controlled_equivalence(symbol):
    assert product_unit(" GNV ", f"R$ / {symbol}") == ("GNV", "BRL/m³", ())


def test_domain_and_geographic_controls():
    assert product_unit("X", "saca")[2] == (
        "PRODUTO_DESCONHECIDO",
        "UNIDADE_DESCONHECIDA",
    )
    assert product_unit("", "")[2] == ("PRODUTO_AUSENTE", "UNIDADE_AUSENTE")
    assert product_unit("GNV", "R$ / litro")[2] == ("UNIDADE_INCOMPATIVEL",)
    assert geographic_search("  SÃO   JOSÉ-D’ÁGUA ") == "sao jose-d’agua"
    assert is_empty((" ", "", "\t"))
    assert not is_empty(("", "0"))


def test_empty_optional_and_invalid_identifier_do_not_disqualify_price():
    row = dict.fromkeys(ANP_HEADER, "")
    row.update(
        {
            "Estado - Sigla": "CÉ",
            "CNPJ da Revenda": "00000000000190",
            "Produto": "GASOLINA",
            "Unidade de Medida": "R$ / litro",
            "Data da Coleta": "01/01/2025",
            "Valor de Venda": "6,50",
        }
    )
    fields = normalize_row(tuple(row.values()), date(2025, 1, 1), date(2026, 6, 1))
    states = eligibility(fields, Disposition())
    assert fields.key is None
    assert states["preco"]["estado"] == "ELEGIVEL"
    assert states["historico"]["estado"] == "ELEGIVEL"
    assert states["estabelecimento"]["motivos"] == ["CNPJ_DV_INVALIDO"]
    assert states["geografia"]["motivos"] == ["UF_INVALIDA", "MUNICIPIO_AUSENTE"]
    assert (
        states["tempo"]["estado"]
        == states["correcao"]["estado"]
        == "PENDENTE_INTEGRACAO"
    )
    assert states["bandeira"]["motivos"] == ["BANDEIRA_AUSENTE"]


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([1, 2, 3, 4, 20], (Decimal("-1"), Decimal("7"))),
        ([3], (Decimal("3"), Decimal("3"))),
        ([1, 1, 3, 3], (Decimal("-2"), Decimal("6"))),
        ([1, 2], (Decimal("0.50"), Decimal("2.50"))),
    ],
)
def test_type_seven_histogram(values, expected):
    assert limits(Counter(map(Decimal, values))) == expected
