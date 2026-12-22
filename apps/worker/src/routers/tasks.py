"""Task processing controller."""

import msgspec
from litestar import Controller, Response, Router, post
from litestar.background_tasks import BackgroundTask
from litestar.params import JSONBody
from litestar.status_codes import HTTP_202_ACCEPTED
from structlog.stdlib import get_logger
from tenacity import retry, stop_after_attempt, wait_exponential

from src.lib.guards import verify_internal_key_guard, verify_oidc_guard

logger = get_logger(__name__)


class AnalysisPayload(msgspec.Struct, tag_field="task_type", tag="analysis"):
    text: str
    options: dict[str, object] = msgspec.field(default_factory=dict)


class EmbeddingPayload(msgspec.Struct, tag_field="task_type", tag="embedding"):
    content: str
    model: str = "text-embedding-3-small"


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10), reraise=True)
async def execute_task(payload: AnalysisPayload | EmbeddingPayload) -> None:
    """Execute the task payload. Transient failures are retried twice."""
    log = logger.bind(task_type=payload.__struct_config__.tag)
    try:
        match payload:
            case AnalysisPayload():
                log.info("executing analysis task")
            case EmbeddingPayload():
                log.info("executing embedding task")
    except Exception:
        log.exception("task execution failed")
        raise


class TasksController(Controller):
    """Task endpoints guarded by Google OIDC and the internal-key shared secret.

    Both guards run when both mechanisms are configured: OIDC verification
    applies only when ``WORKER_VERIFY_OIDC`` is enabled, while the internal
    key applies whenever ``WORKER_INTERNAL_KEY`` is set.
    """

    path = "/"
    guards = (verify_oidc_guard, verify_internal_key_guard)

    @post("/process", status_code=HTTP_202_ACCEPTED)
    async def process_task(
        self, data: JSONBody[AnalysisPayload | EmbeddingPayload]
    ) -> Response[dict[str, str]]:
        return Response(
            {"status": "accepted"}, background=BackgroundTask(execute_task, data)
        )


router = Router(path="/tasks", tags=["Tasks"], route_handlers=[TasksController])
