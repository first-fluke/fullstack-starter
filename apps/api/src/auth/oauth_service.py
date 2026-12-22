"""OAuth 2.0 Authorization Code + PKCE orchestration."""

import base64
import hashlib
import re
import secrets
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode, urlparse

import httpx
from litestar.exceptions import (
    ClientException,
    HTTPException,
    NotAuthorizedException,
)
from litestar.status_codes import HTTP_409_CONFLICT

from src.auth.repository import AuthRepository
from src.auth.schemas import OAuthProvider
from src.lib.config import settings
from src.lib.email_validation import validate_signup_email
from src.lib.stores import put_once, take_once
from src.users.model import OAuthIdentity

_OAUTH_STATE_TTL = 600
_OAUTH_CODE_TTL = 60


@dataclass(frozen=True)
class OAuthProviderConfig:
    authorization_url: str
    token_url: str
    userinfo_url: str
    scopes: str
    pkce: bool = True


@dataclass(frozen=True)
class OAuthUserInfo:
    """User information from a provider."""

    id: str
    email: str | None
    name: str | None
    image: str | None
    email_verified: bool = False


_PROVIDERS: dict[OAuthProvider, OAuthProviderConfig] = {
    "google": OAuthProviderConfig(
        authorization_url="https://accounts.google.com/o/oauth2/v2/auth",
        token_url="https://oauth2.googleapis.com/token",  # noqa: S106
        userinfo_url="https://openidconnect.googleapis.com/v1/userinfo",
        scopes="openid email profile",
    ),
    "github": OAuthProviderConfig(
        authorization_url="https://github.com/login/oauth/authorize",
        token_url="https://github.com/login/oauth/access_token",  # noqa: S106
        userinfo_url="https://api.github.com/user",
        scopes="read:user user:email",
    ),
    "facebook": OAuthProviderConfig(
        authorization_url="https://www.facebook.com/dialog/oauth",
        token_url="https://graph.facebook.com/oauth/access_token",  # noqa: S106
        userinfo_url="https://graph.facebook.com/me?fields=id,name,email,picture",
        scopes="email public_profile",
        pkce=False,
    ),
}


def _client_credentials(provider: OAuthProvider) -> dict[str, str]:
    client_id = getattr(settings, f"{provider.upper()}_CLIENT_ID")
    client_secret = getattr(settings, f"{provider.upper()}_CLIENT_SECRET")
    if not client_id or not client_secret:
        # 400, not 503: an unknown caller hitting /authorize or /callback for
        # an unconfigured provider must not be able to trigger a 5xx alert.
        raise ClientException(f"OAuth provider is not configured: {provider}")
    return {"client_id": client_id, "client_secret": client_secret}


def _callback_url(provider: OAuthProvider) -> str:
    return f"{settings.API_PUBLIC_URL.rstrip('/')}/api/auth/oauth/{provider}/callback"


def _s256(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode()).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


def _is_mobile_redirect(redirect_uri: str) -> bool:
    """Tell app deep links from web callbacks. Any other target is rejected."""
    if redirect_uri in settings.OAUTH_ALLOWED_MOBILE_REDIRECT_URIS:
        return True
    parsed = urlparse(redirect_uri)
    path = [part for part in parsed.path.split("/") if part]
    if (
        f"{parsed.scheme}://{parsed.netloc}" in settings.OAUTH_ALLOWED_WEB_ORIGINS
        and parsed.scheme in {"http", "https"}
        and path[-2:] == ["auth", "callback"]
        and len(path) <= 3
        and not parsed.query
        and not parsed.fragment
    ):
        return False
    raise ClientException("OAuth redirect URI is not allowed")


async def create_authorization_url(
    provider: OAuthProvider,
    redirect_uri: str,
    return_to: str,
    client_code_challenge: str | None = None,
    client_code_challenge_method: str | None = None,
) -> str:
    """Create the provider authorization URL and persist the PKCE transaction."""
    is_mobile = _is_mobile_redirect(redirect_uri)
    if not return_to.startswith("/") or return_to.startswith("//"):
        raise ClientException("return_to must be an application-relative path")
    if is_mobile and (
        client_code_challenge_method != "S256"
        or not re.fullmatch(r"[A-Za-z0-9_-]{43}", client_code_challenge or "")
    ):
        raise ClientException("Mobile OAuth requires an S256 client code challenge")
    config = _PROVIDERS[provider]
    client_id = _client_credentials(provider)["client_id"]
    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64) if config.pkce else None
    transaction = {
        "provider": provider,
        "verifier": verifier,
        "redirect_uri": redirect_uri,
        "return_to": return_to,
        "client_code_challenge": client_code_challenge,
    }
    await put_once("oauth-state", state, transaction, _OAUTH_STATE_TTL)
    params = {
        "client_id": client_id,
        "redirect_uri": _callback_url(provider),
        "response_type": "code",
        "scope": config.scopes,
        "state": state,
    }
    if verifier:
        params |= {"code_challenge": _s256(verifier), "code_challenge_method": "S256"}
    return f"{config.authorization_url}?{urlencode(params)}"


async def _take_transaction(provider: OAuthProvider, state: str) -> dict[str, Any]:
    transaction = await take_once("oauth-state", state)
    if transaction is None or transaction["provider"] != provider:
        raise ClientException("Invalid or expired OAuth state")
    return transaction


async def complete_oauth_callback(
    repository: AuthRepository, *, provider: OAuthProvider, code: str, state: str
) -> tuple[str, str, str]:
    """Validate a callback, resolve a local user, and mint a one-time code."""
    transaction = await _take_transaction(provider, state)
    user_info = await _fetch_user_info(provider, code, transaction["verifier"])
    user = await repository.get_oauth_user(provider, user_info.id)
    if user is None:
        if not user_info.email and provider != "facebook":
            raise ClientException("OAuth provider did not return an email address")
        email = user_info.email or f"facebook_{user_info.id}@oauth.placeholder"
        user = await repository.get_user_by_email(email)
        if user is not None and not user_info.email_verified:
            raise HTTPException(
                status_code=HTTP_409_CONFLICT,
                detail="Sign in first, then link this OAuth account",
            )
        if user is None:
            # Only a brand-new account is validated. An existing user's
            # sign-in must never re-run the DNS check or the reserved /
            # disposable rules. The Facebook placeholder is undeliverable
            # by design, so it is not validated either.
            if user_info.email:
                email = await validate_signup_email(email)
            user = await repository.create_user(
                email=email,
                name=user_info.name,
                image=user_info.image,
                email_verified=user_info.email_verified,
            )
        await repository.add(
            OAuthIdentity(user_id=user.id, provider=provider, subject=user_info.id)
        )

    exchange_code = secrets.token_urlsafe(48)
    grant = {
        "user_id": str(user.id),
        "client_code_challenge": transaction["client_code_challenge"],
    }
    await put_once("oauth-code", exchange_code, grant, _OAUTH_CODE_TTL)
    return exchange_code, transaction["redirect_uri"], transaction["return_to"]


async def cancel_oauth_callback(provider: OAuthProvider, state: str) -> tuple[str, str]:
    """Consume a denied OAuth transaction and recover its safe redirect target."""
    transaction = await _take_transaction(provider, state)
    return transaction["redirect_uri"], transaction["return_to"]


async def consume_exchange_code(code: str, code_verifier: str | None = None) -> str:
    """Trade a one-time login code for the user id it was minted for."""
    grant = await take_once("oauth-code", code)
    if grant is None:
        raise NotAuthorizedException("Invalid or expired OAuth exchange code")
    if challenge := grant["client_code_challenge"]:
        if not code_verifier:
            raise NotAuthorizedException("OAuth exchange code verifier is required")
        if not secrets.compare_digest(challenge, _s256(code_verifier)):
            raise NotAuthorizedException("OAuth exchange code verifier is invalid")
    return grant["user_id"]


async def _fetch_user_info(
    provider: OAuthProvider, code: str, verifier: str | None
) -> OAuthUserInfo:
    """Exchange the provider code and read the profile behind it."""
    config = _PROVIDERS[provider]
    form = {
        **_client_credentials(provider),
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": _callback_url(provider),
        **({"code_verifier": verifier} if verifier else {}),
    }
    accept = {"Accept": "application/json"}
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(config.token_url, data=form, headers=accept)
        if response.is_error:
            raise NotAuthorizedException("OAuth authorization code exchange failed")
        access_token = response.json().get("access_token")
        if not access_token:
            raise NotAuthorizedException(
                "OAuth provider did not return an access token"
            )
        headers = {**accept, "Authorization": f"Bearer {access_token}"}
        response = await client.get(config.userinfo_url, headers=headers)
        if response.is_error:
            raise NotAuthorizedException("OAuth user information request failed")
        data: dict[str, Any] = response.json()
        if provider == "github" and not data.get("email"):
            data["email"] = await _primary_github_email(client, headers)

    if provider == "google":
        return OAuthUserInfo(
            id=str(data["sub"]),
            email=data.get("email"),
            name=data.get("name"),
            image=data.get("picture"),
            email_verified=bool(data.get("email_verified")),
        )
    if provider == "github":
        return OAuthUserInfo(
            id=str(data["id"]),
            email=data["email"],
            name=data.get("name") or data.get("login"),
            image=data.get("avatar_url"),
            email_verified=bool(data["email"]),
        )
    return OAuthUserInfo(
        id=str(data["id"]),
        email=data.get("email"),
        name=data.get("name"),
        image=data.get("picture", {}).get("data", {}).get("url"),
    )


async def _primary_github_email(
    client: httpx.AsyncClient, headers: dict[str, str]
) -> str | None:
    response = await client.get("https://api.github.com/user/emails", headers=headers)
    if response.is_error:
        return None
    return next(
        (e["email"] for e in response.json() if e.get("primary") and e.get("verified")),
        None,
    )
