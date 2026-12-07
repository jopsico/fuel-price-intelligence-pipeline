"""Estratégias de obtenção e verificação dos bytes de um snapshot."""

import hashlib
import os
from abc import ABC, abstractmethod
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import BinaryIO
from urllib.parse import urlsplit

import requests

from fpip.config import Config, Mode
from fpip.errors import AcquisitionError, IntegrityError
from fpip.extract.manifest import Snapshot


def verify(stream: BinaryIO, snapshot: Snapshot) -> None:
    """Compara tamanho e SHA-256 no mesmo descritor que o parser usará."""
    stream.seek(0, os.SEEK_END)
    if stream.tell() != snapshot.size:
        raise IntegrityError("Tamanho do snapshot divergente.")
    stream.seek(0)
    if hashlib.file_digest(stream, "sha256").hexdigest() != snapshot.sha256:
        raise IntegrityError("SHA-256 do snapshot divergente.")
    stream.seek(0)


@contextmanager
def _verified_file(path: Path, snapshot: Snapshot) -> Iterator[BinaryIO]:
    try:
        stream = path.open("rb")
    except OSError as error:
        raise AcquisitionError("Snapshot local ausente ou ilegível.") from error
    with stream:
        verify(stream, snapshot)
        yield stream
        verify(stream, snapshot)


class Transport(ABC):
    """Abre um fluxo binário verificado para a estratégia escolhida."""

    @abstractmethod
    def open(self, snapshot: Snapshot) -> AbstractContextManager[BinaryIO]:
        """Fornece os bytes de um snapshot identificado."""


class LocalTransport(Transport):
    """Estratégia local que não consulta a rede."""

    def __init__(self, root: Path, input_dir: Path) -> None:
        """Recebe a raiz do manifesto e o limite da entrada local."""
        self.root = root
        self.input_dir = input_dir

    def open(self, snapshot: Snapshot) -> AbstractContextManager[BinaryIO]:
        """Abre a referência local e impede travessia do diretório de entrada."""
        path = (self.root / snapshot.path).resolve()
        if not path.is_relative_to(self.input_dir):
            raise AcquisitionError("Snapshot fora do diretório de entrada.")
        return _verified_file(path, snapshot)


class HttpTransport(Transport):
    """Obtém uma revisão explícita com TLS, limite de tamanho e hash esperado."""

    def __init__(self, destination: Path, *, get=requests.get) -> None:
        """Recebe destino e cliente HTTP substituível por fixture."""
        self.destination = destination
        self._get = get

    def _download(self, snapshot: Snapshot, temporary: Path) -> None:
        try:
            url = urlsplit(snapshot.url or "")
        except ValueError as error:
            raise AcquisitionError("URL do snapshot inválida.") from error
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise AcquisitionError(
                "A aquisição exige URL HTTPS sem credencial embutida."
            )

        for attempt in range(3):
            try:
                with self._get(
                    snapshot.url,
                    stream=True,
                    timeout=(5, 20),
                    verify=True,
                    allow_redirects=False,
                    headers={"Accept-Encoding": "identity"},
                ) as response:
                    status = response.status_code
                    if status in (500, 502, 503, 504) and attempt < 2:
                        continue
                    if status != 200:
                        raise AcquisitionError(f"Aquisição HTTP recusada ({status}).")
                    written = 0
                    with temporary.open("wb") as stream:
                        for block in response.iter_content(128 * 1024):
                            written += len(block)
                            if written > snapshot.size:
                                raise IntegrityError(
                                    "Resposta excede o tamanho esperado."
                                )
                            stream.write(block)
                    return
            except requests.exceptions.SSLError as error:
                raise AcquisitionError("Falha de validação TLS.") from error
            except (
                requests.Timeout,
                requests.ConnectionError,
                requests.exceptions.ChunkedEncodingError,
            ) as error:
                if attempt == 2:
                    raise AcquisitionError(
                        "Tentativas de aquisição esgotadas."
                    ) from error
            except requests.RequestException as error:
                raise AcquisitionError("Falha no transporte HTTP.") from error

    def acquire(self, snapshot: Snapshot) -> Path:
        """Guarda cópia verificada por hash sem substituir um destino existente."""
        folder = self.destination.resolve() / snapshot.sha256
        target = folder / snapshot.path.name
        base = self.destination.resolve()
        if not target.resolve().is_relative_to(base):
            raise AcquisitionError("Destino de aquisição fora do diretório reservado.")
        if folder.exists():
            with _verified_file(target, snapshot):
                return target
        try:
            base.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=base) as working:
                staged = Path(working) / "revision"
                staged.mkdir()
                temporary = staged / target.name
                self._download(snapshot, temporary)
                with _verified_file(temporary, snapshot):
                    pass
                try:
                    staged.rename(folder)
                except OSError:
                    if not target.is_file():
                        raise
                    with _verified_file(target, snapshot):
                        pass
        except OSError as error:
            raise AcquisitionError("Falha ao preservar a revisão adquirida.") from error
        return target

    def open(self, snapshot: Snapshot) -> AbstractContextManager[BinaryIO]:
        """Abre uma revisão obtida de forma explícita pela estratégia HTTP."""
        return _verified_file(self.acquire(snapshot), snapshot)


def make_transport(mode: Mode, config: Config) -> Transport:
    """Seleciona estratégia sem combinar transporte e parsing."""
    match mode:
        case Mode.LOCAL:
            return LocalTransport(config.root, config.input_dir)
        case Mode.HTTP:
            return HttpTransport(config.input_dir / "revisions")
        case _:
            raise AcquisitionError("Modo de transporte desconhecido.")
