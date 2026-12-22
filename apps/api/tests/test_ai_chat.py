"""Tests for AI providers, factory, AG-UI SSE encoder, and /api/ai/chat."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Sequence
from typing import Any
from unittest.mock import Mock

import httpx
import pytest
from litestar.testing import TestClient

import src.ai.router as ai_router_module
import src.lib.ai.agui as agui_module
from src.lib.ai import (
    DEFAULT_AI_MODELS,
    AGUIMessage,
    AIProvider,
    AIProviderConfigurationError,
    AIProviderError,
    ChatMessage,
    GeminiAIProvider,
    OpenAIAIProvider,
    extract_chat_messages,
    get_ai_provider,
)
from src.lib.auth import create_token
from src.lib.config import settings


class _FakeAIProvider(AIProvider[Any]):
    """In-memory AIProvider stub for deterministic route tests."""

    def __init__(
        self,
        chunks: list[str] | None = None,
        *,
        error: Exception | None = None,
    ) -> None:
        self._chunks = chunks or []
        self._error = error
        self.received_messages: list[ChatMessage] = []
        self.received_kwargs: dict[str, Any] = {}

    @property
    def model(self) -> str:
        return "gemini-2.5-flash"

    async def analyze_image(self, image_data: bytes | list[bytes]) -> Any:
        raise NotImplementedError

    async def generate_text(self, prompt: str, **kwargs: Any) -> str:
        return "".join(self._chunks)

    async def generate_stream(self, prompt: str, **kwargs: Any) -> AsyncIterator[str]:
        for chunk in self._chunks:
            yield chunk

    async def chat_stream(
        self, messages: Sequence[ChatMessage], **kwargs: Any
    ) -> AsyncIterator[str]:
        self.received_messages = list(messages)
        self.received_kwargs = dict(kwargs)
        for chunk in self._chunks:
            yield chunk
        if self._error is not None:
            raise self._error

    async def generate_structured(
        self, prompt: str, schema: type[Any], **kwargs: Any
    ) -> Any:
        raise NotImplementedError


def _parse_sse_events(body: str) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for line in body.splitlines():
        if line.startswith("data: "):
            events.append(json.loads(line[6:]))
    return events


def _auth_headers() -> dict[str, str]:
    access = create_token("user-test-1", "access")
    return {"Authorization": f"Bearer {access}"}


def _chat_payload(
    *,
    thread_id: str = "thread-1",
    run_id: str = "run-1",
    messages: list[dict[str, Any]] | None = None,
    forwarded_props: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "threadId": thread_id,
        "runId": run_id,
        "state": {},
        "messages": messages
        if messages is not None
        else [{"id": "msg-1", "role": "user", "content": "Hello"}],
        "tools": [],
        "context": [],
        "forwardedProps": forwarded_props or {},
    }


def test_extract_chat_messages_supports_string_and_parts() -> None:
    messages = [
        AGUIMessage(role="system", content="You are helpful."),
        AGUIMessage(
            role="user",
            content=[
                {"type": "text", "text": "Hello "},
                {"type": "image", "url": "https://example.com/a.png"},
                {"type": "text", "content": "world"},
            ],
        ),
        AGUIMessage(role="tool", content="ignored"),
        AGUIMessage(role="assistant", content="   "),
    ]

    extracted = extract_chat_messages(messages)

    assert extracted == [
        ChatMessage(role="system", content="You are helpful."),
        ChatMessage(role="user", content="Hello world"),
    ]


def test_factory_resolves_gemini_and_openai_providers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    get_ai_provider.cache_clear()
    monkeypatch.setattr(settings, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "AI_MODEL", None)
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "test-gemini-credential")

    gemini = get_ai_provider()
    assert isinstance(gemini, GeminiAIProvider)
    assert gemini.model == DEFAULT_AI_MODELS["gemini"]

    get_ai_provider.cache_clear()
    monkeypatch.setattr(settings, "AI_PROVIDER", "openai")
    monkeypatch.setattr(settings, "AI_MODEL", "gpt-5-mini")
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "test-openai-credential")

    openai = get_ai_provider()
    assert isinstance(openai, OpenAIAIProvider)
    assert openai.model == "gpt-5-mini"
    get_ai_provider.cache_clear()


def test_factory_raises_when_api_key_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    get_ai_provider.cache_clear()
    monkeypatch.setattr(settings, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", None)

    with pytest.raises(AIProviderConfigurationError, match="GEMINI_API_KEY"):
        get_ai_provider()

    get_ai_provider.cache_clear()
    monkeypatch.setattr(settings, "AI_PROVIDER", "openai")
    monkeypatch.setattr(settings, "OPENAI_API_KEY", None)

    with pytest.raises(AIProviderConfigurationError, match="OPENAI_API_KEY"):
        get_ai_provider()
    get_ai_provider.cache_clear()


async def test_gemini_provider_streams_sse_deltas() -> None:
    captured: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["api_key"] = request.headers.get("x-goog-api-key")
        captured["body"] = json.loads(request.content.decode("utf-8"))
        sse = (
            'data: {"candidates":[{"content":{"parts":[{"text":"Hello "}]}}]}\n\n'
            'data: {"candidates":[{"content":{"parts":[{"text":"Gemini"}]}}]}\n\n'
        )
        return httpx.Response(200, text=sse)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        provider = GeminiAIProvider(
            api_key="test-gemini-credential",
            model="gemini-2.5-flash",
            client=client,
        )
        chunks = [
            chunk
            async for chunk in provider.chat_stream(
                [
                    ChatMessage(role="system", content="Be brief."),
                    ChatMessage(role="user", content="Hi"),
                ],
                thread_id="thread-g1",
            )
        ]

    assert chunks == ["Hello ", "Gemini"]
    assert captured["api_key"] == "test-gemini-credential"
    assert captured["url"].endswith(
        "/models/gemini-2.5-flash:streamGenerateContent?alt=sse"
    )
    assert captured["body"]["systemInstruction"] == {"parts": [{"text": "Be brief."}]}
    assert captured["body"]["contents"] == [{"role": "user", "parts": [{"text": "Hi"}]}]


async def test_openai_provider_streams_sse_deltas() -> None:
    captured: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["auth"] = request.headers.get("authorization")
        captured["body"] = json.loads(request.content.decode("utf-8"))
        sse = (
            'data: {"choices":[{"delta":{"content":"Hello "}}]}\n\n'
            'data: {"choices":[{"delta":{"content":"OpenAI"}}]}\n\n'
            "data: [DONE]\n\n"
        )
        return httpx.Response(200, text=sse)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        provider = OpenAIAIProvider(
            api_key="test-openai-credential",
            model="gpt-4.1-mini",
            client=client,
        )
        chunks = [
            chunk
            async for chunk in provider.chat_stream(
                [ChatMessage(role="user", content="Hi")],
                thread_id="thread-o1",
            )
        ]

    assert chunks == ["Hello ", "OpenAI"]
    assert captured["auth"] == "Bearer test-openai-credential"
    assert captured["url"].endswith("/chat/completions")
    assert captured["body"]["stream"] is True
    assert captured["body"]["model"] == "gpt-4.1-mini"


async def test_provider_raises_on_upstream_http_error() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, text="rate limited")

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        provider = OpenAIAIProvider(api_key="test-openai-credential", client=client)
        with pytest.raises(AIProviderError, match="429"):
            _ = [
                chunk
                async for chunk in provider.chat_stream([
                    ChatMessage(role="user", content="Hi")
                ])
            ]


def test_ai_chat_requires_authentication(client: TestClient) -> None:
    response = client.post("/api/ai/chat", json=_chat_payload())

    assert response.status_code == 401


def test_ai_chat_rejects_empty_thread_id_and_empty_messages(
    client: TestClient,
) -> None:
    empty_thread = client.post(
        "/api/ai/chat",
        headers=_auth_headers(),
        json=_chat_payload(thread_id="   "),
    )
    assert empty_thread.status_code == 400

    empty_messages = client.post(
        "/api/ai/chat",
        headers=_auth_headers(),
        json=_chat_payload(messages=[]),
    )
    assert empty_messages.status_code == 400


def test_ai_chat_returns_503_when_provider_not_configured(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def _unconfigured() -> AIProvider[Any]:
        raise AIProviderConfigurationError("GEMINI_API_KEY is not configured")

    monkeypatch.setattr(ai_router_module, "get_ai_provider", _unconfigured)

    response = client.post(
        "/api/ai/chat",
        headers=_auth_headers(),
        json=_chat_payload(),
    )

    assert response.status_code == 503
    assert "GEMINI_API_KEY" in response.json()["detail"]


def test_ai_chat_streams_agui_sse_events(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake = _FakeAIProvider(["Hello ", "from Litestar"])
    monkeypatch.setattr(ai_router_module, "get_ai_provider", lambda: fake)
    monkeypatch.setattr(settings, "AI_ALLOWED_MODELS", ["gemini-2.5-pro"])

    response = client.post(
        "/api/ai/chat",
        headers=_auth_headers(),
        json=_chat_payload(
            thread_id="thread-42",
            run_id="run-99",
            forwarded_props={"model": "gemini-2.5-pro"},
        ),
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    events = _parse_sse_events(response.text)
    assert [event["type"] for event in events] == [
        "RUN_STARTED",
        "TEXT_MESSAGE_START",
        "TEXT_MESSAGE_CONTENT",
        "TEXT_MESSAGE_CONTENT",
        "TEXT_MESSAGE_END",
        "RUN_FINISHED",
    ]
    assert events[0]["threadId"] == "thread-42"
    assert events[0]["runId"] == "run-99"
    assert events[1]["role"] == "assistant"
    assert events[2]["delta"] == "Hello "
    assert events[3]["delta"] == "from Litestar"
    assert events[5]["metadata"]["tanstack"]["finishReason"] == "stop"
    assert fake.received_messages == [ChatMessage(role="user", content="Hello")]
    assert fake.received_kwargs == {
        "thread_id": "thread-42",
        "model": "gemini-2.5-pro",
    }


@pytest.mark.parametrize("forwarded_props", [{}, {"model": "gemini-2.5-flash"}])
def test_ai_chat_uses_the_configured_model_by_default(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    forwarded_props: dict[str, Any],
) -> None:
    fake = _FakeAIProvider(["Hi"])
    monkeypatch.setattr(ai_router_module, "get_ai_provider", lambda: fake)

    response = client.post(
        "/api/ai/chat",
        headers=_auth_headers(),
        json=_chat_payload(forwarded_props=forwarded_props),
    )

    assert response.status_code == 200
    assert fake.received_kwargs["model"] == "gemini-2.5-flash"


def test_ai_chat_rejects_a_model_outside_the_allowed_set(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake = _FakeAIProvider(["Hi"])
    monkeypatch.setattr(ai_router_module, "get_ai_provider", lambda: fake)
    monkeypatch.setattr(settings, "AI_ALLOWED_MODELS", ["gemini-2.5-pro"])

    response = client.post(
        "/api/ai/chat",
        headers=_auth_headers(),
        json=_chat_payload(forwarded_props={"model": "gemini-ultra"}),
    )

    assert response.status_code == 400
    assert fake.received_messages == []


def test_ai_chat_logs_the_provider_error_and_hides_it_from_the_client(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    error = AIProviderError("Gemini API error (400): key test-secret rejected")
    fake = _FakeAIProvider(error=error)
    logger = Mock()
    monkeypatch.setattr(ai_router_module, "get_ai_provider", lambda: fake)
    monkeypatch.setattr(agui_module, "logger", logger)

    response = client.post(
        "/api/ai/chat",
        headers=_auth_headers(),
        json=_chat_payload(thread_id="thread-err", run_id="run-err"),
    )

    assert response.status_code == 200
    events = _parse_sse_events(response.text)
    assert [event["type"] for event in events] == ["RUN_STARTED", "RUN_ERROR"]
    assert events[1]["message"] == "The AI provider could not complete the request"
    assert "test-secret" not in response.text
    logger.exception.assert_called_once()
    assert logger.exception.call_args.kwargs["exc_info"] is error
