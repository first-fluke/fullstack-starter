"""The GCP stack pushes Pub/Sub messages unwrapped to POST /tasks/process.

The message data is the request body and the message attributes are request
headers (``apps/infra/gcp/pubsub.tf`` and ``scheduler.tf``).
"""

import pytest
from httpx import ASGITransport, AsyncClient, Response

from src.lib.config import Settings
from src.main import create_app

SECRET = "test-internal-secret-value"  # noqa: S105


async def _push(attributes: dict[str, str]) -> Response:
    app = create_app(Settings(PROJECT_ENV="staging", WORKER_INTERNAL_KEY=SECRET))
    # httpx _ASGIApp stub expects MutableMapping; Litestar narrows Scope.
    async with AsyncClient(
        transport=ASGITransport(
            app=app  # ty: ignore[invalid-argument-type]
        ),
        base_url="http://test",
    ) as client:
        return await client.post(
            "/tasks/process",
            content=b'{"task_type":"analysis","text":"daily report"}',
            headers={
                "Authorization": "Bearer push-token",
                "x-goog-pubsub-message-id": "1",
                **attributes,
            },
        )


@pytest.mark.asyncio
async def test_push_with_internal_key_attribute_is_accepted() -> None:
    response = await _push({
        "Content-Type": "application/json",
        "X-Internal-Key": SECRET,
    })
    assert response.status_code == 202


@pytest.mark.asyncio
async def test_push_without_internal_key_attribute_is_rejected() -> None:
    response = await _push({"Content-Type": "application/json"})
    assert response.status_code == 401
