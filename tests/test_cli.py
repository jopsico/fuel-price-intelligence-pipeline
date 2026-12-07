import subprocess
import sys
from importlib.metadata import version

import fpip
from fpip.cli import main


def test_package_metadata():
    assert fpip.__version__ == version("fpip")


def test_module_cli(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "fpip", "--version"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )
    assert result.stdout.strip() == f"fpip {fpip.__version__}"


def test_cli_run_reports_invalid_input(workspace):
    result = subprocess.run(
        [sys.executable, "-m", "fpip", "run", "--root", str(workspace)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "Falha de execução integral" in result.stderr
    assert (workspace / "reports/execution").exists()


def test_cli_run_rejects_invalid_config(workspace):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "fpip",
            "run",
            "--root",
            str(workspace),
            "--mode",
            "invalid",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "Configura" in result.stderr


def test_import_does_not_execute_package_entry_point(tmp_path):
    result = subprocess.run(
        [sys.executable, "-c", "import fpip.__main__"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )
    assert result.stdout == result.stderr == ""


def test_default_cli_prints_help(capsys):
    assert main([]) == 0
    assert "usage: fpip" in capsys.readouterr().out


def test_run_reports_failure_without_creating_outputs(workspace, capsys):
    options = ["run", "--root", str(workspace)]
    assert main(options) == 1
    assert "Falha de execução integral" in capsys.readouterr().err
    assert main([*options, "--manifest", "missing.json"]) == 2
    assert "Configura" in capsys.readouterr().err
    assert not (workspace / "data/processed").exists()
