"""Oráculos independentes de RB-010, RB-013, RB-014 e RB-016."""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal, localcontext

import pytest

from fpip.transform.indicators import (
    BRASIL,
    OBSERVATIONS,
    PriceGroup,
    Prices,
    territories,
)
from fpip.transform.pairs import Pairs
from fpip.transform.reconcile import QualityMonth

DAY = date(2025, 1, 1)
MONTH = "2025-01"
CITY = "2300000"


def record(
    amount,
    *,
    city=CITY,
    product="GASOLINA",
    brand="Bandeira A",
    day=DAY,
    real=None,
    unit="BRL/L",
    bad_price=False,
):
    """Uma projeção sintética do histórico com estados controlados."""
    return {
        "produto": product,
        "cod_municipio": city,
        "regiao": "NE",
        "uf": "CE",
        "unidade": unit,
        "venda": Decimal(amount) if amount is not None else None,
        "venda_real": Decimal(real) if real is not None else None,
        "dia": day,
        "Bandeira": brand,
        "atributos_divergentes": [],
        "contribuinte_preco": not bad_price,
        "disposicao": "REPRESENTANTE",
        "elegibilidades": {
            "preco": {"estado": "INELEGIVEL" if bad_price else "ELEGIVEL"},
            "correcao": {"estado": "ELEGIVEL" if real is not None else "INELEGIVEL"},
            "geografia": {"estado": "ELEGIVEL" if city else "INELEGIVEL"},
            "bandeira": {"estado": "ELEGIVEL" if brand.strip() else "INELEGIVEL"},
            "pareamento": {
                "estado": "INELEGIVEL" if bad_price else "PENDENTE_CONTRAPARTE"
            },
        },
    }


def test_observation_and_municipal_means_use_complete_groups_and_type7():
    cube = Prices(2)
    for value, city, real in ((2, CITY, 4), (4, CITY, 8), (10, "2300001", 20)):
        row = record(value, city=city, real=real)
        cube.add(row, territories(row), "p1")
    table = cube.price_rows("test", MONTH)
    by_key = {
        (r["nivel"], r["medida"], r["ponderacao"]): r
        for r in table
        if r["nivel"] != "MUNICIPIO"
    }
    for level in ("BRASIL", "REGIAO", "UF"):
        nominal = by_key[level, "nominal", OBSERVATIONS]
        assert nominal["media"] == Decimal("5.33333333")
        assert nominal["mediana"] == Decimal(4)
        assert (nominal["minimo"], nominal["maximo"]) == (Decimal(2), Decimal(10))
        assert (nominal["q1"], nominal["q3"], nominal["iqr"]) == (
            Decimal(3),
            Decimal(7),
            Decimal(4),
        )
        with localcontext(prec=45, rounding=ROUND_HALF_UP):
            assert nominal["desvio_pop"] == (Decimal(104).sqrt() / 3).quantize(
                Decimal("0.00000001")
            )
        assert nominal["denominador"] == 3
        assert nominal["n_municipios"] == 2
        weighted = by_key[level, "nominal", "municipios_peso_igual"]
        assert weighted["media"] == Decimal("6.5")
        assert weighted["mediana"] is None and weighted["denominador"] == 2
        assert weighted["n_obs"] == 3
        assert by_key[level, "real", OBSERVATIONS]["media"] == Decimal("10.66666667")
    assert by_key["UF", "nominal", OBSERVATIONS]["baixo_suporte"]


def test_brands_units_empty_real_and_national_use_without_reference():
    cube = Prices(3)
    for row, station in (
        (record("3.777", brand="Marca"), "p1"),
        (record(4, brand=" MARCA "), "p1"),
        (record(5, city=None, brand=" "), None),
        (record(8, product="GNV", unit="BRL/m³"), "p2"),
        (record(9, product="DIESEL", bad_price=True), "p2"),
        (record(6, day=None), "p3"),
    ):
        cube.add(row, territories(row), station)
    nominal = [
        r
        for r in cube.price_rows("test", MONTH)
        if r["nivel"] == "BRASIL" and r["ponderacao"] == OBSERVATIONS
    ]
    gas = next(
        r for r in nominal if r["produto"] == "GASOLINA" and r["medida"] == "nominal"
    )
    assert (gas["n_obs"], gas["n_postos"], gas["n_municipios"]) == (3, 1, 1)
    assert gas["media"] == Decimal("4.25900000")
    gnv = next(r for r in nominal if r["produto"] == "GNV" and r["medida"] == "nominal")
    assert (gnv["n_obs"], gnv["unidade"], gnv["iqr"], gnv["desvio_pop"]) == (
        1,
        "BRL/m³",
        0,
        0,
    )
    empty = next(
        r for r in nominal if r["produto"] == "GASOLINA" and r["medida"] == "real"
    )
    assert (
        empty["denominador"] == 0 and empty["media"] is None and empty["baixo_suporte"]
    )
    labels = {
        r["bandeira"]
        for r in cube.brand_rows("test", MONTH)
        if r["produto"] == "GASOLINA"
    }
    assert labels == {"Marca", " MARCA "}


@pytest.mark.parametrize(
    "n,stations,low", [(9, 3, True), (10, 2, True), (10, 3, False), (0, 0, True)]
)
def test_support_boundaries_for_prices_and_pairs(n, stations, low):
    prices, pairs = Prices(2), Pairs()
    observed = record(4, bad_price=not n)
    for i in range(n or 1):
        day = date(2025, 1, i + 1)
        observed["dia"] = day
        station = f"p{i % stations}" if stations else None
        prices.add(observed, territories(observed), station)
        if n:
            for product, amount in (("ETANOL", 2), ("GASOLINA", 4)):
                row = record(amount, day=day, product=product)
                pairs.add(row, territories(row), station)
        else:
            row = record(2, day=day, product="ETANOL")
            pairs.add(row, territories(row), "orfa")
    price = next(
        r
        for r in prices.price_rows("test", MONTH)
        if r["medida"] == "nominal" and r["ponderacao"] == OBSERVATIONS
    )
    assert (price["n_obs"], price["baixo_suporte"]) == (n, low)
    primary = next(r for r in pairs.rows("test", MONTH) if r["nivel"] == "BRASIL")
    assert (primary["n_pares"], primary["postos_pares"], primary["baixo_suporte"]) == (
        n,
        stations,
        low,
    )
    if n == 0:
        assert primary["razao"] is None and primary["orfas_etanol"] == 1
        assert price["media"] is None


def test_pair_estimands_have_distinct_denominators_and_analytic_percent():
    pairs = Pairs()
    for index, (ethanol, gasoline) in enumerate(((2, 4), (6, 8))):
        for product, value in (("ETANOL", ethanol), ("GASOLINA", gasoline)):
            row = record(value, product=product)
            pairs.add(row, territories(row), f"p{index}")
    ignored = record(9, product="GASOLINA ADITIVADA")
    pairs.add(ignored, territories(ignored), "p3")
    ignored = record(9, product="GASOLINA", unit="BRL/m³")
    pairs.add(ignored, territories(ignored), "p3")
    table = pairs.rows("test", MONTH)
    main = next(r for r in table if r["nivel"] == "BRASIL")
    municipal = next(r for r in table if r["estimando"] == "municipio_mes")
    assert (main["razao"], main["percentual"], main["n_pares"]) == (
        Decimal("0.625"),
        Decimal("62.5"),
        2,
    )
    assert municipal["razao"] == Decimal("0.666666666666667")
    assert municipal["n_etanol"] == municipal["n_gasolina"] == 2
    assert (municipal["media_etanol"], municipal["media_gasolina"]) == (
        Decimal(4),
        Decimal(6),
    )
    assert pairs.reconciliation()["candidatas_etanol"] == 2


def test_pair_conflicts_invalid_denominator_date_and_cross_territory():
    pairs = Pairs()
    for station, product, value, city, day in (
        ("cross", "GASOLINA", 4, CITY, DAY),
        ("cross", "ETANOL", 2, "2300001", DAY),
        ("mult", "ETANOL", 2, CITY, DAY),
        ("mult", "ETANOL", 3, CITY, DAY),
        ("mult", "GASOLINA", 6, CITY, DAY),
        ("zero", "GASOLINA", 0, CITY, DAY),
        ("zero", "ETANOL", 3, CITY, DAY),
        ("date", "ETANOL", 3, CITY, DAY),
        ("date", "GASOLINA", 6, CITY, date(2025, 1, 2)),
        ("copy", "GASOLINA", 6, CITY, DAY),
    ):
        row = record(
            value, product=product, city=city, day=day, bad_price=station == "copy"
        )
        if station == "copy":
            row["disposicao"] = "DUPLICATA_EXATA"
        pairs.add(row, territories(row), station)
    result = pairs.rows("test", MONTH)
    national = next(r for r in result if (r["nivel"], r["territorio"]) == BRASIL)
    assert national["n_pares"] == 1 and national["ambiguas_etanol"] == 2
    assert national["impedidas_etanol"] == 1 and national["orfas_etanol"] == 1
    assert national["orfas_gasolina"] == 1 and national["fora_recorte_etanol"] == 0
    town = next(
        r for r in result if r["territorio"] == CITY and r["estimando"] == "posto_dia"
    )
    assert town["n_pares"] == 0 and town["fora_recorte_gasolina"] == 1
    assert pairs.reconciliation()["inelegiveis_gasolina"] == 2


def test_stats_with_repetitions_and_decimal_half_up():
    group = PriceGroup()
    group.add(100_000_000, None, None, DAY)
    group.add(100_000_001, None, None, DAY)
    stats, internal = group.summary(8)
    assert internal == Decimal("1.000000005")
    assert stats["media"] == stats["mediana"] == Decimal("1.00000001")
    assert stats["desvio_pop"] == Decimal("0.00000001")


def test_iqr_reconciliation_by_uf_keeps_unlinked_signals_and_one_incidence():
    quality = QualityMonth()
    for city in (CITY, None):
        row = record(9, city=city)
        row.update(
            estado_geo="UNICO" if city else "AUSENTE",
            estado_tempo="UNICO",
            sinal_iqr=True,
            motivos=["IQR", "IQR"],
        )
        quality.add(row, territories(row), "p1")
    metrics = quality.rows("test", MONTH, {BRASIL: 3})
    national = next(r for r in metrics if r["metrica"] == "incidencias")
    assert national["numerador"] == national["denominador"] == 2
    groups = {
        r["territorio"]: (r["numerador"], r["denominador"])
        for r in metrics
        if r["metrica"] == "sinais_iqr_por_uf"
    }
    assert groups == {"CE": (1, 1), "SEM_INFORMACAO": (1, 1)}
