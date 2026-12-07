"""Encadeamento real dos contratos usando apenas fixtures públicas."""

import json
import subprocess
import sys
from dataclasses import replace
from decimal import Decimal

import pyarrow.parquet as pq
import pytest
from test_extraction import _manifest
from test_geography import reference
from test_inflation import rate_envelopes
from test_normalization import _body, _row, _two_partitions

from fpip.cli import main
from fpip.config import load_config
from fpip.core import RunContext
from fpip.errors import ConfigError, IntegrityError, PipelineError
from fpip.events import EventLog
from fpip.extract.task import run_extraction
from fpip.transform.integration import IntegrateTask, TransformTask, run_integration
from fpip.transform.result import read_normalization
from fpip.transform.task import run_normalization


def _inputs(workspace):
    anp = _body(
        [
            _row(**{"Data da Coleta": "31/01/2025"}),
            _row(**{"Municipio": "Desconhecido", "Data da Coleta": "01/02/2025"}),
            _row(
                **{"Municipio": "", "Estado - Sigla": "", "Data da Coleta": "inválida"}
            ),
            _row(
                **{
                    "Municipio": "SANTANA DO LIVRAMENTO",
                    "Estado - Sigla": "RS",
                    "Data da Coleta": "01/06/2026",
                    "Valor de Venda": "4,125",
                }
            ),
        ]
    )
    geo = [
        reference(2300000, "São X", "CE")["registro"],
        reference(4317103, "Sant'Ana do Livramento", "RS", ordinal=2)["registro"],
    ]
    manifest, entries = _manifest(
        workspace,
        anp={"body": anp},
        ibge=json.dumps(geo),
        bcb=json.dumps([r["registro"] for r in rate_envelopes()]),
    )
    entries[1]["period"] = {"observed_on": "2026-12-04"}
    manifest.write_text(json.dumps({"files": entries}), encoding="utf-8")
    return load_config(cwd=workspace, environ={}, default_output="data/interim")


def _integrated(result):
    with pq.ParquetFile(result.directory / "geography.parquet") as source:
        assert source.schema_arrow.metadata[b"fpip.contract"] == b"CD-006/v1"
    return [
        row
        for path in sorted(result.directory.glob("integrated-*.parquet"))
        for row in pq.ParquetFile(path).read().to_pylist()
    ]


def test_transformation_composes_normalization_and_both_left_joins(workspace):
    config = _inputs(workspace)
    extraction = run_extraction(config)
    for item in extraction.files:
        (workspace / item.path).unlink()
    config.manifest.unlink()
    context = RunContext(config, EventLog(config.log_dir, config.log_level))
    result = TransformTask().execute(context, extraction)
    assert result.normalization.extraction is extraction
    assert result.records == 4
    rows = {row["ordinal"]: row for row in _integrated(result)}
    assert rows.keys() == {2, 3, 4, 5}
    assert [rows[key]["estado_geo"] for key in sorted(rows)] == [
        "UNICO",
        "AUSENTE",
        "INCOMPLETO",
        "UNICO",
    ]
    assert rows[2]["cod_municipio"] == "2300000"
    assert (rows[2]["uf_id"], rows[2]["regiao_id"]) == ("23", "2")
    assert (rows[2]["mes"], rows[2]["taxa"]) == ("2025-01", Decimal("0.93"))
    assert (rows[3]["mes"], rows[3]["taxa"]) == ("2025-02", Decimal("-0.17"))
    assert rows[3]["cod_municipio"] is None and rows[3]["venda_real"] is not None
    assert rows[3]["elegibilidades"]["geografia"]["estado"] == "INELEGIVEL"
    assert rows[3]["elegibilidades"]["preco"]["estado"] == "ELEGIVEL"
    assert rows[4]["estado_tempo"] == "INCOMPLETO" and rows[4]["venda_real"] is None
    assert rows[5]["metodo_geo"] == "ALIAS_DOCUMENTAL"
    assert rows[5]["fator"] == Decimal(1)
    assert rows[5]["venda_real"].as_tuple() == Decimal("4.12500000").as_tuple()
    assert rows[5]["chave_negocio"]["cnpj"] == rows[5]["cnpj"] == "00000000000191"
    assert rows[5]["origem"] == rows[5]["origens_grupo"][0]
    assert all(row["execucao"] == str(extraction.run_id) for row in rows.values())
    manifest = json.loads(
        (result.directory / "integration.json").read_text(encoding="utf-8")
    )
    assert manifest["geography"]["unique_before_alias"] == 1
    assert manifest["ipca"]["states"] == {"UNICO": 3, "INCOMPLETO": 1}
    assert manifest["geography"]["territorial"]["CE"] == 1
    assert all(
        p["origin_sha256_before"] == p["origin_sha256_after"]
        for p in manifest["partitions"].values()
    )


def test_integration_cli_reopens_normalized_artifacts(workspace, capsys):
    cfg = _inputs(workspace)
    normalized = run_normalization(cfg, run_extraction(cfg))
    rebuilt = read_normalization(normalized.directory, normalized.extraction.directory)
    assert (
        rebuilt.directory == normalized.directory
        and rebuilt.records == normalized.records
    )
    args = [
        "integrate",
        "--root",
        str(workspace),
        "--normalization",
        str(normalized.directory),
    ]
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["records"] == 4
    completed = subprocess.run(
        [sys.executable, "-m", "fpip", *args],
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(completed.stdout)["records"] == 4


def test_existing_conflicts_and_duplicates_keep_identity_and_state(workspace):
    _two_partitions(workspace)
    cfg = load_config(cwd=workspace, environ={}, default_output="data/interim")
    normalized = run_normalization(cfg, run_extraction(cfg))
    context = RunContext(cfg, EventLog(cfg.log_dir, cfg.log_level))
    result = IntegrateTask(batch_size=2).execute(context, normalized)
    rows = _integrated(result)
    assert result.records == normalized.records == len(rows) == 9
    for disposition, size in (
        ("CONFLITO_PRECO", 2),
        ("DUPLICATA_EXATA", None),
        ("DIVERGENCIA_DESCRITIVA", 2),
    ):
        group = [r for r in rows if r["disposicao"] == disposition]
        assert group
        if size:
            assert all(len(r["origens_grupo"]) == size for r in group)
        else:
            assert all(len(r["origens_grupo"]) > 1 for r in group)
    assert all(row["venda_real"] is None for row in rows)
    assert any("CADEIA_IPCA_INCOMPLETA" in row["motivos"] for row in rows)


@pytest.mark.parametrize("tamper", ["hash", "lineage", "nested_output", "batch"])
def test_integration_rejects_bad_inputs_without_promoting_outputs(workspace, tamper):
    cfg = _inputs(workspace)
    normalized = run_normalization(cfg, run_extraction(cfg))
    if tamper == "nested_output":
        with pytest.raises(ConfigError, match="Saída"):
            run_integration(
                replace(cfg, output_dir=normalized.directory / "inside"), normalized
            )
        return
    if tamper == "batch":
        with pytest.raises(ValueError):
            IntegrateTask(batch_size=0)
        return
    if tamper == "hash":
        next(normalized.directory.glob("observations-*.parquet")).write_bytes(
            b"changed"
        )
    else:
        normalized = replace(normalized, records=normalized.records + 1)
    with pytest.raises(PipelineError) as error:
        run_integration(cfg, normalized)
    assert isinstance(error.value.__cause__, IntegrityError)
    assert not list(cfg.output_dir.glob("integration-*"))
    assert not list(cfg.output_dir.glob(".integrate-*"))
