"""Liveness job that proves the scheduler is ticking."""

from structlog.stdlib import get_logger

logger = get_logger(__name__)


async def scheduler_heartbeat() -> None:
    logger.info("scheduler heartbeat")
