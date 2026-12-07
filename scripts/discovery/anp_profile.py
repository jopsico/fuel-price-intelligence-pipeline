"""Perfil exploratório da ANP. Lê os CSVs dentro dos ZIPs e retorna agregados."""

import codecs
import csv
import hashlib
import io
import math
import re
import unicodedata
import zipfile
import zlib
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from functools import lru_cache


CATEGORY_COLUMNS = (
    "Regiao - Sigla", "Estado - Sigla", "Municipio", "Produto",
    "Unidade de Medida", "Bandeira",
)
PRICE_COLUMNS = ("Valor de Venda", "Valor de Compra")
KEY_COLUMNS = ("CNPJ da Revenda", "Produto", "Data da Coleta", "Unidade de Medida")
MARKERS = {"-", "--", "NULL", "NULO", "N/A", "NA", "NAN", "NONE", "NI", "N/I", "S/N", "SN", "0"}
LOGICAL_TYPES = {
    "CNPJ da Revenda": "identificador textual",
    "Cep": "identificador textual",
    "Data da Coleta": "data",
    "Valor de Venda": "decimal",
    "Valor de Compra": "decimal",
    "Numero Rua": "texto de endereço",
}
NUMERIC = re.compile(r"[+-]?[0-9]+(?:[,.][0-9]+)?")
DATE_SHAPE = re.compile(r"[0-9]{2}/[0-9]{2}/[0-9]{4}")
CNPJ_PUNCT = re.compile(r"[0-9]{2}\.[0-9]{3}\.[0-9]{3}/[0-9]{4}-[0-9]{2}")
CEP_PUNCT = re.compile(r"[0-9]{5}-[0-9]{3}")
NONPRINTING = re.compile(r"[\x00-\x1f\x7f-\x9f\u00ad\u200b-\u200f\u202a-\u202e\u2060\ufeff]")


def scan_bytes(archive, member):
    """Valida codecs em todos os bytes e compara compressão em configuração comum."""
    decoders = {name: codecs.getincrementaldecoder(name)() for name in ("utf-8-sig", "cp1252")}
    valid = {name: True for name in decoders}
    compressor = zlib.compressobj(level=6, wbits=-15)
    recompressed = lf = crlf = quotes = c1_bytes = non_ascii = lone_cr = 0
    first, previous = b"", b""
    with archive.open(member) as stream:
        while block := stream.read(1 << 20):
            if not first:
                first = block[:65536]
            joined = previous + block
            lf += block.count(b"\n")
            crlf += joined.count(b"\r\n")
            lone_cr += block.count(b"\r")
            previous = block[-1:]
            quotes += block.count(b'"')
            c1_bytes += sum(block.count(bytes((i,))) for i in range(0x80, 0xA0))
            non_ascii += len(block) - len(block.translate(None, bytes(range(0x80, 0x100))))
            recompressed += len(compressor.compress(block))
            for name, decoder in decoders.items():
                if valid[name]:
                    try:
                        decoder.decode(block)
                    except UnicodeDecodeError:
                        valid[name] = False
    for name, decoder in decoders.items():
        if valid[name]:
            try:
                decoder.decode(b"", final=True)
            except UnicodeDecodeError:
                valid[name] = False
    bom = first.startswith(codecs.BOM_UTF8)
    encoding = ("utf-8-sig" if bom else "utf-8") if valid["utf-8-sig"] else (
        "cp1252" if valid["cp1252"] else "latin-1"
    )
    sample = first.decode(encoding, errors="ignore").splitlines(keepends=True)
    dialect = csv.Sniffer().sniff("".join(sample[:20]), delimiters=";,|\t")
    line_breaks = lf + lone_cr - crlf
    return {
        "encoding_used": encoding,
        "utf8_bom": bom,
        "strict_decoding_full_member": valid,
        "non_ascii_bytes": non_ascii,
        "bytes_0x80_to_0x9f": c1_bytes,
        "delimiter": dialect.delimiter,
        "quotechar_configured": dialect.quotechar,
        "doublequote_detected": dialect.doublequote,
        "quote_bytes": quotes,
        "physical_lines": line_breaks + bool(previous and previous not in (b"\r", b"\n")),
        "line_breaks_crlf": crlf,
        "line_breaks_lf_only": lf - crlf,
        "line_breaks_cr_only": lone_cr - crlf,
        "deflate_level_6_bytes": recompressed + len(compressor.flush()),
        "zlib_runtime": zlib.ZLIB_RUNTIME_VERSION,
    }


@lru_cache(maxsize=60000)
def cnpj_checks(value):
    """Formato dos CNPJs numéricos deste recorte e seus dígitos verificadores."""
    if re.fullmatch(r"[0-9]{14}", value):
        shape = "14_digitos"
    elif CNPJ_PUNCT.fullmatch(value):
        shape = "formatado"
    else:
        return "incompativel", False
    digits = [int(c) for c in value if c.isascii() and c.isdigit()]
    if len(set(digits)) == 1:
        return shape, False
    for weights, end in (((5,4,3,2,9,8,7,6,5,4,3,2), 12),
                         ((6,5,4,3,2,9,8,7,6,5,4,3,2), 13)):
        rem = sum(a*b for a, b in zip(digits, weights)) % 11
        if digits[end] != (0 if rem < 2 else 11-rem):
            return shape, False
    return shape, True


def shape_of(field, value):
    if field == "Cep":
        return "8_digitos" if re.fullmatch(r"[0-9]{8}", value) else (
            "formatado" if CEP_PUNCT.fullmatch(value) else "incompativel"
        )
    if field in PRICE_COLUMNS:
        if NUMERIC.fullmatch(value):
            return "decimal_virgula" if "," in value else ("decimal_ponto" if "." in value else "inteiro")
        return "nao_interpretavel"
    if field == "Data da Coleta":
        return "dd/mm/aaaa" if DATE_SHAPE.fullmatch(value) else "outro"
    if re.fullmatch(r"[0-9]+", value):
        return "digitos"
    if any(c.isdigit() for c in value):
        return "texto_com_digitos"
    return "texto_sem_digitos"


def quantile(sorted_values, n, fraction):
    rank = (n - 1) * fraction
    low, high = math.floor(rank), math.ceil(rank)
    index = 0
    a = b = sorted_values[0][0]
    for val, count in sorted_values:
        if index <= low < index + count:
            a = val
        if index <= high < index + count:
            b = val
            break
        index += count
    return a + (b-a)*Decimal(str(rank-low))


def price_stats(counter):
    n = sum(counter.values())
    if not n:
        return {"numeric": 0}
    pairs = sorted(counter.items())
    mean = sum(v * k for v, k in pairs) / n
    variance = sum((v-mean)**2*k for v, k in pairs) / n
    pct = {f"p{p:02}": quantile(pairs,n,p/100) for p in (1,5,25,50,75,95,99)}
    iqr = pct["p75"] - pct["p25"]
    lo, hi = pct["p25"]-Decimal("1.5")*iqr, pct["p75"]+Decimal("1.5")*iqr
    return {
        "numeric": n, "min": float(pairs[0][0]), "max": float(pairs[-1][0]),
        "mean": float(mean), "population_sd": float(variance.sqrt()),
        "quantiles": {k: float(v) for k,v in pct.items()},
        "iqr_fences": [float(lo), float(hi)],
        "below_iqr": sum(k for v,k in pairs if v<lo),
        "above_iqr": sum(k for v,k in pairs if v>hi),
        "zero": counter.get(Decimal(0), 0), "negative": sum(k for v,k in pairs if v<0),
    }


def canonical_label(value):
    normalized = unicodedata.normalize("NFKD", " ".join(value.split()).casefold())
    return "".join(c for c in normalized if not unicodedata.combining(c))


def variants(counts):
    grouped = defaultdict(list)
    for text, n in counts.items():
        if text.strip():
            grouped[canonical_label(text)].append([text, n])
    return [sorted(values) for _,values in sorted(grouped.items()) if len(values)>1]


def count_rows(counts, fields):
    return [dict(zip(fields, key), count=n) for key,n in sorted(counts.items())]


def fingerprint(value):
    # repr da tupla preserva limites e conteúdo de campos. Nada é exportado por linha.
    return hashlib.sha256(repr(value).encode("utf-8")).digest()


def finish_columns(headers, counts, values, records):
    return [{
        "name": name, "ordinal": i+1, "observed_type": "string",
        "candidate_type": LOGICAL_TYPES.get(name,"string"),
        "records": records,
        "empty": counts[i]["empty"], "whitespace_only": counts[i]["whitespace_only"],
        "missing_pct": 100*(counts[i]["empty"]+counts[i]["whitespace_only"])/records if records else None,
        "filled": records-counts[i]["empty"]-counts[i]["whitespace_only"],
        "cardinality_including_blank": len(values[i]),
        "markers": {k[7:]: v for k,v in counts[i].items() if k.startswith("marker:")},
        "patterns": {k[6:]: v for k,v in counts[i].items() if k.startswith("shape:")},
        "padded_filled": counts[i]["padded"], "non_ascii_filled": counts[i]["non_ascii"],
        "control_or_invisible": counts[i]["controls"], "replacement_character": counts[i]["replacement"],
        "leading_zero": counts[i]["leading_zero"],
        "cnpj_bad_check_digits": counts[i]["cnpj_bad_check_digits"] if name=="CNPJ da Revenda" else None,
    } for i,name in enumerate(headers)]


def note_fields(row, headers, counts, cardinality):
    for i, value in enumerate(row):
        cardinality[i].add(value)
        c = counts[i]
        if not value:
            c["empty"] += 1
            continue
        trimmed = value.strip()
        if not trimmed:
            c["whitespace_only"] += 1
            continue
        if trimmed != value:
            c["padded"] += 1
        if not value.isascii():
            c["non_ascii"] += 1
        if "\ufffd" in value:
            c["replacement"] += 1
        if NONPRINTING.search(value):
            c["controls"] += 1
        if trimmed.upper() in MARKERS:
            c["marker:"+trimmed.upper()] += 1
        name = headers[i]
        if name == "CNPJ da Revenda":
            shape, ok = cnpj_checks(trimmed)
            if shape != "incompativel" and not ok:
                c["cnpj_bad_check_digits"] += 1
        else:
            shape = shape_of(name,trimmed)
        c["shape:"+shape] += 1
        if name in ("CNPJ da Revenda", "Cep") and trimmed.startswith("0"):
            c["leading_zero"] += 1


@lru_cache(maxsize=2000)
def parse_date(raw):
    if not DATE_SHAPE.fullmatch(raw):
        return None
    try:
        return datetime.strptime(raw, "%d/%m/%Y").date()
    except ValueError:
        return None


def duplicate_stats(tallies):
    return {
        "groups": sum(n>1 for n in tallies.values()),
        "rows_in_groups": sum(n for n in tallies.values() if n>1),
        "excess_rows": sum(n-1 for n in tallies.values() if n>1),
    }


def collect_rows(reader, header, dates_expected, cross, semester_index):
    lookup = {name:i for i,name in enumerate(header)}
    required = (*CATEGORY_COLUMNS, *PRICE_COLUMNS, *KEY_COLUMNS, "Cep")
    if missing := sorted(set(required) - set(lookup)):
        raise ValueError(f"Campos necessários ao perfil ANP ausentes: {missing}")
    counts = [Counter() for _ in header]
    values = [set() for _ in header]
    domains = {name:Counter() for name in CATEGORY_COLUMNS}
    distribution = Counter()
    price_counts = defaultdict(Counter)
    price_invalid = defaultdict(Counter)
    dates = Counter()
    date_status = Counter()
    exact = Counter()
    candidate = Counter()
    seen_price = {}
    different_price = set()
    bad_widths = Counter()
    parser_failure = None
    valid = out_of_semester = invalid_key = 0
    while True:
        try:
            row = next(reader)
        except StopIteration:
            break
        except csv.Error:
            parser_failure = {"line":reader.line_num,"reason":"csv.Error; leitura interrompida"}
            break
        if len(row)!=len(header):
            bad_widths[len(row)] += 1
            continue
        valid += 1
        note_fields(row,header,counts,values)
        for name, domain in domains.items():
            domain[row[lookup[name]]] += 1
        uf, city, product, unit = (row[lookup[name]] for name in ("Estado - Sigla","Municipio","Produto","Unidade de Medida"))
        date_value = row[lookup["Data da Coleta"]].strip()
        day = parse_date(date_value)
        if day:
            iso = day.isoformat()
            dates[iso] += 1
            month = iso[:7]
            out_of_semester += not dates_expected[0]<=month<=dates_expected[1]
        else:
            month = ""
            date_status["missing" if not date_value else "invalid"] += 1
        distribution[month,uf,city,product,unit] += 1
        observed_prices = []
        for field in PRICE_COLUMNS:
            raw = row[lookup[field]].strip()
            group = (field,product,unit)
            price_counts[group]  # inclui grupos com preço ausente em todas as linhas
            if not raw:
                price_invalid[group]["missing"] += 1
                observed_prices.append(("missing",None))
            elif not NUMERIC.fullmatch(raw):
                price_invalid[group]["invalid"] += 1
                observed_prices.append(("invalid",None))
            else:
                price = Decimal(raw.replace(",","."))
                price_counts[group][price] += 1
                observed_prices.append(("number",price))
        row_hash = fingerprint(tuple(row))
        exact[row_hash] += 1
        cnpj = row[lookup["CNPJ da Revenda"]].strip()
        cnpj_shape, _ = cnpj_checks(cnpj)
        if cnpj_shape=="incompativel" or not day or not product.strip() or not unit.strip():
            invalid_key += 1
            continue
        key = fingerprint((re.sub(r"\D", "", cnpj),day.isoformat(),product.strip(),unit.strip()))
        candidate[key] += 1
        if candidate[key]==1:
            seen_price[key] = tuple(observed_prices)
        elif tuple(observed_prices)!=seen_price[key]:
            different_price.add(key)
    for label,tally in (("exact_row",exact),("candidate_key",candidate)):
        universe = cross[label]
        for k,n in tally.items():
            prev = universe.get(k)
            universe[k] = (1<<semester_index,n) if prev is None else (
                prev[0] | (1<<semester_index),prev[1]+n
            )
    group_stats = [{
        "field": field, "product": product, "unit": unit,
        "missing": price_invalid[k]["missing"], "invalid": price_invalid[k]["invalid"],
        **price_stats(hist),
    } for k,hist in sorted(price_counts.items()) for field,product,unit in (k,)]
    conflicts = Counter()
    for key in different_price:
        conflicts[candidate[key]] += 1
    return {
        "record_counts": {
            "header_records": 1, "parsed_records_excluding_header": valid+sum(bad_widths.values()),
            "structurally_valid": valid, "malformed_width": sum(bad_widths.values()),
            "malformed_observed_widths": bad_widths, "parser_failure":parser_failure,
        },
        "columns": finish_columns(header,counts,values,valid),
        "distribution": count_rows(distribution,("month","uf","municipality","product","unit")),
        "domains": {name:{"counts": dict(sorted(c.items())),"cardinality":len(c),"variant_groups":variants(c)}
                    for name,c in domains.items() if name!="Municipio"},
        "municipality_domain": {"cardinality":len(domains["Municipio"]),
                                "variant_groups":variants(domains["Municipio"])},
        "dates": {
            "min": min(dates,default=None), "max":max(dates,default=None),
            "valid":sum(dates.values()), "invalid":date_status["invalid"], "missing":date_status["missing"],
            "distinct_days":len(dates), "out_of_semester":out_of_semester,
            "observed_days":sorted(dates),
        },
        "duplicates": {
            "exact_row":duplicate_stats(exact), "candidate_key":duplicate_stats(candidate),
            "key_fields":KEY_COLUMNS, "key_eligible_rows":sum(candidate.values()),
            "key_ineligible_rows":invalid_key,
            "price_conflict_groups":len(different_price),
            "rows_in_price_conflict_groups":sum(n * k for n,k in conflicts.items()),
            "price_conflict_group_size_histogram":dict(sorted(conflicts.items())),
        },
        "price_groups":group_stats,
    }


def profile_archive(path, metadata, cross, semester_index):
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        csv_members = [m for m in members if not m.is_dir() and m.filename.lower().endswith(".csv")]
        if len(csv_members)!=1:
            raise ValueError("Esperado exatamente um CSV em cada snapshot ANP")
        member = csv_members[0]
        physical = scan_bytes(archive,member)
        with archive.open(member) as binary:
            with io.TextIOWrapper(binary,encoding=physical["encoding_used"],newline="") as stream:
                reader = csv.reader(stream,delimiter=physical["delimiter"],
                                    quotechar=physical["quotechar_configured"],
                                    doublequote=True,strict=True)
                header = next(reader)
                report = collect_rows(reader,header,metadata["period"],cross,semester_index)
                physical["parser_last_physical_line"] = reader.line_num
        physical.update({
            "zip_bytes":metadata["bytes"],"member_count":len(members), "member":member.filename,
            "csv_bytes":member.file_size,"member_compressed_bytes":member.compress_size,
            "compression_method":member.compress_type, "zip_flags":member.flag_bits,
            "crc32":f"{member.CRC:08x}", "compressed_to_uncompressed_pct":100*member.compress_size/member.file_size,
            "avg_csv_bytes_per_parsed_record_including_header_overhead":
                member.file_size / report["record_counts"]["parsed_records_excluding_header"],
        })
        return {"period":metadata["period"],"member_format":physical,"header":header,**report}


def cross_results(cross):
    return {name:{"groups":sum(mask.bit_count()>1 for mask,_ in v.values()),
                  "rows_in_groups":sum(n for mask,n in v.values() if mask.bit_count()>1),
                  "by_semester_mask":dict(Counter(str(mask) for mask,_ in v.values() if mask.bit_count()>1))}
            for name,v in cross.items()}
