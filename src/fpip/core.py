"""Contratos compartilhados pela infraestrutura sequencial."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import PurePath
from time import perf_counter
from uuid import UUID

from fpip import __version__
from fpip.config import Config
from fpip.errors import ValidationIssue
from fpip.events import EventLog


class Stage(StrEnum):
    """Identificadores fixos das etapas, para eventos e diagnósticos."""

    PIPELINE = "pipeline"
    EXTRACT = "extract"
    TRANSFORM = "transform"
    LOAD = "load"


class Status(StrEnum):
    """Estados de uma etapa ou tentativa."""

    STARTED = "started"
    RESULT_VALIDATED = "result_validated"
    SUCCEEDED = "succeeded"
    SUCCEEDED_WITH_DIAGNOSTICS = "succeeded_with_diagnostics"
    FAILED = "failed"
    INTERRUPTED = "interrupted"
    SKIPPED = "skipped"


@dataclass(frozen=True, slots=True)
class Artifact:
    """Referência interna relativa ao diretório da tentativa."""

    path: PurePath
    sha256: str
    schema: str


@dataclass(frozen=True, slots=True)
class StepResult:
    """Metadados de resultado, sem transportar os registros do dataset."""

    run_id: UUID
    records: int
    artifacts: tuple[Artifact, ...] = ()
    issues: tuple[ValidationIssue, ...] = ()


@dataclass(frozen=True, slots=True)
class ExtractedBatchSet(StepResult):
    """Conjunto disponibilizado pela extração."""


@dataclass(frozen=True, slots=True)
class TransformedProducts(StepResult):
    """Conjunto disponibilizado pela transformação."""


@dataclass(frozen=True, slots=True)
class RunManifest(StepResult):
    """Resultado entregue pela tarefa de carga."""


@dataclass(frozen=True, slots=True)
class RunOutcome:
    """Estado final e resultado de uma execução concluída."""

    status: Status
    manifest: RunManifest


@dataclass(frozen=True, slots=True)
class RunContext:
    """Configuração, relógio e identificadores da tentativa."""

    config: Config
    events: EventLog
    clock: Callable[[], float] = perf_counter
    package_version: str = __version__

    @property
    def run_id(self) -> UUID:
        """Identificador compartilhado pelos resultados e eventos."""
        return self.events.run_id


class Task[Input, Output: StepResult](ABC):
    """Operação tipada injetada no pipeline."""

    @abstractmethod
    def execute(self, context: RunContext, value: Input) -> Output:
        """Consome a entrada e entrega o resultado à próxima etapa."""
