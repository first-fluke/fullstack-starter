"""Client-IP resolution for rate limiting must resist header spoofing."""

from typing import Any, cast

import pytest
from litestar import Request
from litestar.types import HTTPScope

from src.lib.config import settings
from src.lib.rate_limit import default_key_func, resolve_client_ip


def _request(
    *,
    client_host: str | None,
    headers: dict[str, str],
    path: str = "/api/auth/register",
) -> Request[Any, Any, Any]:
    scope: dict[str, Any] = {
        "type": "http",
        "method": "POST",
        "path": path,
        "headers": [
            (name.lower().encode(), value.encode()) for name, value in headers.items()
        ],
        "query_string": b"",
    }
    if client_host is not None:
        scope["client"] = (client_host, 12345)
    return Request(cast(HTTPScope, scope))


@pytest.fixture(autouse=True)
def _trusted_proxies(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "TRUSTED_PROXY_IPS", ["10.0.0.0/8"])


def test_untrusted_direct_peer_ignores_forwarded_for() -> None:
    request = _request(
        client_host="203.0.113.9",
        headers={"X-Forwarded-For": "198.51.100.1"},
    )
    assert resolve_client_ip(request) == "203.0.113.9"


def test_trusted_peer_uses_rightmost_untrusted_hop_not_leftmost() -> None:
    request = _request(
        client_host="10.0.0.2",
        headers={"X-Forwarded-For": "198.51.100.1, 203.0.113.7, 10.0.0.9"},
    )
    assert resolve_client_ip(request) == "203.0.113.7"


def test_trusted_peer_single_hop() -> None:
    request = _request(
        client_host="10.0.0.2",
        headers={"X-Forwarded-For": "198.51.100.1"},
    )
    assert resolve_client_ip(request) == "198.51.100.1"


def test_trusted_peer_no_header_falls_back_to_peer() -> None:
    request = _request(client_host="10.0.0.2", headers={})
    assert resolve_client_ip(request) == "10.0.0.2"


def test_all_trusted_hops_fall_back_to_leftmost() -> None:
    request = _request(
        client_host="10.0.0.2",
        headers={"X-Forwarded-For": "10.0.0.3, 10.0.0.4"},
    )
    assert resolve_client_ip(request) == "10.0.0.3"


def test_no_client_uses_unknown() -> None:
    request = _request(client_host=None, headers={"X-Forwarded-For": "198.51.100.1"})
    assert request.client is None
    assert resolve_client_ip(request) == "unknown"


def test_default_key_uses_resolved_ip_and_path() -> None:
    request = _request(
        client_host="10.0.0.2",
        headers={"X-Forwarded-For": "198.51.100.1, 203.0.113.7"},
        path="/api/auth/login",
    )
    assert default_key_func(request) == "203.0.113.7:/api/auth/login"


def test_spoofed_leftmost_does_not_change_key() -> None:
    base = _request(
        client_host="10.0.0.2",
        headers={"X-Forwarded-For": "203.0.113.7"},
    )
    spoofed = _request(
        client_host="10.0.0.2",
        headers={"X-Forwarded-For": "1.2.3.4, 203.0.113.7"},
    )
    assert default_key_func(base) == default_key_func(spoofed)
