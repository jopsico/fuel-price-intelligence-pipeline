"""Descritores verificados do manifesto de aquisição."""

import json
import re
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path, PurePosixPath, PureWindowsPath

from fpip.errors import SchemaError


class Source(StrEnum):
    """Origens cobertas nesta etapa."""

    ANP = "ANP"
    IBGE = "IBGE"
    BCB = "BCB"


@dataclass(frozen=True, slots=True)
class ZipMember:
    """Metadados esperados do único membro ANP."""

    name: str
    size: int
    crc: int


@dataclass(frozen=True, slots=True)
class Snapshot:
    """Identidade esperada, origem e metadados do arquivo."""

    source: Source
    path: PurePosixPath
    size: int
    sha256: str
    period: str
    url: str | None
    member: ZipMember | None


def _snapshot(entry: dict) -> Snapshot:
    source = Source(entry["source"])
    raw_path = entry["path"]
    path = PurePosixPath(raw_path)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise ValueError("caminho relativo esperado")
    if PureWindowsPath(raw_path).drive or "\\" in raw_path or ":" in raw_path:
        raise ValueError("caminho portátil esperado")
    size, sha = entry["bytes"], entry["sha256"]
    if type(size) is not int or size <= 0 or not re.fullmatch(r"[0-9a-f]{64}", sha):
        raise ValueError("integridade")
    kind = "ZIP de CSV" if source is Source.ANP else "JSON"
    suffix = ".zip" if source is Source.ANP else ".json"
    if entry["format"] != kind or path.suffix.lower() != suffix:
        raise ValueError("formato")
    member = None
    if source is Source.ANP:
        [spec] = entry["members"]
        name, length, crc = spec["name"], spec["bytes"], spec["crc32"]
        if spec.get("directory") or not name.lower().endswith(".csv"):
            raise ValueError("membro")
        if (
            type(length) is not int
            or length <= 0
            or not re.fullmatch(r"[0-9a-fA-F]{8}", crc)
        ):
            raise ValueError("metadados do membro")
        member = ZipMember(name, length, int(crc, 16))
    url = entry.get("url")
    if url is not None and not isinstance(url, str):
        raise ValueError("URL")
    period = json.dumps(
        entry["period"], ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return Snapshot(source, path, size, sha, period, url, member)


def load_manifest(path: Path) -> tuple[Snapshot, ...]:
    """Lê o manifesto, exigindo uma revisão inequívoca das três fontes."""
    try:
        with path.open(encoding="utf-8-sig") as stream:
            document = json.load(stream)
        if not isinstance(document["files"], list):
            raise ValueError("files")
        snapshots = tuple(_snapshot(item) for item in document["files"])
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        raise SchemaError("Manifesto de aquisição inválido.") from error
    if {item.source for item in snapshots} != set(Source):
        raise SchemaError("O manifesto deve conter ANP, IBGE e BCB.")
    if any(
        len(items) != len(set(items))
        for items in (
            [snapshot.path for snapshot in snapshots],
            [snapshot.sha256 for snapshot in snapshots],
        )
    ):
        raise SchemaError("O manifesto contém caminhos ou identidades duplicadas.")
    return snapshots
