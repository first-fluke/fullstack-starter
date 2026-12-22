"""Health check router."""

from typing import Literal

import msgspec
from litestar import Controller, Response, get
from litestar.datastructures import State
from litestar.status_codes import HTTP_200_OK, HTTP_503_SERVICE_UNAVAILABLE

from src.lib.scheduler import SchedulerStatus


class HealthResponse(msgspec.Struct):
    status: Literal["healthy", "unhealthy"]
    environment: str
    version: str = "0.1.0"
    # Present only when WORKER_SCHEDULES_FILE enables the in-process scheduler.
    scheduler: SchedulerStatus | None = None


class HealthController(Controller):
    """Health checks using the scheduler attached to this application."""

    path = "/"

    @get("/health", tags=["Health"], operation_id="HealthHealthCheck")
    async def health_check(self, state: State) -> Response[HealthResponse]:
        scheduler = state.scheduler.snapshot() if state.scheduler else None
        healthy = scheduler is None or scheduler.running
        return Response(
            HealthResponse(
                status="healthy" if healthy else "unhealthy",
                environment=state.worker_settings.PROJECT_ENV,
                scheduler=scheduler,
            ),
            status_code=HTTP_200_OK if healthy else HTTP_503_SERVICE_UNAVAILABLE,
        )
