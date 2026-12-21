"""AI provider factory.

Resolves the concrete ``AIProvider`` from application settings and caches it
as a singleton so the underlying ``httpx.AsyncClient`` connection pool is
reused across streaming requests.
"""

from functools import lru_cache
from typing import Any

from src.lib.ai.base import AIProvider, AIProviderConfigurationError
from src.lib.ai.providers import GeminiAIProvider, OpenAIAIProvider
from src.lib.config import settings


@lru_cache
def get_ai_provider() -> AIProvider[Any]:
    """Return the configured AI provider singleton.

    Raises:
        AIProviderConfigurationError: When required provider credentials are
            missing or ``AI_PROVIDER`` is unsupported.
    """
    provider = settings.AI_PROVIDER

    if provider == "gemini":
        if not settings.GEMINI_API_KEY:
            raise AIProviderConfigurationError("GEMINI_API_KEY is not configured")
        return GeminiAIProvider(
            api_key=settings.GEMINI_API_KEY,
            model=settings.AI_MODEL,
        )

    if provider == "openai":
        if not settings.OPENAI_API_KEY:
            raise AIProviderConfigurationError("OPENAI_API_KEY is not configured")
        return OpenAIAIProvider(
            api_key=settings.OPENAI_API_KEY,
            model=settings.AI_MODEL,
        )

    raise AIProviderConfigurationError(f"Unsupported AI provider: {provider!r}")


async def aclose_ai_provider() -> None:
    """Close the cached AI provider (if created) and reset the cache."""
    if get_ai_provider.cache_info().currsize == 0:
        return
    provider = get_ai_provider()
    await provider.aclose()
    get_ai_provider.cache_clear()
