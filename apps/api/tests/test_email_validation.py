"""Sign-up email validation: syntax, deliverability, disposable/reserved."""

import pytest
from email_validator import EmailNotValidError
from litestar.exceptions import HTTPException
from litestar.testing import TestClient

import src.lib.email_validation as email_validation_module
import src.lib.rate_limit as rate_limit_module
from src.lib.email_validation import validate_login_email, validate_signup_email


def _reset_rate_limiter() -> None:
    rate_limit_module._rate_limiter_registry.clear()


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
async def test_definite_dns_failure_rejects(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _no_domain(*_args: object, **_kwargs: object) -> object:
        raise EmailNotValidError("The domain name mailinator.example does not exist.")

    monkeypatch.setattr(email_validation_module, "validate_email", _no_domain)
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("user@nosuchdomain.invalidtld")
    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
async def test_transient_dns_failure_accepts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _timeout(*_args: object, **_kwargs: object) -> object:
        raise EmailNotValidError("DNS lookup timed out; please try again later")

    monkeypatch.setattr(email_validation_module, "validate_email", _timeout)
    assert await validate_signup_email("user@gmail.com") == "user@gmail.com"


@pytest.mark.asyncio
async def test_slow_dns_accepts(monkeypatch: pytest.MonkeyPatch) -> None:
    import time

    def _slow(*_args: object, **_kwargs: object) -> object:
        time.sleep(0.2)
        return object()

    monkeypatch.setattr(email_validation_module, "validate_email", _slow)
    assert (
        await validate_signup_email("user@gmail.com", dns_timeout=0.05)
        == "user@gmail.com"
    )


@pytest.mark.asyncio
async def test_syntax_failure_rejects(monkeypatch: pytest.MonkeyPatch) -> None:
    def _bad_syntax(*_args: object, **_kwargs: object) -> object:
        raise EmailNotValidError("The email address is not valid.")

    monkeypatch.setattr(email_validation_module, "validate_email", _bad_syntax)
    with pytest.raises(HTTPException) as excinfo:
        await validate_signup_email("not-an-email@gmail.com")
    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
async def test_login_email_skips_deliverability_and_disposable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _capture(
        _email: str, *, check_deliverability: bool = True, **_kwargs: object
    ) -> object:
        assert check_deliverability is False
        return object()

    monkeypatch.setattr(email_validation_module, "validate_email", _capture)
    assert await validate_login_email("user@mailinator.com") == "user@mailinator.com"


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
