"""Orquestração sequencial dos contratos centrais."""

from collections.abc import Callable
from dataclasses import replace
from functools import wraps
from pathlib import Path

from fpip.config import Config, LogLevel
from fpip.core import (
    ExtractedBatchSet,
    RunContext,
    RunManifest,
    RunOutcome,
    Stage,
    Status,
    StepResult,
    Task,
    TransformedProducts,
)
from fpip.errors import IntegrityError, PersistenceError, PipelineError, SchemaError


def observe_task[Input, Output: StepResult](
    execute: Callable[
        [RunContext, Stage, Task[Input, Output], Input, type[Output]], Output
    ],
) -> Callable[[RunContext, Stage, Task[Input, Output], Input, type[Output]], Output]:
    """Registra início, duração e desfecho de uma tarefa, preservando seu contrato."""

    @wraps(execute)
    def observed(
        context: RunContext,
        stage: Stage,
        task: Task[Input, Output],
        value: Input,
        contract: type[Output],
    ) -> Output:
        start = context.clock()
        context.events.emit(LogLevel.INFO, stage, Status.STARTED)
        try:
            result = execute(context, stage, task, value, contract)
        except KeyboardInterrupt as error:
            _record_failure(context, stage, start, error, Status.INTERRUPTED)
            raise
        except Exception as error:
            _record_failure(context, stage, start, error, Status.FAILED)
            raise PipelineError(stage) from error
        status, level = _completion(bool(result.issues))
        context.events.emit(
            level,
            stage,
            status,
            duration=context.clock() - start,
            records=result.records,
            issues=len(result.issues),
        )
        return result

    return observed


@observe_task
def _execute[Input, Output: StepResult](
    context: RunContext,
    stage: Stage,
    task: Task[Input, Output],
    value: Input,
    contract: type[Output],
) -> Output:
    result = task.execute(context, value)
    if not isinstance(result, contract):
        raise SchemaError("Resultado incompatível com o contrato da etapa.")
    if result.run_id != context.run_id:
        raise IntegrityError("Resultado pertence a outra execução.")
    if type(result.records) is not int or result.records < 0:
        raise SchemaError("Contagem do resultado inválida.")
    context.events.emit(LogLevel.DEBUG, stage, Status.RESULT_VALIDATED)
    return result


# A CLI também pode instrumentar uma única etapa sem simular as demais.
execute_task = _execute


def _completion(has_issues: bool) -> tuple[Status, LogLevel]:
    if has_issues:
        return Status.SUCCEEDED_WITH_DIAGNOSTICS, LogLevel.WARNING
    return Status.SUCCEEDED, LogLevel.INFO


def _record_failure(
    context: RunContext,
    stage: Stage,
    start: float,
    error: BaseException,
    status: Status,
) -> None:
    level = LogLevel.ERROR if status is Status.FAILED else LogLevel.WARNING
    try:
        context.events.emit(level, stage, status, duration=context.clock() - start)
    except PersistenceError:
        error.add_note("Falha adicional ao gravar o desfecho da execução.")


class Pipeline:
    """Encadeia três tarefas concretas pelos contratos de resultado."""

    def __init__(
        self,
        extract: Task[Config, ExtractedBatchSet],
        transform: Task[ExtractedBatchSet, TransformedProducts],
        load: Task[TransformedProducts, RunManifest],
    ) -> None:
        """Recebe as três tarefas já constituídas."""
        self._extract = extract
        self._transform = transform
        self._load = load

    def run(self, context: RunContext, *, interim: Path | None = None) -> RunOutcome:
        """Executa cada etapa uma vez e devolve o manifesto final."""
        stages = (Stage.EXTRACT, Stage.TRANSFORM, Stage.LOAD)
        stage = Stage.EXTRACT
        working = (
            replace(context, config=replace(context.config, output_dir=interim))
            if interim is not None
            else context
        )
        with context.events:
            start = context.clock()
            context.events.emit(LogLevel.INFO, Stage.PIPELINE, Status.STARTED)
            try:
                extracted = _execute(
                    working, stage, self._extract, working.config, ExtractedBatchSet
                )
                stage = Stage.TRANSFORM
                transformed = _execute(
                    working, stage, self._transform, extracted, TransformedProducts
                )
                stage = Stage.LOAD
                manifest = _execute(
                    context, stage, self._load, transformed, RunManifest
                )
            except (PipelineError, PersistenceError, KeyboardInterrupt) as error:
                status = (
                    Status.INTERRUPTED
                    if isinstance(error, KeyboardInterrupt)
                    else Status.FAILED
                )
                for later in stages[stages.index(stage) + 1 :]:
                    try:
                        context.events.emit(LogLevel.INFO, later, Status.SKIPPED)
                    except PersistenceError:
                        error.add_note("Falha adicional ao gravar etapa não executada.")
                        break
                _record_failure(context, Stage.PIPELINE, start, error, status)
                raise
            issues = sum(
                len(result.issues) for result in (extracted, transformed, manifest)
            )
            status, level = _completion(bool(issues))
            context.events.emit(
                level,
                Stage.PIPELINE,
                status,
                duration=context.clock() - start,
                records=manifest.records,
                issues=issues,
            )
        return RunOutcome(status, manifest)
