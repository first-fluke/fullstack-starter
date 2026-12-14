"""HTTP errors use Litestar's own body; unhandled errors use ErrorResponse."""

import pytest
from httpx import ASGITransport, AsyncClient
from litestar import Litestar, get
from litestar.datastructures import State
from litestar.exceptions import NotAuthorizedException

from src.lib.config import Settings
from src.main import create_app


@get("/boom")
async def boom() -> None:
    raise RuntimeError("boom")


@get("/forbidden")
async def forbidden() -> None:
    raise NotAuthorizedException(detail="Nope")


@pytest.mark.asyncio
async def test_unhandled_exception_uses_error_response() -> None:
    config = Settings(WORKER_SCHEDULES_FILE=None, PROJECT_ENV="local")
    errors_app = Litestar(
        route_handlers=[boom, forbidden],
        state=State({"worker_settings": config}),
        exception_handlers=create_app(config).exception_handlers,
    )
    # httpx _ASGIApp stub expects MutableMapping; Litestar narrows Scope.
    async with AsyncClient(
        transport=ASGITransport(
            app=errors_app  # ty: ignore[invalid-argument-type]
        ),
        base_url="http://test",
    ) as client:
        unhandled = await client.get("/boom")
        handled = await client.get("/forbidden")

    assert unhandled.status_code == 500
    assert unhandled.json()["error"] == "internal_server_error"
    assert unhandled.json()["message"] == "boom"
    assert handled.status_code == 401
    assert handled.json() == {"status_code": 401, "detail": "Nope"}


@pytest.mark.asyncio
async def test_unknown_route_uses_litestar_body() -> None:
    app = create_app(Settings(WORKER_SCHEDULES_FILE=None))
    # httpx _ASGIApp stub expects MutableMapping; Litestar narrows Scope.
    async with AsyncClient(
        transport=ASGITransport(
            app=app  # ty: ignore[invalid-argument-type]
        ),
        base_url="http://test",
    ) as client:
        response = await client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {"status_code": 404, "detail": "Not Found"}
