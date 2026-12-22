"""Streaming chat over the Gemini and OpenAI REST APIs.

Uses ``httpx`` directly so the API has no conflicting optional SDK runtime
dependencies and wraps every inference call with the OTel GenAI
``genai_span`` context manager.
"""

import json
from collections.abc import AsyncGenerator, Sequence
from functools import lru_cache
from typing import Any

import httpx
import msgspec

from src.lib.ai.telemetry import GenAIOperation, genai_span, provider_name
from src.lib.config import settings


class ChatMessage(msgspec.Struct, frozen=True):
    """Normalized conversation turn passed to an ``AIProvider``."""

    role: str
    content: str


class AIProviderConfigurationError(RuntimeError):
    """Raised when the configured AI provider cannot be initialized."""


class AIProviderError(RuntimeError):
    """Raised when an upstream AI provider request fails."""


class AIProvider:
    """Streams chat replies from one provider's HTTP API.

    Subclasses describe the provider's request and how to read its chunks.
    """

    name: str
    label: str
    default_model: str

    def __init__(
        self,
        api_key: str,
        model: str | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.model = model or self.default_model
        self._api_key = api_key
        self._client = client or httpx.AsyncClient(timeout=60.0)

    def _request(self, model: str, messages: Sequence[ChatMessage]) -> dict[str, Any]:
        """Return the ``httpx`` arguments for a streaming chat request."""
        raise NotImplementedError

    def _text(self, chunk: dict[str, Any]) -> str:
        """Return the reply text carried by one streamed chunk."""
        raise NotImplementedError

    async def chat_stream(
        self,
        messages: Sequence[ChatMessage],
        *,
        model: str | None = None,
        thread_id: str | None = None,
    ) -> AsyncGenerator[str]:
        """Yield the reply text as the provider generates it."""
        model = model or self.model
        with genai_span(
            operation=GenAIOperation.CHAT,
            provider=provider_name(self.name),
            request_model=model,
            conversation_id=thread_id,
        ):
            async with self._client.stream(
                "POST", **self._request(model, messages)
            ) as response:
                if response.is_error:
                    error = (await response.aread()).decode(errors="replace")
                    raise AIProviderError(
                        f"{self.label} API error ({response.status_code}): {error}"
                    )
                async for line in response.aiter_lines():
                    data = line[5:].strip()
                    if not line.startswith("data:") or data in {"", "[DONE]"}:
                        continue
                    if text := self._text(json.loads(data)):
                        yield text

    async def aclose(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()


class GeminiAIProvider(AIProvider):
    """Gemini Developer API."""

    name = "gemini"
    label = "Gemini"
    default_model = "gemini-2.5-flash"

    def _request(self, model: str, messages: Sequence[ChatMessage]) -> dict[str, Any]:
        system: list[dict[str, str]] = []
        contents: list[dict[str, Any]] = []
        for message in messages:
            part = {"text": message.content}
            if message.role in {"system", "developer"}:
                system.append(part)
            else:
                role = "model" if message.role == "assistant" else "user"
                contents.append({"role": role, "parts": [part]})
        body: dict[str, Any] = {"contents": contents}
        if system:
            body["systemInstruction"] = {"parts": system}
        return {
            "url": f"https://generativelanguage.googleapis.com/v1beta/models/{model}:streamGenerateContent?alt=sse",
            "headers": {"x-goog-api-key": self._api_key},
            "json": body,
        }

    def _text(self, chunk: dict[str, Any]) -> str:
        candidate = next(iter(chunk.get("candidates") or []), {})
        parts = (candidate.get("content") or {}).get("parts") or []
        return "".join(part.get("text") or "" for part in parts)


class OpenAIAIProvider(AIProvider):
    """OpenAI Chat Completions API."""

    name = "openai"
    label = "OpenAI"
    default_model = "gpt-4.1-mini"

    def _request(self, model: str, messages: Sequence[ChatMessage]) -> dict[str, Any]:
        turns = [{"role": m.role, "content": m.content} for m in messages]
        return {
            "url": "https://api.openai.com/v1/chat/completions",
            "headers": {"Authorization": f"Bearer {self._api_key}"},
            "json": {"model": model, "stream": True, "messages": turns},
        }

    def _text(self, chunk: dict[str, Any]) -> str:
        choice = next(iter(chunk.get("choices") or []), {})
        return (choice.get("delta") or {}).get("content") or ""


@lru_cache
def get_ai_provider() -> AIProvider:
    """Return the configured provider, shared so its connections are reused."""
    provider, key_name = {
        "gemini": (GeminiAIProvider, "GEMINI_API_KEY"),
        "openai": (OpenAIAIProvider, "OPENAI_API_KEY"),
    }[settings.AI_PROVIDER]
    api_key = getattr(settings, key_name)
    if not api_key:
        raise AIProviderConfigurationError(f"{key_name} is not configured")
    return provider(api_key, settings.AI_MODEL)


async def aclose_ai_provider() -> None:
    """Close the cached AI provider (if created) and reset the cache."""
    if get_ai_provider.cache_info().currsize:
        await get_ai_provider().aclose()
        get_ai_provider.cache_clear()
