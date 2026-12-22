"""Email address validation for sign-up and sign-in paths.

Syntax and domain-deliverability checks use ``email-validator`` with
``check_deliverability=True``. The DNS timeout is passed into
``validate_email`` itself (its ``timeout=`` argument bounds the resolver),
so the worker thread ends with the wait instead of parking an executor
thread for the library's default lifetime.

Outcomes are classified by exception type, never by matching words in the
message:

* ``EmailSyntaxError`` rejects with 400.
* ``EmailUndeliverableError`` rejects with 400 only for its definite cases
  (the domain does not exist; no MX and no A/AAAA; a null MX; SPF
  reject-all). A resolver timeout is reported by the library as unknown
  deliverability and passes, as does its catch-all "error while checking"
  case.
* Any other resolver failure accepts the address, so a DNS outage cannot
  block every sign-up.

Disposable domains come from the published ``disposable-email-domains``
package. Reserved domains are rejected regardless of deliverability.
In ``PROJECT_ENV=local`` the DNS check and the reserved/disposable rules
are skipped, so a developer can sign up offline with ``dev@example.com``;
staging and prod enforce everything. The switch is ``PROJECT_ENV`` only.

Login applies none of this: it only normalizes and syntax-checks, so an
account that already exists can always sign in again and an unknown
address answers exactly as before.
"""

import asyncio
from typing import Any

from disposable_email_domains import blocklist as DISPOSABLE_DOMAINS
from email_validator import (
    EmailSyntaxError,
    EmailUndeliverableError,
    validate_email,
)
from litestar.exceptions import ClientException

from src.lib.auth import normalize_email
from src.lib.config import settings

RESERVED_DOMAINS = frozenset({
    "example.com",
    "example.net",
    "example.org",
    "example.jp",
    "example.co.jp",
    "example.ne.jp",
    "example",
    "test",
    "invalid",
    "localhost",
})

RESERVED_SUFFIXES = (".test", ".invalid", ".localhost", ".example")

# Definite-deliverability phrases the installed library raises with:
# NXDOMAIN ("does not exist"), null MX / no MX+A+AAAA ("does not accept
# email"), and SPF reject-all ("does not send email"). The library's
# catch-all "error while checking" wording is deliberately absent.
_DEFINITE_UNDELIVERABLE_PHRASES = (
    "does not exist",
    "does not accept email",
    "does not send email",
)

_DNS_TIMEOUT = 3


def _is_reserved(domain: str) -> bool:
    return domain in RESERVED_DOMAINS or domain.endswith(RESERVED_SUFFIXES)


def _is_disposable(domain: str) -> bool:
    if domain in DISPOSABLE_DOMAINS:
        return True
    parts = domain.split(".")
    return any(".".join(parts[i:]) in DISPOSABLE_DOMAINS for i in range(len(parts) - 1))


async def _validate(email: str, **checks: Any) -> None:
    await asyncio.to_thread(validate_email, email, allow_smtputf8=True, **checks)


async def validate_signup_email(email: str) -> str:
    """Validate an email for account creation or email change.

    Returns the normalized email. Raises HTTP 400 for syntactically invalid
    addresses, definite deliverability failures, disposable domains, and
    reserved domains. In ``PROJECT_ENV=local`` the DNS check and the
    reserved/disposable rules are skipped (syntax still applies).
    Transient DNS failures are accepted.
    """
    if settings.PROJECT_ENV == "local":
        return await validate_login_email(email)
    normalized = normalize_email(email)
    if "@" not in normalized:
        raise ClientException("Invalid email address")
    domain = normalized.rsplit("@", 1)[-1].rstrip(".")
    if _is_reserved(domain):
        raise ClientException("Email domain is not allowed")
    if _is_disposable(domain):
        raise ClientException("Disposable email addresses are not allowed")
    try:
        await _validate(normalized, check_deliverability=True, timeout=_DNS_TIMEOUT)
    except EmailSyntaxError as exc:
        raise ClientException("Invalid email address") from exc
    except EmailUndeliverableError as exc:
        if any(
            phrase in str(exc).lower() for phrase in _DEFINITE_UNDELIVERABLE_PHRASES
        ):
            raise ClientException(
                "Email domain does not exist or cannot receive mail"
            ) from exc
    except Exception:
        # Resolver failures accept: a DNS outage must not block sign-up.
        return normalized
    return normalized


async def validate_login_email(email: str) -> str:
    """Normalize and syntax-check an email for a sign-in lookup.

    No other rule applies: no reserved, disposable, or DNS check. Sign-in
    must never reject an address sign-up once accepted, and an unknown
    address must answer exactly as a normal failed login does.
    """
    normalized = normalize_email(email)
    try:
        await _validate(
            normalized, check_deliverability=False, globally_deliverable=False
        )
    except Exception as exc:
        raise ClientException("Invalid email address") from exc
    return normalized
