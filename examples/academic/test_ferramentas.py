"""Ferramentas sobre fixtures isoladas, usando a configuração local quando aplicável."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def tool(module, *args, cwd):
    """Captura código e diagnóstico do executável local."""
    return subprocess.run(
        [sys.executable, "-m", module, *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=75,
    )


@pytest.mark.parametrize(
    ("module", "opts", "bad", "good", "message"),
    [
        (
            "isort",
            ("--check-only",),
            "import sys\nimport os\n",
            "import os\nimport sys\n",
            "incorrectly sorted",
        ),
        ("flake8", (), "import os\n", "print('fixture')\n", "F401"),
        (
            "pylint",
            ("--disable=all", "--enable=invalid-name", "--score=no"),
            "def BadName():\n    return 1\n",
            "def good_name():\n    return 1\n",
            "invalid-name",
        ),
        (
            "mypy",
            ("--cache-dir=.mypy_cache",),
            "value: int = 'gnv'\n",
            "value: int = 7\n",
            "Incompatible types",
        ),
        (
            "bandit",
            ("-q",),
            "assert 2 + 2 == 4\n",
            "if 2 + 2 != 4:\n    raise ValueError('resultado')\n",
            "B101",
        ),
    ],
)
def test_analisadores(module, opts, bad, good, message, tmp_path):
    fixture = tmp_path / "amostra.py"
    fixture.write_text(bad, encoding="utf-8")
    before = tool(module, *opts, fixture.name, cwd=tmp_path)
    assert before.returncode != 0 and message in before.stdout + before.stderr
    fixture.write_text(good, encoding="utf-8")
    after = tool(module, *opts, fixture.name, cwd=tmp_path)
    assert after.returncode == 0, after.stdout + after.stderr
    if module == "isort":
        clean = tool(
            "ruff",
            "check",
            "--select",
            "I",
            fixture.name,
            cwd=tmp_path,
        )
        assert clean.returncode == 0
        fixture.write_text(bad, encoding="utf-8")
        result = tool("ruff", "check", "--select", "I", fixture.name, cwd=tmp_path)
        assert result.returncode == 1 and "I001" in result.stdout


def test_formatadores_e_regras(tmp_path):
    fixture = tmp_path / "amostra.py"
    fixture.write_text("import os\n\nvalores=[1,2,3]\n", encoding="utf-8")
    black = tool("black", "--check", fixture.name, cwd=tmp_path)
    assert black.returncode == 1 and "would reformat" in black.stderr
    assert tool("ruff", "format", "--check", fixture.name, cwd=tmp_path).returncode == 1
    rule = tool(
        "ruff",
        "check",
        "--config",
        str(ROOT / "pyproject.toml"),
        fixture.name,
        cwd=tmp_path,
    )
    assert rule.returncode == 1 and "F401" in rule.stdout
    disabled = tool(
        "ruff", "check", "--isolated", "--select", "I", fixture.name, cwd=tmp_path
    )
    assert disabled.returncode == 0
    assert tool("ruff", "check", "--fix", fixture.name, cwd=tmp_path).returncode == 0
    assert tool("black", fixture.name, cwd=tmp_path).returncode == 0
    assert tool("ruff", "format", "--check", fixture.name, cwd=tmp_path).returncode == 0
    assert tool("black", "--check", fixture.name, cwd=tmp_path).returncode == 0
    assert fixture.read_text(encoding="utf-8").strip() == "valores = [1, 2, 3]"


def git_fixture(root, *args, expected=0, include_stderr=False):
    """Executa Git somente no repositório sintético criado pela fixture."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    run = subprocess.run(
        ["git", *args],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=20,
    )
    if "NtCreateDirectoryObject" in run.stderr and "0xC0000022" in run.stderr:
        pytest.skip("Git for Windows sem acesso ao objeto MSYS no sandbox")
    assert run.returncode == expected, run.stderr
    return run.stdout + run.stderr if include_stderr else run.stdout


def test_git_working_tree_stage_e_retirada(tmp_path):
    git_fixture(tmp_path, "init", "-b", "main")
    assert git_fixture(tmp_path, "symbolic-ref", "--short", "HEAD").strip() == "main"
    file = tmp_path / "amostra.txt"
    file.write_text("primeira versão\n", encoding="utf-8")
    assert "?? amostra.txt" in git_fixture(tmp_path, "status", "--short")
    git_fixture(tmp_path, "add", "amostra.txt")
    assert git_fixture(tmp_path, "diff") == ""
    file.write_text("segunda versão\n", encoding="utf-8")
    assert "segunda" in git_fixture(tmp_path, "diff")
    patch = git_fixture(tmp_path, "diff", "--staged")
    assert "primeira" in patch and "segunda" not in patch
    git_fixture(tmp_path, "update-index", "--force-remove", "--", "amostra.txt")
    assert git_fixture(tmp_path, "diff", "--staged") == ""
    assert file.read_text(encoding="utf-8") == "segunda versão\n"
    assert "?? amostra.txt" in git_fixture(tmp_path, "status", "--short")


def test_clone_local_sem_commits(tmp_path):
    source = tmp_path / "raiz"
    source.mkdir()
    git_fixture(source, "init", "-b", "main")
    git_fixture(tmp_path, "clone", "--local", "--no-hardlinks", "raiz", "copia")
    for repository in (source, tmp_path / "copia"):
        assert (
            git_fixture(repository, "symbolic-ref", "--short", "HEAD").strip() == "main"
        )
        assert git_fixture(repository, "rev-list", "--all") == ""


def setup_hooks(tmp_path, monkeypatch):
    """Instala hooks locais e prepara os arquivos de uma fixture Git."""
    from shlex import quote

    git_fixture(tmp_path, "init", "-b", "main")
    monkeypatch.setenv("PRE_COMMIT_HOME", str(tmp_path / "cache"))
    interpreter = quote(Path(sys.executable).as_posix())
    hook = tmp_path / ".pre-commit-config.yaml"
    hook.write_text(
        f"""
repos:
  - repo: local
    hooks:
      - id: demo-ruff
        name: Ruff local
        language: system
        entry: {interpreter} -m ruff check
        types: [python]
      - id: demo-pytest
        name: Pytest local
        language: system
        entry: {interpreter} -m pytest -q
        pass_filenames: false
        types: [python]
""",
        encoding="utf-8",
    )
    assert tool("pre_commit", "validate-config", cwd=tmp_path).returncode == 0
    assert (
        tool("pre_commit", "install", "--allow-missing-config", cwd=tmp_path).returncode
        == 0
    )
    assert (tmp_path / ".git" / "hooks" / "pre-commit").exists()
    fixture = tmp_path / "test_fixture.py"
    source = "def test_preco():\n    assert 1 + 1 == 2\n"
    fixture.write_text("import os\n\n" + source, encoding="utf-8")
    (tmp_path / "nota.txt").write_text("texto", encoding="utf-8")
    git_fixture(tmp_path, "add", "test_fixture.py", "nota.txt", hook.name)
    return fixture, source


def test_hooks_falha_correcao_e_descoberta(tmp_path, monkeypatch):
    fixture, source = setup_hooks(tmp_path, monkeypatch)
    lint = tool("pre_commit", "run", "demo-ruff", "--all-files", cwd=tmp_path)
    assert lint.returncode == 1 and "F401" in lint.stdout
    fixture.write_text(source.replace("== 2", "== 3"), encoding="utf-8")
    git_fixture(tmp_path, "add", "test_fixture.py")
    tests = tool("pre_commit", "run", "--all-files", cwd=tmp_path)
    assert tests.returncode == 1 and "AssertionError" in tests.stdout
    assert "Ruff local" in tests.stdout and "Passed" in tests.stdout
    fixture.write_text(source, encoding="utf-8")
    git_fixture(tmp_path, "add", "test_fixture.py")
    after = tool("pre_commit", "run", "--all-files", cwd=tmp_path)
    assert after.returncode == 0 and after.stdout.count("Passed") == 2, after.stdout
    lint_text = tool(
        "pre_commit", "run", "demo-ruff", "--files", "nota.txt", cwd=tmp_path
    )
    assert lint_text.returncode == 0 and "no files to check" in lint_text.stdout


def test_hook_pre_commit_invocado_pelo_git(tmp_path, monkeypatch):
    fixture, source = setup_hooks(tmp_path, monkeypatch)
    fixture.write_text(source.replace("== 2", "== 3"), encoding="utf-8")
    git_fixture(tmp_path, "add", fixture.name)
    blocked = git_fixture(
        tmp_path, "hook", "run", "pre-commit", expected=1, include_stderr=True
    )
    assert "AssertionError" in blocked and "Ruff local" in blocked
    fixture.write_text(source, encoding="utf-8")
    git_fixture(tmp_path, "add", fixture.name)
    clean = git_fixture(tmp_path, "hook", "run", "pre-commit", include_stderr=True)
    assert clean.count("Passed") == 2
    assert git_fixture(tmp_path, "rev-list", "--all") == ""
