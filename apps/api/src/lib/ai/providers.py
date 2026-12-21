"""HTTP-backed AI provider implementations for Gemini and OpenAI.

Uses ``httpx`` directly so the API has no conflicting optional SDK runtime
dependencies and wraps every inference call with the OTel GenAI
``genai_span`` context manager.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Sequence
from typing import Any, Final

import httpx

from src.lib.ai.base import AIProvider, AIProviderError, ChatMessage
from src.lib.ai.telemetry import GenAIOperation, genai_span, provider_name

DEFAULT_AI_MODELS: Final[dict[str, str]] = {
    "gemini": "gemini-2.5-flash",
    "openai": "gpt-4.1-mini",
}

_GEMINI_API_BASE: Final = "https://generativelanguage.googleapis.com/v1beta"
_OPENAI_API_BASE: Final = "https://api.openai.com/v1"
_DEFAULT_TIMEOUT_SECONDS: Final = 60.0


def _parse_sse_data_line(line: str) -> str | None:
    """Extract the JSON payload from a single SSE ``data:`` line."""
    if not line.startswith("data:"):
        return None
    data = line[5:].strip()
    if not data or data == "[DONE]":
        return None
    return data


def _extract_gemini_text(payload: dict[str, Any]) -> str:
    """Extract concatenated text parts from a Gemini SSE chunk."""
    candidates = payload.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        return ""
    first = candidates[0]
    if not isinstance(first, dict):
        return ""
    content = first.get("content")
    if not isinstance(content, dict):
        return ""
    parts = content.get("parts")
    if not isinstance(parts, list):
        return ""
    return "".join(
        part["text"]
        for part in parts
        if isinstance(part, dict) and isinstance(part.get("text"), str)
    )


def _extract_openai_text(payload: dict[str, Any]) -> str:
    """Extract streamed delta text from an OpenAI chat-completions SSE chunk."""
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        return ""
    first = choices[0]
    if not isinstance(first, dict):
        return ""
    delta = first.get("delta")
    if not isinstance(delta, dict):
        return ""
    content = delta.get("content")
    return content if isinstance(content, str) else ""


def _build_gemini_body(messages: Sequence[ChatMessage]) -> dict[str, Any]:
    """Convert normalized chat messages into a Gemini ``generateContent`` body."""
    system_parts: list[dict[str, str]] = []
    contents: list[dict[str, Any]] = []

    for message in messages:
        if message.role in {"system", "developer"}:
            system_parts.append({"text": message.content})
            continue
        role = "model" if message.role == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": message.content}]})

    body: dict[str, Any] = {"contents": contents}
    if system_parts:
        body["systemInstruction"] = {"parts": system_parts}
    return body


def _build_openai_body(
    model: str, messages: Sequence[ChatMessage]
) -> dict[str, Any]:
    """Convert normalized chat messages into an OpenAI Chat Completions body."""
    return {
        "model": model,
        "stream": True,
        "messages": [
            {"role": message.role, "content": message.content}
            for message in messages
        ],
    }


class GeminiAIProvider(AIProvider[Any]):
    """Streaming Gemini provider using the Gemini Developer REST API."""

    def __init__(
        self,
        api_key: str,
        model: str | None = None,
        *,
        base_url: str = _GEMINI_API_BASE,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._model = model or DEFAULT_AI_MODELS["gemini"]
        self._base_url = base_url.rstrip("/")
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=_DEFAULT_TIMEOUT_SECONDS)

    @property
    def model(self) -> str:
        return self._model

    async def analyze_image(self, image_data: bytes | list[bytes]) -> Any:
        raise NotImplementedError("Image analysis is not implemented yet")

    async def generate_text(self, prompt: str, **kwargs: Any) -> str:
        chunks = [chunk async for chunk in self.generate_stream(prompt, **kwargs)]
        return "".join(chunks)

    async def generate_stream(
        self, prompt: str, **kwargs: Any
    ) -> AsyncIterator[str]:
        async for chunk in self.chat_stream(
            [ChatMessage(role="user", content=prompt)], **kwargs
        ):
            yield chunk

    async def chat_stream(
        self, messages: Sequence[ChatMessage], **kwargs: Any
    ) -> AsyncIterator[str]:
        model = str(kwargs.get("model") or self._model)
        thread_id = kwargs.get("thread_id")
        url = f"{self._base_url}/models/{model}:streamGenerateContent?alt=sse"
        body = _build_gemini_body(messages)

        with genai_span(
            operation=GenAIOperation.CHAT,
            provider=provider_name("gemini"),
            request_model=model,
            conversation_id=str(thread_id) if thread_id else None,
        ):
            async with self._client.stream(
                "POST",
                url,
                headers={"x-goog-api-key": self._api_key},
                json=body,
            ) as response:
                if response.status_code >= 400:
                    error_body = (await response.aread()).decode(
                        "utf-8", errors="replace"
                    )
                    raise AIProviderError(
                        f"Gemini API error ({response.status_code}): {error_body}"
                    )
                async for line in response.aiter_lines():
                    data = _parse_sse_data_line(line)
                    if data is None:
                        continue
                    payload = json.loads(data)
                    if isinstance(payload, dict):
                        text = _extract_gemini_text(payload)
                        if text:
                            yield text

    async def generate_structured(
        self, prompt: str, schema: type[Any], **kwargs: Any
    ) -> Any:
        raise NotImplementedError("Structured output is not implemented yet")

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()


class OpenAIAIProvider(AIProvider[Any]):
    """Streaming OpenAI provider using the Chat Completions REST API."""

    def __init__(
        self,
        api_key: str,
        model: str | None = None,
        *,
        base_url: str = _OPENAI_API_BASE,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._model = model or DEFAULT_AI_MODELS["openai"]
        self._base_url = base_url.rstrip("/")
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=_DEFAULT_TIMEOUT_SECONDS)

    @property
    def model(self) -> str:
        return self._model

    async def analyze_image(self, image_data: bytes | list[bytes]) -> Any:
        raise NotImplementedError("Image analysis is not implemented yet")

    async def generate_text(self, prompt: str, **kwargs: Any) -> str:
        chunks = [chunk async for chunk in self.generate_stream(prompt, **kwargs)]
        return "".join(chunks)

    async def generate_stream(
        self, prompt: str, **kwargs: Any
    ) -> AsyncIterator[str]:
        async for chunk in self.chat_stream(
            [ChatMessage(role="user", content=prompt)], **kwargs
        ):
            yield chunk

    async def chat_stream(
        self, messages: Sequence[ChatMessage], **kwargs: Any
    ) -> AsyncIterator[str]:
        model = str(kwargs.get("model") or self._model)
        thread_id = kwargs.get("thread_id")
        url = f"{self._base_url}/chat/completions"
        body = _build_openai_body(model, messages)

        with genai_span(
            operation=GenAIOperation.CHAT,
            provider=provider_name("openai"),
            request_model=model,
            conversation_id=str(thread_id) if thread_id else None,
        ):
            async with self._client.stream(
                "POST",
                url,
                headers={"Authorization": f"Bearer {self._api_key}"},
                json=body,
            ) as response:
                if response.status_code >= 400:
                    error_body = (await response.aread()).decode(
                        "utf-8", errors="replace"
                    )
                    raise AIProviderError(
                        f"OpenAI API error ({response.status_code}): {error_body}"
                    )
                async for line in response.aiter_lines():
                    data = _parse_sse_data_line(line)
                    if data is None:
                        continue
                    payload = json.loads(data)
                    if isinstance(payload, dict):
                        text = _extract_openai_text(payload)
                        if text:
                            yield text

    async def generate_structured(
        self, prompt: str, schema: type[Any], **kwargs: Any
    ) -> Any:
        raise NotImplementedError("Structured output is not implemented yet")

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()
