"""Shared short-lived state: Redis when REDIS_URL is set, process memory otherwise."""

import asyncio
from functools import lru_cache
from typing import Any

import msgspec
import redis.asyncio as redis
from litestar.stores.memory import MemoryStore
from structlog.stdlib import get_logger

from src.lib.config import settings

logger = get_logger(__name__)


class _MemoryState:
    """Single-process fallback. The lock makes ``claim`` and ``take`` atomic."""

    def __init__(self) -> None:
        self._store = MemoryStore()
        self._lock = asyncio.Lock()

    async def get(self, key: str) -> bytes | str | None:
        return await self._store.get(key)

    async def put(self, key: str, value: bytes, ttl: int) -> None:
        await self._store.set(key, value, expires_in=ttl)

    async def claim(self, key: str, ttl: int) -> bool:
        async with self._lock:
            if await self.get(key) is not None:
                return False
            await self.put(key, b"1", ttl)
            return True

    async def take(self, key: str) -> bytes | str | None:
        async with self._lock:
            value = await self.get(key)
            await self._store.delete(key)
            return value


class _RedisState:
    def __init__(self, url: str) -> None:
        self._redis = redis.from_url(url)

    async def get(self, key: str) -> bytes | str | None:
        return await self._redis.get(key)

    async def put(self, key: str, value: bytes, ttl: int) -> None:
        await self._redis.setex(key, ttl, value)

    async def claim(self, key: str, ttl: int) -> bool:
        return await self._redis.set(key, b"1", nx=True, ex=ttl) is not None

    async def take(self, key: str) -> bytes | str | None:
        return await self._redis.getdel(key)


@lru_cache
def get_state() -> _MemoryState | _RedisState:
    """Return the process-wide state backend."""
    if settings.REDIS_URL:
        return _RedisState(settings.REDIS_URL)
    logger.warning(
        "REDIS_URL is not set: revoked tokens and rate limits are not shared "
        "across replicas"
    )
    return _MemoryState()


async def revoke(jti: str, ttl: int) -> None:
    """Revoke a token by its JTI for its remaining lifetime."""
    if ttl > 0:
        await get_state().put(f"revoked:{jti}", b"1", ttl)


async def is_revoked(jti: str) -> bool:
    """Check whether a token has been revoked."""
    return await get_state().get(f"revoked:{jti}") is not None


async def revoke_if_not_revoked(jti: str, ttl: int) -> bool:
    """Atomically claim a live token. The first caller wins."""
    return await get_state().claim(f"revoked:{jti}", ttl)


async def put_once(namespace: str, key: str, value: dict[str, Any], ttl: int) -> None:
    """Store a value that ``take_once`` hands out a single time."""
    await get_state().put(f"auth:{namespace}:{key}", msgspec.json.encode(value), ttl)


async def take_once(namespace: str, key: str) -> dict[str, Any] | None:
    """Return and delete a stored value."""
    raw = await get_state().take(f"auth:{namespace}:{key}")
    return msgspec.json.decode(raw, type=dict[str, Any]) if raw else None
