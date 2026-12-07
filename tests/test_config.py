"""Valida as fontes e as fronteiras da configuração."""

from pathlib import Path

import pytest

from fpip.config import LogLevel, Mode, load_config
from fpip.errors import ConfigError


def test_config_resolves_relative_defaults(workspace):
    config = load_config(cwd=workspace, environ={})
    assert config.root == workspace
    assert config.input_dir == workspace / "data/raw"
    assert config.output_dir == workspace / "data/processed"
    assert config.log_level is LogLevel.INFO
    assert config.mode is Mode.LOCAL
    assert config.start_month.isoformat() == "2025-01-01"
    assert config.end_month.isoformat() == "2026-06-01"
    assert not config.output_dir.exists()


def test_config_precedence(workspace):
    config_file = workspace / "fpip.toml"
    config_file.write_text(
        'output = "from-file"\nlog_level = "ERROR"\nlog_dir = "private-logs"\n',
        encoding="utf-8",
    )
    env = {
        "FPIP_CONFIG": "fpip.toml",
        "FPIP_OUTPUT": "from-env",
        "FPIP_LOG_LEVEL": "warning",
        "OTHER_SECRET": "fictitious-secret",
    }
    config = load_config(
        {"output": "from-cli", "log_level": None}, cwd=workspace, environ=env
    )
    assert config.output_dir == workspace / "from-cli"
    assert config.log_level is LogLevel.WARNING
    assert config.log_dir == workspace / "private-logs"
    assert "fictitious-secret" not in repr(config)


@pytest.mark.parametrize(
    ("options", "message"),
    [
        ({"manifest": "missing.json"}, "indisponível"),
        ({"config": "missing.toml"}, "TOML"),
        ({"mode": "bad"}, "Modo"),
        ({"log_level": " "}, "texto"),
        ({"not_a_setting": "fictitious-secret"}, "desconhecida"),
        ({"output": "data/raw/sub"}, "protegida"),
        ({"log_dir": "references/private"}, "protegida"),
        ({"output": "results", "log_dir": "results/log"}, "separados"),
        ({"start_month": "2025-13"}, "AAAA-MM"),
        ({"start_month": "2026-07"}, "inicial"),
    ],
)
def test_config_rejects_invalid_options(workspace, options, message):
    with pytest.raises(ConfigError, match=message) as error:
        load_config(options, cwd=workspace, environ={})
    assert "fictitious-secret" not in str(error.value)


def test_config_cli_file_overrides_environment_file(workspace: Path):
    path = workspace / "picked.toml"
    path.write_text('output = "picked"', encoding="utf-8")
    config = load_config(
        {"config": "picked.toml"},
        cwd=workspace,
        environ={"FPIP_CONFIG": "missing.toml"},
    )
    assert config.output_dir == workspace / "picked"
