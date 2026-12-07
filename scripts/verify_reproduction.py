"""Compara duas publicações locais do FPIP sem emitir os dados analisados."""

import argparse
import hashlib
import json
from pathlib import Path

import pyarrow.parquet as parquet

PRODUCTS = {"DP-01", "DP-02", "DP-03", "DP-04", "DP-05"}
MANIFEST_KEYS = (
    "schema",
    "package_version",
    "period",
    "mode",
    "source_manifest_sha256",
    "snapshots",
    "products",
    "upstream",
    "integrated_origins",
    "history_linked_copies",
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_hash(path, expected):
    with path.open("rb") as stream:
        observed = hashlib.file_digest(stream, "sha256").hexdigest()
    if observed != expected:
        raise ValueError(f"SHA-256 divergente: {path.name}")


def open_publication(root):
    pointer = read_json(root / "current.json")
    path = root / pointer["manifest"]
    verify_hash(path, pointer["sha256"])
    manifest = read_json(path)
    if manifest["run_id"] != pointer["run_id"] or set(manifest["products"]) != PRODUCTS:
        raise ValueError("Ponteiro ou catálogo de produtos divergente")
    for item in manifest["files"]:
        artifact = path.parent / item["path"]
        verify_hash(artifact, item["sha256"])
        if artifact.stat().st_size != item["bytes"]:
            raise ValueError(f"Tamanho divergente: {artifact.name}")
    return path.parent, manifest


def open_prices(path, run_id, rows):
    table = parquet.read_table(path)
    if table.num_rows != rows or table["execucao"].unique().to_pylist() != [run_id]:
        raise ValueError(f"Contagem ou execução divergente: {path.name}")
    return table


def open_metrics(path, run_id, rows):
    quality = read_json(path)
    if quality.pop("execucao") != run_id or len(quality["metricas"]) != rows:
        raise ValueError(f"Contagem ou execução divergente: {path.name}")
    del quality["tarefas"]
    for metric in quality["metricas"]:
        if metric.pop("execucao") != run_id:
            raise ValueError(f"Métrica de outra execução: {path.name}")
    return quality


def compare(left_root, right_root):
    left_dir, left = open_publication(left_root)
    right_dir, right = open_publication(right_root)
    ids = left["run_id"], right["run_id"]
    if ids[0] == ids[1]:
        raise ValueError("A comparação requer duas execuções distintas")
    for key in MANIFEST_KEYS:
        if left[key] != right[key]:
            raise ValueError(f"Manifestos divergem no campo {key}")
    left_files, right_files = left["files"], right["files"]
    observed = dict.fromkeys(PRODUCTS, 0)
    for original, reproduced in zip(left_files, right_files, strict=True):
        name, product, rows = (original[key] for key in ("path", "product", "rows"))
        for key in ("path", "product", "rows", "schema"):
            if original[key] != reproduced[key]:
                raise ValueError(f"Catálogo divergente: {name}, campo {key}")
        first, second = (root / name for root in (left_dir, right_dir))
        if product == "DP-01":
            a = open_prices(first, ids[0], rows)
            b = open_prices(second, ids[1], rows)
            same = a.schema.equals(b.schema, check_metadata=True) and a.drop_columns(
                ["execucao"]
            ).equals(b.drop_columns(["execucao"]))
        elif product == "DP-05":
            same = open_metrics(first, ids[0], rows) == open_metrics(
                second, ids[1], rows
            )
        else:
            same = first.read_bytes().replace(ids[0].encode(), ids[1].encode()) == (
                second.read_bytes()
            )
        if not same:
            raise ValueError(f"Conteúdo ou esquema divergente: {name}")
        observed[product] += rows
    if observed != left["products"]:
        raise ValueError("Contagens agregadas divergentes no manifesto")
    for product, count in sorted(observed.items()):
        print(f"{product}: {count} registros equivalentes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "reference", type=Path, help="Diretório com current.json da referência"
    )
    parser.add_argument(
        "reproduced", type=Path, help="Diretório com current.json da reprodução"
    )
    args = parser.parse_args()
    compare(args.reference, args.reproduced)
