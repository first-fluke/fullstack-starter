"""Litestar rejects a request body over ``MAX_BODY_SIZE`` with 413."""

from collections.abc import Iterator

from litestar import Litestar
from litestar.testing import TestClient

from src.lib.config import settings


def _login_body(size: int) -> bytes:
    start, end = b'{"email": "a", "password": "', b'"}'
    return start + b"x" * (size - len(start) - len(end)) + end


def test_oversized_body_rejected(client: TestClient[Litestar]) -> None:
    body = _login_body(settings.MAX_BODY_SIZE + 1)
    response = client.post("/api/auth/login", content=body)
    assert response.status_code == 413
    assert response.json() == {
        "status_code": 413,
        "detail": "Request Entity Too Large",
    }


def test_oversized_chunked_body_rejected(client: TestClient[Litestar]) -> None:
    """Without a Content-Length, the body is counted as it arrives."""

    def chunks() -> Iterator[bytes]:
        body = _login_body(settings.MAX_BODY_SIZE + 1)
        for start in range(0, len(body), 65536):
            yield body[start : start + 65536]

    response = client.post("/api/auth/login", content=chunks())
    assert response.status_code == 413


def test_body_within_limit_reaches_the_route(client: TestClient[Litestar]) -> None:
    response = client.post(
        "/api/auth/login", content=_login_body(settings.MAX_BODY_SIZE)
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid email address"
