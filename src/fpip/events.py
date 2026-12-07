"""Eventos operacionais JSONL com campos controlados."""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from types import TracebackType
from typing import TYPE_CHECKING, Self
from uuid import UUID, uuid4

from .config import LogLevel
from .errors import PersistenceError

if TYPE_CHECKING:
    from fpip.core import Stage, Status


class _StrictFileHandler(logging.FileHandler):
    def handleError(self, record: logging.LogRecord) -> None:
        raise PersistenceError("Falha ao gravar evento local.") from None


class EventLog:
    """Mantém um handler privado durante uma tentativa."""

    def __init__(self, directory: Path, level: LogLevel) -> None:
        """Prepara o logger sem criar arquivos."""
        self.run_id: UUID = uuid4()
        self.path = directory / f"{self.run_id}.jsonl"
        self._logger = logging.Logger("fpip.execution", level)
        self._logger.propagate = False
        self._handler: logging.FileHandler | None = None
        self._sequence = 0
        self._events: list[dict] = []

    @property
    def records(self) -> tuple[dict, ...]:
        """Exibe o registro operacional também quando o nível filtra a escrita."""
        return tuple(self._events)

    def __enter__(self) -> Self:
        """Cria exclusivamente o arquivo desta execução."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._handler = _StrictFileHandler(self.path, mode="x", encoding="utf-8")
        except OSError:
            raise PersistenceError("Falha ao abrir o arquivo de eventos.") from None
        self._logger.addHandler(self._handler)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Fecha e remove o handler mesmo após falha na execução."""
        if self._handler is not None:
            self._logger.removeHandler(self._handler)
            self._handler.close()
            self._handler = None

    def emit(
        self,
        level: LogLevel,
        stage: Stage,
        status: Status,
        *,
        duration: float | None = None,
        records: int | None = None,
        issues: int | None = None,
    ) -> None:
        """Grava apenas estados, identificadores, duração e contagens."""
        if self._handler is None:
            raise PersistenceError("Arquivo de eventos fora de uma execução ativa.")
        severity = getattr(logging, level.value)
        self._sequence += 1
        payload = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": level.value,
            "run_id": str(self.run_id),
            "task": stage.value,
            "status": status.value,
            "sequence": self._sequence,
            "duration_s": duration,
            "records": records,
            "issues": issues,
        }
        self._events.append(payload)
        self._logger.log(severity, json.dumps(payload, allow_nan=False))
