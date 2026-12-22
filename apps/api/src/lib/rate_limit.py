"""Rate limits for single routes, enforced by Litestar's own middleware."""

from typing import Any

from litestar import Request
from litestar.middleware import DefineMiddleware
from litestar.middleware.rate_limit import RateLimitConfig


def _client_and_path(request: Request[Any, Any, Any]) -> str:
    return f"{request.client.host if request.client else ''}:{request.url.path}"


def per_minute(requests: int) -> DefineMiddleware:
    """Allow each client address ``requests`` calls a minute on a path.

    Behind a proxy, uvicorn replaces ``request.client`` with the address from
    ``X-Forwarded-For``, but only when ``FORWARDED_ALLOW_IPS`` lists the proxy.
    """
    return RateLimitConfig(
        rate_limit=("minute", requests), identifier_for_request=_client_and_path
    ).middleware
