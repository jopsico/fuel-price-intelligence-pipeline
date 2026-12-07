"""Regressões públicas da extração com fontes inteiramente sintéticas."""

import codecs
import csv
import hashlib
import io
import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from zipfile import ZipFile

import pyarrow.parquet as pq
import pytest

from fpip.config import Mode, load_config
from fpip.core import RunContext
from fpip.errors import (
    AcquisitionError,
    IntegrityError,
    ParseError,
    PipelineError,
    SchemaError,
)
from fpip.events import EventLog
from fpip.extract.manifest import Source, load_manifest
from fpip.extract.readers import ANP_HEADER
from fpip.extract.task import ANP_SCHEMA, ExtractionResult, ExtractTask, run_extraction
from fpip.extract.transport import LocalTransport, make_transport


def _archive(
    path, *, header=ANP_HEADER, delimiter=";", bom=True, body=None, name="sample.csv"
):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, delimiter=delimiter, lineterminator="\r\n")
    writer.writerow(header)
    row = [""] * len(ANP_HEADER)
    row[2], row[4], row[5], row[9], row[12] = (
        "São X",
        "00000000000001",
        "Linha\r\nDois",
        "00123456",
        "6,125",
    )
    writer.writerow(row)
    writer.writerow([""] * len(ANP_HEADER))
    writer.writerow(["short"])
    writer.writerow(row)
    data = buffer.getvalue().encode()
    with ZipFile(path, "w") as archive:
        archive.writestr(
            name,
            (codecs.BOM_UTF8 if bom else b"") + (body if body is not None else data),
        )
        info = archive.getinfo(name)
    return {"name": name, "bytes": info.file_size, "crc32": f"{info.CRC:08x}"}


def _manifest(workspace, *, anp=None, ibge=None, bcb=None):
    incoming = workspace / "data/raw"
    manifest = workspace / "reports/discovery/acquisition_manifest.json"
    archive = incoming / "synthetic.zip"
    member = _archive(archive, **(anp or {}))
    uf = {
        "id": 23,
        "nome": "Ceará",
        "sigla": "CE",
        "regiao": {"id": 2, "nome": "Nordeste", "sigla": "NE"},
    }
    locality = {
        "id": 2300000,
        "nome": "São X",
        "microrregiao": None,
        "regiao-imediata": {"regiao-intermediaria": {"UF": uf}},
    }
    ibge = json.dumps([locality], ensure_ascii=False) if ibge is None else ibge
    bcb = '[{"data":"01/01/2025","valor":"-0.10"}]' if bcb is None else bcb
    (incoming / "ibge.json").write_text(ibge, encoding="utf-8")
    (incoming / "bcb.json").write_text(bcb, encoding="utf-8")
    entries = []
    for source, name in (
        ("ANP", "synthetic.zip"),
        ("IBGE", "ibge.json"),
        ("BCB", "bcb.json"),
    ):
        path = incoming / name
        raw = path.read_bytes()
        item = {
            "path": path.relative_to(workspace).as_posix(),
            "source": source,
            "format": "ZIP de CSV" if source == "ANP" else "JSON",
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "period": ["2025-01", "2025-06"],
            "url": "https://example.invalid/snapshot",
        }
        if source == "ANP":
            item["members"] = [member]
        entries.append(item)
    manifest.write_text(json.dumps({"files": entries}), encoding="utf-8")
    return manifest, entries


def _replace_bytes(workspace, entries, data, *, fix_hash=False):
    path = workspace / entries[0]["path"]
    path.write_bytes(data)
    if fix_hash:
        entries[0]["sha256"] = hashlib.sha256(data).hexdigest()
        entries[0]["bytes"] = len(data)
        (workspace / "reports/discovery/acquisition_manifest.json").write_text(
            json.dumps({"files": entries}), encoding="utf-8"
        )


def test_three_sources_preserve_provenance_batches_and_values(workspace):
    manifest, entries = _manifest(workspace)
    config = load_config(cwd=workspace, environ={})
    transport = make_transport(Mode.LOCAL, config)
    assert isinstance(transport, LocalTransport)
    context = RunContext(config, EventLog(config.log_dir, config.log_level))
    result = ExtractTask(transport, batch_size=2).execute(context, config)
    assert isinstance(result, ExtractionResult)
    assert [item.source for item in result.files] == [
        Source.ANP,
        Source.IBGE,
        Source.BCB,
    ]
    assert result.records == 5 and len(result.issues) == 1
    anp = result.files[0]
    assert (
        anp.logical_records,
        anp.records,
        anp.empty,
        anp.malformed,
        anp.batches,
    ) == (4, 3, 1, 1, 2)
    path = result.directory / anp.artifact
    assert pq.ParquetFile(path).num_row_groups == 2
    table = pq.read_table(path)
    assert table.schema.equals(ANP_SCHEMA, check_metadata=True)
    rows = table.to_pylist()
    assert [r["ordinal"] for r in rows] == [2, 3, 5]
    assert rows[0]["CNPJ da Revenda"] == "00000000000001"
    assert rows[0]["Cep"] == "00123456"
    assert rows[0]["Nome da Rua"] == "Linha\r\nDois"
    assert rows[0]["Valor de Venda"] == "6,125"
    assert all(rows[1][field] == "" for field in ANP_HEADER)
    assert rows[0]["origem"] == {
        "snapshot": entries[0]["sha256"],
        "membro": "sample.csv",
        "ordinal": 2,
    }
    ibge, bcb = [
        json.loads((result.directory / item.artifact).read_text(encoding="utf-8"))[0]
        for item in result.files[1:]
    ]
    assert ibge["origem"]["ordinal"] == 1 and ibge["membro"] is None
    assert (
        ibge["registro"]["microrregiao"] is None
        and "regiao-imediata" in ibge["registro"]
    )
    assert bcb["registro"] == {"data": "01/01/2025", "valor": "-0.10"}
    diagnostic = json.loads((result.directory / "diagnostics.jsonl").read_text())
    assert diagnostic["ordinal"] == 4 and diagnostic["width"] == 1
    assert "short" not in str(diagnostic)
    for artifact in result.artifacts:
        assert (
            hashlib.sha256((result.directory / artifact.path).read_bytes()).hexdigest()
            == artifact.sha256
        )
    assert manifest.is_file()


@pytest.mark.parametrize(
    "bad",
    [
        "missing",
        "hash",
        "size",
        "zip",
        "crc",
        "member",
        "header",
        "delimiter",
        "bom",
        "encoding",
        "quoting",
        "json",
        "shape",
        "fields",
        "ibge_fields",
        "bcb_fields",
    ],
)
def test_bad_snapshots_fail_without_publishing(workspace, bad):
    options = {
        "header": {"anp": {"header": ["bad"]}},
        "delimiter": {"anp": {"delimiter": ","}},
        "bom": {"anp": {"bom": False}},
        "encoding": {"anp": {"body": b"\xff"}},
        "quoting": {"anp": {"body": (";".join(ANP_HEADER) + '\r\n"open').encode()}},
        "json": {"ibge": "{"},
        "shape": {"ibge": "{}"},
        "fields": {"ibge": '[{"id": 1}]'},
        "ibge_fields": {"ibge": '[{"id": 1, "nome": "X", "microrregiao": {}}]'},
        "bcb_fields": {"bcb": '[{"data":"01/01/2025","valor":3}]'},
    }
    manifest, entries = _manifest(workspace, **options.get(bad, {}))
    path = workspace / entries[0]["path"]
    if bad == "missing":
        path.unlink()
    elif bad in ("hash", "crc"):
        data = path.read_bytes().replace(b"6,125", b"7,125", 1)
        _replace_bytes(workspace, entries, data, fix_hash=bad == "crc")
    elif bad == "size":
        _replace_bytes(workspace, entries, b"short")
    elif bad == "zip":
        _replace_bytes(workspace, entries, b"not a zip", fix_hash=True)
    elif bad == "member":
        entries[0]["members"][0]["name"] = "other.csv"
        manifest.write_text(json.dumps({"files": entries}))
    config = load_config(cwd=workspace, environ={})
    with pytest.raises(PipelineError) as error:
        run_extraction(config)
    expected = {
        "missing": AcquisitionError,
        "hash": IntegrityError,
        "size": IntegrityError,
        "zip": IntegrityError,
        "crc": IntegrityError,
        "member": IntegrityError,
        "json": ParseError,
        "encoding": ParseError,
        "quoting": ParseError,
    }.get(bad, SchemaError)
    assert isinstance(error.value.__cause__, expected)
    assert list(config.output_dir.iterdir()) == []
    log = next(config.log_dir.glob("*.jsonl"))
    assert json.loads(log.read_text().splitlines()[-1])["status"] == "failed"


def test_manifest_rejects_ambiguous_sources_and_local_directory_boundary(workspace):
    path, entries = _manifest(workspace)
    config = load_config(cwd=workspace, environ={})
    item = load_manifest(path)[0]
    transport = make_transport(Mode.LOCAL, config)
    with pytest.raises(AcquisitionError, match="fora"):
        transport.open(replace(item, path=Path("outside.zip")))
    entries[0]["path"] = "../outside.zip"
    path.write_text(json.dumps({"files": entries}))
    with pytest.raises(SchemaError, match="Manifesto"):
        load_manifest(path)


def test_extraction_cli_logs_counts_and_keeps_run_unavailable(workspace):
    _manifest(workspace)
    base = [sys.executable, "-m", "fpip"]
    completed = subprocess.run(
        [*base, "extract", "--root", str(workspace)],
        check=True,
        capture_output=True,
        text=True,
    )
    summary = json.loads(completed.stdout)
    assert summary["records"] == 5 and summary["diagnostics"] == 1
    root = workspace / "data/interim" / summary["directory"]
    assert (
        json.loads((root / "extraction.json").read_text(encoding="utf-8"))[
            "academic_minimum_met"
        ]
        is False
    )
    log = workspace / "reports/execution" / (summary["run_id"] + ".jsonl")
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert events[-1]["task"] == "extract"
    assert events[-1]["records"] == 5 and events[-1]["duration_s"] >= 0
    assert events[-1]["status"] == "succeeded_with_diagnostics"
    refused = subprocess.run(
        [*base, "extract", "--root", str(workspace), "--mode", "http"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert refused.returncode == 2
    assert list(root.parent.iterdir()) == [root]


@pytest.mark.parametrize(("total", "met"), [(9_999, False), (10_000, True)])
def test_academic_threshold_uses_extracted_rows(workspace, total, met):
    header = ";".join(ANP_HEADER) + "\r\n"
    row = ";".join(["value"] + [""] * (len(ANP_HEADER) - 1)) + "\r\n"
    _manifest(workspace, anp={"body": (header + row * (total - 2)).encode("utf-8")})
    result = run_extraction(load_config(cwd=workspace, environ={}))
    summary = json.loads(
        (result.directory / "extraction.json").read_text(encoding="utf-8")
    )
    assert result.records == total
    assert summary["academic_minimum_met"] is met
