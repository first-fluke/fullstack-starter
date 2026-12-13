"""Email address validation for sign-up and sign-in paths.

Syntax and domain-deliverability checks use ``email-validator`` with
``check_deliverability=True``. Deliverability failures are split into two
groups:

* Definite failures (no such domain / no MX or A record, or a syntactically
  invalid address) reject the address.
* Transient resolver failures (timeout, temporary DNS errors) accept the
  address so a DNS outage cannot block every sign-up. Transient cases are
  recognized by ``asyncio.TimeoutError`` from the bounded DNS wait and by
  resolver-error wording in ``EmailNotValidError`` messages; definite
  no-such-domain / no-MX-or-A wording rejects.

Disposable and reserved domains are rejected regardless of deliverability.
"""

import asyncio
import socket

from email_validator import EmailNotValidError, validate_email
from litestar.exceptions import HTTPException
from litestar.status_codes import HTTP_400_BAD_REQUEST

from src.lib.auth import normalize_email
from src.lib.disposable_domains import DISPOSABLE_DOMAINS

RESERVED_DOMAINS = frozenset(
    {
        "example.com",
        "example.net",
        "example.org",
        "example.jp",
        "example",
        "test",
        "invalid",
        "localhost",
    }
)

RESERVED_SUFFIXES = (".test", ".invalid", ".localhost", ".example")

_TRANSIENT_MARKERS = (
    "timed out",
    "timeout",
    "temporary",
    "try again",
    "servfail",
    "server failure",
)

_DEFINITE_MARKERS = (
    "does not exist",
    "no mx",
    "no a",
    "no mx or a",
    "no mail server",
    "nxdomain",
)


def _invalid(detail: str) -> HTTPException:
    return HTTPException(status_code=HTTP_400_BAD_REQUEST, detail=detail)


def _domain_of(email: str) -> str:
    return email.rsplit("@", 1)[-1].strip().lower().rstrip(".")


def _is_reserved(domain: str) -> bool:
    return domain in RESERVED_DOMAINS or domain.endswith(RESERVED_SUFFIXES)


def _is_disposable(domain: str) -> bool:
    if domain in DISPOSABLE_DOMAINS:
        return True
    parts = domain.split(".")
    for i in range(len(parts) - 1):
        if ".".join(parts[i:]) in DISPOSABLE_DOMAINS:
            return True
    return False


async def _validate_with_timeout(email: str, timeout: float) -> None:
    def _check() -> None:
        validate_email(email, allow_smtputf8=True, check_deliverability=True)

    try:
        await asyncio.wait_for(
            asyncio.get_running_loop().run_in_executor(None, _check),
            timeout=timeout,
        )
    except TimeoutError:
        return
    except EmailNotValidError as exc:
        message = str(exc).lower()
        if any(marker in message for marker in _TRANSIENT_MARKERS):
            return
        if any(marker in message for marker in _DEFINITE_MARKERS):
            raise _invalid("Email domain does not exist") from exc
        for marker in ("dns", "mx", "mail server", "resolve"):
            if marker in message:
                raise _invalid("Email domain is not deliverable") from exc
        raise _invalid("Invalid email address") from exc
    except (socket.gaierror, OSError):
        return


async def validate_signup_email(email: str, *, dns_timeout: float = 3.0) -> str:
    """Validate an email for account creation or email change.

    Returns the normalized email. Raises HTTP 400 for syntactically invalid
    addresses, definite deliverability failures, disposable domains, and
    reserved domains. Transient DNS failures are accepted.
    """
    normalized = normalize_email(email)
    if not normalized or "@" not in normalized:
        raise _invalid("Invalid email address")
    domain = _domain_of(normalized)
    if _is_reserved(domain):
        raise _invalid("Email domain is not allowed")
    if _is_disposable(domain):
        raise _invalid("Disposable email addresses are not allowed")
    await _validate_with_timeout(normalized, dns_timeout)
    return normalized


async def validate_login_email(email: str) -> str:
    """Validate syntax for login lookups without a deliverability check.

    Login must not probe DNS: accounts created before this policy, or during
    a DNS outage, must still be able to sign in. Disposable/reserved checks
    are not applied here because login never creates an account.
    """
    normalized = normalize_email(email)
    if not normalized or "@" not in normalized:
        raise _invalid("Invalid email address")
    domain = _domain_of(normalized)
    if _is_reserved(domain):
        raise _invalid("Email domain is not allowed")

    def _check() -> None:
        validate_email(normalized, allow_smtputf8=True, check_deliverability=False)

    try:
        await asyncio.get_running_loop().run_in_executor(None, _check)
    except EmailNotValidError as exc:
        raise _invalid("Invalid email address") from exc
    return normalized
