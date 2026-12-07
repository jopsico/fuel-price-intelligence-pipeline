"""Provas acadêmicas sobre as interfaces funcionais da aplicação."""

import inspect
import json
import subprocess
import sys
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import UUID

import pytest
from test_extraction import _manifest
from test_geography import reference
from test_normalization import _body, _row

from fpip import __all__, __version__
from fpip.config import LogLevel, load_config
from fpip.core import Stage, Status
from fpip.errors import FPIPError, SchemaError
from fpip.events import EventLog
from fpip.extract.manifest import load_manifest
from fpip.extract.readers import read_anp
from fpip.transform import normalize
from fpip.transform.geography import Geography
from fpip.transform.inflation import real_price


def test_tipos_contrato_assinatura_e_fatiamento():
    text = normalize.normalize_cnpj("00.000.000/0001-91")[0]
    assert type(text) is str and (text[:8], text[-2:]) == ("00000000", "91")
    assert normalize.normalize_cnpj("91") == (None, "CNPJ_FORMATO_INVALIDO")
    assert normalize.normalize_cep("01234-567") == ("01234567", "VALIDO")
    assert type(normalize.parse_price("5,25")[0]) is Decimal
    date_value = normalize.parse_day("01/01/2025")
    assert type(date_value) is date
    assert (
        type(normalize.raw_fields(dict(zip(normalize.ANP_HEADER, _row(), strict=True))))
        is tuple
    )
    signature = inspect.signature(normalize.geographic_search, follow_wrapped=True)
    assert signature.parameters["raw"].annotation is str
    assert signature.return_annotation == str | None
    assert normalize.geographic_search("  SÃO LUÍS ") == "sao luis"
    assert normalize.geographic_search(" ") is None
    assert "decimal" in normalize.parse_price.__doc__
    expectation = (Decimal("5.25"), "VALIDO")
    assert normalize.parse_price("5,25") == expectation
    assert normalize.parse_price(" 1 + 2 ") == (None, "VENDA_INVALIDA")
    assert normalize.parse_price("4,50\n5,00") == (None, "VENDA_INVALIDA")
    assert real_price(Decimal(8), Decimal("1.025")) - real_price(
        Decimal(8), Decimal(1)
    ) == Decimal("0.20")


def test_amostra_entrada_em_ordem_e_sem_mutacao(workspace):
    for days in ([], ["01/01/2025"], ["01/01/2025", "02/01/2025", "03/01/2025"]):
        source_rows = [_row(**{"Data da Coleta": d}) for d in days]
        manifest, _ = _manifest(workspace, anp={"body": _body(source_rows)})
        snapshot = load_manifest(manifest)[0]
        path = workspace / snapshot.path
        contents = path.read_bytes()
        with path.open("rb") as source:
            iterator = read_anp(source, snapshot)
            head = next(iterator, None)
            collected = ([head] if head is not None else []) + list(iterator)
        assert path.read_bytes() == contents
        assert len(collected) == len(source_rows)
        assert [row[11] for row in collected] == days
        if days:
            mapped = dict(zip(normalize.ANP_HEADER, collected[0], strict=True))
            assert normalize.raw_fields(mapped) == source_rows[0]
            product, unit, reasons = normalize.product_unit(
                mapped["Produto"], mapped["Unidade de Medida"]
            )
            assert (product, unit, reasons) == ("GASOLINA", "BRL/L", ())


def test_logging_com_duas_instancias_e_sigilo(tmp_path, monkeypatch):
    monkeypatch.setenv("FPIP_TOKEN", "SEGREDO_FICTICIO_F066")
    first = EventLog(tmp_path / "eventos novos", LogLevel.DEBUG)
    second = EventLog(tmp_path / "eventos novos", LogLevel.INFO)
    assert first.run_id != second.run_id and isinstance(first.run_id, UUID)
    for log in (first, second):
        assert log.records == ()
        with log:
            for level in LogLevel:
                log.emit(level, Stage.EXTRACT, Status.STARTED, records=2)
        text = log.path.read_text(encoding="utf-8")
        assert "SEGREDO_FICTICIO_F066" not in text
        records = list(map(json.loads, text.splitlines()))
        assert all(
            datetime.fromisoformat(row["timestamp"]).tzinfo == UTC for row in records
        )
        assert {row["level"] for row in records} == (
            {level.value for level in LogLevel}
            if log is first
            else {"INFO", "WARNING", "ERROR"}
        )
        assert len(log.records) == 4
    assert first.records[0] is not second.records[0]


def test_importacao_publica_em_consumidor_sem_efeitos(tmp_path):
    assert "__version__" in __all__ and "version" not in __all__
    assert __version__
    check = subprocess.run(
        [
            sys.executable,
            "-c",
            """
import logging
import sys
import importlib
hook = logging.StreamHandler()
root = logging.getLogger()
root.addHandler(hook)
original = (root.level, root.handlers[:])
from fpip import __version__
from fpip import *
assert '__version__' in globals() and 'version' not in globals()
package = sys.modules['fpip']
assert (root.level, root.handlers) == original
assert 'fpip.extract.task' not in sys.modules
assert package is importlib.import_module('fpip')
from fpip.transform.normalize import parse_price as parse
assert parse('2,5') == importlib.import_module('fpip.transform.normalize').parse_price('2,5')
from fpip.events import EventLog
assert (root.level, root.handlers) == original
import json
from pathlib import Path
from fpip import load
from fpip.load import current
from fpip.load.publish import current as implementation
assert load.__all__ == ['current'] and current is implementation
assert 'fpip.load.task' not in sys.modules
assert current(Path.cwd()) is None
run = '4339e229-6063-4dce-8882-ce3cf46d15b7'
pointer = {'run_id': run, 'manifest': f'versions/{run}/manifest.json'}
directory = Path('probe')
directory.mkdir()
(directory / 'current.json').write_text(json.dumps(pointer), encoding='utf-8')
assert current(directory) == pointer
""",
        ],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert check.stdout == check.stderr == ""
    assert [item.name for item in tmp_path.iterdir()] == ["probe"]


def test_oraculo_aaa_e_regressao():
    # Arrange
    spelling = " SÃO   LUÍS "
    expected = "sao luis"
    # Act
    actual = normalize.geographic_search(spelling)
    # Assert
    assert actual == expected
    with pytest.raises(AssertionError):
        assert actual == "sao lais"


@pytest.mark.parametrize("invalid", [None, True, "2300000", 0])
def test_dimensao_rejeita_codigo_invalido_com_causa(invalid):
    invalid_row = reference(invalid, "Exemplo", "CE")
    with pytest.raises(FPIPError, match="Identidade municipal") as failure:
        Geography([invalid_row])
    assert isinstance(failure.value, SchemaError)
    assert (
        Geography([reference(2300000, "Exemplo", "CE")])
        .resolve("EXEMPLO", "CE")[0]
        .code
        == "2300000"
    )


def test_transporte_substituivel_e_independente(workspace):
    from contextlib import contextmanager
    from io import BytesIO

    from fpip.core import RunContext
    from fpip.extract.task import ExtractTask
    from fpip.extract.transport import LocalTransport, Transport, make_transport, verify

    manifest, _ = _manifest(workspace, anp={"body": _body([_row()])})
    items = load_manifest(manifest)
    data = {item.sha256: (workspace / item.path).read_bytes() for item in items}
    config = load_config(cwd=workspace, environ={}, default_output="data/interim")
    local = make_transport(config.mode, config)
    assert isinstance(local, LocalTransport)
    from fpip.errors import AcquisitionError

    with pytest.raises(AcquisitionError, match="desconhecido"):
        make_transport("inexistente", config)

    class MemoryTransport(Transport):
        @contextmanager
        def open(self, snapshot):
            with BytesIO(data[snapshot.sha256]) as stream:
                verify(stream, snapshot)
                yield stream

    outputs = []
    for strategy in (local, MemoryTransport()):
        ctx = RunContext(config, EventLog(config.log_dir, config.log_level))
        task = (
            ExtractTask(strategy)
            if isinstance(strategy, LocalTransport)
            else ExtractTask(strategy, batch_size=1)
        )
        result = task.execute(ctx, config)
        outputs.append(result)
        assert result.directory.is_dir()
        assert {item.name for item in result.directory.iterdir()} == {
            artifact.path.name for artifact in result.artifacts
        }
    assert [(row.source, row.snapshot, row.records) for row in outputs[0].files] == [
        (row.source, row.snapshot, row.records) for row in outputs[1].files
    ]
    assert outputs[0].records == len(items)


def test_reescrita_textual_do_csv_de_preco(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    from fpip.load.schemas import write_csv
    from fpip.transform.indicators import PRICE_STATS, price_schema

    parquet, csv = tmp_path / "entrada.parquet", tmp_path / "saida.csv"
    row = {
        "execucao": "sintetica",
        "mes": "2025-01",
        "nivel": "BRASIL",
        "territorio": "BR",
        "produto": "GNV",
        "unidade": "BRL/m³",
        "medida": "nominal",
        "ponderacao": "observacoes",
        "denominador": 1,
        "n_obs": 1,
        "n_postos": 1,
        "n_municipios": 1,
        "n_dias": 1,
        "baixo_suporte": True,
        **dict.fromkeys(PRICE_STATS, Decimal("4.00000000")),
    }
    csv.write_text("conteúdo anterior\n", encoding="utf-8")
    pq.write_table(pa.Table.from_pylist([row], schema=price_schema()), parquet)
    assert write_csv(parquet, csv, "DP-02", "sintetica") == 1
    text = csv.read_text(encoding="utf-8")
    assert len(text.splitlines()) == 2 and "BRL/m³" in text and "4.00000000" in text
    row["media"] = Decimal("4.50000000")
    pq.write_table(pa.Table.from_pylist([row], schema=price_schema()), parquet)
    assert write_csv(parquet, csv, "DP-02", "sintetica") == 1
    assert "4.50000000" in csv.read_text(encoding="utf-8")


def test_decorador_funcional_encaminha_argumentos_e_causas(workspace):
    from functools import wraps

    from test_pipeline import SyntheticTask, context_for

    from fpip.core import ExtractedBatchSet
    from fpip.errors import PipelineError
    from fpip.pipeline import execute_task

    context = context_for(workspace, "DEBUG")
    result = ExtractedBatchSet(context.run_id, 2)

    @wraps(execute_task)
    def measured(*args, **kwargs):
        return execute_task(*args, **kwargs)

    assert measured.__doc__ == execute_task.__doc__
    assert measured.__name__ == execute_task.__name__
    assert inspect.signature(measured) == inspect.signature(execute_task)
    assert inspect.unwrap(measured) is inspect.unwrap(execute_task)

    def succeed(ctx, config):
        assert ctx is context and config is context.config
        return result

    with context.events:
        assert (
            measured(
                context,
                stage=Stage.EXTRACT,
                task=SyntheticTask(succeed),
                value=context.config,
                contract=ExtractedBatchSet,
            )
            is result
        )
        for expected in (
            SchemaError("fixture inválida"),
            RuntimeError("causa externa"),
        ):

            def fail(ctx, value, fault=expected):
                raise fault

            with pytest.raises(PipelineError) as caught:
                measured(
                    context=context,
                    stage=Stage.EXTRACT,
                    task=SyntheticTask(fail),
                    value=context.config,
                    contract=ExtractedBatchSet,
                )
            assert caught.value.__cause__ is expected
    assert [r["status"] for r in context.events.records].count("failed") == 2
    assert [r["status"] for r in context.events.records].count("succeeded") == 1
