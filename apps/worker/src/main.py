from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

import msgspec
from litestar import Litestar, Request, Response
from litestar.config.compression import CompressionConfig
from litestar.datastructures import State
from litestar.middleware import DefineMiddleware
from litestar.openapi.config import OpenAPIConfig
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR

from src.lib.config import Settings, get_settings
from src.lib.logging import configure_logging, get_logger, get_structlog_plugin
from src.lib.middleware import REQUEST_ID_HEADER, RequestIDMiddleware
from src.lib.scheduler import WorkerScheduler
from src.lib.schedules import load_schedules
from src.routers import tasks
from src.routers.health import build_health_router

logger = get_logger(__name__)


def build_scheduler(config: Settings) -> WorkerScheduler | None:
    """Create the cron scheduler when a schedule file is configured.

    Managed stacks deliver scheduled work through Cloud Tasks / Pub/Sub and
    leave ``WORKER_SCHEDULES_FILE`` unset, so they never start a scheduler.
    An invalid file fails startup instead of silently running nothing.
    """
    if config.WORKER_SCHEDULES_FILE is None:
        return None
    return WorkerScheduler(load_schedules(config.WORKER_SCHEDULES_FILE))


class ErrorResponse(msgspec.Struct):
    """Body of an unhandled error (500)."""

    error: str
    message: str
    request_id: str | None = None


def internal_error_handler(
    request: Request[Any, Any, Any], exc: Exception
) -> Response[ErrorResponse]:
    """Answer an unhandled exception with ``ErrorResponse``.

    Registered under status 500, so Litestar routes here every exception that
    is not an ``HTTPException`` and every ``HTTPException`` with status 500.
    Other ``HTTPException``s, request validation included, keep Litestar's
    own body: ``{"status_code", "detail", "extra"?}``.
    """
    request_id = request.headers.get(REQUEST_ID_HEADER)
    logger.exception(
        "Unhandled exception",
        exc_info=exc,
        request_id=request_id,
        path=request.url.path,
        method=request.method,
    )
    config = request.app.state.get("worker_settings")
    hide_message = not isinstance(config, Settings) or config.PROJECT_ENV == "prod"
    return Response(
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error="internal_server_error",
            message="An unexpected error occurred" if hide_message else str(exc),
            request_id=request_id,
        ),
    )


def create_app(config: Settings | None = None) -> Litestar:
    config = config if config is not None else get_settings()
    runtime = build_scheduler(config)

    @asynccontextmanager
    async def lifespan(_app: Litestar) -> AsyncGenerator[None]:
        configure_logging()
        if runtime is not None:
            runtime.start()
        try:
            yield
        finally:
            if runtime is not None:
                await runtime.stop()

    openapi_config = (
        OpenAPIConfig(
            title=f"{config.PROJECT_NAME} Worker",
            version="0.1.0",
            path="/docs",
        )
        if config.PROJECT_ENV != "prod"
        else None
    )

    return Litestar(
        state=State({"worker_settings": config}),
        route_handlers=[
            build_health_router(runtime, environment=config.PROJECT_ENV),
            tasks.router,
        ],
        middleware=[DefineMiddleware(RequestIDMiddleware)],
        compression_config=CompressionConfig(backend="gzip", gzip_compress_level=6),
        openapi_config=openapi_config,
        plugins=[get_structlog_plugin()],
        exception_handlers={HTTP_500_INTERNAL_SERVER_ERROR: internal_error_handler},
        lifespan=[lifespan],
    )


app = create_app()
