"""AG-UI Server-Sent Events protocol models and encoder for TanStack AI.

Implements the wire contract expected by ``@tanstack/ai-react``'s
``fetchServerSentEvents`` connection adapter:
- Request body: AG-UI ``RunAgentInput`` (``threadId``, ``runId``, ``messages``, …)
- Response stream: ``text/event-stream`` emitting ``data: <json>\\n\\n`` frames
  for ``RUN_STARTED``, ``TEXT_MESSAGE_START``, ``TEXT_MESSAGE_CONTENT``,
  ``TEXT_MESSAGE_END``, ``RUN_FINISHED``, and ``RUN_ERROR``.
"""

from __future__ import annotations

import json
import time
from collections.abc import AsyncGenerator, Sequence
from typing import Any
from uuid import uuid4

import msgspec

from src.lib.ai.base import AIProvider, ChatMessage


class AGUITool(msgspec.Struct):
    """Client-declared tool definition forwarded in ``RunAgentInput``."""

    name: str
    description: str = ""
    parameters: dict[str, Any] = msgspec.field(default_factory=dict)


class AGUIMessage(msgspec.Struct):
    """Single message row in AG-UI ``RunAgentInput.messages``."""

    role: str
    id: str = ""
    content: str | list[dict[str, Any]] | None = None
    name: str | None = None


class RunAgentInput(msgspec.Struct, rename="camel"):
    """AG-UI ``RunAgentInput`` request payload sent by ``fetchServerSentEvents``."""

    thread_id: str
    run_id: str = ""
    messages: list[AGUIMessage] = msgspec.field(default_factory=list)
    parent_run_id: str | None = None
    state: Any = None
    tools: list[AGUITool] = msgspec.field(default_factory=list)
    context: list[dict[str, Any]] = msgspec.field(default_factory=list)
    forwarded_props: dict[str, Any] = msgspec.field(default_factory=dict)
    protocol_version: str | None = None


def _timestamp_ms() -> int:
    return int(time.time() * 1000)


def _extract_message_text(
    content: str | list[dict[str, Any]] | None,
) -> str:
    """Flatten string or multimodal AG-UI message content to plain text."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content

    parts: list[str] = []
    for part in content:
        if not isinstance(part, dict) or part.get("type") != "text":
            continue
        text = part.get("text")
        if isinstance(text, str):
            parts.append(text)
            continue
        fallback = part.get("content")
        if isinstance(fallback, str):
            parts.append(fallback)
    return "".join(parts)


def extract_chat_messages(messages: Sequence[AGUIMessage]) -> list[ChatMessage]:
    """Convert AG-UI wire messages into normalized ``ChatMessage`` turns."""
    normalized: list[ChatMessage] = []
    for message in messages:
        if message.role not in {"system", "developer", "user", "assistant"}:
            continue
        text = _extract_message_text(message.content).strip()
        if not text:
            continue
        normalized.append(ChatMessage(role=message.role, content=text))
    return normalized


def format_sse_event(payload: dict[str, Any]) -> bytes:
    """Encode an AG-UI event dict into a single SSE ``data:`` frame."""
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n".encode()


async def stream_agui_events(
    provider: AIProvider[Any],
    *,
    thread_id: str,
    run_id: str,
    messages: Sequence[ChatMessage],
    model: str | None = None,
) -> AsyncGenerator[bytes]:
    """Stream AG-UI protocol SSE frames backed by an ``AIProvider``."""
    effective_run_id = run_id or f"run-{uuid4().hex}"
    message_id = f"msg-{uuid4().hex}"
    started_text = False

    yield format_sse_event(
        {
            "type": "RUN_STARTED",
            "threadId": thread_id,
            "runId": effective_run_id,
            "timestamp": _timestamp_ms(),
        }
    )

    try:
        kwargs: dict[str, Any] = {"thread_id": thread_id}
        if model:
            kwargs["model"] = model

        async for delta in provider.chat_stream(messages, **kwargs):
            if not delta:
                continue
            if not started_text:
                started_text = True
                yield format_sse_event(
                    {
                        "type": "TEXT_MESSAGE_START",
                        "messageId": message_id,
                        "role": "assistant",
                        "timestamp": _timestamp_ms(),
                    }
                )
            yield format_sse_event(
                {
                    "type": "TEXT_MESSAGE_CONTENT",
                    "messageId": message_id,
                    "delta": delta,
                    "timestamp": _timestamp_ms(),
                }
            )

        if started_text:
            yield format_sse_event(
                {
                    "type": "TEXT_MESSAGE_END",
                    "messageId": message_id,
                    "timestamp": _timestamp_ms(),
                }
            )

        yield format_sse_event(
            {
                "type": "RUN_FINISHED",
                "threadId": thread_id,
                "runId": effective_run_id,
                "timestamp": _timestamp_ms(),
                "metadata": {"tanstack": {"finishReason": "stop"}},
            }
        )
    except Exception as exc:
        yield format_sse_event(
            {
                "type": "RUN_ERROR",
                "message": str(exc),
                "timestamp": _timestamp_ms(),
                "metadata": {
                    "tanstack": {
                        "threadId": thread_id,
                        "runId": effective_run_id,
                    }
                },
            }
        )
