from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any
from uuid import uuid4

import msgspec
import structlog
from litestar import Litestar, Request, Response
from litestar.config.compression import CompressionConfig
from litestar.config.cors import CORSConfig
from litestar.di import Provide
from litestar.middleware import DefineMiddleware
from litestar.openapi.config import OpenAPIConfig
from litestar.openapi.spec import Components, SecurityScheme
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR
from litestar.stores.redis import RedisStore
from litestar.types import ASGIApp, Message, Receive, Scope, Send
from opentelemetry import trace

from src.ai.router import router as ai_router
from src.auth.router import router as auth_router
from src.lib.ai.providers import aclose_ai_provider
from src.lib.auth import JWEAuthenticationMiddleware, get_current_user
from src.lib.config import settings
from src.lib.database import get_db
from src.lib.health import HealthController
from src.lib.logging import configure_logging, get_logger, get_structlog_plugin
from src.lib.storage import aclose_storage_provider, get_storage_provider
from src.lib.telemetry import (
    configure_telemetry,
    get_opentelemetry_plugin,
    instrument_app,
)

# Configure logging first
configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: Litestar) -> AsyncGenerator[None]:
    """Application lifespan handler for startup/shutdown events."""
    # Startup
    logger.info("Starting application", env=settings.PROJECT_ENV)
    configure_telemetry()
    instrument_app(app)
    yield
    # Shutdown
    logger.info("Shutting down application")
    await aclose_ai_provider()
    await aclose_storage_provider()


class RequestIDMiddleware:
    """Add request ID to each request for tracing."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id: str | None = None
        for name, value in scope.get("headers", []):
            if name.lower() == b"x-request-id":
                request_id = value.decode("latin-1")
                break
        if not request_id:
            request_id = str(uuid4())

        # Bind request ID to structlog context
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)

        # Add to current span
        span = trace.get_current_span()
        if span.is_recording():
            span.set_attribute("request.id", request_id)

        req_id_bytes = request_id.encode("latin-1")

        async def wrapped_send(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                headers.append((b"x-request-id", req_id_bytes))
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, wrapped_send)


# Error response model
class ErrorResponse(msgspec.Struct):
    """Body of an unhandled error (500)."""

    error: str
    message: str
    request_id: str | None = None
    trace_id: str | None = None


def global_exception_handler(
    request: Request[Any, Any, Any], exc: Exception
) -> Response[Any]:
    """Answer an unhandled exception with ``ErrorResponse``.

    Registered under status 500, so Litestar routes here every exception that
    is not an ``HTTPException`` and every ``HTTPException`` with status 500.
    Other ``HTTPException``s, request validation included, keep Litestar's
    own body: ``{"status_code", "detail", "extra"?}``.
    """
    request_id = structlog.contextvars.get_contextvars().get("request_id")

    # Get trace context
    span = trace.get_current_span()
    trace_id = None
    if span.is_recording():
        ctx = span.get_span_context()
        trace_id = format(ctx.trace_id, "032x")
        span.record_exception(exc)
        span.set_status(trace.StatusCode.ERROR, str(exc))

    # Log the exception
    logger.exception(
        "Unhandled exception",
        exc_info=exc,
        request_id=request_id,
        path=request.url.path,
        method=request.method,
    )

    # Return consistent error response
    return Response(
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        content=msgspec.to_builtins(
            ErrorResponse(
                error="internal_server_error",
                message="An unexpected error occurred"
                if settings.PROJECT_ENV == "prod"
                else str(exc),
                request_id=request_id,
                trace_id=trace_id,
            )
        ),
    )


cors_config = CORSConfig(
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

compression_config = CompressionConfig(backend="gzip", gzip_compress_level=6)

openapi_config = (
    OpenAPIConfig(
        title=settings.PROJECT_NAME,
        version="0.1.0",
        path="/docs",
        # Name each operation after its handler, e.g. ``login``. Litestar
        # rejects duplicate operation ids, so handler names stay unique.
        operation_id_creator=lambda handler, _method, _path: handler.handler_name,
        components=Components(
            security_schemes={
                "BearerToken": SecurityScheme(
                    type="http",
                    scheme="bearer",
                    bearer_format="JWE",
                    description="First-party JWE access token",
                )
            }
        ),
    )
    if settings.PROJECT_ENV != "prod"
    else None
)

app = Litestar(
    route_handlers=[
        HealthController,
        auth_router,
        ai_router,
    ],
    dependencies={
        "db": Provide(get_db),
        "storage": Provide(get_storage_provider, sync_to_thread=False),
        "current_user": Provide(get_current_user),
    },
    stores={"rate_limit": RedisStore.with_client(url=settings.REDIS_URL)}
    if settings.REDIS_URL
    else None,
    request_max_body_size=settings.MAX_BODY_SIZE,
    middleware=[
        DefineMiddleware(RequestIDMiddleware),
        DefineMiddleware(JWEAuthenticationMiddleware, exclude=["^/health"]),
    ],
    cors_config=cors_config,
    compression_config=compression_config,
    openapi_config=openapi_config,
    plugins=[
        get_opentelemetry_plugin(),
        get_structlog_plugin(),
    ],
    exception_handlers={HTTP_500_INTERNAL_SERVER_ERROR: global_exception_handler},
    lifespan=[lifespan],
)
