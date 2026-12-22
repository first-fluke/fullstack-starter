"""MinIO, S3 and GCS backends against a local server that keeps objects in memory."""

import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import cast
from urllib.parse import parse_qs, urlsplit

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from src.lib.config import settings
from src.lib.storage.base import StorageProvider
from src.lib.storage.factory import get_storage_provider


class _ObjectServer(ThreadingHTTPServer):
    """The part of the S3 and GCS XML APIs that the provider uses."""

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), _Handler)
        self.objects: dict[str, tuple[bytes, str | None]] = {}
        self.requests: list[tuple[str, dict[str, str]]] = []

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_port}"


class _Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:
        pass

    def _handle(self) -> None:
        server = cast(_ObjectServer, self.server)
        body = self.rfile.read(int(self.headers.get("content-length", 0)))
        headers = {name.lower(): value for name, value in self.headers.items()}
        server.requests.append((self.command, headers))
        objects = server.objects
        path = urlsplit(self.path).path
        status, answer = 200, b""
        if self.command == "PUT":
            objects[path] = (body, headers.get("content-type"))
        elif self.command == "POST":  # S3 bulk delete, also for a single object
            key = body.split(b"<Key>")[1].split(b"</Key>")[0].decode()
            objects.pop(f"{path}/{key}", None)
            answer = f"<DeleteResult><Deleted><Key>{key}</Key></Deleted></DeleteResult>"
            answer = answer.encode()
        elif path not in objects:
            status = 404
        elif self.command == "DELETE":
            del objects[path]
            status = 204
        else:
            answer = objects[path][0]
        self.send_response(status)
        self.send_header("content-length", str(len(answer)))
        self.send_header("etag", '"1"')
        self.send_header("last-modified", "Tue, 22 Dec 2026 00:00:00 GMT")
        self.end_headers()
        self.wfile.write(answer)

    do_GET = do_PUT = do_POST = do_DELETE = _handle


@pytest.fixture
def server() -> Iterator[_ObjectServer]:
    with _ObjectServer() as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        yield server
        server.shutdown()


@pytest.fixture(autouse=True)
def _clear_cache() -> Iterator[None]:
    get_storage_provider.cache_clear()
    yield
    get_storage_provider.cache_clear()


def _gcs_key(**extra: object) -> str:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    account = {
        "private_key": pem.decode(),
        "private_key_id": "1",
        "client_email": "api@example.iam.gserviceaccount.com",
        **extra,
    }
    return json.dumps(account)


@pytest.fixture(params=["minio", "s3", "gcs"])
def provider(
    request: pytest.FixtureRequest,
    server: _ObjectServer,
    monkeypatch: pytest.MonkeyPatch,
) -> StorageProvider:
    monkeypatch.setattr(settings, "STORAGE_BACKEND", request.param)
    if request.param == "minio":
        # No scheme, as in the default setting.
        monkeypatch.setattr(
            settings, "MINIO_ENDPOINT", server.url.removeprefix("http://")
        )
    elif request.param == "s3":
        monkeypatch.setenv("AWS_ENDPOINT", server.url)
        monkeypatch.setenv("AWS_ALLOW_HTTP", "true")
        monkeypatch.setenv("AWS_REGION", "ap-northeast-2")
        monkeypatch.setenv("AWS_ACCESS_KEY_ID", "key")
        monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "secret")
    else:
        account = _gcs_key(gcs_base_url=server.url, disable_oauth=True)
        monkeypatch.setenv("GOOGLE_SERVICE_ACCOUNT_KEY", account)
        monkeypatch.setenv("GOOGLE_ALLOW_HTTP", "true")
    return get_storage_provider()


async def test_object_round_trip(
    provider: StorageProvider, server: _ObjectServer
) -> None:
    url = await provider.upload("uploads", "a.txt", b"hello", "text/plain")

    assert urlsplit(url).path == "/uploads/a.txt"
    assert list(server.objects.values()) == [(b"hello", "text/plain")]
    assert await provider.download("uploads", "a.txt") == b"hello"

    await provider.delete("uploads", "a.txt")
    assert server.objects == {}


async def test_missing_object(provider: StorageProvider) -> None:
    with pytest.raises(FileNotFoundError):
        await provider.download("uploads", "missing.txt")
    await provider.delete("uploads", "missing.txt")


async def test_minio_ignores_aws_credentials_from_the_environment(
    server: _ObjectServer, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("AWS_SESSION_TOKEN", "belongs-to-another-key")
    monkeypatch.setattr(settings, "STORAGE_BACKEND", "minio")
    monkeypatch.setattr(settings, "MINIO_ENDPOINT", server.url)

    await get_storage_provider().upload("uploads", "a.txt", b"hello")

    _, headers = server.requests[0]
    assert "x-amz-security-token" not in headers
    assert "Credential=minioadmin/" in headers["authorization"]


async def test_minio_signed_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "STORAGE_BACKEND", "minio")
    monkeypatch.setattr(settings, "MINIO_ENDPOINT", "https://s3.example.com")

    url = await get_storage_provider().get_signed_url("uploads", "a.txt", 600)

    parts = urlsplit(url)
    assert parts.netloc == "s3.example.com"
    assert parts.path == "/uploads/a.txt"
    assert parse_qs(parts.query)["X-Amz-Expires"] == ["600"]


async def test_gcs_signed_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "STORAGE_BACKEND", "gcs")
    monkeypatch.setenv("GOOGLE_SERVICE_ACCOUNT_KEY", _gcs_key())

    url = await get_storage_provider().get_signed_url("uploads", "a.txt", 600)

    parts = urlsplit(url)
    assert "uploads" in parts.netloc + parts.path
    assert parse_qs(parts.query)["X-Goog-Expires"] == ["600"]
