"""Configuração tipada e leitura de fontes locais."""

import os
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from pathlib import Path

from fpip.errors import ConfigError

_DEFAULTS = {
    "root": ".",
    "input": "data/raw",
    "manifest": "reports/discovery/acquisition_manifest.json",
    "output": "data/processed",
    "log_dir": "reports/execution",
    "log_level": "INFO",
    "mode": "local",
    "start_month": "2025-01",
    "end_month": "2026-06",
}


class LogLevel(StrEnum):
    """Níveis aceitos pela configuração."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class Mode(StrEnum):
    """Modos previstos no desenho aprovado."""

    LOCAL = "local"
    HTTP = "http"


@dataclass(frozen=True, slots=True)
class Config:
    """Configuração resolvida para uma tentativa local."""

    root: Path
    input_dir: Path
    manifest: Path
    output_dir: Path
    log_dir: Path
    log_level: LogLevel
    mode: Mode
    start_month: date
    end_month: date


def _read_file(path: Path) -> dict[str, object]:
    try:
        with path.open("rb") as stream:
            return tomllib.load(stream)
    except (OSError, ValueError):
        raise ConfigError(
            "Arquivo de configuração TOML inválido ou indisponível."
        ) from None


def _path(root: Path, value: str) -> Path:
    try:
        return (root / value).resolve()
    except (OSError, ValueError, RuntimeError):
        raise ConfigError("Caminho de configuração inválido.") from None


def _month(value: str) -> date:
    try:
        month = date.fromisoformat(f"{value}-01")
        if value != month.isoformat()[:7]:
            raise ValueError
    except ValueError:
        raise ConfigError("Competência deve seguir AAAA-MM.") from None
    return month


def load_config(
    options: Mapping[str, str | None] | None = None,
    *,
    environ: Mapping[str, str] | None = None,
    cwd: Path | None = None,
    default_output: str = "data/processed",
    require_sources: bool = True,
) -> Config:
    """Resolve CLI, ambiente, TOML e padrões, nessa ordem."""
    cli = {key: val for key, val in (options or {}).items() if val is not None}
    env = os.environ if environ is None else environ
    base = Path.cwd() if cwd is None else cwd
    config_file = cli.pop("config", env.get("FPIP_CONFIG"))
    settings = _read_file(_path(base, config_file)) if config_file is not None else {}
    for key in settings.keys() | cli.keys():
        if key not in _DEFAULTS:
            raise ConfigError("Chave de configuração desconhecida.")

    values = {}
    for key, default in (_DEFAULTS | {"output": default_output}).items():
        value = cli.get(key, env.get(f"FPIP_{key.upper()}", settings.get(key, default)))
        if not isinstance(value, str) or not value.strip():
            raise ConfigError(f"{key}: texto não vazio esperado.")
        values[key] = value

    root = _path(base, values["root"])
    input_dir = _path(root, values["input"])
    manifest = _path(root, values["manifest"])
    output_dir = _path(root, values["output"])
    log_dir = _path(root, values["log_dir"])
    if (
        not root.is_dir()
        or require_sources
        and (not input_dir.is_dir() or not manifest.is_file())
    ):
        raise ConfigError("Raiz, diretório de entrada ou manifesto indisponível.")
    protected = (
        input_dir,
        manifest,
        _path(root, "data/raw"),
        _path(root, "references"),
        _path(root, ".git"),
        _path(root, ".dvc"),
        _path(root, ".venv"),
    )
    for target in (output_dir, log_dir):
        if target.exists() and not target.is_dir():
            raise ConfigError("Destino existente deve ser um diretório.")
        if any(
            target.is_relative_to(path) or path.is_relative_to(target)
            for path in protected
        ):
            raise ConfigError("Destino sobrepõe uma área protegida ou um insumo.")
    if output_dir.is_relative_to(log_dir) or log_dir.is_relative_to(output_dir):
        raise ConfigError("Os diretórios de saída e de eventos devem ser separados.")
    try:
        log_level = LogLevel(values["log_level"].upper())
        mode = Mode(values["mode"].lower())
    except ValueError:
        raise ConfigError("Modo ou nível de log inválido.") from None
    start_month, end_month = _month(values["start_month"]), _month(values["end_month"])
    if start_month > end_month:
        raise ConfigError("A competência inicial deve preceder ou igualar a final.")
    return Config(
        root,
        input_dir,
        manifest,
        output_dir,
        log_dir,
        log_level,
        mode,
        start_month,
        end_month,
    )
