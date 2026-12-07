"""Resolução determinística da dimensão geográfica com referências sintéticas."""

from datetime import date

import pytest

from fpip.errors import SchemaError
from fpip.transform.geography import Geography


def reference(code, name, uf, *, fallback=False, other=None, ordinal=1):
    """Constrói envelope mínimo com as hierarquias de Localidades."""

    def level(sigla):
        return {
            "id": 23,
            "sigla": sigla,
            "nome": f"Estado {sigla}",
            "regiao": {"id": 2, "sigla": "NE", "nome": "Nordeste"},
        }

    return {
        "snapshot": "a" * 64,
        "origem": {"snapshot": "a" * 64, "ordinal": ordinal, "membro": None},
        "periodo_fonte": {"observed_on": "2026-12-04"},
        "registro": {
            "id": code,
            "nome": name,
            "microrregiao": None if fallback else {"mesorregiao": {"UF": level(uf)}},
            "regiao-imediata": {"regiao-intermediaria": {"UF": level(other or uf)}},
        },
    }


@pytest.mark.parametrize(
    ("name", "uf", "code", "method"),
    [
        ("São Exemplo", "CE", "2300000", "LITERAL"),
        ("Sa\u0303o Exemplo", "CE", "2300000", "UNICODE"),
        ("SÃO EXEMPLO", "ce", "2300000", "CAIXA"),
        ("  SÃO   EXEMPLO ", " CE ", "2300000", "ESPACOS"),
        ("SAO EXEMPLO", "CE", "2300000", "ACENTUACAO"),
        ("SAO EXEMPLO", "RN", "2400000", "ACENTUACAO"),
    ],
)
def test_geographic_strategies_and_homonyms(name, uf, code, method):
    geography = Geography(
        [
            reference(2300000, "São Exemplo", "CE"),
            reference(2400000, "São Exemplo", "RN", ordinal=2),
        ]
    )
    found, key = geography.resolve(name, uf)
    assert (found.status, found.code, found.method) == ("UNICO", code, method)
    assert geography.rows[key]["data_cadastro"] == date(2026, 12, 4)


@pytest.mark.parametrize(
    ("name", "uf", "expected"),
    [
        ("   ", "CE", "INCOMPLETO"),
        ("X", "", "INCOMPLETO"),
        ("Outro", "CE", "AUSENTE"),
        ("São Exemplo", "CE", "AMBIGUO"),
    ],
)
def test_collisions_and_missing_keys(name, uf, expected):
    geography = Geography(
        [
            reference(2300000, "São Exemplo", "CE"),
            reference(2300001, "Sao Exemplo", "CE", ordinal=2),
        ]
    )
    assert geography.resolve(name, uf)[0].status == expected
    assert geography.collisions["ACENTUACAO"] == 1


def test_fallback_and_inconsistent_regions():
    geography = Geography(
        [
            reference(5101837, "Boa Esperança do Norte", "MT", fallback=True),
            reference(2300001, "Sintético", "CE", other="RN", ordinal=2),
        ]
    )
    found, key = geography.resolve("BOA ESPERANCA DO NORTE", "MT")
    assert found.code == "5101837"
    assert geography.rows[key]["ramo"] == "ALTERNATIVO"
    assert geography.resolve("Sintético", "CE")[0].status == "CONFLITO_REFERENCIA"
    assert geography.resolve("Sintético", "RN")[0].status == "CONFLITO_REFERENCIA"


def test_documented_alias_only_applies_to_literal_and_uf():
    geography = Geography([reference(4317103, "Sant'Ana do Livramento", "RS")])
    args = ("SANTANA DO LIVRAMENTO", "RS")
    assert geography.resolve(*args, alias=False)[0].status == "AUSENTE"
    assert geography.resolve(*args)[0].method == "ALIAS_DOCUMENTAL"
    assert geography.resolve("Santana do Livramento", "RS")[0].status == "AUSENTE"
    assert geography.resolve(args[0], "SC")[0].status == "AUSENTE"
    assert geography.alias_table["version"] == "DEC028-2026-12-05"


def test_alias_disagreement_and_duplicate_dimension_code():
    geography = Geography(
        [
            reference(4317103, "Sant'Ana do Livramento", "RS"),
            reference(4301111, "SANTANA DO LIVRAMENTO", "RS", ordinal=2),
        ]
    )
    assert geography.resolve("SANTANA DO LIVRAMENTO", "RS")[0].status == "AMBIGUO"
    wrong_code = Geography([reference(4301111, "Sant'Ana do Livramento", "RS")])
    assert wrong_code.resolve("SANTANA DO LIVRAMENTO", "RS")[0].status == "AMBIGUO"
    assert Geography([]).resolve("SANTANA DO LIVRAMENTO", "RS")[0].status == (
        "CONFLITO_REFERENCIA"
    )
    duplicate = Geography(
        [reference(2300000, "Um", "CE"), reference(2300000, "Dois", "CE", ordinal=2)]
    )
    assert len(duplicate.rows) == 1
    assert duplicate.resolve("Dois", "CE")[0].status == "CONFLITO_REFERENCIA"


def test_municipal_code_must_be_integer():
    with pytest.raises(SchemaError, match="Identidade"):
        Geography([reference("2300000", "Um", "CE")])
