from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from core.http import RequestIDMiddleware, internal_error_handler
from core.logging import configure_logging
from litestar import Litestar
from litestar.config.compression import CompressionConfig
from litestar.datastructures import State
from litestar.openapi.config import OpenAPIConfig
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR

from src.lib.config import Settings, get_settings
from src.lib.scheduler import WorkerScheduler
from src.lib.schedules import load_schedules
from src.routers import tasks
from src.routers.health import HealthController


def build_scheduler(config: Settings) -> WorkerScheduler | None:
    """Create the cron scheduler when a schedule file is configured.

    Managed stacks deliver scheduled work through Cloud Tasks / Pub/Sub and
    leave ``WORKER_SCHEDULES_FILE`` unset, so they never start a scheduler.
    An invalid file fails startup instead of silently running nothing.
    """
    if config.WORKER_SCHEDULES_FILE is None:
        return None
    return WorkerScheduler(load_schedules(config.WORKER_SCHEDULES_FILE))


def create_app(config: Settings | None = None) -> Litestar:
    config = config if config is not None else get_settings()
    runtime = build_scheduler(config)

    @asynccontextmanager
    async def lifespan(_app: Litestar) -> AsyncGenerator[None]:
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
        state=State({"worker_settings": config, "scheduler": runtime}),
        route_handlers=[HealthController, tasks.router],
        middleware=[RequestIDMiddleware()],
        compression_config=CompressionConfig(backend="gzip", gzip_compress_level=6),
        openapi_config=openapi_config,
        logging_config=configure_logging(config.PROJECT_ENV),
        exception_handlers={
            HTTP_500_INTERNAL_SERVER_ERROR: internal_error_handler(config.PROJECT_ENV)
        },
        lifespan=[lifespan],
    )


app = create_app()
