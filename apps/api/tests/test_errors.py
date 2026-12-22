"""HTTP errors use Litestar's own body; unhandled errors use ErrorResponse."""

from litestar import Litestar, get
from litestar.exceptions import NotAuthorizedException
from litestar.middleware import DefineMiddleware
from litestar.testing import TestClient

from src.main import RequestIDMiddleware, app


def test_validation_failure_uses_litestar_body(client: TestClient[Litestar]) -> None:
    response = client.post(
        "/api/auth/login", json={"email": "grace@example.com", "password": 123}
    )

    assert response.status_code == 400
    body = response.json()
    assert body["status_code"] == 400
    assert body["detail"] == "Validation failed for POST /api/auth/login"
    assert [(item["key"], item["source"]) for item in body["extra"]] == [
        ("password", "body")
    ]


def test_http_exception_uses_litestar_body(client: TestClient[Litestar]) -> None:
    response = client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.json() == {"status_code": 401, "detail": "Not authenticated"}


def test_unknown_route_uses_litestar_body(client: TestClient[Litestar]) -> None:
    response = client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {"status_code": 404, "detail": "Not Found"}


@get("/boom")
async def boom() -> None:
    raise RuntimeError("boom")


@get("/forbidden")
async def forbidden() -> None:
    raise NotAuthorizedException(detail="Nope")


def test_unhandled_exception_uses_error_response() -> None:
    errors_app = Litestar(
        route_handlers=[boom, forbidden],
        middleware=[DefineMiddleware(RequestIDMiddleware)],
        exception_handlers=app.exception_handlers,
    )
    with TestClient(errors_app) as client:
        unhandled = client.get("/boom")
        named = client.get("/boom", headers={"X-Request-ID": "from-client"})
        handled = client.get("/forbidden")

    assert unhandled.status_code == 500
    assert unhandled.json()["error"] == "internal_server_error"
    # The id the server made up is the one it reports in the header.
    assert unhandled.json()["request_id"]
    assert unhandled.json()["request_id"] == unhandled.headers["X-Request-ID"]
    assert named.json()["request_id"] == "from-client"
    assert handled.status_code == 401
    assert handled.json() == {"status_code": 401, "detail": "Nope"}
