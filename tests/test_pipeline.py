"""Integração da infraestrutura com tarefas exclusivamente sintéticas."""

import inspect
import json
import logging
from itertools import count
from pathlib import PurePath
from uuid import uuid4

import pytest

from fpip.config import load_config
from fpip.core import (
    Artifact,
    ExtractedBatchSet,
    RunContext,
    RunManifest,
    Status,
    Task,
    TransformedProducts,
)
from fpip.errors import (
    IntegrityError,
    PersistenceError,
    PipelineError,
    SchemaError,
    ValidationIssue,
)
from fpip.events import EventLog
from fpip.pipeline import Pipeline, _execute


class SyntheticTask[Input, Output](Task[Input, Output]):
    """Adapta um comportamento de teste à interface de tarefa."""

    def __init__(self, operation):
        self.operation = operation

    def execute(self, context, value):
        return self.operation(context, value)


def context_for(workspace, level="INFO"):
    config = load_config({"log_level": level}, cwd=workspace, environ={})
    ticks = count(start=0, step=2)
    return RunContext(
        config, EventLog(config.log_dir, config.log_level), ticks.__next__
    )


def read_events(context):
    return [
        json.loads(line)
        for line in context.events.path.read_text(encoding="utf-8").splitlines()
    ]


@pytest.mark.parametrize("with_issue", [False, True])
def test_pipeline_consumes_results_in_sequence(workspace, with_issue):
    context = context_for(workspace, "DEBUG")
    calls = []
    artifact = Artifact(PurePath("synthetic.parquet"), "a" * 64, "synthetic-v1")
    issues = (ValidationIssue.MISSING_FIELD,) if with_issue else ()
    extract_result = ExtractedBatchSet(context.run_id, 6, (artifact,), issues)
    transform_result = TransformedProducts(context.run_id, 12, (artifact,))

    def extract(ctx, config):
        calls.append("extract")
        assert ctx is context
        assert config is context.config
        return extract_result

    def transform(ctx, extracted):
        calls.append("transform")
        assert extracted is extract_result
        assert extracted.records * 2 == transform_result.records
        assert extracted.artifacts[0].path == PurePath("synthetic.parquet")
        return transform_result

    def load(ctx, transformed):
        calls.append("load")
        assert transformed is transform_result
        return RunManifest(ctx.run_id, transformed.records)

    extract_task, transform_task, load_task = map(
        SyntheticTask, (extract, transform, load)
    )
    assert extract_task is not transform_task
    result = Pipeline(extract_task, transform_task, load_task).run(context)
    assert result.status is (
        Status.SUCCEEDED_WITH_DIAGNOSTICS if with_issue else Status.SUCCEEDED
    )
    assert result.manifest.records == 12
    assert calls == ["extract", "transform", "load"]
    events = read_events(context)
    assert [e["sequence"] for e in events] == list(range(1, 12))
    assert {e["run_id"] for e in events} == {str(context.run_id)}
    assert {e["duration_s"] for e in events if e["task"] != "pipeline"} == {2, None}
    assert events[-1]["duration_s"] == 14
    assert events[-1]["issues"] == int(with_issue)


@pytest.mark.parametrize("interrupted", [False, True])
def test_fatal_failure_stops_dependent_tasks_and_keeps_cause(workspace, interrupted):
    context = context_for(workspace)
    secret = "fictitious-credential"
    cause = KeyboardInterrupt(secret) if interrupted else IntegrityError(secret)

    def fail(ctx, value):
        raise cause

    def forbidden(ctx, value):
        pytest.fail("Dependent task was called")

    pipeline = Pipeline(
        SyntheticTask(fail), SyntheticTask(forbidden), SyntheticTask(forbidden)
    )
    with pytest.raises(KeyboardInterrupt if interrupted else PipelineError) as captured:
        pipeline.run(context)
    if interrupted:
        assert captured.value is cause
    else:
        assert captured.value.__cause__ is cause
        assert captured.value.stage == "extract"
    events = read_events(context)
    status, level = ("interrupted", "WARNING") if interrupted else ("failed", "ERROR")
    assert [(e["task"], e["status"]) for e in events] == [
        ("pipeline", "started"),
        ("extract", "started"),
        ("extract", status),
        ("transform", "skipped"),
        ("load", "skipped"),
        ("pipeline", status),
    ]
    assert events[2]["duration_s"] == 2
    assert events[2]["level"] == level
    assert secret not in context.events.path.read_text(encoding="utf-8")
    assert not any(e["level"] == "DEBUG" for e in events)


@pytest.mark.parametrize("wrong_result", ["run", "type", "count"])
def test_pipeline_checks_result_contract(workspace, wrong_result):
    context = context_for(workspace)
    bad_result = {
        "run": ExtractedBatchSet(uuid4(), 0),
        "type": RunManifest(context.run_id, 0),
        "count": ExtractedBatchSet(context.run_id, -1),
    }[wrong_result]
    task = SyntheticTask(lambda ctx, value: bad_result)
    with pytest.raises(PipelineError) as error:
        Pipeline(task, task, task).run(context)
    assert type(error.value.__cause__) is (
        IntegrityError if wrong_result == "run" else SchemaError
    )


def test_abstract_task_rejects_missing_implementation():
    with pytest.raises(TypeError, match="abstract"):
        Task()


def test_decorator_preserves_metadata_and_execution_contract(workspace):
    context = context_for(workspace, "DEBUG")
    result = ExtractedBatchSet(context.run_id, 1)
    task = SyntheticTask(lambda ctx, value: result)
    original = _execute.__wrapped__
    assert _execute.__name__ == original.__name__
    assert inspect.signature(_execute) == inspect.signature(original)
    from fpip.core import Stage

    with context.events:
        assert (
            original(context, Stage.EXTRACT, task, context.config, ExtractedBatchSet)
            is result
        )
        assert (
            _execute(context, Stage.EXTRACT, task, context.config, ExtractedBatchSet)
            is result
        )
    assert [event["status"] for event in read_events(context)] == [
        "result_validated",
        "started",
        "result_validated",
        "succeeded",
    ]


def test_event_files_are_isolated_and_handlers_are_closed(workspace):
    before = list(logging.getLogger().handlers)
    first, second = (context_for(workspace) for _ in range(2))
    for context in (first, second):
        extract = SyntheticTask(lambda ctx, value: ExtractedBatchSet(ctx.run_id, 1))
        transform = SyntheticTask(
            lambda ctx, value: TransformedProducts(ctx.run_id, value.records)
        )
        load = SyntheticTask(lambda ctx, value: RunManifest(ctx.run_id, value.records))
        Pipeline(extract, transform, load).run(context)
        events = read_events(context)
        assert len(events) == 8
        assert context.events._logger.handlers == []
        assert {e["level"] for e in events} == {"INFO"}
        with pytest.raises(PersistenceError, match="abrir"), context.events:
            pytest.fail("Existing event log was opened for reuse")
    assert first.run_id != second.run_id
    assert list(logging.getLogger().handlers) == before


def test_log_write_failure_does_not_hide_task_cause(workspace, monkeypatch):
    context = context_for(workspace)
    emit = context.events.emit
    cause = IntegrityError("fictitious-detail")

    def lose_closing_events(level, stage, status, **details):
        if status in (Status.FAILED, Status.SKIPPED):
            raise PersistenceError("fictitious log write failure")
        emit(level, stage, status, **details)

    monkeypatch.setattr(context.events, "emit", lose_closing_events)

    def fail(ctx, value):
        raise cause

    task = SyntheticTask(fail)
    with pytest.raises(PipelineError) as error:
        Pipeline(task, task, task).run(context)
    assert error.value.__cause__ is cause
    assert cause.__notes__
    assert error.value.__notes__
    assert context.events._logger.handlers == []
