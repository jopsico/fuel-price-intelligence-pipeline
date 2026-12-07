"""Confirma linhas vazias e compara a ordem dos registros no CSV original da ANP."""

import argparse
import csv
import io
import json
import zipfile
import zlib
from collections import Counter
from pathlib import Path

from profile_snapshots import load_json, sha256, write_report


def examine(path):
    with zipfile.ZipFile(path) as archive:
        member, = (m for m in archive.infolist() if m.filename.lower().endswith(".csv"))
        with io.TextIOWrapper(archive.open(member),"utf-8-sig",newline="") as stream:
            reader = csv.reader(stream,delimiter=";",strict=True)
            headers = next(reader)
            fields = ("CNPJ da Revenda","Produto","Data da Coleta","Municipio")
            indexes = [headers.index(name) for name in fields]
            adjacencies = Counter()
            empty_positions = Counter()
            empty_first = empty_last = None
            previous = None
            pairs = rows = 0
            for number,row in enumerate(reader,2):
                if len(row) != len(headers):
                    raise ValueError("Largura diferente do cabeçalho")
                rows += 1
                if all(value=="" for value in row):
                    empty_positions["all_fields_empty"] += 1
                    empty_first = number if empty_first is None else empty_first
                    empty_last = number
                    continue
                current = tuple(row[i] for i in indexes)
                if previous is not None:
                    pairs += 1
                    adjacencies.update(name for name,p,c in zip(fields,previous,current) if p==c)
                previous = current

        # Compressão diagnóstica com o mesmo codec, sem regravar nem editar o original.
        # A leitura física é usada somente para retirar a sequência literal de 16 vazios.
        inspected = 0
        compressed = 0
        compressor = zlib.compressobj(level=6,wbits=-15)
        buffer = bytearray()
        empty_raw = b";"*(len(headers)-1)
        with archive.open(member) as stream:
            for line in stream:
                if line.rstrip(b"\r\n")==empty_raw:
                    inspected += 1
                    continue
                buffer.extend(line)
                if len(buffer)>=1<<20:
                    compressed += len(compressor.compress(buffer))
                    buffer.clear()
        compressed += len(compressor.compress(buffer)) + len(compressor.flush())
        if inspected!=empty_positions["all_fields_empty"]:
            raise ValueError("Linhas vazias físicas e registros vazios do parser não coincidem")
        return {
            "records":rows,"all_fields_empty":inspected,
            "first_csv_record_number_including_header":empty_first,
            "last_csv_record_number_including_header":empty_last,
            "adjacent_nonempty_record_pairs":pairs,"adjacent_pairs_sharing_field":dict(adjacencies),
            "deflate_level_6_without_literal_empty_records_bytes":compressed,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path.cwd())
    parser.add_argument("--manifest",type=Path,default=Path("reports/discovery/acquisition_manifest.json"))
    parser.add_argument("--output",type=Path,default=Path("reports/discovery"))
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = (root/args.manifest).resolve()
    output = (root/args.output).resolve()
    if output.is_relative_to((root/"data/raw").resolve()):
        parser.error("O destino deve ficar fora dos originais")
    items = load_json(manifest)["files"]
    protected = {(root/i["path"]).resolve() for i in items}|{manifest}
    report,summary = [(output/name).resolve() for name in ("anp_profile.json","profiling_summary.json")]
    if protected.intersection((report,summary)) or report.parent!=output or summary.parent!=output:
        parser.error("Destino conflita com arquivo protegido")
    data = load_json(report)
    for current in data["archives"]:
        item = next(i for i in items if i["path"]==current["path"])
        file = (root/item["path"]).resolve()
        if not file.is_relative_to(root) or sha256(file)!=item["sha256"]:
            raise SystemExit("Integridade do ZIP divergente no diagnóstico adicional")
        layout = examine(file)
        if layout["records"]!=current["record_counts"]["structurally_valid"]:
            raise SystemExit("Contagem do diagnóstico não coincide com o perfil")
        current["layout_diagnostics"] = layout
    write_report(report,data)
    s = load_json(summary)
    s["three_profile_json_bytes"] = sum((output/p).stat().st_size for p in (
        "anp_profile.json","ibge_profile.json","bcb_profile.json",
    ))
    s["four_json_report_bytes"] = 0
    while True:
        size = s["three_profile_json_bytes"]+len((json.dumps(s,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
        if size==s["four_json_report_bytes"]:
            break
        s["four_json_report_bytes"] = size
    write_report(summary,s)
    print(json.dumps([a["layout_diagnostics"] for a in data["archives"]]))


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,StopIteration,zipfile.BadZipFile) as error:
        raise SystemExit(f"Diagnóstico de layout interrompido: {type(error).__name__}: {error}") from None
