"""Executar na raiz do FPIP com Python -B -E. Saídas agregadas exclusivas da F02.4."""

import csv
import hashlib
import io
import re
import sys
import time
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from statistics import mean, median

from anp_profile import parse_date
from integration_reference import ALIAS_SOURCE, STAGES, economic_reference, geography, resolve
from profile_snapshots import load_json, process_memory, sha256, write_report


REPORTS = Path("reports/discovery")
UNIT = {"R$ / litro": "BRL/L", "R$ / m3": "BRL/m³", "R$ / m³": "BRL/m³"}


def verify(files):
    if Counter(f["source"] for f in files) != {"ANP": 3, "IBGE": 1, "BCB": 1}:
        raise ValueError("Composição inesperada do manifesto")
    checked = {}
    for item in files:
        path = Path(item["path"])
        digest = sha256(path)
        if digest != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise ValueError(f"Integridade divergente em {path.name}")
        checked[item["path"]] = digest
    return checked


def rate(n, total):
    return 100 * n / total if total else None


def geo_metrics(counts, resolutions, stage):
    rows, keys = Counter(), Counter()
    for key, count in counts.items():
        if not all(s.strip() for s in key):
            rows["missing"] += count
            continue
        options = resolutions[key][stage]
        status = ("unmatched", "unique", "ambiguous")[min(2, len(options))]
        rows[status] += count
        keys[status] += 1
    eligible = sum(keys_status for k, keys_status in rows.items() if k != "missing")
    distinct = sum(keys.values())
    return {"eligible": eligible, "missing_nonempty": rows["missing"], "unique": rows["unique"],
            "unmatched": rows["unmatched"], "ambiguous": rows["ambiguous"], "distinct": distinct,
            "distinct_unique": keys["unique"], "distinct_unmatched": keys["unmatched"],
            "distinct_ambiguous": keys["ambiguous"], "row_match_pct": rate(rows["unique"], eligible),
            "key_match_pct": rate(keys["unique"], distinct)}


def summaries(counts, empties, resolutions, regions):
    groups = {"BR": counts, "NE": Counter({k: n for k, n in counts.items() if regions.get(k[0]) == "NE"})}
    for uf in sorted(set(regions) | {k[0] for k in counts}):
        groups["UF_" + (uf or "absent")] = Counter({k: n for k, n in counts.items() if k[0] == uf})
    result = {}
    for group, subset in groups.items():
        empty = empties if group == "BR" else 0
        result[group] = {"nonempty": subset.total(), "empty": empty, "csv": subset.total() + empty,
                         "missing_including_empty": sum(n for key, n in subset.items() if not all(s.strip() for s in key)) + empty,
                         "stages": {s: geo_metrics(subset, resolutions, i) for i, s in enumerate(STAGES)}}
    return result


def left_lookup(ordinal, candidates):
    """Uma saída por origem, inclusive quando a referência está ausente ou ambígua."""
    if len(candidates) == 1:
        return ordinal, "unique", candidates[0]
    return ordinal, "ambiguous" if candidates else "unmatched", None


def assess_archive(item, header, regions, lookup, monthly_ref, weights, pair_counts):
    start = time.perf_counter()
    first, last = item["period"]
    counts, geo_counts, month_counts, duplicates = Counter(), Counter(), Counter(), Counter()
    keys, raw_variants, price_variants = {}, defaultdict(set), defaultdict(set)
    changes, unit_products, brand_forms = Counter(), Counter(), defaultdict(set)
    station_day, city_month = defaultdict(int), defaultdict(int)
    before, after_geo, after_month = (hashlib.sha256() for _ in range(3))
    with zipfile.ZipFile(item["path"]) as archive:
        member, = archive.namelist()
        with archive.open(member) as binary, io.TextIOWrapper(binary, encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, delimiter=";", strict=True)
            if next(reader) != header:
                raise ValueError("Cabeçalho inesperado")
            for ordinal, row in enumerate(reader, 2):
                if len(row) != len(header):
                    raise ValueError(f"Largura irregular no registro {ordinal}")
                region, uf, city, _, tax, _, _, _, _, cep, prod, raw_day, sale, cost, raw_unit, brand = row
                counts["csv"] += 1
                if not any(cell.strip() for cell in row):
                    counts["empty"] += 1
                    continue
                counts["nonempty"] += 1
                token = ordinal.to_bytes(8, "big")
                before.update(token)
                key = (uf, city)
                geo_counts[key] += 1
                options = lookup(key)[-1] if all(s.strip() for s in key) else []
                geo_ordinal, geo_status, geo_id = left_lookup(ordinal, options)
                counts["geo_emitted"] += 1
                counts["geo_" + geo_status] += 1
                after_geo.update(geo_ordinal.to_bytes(8, "big"))
                if geo_id is not None and regions[uf] != region:
                    counts["region_disagreement"] += 1
                day = parse_date(raw_day.strip())
                month = day.isoformat()[:7] if day else None
                if day and not first <= month <= last:
                    raise ValueError("Data fora da partição semestral")
                if day:
                    counts["valid_dates"] += 1
                    month_counts[month] += 1
                else:
                    counts["invalid_dates" if raw_day.strip() else "missing_dates"] += 1
                monthly_ordinal, monthly_status, rate_row = left_lookup(ordinal, monthly_ref.get(month, ()))
                counts["monthly_emitted"] += 1
                counts["monthly_" + monthly_status] += 1
                if rate_row is not None and rate_row["month"] != month:
                    raise ValueError("Competência recebida divergente")
                after_month.update(monthly_ordinal.to_bytes(8, "big"))
                cnpj = re.sub(r"[./\s-]", "", tax)
                postal = cep.strip().replace("-", "")
                product = " ".join(prod.upper().split())
                label = " ".join(brand.upper().split())
                brand_forms[label].add(brand)
                unit = UNIT.get(raw_unit)
                changes["cnpj_changed"] += cnpj != tax
                changes["cep_changed"] += postal != cep
                changes["cep_invalid"] += not bool(re.fullmatch("[0-9]{8}", postal))
                changes["product_changed"] += product != prod
                changes["brand_changed"] += label != brand
                changes["uf_changed"] += uf != uf.strip().upper()
                unit_products[product, raw_unit, unit] += 1
                if not (re.fullmatch("[0-9]{14}", cnpj) and day and product and unit):
                    counts["incomplete_key_nonempty"] += 1
                    continue
                canonical = (sys.intern(cnpj), day, sys.intern(product), unit)
                raw_key = (sys.intern(tax), sys.intern(prod), day, sys.intern(raw_unit))
                prices = (Decimal(sale.replace(",", ".")) if sale.strip() else None,
                          Decimal(cost.replace(",", ".")) if cost.strip() else None)
                if canonical in keys:
                    original_key, original_prices = keys[canonical]
                    duplicates[canonical] += 1
                    raw_variants[canonical].update((original_key, raw_key))
                    price_variants[canonical].update((original_prices, prices))
                else:
                    keys[canonical] = (raw_key, prices)
                if geo_id is not None and product in ("GASOLINA", "ETANOL") and unit == "BRL/L" and prices[0] is not None:
                    bit = 1 if product == "GASOLINA" else 2
                    station_day[geo_id, canonical[0], day] |= bit
                    city_month[geo_id, month] |= bit
                    if product == "GASOLINA":
                        bucket = weights[month, uf, geo_id]
                        bucket[0] += 1
                        bucket[1] += prices[0]
    for level, masks in (("station_day", station_day), ("city_month", city_month)):
        pair_counts[level].update(masks.values())
    if before.digest() != after_geo.digest() or before.digest() != after_month.digest():
        raise ValueError("Sequência dos identificadores de origem divergente")
    for name in ("empty", "geo_unique", "geo_unmatched", "geo_ambiguous", "monthly_unique", "monthly_unmatched",
                 "monthly_ambiguous", "missing_dates", "invalid_dates", "region_disagreement", "incomplete_key_nonempty"):
        counts.setdefault(name, 0)
    if counts["nonempty"] != counts["geo_emitted"] or counts["nonempty"] != counts["monthly_emitted"]:
        raise ValueError("Cardinalidade de saída incompatível")
    audit = {"counts": dict(counts), "month_counts": dict(sorted(month_counts.items())),
             "nonempty_ordinal_sha256_input": before.hexdigest(), "geo_output": after_geo.hexdigest(),
             "monthly_output": after_month.hexdigest(), "normalization": dict(changes),
             "distinct_keys": len(keys), "duplicate_groups": len(duplicates), "excess": duplicates.total(),
             "rows_in_duplicate_groups": len(duplicates) + duplicates.total(),
             "new_collision_groups": sum(len(v) > 1 for v in raw_variants.values()),
             "price_conflict_groups": sum(len(v) > 1 for v in price_variants.values()),
             "brand_normalization_merges": {k: sorted(v) for k, v in brand_forms.items() if len(v) > 1},
             "products_units": [[*k, v] for k, v in sorted(unit_products.items())],
             "seconds": time.perf_counter() - start}
    return geo_counts, audit


def weight_comparison(weights, regions):
    collected = defaultdict(list)
    for (month, uf, _), bucket in weights.items():
        for scope, include in (("BR", True), ("NE", regions[uf] == "NE"), ("CE", uf == "CE")):
            if include:
                collected[scope, month].append(bucket)
    result = []
    for (scope, month), buckets in sorted(collected.items()):
        nums = [n for n, _ in buckets]
        pooled = sum(s for _, s in buckets) / sum(nums)
        equal = mean(s / n for n, s in buckets)
        result.append({"scope": scope, "month": month, "municipalities": len(nums), "rows": sum(nums),
                       "min_n": min(nums), "median_n": median(nums), "max_n": max(nums),
                       "observation_mean": str(pooled), "equal_municipality_mean": str(equal),
                       "difference": str(pooled - equal)})
    return result


def main():
    start = time.perf_counter()
    files = load_json(REPORTS / "acquisition_manifest.json")["files"]
    integrity = verify(files)
    profile = load_json(REPORTS / "anp_profile.json")
    prior = {a["path"]: a for a in profile["archives"]}
    sources = {f["source"]: Path(f["path"]) for f in files}
    indexes, names, regions, geo = geography(load_json(sources["IBGE"]))
    factors = economic_reference(load_json(sources["BCB"]))
    monthly_ref = {r["month"]: [r] for r in factors["rows"]}
    months = set(monthly_ref)
    lookup = lru_cache(maxsize=None)(lambda key: resolve(key, indexes))
    joint, audits, groups = {}, {}, {}
    all_counts, total_empty = Counter(), 0
    weights = defaultdict(lambda: [0, Decimal(0)])
    pairs = defaultdict(Counter)
    previous_end = ""
    for item in sorted((f for f in files if f["source"] == "ANP"), key=lambda f: f["period"]):
        first, last = item["period"]
        if first <= previous_end:
            raise ValueError("Partições se sobrepõem")
        previous_end = last
        period = first[:4] + (".1" if first.endswith("01") else ".2")
        baseline = prior[item["path"]]
        counts, audit = assess_archive(item, baseline["header"], regions, lookup, monthly_ref, weights, pairs)
        audit["exact_rows_from_verified_profile"] = baseline["duplicates"]["exact_row"]
        structural = audit["counts"]
        empty = structural.get("empty", 0)
        if structural["csv"] != baseline["record_counts"]["structurally_valid"] or structural["csv"] != counts.total() + empty:
            raise ValueError("Totais incompatíveis com o perfil")
        prior_counts = Counter()
        prior_months = Counter()
        for d in baseline["distribution"]:
            prior_counts[d["uf"], d["municipality"]] += d["count"]
            prior_months[d["month"]] += d["count"]
        if counts + Counter({("", ""): empty}) != prior_counts or Counter(audit["month_counts"]) + Counter({"": empty}) != prior_months:
            raise ValueError("Distribuições incompatíveis com o perfil")
        joint[period], audits[period] = counts, audit
        all_counts.update(counts)
        total_empty += empty
    resolutions = {k: lookup(k) for k in all_counts if all(s.strip() for s in k)}
    for period, counts in joint.items():
        groups[period] = summaries(counts, audits[period]["counts"].get("empty", 0), resolutions, regions)
    groups["all"] = summaries(all_counts, total_empty, resolutions, regions)
    ledger = []
    for k, stages in sorted(resolutions.items()):
        ledger.append({"uf": k[0], "original": k[1], "by_semester": {p: c[k] for p, c in joint.items()},
                       "candidates_by_stage": dict(zip(STAGES, stages)),
                       "final_names": [names[code][1] for code in stages[-1]]})
    if verify(files) != integrity:
        raise ValueError("Originais divergentes ao final")
    result = {"phase": "F02.4", "python": sys.version.split()[0], "sha256_before_and_after": integrity,
              "ibge": geo, "alias_evidence": ALIAS_SOURCE, "geography": groups, "municipal_keys": ledger,
              "semester_audits": audits, "weighting_gasolina_brl_l": weight_comparison(weights, regions),
              "ethanol_gasoline_pairs": {k: {"only_gasoline": c[1], "only_ethanol": c[2], "both": c[3]} for k, c in pairs.items()},
              "monthly_reference": {"rows": len(months), "duplicates": 0, "missing": sorted(months - set().union(*(a["month_counts"] for a in audits.values())))},
              "timing_scope": "leitura, duas verificações, ensaios e montagem de resultados, antes da gravação",
              "seconds": time.perf_counter() - start, "memory": process_memory()}
    write_report(REPORTS / "ipca_factors_exploratory.json", factors)
    write_report(REPORTS / "integration_metrics.json", result)
    print(result["seconds"], result["memory"])


if __name__ == "__main__":
    main()
