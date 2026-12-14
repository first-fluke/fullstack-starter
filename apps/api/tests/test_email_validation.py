"""Sign-up email validation: syntax, deliverability, disposable/reserved.

Deliverability outcomes are exercised through a fake DNS resolver handed
to ``validate_email`` (``dns_resolver=``), so the library's own
classification — NXDOMAIN, null MX, no MX/A/AAAA, timeout-as-unknown,
catch-all error — is what gets tested, not a stub of ``validate_email``.
"""

from collections.abc import Callable
from typing import Any

import dns.exception
import dns.resolver
import pytest
from litestar.exceptions import HTTPException
from litestar.testing import TestClient

import src.lib.email_validation as email_validation_module
import src.lib.rate_limit as rate_limit_module
from src.lib.config import settings
from src.lib.email_validation import validate_login_email, validate_signup_email


def _reset_rate_limiter() -> None:
    rate_limit_module._rate_limiter_registry.clear()


class _FakeRdata:
    def __init__(self, **kwargs: object) -> None:
        self.__dict__.update(kwargs)


class _FakeResolver:
    """Stand-in resolvable object: ``resolve(qname, rdtype)`` per handler."""

    def __init__(
        self,
        handler: Callable[[str, str], list[_FakeRdata]],
    ) -> None:
        self._handler = handler
        self.calls: list[tuple[str, str]] = []

    def resolve(self, qname: str, rdtype: str = "A", **_kwargs: object) -> object:
        self.calls.append((qname, rdtype))
        return self._handler(qname, rdtype)


def _mx_ok(domain: str, rdtype: str) -> list[_FakeRdata]:
    if rdtype == "MX":
        return [_FakeRdata(preference=10, exchange=f"mail.{domain}.")]
    raise dns.resolver.NoAnswer


def _nxdomain(_domain: str, _rdtype: str) -> list[_FakeRdata]:
    raise dns.resolver.NXDOMAIN


def _no_mx_no_a(_domain: str, _rdtype: str) -> list[_FakeRdata]:
    raise dns.resolver.NoAnswer


def _null_mx(_domain: str, rdtype: str) -> list[_FakeRdata]:
    if rdtype == "MX":
        return [_FakeRdata(preference=0, exchange=".")]
    raise dns.resolver.NoAnswer


def _timeout(_domain: str, _rdtype: str) -> list[_FakeRdata]:
    raise dns.exception.Timeout


def _no_nameservers(_domain: str, _rdtype: str) -> list[_FakeRdata]:
    raise dns.resolver.NoNameservers


def _generic_error(_domain: str, _rdtype: str) -> list[_FakeRdata]:
    raise RuntimeError("resolver exploded")


def _a_fallback(domain: str, rdtype: str) -> list[_FakeRdata]:
    if rdtype == "MX":
        raise dns.resolver.NoAnswer
    if rdtype == "A":
        return [_FakeRdata(address="93.184.216.34")]
    raise dns.resolver.NoAnswer


def _spf_reject_all(domain: str, rdtype: str) -> list[_FakeRdata]:
    if rdtype == "MX":
        raise dns.resolver.NoAnswer
    if rdtype == "A":
        return [_FakeRdata(address="93.184.216.34")]
    if rdtype == "TXT":
        return [_FakeRdata(strings=[b"v=spf1 -all"])]
    raise dns.resolver.NoAnswer


def _use_fake_resolver(
    monkeypatch: pytest.MonkeyPatch,
    handler: Callable[[str, str], list[_FakeRdata]],
) -> _FakeResolver:
    """Route ``validate_email`` through a fake resolver, keeping its timeout.

    The conftest autouse fixture has already replaced ``validate_email``
    with an accept-only stub that keeps the real function on itself as
    ``_real_validate``; unwrap it so the fake resolver drives the library.
    """
    current = email_validation_module.validate_email
    real_validate = getattr(current, "_real_validate", current)
    resolver = _FakeResolver(handler)

    def _validate(
        email: str,
        *,
        check_deliverability: bool = True,
        timeout: int | None = None,
        **kwargs: Any,
    ) -> object:
        if check_deliverability:
            return real_validate(
                email,
                check_deliverability=True,
                # _FakeResolver test double only implements resolve().
                dns_resolver=resolver,  # ty: ignore[invalid-argument-type]
                **kwargs,
            )
        return real_validate(
            email,
            check_deliverability=False,
            timeout=timeout,
            **kwargs,
        )

    monkeypatch.setattr(email_validation_module, "validate_email", _validate)
    return resolver


def _forbid_dns(monkeypatch: pytest.MonkeyPatch) -> None:
    def _explode(*_args: object, **_kwargs: object) -> object:
        raise AssertionError("validate_email must not run in this test")

    monkeypatch.setattr(email_validation_module, "validate_email", _explode)


@pytest.mark.asyncio
async def test_reserved_domain_rejected_without_dns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _forbid_dns(monkeypatch)
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("user@example.com")
    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
async def test_reserved_suffix_rejected() -> None:
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("user@mail.example.test")
    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "email",
    [
        "user@example.co.jp",
        "user@example.ne.jp",
        "user@example.jp",
    ],
)
async def test_reserved_japanese_example_domains_rejected(email: str) -> None:
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email(email)
    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
async def test_disposable_domain_rejected() -> None:
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("user@mailinator.com")
    assert excinfo.value.status_code == 400
    assert "Disposable" in excinfo.value.detail


@pytest.mark.asyncio
async def test_disposable_subdomain_rejected() -> None:
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("user@sub.mailinator.com")
    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
async def test_nxdomain_rejects(monkeypatch: pytest.MonkeyPatch) -> None:
    _use_fake_resolver(monkeypatch, _nxdomain)
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("user@nosuchdomain.example.org")
    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
async def test_no_mx_no_a_rejects(monkeypatch: pytest.MonkeyPatch) -> None:
    resolver = _use_fake_resolver(monkeypatch, _no_mx_no_a)
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("user@dead-domain.example.org")
    assert excinfo.value.status_code == 400
    assert [rdtype for _qname, rdtype in resolver.calls] == ["MX", "A", "AAAA"]


@pytest.mark.asyncio
async def test_null_mx_rejects(monkeypatch: pytest.MonkeyPatch) -> None:
    _use_fake_resolver(monkeypatch, _null_mx)
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("user@nullmx.example.org")
    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
async def test_spf_reject_all_rejects(monkeypatch: pytest.MonkeyPatch) -> None:
    _use_fake_resolver(monkeypatch, _spf_reject_all)
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("user@spfdead.example.org")
    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
async def test_resolver_timeout_accepts(monkeypatch: pytest.MonkeyPatch) -> None:
    _use_fake_resolver(monkeypatch, _timeout)
    assert (
        await validate_signup_email("user@slowdns.example.org")
        == "user@slowdns.example.org"
    )


@pytest.mark.asyncio
async def test_no_nameservers_accepts(monkeypatch: pytest.MonkeyPatch) -> None:
    _use_fake_resolver(monkeypatch, _no_nameservers)
    assert (
        await validate_signup_email("user@nonameservers.example.org")
        == "user@nonameservers.example.org"
    )


@pytest.mark.asyncio
async def test_catch_all_resolver_error_accepts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _use_fake_resolver(monkeypatch, _generic_error)
    assert (
        await validate_signup_email("user@broken.example.org")
        == "user@broken.example.org"
    )


@pytest.mark.asyncio
async def test_mx_and_a_fallback_accept(monkeypatch: pytest.MonkeyPatch) -> None:
    _use_fake_resolver(monkeypatch, _mx_ok)
    assert (
        await validate_signup_email("user@mxok.example.org")
        == "user@mxok.example.org"
    )
    _use_fake_resolver(monkeypatch, _a_fallback)
    assert (
        await validate_signup_email("user@afallback.example.org")
        == "user@afallback.example.org"
    )


@pytest.mark.asyncio
async def test_syntax_failure_rejects() -> None:
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("not-an-email")
    assert excinfo.value.status_code == 400
    assert excinfo.value.detail == "Invalid email address"


@pytest.mark.asyncio
async def test_login_email_applies_no_domain_rules(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Existing accounts with reserved/disposable addresses can sign in."""
    def _capture(
        _email: str, *, check_deliverability: bool = True, **_kwargs: object
    ) -> object:
        assert check_deliverability is False
        return object()

    monkeypatch.setattr(email_validation_module, "validate_email", _capture)
    assert await validate_login_email("user@example.com") == "user@example.com"
    assert (
        await validate_login_email("user@mailinator.com") == "user@mailinator.com"
    )
    assert await validate_login_email("user@mail.example.test") == (
        "user@mail.example.test"
    )


@pytest.mark.asyncio
async def test_local_env_skips_dns_and_reserved_rules(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """PROJECT_ENV=local: dev@example.com signs up offline, no DNS call."""
    monkeypatch.setattr(settings, "PROJECT_ENV", "local")
    resolver = _use_fake_resolver(monkeypatch, _nxdomain)
    assert await validate_signup_email("dev@example.com") == "dev@example.com"
    assert resolver.calls == []
    assert await validate_signup_email("dev@mailinator.com") == "dev@mailinator.com"
    assert resolver.calls == []


def test_register_rejects_reserved_email(client: TestClient) -> None:
    _reset_rate_limiter()
    response = client.post(
        "/api/auth/register",
        json={"email": "victim@example.com", "password": "supersecret123"},
    )
    assert response.status_code == 400


def test_register_rejects_disposable_email(client: TestClient) -> None:
    _reset_rate_limiter()
    response = client.post(
        "/api/auth/register",
        json={"email": "victim@mailinator.com", "password": "supersecret123"},
    )
    assert response.status_code == 400


def test_register_accepts_deliverable_email(client: TestClient) -> None:
    _reset_rate_limiter()
    response = client.post(
        "/api/auth/register",
        json={"email": "victim@gmail.com", "password": "supersecret123"},
    )
    assert response.status_code == 201


def test_login_with_reserved_domain_returns_401(client: TestClient) -> None:
    """Unknown/reserved login answers 401, never a validation 400."""
    _reset_rate_limiter()
    response = client.post(
        "/api/auth/login",
        json={"email": "ghost@example.com", "password": "supersecret123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_passkey_options_with_reserved_domain_returns_401(
    client: TestClient,
) -> None:
    _reset_rate_limiter()
    response = client.post(
        "/api/auth/passkeys/authenticate/options",
        json={"email": "ghost@example.com"},
    )
    assert response.status_code == 401
