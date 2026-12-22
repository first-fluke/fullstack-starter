"""Tests for POST /tasks/process endpoint and execute_task background function."""

from collections.abc import AsyncIterator
from unittest.mock import Mock

import pytest
from httpx import ASGITransport, AsyncClient
from litestar import Litestar
from litestar.datastructures import State
from tenacity import wait_none

from src.lib.config import Settings
from src.main import app, create_app
from src.routers.tasks import (
    AnalysisPayload,
    EmbeddingPayload,
    TasksController,
    execute_task,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    # httpx _ASGIApp stub expects MutableMapping; Litestar narrows Scope.
    async with AsyncClient(
        transport=ASGITransport(
            app=app  # ty: ignore[invalid-argument-type]
        ),
        base_url="http://test",
    ) as ac:
        yield ac


ANALYSIS_BODY = {"task_type": "analysis", "text": "hello world"}
EMBEDDING_BODY = {"task_type": "embedding", "content": "hello world"}


# ---------------------------------------------------------------------------
# AC1: 202 with valid payload when WORKER_VERIFY_OIDC=False (default)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_process_analysis_returns_202(client: AsyncClient) -> None:
    response = await client.post("/tasks/process", json=ANALYSIS_BODY)
    assert response.status_code == 202
    assert response.json()["status"] == "accepted"


@pytest.mark.asyncio
async def test_process_embedding_returns_202(client: AsyncClient) -> None:
    response = await client.post("/tasks/process", json=EMBEDDING_BODY)
    assert response.status_code == 202


# ---------------------------------------------------------------------------
# AC2: 401 when WORKER_VERIFY_OIDC=True and Authorization header is absent
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_process_returns_401_when_oidc_enabled_and_no_token() -> None:
    protected = create_app(
        Settings(
            WORKER_VERIFY_OIDC=True,
            WORKER_OIDC_AUDIENCE="https://example.com",
            WORKER_OIDC_ALLOWED_ACCOUNTS=["tasks@example.com"],
        )
    )
    # httpx _ASGIApp stub expects MutableMapping; Litestar narrows Scope.
    async with AsyncClient(
        transport=ASGITransport(
            app=protected  # ty: ignore[invalid-argument-type]
        ),
        base_url="http://test",
    ) as client:
        response = await client.post("/tasks/process", json=ANALYSIS_BODY)
    assert response.status_code == 401
    assert response.json() == {
        "status_code": 401,
        "detail": "Missing Authorization header",
    }


@pytest.mark.asyncio
async def test_standalone_tasks_controller_requires_oidc() -> None:
    protected = Litestar(
        route_handlers=[TasksController],
        state=State(
            {
                "worker_settings": Settings(
                    WORKER_VERIFY_OIDC=True,
                    WORKER_OIDC_AUDIENCE="https://example.com",
                    WORKER_OIDC_ALLOWED_ACCOUNTS=["tasks@example.com"],
                )
            }
        ),
    )
    # httpx _ASGIApp stub expects MutableMapping; Litestar narrows Scope.
    async with AsyncClient(
        transport=ASGITransport(
            app=protected  # ty: ignore[invalid-argument-type]
        ),
        base_url="http://test",
    ) as client:
        response = await client.post("/process", json=ANALYSIS_BODY)
    assert response.status_code == 401


# ---------------------------------------------------------------------------
# AC3: 400 in Litestar's validation body for invalid task_type
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_process_returns_400_for_invalid_task_type(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/tasks/process",
        json={"task_type": "unknown", "data": {}},
    )
    assert response.status_code == 400
    body = response.json()
    assert body["status_code"] == 400
    assert body["detail"] == "Validation failed for POST /tasks/process"
    assert [item["source"] for item in body["extra"]] == ["body"]


# ---------------------------------------------------------------------------
# AC4: execute_task retries on transient exception (up to 3 attempts)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_execute_task_gives_up_after_three_attempts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    logger = Mock()
    logger.bind.return_value.info.side_effect = RuntimeError("transient error")
    monkeypatch.setattr("src.routers.tasks.logger", logger)

    with pytest.raises(RuntimeError, match="transient error"):
        await execute_task.retry_with(wait=wait_none())(AnalysisPayload(text="hi"))

    assert logger.bind.return_value.info.call_count == 3


@pytest.mark.asyncio
async def test_execute_task_succeeds_after_transient_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """execute_task succeeds on the third attempt after two transient failures."""
    logger = Mock()
    logger.bind.return_value.info.side_effect = [
        RuntimeError("not yet"),
        RuntimeError("not yet"),
        None,
    ]
    monkeypatch.setattr("src.routers.tasks.logger", logger)

    await execute_task.retry_with(wait=wait_none())(EmbeddingPayload(content="hi"))

    logger.bind.assert_called_with(task_type="embedding")
    assert logger.bind.return_value.info.call_count == 3


# ---------------------------------------------------------------------------
# Request-ID header present on task route responses
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_process_response_includes_request_id(client: AsyncClient) -> None:
    response = await client.post("/tasks/process", json=ANALYSIS_BODY)
    assert "x-request-id" in response.headers


@pytest.mark.asyncio
async def test_process_echoes_request_id(client: AsyncClient) -> None:
    response = await client.post(
        "/tasks/process",
        json=ANALYSIS_BODY,
        headers={"X-Request-ID": "my-trace-99"},
    )
    assert response.headers["x-request-id"] == "my-trace-99"
