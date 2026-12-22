"""Guards for task callers: the shared internal key and opt-in Google OIDC.

``Settings`` refuses to start a deployed worker without the settings read here.
If one disappears at runtime, the answer is 400, never 500: an unauthenticated
caller must not be able to trigger a server-error alert.
"""

import hmac
from typing import Any

from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2.id_token import verify_oauth2_token
from litestar.connection import ASGIConnection
from litestar.exceptions import (
    ClientException,
    NotAuthorizedException,
    PermissionDeniedException,
)
from litestar.handlers.base import BaseRouteHandler

from src.lib.config import settings

INTERNAL_KEY_HEADER = "X-Internal-Key"


async def verify_oidc_guard(
    connection: ASGIConnection[Any, Any, Any, Any], _: BaseRouteHandler
) -> None:
    """Validate a Google-signed OIDC token when WORKER_VERIFY_OIDC is enabled."""
    config = connection.app.state.get("worker_settings", settings)
    if not config.WORKER_VERIFY_OIDC:
        return
    if not config.WORKER_OIDC_AUDIENCE:
        raise ClientException(detail="WORKER_OIDC_AUDIENCE is not configured")

    scheme, _sep, token = connection.headers.get("Authorization", "").partition(" ")
    if scheme != "Bearer" or not token.strip():
        raise NotAuthorizedException(detail="Missing Authorization header")
    try:
        claims = verify_oauth2_token(
            token.strip(), GoogleRequest(), audience=config.WORKER_OIDC_AUDIENCE
        )
    except Exception as exc:
        raise NotAuthorizedException(detail="Invalid or expired OIDC token") from exc

    # Google signs a token for this audience for any account that asks.
    if (
        not claims.get("email_verified")
        or claims.get("email") not in config.WORKER_OIDC_ALLOWED_ACCOUNTS
    ):
        raise PermissionDeniedException(
            detail="OIDC caller is not an allowed service account"
        )


async def verify_internal_key_guard(
    connection: ASGIConnection[Any, Any, Any, Any], _: BaseRouteHandler
) -> None:
    """Validate the X-Internal-Key shared secret when one is configured."""
    config = connection.app.state.get("worker_settings", settings)
    expected = config.WORKER_INTERNAL_KEY or ""
    if not expected.strip():
        if config.PROJECT_ENV == "local":
            return
        raise ClientException(detail="WORKER_INTERNAL_KEY is not configured")
    presented = connection.headers.get(INTERNAL_KEY_HEADER, "")
    if not hmac.compare_digest(presented.encode(), expected.encode()):
        raise NotAuthorizedException(detail="Missing or invalid internal key")
