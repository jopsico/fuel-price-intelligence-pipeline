"""Reabertura e integridade do conjunto intermediário da F06.1."""

import hashlib
import json
import re
from pathlib import Path
from uuid import UUID

from fpip.core import Artifact
from fpip.errors import IntegrityError, SchemaError, ValidationIssue
from fpip.extract.manifest import Source
from fpip.extract.task import SCHEMA_VERSION, ExtractionResult, FileSummary


def file_hash(path: Path) -> str:
    """Digere um artefato em fluxo."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def artifact_path(directory: Path, name: str) -> Path:
    """Resolve somente arquivos imediatamente abaixo da tentativa."""
    child = Path(name)
    if child.name != name or name in ("", ".", "..") or ":" in name:
        raise SchemaError("Nome de artefato intermediário inválido.")
    path = (directory / child).resolve()
    if path.parent != directory.resolve():
        raise IntegrityError("Artefato intermediário fora da tentativa.")
    return path


def read_extraction(directory: Path) -> ExtractionResult:
    """Reconstrói o contrato tipado a partir da extração persistida."""
    directory = directory.resolve()
    try:
        manifest = artifact_path(directory, "extraction.json")
        document = json.loads(manifest.read_text(encoding="utf-8"))
        if document["schema"] != SCHEMA_VERSION:
            raise ValueError("schema")
        run_id = UUID(document["run_id"])
        files = tuple(
            FileSummary(**{**item, "source": Source(item["source"])})
            for item in document["files"]
        )
        artifacts = tuple(
            Artifact(Path(item["path"]), item["sha256"], item["schema"])
            for item in document["artifacts"]
        )
        return ExtractionResult(
            run_id,
            document["records"],
            (
                *artifacts,
                Artifact(
                    Path("extraction.json"),
                    file_hash(manifest),
                    "extraction-manifest/v1",
                ),
            ),
            (ValidationIssue.INVALID_RECORD,) * sum(item.malformed for item in files),
            directory=directory,
            files=files,
        )
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise SchemaError(
            "Resultado de extração persistido inválido ou indisponível."
        ) from error


def verify_artifacts(result: ExtractionResult) -> dict[str, Path]:
    """Valida identidade, completude e hashes antes de consumir intermediários."""
    names = {item.path.as_posix(): item for item in result.artifacts}
    expected = {item.artifact: SCHEMA_VERSION for item in result.files}
    expected.update(
        {
            "diagnostics.jsonl": "extraction-diagnostics/v1",
            "extraction.json": "extraction-manifest/v1",
        }
    )
    if (
        len(names) != len(result.artifacts)
        or len(expected) != len(result.files) + 2
        or names.keys() != expected.keys()
        or {item.source for item in result.files} != set(Source)
        or len({item.snapshot for item in result.files}) != len(result.files)
        or type(result.records) is not int
    ):
        raise SchemaError("Conjunto de extração incompleto ou ambíguo.")
    for item in result.files:
        values = (
            item.logical_records,
            item.records,
            item.empty,
            item.malformed,
            item.artifact_bytes,
        )
        if (
            not all(type(value) is int and value >= 0 for value in values)
            or item.records + item.malformed != item.logical_records
            or item.empty > item.records
            or not re.fullmatch(r"[0-9a-f]{64}", item.snapshot)
        ):
            raise SchemaError("Metadados de extração não reconciliam.")
    if result.records != sum(item.records for item in result.files):
        raise IntegrityError("Total informado de registros extraídos diverge.")
    paths = {name: artifact_path(result.directory, name) for name in names}
    try:
        for name, path in paths.items():
            artifact = names[name]
            if artifact.schema != expected[name] or file_hash(path) != artifact.sha256:
                raise IntegrityError(
                    "Schema ou hash divergente em artefato de extração."
                )
        if any(
            paths[item.artifact].stat().st_size != item.artifact_bytes
            for item in result.files
        ):
            raise IntegrityError(
                "Tamanho intermediário diverge do manifesto de extração."
            )
    except OSError as error:
        raise IntegrityError("Artefato intermediário ausente ou ilegível.") from error
    return paths
