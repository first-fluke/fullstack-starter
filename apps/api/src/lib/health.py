"""Health, liveness, and readiness probes."""

import time
from collections.abc import Awaitable, Callable
from typing import Literal

import msgspec
import redis.asyncio as redis
from litestar import Controller, get
from litestar.exceptions import HTTPException
from litestar.status_codes import HTTP_503_SERVICE_UNAVAILABLE
from sqlalchemy import text
from structlog.stdlib import get_logger

from src.lib.config import settings
from src.lib.database import async_session_factory

logger = get_logger(__name__)


class ServiceStatus(msgspec.Struct):
    """Individual service health status."""

    status: Literal["healthy", "unhealthy"]
    latency_ms: float | None = None
    error: str | None = None


class HealthResponse(msgspec.Struct):
    """Health check response with detailed service statuses."""

    status: Literal["healthy", "degraded", "unhealthy"]
    services: dict[str, ServiceStatus]
    version: str = "0.1.0"


async def _ping_database() -> None:
    async with async_session_factory() as session:
        await session.execute(text("SELECT 1"))


async def _ping_redis() -> None:
    async with redis.from_url(settings.REDIS_URL or "") as client:
        await client.ping()


async def _check(ping: Callable[[], Awaitable[None]]) -> ServiceStatus:
    start = time.perf_counter()
    result = ServiceStatus(status="healthy")
    try:
        await ping()
    except Exception:
        logger.warning("Health check failed", exc_info=True)
        result = ServiceStatus(status="unhealthy", error="unavailable")
    result.latency_ms = round((time.perf_counter() - start) * 1000, 2)
    return result


class HealthController(Controller):
    """Health, liveness, and readiness probes."""

    path = "/health"

    @get("/")
    async def health_check(self) -> HealthResponse:
        """Detailed health check endpoint with service statuses."""
        services = {"database": await _check(_ping_database)}
        if settings.REDIS_URL:
            services["redis"] = await _check(_ping_redis)
        statuses = {service.status for service in services.values()}
        return HealthResponse(
            status="degraded" if len(statuses) > 1 else statuses.pop(),
            services=services,
        )

    @get("/live")
    async def liveness_check(self) -> dict[str, str]:
        """Simple liveness probe for Kubernetes."""
        return {"status": "ok"}

    @get("/ready")
    async def readiness_check(self) -> dict[str, str]:
        """Readiness probe - checks if app can serve traffic."""
        if (await _check(_ping_database)).status == "unhealthy":
            raise HTTPException(
                status_code=HTTP_503_SERVICE_UNAVAILABLE, detail="Database not ready"
            )
        return {"status": "ready"}
