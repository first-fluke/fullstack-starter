"""AG-UI Server-Sent Events protocol models and encoder for TanStack AI.

Implements the wire contract expected by ``@tanstack/ai-react``'s
``fetchServerSentEvents`` connection adapter:
- Request body: AG-UI ``RunAgentInput``. Fields this backend does not use
  (``tools``, ``state``, ``context``, …) are ignored.
- Response stream: ``text/event-stream`` emitting ``data: <json>\\n\\n`` frames
  for ``RUN_STARTED``, ``TEXT_MESSAGE_START``, ``TEXT_MESSAGE_CONTENT``,
  ``TEXT_MESSAGE_END``, ``RUN_FINISHED``, and ``RUN_ERROR``.
"""

import json
import time
from collections.abc import AsyncGenerator, Sequence
from typing import Any
from uuid import uuid4

import msgspec
from structlog.stdlib import get_logger

from src.lib.ai.providers import AIProvider, ChatMessage

logger = get_logger(__name__)


class AGUIMessage(msgspec.Struct):
    """Single message row in AG-UI ``RunAgentInput.messages``."""

    role: str
    content: str | list[dict[str, Any]] | None = None


class RunAgentInput(msgspec.Struct, rename="camel"):
    """AG-UI ``RunAgentInput`` request payload sent by ``fetchServerSentEvents``."""

    thread_id: str
    run_id: str = ""
    messages: list[AGUIMessage] = msgspec.field(default_factory=list)
    forwarded_props: dict[str, Any] = msgspec.field(default_factory=dict)


def _part_text(part: dict[str, Any]) -> str:
    """Read a text part, which carries its text as ``text`` or ``content``."""
    values = (part.get("text"), part.get("content"))
    return next((value for value in values if isinstance(value, str)), "")


def extract_chat_messages(messages: Sequence[AGUIMessage]) -> list[ChatMessage]:
    """Convert AG-UI wire messages into normalized ``ChatMessage`` turns."""
    normalized: list[ChatMessage] = []
    for message in messages:
        text = message.content or ""
        if isinstance(text, list):
            text = "".join(_part_text(p) for p in text if p.get("type") == "text")
        text = text.strip()
        if text and message.role in {"system", "developer", "user", "assistant"}:
            normalized.append(ChatMessage(role=message.role, content=text))
    return normalized


def _event(kind: str, **fields: Any) -> bytes:
    """Encode an AG-UI event into a single SSE ``data:`` frame."""
    payload = {"type": kind, **fields, "timestamp": int(time.time() * 1000)}
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n".encode()


async def stream_agui_events(
    provider: AIProvider,
    *,
    thread_id: str,
    run_id: str,
    messages: Sequence[ChatMessage],
    model: str | None = None,
) -> AsyncGenerator[bytes]:
    """Stream AG-UI protocol SSE frames backed by an ``AIProvider``."""
    run = {"threadId": thread_id, "runId": run_id or f"run-{uuid4().hex}"}
    message_id = f"msg-{uuid4().hex}"
    started_text = False

    yield _event("RUN_STARTED", **run)
    try:
        async for delta in provider.chat_stream(
            messages, model=model, thread_id=thread_id
        ):
            if not started_text:
                started_text = True
                yield _event(
                    "TEXT_MESSAGE_START", messageId=message_id, role="assistant"
                )
            yield _event("TEXT_MESSAGE_CONTENT", messageId=message_id, delta=delta)
        if started_text:
            yield _event("TEXT_MESSAGE_END", messageId=message_id)
        finish = {"tanstack": {"finishReason": "stop"}}
        yield _event("RUN_FINISHED", **run, metadata=finish)
    except Exception as exc:
        logger.exception(
            "AI chat stream failed",
            exc_info=exc,
            thread_id=thread_id,
            run_id=run["runId"],
        )
        yield _event(
            "RUN_ERROR",
            message="The AI provider could not complete the request",
            metadata={"tanstack": run},
        )
