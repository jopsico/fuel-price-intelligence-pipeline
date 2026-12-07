"""Contratos finais, execução sequencial e falhas controladas da publicação."""

import csv
import json
import subprocess
import sys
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
from fpip.errors import IntegrityError, PersistenceError
from fpip.extract.result import file_hash
from fpip.load import task
from fpip.load.publish import current, promote
from fpip.load.schemas import decode, encode

ARGS = ["run", "--mode", "local"]


def prepare(workspace):
    rows = [
        _row(**{"Produto": "ETANOL", "Valor de Venda": "4,125"}),
        _row(**{"Bandeira": r"\N"}),
        _row(**{"Data da Coleta": "02/01/2025", "Bandeira": " MARCA "}),
        (" ",) * 16,
    ]
    _manifest(
        workspace,
        anp={"body": _body(rows)},
        ibge=json.dumps([reference(2300000, "São X", "CE")["registro"]]),
        bcb=json.dumps([r["registro"] for r in rate_envelopes()]),
    )
    return load_config(cwd=workspace, environ={})


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(version):
    manifest = read_json(version / "manifest.json")
    assert manifest["upstream"]["rejeitadas"] == 1
    assert manifest["integrated_origins"] == manifest["products"]["DP-01"] == 3
    assert len(manifest["snapshots"]) == 3
    for entry in manifest["files"]:
        path = version / entry["path"]
        assert file_hash(path) == entry["sha256"]
        assert path.stat().st_size == entry["bytes"]
        if path.suffix == ".csv":
            with path.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            assert len(rows) == entry["rows"]
        elif path.suffix == ".json":
            quality = read_json(path)
            assert len(quality["metricas"]) == entry["rows"]
            assert any(
                m["uso"] == "DP-05" and m["numerador"] == entry["rows"]
                for m in quality["metricas"]
            )
            assert any(
                e["tarefa"] == "load" and e["estado_execucao"] == "prepared"
                for e in quality["tarefas"]
            )
        else:
            table = pq.read_table(path)
            assert table.num_rows == entry["rows"]
            assert table.schema.metadata[b"fpip.contract"] == b"CD-008/v1"
            assert Decimal("4.125") in table["venda"].to_pylist()
    return manifest


def test_real_cli_composition_reloads_products_and_repeats_on_fixtures(workspace):
    config = prepare(workspace)
    completed = subprocess.run(
        [sys.executable, "-m", "fpip", *ARGS, "--root", str(workspace)],
        check=True,
        capture_output=True,
        text=True,
    )
    cli = json.loads(completed.stdout)
    first = config.output_dir / cli["directory"]
    assert current(config.output_dir)["sha256"] == file_hash(first / "manifest.json")
    initial = check(first)
    outcome = task.run_pipeline(config)
    final = check(outcome.manifest.directory)
    assert initial["products"] == final["products"]
    assert final["base_run_id"] == initial["run_id"]
    assert current(config.output_dir)["run_id"] != initial["run_id"]
    for entry in initial["files"]:
        left, right = first / entry["path"], outcome.manifest.directory / entry["path"]
        if left.suffix == ".csv":
            assert left.read_text(encoding="utf-8").replace(
                initial["run_id"], final["run_id"]
            ) == right.read_text(encoding="utf-8")
        elif left.suffix == ".parquet":
            assert (
                pq.read_table(left)
                .drop_columns(["execucao"])
                .equals(pq.read_table(right).drop_columns(["execucao"]))
            )
        else:
            for key in ("execucao",):
                a, b = read_json(left)["metricas"], read_json(right)["metricas"]
                assert [{k: v for k, v in row.items() if k != key} for row in a] == [
                    {k: v for k, v in row.items() if k != key} for row in b
                ]
    events = [
        json.loads(line)
        for line in (config.log_dir / f"{outcome.manifest.run_id}.jsonl")
        .read_text()
        .splitlines()
    ]
    assert [(e["task"], e["status"]) for e in events] == [
        ("pipeline", "started"),
        ("extract", "started"),
        ("extract", "succeeded"),
        ("transform", "started"),
        ("transform", "succeeded"),
        ("load", "started"),
        ("load", "succeeded"),
        ("pipeline", "succeeded"),
    ]


@pytest.mark.parametrize(
    ("stage", "exit_code"),
    [
        ("extract", 1),
        ("transform", 1),
        ("write", 1),
        ("quality", 1),
        ("interrupt", 130),
        ("replace", 1),
    ],
)
def test_failure_preserves_published_version(workspace, monkeypatch, stage, exit_code):
    config = prepare(workspace)
    result = task.run_pipeline(config)
    pointer = current(config.output_dir)
    initial = check(result.manifest.directory)

    def fail(*args):
        if stage == "interrupt":
            raise KeyboardInterrupt
        raise OSError("falha controlada")

    if stage == "extract":
        monkeypatch.setattr(task.ExtractTask, "execute", fail)
    elif stage == "transform":
        monkeypatch.setattr(task.AnalyticalTransformTask, "execute", fail)
    elif stage == "replace":
        monkeypatch.setattr("fpip.load.publish.os.replace", fail)
    elif stage == "quality":
        monkeypatch.setattr(task, "_quality", fail)
    else:
        monkeypatch.setattr(task, "write_csv", fail)
    assert main([*ARGS, "--root", str(workspace)]) == exit_code
    assert current(config.output_dir) == pointer
    assert check(result.manifest.directory) == initial
    assert not list(config.output_dir.glob(".load-*"))
    assert not (config.output_dir / ".publish.lock").exists()
    versions = list((config.output_dir / "versions").iterdir())
    assert len(versions) == (2 if stage == "replace" else 1)
    assert all((version / "manifest.json").exists() for version in versions)
    logs = [
        json.loads(line)
        for log in config.log_dir.glob("*.jsonl")
        for line in log.read_text().splitlines()
    ]
    assert any(
        e["task"] == "pipeline"
        and e["status"] == ("interrupted" if stage == "interrupt" else "failed")
        for e in logs
    )


def test_equivalent_copies_are_linked_and_price_conflicts_remain(workspace):
    _two_partitions(workspace)
    config = load_config(cwd=workspace, environ={})
    version = task.run_pipeline(config).manifest.directory
    manifest = read_json(version / "manifest.json")
    history = [
        r
        for path in (version / "prices").glob("*.parquet")
        for r in pq.read_table(path).to_pylist()
    ]
    assert manifest["history_linked_copies"] > 0
    assert len(history) + manifest["history_linked_copies"] == 9
    assert all(
        r["disposicao"] not in ("DUPLICATA_EXATA", "REPETICAO_NORMALIZADA")
        for r in history
    )
    assert sum(r["disposicao"] == "CONFLITO_PRECO" for r in history) == 2
    origins = {
        (o["snapshot"], o["membro"], o["ordinal"])
        for row in history
        for o in row["origens_grupo"]
    }
    assert len(origins) == 9


@pytest.mark.parametrize(
    ("value", "kind"),
    [
        (None, pa.string()),
        ("", pa.string()),
        (r"\N", pa.string()),
        ("001", pa.string()),
        (Decimal("99999999999999999999999999.99999999"), pa.decimal128(34, 8)),
        (False, pa.bool_()),
        (12, pa.int64()),
    ],
)
def test_csv_literal_and_null_roundtrip(value, kind):
    assert decode(encode(value), pa.field("test", kind)) == value


@pytest.mark.parametrize(
    ("value", "kind"),
    [
        ("1.123", pa.decimal128(34, 8)),
        ("nan", pa.decimal128(34, 8)),
        ("yes", pa.bool_()),
        ("001", pa.int64()),
        (r"\N", pa.int64()),
    ],
)
def test_csv_rejects_noncanonical_values(value, kind):
    with pytest.raises(IntegrityError):
        decode(value, pa.field("test", kind, nullable=False))


def test_compare_and_swap_and_exclusive_lock(tmp_path):
    root = tmp_path / "processed"
    root.mkdir()
    staging = tmp_path / "prepared"
    staging.mkdir()
    run = str(uuid4())
    pointer = {
        "run_id": run,
        "manifest": f"versions/{run}/manifest.json",
        "sha256": "test",
    }
    with pytest.raises(IntegrityError, match="versão-base"):
        promote(root, staging, pointer, {"run_id": "old"})
    (root / ".publish.lock").write_text("123", encoding="ascii")
    with pytest.raises(PersistenceError, match="ocupada"):
        promote(root, staging, pointer, None)
    assert current(root) is None and staging.is_dir()


@pytest.mark.skipif(
    sys.platform != "win32", reason="Compartilhamento de arquivo Windows"
)
def test_open_current_on_windows_preserves_version_then_can_retry(workspace):
    config = prepare(workspace)
    original = task.run_pipeline(config).manifest
    pointer = config.output_dir / "current.json"
    with pointer.open("rb"):
        assert main([*ARGS, "--root", str(workspace)]) == 1
    assert current(config.output_dir)["run_id"] == str(original.run_id)
    updated = task.run_pipeline(config).manifest
    assert updated.run_id != original.run_id
    assert current(config.output_dir)["run_id"] == str(updated.run_id)
    assert check(updated.directory)["products"] == check(original.directory)["products"]


def test_trace_price_from_origin_to_group_and_back(workspace):
    def execute(price):
        _manifest(
            workspace,
            anp={
                "body": _body(
                    [
                        _row(**{"Valor de Venda": price}),
                        _row(
                            **{
                                "Data da Coleta": "02/01/2025",
                                "Valor de Venda": "8,00",
                            }
                        ),
                    ]
                )
            },
            ibge=json.dumps([reference(2300000, "São X", "CE")["registro"]]),
        )
        config = load_config(cwd=workspace, environ={})
        result = task.run_pipeline(config).manifest.directory
        with (result / "territorial.csv").open(newline="", encoding="utf-8") as stream:
            group = next(
                r
                for r in csv.DictReader(stream)
                if (r["nivel"], r["medida"], r["ponderacao"])
                == ("BRASIL", "nominal", "observacoes")
            )
        history = pq.read_table(result / "prices/2025-1.parquet").to_pylist()
        contributors = [
            r
            for r in history
            if r["produto"] == group["produto"]
            and r["unidade"] == group["unidade"]
            and r["mes"] == group["mes"]
            and r["contribuinte_preco"]
        ]
        assert len(contributors) == int(group["denominador"]) == 2
        assert [r["origem"]["ordinal"] for r in contributors] == [2, 3]
        assert {r["origem"]["snapshot"] for r in contributors} == {
            s["sha256"]
            for s in read_json(result / "manifest.json")["snapshots"]
            if s["source"] == "ANP"
        }
        return Decimal(group["media"])

    assert execute("2,00") == Decimal(5)
    assert execute("4,00") == Decimal(6)
