"""Litestar controller exposing the TanStack AI AG-UI SSE chat endpoint."""

from litestar import Controller, Router, post
from litestar.exceptions import HTTPException
from litestar.params import JSONBody
from litestar.response import Stream
from litestar.status_codes import (
    HTTP_200_OK,
    HTTP_400_BAD_REQUEST,
    HTTP_503_SERVICE_UNAVAILABLE,
)

from src.lib.ai import (
    AIProviderConfigurationError,
    RunAgentInput,
    extract_chat_messages,
    get_ai_provider,
    stream_agui_events,
)
from src.lib.auth import require_auth_guard
from src.lib.config import settings

_SSE_HEADERS = {
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no",
}


class AIChatController(Controller):
    """Streaming chat endpoints compatible with ``@tanstack/ai-react``."""

    path = "/"
    tags = ("AI",)

    @post(
        "/chat",
        status_code=HTTP_200_OK,
        guards=[require_auth_guard],
        include_in_schema=False,
    )
    async def ai_chat(self, data: JSONBody[RunAgentInput]) -> Stream:
        """Stream an AG-UI SSE chat response for a TanStack AI client."""
        thread_id = data.thread_id.strip()
        if not thread_id:
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail="threadId must not be empty",
            )

        messages = extract_chat_messages(data.messages)
        if not messages:
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail="At least one message with text content is required",
            )

        try:
            provider = get_ai_provider()
        except AIProviderConfigurationError as exc:
            raise HTTPException(
                status_code=HTTP_503_SERVICE_UNAVAILABLE,
                detail=str(exc),
            ) from exc

        model_override = data.forwarded_props.get("model")
        model = (
            model_override.strip()
            if isinstance(model_override, str) and model_override.strip()
            else provider.model
        )
        if model != provider.model and model not in settings.AI_ALLOWED_MODELS:
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail="Requested model is not allowed",
            )

        return Stream(
            stream_agui_events(
                provider,
                thread_id=thread_id,
                run_id=data.run_id,
                messages=messages,
                model=model,
            ),
            media_type="text/event-stream",
            headers=_SSE_HEADERS,
        )


router = Router(
    path="/api/ai",
    route_handlers=[AIChatController],
)
