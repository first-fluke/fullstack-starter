"""First-party JWE tokens, password hashing, and request authentication."""

import hashlib
from datetime import UTC, datetime, timedelta
from typing import Any, Literal
from uuid import uuid4

import bcrypt
import msgspec
from jwcrypto import jwe, jwk
from litestar import Request
from litestar.connection import ASGIConnection
from litestar.di import NamedDependency
from litestar.exceptions import (
    ClientException,
    HTTPException,
    NotAuthorizedException,
)
from litestar.handlers.base import BaseRouteHandler
from litestar.middleware.authentication import (
    AbstractAuthenticationMiddleware,
    AuthenticationResult,
)

from src.lib.config import settings
from src.lib.stores import is_revoked

TokenType = Literal["access", "refresh"]

_LIFETIMES: dict[TokenType, timedelta] = {
    "access": timedelta(hours=1),
    "refresh": timedelta(days=7),
}


class TokenPayload(msgspec.Struct):
    """JWE token payload."""

    user_id: str
    token_type: TokenType
    exp: int
    iat: int
    jti: str


class TokenResponse(msgspec.Struct):
    """Token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"  # noqa: S105


class EmailLoginRequest(msgspec.Struct):
    """Email/password login request."""

    email: str
    password: str


class RegisterRequest(msgspec.Struct):
    """Email/password registration request."""

    email: str
    password: str
    name: str | None = None


class RefreshTokenRequest(msgspec.Struct):
    """Refresh token request."""

    refresh_token: str


class CurrentUserInfo(msgspec.Struct):
    """Current authenticated user."""

    id: str


CurrentUser = NamedDependency[CurrentUserInfo]


def normalize_email(email: str) -> str:
    """Normalize email for storage and lookup."""
    return email.strip().lower()


def hash_password(password: str) -> str:
    """Hash a password with bcrypt."""
    if len(password) < 8:
        raise ClientException("Password must be at least 8 characters long")
    encoded = password.encode()
    # bcrypt refuses longer input. The limit is in bytes, not characters.
    if len(encoded) > 72:
        raise ClientException("Password must be at most 72 bytes long in UTF-8")
    return bcrypt.hashpw(encoded, bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str | None) -> bool:
    """Verify a password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode(), (password_hash or "").encode())
    except ValueError:
        return False


def unauthorized(detail: str) -> NotAuthorizedException:
    """Build a 401 that names the Bearer scheme."""
    return NotAuthorizedException(detail=detail, headers={"WWW-Authenticate": "Bearer"})


def _get_jwe_key() -> jwk.JWK:
    """Derive the 256-bit JWE key from the whole secret, whatever its length."""
    digest = hashlib.sha256(settings.JWE_SECRET_KEY.encode()).digest()
    return jwk.JWK(kty="oct", k=jwk.base64url_encode(digest))


def create_token(user_id: str, token_type: TokenType) -> str:
    """Create an encrypted access or refresh token."""
    now = datetime.now(UTC)
    payload = TokenPayload(
        user_id=user_id,
        token_type=token_type,
        exp=int((now + _LIFETIMES[token_type]).timestamp()),
        iat=int(now.timestamp()),
        jti=str(uuid4()),
    )
    token = jwe.JWE(
        msgspec.json.encode(payload),
        recipient=_get_jwe_key(),
        protected={"alg": "A256KW", "enc": "A256GCM"},
    )
    return str(token.serialize(compact=True))


def issue_tokens(user_id: str) -> TokenResponse:
    """Issue a new access and refresh token pair."""
    return TokenResponse(
        access_token=create_token(user_id, "access"),
        refresh_token=create_token(user_id, "refresh"),
    )


def decode_token(token: str) -> TokenPayload:
    """Decrypt a token and read its payload."""
    try:
        encrypted = jwe.JWE()
        encrypted.deserialize(token)
        encrypted.decrypt(_get_jwe_key())
        return msgspec.json.decode(encrypted.payload, type=TokenPayload)
    except Exception:
        raise unauthorized("Invalid token") from None


async def _authenticate(
    connection: ASGIConnection[Any, Any, Any, Any],
) -> tuple[CurrentUserInfo, TokenPayload]:
    """Validate the Authorization Bearer token on an ASGIConnection."""
    auth_header = connection.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise unauthorized("Not authenticated")
    payload = decode_token(auth_header.removeprefix("Bearer "))
    if payload.token_type != "access":  # noqa: S105
        raise unauthorized("Invalid token type")
    if datetime.now(UTC).timestamp() > payload.exp:
        raise unauthorized("Token expired")
    if await is_revoked(payload.jti):
        raise unauthorized("Token has been revoked")
    return CurrentUserInfo(id=payload.user_id), payload


class JWEAuthenticationMiddleware(AbstractAuthenticationMiddleware):
    """Fill ``request.user`` and ``request.auth``, or set both to ``None``."""

    async def authenticate_request(
        self, connection: ASGIConnection[Any, Any, Any, Any]
    ) -> AuthenticationResult:
        try:
            user, payload = await _authenticate(connection)
        except HTTPException:
            return AuthenticationResult(user=None, auth=None)
        return AuthenticationResult(user=user, auth=payload)


async def require_auth_guard(
    connection: ASGIConnection[Any, Any, Any, Any], _: BaseRouteHandler
) -> None:
    """Litestar Guard that enforces a valid Bearer access token on a route."""
    if connection.scope.get("user") is None:
        user, payload = await _authenticate(connection)
        connection.scope["user"] = user
        connection.scope["auth"] = payload


async def get_current_user(request: Request[Any, Any, Any]) -> CurrentUserInfo:
    """Return the authenticated user or answer 401."""
    await require_auth_guard(request, request.route_handler)
    return request.user
