"""Promoção local por comparação da versão-base sob trava exclusiva."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID

from fpip.errors import IntegrityError, PersistenceError


def current(root: Path) -> dict | None:
    """Lê uma vez o ponteiro local, verificando sua identidade."""
    try:
        doc = json.loads((root / "current.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as error:
        raise PersistenceError("Ponteiro de publicação ilegível.") from error
    try:
        run = str(UUID(doc["run_id"]))
        if doc["manifest"] != f"versions/{run}/manifest.json":
            raise ValueError
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise IntegrityError("Ponteiro de publicação inválido.") from error
    return doc


def promote(root: Path, staging: Path, pointer: dict, baseline: dict | None) -> Path:
    """Instala uma versão fechada e substitui somente o ponteiro visível."""
    versions = root / "versions"
    versions.mkdir(exist_ok=True)
    destination = versions / pointer["run_id"]
    lock = root / ".publish.lock"
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as error:
        raise PersistenceError(
            "Publicação local ocupada por outra tentativa."
        ) from error
    try:
        with os.fdopen(descriptor, "w", encoding="ascii") as owner:
            owner.write(f"{os.getpid()}\n")
        if current(root) != baseline:
            raise IntegrityError("A versão-base mudou durante esta tentativa.")
        if destination.exists():
            raise IntegrityError("A versão de destino já existe.")
        staging.rename(destination)
        temporary = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=root, prefix=".current-", delete=False
            ) as stream:
                temporary = Path(stream.name)
                json.dump(pointer, stream)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, root / "current.json")
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return destination
    finally:
        lock.unlink()
