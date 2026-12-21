"""AI provider abstraction, AG-UI streaming helpers, and OTel GenAI telemetry."""

from src.lib.ai.agui import (
    AGUIMessage,
    AGUITool,
    RunAgentInput,
    extract_chat_messages,
    format_sse_event,
    stream_agui_events,
)
from src.lib.ai.base import (
    AIProvider,
    AIProviderConfigurationError,
    AIProviderError,
    ChatMessage,
)
from src.lib.ai.factory import aclose_ai_provider, get_ai_provider
from src.lib.ai.providers import (
    DEFAULT_AI_MODELS,
    GeminiAIProvider,
    OpenAIAIProvider,
)
from src.lib.ai.telemetry import (
    GenAIAttr,
    GenAIOperation,
    GenAIProvider,
    GenAISpanHandle,
    genai_span,
    init_genai_metrics,
    instrument_genai_sdks,
    provider_name,
)

__all__ = [
    "DEFAULT_AI_MODELS",
    "AGUIMessage",
    "AGUITool",
    "AIProvider",
    "AIProviderConfigurationError",
    "AIProviderError",
    "ChatMessage",
    "GeminiAIProvider",
    "GenAIAttr",
    "GenAIOperation",
    "GenAIProvider",
    "GenAISpanHandle",
    "OpenAIAIProvider",
    "RunAgentInput",
    "aclose_ai_provider",
    "extract_chat_messages",
    "format_sse_event",
    "genai_span",
    "get_ai_provider",
    "init_genai_metrics",
    "instrument_genai_sdks",
    "provider_name",
    "stream_agui_events",
]
