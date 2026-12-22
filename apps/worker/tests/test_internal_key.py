"""Tests for WORKER_INTERNAL_KEY shared-secret authentication."""

import hmac
from collections.abc import AsyncIterator
from typing import Literal
from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from src.lib.config import Settings
from src.lib.internal_key import INTERNAL_KEY_HEADER
from src.main import create_app

SECRET = "test-internal-secret-value"  # noqa: S105
CALLER = "tasks@example.com"
ANALYSIS_BODY = {"task_type": "analysis", "text": "hello world"}


def _client_for(config: Settings) -> AsyncClient:
    # httpx _ASGIApp stub expects MutableMapping; Litestar narrows Scope.
    app = create_app(config)
    return AsyncClient(
        transport=ASGITransport(
            app=app  # ty: ignore[invalid-argument-type]
        ),
        base_url="http://test",
    )


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    async with _client_for(Settings(PROJECT_ENV="local")) as ac:
        yield ac


# ---------------------------------------------------------------------------
# Startup validation: staging/prod fail closed without a key
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("project_env", ["staging", "prod"])
def test_settings_raises_in_deployed_env_without_internal_key(
    project_env: Literal["staging", "prod"],
) -> None:
    with pytest.raises(ValidationError, match="WORKER_INTERNAL_KEY must be set"):
        Settings(PROJECT_ENV=project_env)


@pytest.mark.parametrize("project_env", ["staging", "prod"])
@pytest.mark.parametrize("blank_key", ["", "   ", "\t\n"])
def test_settings_raises_in_deployed_env_with_blank_internal_key(
    project_env: Literal["staging", "prod"], blank_key: str
) -> None:
    with pytest.raises(ValidationError, match="WORKER_INTERNAL_KEY must be set"):
        Settings(PROJECT_ENV=project_env, WORKER_INTERNAL_KEY=blank_key)


@pytest.mark.parametrize("project_env", ["staging", "prod"])
def test_settings_ok_in_deployed_env_with_internal_key(
    project_env: Literal["staging", "prod"],
) -> None:
    settings = Settings(PROJECT_ENV=project_env, WORKER_INTERNAL_KEY=SECRET)
    assert settings.WORKER_INTERNAL_KEY == SECRET


def test_settings_ok_locally_without_internal_key() -> None:
    settings = Settings(PROJECT_ENV="local")
    assert settings.WORKER_INTERNAL_KEY is None


# ---------------------------------------------------------------------------
# Local behaviour: no key configured allows, configured key enforces
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_local_without_key_allows_task_call(client: AsyncClient) -> None:
    response = await client.post("/tasks/process", json=ANALYSIS_BODY)
    assert response.status_code == 202


@pytest.fixture
async def keyed_client() -> AsyncIterator[AsyncClient]:
    async with _client_for(
        Settings(PROJECT_ENV="local", WORKER_INTERNAL_KEY=SECRET)
    ) as ac:
        yield ac


@pytest.mark.asyncio
async def test_local_with_key_allows_matching_header(
    keyed_client: AsyncClient,
) -> None:
    response = await keyed_client.post(
        "/tasks/process",
        json=ANALYSIS_BODY,
        headers={INTERNAL_KEY_HEADER: SECRET},
    )
    assert response.status_code == 202


@pytest.mark.asyncio
async def test_local_with_key_rejects_missing_header(
    keyed_client: AsyncClient,
) -> None:
    response = await keyed_client.post("/tasks/process", json=ANALYSIS_BODY)
    assert response.status_code == 401
    assert response.json() == {
        "status_code": 401,
        "detail": "Missing or invalid internal key",
    }


@pytest.mark.asyncio
async def test_local_with_key_rejects_wrong_header(keyed_client: AsyncClient) -> None:
    response = await keyed_client.post(
        "/tasks/process",
        json=ANALYSIS_BODY,
        headers={INTERNAL_KEY_HEADER: "not-the-secret"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_local_with_key_rejects_whitespace_header(
    keyed_client: AsyncClient,
) -> None:
    response = await keyed_client.post(
        "/tasks/process",
        json=ANALYSIS_BODY,
        headers={INTERNAL_KEY_HEADER: "   "},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_query_param_key_rejected_without_header(
    keyed_client: AsyncClient,
) -> None:
    """Secrets must never travel in query strings (they leak into logs)."""
    response = await keyed_client.post(
        f"/tasks/process?key={SECRET}",
        json=ANALYSIS_BODY,
    )
    assert response.status_code == 401
    assert response.json() == {
        "status_code": 401,
        "detail": "Missing or invalid internal key",
    }


@pytest.mark.asyncio
async def test_key_comparison_uses_constant_time_compare(
    keyed_client: AsyncClient,
) -> None:
    seen: list[tuple[bytes, bytes]] = []
    real_compare = hmac.compare_digest

    def spy(left: bytes, right: bytes) -> bool:
        seen.append((left, right))
        return real_compare(left, right)

    with patch("src.lib.internal_key.hmac.compare_digest", spy):
        response = await keyed_client.post(
            "/tasks/process",
            json=ANALYSIS_BODY,
            headers={INTERNAL_KEY_HEADER: SECRET},
        )
    assert response.status_code == 202
    assert seen == [(SECRET.encode("utf-8"), SECRET.encode("utf-8"))]


# ---------------------------------------------------------------------------
# Runtime misconfiguration: deployed env without a key answers 400, not 500
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_deployed_env_without_key_at_runtime_returns_400() -> None:
    config = Settings(PROJECT_ENV="prod", WORKER_INTERNAL_KEY=SECRET)
    config.WORKER_INTERNAL_KEY = None  # bypass the startup validator
    async with _client_for(config) as deployed:
        response = await deployed.post("/tasks/process", json=ANALYSIS_BODY)
    assert response.status_code == 400
    assert response.json()["status_code"] == 400
    assert "WORKER_INTERNAL_KEY" in response.json()["detail"]


@pytest.mark.asyncio
async def test_local_blank_key_at_runtime_stays_open() -> None:
    config = Settings(PROJECT_ENV="local", WORKER_INTERNAL_KEY=SECRET)
    config.WORKER_INTERNAL_KEY = "   "  # blank counts as unconfigured locally
    async with _client_for(config) as local:
        response = await local.post("/tasks/process", json=ANALYSIS_BODY)
    assert response.status_code == 202


# ---------------------------------------------------------------------------
# Composition with Google OIDC: both must pass when both are enabled
# ---------------------------------------------------------------------------


@pytest.fixture
async def oidc_and_key_client() -> AsyncIterator[AsyncClient]:
    config = Settings(
        PROJECT_ENV="local",
        WORKER_VERIFY_OIDC=True,
        WORKER_OIDC_AUDIENCE="https://example.com",
        WORKER_OIDC_ALLOWED_ACCOUNTS=[CALLER],
        WORKER_INTERNAL_KEY=SECRET,
    )
    async with _client_for(config) as ac:
        yield ac


@pytest.mark.asyncio
async def test_oidc_and_key_both_valid_allows_task(
    oidc_and_key_client: AsyncClient,
) -> None:
    with patch(
        "src.lib.oidc.verify_oauth2_token",
        return_value={"email": CALLER, "email_verified": True},
    ):
        response = await oidc_and_key_client.post(
            "/tasks/process",
            json=ANALYSIS_BODY,
            headers={
                "Authorization": "Bearer valid-token",
                INTERNAL_KEY_HEADER: SECRET,
            },
        )
    assert response.status_code == 202


@pytest.mark.asyncio
async def test_oidc_and_key_rejects_valid_oidc_without_key(
    oidc_and_key_client: AsyncClient,
) -> None:
    with patch(
        "src.lib.oidc.verify_oauth2_token",
        return_value={"email": CALLER, "email_verified": True},
    ):
        response = await oidc_and_key_client.post(
            "/tasks/process",
            json=ANALYSIS_BODY,
            headers={"Authorization": "Bearer valid-token"},
        )
    assert response.status_code == 401
    assert response.json()["detail"] == "Missing or invalid internal key"


@pytest.mark.asyncio
async def test_oidc_and_key_rejects_valid_key_without_oidc_token(
    oidc_and_key_client: AsyncClient,
) -> None:
    response = await oidc_and_key_client.post(
        "/tasks/process",
        json=ANALYSIS_BODY,
        headers={INTERNAL_KEY_HEADER: SECRET},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Missing Authorization header"


# ---------------------------------------------------------------------------
# /health stays unauthenticated
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_health_open_without_internal_key(keyed_client: AsyncClient) -> None:
    response = await keyed_client.get("/health")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_health_open_when_oidc_and_key_enabled(
    oidc_and_key_client: AsyncClient,
) -> None:
    response = await oidc_and_key_client.get("/health")
    assert response.status_code == 200
