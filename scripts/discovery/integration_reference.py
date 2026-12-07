"""Referências em memória para os experimentos F02.4."""

import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, localcontext
from fractions import Fraction
from math import prod

from profile_snapshots import branch


STAGES = ("exact", "nfc", "casefold", "whitespace", "accents", "separators", "documented_alias")
ALIAS_KEY = ("RS", "SANTANA DO LIVRAMENTO")
ALIAS_ID = 4317103
ALIAS_SOURCE = "https://www.gov.br/receitafederal/dados/municipios.csv/view"


def spellings(value):
    nfc = unicodedata.normalize("NFC", value)
    case = nfc.casefold()
    spaces = " ".join(case.split())
    plain = "".join(c for c in unicodedata.normalize("NFD", spaces) if not unicodedata.combining(c))
    separated = " ".join(re.sub("[-'’‐‑]", " ", plain).split())
    return (value, nfc, case, spaces, plain, separated)


def geography(rows):
    indexes = [defaultdict(set) for _ in STAGES[:-1]]
    names = {}
    regions = {}
    paths = Counter()
    fallback = []
    for row in rows:
        main = branch(row, "microrregiao", "mesorregiao", "UF")
        other = branch(row, "regiao-imediata", "regiao-intermediaria", "UF")
        if main and other and main != other:
            raise ValueError(f"Ramos IBGE divergentes para {row['id']}")
        uf = main or other
        region = uf["regiao"]
        if not all((row["nome"], uf["id"], uf["nome"], uf["sigla"], region["id"], region["nome"], region["sigla"])):
            raise ValueError("Hierarquia incompleta")
        code = row["id"]
        if code in names:
            raise ValueError(f"Código IBGE duplicado {code}")
        sigla = uf["sigla"]
        names[code] = (sigla, row["nome"])
        if sigla in regions and regions[sigla] != region["sigla"]:
            raise ValueError("Região conflitante")
        regions[sigla] = region["sigla"]
        paths["both" if main and other else "main_only" if main else "alternative_only"] += 1
        if not main:
            fallback.append({"code": code, "name": row["nome"], "uf": uf, "main_null": row["microrregiao"] is None})
        for index, state, name in zip(indexes, spellings(sigla), spellings(row["nome"])):
            index[state, name].add(code)
    collisions = {stage: [{"key": list(k), "codes": sorted(v)} for k, v in index.items() if len(v) > 1]
                  for stage, index in zip(STAGES, indexes)}
    collisions[STAGES[-1]] = list(collisions["separators"])
    if names.get(ALIAS_ID) != ("RS", "Sant'Ana do Livramento"):
        raise ValueError("Destino do alias documental divergente")
    return indexes, names, regions, {"rows": len(rows), "unique_ids": len(names), "paths": dict(paths),
                                    "divergences": [], "fallback": fallback, "reference_collisions": collisions}


def resolve(key, indexes):
    uf, name = key
    matches = [sorted(index.get((s, n), ())) for index, s, n in zip(indexes, spellings(uf), spellings(name))]
    final = matches[-1]
    if key == ALIAS_KEY:
        final = sorted(set(final) | {ALIAS_ID})
    return matches + [final]


def economic_reference(rows):
    rates = {}
    for row in rows:
        date = datetime.strptime(row["data"], "%d/%m/%Y")
        month = date.strftime("%Y-%m")
        rate = Decimal(row["valor"])
        if date.day != 1 or month in rates or not rate.is_finite() or rate <= -100:
            raise ValueError("Referência SGS inválida ou duplicada")
        rates[month] = rate
    months = sorted(rates)
    expected = [f"{year}-{m:02}" for year, end in [(2025, 12), (2026, 6)] for m in range(1, end + 1)]
    if months != expected:
        raise ValueError("Competências divergentes do recorte")
    # Percurso reverso decimal e verificação independente por produto racional em ordem direta.
    with localcontext() as ctx:
        ctx.prec = 100
        factor = Decimal(1)
        table = []
        for i in reversed(range(len(months))):
            month = months[i]
            included = months[i + 1:]
            check = prod((1 + Fraction(rates[k]) / 100 for k in included), start=Fraction(1))
            if Fraction(factor) != check:
                raise ArithmeticError("Fator divergente do produto racional")
            table.append({"month": month, "rate_pct": str(rates[month]), "included_months": included,
                          "factor": str(factor), "fraction_check": True})
            factor *= 1 + rates[month] / 100
        example = Decimal("100") * (1 + Decimal("-0.11") / 100) * (1 + Decimal("0.48") / 100)
        if example != Decimal("100.369472") or table[0]["factor"] != "1":
            raise ArithmeticError("Falha no exemplo controlado")
        return {"base": months[-1], "method": "produto (t,T], taxa mensal percentual, Decimal precisão 100",
                "rows": list(reversed(table)), "independent_check": "produto direto de frações exatas",
                "synthetic_examples": {"base_100": "100", "january_2025_100": str(100 * Decimal(table[-1]["factor"])),
                                       "july_to_september_2025_100": str(example)}}
