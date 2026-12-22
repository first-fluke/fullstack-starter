from abc import ABC, abstractmethod
from collections.abc import AsyncIterator, Sequence
from typing import Any

import msgspec


class ChatMessage(msgspec.Struct, frozen=True):
    """Normalized conversation turn passed to an ``AIProvider``."""

    role: str
    content: str


class AIProviderConfigurationError(RuntimeError):
    """Raised when the configured AI provider cannot be initialized."""


class AIProviderError(RuntimeError):
    """Raised when an upstream AI provider request fails."""


class AIProvider[T](ABC):
    @property
    @abstractmethod
    def model(self) -> str:
        """Model used when a request does not name one."""

    @abstractmethod
    async def analyze_image(self, image_data: bytes | list[bytes]) -> T:
        pass

    @abstractmethod
    async def generate_text(self, prompt: str, **kwargs: Any) -> str:
        """Generate text from prompt.

        Args:
            prompt: Input prompt.
            **kwargs: Additional provider-specific options.

        Returns:
            Generated text.
        """
        pass

    @abstractmethod
    def generate_stream(self, prompt: str, **kwargs: Any) -> AsyncIterator[str]:
        """Generate text with streaming.

        Args:
            prompt: Input prompt.
            **kwargs: Additional provider-specific options.

        Yields:
            Text chunks as they are generated.
        """
        pass

    async def chat_stream(
        self, messages: Sequence[ChatMessage], **kwargs: Any
    ) -> AsyncIterator[str]:
        """Stream a chat completion from normalized conversation messages.

        Subclasses override this to send native multi-turn payloads. The
        default implementation flattens messages into a prompt and delegates
        to ``generate_stream``.
        """
        prompt = "\n".join(f"{message.role}: {message.content}" for message in messages)
        async for chunk in self.generate_stream(prompt, **kwargs):
            yield chunk

    @abstractmethod
    async def generate_structured(
        self, prompt: str, schema: type[T], **kwargs: Any
    ) -> T:
        """Generate structured output matching a Pydantic schema.

        Args:
            prompt: Input prompt.
            schema: Pydantic model class for response validation.
            **kwargs: Additional provider-specific options.

        Returns:
            Parsed response matching the schema.
        """
        pass

    async def aclose(self) -> None:
        """Release underlying resources. Default no-op; override if needed."""
        return
