"""Exercícios sobre argumentos, dados tabulares, arquivos e expressões regulares."""

import os
import re
from decimal import Decimal
from fractions import Fraction
from io import StringIO

import pytest

from fpip.transform.normalize import geographic_search, parse_price


def test_variacao_mensal_de_precos():
    def change(previous, current):
        delta = current - previous
        return delta, None if previous == 0 else delta / previous * 100

    january, february = Decimal("5.00"), Decimal("5.50")
    delta, percent = change(january, february)
    assert delta == Decimal("0.50")
    # O oráculo usa os valores da fixture em centavos, sem reaproveitar o cálculo.
    assert Fraction(percent) == (Fraction(550, 500) - 1) * 100
    assert change(Decimal(0), february) == (Decimal("5.50"), None)


def test_mascara_identificador_com_re_sub():
    pattern = r"(?<!\w)(ID=)[0-9]{2}\.[0-9]{3}\.[0-9]{3}/[0-9]{4}-([0-9]{2})(?!\w)"
    original = "Local: A. ID=00.000.000/0001-91. ID=00X000.000/0001-91. Versão 1.2."
    expected = "Local: A. ID=**.***.***/****-91. ID=00X000.000/0001-91. Versão 1.2."
    assert re.sub(pattern, r"\g<1>**.***.***/****-\g<2>", original) == expected


def test_compreensao_de_localidades():
    original = [" São Luís ", None, " ", "BOA VISTA"]
    normalized = [
        geographic_search(label) if label is not None else None for label in original
    ]
    assert normalized == ["sao luis", None, None, "boa vista"]
    assert len(normalized) == len(original)
    assert original == [" São Luís ", None, " ", "BOA VISTA"]


def test_chave_de_ambiente_ausente(monkeypatch):
    key = "FPIP_F066_VARIAVEL_FICTICIA"
    with monkeypatch.context() as isolated:
        isolated.delenv(key, raising=False)
        assert os.getenv(key) is None
        assert os.getenv(key, "padrão") == "padrão"
        with pytest.raises(KeyError) as missing:
            os.environ[key]
        assert missing.value.args == (key,)
        isolated.setenv(key, "presente")
        assert os.getenv(key, "padrão") == os.environ[key] == "presente"


def test_ajuda(capsys):
    help(parse_price)
    seen = capsys.readouterr().out
    assert "parse_price(raw" in seen and "decimal em texto" in seen


def total(*valores):
    """Soma preços de uma amostra, inclusive quando vazia."""
    return sum(valores, Decimal(0))


def read_options(target, **options):
    """Encaminha parâmetros nomeados do leitor acadêmico."""
    return target(**options)


def aliquota(price, /, *, percent=10):
    """Calcula parcela de um preço sintético com contratos explícitos."""
    return price * Decimal(percent) / 100


def test_argumentos():
    assert total() == 0 and total(Decimal("1.30"), Decimal("2.70")) == 4
    assert read_options(dict, encoding="utf-8", delimiter=";") == {
        "encoding": "utf-8",
        "delimiter": ";",
    }
    assert aliquota(Decimal(20)) == 2
    assert aliquota(Decimal(20), percent=5) == 1
    with pytest.raises(TypeError, match="positional-only"):
        aliquota(price=Decimal(20))
    with pytest.raises(TypeError, match="positional argument"):
        aliquota(Decimal(20), 5)


FACTOR = Decimal(2)


def converter(factor):
    """Fixa um fator em uma função interna, sem alterar o valor de módulo."""

    def convert(value):
        local_amount = value * factor
        return local_amount

    return convert


def test_colecoes_e_escopos():
    record = {"combustivel": "GNV", "preco": 4}
    keys, values, items = record.keys(), record.values(), record.items()
    assert (list(keys), list(values), list(items)) == (
        ["combustivel", "preco"],
        ["GNV", 4],
        [("combustivel", "GNV"), ("preco", 4)],
    )
    record["unidade"] = "BRL/m³"
    assert "unidade" in keys and "BRL/m³" in values and ("unidade", "BRL/m³") in items
    double, triple = converter(FACTOR), converter(3)
    assert (double(4), triple(4), FACTOR) == (8, 12, Decimal(2))


def test_resposta_tabular_e_grafico():
    import pandas as pd
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    sample = StringIO('[{"dia":1,"preco":4},{"dia":2,"preco":5}]')
    df = pd.read_json(sample)
    assert len(df) == 2 and list(df.columns) == ["dia", "preco"]
    selected = df[["preco"]]
    assert list(selected.columns) == ["preco"] and selected["preco"].tolist() == [4, 5]
    fig = Figure()
    canvas = FigureCanvasAgg(fig)
    axes = fig.subplots()
    df.plot(x="dia", y="preco", ax=axes)
    axes.set_ylabel("BRL/L")
    canvas.draw()
    assert axes.get_xlabel() == "dia" and axes.get_ylabel() == "BRL/L"
    line = axes.lines[0]
    assert list(line.get_xdata()) == [1, 2] and list(line.get_ydata()) == [4, 5]


def test_diretorio_e_dotenv(tmp_path, monkeypatch):
    from dotenv import load_dotenv

    folder = tmp_path / "amostra vazia"
    assert not folder.exists()
    folder.mkdir()
    assert folder.is_dir()
    folder.rmdir()
    assert not folder.exists()
    dotenv = tmp_path / ".env"
    dotenv.write_text("FPIP_DEMO_LOCAL=sintetico\n", encoding="utf-8")
    monkeypatch.delenv("FPIP_DEMO_LOCAL", raising=False)
    assert load_dotenv(dotenv_path=dotenv)
    monkeypatch.setenv("FPIP_DEMO_LOCAL", "precedencia")
    load_dotenv(dotenv_path=dotenv, override=False)
    assert os.environ["FPIP_DEMO_LOCAL"] == "precedencia"
    assert load_dotenv(dotenv_path=dotenv, override=True)
    assert os.environ["FPIP_DEMO_LOCAL"] == "sintetico"


ADDRESS = re.compile(
    r"^(?P<nome>[^;]+);\s*(?P<rua>[^,]+),\s*(?P<numero>\d+);\s*"
    r"(?P<cidade>[^/]+)/(?P<uf>[A-Z]{2})(?:\s+(?P<cep>\d{5}-?\d{3}))?$"
)


def address_fields(address):
    """Separa campos delimitados em uma amostra inteiramente fictícia."""
    match = ADDRESS.fullmatch(address)
    if not match:
        raise ValueError("Endereço da fixture fora do formato.")
    fields = match.groupdict()
    if fields["cep"]:
        fields["cep"] = fields["cep"].replace("-", "")
    return fields


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "Pessoa Um; Rua A, 2; Cidade A/CE 01234-567",
            ("Pessoa Um", "Rua A", "2", "Cidade A", "CE", "01234567"),
        ),
        (
            "Pessoa Dois; Avenida São Teste, 100; Cidade B/RN",
            ("Pessoa Dois", "Avenida São Teste", "100", "Cidade B", "RN", None),
        ),
    ],
)
def test_endereco(text, expected):
    assert tuple(address_fields(text).values()) == expected
    with pytest.raises(ValueError, match="fora do formato"):
        address_fields("sem estrutura")


def test_expressoes_regulares():
    assert re.findall(r"[0-9]{2,4}", "item 12 teste 7 valor 654") == ["12", "654"]
    assert re.findall(r"\d+", "item sem número") == []
    line = "tipo GNV agora"
    assert re.match(r"\bGNV\b", line) is None
    assert re.search(r"\bGNV\b", line).span() == (5, 8)
    assert re.search(r"\bGNV\b", "GNVR") is None
    assert re.findall(r"\d\w\s\D\W\S", "1A B!X") == ["1A B!X"]
    assert re.findall(r"\d\w\s\D\W\S", "X1 B!Y") == []
    raw = re.compile(r"^[A-Z]{2}\.\d{2}$")
    assert raw.pattern == "^[A-Z]{2}\\.\\d{2}$"
    assert raw.fullmatch("CE.01") and raw.fullmatch("CE-01") is None
    assert geographic_search("  São Luís  ") == "sao luis"
    assert geographic_search("   ") is None


@pytest.mark.parametrize(
    ("row", "reasons"),
    [
        ({}, {"AUSENTE"}),
        ({"preco": None}, {"NULO"}),
        ({"preco": True}, {"TIPO"}),
        ({"preco": "5"}, {"TIPO"}),
        ({"preco": -1}, {"LIMITE"}),
        ({"preco": 0}, {"LIMITE"}),
        ({"preco": 1}, set()),
    ],
)
def test_qualidade_por_registro(row, reasons):
    def diagnoses(record):
        if "preco" not in record:
            return {"AUSENTE"}
        value = record["preco"]
        if value is None:
            return {"NULO"}
        if type(value) is not int:
            return {"TIPO"}
        return {"LIMITE"} if value < 1 else set()

    assert diagnoses(row) == reasons
