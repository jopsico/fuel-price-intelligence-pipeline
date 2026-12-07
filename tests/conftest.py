"""Fixtures locais da infraestrutura."""

from pathlib import Path

import pytest


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    """Cria os insumos mínimos de configuração sem dados reais."""
    root = tmp_path / "projeto com espacos"
    (root / "data/raw").mkdir(parents=True)
    manifest = root / "reports/discovery/acquisition_manifest.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text("{}", encoding="utf-8")
    return root
