from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from core.http import RequestIDMiddleware, internal_error_handler
from core.logging import configure_logging
from litestar import Litestar
from litestar.config.compression import CompressionConfig
from litestar.config.cors import CORSConfig
from litestar.di import Provide
from litestar.middleware import DefineMiddleware
from litestar.openapi.config import OpenAPIConfig
from litestar.openapi.spec import Components, SecurityScheme
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR
from litestar.stores.redis import RedisStore
from structlog.stdlib import get_logger

from src.ai.router import router as ai_router
from src.auth.router import router as auth_router
from src.lib.ai.providers import aclose_ai_provider
from src.lib.auth import JWEAuthenticationMiddleware, get_current_user
from src.lib.config import settings
from src.lib.database import get_db
from src.lib.health import HealthController
from src.lib.honeypot import install_honeypot
from src.lib.storage import aclose_storage_provider, get_storage_provider
from src.lib.telemetry import (
    configure_telemetry,
    get_opentelemetry_plugin,
    instrument_app,
)

# Configure logging first
logging_config = configure_logging(settings.PROJECT_ENV)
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
        RequestIDMiddleware(),
        DefineMiddleware(JWEAuthenticationMiddleware, exclude=["^/health"]),
    ],
    cors_config=cors_config,
    compression_config=compression_config,
    openapi_config=openapi_config,
    logging_config=logging_config,
    plugins=[get_opentelemetry_plugin()],
    exception_handlers={
        HTTP_500_INTERNAL_SERVER_ERROR: internal_error_handler(settings.PROJECT_ENV)
    },
    lifespan=[lifespan],
)

install_honeypot(app, settings)
