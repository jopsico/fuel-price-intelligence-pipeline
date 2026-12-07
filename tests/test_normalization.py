"""Integração da etapa com uma extração sintética fechada."""

import csv
import hashlib
import io
import json
import subprocess
import sys
from dataclasses import replace
from decimal import Decimal

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from test_extraction import _archive, _manifest

from fpip.cli import main
from fpip.config import load_config
from fpip.core import RunContext
from fpip.errors import (
    ConfigError,
    IntegrityError,
    PersistenceError,
    PipelineError,
    SchemaError,
)
from fpip.events import EventLog
from fpip.extract.readers import ANP_HEADER
from fpip.extract.result import read_extraction
from fpip.extract.task import run_extraction
from fpip.transform.task import NormalizeTask, run_normalization


def _row(**changes):
    fields = dict.fromkeys(ANP_HEADER, "")
    fields.update(
        {
            "Estado - Sigla": "CE",
            "Municipio": "São X",
            "CNPJ da Revenda": "00000000000191",
            "Cep": "01234-567",
            "Produto": "GASOLINA",
            "Unidade de Medida": "R$ / litro",
            "Data da Coleta": "01/01/2025",
            "Valor de Venda": "6,10",
            "Bandeira": "Bandeira A",
        }
    )
    fields.update(changes)
    return tuple(fields.values())


def _body(rows):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, delimiter=";", lineterminator="\r\n")
    writer.writerow(ANP_HEADER)
    writer.writerows(rows)
    return buffer.getvalue().encode()


def _two_partitions(workspace):
    first = [
        _row(),
        (" ",) * 16,
        ("width",),
        _row(**{"Data da Coleta": "01/07/2025", "Valor de Venda": "5,00"}),
        _row(**{"Data da Coleta": "02/07/2025"}),
        _row(**{"Data da Coleta": "data-impossível", "Valor de Compra": "5,00"}),
    ]
    second = [
        _row(),
        _row(**{"CNPJ da Revenda": "00.000.000/0001-91"}),
        _row(**{"Data da Coleta": "01/07/2025", "Valor de Venda": "5,01"}),
        _row(**{"Data da Coleta": "02/07/2025", "Bandeira": "Bandeira B"}),
        first[-1],
    ]
    manifest, entries = _manifest(workspace, anp={"body": _body(first)})
    zip_path = workspace / "data/raw/another.zip"
    zip_member = _archive(zip_path, body=_body(second))
    data = zip_path.read_bytes()
    entries.insert(
        2,
        {
            **entries[0],
            "path": "data/raw/another.zip",
            "period": ["2025-07", "2025-12"],
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "members": [zip_member],
        },
    )
    manifest.write_text(json.dumps({"files": entries}), encoding="utf-8")
    return manifest


def _normalized_rows(result):
    return [
        row
        for path in sorted(result.directory.glob("observations-*.parquet"))
        for row in pq.ParquetFile(path).read().to_pylist()
    ]


def test_end_to_end_from_typed_extraction_and_global_dedup(workspace):
    _two_partitions(workspace)
    config = load_config(cwd=workspace, environ={}, default_output="data/interim")
    extraction = run_extraction(config)
    assert read_extraction(extraction.directory) == extraction
    for item in extraction.files:
        (workspace / item.path).unlink()
    config.manifest.unlink()
    context = RunContext(config, EventLog(config.log_dir, config.log_level))
    result = NormalizeTask(batch_size=2).execute(context, extraction)
    assert (
        result.extraction is extraction and result.records == 9 and result.rejected == 2
    )
    rows = _normalized_rows(result)
    assert "Valor de Compra" not in rows[0]
    rejected = pq.read_table(result.directory / "rejected.parquet").to_pylist()
    assert {row["motivo_primario"] for row in rejected} == {
        "SEM_CONTEUDO",
        "LARGURA_INVALIDA",
    }
    assert all(r["execucao"] == str(result.run_id) for r in rejected)
    assert all(r["execucao"] == str(extraction.run_id) for r in rows)
    first = [r for r in rows if r["mes"] == "2025-01"]
    assert {r["disposicao"] for r in first} == {
        "REPRESENTANTE",
        "REPETICAO_NORMALIZADA",
        "DUPLICATA_EXATA",
    }
    assert len({tuple(r["representante"].values()) for r in first}) == 1
    rep = min((r["snapshot"], r["ordinal"]) for r in first)
    assert any(
        r["contribuinte_preco"] and (r["snapshot"], r["ordinal"]) == rep for r in first
    )
    assert first[0]["venda"].as_tuple() == Decimal("6.10").as_tuple()
    conflict = [
        r for r in rows if r["dia"] and r["dia"].day == 1 and r["mes"] == "2025-07"
    ]
    assert len(conflict) == 2
    assert all(
        r["disposicao"] == "CONFLITO_PRECO" and r["representante"] is None
        for r in conflict
    )
    assert all(r["elegibilidades"]["preco"]["estado"] == "INELEGIVEL" for r in conflict)
    divergent = [r for r in rows if r["dia"] and r["dia"].day == 2]
    assert {r["bandeira"] for r in divergent} == {"Bandeira A", "Bandeira B"}
    assert all(r["atributos_divergentes"] == ["bandeira"] for r in divergent)
    assert len({tuple(r["representante"].values()) for r in divergent}) == 1
    assert sum(r["contribuinte_preco"] for r in divergent) == 1
    assert all(
        r["elegibilidades"]["bandeira"]["estado"] == "INELEGIVEL" for r in divergent
    )
    without_date = (
        pq.ParquetFile(result.directory / "observations-sem-data.parquet")
        .read()
        .to_pylist()
    )
    assert (
        len(without_date) == 2
        and sum(r["disposicao"] == "DUPLICATA_EXATA" for r in without_date) == 1
    )
    assert all(
        r["elegibilidades"]["historico"]["estado"] == "ELEGIVEL" for r in without_date
    )

    reshuffled = replace(extraction, files=tuple(reversed(extraction.files)))
    changed = RunContext(config, EventLog(config.log_dir, config.log_level))
    assert (
        _normalized_rows(NormalizeTask(batch_size=5).execute(changed, reshuffled))
        == rows
    )
    cli = subprocess.run(
        [
            sys.executable,
            "-m",
            "fpip",
            "normalize",
            "--root",
            str(workspace),
            "--extraction",
            str(extraction.directory),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert json.loads(cli.stdout)["records"] == 9


def test_iqr_uses_all_batches_and_keeps_valid_high_price(workspace):
    rows = [
        _row(**{"Data da Coleta": f"{day:02}/01/2025", "Valor de Venda": str(price)})
        for day, price in enumerate([1, 2, 3, 4, 20], 1)
    ]
    _manifest(workspace, anp={"body": _body(rows)})
    cfg = load_config(cwd=workspace, environ={}, default_output="data/interim")
    ext = run_extraction(cfg)
    ctx = RunContext(cfg, EventLog(cfg.log_dir, cfg.log_level))
    result = NormalizeTask(batch_size=2).execute(ctx, ext)
    assert [x["sinal_iqr"] for x in _normalized_rows(result)] == [
        False,
        False,
        False,
        False,
        True,
    ]
    assert all(x["contribuinte_preco"] for x in _normalized_rows(result))


@pytest.mark.parametrize("problem", ["hash", "scale", "overflow", "inside", "schema"])
def test_normalization_fails_safely(workspace, problem):
    price = {
        "scale": "0," + "0" * 34 + "1",
        "overflow": "9" * 35,
    }.get(problem, "6,10")
    _manifest(workspace, anp={"body": _body([_row(**{"Valor de Venda": price})])})
    cfg = load_config(cwd=workspace, environ={}, default_output="data/interim")
    ext = run_extraction(cfg)
    if problem == "hash":
        with (ext.directory / ext.files[0].artifact).open("ab") as stream:
            stream.write(b"changed")
    if problem == "schema":
        ext = replace(ext, records=ext.records + 1)
    if problem == "inside":
        with pytest.raises(ConfigError):
            run_normalization(replace(cfg, output_dir=ext.directory / "private"), ext)
    else:
        with pytest.raises(PipelineError) as error:
            run_normalization(cfg, ext)
        expected = {
            "hash": IntegrityError,
            "schema": IntegrityError,
            "scale": SchemaError,
            "overflow": PersistenceError,
        }[problem]
        assert isinstance(error.value.__cause__, expected)
    assert not list(cfg.output_dir.glob("normalization-*"))
    assert not list(cfg.output_dir.glob(".normalize-*"))


@pytest.mark.parametrize(
    "problem", ["reference_ordinal", "parquet_schema", "manifest_path"]
)
def test_revalidated_bytes_still_have_to_match_contract(workspace, problem):
    _manifest(workspace, anp={"body": _body([_row()])})
    cfg = load_config(cwd=workspace, environ={}, default_output="data/interim")
    ext = run_extraction(cfg)
    if problem == "manifest_path":
        with pytest.raises(SchemaError):
            read_extraction(ext.directory / "missing")
        return

    item = ext.files[0 if problem == "parquet_schema" else 1]
    path = ext.directory / item.artifact
    if problem == "parquet_schema":
        pq.write_table(pa.table({"other": ["X"]}), path)
    else:
        contents = json.loads(path.read_text(encoding="utf-8"))
        contents[0]["ordinal"] = 42
        path.write_text(json.dumps(contents), encoding="utf-8")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    updated = replace(
        ext,
        files=tuple(
            replace(file, artifact_bytes=path.stat().st_size) if file is item else file
            for file in ext.files
        ),
        artifacts=tuple(
            replace(artifact, sha256=digest)
            if artifact.path.name == path.name
            else artifact
            for artifact in ext.artifacts
        ),
    )
    with pytest.raises(PipelineError) as error:
        run_normalization(cfg, updated)
    expected = SchemaError if problem == "parquet_schema" else IntegrityError
    assert isinstance(error.value.__cause__, expected)
    assert not list(cfg.output_dir.glob("normalization-*"))


def test_normalization_cli_reopens_and_reports_a_typed_failure(workspace, capsys):
    _manifest(workspace, anp={"body": _body([_row()])})
    cfg = load_config(cwd=workspace, environ={}, default_output="data/interim")
    ext = run_extraction(cfg)
    command = [
        "normalize",
        "--root",
        str(workspace),
        "--extraction",
        str(ext.directory),
    ]
    assert main(command) == 0
    assert json.loads(capsys.readouterr().out)["records"] == 1
    (ext.directory / ext.files[0].artifact).unlink()
    assert main(command) == 1
    assert "IntegrityError" in capsys.readouterr().err
