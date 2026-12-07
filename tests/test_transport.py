"""Comportamento do transporte HTTP com cliente controlado."""

import hashlib
from dataclasses import replace
from pathlib import PurePosixPath
from unittest.mock import Mock

import pytest
import requests

from fpip.config import Mode, load_config
from fpip.errors import AcquisitionError, IntegrityError
from fpip.extract.manifest import Snapshot, Source
from fpip.extract.readers import read_reference
from fpip.extract.transport import HttpTransport, make_transport

PAYLOAD = b'[{"data":"01/01/2025","valor":"-0.10"}]'


@pytest.fixture
def snapshot():
    return Snapshot(
        Source.BCB,
        PurePosixPath("data/raw/ref.json"),
        len(PAYLOAD),
        hashlib.sha256(PAYLOAD).hexdigest(),
        "{}",
        "https://example.invalid/ref",
        None,
    )


class Response:
    """Resposta de fixture com protocolo de fechamento do Requests."""

    def __init__(self, status=200, payload=PAYLOAD):
        self.status_code = status
        self.payload = payload
        self.closed = False

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.closed = True

    def iter_content(self, chunk_size):
        yield self.payload[:1]
        yield self.payload[1:]


def test_http_factory_and_explicit_revision_is_verified_and_reused(workspace, snapshot):
    config = load_config(cwd=workspace, environ={})
    assert isinstance(make_transport(Mode.HTTP, config), HttpTransport)
    response = Response()
    get = Mock(return_value=response)
    transport = HttpTransport(config.input_dir / "revisions", get=get)
    with transport.open(snapshot) as stream:
        assert stream.read() == PAYLOAD
    assert response.closed
    assert transport.acquire(snapshot).read_bytes() == PAYLOAD
    get.assert_called_once_with(
        snapshot.url,
        stream=True,
        timeout=(5, 20),
        verify=True,
        allow_redirects=False,
        headers={"Accept-Encoding": "identity"},
    )


def test_factory_switches_transport_with_same_parser(workspace, snapshot, monkeypatch):
    config = load_config(cwd=workspace, environ={})
    (workspace / snapshot.path).write_bytes(PAYLOAD)
    local = make_transport(Mode.LOCAL, config)
    remote = make_transport(Mode.HTTP, config)
    response = Response()
    request = Mock(return_value=response)
    monkeypatch.setattr(remote, "_get", request)

    rows = []
    for strategy in (local, remote):
        with strategy.open(snapshot) as source:
            rows.append(list(read_reference(source, snapshot.source)))

    assert rows[0] == rows[1] == [{"data": "01/01/2025", "valor": "-0.10"}]
    assert response.closed
    request.assert_called_once()


@pytest.mark.parametrize(
    ("responses", "exception", "calls"),
    [
        ([Response(403)], AcquisitionError, 1),
        ([Response(302)], AcquisitionError, 1),
        ([requests.exceptions.SSLError()], AcquisitionError, 1),
        (
            [requests.Timeout(), Response(503), requests.ConnectionError()],
            AcquisitionError,
            3,
        ),
        ([Response(payload=PAYLOAD + b"extra")], IntegrityError, 1),
        ([Response(payload=PAYLOAD.replace(b"-0.10", b"-0.11"))], IntegrityError, 1),
        ([Response(payload=PAYLOAD[:-1])], IntegrityError, 1),
    ],
)
def test_http_permanent_errors_and_integrity_never_publish(
    tmp_path, snapshot, responses, exception, calls
):
    get = Mock(side_effect=responses)
    transport = HttpTransport(tmp_path, get=get)
    with pytest.raises(exception):
        transport.acquire(snapshot)
    assert get.call_count == calls
    assert list(tmp_path.rglob("*.json")) == []


def test_http_transient_failure_recovers(tmp_path, snapshot):
    get = Mock(side_effect=[requests.Timeout(), Response(502), Response()])
    assert HttpTransport(tmp_path, get=get).acquire(snapshot).read_bytes() == PAYLOAD
    assert get.call_count == 3


def test_unverified_existing_revision_is_not_replaced(tmp_path, snapshot):
    file = tmp_path / snapshot.sha256 / snapshot.path.name
    file.parent.mkdir()
    file.write_bytes(b"pre-existing")
    get = Mock()
    with pytest.raises(IntegrityError):
        HttpTransport(tmp_path, get=get).acquire(snapshot)
    assert file.read_bytes() == b"pre-existing"
    get.assert_not_called()


@pytest.mark.parametrize(
    "url", ["http://example.invalid/get", "https://user:secret@example.invalid/get"]
)
def test_http_rejects_unsafe_url(tmp_path, snapshot, url):
    get = Mock()
    with pytest.raises(AcquisitionError, match="HTTPS"):
        HttpTransport(tmp_path, get=get).acquire(replace(snapshot, url=url))
    get.assert_not_called()
