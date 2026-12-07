"""Imports, ambiente, kernel e ciclo de distribuição em diretórios temporários."""

import os
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path


def python(*args, cwd, env=None, check=True):
    """Usa o mesmo interpretador, capturando diagnóstico e código de saída."""
    result = subprocess.run(
        [sys.executable, *args],
        cwd=cwd,
        env=env,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=90,
    )
    if check:
        assert result.returncode == 0, result.stdout + result.stderr
    return result


def test_imports_isolados(tmp_path):
    first, second = tmp_path / "one", tmp_path / "two"
    for root, module in ((first, "left"), (second, "right")):
        (root / "sample_ns").mkdir(parents=True)
        (root / "sample_ns" / f"{module}.py").write_text(
            f"VALUE = '{module}'\n", encoding="utf-8"
        )
    regular = first / "sample_pkg"
    regular.mkdir()
    (regular / "__init__.py").write_text(
        "__all__ = ['label']\n\ndef label(text):\n    return text.upper()\n\n_private = 42\n",
        encoding="utf-8",
    )
    (regular / "label.py").write_text("VALUE = 5\n", encoding="utf-8")
    (first / "count_initialization.py").write_text(
        "print('inicializado')\n", encoding="utf-8"
    )
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(map(str, (first, second)))}
    result = python(
        "-c",
        """
import importlib
from pathlib import Path
import sys
import sample_ns
from sample_ns import left, right
import sample_pkg
from sample_pkg import label
scope = {}
exec('from sample_pkg import *', scope)
assert label('gnv') == 'GNV' and scope['label'] is label
assert '_private' not in scope and sample_pkg._private == 42
assert 'label' in dir(sample_pkg) and hasattr(sample_pkg, '_private')
assert not hasattr(sample_pkg, 'innausente')
assert len(list(sample_ns.__path__)) == 2 and len(list(sample_pkg.__path__)) == 1
assert (left.VALUE, right.VALUE) == ('left', 'right')
assert left.__package__ == 'sample_ns' and sample_pkg.__package__ == 'sample_pkg'
assert Path(sample_pkg.__file__).with_name('label.py').is_file()
module = importlib.import_module('sample_pkg.label')
assert module.VALUE == 5 and sample_pkg.label is module and callable(label)
import count_initialization
assert importlib.import_module('count_initialization') is sys.modules['count_initialization']
assert any(path.endswith('one') for path in sys.path)
""",
        cwd=tmp_path,
        env=env,
    )
    assert result.stdout.splitlines() == ["inicializado"]
    isolated = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    failed = python("-c", "import sample_pkg", cwd=tmp_path, env=isolated, check=False)
    assert failed.returncode == 1 and "ModuleNotFoundError" in failed.stderr
    inside = python(
        "-c",
        "import sample_pkg; print(sample_pkg.label('gnv'))",
        cwd=first,
        env=isolated,
    )
    assert inside.stdout.strip() == "GNV"
    shadow = tmp_path / "csv.py"
    shadow.write_text("MARKER = 'sombra'\n", encoding="utf-8")
    conflict = python(
        "-c",
        "import csv; print(csv.MARKER); csv.reader([])",
        cwd=tmp_path,
        env=isolated,
        check=False,
    )
    assert conflict.stdout.strip() == "sombra" and "AttributeError" in conflict.stderr
    assert (
        python(
            "-c", "import csv; assert hasattr(csv, 'reader')", cwd=first, env=isolated
        ).returncode
        == 0
    )


def test_pip_show(tmp_path):
    result = python("-m", "pip", "show", "fpip", cwd=tmp_path)
    assert (
        f"Version: {version('fpip')}" in result.stdout and "Name: fpip" in result.stdout
    )


def test_magia_ipython_fora_da_raiz(tmp_path):
    """Executa a mesma magia na shell local, com tempo de espera limitado."""
    code = """
from IPython.core.interactiveshell import InteractiveShell
cell = '''
%%time
from fpip import __version__
from fpip.transform.normalize import parse_price
from importlib.metadata import version
from pathlib import Path
assert __version__ == version('fpip')
assert parse_price('4,50')[1] == 'VALIDO'
assert Path.cwd() not in Path(__import__('fpip').__file__).parents
print(__version__, parse_price.__module__)
'''.lstrip()
assert InteractiveShell.instance().run_cell(cell).success
"""
    output = python("-c", code, cwd=tmp_path).stdout
    assert "normalize" in output and version("fpip") in output
    assert "Wall time" in output and "CPU times" in output
    print(output.strip())


def test_distribuicao_sintetica_offline(tmp_path):
    from tempfile import TemporaryDirectory

    if "{" not in str(tmp_path):
        lifecycle(tmp_path)
        return
    # setuptools interpreta chaves no prefixo de instalação como variáveis.
    scratch = Path(__file__).resolve().parents[2] / ".bootstrap"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="academico-", dir=scratch) as clean:
        lifecycle(Path(clean))


def lifecycle(tmp_path):
    import site
    import tarfile

    project = tmp_path / "projeto"
    project.mkdir()
    module = project / "fpip_demo_embalagem.py"
    module.write_text("def price():\n    return 4\n", encoding="utf-8")
    (project / "pyproject.toml").write_text(
        """
[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"
[project]
name = "fpip-demo-embalagem"
version = "1.0.0"
[tool.setuptools]
py-modules = ["fpip_demo_embalagem"]
""",
        encoding="utf-8",
    )
    dest = tmp_path / "dist"
    python(
        "-m",
        "build",
        "--sdist",
        "--no-isolation",
        "--outdir",
        str(dest),
        str(project),
        cwd=tmp_path,
    )
    (artifact,) = dest.glob("*.tar.gz")
    with tarfile.open(artifact) as archive:
        members = {Path(name).name for name in archive.getnames()}
    assert {"fpip_demo_embalagem.py", "pyproject.toml", "PKG-INFO"} <= members
    original = tmp_path / "isolado"
    python("-m", "venv", "--without-pip", str(original), cwd=tmp_path)
    target = original / (
        "Scripts/python.exe" if sys.platform == "win32" else "bin/python"
    )
    build_temp = tmp_path / "pip-temp"
    build_temp.mkdir()
    env = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(site.getsitepackages()),
        "PIP_NO_INDEX": "1",
        "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "TMP": str(build_temp),
        "TEMP": str(build_temp),
    }

    def pip(*arguments):
        return python(
            "-m", "pip", "--python", str(target), *arguments, cwd=tmp_path, env=env
        )

    def value():
        run = subprocess.run(
            [
                str(target),
                "-I",
                "-c",
                "import fpip_demo_embalagem as p; print(p.price())",
            ],
            cwd=tmp_path,
            check=True,
            capture_output=True,
            text=True,
            timeout=20,
        )
        return run.stdout.strip()

    def absent():
        run = python(
            "-m",
            "pip",
            "--python",
            str(target),
            "show",
            "fpip-demo-embalagem",
            cwd=tmp_path,
            env=env,
            check=False,
        )
        assert run.returncode != 0

    absent()
    pip("install", "--no-build-isolation", "--no-deps", str(artifact))
    assert (
        value() == "4" and "Version: 1.0.0" in pip("show", "fpip-demo-embalagem").stdout
    )
    pip("uninstall", "--yes", "fpip-demo-embalagem")
    absent()
    pip("install", "--no-build-isolation", "--no-deps", "-e", str(project))
    assert value() == "4"
    module.write_text("def price():\n    return 55\n", encoding="utf-8")
    assert value() == "55"
    pip("uninstall", "--yes", "fpip-demo-embalagem")
    absent()
