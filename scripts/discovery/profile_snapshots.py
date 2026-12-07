"""Perfilamento exploratório F02.3. Uso: python -B scripts/discovery/profile_snapshots.py."""

import argparse
import ctypes
import hashlib
import json
import re
import sys
import time
import tracemalloc
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from anp_profile import canonical_label, cross_results, price_stats, profile_archive


OUTPUTS = ("anp_profile.json", "ibge_profile.json", "bcb_profile.json", "profiling_summary.json")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def load_json(path):
    with path.open("r",encoding="utf-8-sig") as stream:
        return json.load(stream)


def process_memory():
    """Windows working set do processo, incluindo memória além do tracemalloc."""
    if sys.platform != "win32":
        return None

    class Counters(ctypes.Structure):
        _fields_ = [("cb",ctypes.c_ulong),("faults",ctypes.c_ulong)] + [
            (name,ctypes.c_size_t) for name in (
                "peak_rss","rss","peak_paged","paged","peak_nonpaged","nonpaged","pagefile","peak_pagefile",
            )
        ]

    get_process = ctypes.windll.kernel32.GetCurrentProcess
    get_process.restype = ctypes.c_void_p
    measure = ctypes.windll.psapi.GetProcessMemoryInfo
    measure.argtypes = (ctypes.c_void_p,ctypes.POINTER(Counters),ctypes.c_ulong)
    result = Counters()
    result.cb = ctypes.sizeof(result)
    if not measure(get_process(),ctypes.byref(result),result.cb):
        return None
    return {"working_set_bytes":result.rss,"peak_working_set_process_lifetime_bytes":result.peak_rss}


def measured(function,*args):
    tracemalloc.reset_peak()
    base,_ = tracemalloc.get_traced_memory()
    start = time.perf_counter()
    result = function(*args)
    elapsed = time.perf_counter()-start
    _,peak = tracemalloc.get_traced_memory()
    rows = result.get("records",result.get("record_counts",{}).get("structurally_valid",0))
    result["metrics"] = {
        "seconds":elapsed,"records_per_second":rows/elapsed if rows else None,
        "tracemalloc_baseline_bytes":base,"tracemalloc_peak_bytes":peak,
        "tracemalloc_peak_above_baseline_bytes":max(0,peak-base),
        "process_memory_at_end":process_memory(),
    }
    return result


def path_fields(rows):
    types = defaultdict(Counter)
    distinct = defaultdict(set)
    blank = Counter()

    def scan(obj, prefix):
        for key,value in obj.items():
            name = f"{prefix}.{key}"
            types[name][type(value).__name__] += 1
            if value is not None:
                distinct[name].add(json.dumps(value,ensure_ascii=False,sort_keys=True))
            if isinstance(value,str) and not value.strip():
                blank[name] += 1
            if isinstance(value,dict):
                scan(value,name)

    for row in rows:
        scan(row,"$")
    return [{
        "path":path,"types":dict(c),"null":c["NoneType"],
        "missing_path":len(rows)-sum(c.values()), "blank_strings":blank[path],
        "distinct_non_null":len(distinct[path]),
        "missing_or_null_pct":100*(len(rows)-sum(c.values())+c["NoneType"]+blank[path])/len(rows),
    } for path,c in sorted(types.items())]


def branch(record,*keys):
    for key in keys:
        record = record.get(key) if isinstance(record,dict) else None
    return record if isinstance(record,dict) else {}


def count_duplicates(values):
    groups = Counter(values)
    return {"groups":sum(n>1 for n in groups.values()),
            "rows_in_groups":sum(n for n in groups.values() if n>1),
            "excess_rows":sum(n-1 for n in groups.values() if n>1)}


def profile_ibge(path,metadata):
    rows = load_json(path)
    if not isinstance(rows,list) or not rows or any(not isinstance(r,dict) for r in rows):
        raise ValueError("IBGE: esperado array de objetos")
    fields = path_fields(rows)
    uf_counts, region_counts, path_counts = Counter(),Counter(),Counter()
    ids,names,exact_pairs,normalized_pairs = [],[],[],[]
    alternatives, divergences, fortaleza = [],[],[]
    for r in rows:
        identifier,name = r.get("id"),r.get("nome")
        ids.append(identifier)
        names.append(name)
        main = branch(r,"microrregiao","mesorregiao","UF")
        alternate = branch(r,"regiao-imediata","regiao-intermediaria","UF")
        if main and alternate:
            path_counts["both"] += 1
            if main != alternate:
                divergences.append({"id":identifier,"name":name,
                                    "uf_id_differs":main.get("id")!=alternate.get("id"),
                                    "region_differs":main.get("regiao")!=alternate.get("regiao")})
        elif main:
            path_counts["main_only"] += 1
        elif alternate:
            path_counts["alternative_only"] += 1
            alternatives.append({"id":identifier,"name":name,
                                 "microrregiao_is_null":r.get("microrregiao") is None,
                                 "uf":alternate.get("sigla"),
                                 "region":branch(alternate,"regiao").get("nome")})
        else:
            path_counts["unresolved"] += 1
        uf = main or alternate
        state = uf.get("sigla") or ""
        region = branch(uf,"regiao").get("nome") or ""
        uf_counts[state] += 1
        region_counts[region] += 1
        exact_pairs.append((name,state))
        normalized_pairs.append((canonical_label(name or ""),state))
        if identifier==2304400:
            fortaleza.append({"id":identifier,"name":name,"uf":state,"region":region})
    return {
        "records":len(rows),"root_type":"array","bytes":metadata["bytes"],"snapshot_date":metadata["acquired_utc"][:10],
        "fields":fields,"municipality_id_cardinality":len(set(ids)),
        "municipality_id_types":dict(Counter(type(x).__name__ for x in ids)),
        "name_cardinality":len(set(names)),
        "duplicate_id":count_duplicates(ids),"duplicate_exact_name":count_duplicates(names),
        "duplicate_exact_name_and_uf":count_duplicates(exact_pairs),
        "duplicate_normalized_name_and_uf":count_duplicates(normalized_pairs),
        "by_uf":dict(sorted(uf_counts.items())),"by_region":dict(sorted(region_counts.items())),
        "uf_count":len(uf_counts)-int("" in uf_counts),"region_count":len(region_counts)-int("" in region_counts),
        "geographic_paths":dict(path_counts),"alternative_cases":alternatives,"divergences":divergences,
        "ce_records":uf_counts["CE"],"fortaleza":fortaleza,
    }


def profile_bcb(path,metadata):
    rows = load_json(path)
    if not isinstance(rows,list) or not rows or any(not isinstance(r,dict) for r in rows):
        raise ValueError("BCB: esperado array de objetos")
    expected = {f"{y}-{m:02}" for y,n in ((2025,12),(2026,6)) for m in range(1,n+1)}
    rates, formats, months = Counter(), Counter(), []
    invalid_dates = invalid_rates = missing_rates = missing_dates = 0
    for item in rows:
        raw_date, raw_value = item.get("data"),item.get("valor")
        if raw_date in (None,""):
            missing_dates += 1
        elif isinstance(raw_date,str) and re.fullmatch(r"\d{2}/\d{2}/\d{4}",raw_date):
            try:
                date = datetime.strptime(raw_date,"%d/%m/%Y")
                months.append(date.strftime("%Y-%m"))
                formats["date_dd_mm_aaaa"] += 1
                formats["date_day_01"] += date.day==1
            except ValueError:
                invalid_dates += 1
        else:
            invalid_dates += 1
        if raw_value in (None,""):
            missing_rates += 1
        elif isinstance(raw_value,str) and re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?",raw_value):
            rates[Decimal(raw_value)] += 1
            formats["decimal_point" if "." in raw_value else "integer_text"] += 1
        else:
            invalid_rates += 1
    monthly = Counter(months)
    return {
        "records":len(rows),"bytes":metadata["bytes"],"fields":path_fields(rows),
        "root_type":"array","unit":"variação percentual mensal do IPCA",
        "formats":dict(formats),"first_month":min(months,default=None),"last_month":max(months,default=None),
        "unique_months":len(monthly),"missing_months":sorted(expected-monthly.keys()),
        "extra_months":sorted(monthly.keys()-expected),
        "duplicated_months":sorted(q for q,n in monthly.items() if n>1),
        "ascending":months==sorted(months),"invalid_dates":invalid_dates,"missing_dates":missing_dates,
        "invalid_rates":invalid_rates,"missing_rates":missing_rates,"statistics":price_stats(rates),
    }


def schema_comparison(results):
    if not results:
        return []
    first = results[0]
    base = {c["name"]:c for c in first["columns"]}
    comparisons = []
    for other in results[1:]:
        indexed = {c["name"]:c for c in other["columns"]}
        shared = set(indexed) & set(base)
        comparisons.append({
            "base":first["period"],"other":other["period"],
            "added":sorted(set(indexed)-set(base)),"removed":sorted(set(base)-set(indexed)),
            "order_changed":first["header"]!=other["header"],
            "observed_type_changes":sorted(n for n in shared if base[n]["observed_type"]!=indexed[n]["observed_type"]),
            "missing_pct_difference":{n:indexed[n]["missing_pct"]-base[n]["missing_pct"] for n in sorted(shared)},
        })
    return comparisons


def write_report(path,obj):
    # O destino é um relatório derivado e separado dos snapshots.
    with path.open("w",encoding="utf-8",newline="\n") as stream:
        json.dump(obj,stream,ensure_ascii=False,indent=2,allow_nan=False)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path.cwd(),help="Raiz dos caminhos relativos no manifesto")
    parser.add_argument("--manifest",type=Path,default=Path("reports/discovery/acquisition_manifest.json"))
    parser.add_argument("--output",type=Path,default=Path("reports/discovery"))
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = (root/args.manifest).resolve()
    output = (root/args.output).resolve()
    source_files = load_json(manifest)["files"]
    protected = {(root/x["path"]).resolve() for x in source_files}|{manifest}
    target_files = [(output/name).resolve() for name in OUTPUTS]
    if protected.intersection(target_files) or output.is_relative_to((root/"data/raw").resolve()):
        parser.error("O destino dos relatórios deve ficar fora dos originais")
    if not all(p.parent==output for p in target_files):
        parser.error("Destino de relatório redirecionado por link")
    start = time.perf_counter()
    tracemalloc.start(1)
    integrity, errors, archives = [],[],[]
    cross = {"exact_row":{},"candidate_key":{}}
    sources = {"IBGE":profile_ibge,"BCB":profile_bcb}
    json_profiles = {}
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for item in source_files:
        rel = item["path"]
        path = (root/rel).resolve()
        check = {"path":rel,"expected_sha256":item["sha256"],"status":"FAIL"}
        integrity.append(check)
        try:
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError("Snapshot ausente ou fora da raiz")
            check["actual_sha256"] = sha256(path)
            check["bytes"] = path.stat().st_size
            if check["actual_sha256"]!=item["sha256"] or check["bytes"]!=item["bytes"]:
                raise ValueError("Integridade divergente do manifesto")
            check["status"] = "PASS"
            source = item["source"]
            if source=="ANP":
                result = measured(profile_archive,path,item,cross,len(archives))
                if result["record_counts"]["parser_failure"]:
                    errors.append({"path":rel,"error":"Parser CSV interrompido; perfil parcial"})
                archives.append({"path":rel,**result})
            else:
                json_profiles[source] = measured(sources[source],path,item)
            print(f"Perfilado {rel}",file=sys.stderr,flush=True)
        except (OSError,ValueError,RuntimeError,zipfile.BadZipFile) as exc:
            errors.append({"path":rel,"error_type":type(exc).__name__,"error":str(exc)})
            print(f"Falha em {rel}: {type(exc).__name__}",file=sys.stderr,flush=True)
    anp = {"archives":archives,"cross_semester":cross_results(cross),"schema_comparison":schema_comparison(archives)}
    cross.clear()
    output.mkdir(parents=True,exist_ok=True)
    for target,report in zip(target_files[:3],(anp,json_profiles.get("IBGE",{}),json_profiles.get("BCB",{}))):
        write_report(target,report)
    seconds = time.perf_counter()-start
    total = sum(a["record_counts"]["structurally_valid"] for a in archives)
    components = (*archives,*json_profiles.values())
    peak = max([tracemalloc.get_traced_memory()[1]]+
               [a["metrics"]["tracemalloc_peak_bytes"] for a in components])
    summary = {
        "phase":"F02.3","started_utc":ts,"python":sys.version.split()[0],
        "snapshot_integrity":integrity,"errors":errors,
        "anp_archives":len(archives),"anp_records":total,
        "academic_minimum_rows":10000,"academic_minimum_exploratory":total>=10000,
        "anp_total_csv_bytes":sum(a["member_format"]["csv_bytes"] for a in archives),
        "ibge_records":json_profiles.get("IBGE",{}).get("records"),
        "bcb_records":json_profiles.get("BCB",{}).get("records"),
        "seconds_including_hashes_and_three_profile_writes":seconds,
        "all_sources_records_per_second":(total+sum(a["records"] for a in json_profiles.values()))/seconds,
        "tracemalloc_peak_bytes":peak,"process_memory":process_memory(),
        "per_source_seconds":{src: (sum(a["metrics"]["seconds"] for a in archives) if src=="ANP"
                                   else json_profiles.get(src,{}).get("metrics",{}).get("seconds"))
                              for src in ("ANP","IBGE","BCB")},
        "raw_files_extracted_to_disk":0,
        "three_profile_json_bytes":sum(p.stat().st_size for p in target_files[:3]),
    }
    # Registra o tamanho exato das quatro saídas, incluindo o próprio campo.
    summary["four_json_report_bytes"] = 0
    while True:
        size = summary["three_profile_json_bytes"]+len((json.dumps(summary,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
        if size==summary["four_json_report_bytes"]:
            break
        summary["four_json_report_bytes"] = size
    write_report(target_files[3],summary)
    print(json.dumps(summary,ensure_ascii=True))
    return 1 if errors or len(integrity)!=5 else 0


if __name__=="__main__":
    raise SystemExit(main())
