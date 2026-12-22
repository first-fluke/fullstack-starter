"""Rate limits count per client address, and clients cannot choose that address.

Each case runs the app behind uvicorn's proxy middleware with the value that a
stack in ``apps/infra`` passes as ``FORWARDED_ALLOW_IPS``.
"""

import runpy
from typing import Any, NamedTuple, cast

import httpx
import pytest
from litestar.stores.redis import RedisStore
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from src.lib.config import settings
from src.main import app

LIMIT = 5


class Proxy(NamedTuple):
    allow_ips: str
    peer: str
    # What the platform sends after the values that the client supplied.
    appended: str = "{client}"


CLOUD_RUN = "169.254.0.0/16,198.51.100.5"
APPENDING_PROXIES = {
    "gcp-run-app": Proxy(CLOUD_RUN, "169.254.169.126"),
    "gcp-load-balancer": Proxy(CLOUD_RUN, "169.254.169.126", "{client},198.51.100.5"),
    "aws": Proxy("10.0.0.0/24,10.0.1.0/24", "10.0.1.7"),
    "az": Proxy("100.100.0.0/16", "100.100.0.40"),
    "az-two-hops": Proxy("100.100.0.0/16", "100.100.0.40", "{client}, 100.100.0.137"),
    "oci": Proxy("10.0.0.0/24", "10.0.0.7"),
}
OVERWRITING_PROXIES = {
    "freemium": Proxy("127.0.0.1", "127.0.0.1"),
    "vm": Proxy("172.16.0.0/12", "172.18.0.1"),
}


async def _login(allow_ips: str, peer: str, forwarded_for: str) -> int:
    # uvicorn and Litestar each declare their own ASGI types.
    behind_proxy = ProxyHeadersMiddleware(cast(Any, app), trusted_hosts=allow_ips)
    transport = httpx.ASGITransport(app=cast(Any, behind_proxy), client=(peer, 1234))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/auth/login",
            json={"email": "not-an-address", "password": "wrong"},
            headers={"X-Forwarded-For": forwarded_for},
        )
    return response.status_code


@pytest.mark.parametrize(
    "proxy", APPENDING_PROXIES.values(), ids=APPENDING_PROXIES.keys()
)
async def test_forged_header_does_not_escape_the_limit(proxy: Proxy) -> None:
    def forwarded(attempt: int, client: str) -> str:
        return f"192.0.2.{attempt}, {proxy.appended.format(client=client)}"

    for attempt in range(LIMIT):
        header = forwarded(attempt, "203.0.113.7")
        assert await _login(proxy.allow_ips, proxy.peer, header) == 400

    blocked = await _login(proxy.allow_ips, proxy.peer, forwarded(99, "203.0.113.7"))
    assert blocked == 429
    other = await _login(proxy.allow_ips, proxy.peer, forwarded(99, "203.0.113.8"))
    assert other == 400


@pytest.mark.parametrize(
    "proxy", OVERWRITING_PROXIES.values(), ids=OVERWRITING_PROXIES.keys()
)
async def test_clients_behind_an_overwriting_proxy_have_their_own_limit(
    proxy: Proxy,
) -> None:
    for _ in range(LIMIT):
        assert await _login(proxy.allow_ips, proxy.peer, "203.0.113.7") == 400

    assert await _login(proxy.allow_ips, proxy.peer, "203.0.113.7") == 429
    assert await _login(proxy.allow_ips, proxy.peer, "203.0.113.8") == 400


async def test_header_from_an_unknown_peer_is_ignored() -> None:
    """A caller that reaches the API directly cannot name another address."""
    for attempt in range(LIMIT):
        assert await _login("10.0.0.0/24", "203.0.113.7", f"192.0.2.{attempt}") == 400
    assert await _login("10.0.0.0/24", "203.0.113.7", "192.0.2.99") == 429


def test_limits_use_redis_when_it_is_configured(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, "REDIS_URL", "redis://localhost:6379")
    configured = runpy.run_module("src.main")["app"]
    assert isinstance(configured.stores.get("rate_limit"), RedisStore)
