"""Reabertura e verificação do resultado da normalização."""

import json
from pathlib import Path
from uuid import UUID

from fpip.core import Artifact
from fpip.errors import IntegrityError, SchemaError
from fpip.extract.result import (
    artifact_path,
    file_hash,
    read_extraction,
    verify_artifacts,
)
from fpip.transform.task import CD005, CD009, NormalizationResult


def read_normalization(
    directory: Path, extraction_dir: Path | None = None
) -> NormalizationResult:
    """Reconstitui o resultado tipado e sua extração indicada no manifesto."""
    directory = directory.resolve()
    try:
        path = artifact_path(directory, "normalization.json")
        data = json.loads(path.read_text(encoding="utf-8"))
        name = data["extraction_directory"]
        if Path(name).name != name or not name.startswith("extraction-"):
            raise ValueError("identidade da extração")
        extraction = read_extraction(extraction_dir or directory.parent / name)
        return NormalizationResult(
            UUID(data["run_id"]),
            data["normalized"]["normalizados"],
            (
                *(
                    Artifact(Path(row["path"]), row["sha256"], row["schema"])
                    for row in data["artifacts"]
                ),
                Artifact(Path(path.name), file_hash(path), "normalization-manifest/v1"),
            ),
            directory=directory,
            extraction=extraction,
            rejected=data["rejected"],
        )
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise SchemaError(
            "Resultado persistido da normalização inválido ou indisponível."
        ) from error


def verify_normalization(
    result: NormalizationResult,
) -> tuple[dict, dict[str, Path], dict[str, Path]]:
    """Verifica os artefatos CD-005/CD-009 e o vínculo com a extração."""
    source_paths = verify_artifacts(result.extraction)
    artifacts = {item.path.as_posix(): item for item in result.artifacts}
    try:
        paths = {name: artifact_path(result.directory, name) for name in artifacts}
        if (
            len(paths) != len(result.artifacts)
            or not {"normalization.json", "rejected.parquet"} <= paths.keys()
        ):
            raise IntegrityError("Conjunto de normalização incompleto ou duplicado.")
        if any(
            file_hash(path) != artifacts[name].sha256 for name, path in paths.items()
        ):
            raise IntegrityError("Hash de artefato normalizado divergente.")
        manifest = json.loads(
            paths.pop("normalization.json").read_text(encoding="utf-8")
        )
        if (
            manifest["run_id"] != str(result.run_id)
            or manifest["extraction_run_id"] != str(result.extraction.run_id)
            or manifest["extraction_manifest_sha256"]
            != file_hash(source_paths["extraction.json"])
            or manifest["normalized"]["normalizados"] != result.records
            or manifest["rejected"] != result.rejected
            or type(manifest["nominal_scale"]) is not int
            or not 0 <= manifest["nominal_scale"] <= 34
        ):
            raise IntegrityError(
                "Normalização não corresponde à extração ou aos metadados informados."
            )
        expected = {
            f"observations-{partition}.parquet": CD005
            for partition in manifest["partitions"]
        }
        expected["rejected.parquet"] = CD009
        carried = {
            row["path"]: (row["schema"], row["sha256"]) for row in manifest["artifacts"]
        }
        if (
            len(carried) != len(manifest["artifacts"])
            or expected.keys() != paths.keys()
            or carried
            != {key: (expected[key], artifacts[key].sha256) for key in expected}
            or any(expected[key] != artifacts[key].schema for key in expected)
        ):
            raise IntegrityError("Manifesto e contratos intermediários divergem.")
        return manifest, paths, source_paths
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SchemaError("Metadados da normalização incompatíveis.") from error
