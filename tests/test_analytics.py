"""Composição e reconciliação dos produtos com tabelas sintéticas."""

import json
from collections import Counter
from dataclasses import replace
from decimal import Decimal
from uuid import uuid4

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from test_extraction import _manifest
from test_geography import reference
from test_inflation import rate_envelopes
from test_normalization import _body, _row, _two_partitions

from fpip.cli import main
from fpip.config import load_config
from fpip.core import RunContext
from fpip.errors import ConfigError, IntegrityError, PipelineError, SchemaError
from fpip.events import EventLog
from fpip.extract.result import file_hash
from fpip.extract.task import run_extraction
from fpip.transform.analytics import (
    AnalyticalTransformTask,
    AnalyticsTask,
    read_integration,
    run_analytics,
)
from fpip.transform.integration import TransformTask
from fpip.transform.partition import REJECTED_SCHEMA
from fpip.transform.reconcile import ordered, upstream_rows


def _case(workspace):
    def row(day, amount, product="GASOLINA", **extra):
        return _row(
            **{
                "Data da Coleta": day,
                "Valor de Venda": amount,
                "Produto": product,
                **extra,
            }
        )

    anp = [
        row("01/01/2025", "2,00", "ETANOL"),
        row("01/01/2025", "4,00", Bandeira="Marca"),
        row("02/01/2025", "6,00", "ETANOL"),
        row("02/01/2025", "8,00", Bandeira=" MARCA "),
        row("03/01/2025", "10,00", Municipio="X Dois", Bandeira=" "),
        row("01/02/2025", "7,10", Municipio="Desconhecido"),
        row("data inválida", "4,00"),
        (" ",) * 16,
    ]
    loc = [
        reference(2300000, "São X", "CE")["registro"],
        reference(2300001, "X Dois", "CE", ordinal=2)["registro"],
    ]
    path, entries = _manifest(
        workspace,
        anp={"body": _body(anp)},
        ibge=json.dumps(loc),
        bcb=json.dumps([envelope["registro"] for envelope in rate_envelopes()]),
    )
    entries[1]["period"] = {"observed_on": "2026-12-04"}
    path.write_text(json.dumps({"files": entries}), encoding="utf-8")
    config = load_config(cwd=workspace, environ={}, default_output="data/interim")
    return config, run_extraction(config)


def _context(config):
    return RunContext(config, EventLog(config.log_dir, config.log_level))


def _persistent(result):
    manifest = json.loads(
        (result.directory / "analytics.json").read_text(encoding="utf-8")
    )
    for entry in manifest["artifacts"]:
        path = result.directory / entry["path"]
        with pq.ParquetFile(path) as parquet:
            assert (
                parquet.schema_arrow.metadata[b"fpip.contract"].decode()
                == entry["schema"]
            )
        assert file_hash(path) == entry["sha256"]
    return manifest


def test_analytic_transform_consumes_only_the_previous_artifacts(workspace):
    config, extraction = _case(workspace)
    for item in extraction.files:
        (workspace / item.path).unlink()
    config.manifest.unlink()
    result = AnalyticalTransformTask().execute(_context(config), extraction)
    manifest = _persistent(result)
    assert result.history.normalization.extraction is extraction
    assert manifest["upstream"]["anp_lidas"] == 8
    assert manifest["upstream"]["integradas"] == 7
    assert manifest["upstream"]["rejeicoes_primarias"] == {"SEM_CONTEUDO": 1}
    assert manifest["pairs"]["pares_completos"] == 2
    assert manifest["pairs"]["orfas_gasolina"] == 2
    assert manifest["pairs"]["inelegiveis_gasolina"] == 1
    assert all(manifest["products"][f"DP-0{i}"] for i in range(1, 6))
    quality = pq.read_table(result.directory / "quality.parquet").to_pylist()
    assert sum(r["numerador"] for r in quality if r["metrica"] == "rejeitadas") == 1
    assert (
        sum(r["numerador"] for r in quality if r["metrica"] == "incidencias_rejeitadas")
        == 1
    )
    missing = [
        r
        for r in quality
        if r["mes"] == "SEM_INFORMACAO" and r["metrica"] == "origens_observadas"
    ]
    assert missing and all(not r["n_dias"] and not r["n_meses"] for r in missing)
    coverage = {
        r["territorio"]: r
        for r in quality
        if r["recorte"] == "execucao" and r["metrica"] == "cobertura_municipal"
    }
    assert coverage["BR"]["n_meses"] == 2 and coverage["CE"]["n_meses"] == 1


def test_batch_boundaries_and_cli_roundtrip(workspace, capsys):
    config, extraction = _case(workspace)
    history = TransformTask().execute(_context(config), extraction)
    rebuilt = read_integration(history.directory)
    assert rebuilt.records == history.records and rebuilt.artifacts == history.artifacts
    result = AnalyticsTask(batch_size=1).execute(_context(config), rebuilt)
    territorial = pq.read_table(result.directory / "territorial.parquet").to_pylist()
    january = {
        r["ponderacao"]: r
        for r in territorial
        if (r["nivel"], r["produto"], r["medida"], r["mes"])
        == ("UF", "GASOLINA", "nominal", "2025-01")
    }
    assert january["observacoes"]["denominador"] == 3
    assert january["observacoes"]["media"] == Decimal("7.33333333")
    assert january["observacoes"]["mediana"] == Decimal(8)
    assert january["municipios_peso_igual"]["media"] == Decimal(8)
    assert january["municipios_peso_igual"]["denominador"] == 2
    paired = pq.read_table(result.directory / "ethanol_gasoline.parquet").to_pylist()
    city = next(
        r
        for r in paired
        if r["territorio"] == "2300000" and r["estimando"] == "municipio_mes"
    )
    assert city["razao"] == Decimal("0.666666666666667")
    country = next(
        r for r in paired if r["territorio"] == "BR" and r["mes"] == "2025-01"
    )
    assert country["razao"] == Decimal("0.625")
    jan_gas = [
        r
        for r in pq.read_table(result.directory / "brands.parquet").to_pylist()
        if (r["nivel"], r["produto"], r["medida"], r["mes"])
        == ("UF", "GASOLINA", "nominal", "2025-01")
    ]
    assert {r["bandeira"] for r in jan_gas} == {"Marca", " MARCA "}
    assert {r["n_obs"] for r in jan_gas} == {1}
    args = [
        "analyze",
        "--root",
        str(workspace),
        "--integration",
        str(history.directory),
    ]
    assert main(args) == 0
    response = json.loads(capsys.readouterr().out)
    assert response["products"] == result.counts
    other = config.output_dir / response["directory"]
    for filename in (
        "territorial.parquet",
        "brands.parquet",
        "ethanol_gasoline.parquet",
        "quality.parquet",
    ):
        a = pq.read_table(result.directory / filename).drop_columns(["execucao"])
        b = pq.read_table(other / filename).drop_columns(["execucao"])
        assert a.equals(b)


def test_descriptive_price_and_structural_conflicts_stay_separate(workspace):
    _two_partitions(workspace)
    config = load_config(cwd=workspace, environ={}, default_output="data/interim")
    history = TransformTask().execute(_context(config), run_extraction(config))
    result = run_analytics(config, history)
    quality = pq.read_table(result.directory / "quality.parquet").to_pylist()
    assert (
        sum(r["numerador"] for r in quality if r["metrica"] == "largura_invalida") == 1
    )
    reject = _persistent(result)["upstream"]
    assert reject["integradas"] == 9
    assert reject["rejeicoes_primarias"] == {"SEM_CONTEUDO": 1, "LARGURA_INVALIDA": 1}
    brand = pq.read_table(result.directory / "brands.parquet").to_pylist()
    assert all(r["n_obs"] == 0 for r in brand if r["mes"] == "2025-07")
    territorial = pq.read_table(result.directory / "territorial.parquet").to_pylist()
    july = [
        r
        for r in territorial
        if (r["nivel"], r["mes"], r["medida"], r["ponderacao"])
        == ("BRASIL", "2025-07", "nominal", "observacoes")
    ]
    assert len(july) == 1 and july[0]["n_obs"] == 1


@pytest.mark.parametrize("case", ["hash", "declaration", "missing", "workdir", "batch"])
def test_invalid_input_is_rejected_before_promotion(workspace, case):
    config, extraction = _case(workspace)
    history = TransformTask().execute(_context(config), extraction)
    if case == "workdir":
        with pytest.raises(ConfigError, match="Saída"):
            run_analytics(
                replace(config, output_dir=history.directory / "inside"), history
            )
        return
    if case == "batch":
        with pytest.raises(ValueError):
            AnalyticsTask(batch_size=0)
        return
    if case == "missing":
        with pytest.raises(SchemaError):
            read_integration(history.directory / "invalid")
        return
    if case == "hash":
        (history.directory / "geography.parquet").write_bytes(b"changed")
    else:
        history = replace(history, run_id=uuid4())
    with pytest.raises(PipelineError) as failure:
        run_analytics(config, history)
    assert isinstance(failure.value.__cause__, IntegrityError)
    assert not list(config.output_dir.glob("analytics-*"))
    assert not list(config.output_dir.glob(".analytics-*"))


def test_rejection_count_uses_only_primary_destination(tmp_path):
    table = pa.Table.from_pylist(
        [
            {
                "execucao": "test",
                "origem": {"snapshot": "fake", "membro": "member", "ordinal": 2},
                "snapshot": "fake",
                "membro": "member",
                "ordinal": 2,
                "fonte": "ANP",
                "periodo_fonte": "{}",
                "disposicao": "REJEITADO",
                "motivo_primario": "A",
                "motivos": ["A", "B", "C", "C"],
            }
        ],
        schema=REJECTED_SCHEMA,
    )
    path = tmp_path / "rejected.parquet"
    pq.write_table(table, path)
    from types import SimpleNamespace

    extraction = SimpleNamespace(
        records=1,
        files=(
            SimpleNamespace(
                source="ANP",
                snapshot="fake",
                logical_records=1,
                records=1,
                malformed=0,
            ),
        ),
    )
    intake = {
        "rejected": 1,
        "by_snapshot": {
            "fake": {
                "estruturais": 1,
                "compra_ausente": 0,
                "complemento_ausente": 0,
                "bairro_ausente": 0,
            }
        },
    }
    rows, totals = upstream_rows(
        "test", intake, extraction, path, Counter(), {"fake": bytearray(3)}
    )
    assert totals["rejeicoes_primarias"] == {"A": 1}
    assert (
        sum(r["numerador"] for r in rows if r["metrica"] == "incidencias_rejeitadas")
        == 3
    )
    assert totals["rejeitadas"] == 1
    with pytest.raises(IntegrityError, match="repetida"):
        upstream_rows(
            "test", intake, extraction, path, Counter(), {"fake": bytearray([0, 0, 1])}
        )
    with pytest.raises(IntegrityError, match="Chave"):
        ordered([rows[0], rows[0]])
