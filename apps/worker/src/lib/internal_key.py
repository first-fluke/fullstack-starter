"""Shared-secret (internal key) verification guard and dependency."""

import hmac
from typing import Any

from litestar import Request
from litestar.connection import ASGIConnection
from litestar.exceptions import HTTPException
from litestar.handlers.base import BaseRouteHandler
from litestar.status_codes import (
    HTTP_400_BAD_REQUEST,
    HTTP_401_UNAUTHORIZED,
)

from src.lib.config import Settings, settings

INTERNAL_KEY_HEADER = "X-Internal-Key"
# Fallback for callers that cannot set headers (GCP Pub/Sub push): the shared
# secret may also arrive as the ``key`` query parameter.
INTERNAL_KEY_QUERY_PARAM = "key"


def _configured_key(config: Settings) -> str | None:
    """Return the configured internal key, treating blank as unconfigured."""
    key = config.WORKER_INTERNAL_KEY
    if key is None or not key.strip():
        return None
    return key


async def _verify_connection_internal_key(
    connection: ASGIConnection[Any, Any, Any, Any],
) -> None:
    config = connection.app.state.get("worker_settings")
    if not isinstance(config, Settings):
        config = settings
    expected = _configured_key(config)
    if expected is None:
        # No key configured: local development stays open, but a deployed
        # environment reaching this point bypassed the startup validator
        # (runtime override). Fail closed with 400, never 500 — an
        # unauthenticated caller must not trigger a server-error alert.
        if config.PROJECT_ENV in ("staging", "prod"):
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail=(
                    "Worker internal key is not configured. "
                    "Set WORKER_INTERNAL_KEY in the environment."
                ),
            )
        return

    presented = connection.headers.get(INTERNAL_KEY_HEADER, "") or (
        connection.query_params.get(INTERNAL_KEY_QUERY_PARAM, "")
    )
    if not presented or not hmac.compare_digest(
        presented.encode("utf-8"), expected.encode("utf-8")
    ):
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid internal key",
        )


async def verify_internal_key_guard(
    connection: ASGIConnection[Any, Any, Any, Any],
    _: BaseRouteHandler,
) -> None:
    """Validate the X-Internal-Key shared secret when one is configured."""
    await _verify_connection_internal_key(connection)


async def verify_internal_key(
    request: Request[Any, Any, Any],
) -> None:
    """Validate the X-Internal-Key shared secret when one is configured."""
    await _verify_connection_internal_key(request)
