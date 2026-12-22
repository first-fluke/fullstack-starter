"""Request ids and the 500 answer shared by both Litestar applications."""

from collections.abc import Callable
from typing import Any
from uuid import uuid4

import msgspec
import structlog
from litestar import Request, Response
from litestar.datastructures import Headers, MutableScopeHeaders
from litestar.enums import ScopeType
from litestar.middleware import ASGIMiddleware
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR
from litestar.types import ASGIApp, Message, Receive, Scope, Send
from opentelemetry import trace
from structlog.stdlib import get_logger

logger = get_logger(__name__)


class RequestIDMiddleware(ASGIMiddleware):
    """Read or create X-Request-ID, bind it to logs and span, and echo it."""

    scopes = (ScopeType.HTTP,)

    async def handle(
        self, scope: Scope, receive: Receive, send: Send, next_app: ASGIApp
    ) -> None:
        request_id = Headers.from_scope(scope).get("x-request-id") or str(uuid4())
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)
        trace.get_current_span().set_attribute("request.id", request_id)

        async def send_with_id(message: Message) -> None:
            if message["type"] == "http.response.start":
                MutableScopeHeaders.from_message(message)["x-request-id"] = request_id
            await send(message)

        await next_app(scope, receive, send_with_id)


class ErrorResponse(msgspec.Struct):
    """Body of an unhandled error (500)."""

    error: str
    message: str
    request_id: str | None = None
    trace_id: str | None = None


def internal_error_handler(
    project_env: str,
) -> Callable[[Request[Any, Any, Any], Exception], Response[ErrorResponse]]:
    """Answer an unhandled exception with ``ErrorResponse``.

    Register it under status 500. Litestar then routes here every exception that
    is not an ``HTTPException`` and every ``HTTPException`` with status 500.
    Other ``HTTPException``s, request validation included, keep Litestar's own
    body: ``{"status_code", "detail", "extra"?}``.
    """

    def handle(
        request: Request[Any, Any, Any], exc: Exception
    ) -> Response[ErrorResponse]:
        span = trace.get_current_span()
        span.record_exception(exc)
        span.set_status(trace.StatusCode.ERROR, str(exc))
        context = span.get_span_context()
        logger.error(
            "Unhandled exception",
            exc_info=exc,
            path=request.url.path,
            method=request.method,
        )
        hide_message = project_env == "prod"
        return Response(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                error="internal_server_error",
                message="An unexpected error occurred" if hide_message else str(exc),
                request_id=structlog.contextvars.get_contextvars().get("request_id"),
                trace_id=trace.format_trace_id(context.trace_id)
                if context.is_valid
                else None,
            ),
        )

    return handle
