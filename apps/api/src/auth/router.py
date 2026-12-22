import contextlib
from datetime import UTC, datetime
from typing import Annotated, Any
from urllib.parse import urlencode

from litestar import Controller, Request, Router, get, post
from litestar.exceptions import HTTPException
from litestar.params import FromPath, FromQuery, JSONBody, QueryParameter
from litestar.response import Redirect
from litestar.status_codes import (
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
    HTTP_302_FOUND,
    HTTP_409_CONFLICT,
)

from src.auth.oauth_service import (
    cancel_oauth_callback,
    complete_oauth_callback,
    consume_exchange_code,
    create_authorization_url,
)
from src.auth.passkey_service import (
    create_authentication_options,
    create_registration_options,
    verify_authentication,
    verify_registration,
)
from src.auth.repository import AuthRepository
from src.auth.schemas import (
    OAuthExchangeRequest,
    OAuthProvider,
    PasskeyAuthenticationOptionsRequest,
    PasskeyAuthenticationVerifyRequest,
    PasskeyRegistrationVerifyRequest,
)
from src.lib.auth import (
    CurrentUser,
    EmailLoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenPayload,
    TokenResponse,
    decode_token,
    hash_password,
    issue_tokens,
    require_auth_guard,
    unauthorized,
    verify_password,
)
from src.lib.database import DBSession
from src.lib.email_validation import validate_login_email, validate_signup_email
from src.lib.rate_limit import rate_limit
from src.lib.stores import revoke, revoke_if_not_revoked
from src.users.model import UserResponse


def _remaining_ttl(payload: TokenPayload) -> int:
    return payload.exp - int(datetime.now(UTC).timestamp())


def _redirect_to(uri: str, **params: str) -> Redirect:
    separator = "&" if "?" in uri else "?"
    return Redirect(
        path=f"{uri}{separator}{urlencode(params)}", status_code=HTTP_302_FOUND
    )


class AuthController(Controller):
    """Email/password authentication, token lifecycle, and profile endpoints."""

    path = "/"

    @post("/register", status_code=HTTP_201_CREATED)
    @rate_limit(requests=5, window=60)
    async def register(
        self,
        request: Request[Any, Any, Any],
        data: JSONBody[RegisterRequest],
        db: DBSession,
    ) -> TokenResponse:
        """Register with email/password and issue backend tokens."""
        users = AuthRepository(db)
        email = await validate_signup_email(data.email)
        if await users.get_user_by_email(email):
            raise HTTPException(
                status_code=HTTP_409_CONFLICT, detail="Email already registered"
            )
        user = await users.create_user(
            email=email, name=data.name, password_hash=hash_password(data.password)
        )
        return issue_tokens(str(user.id))

    @post("/login", status_code=HTTP_200_OK)
    @rate_limit(requests=5, window=60)
    async def login(
        self,
        request: Request[Any, Any, Any],
        data: JSONBody[EmailLoginRequest],
        db: DBSession,
    ) -> TokenResponse:
        """Login with email/password and issue first-party tokens."""
        email = await validate_login_email(data.email)
        user = await AuthRepository(db).get_user_by_email(email)
        if not user or not verify_password(data.password, user.password_hash):
            raise unauthorized("Invalid email or password")
        return issue_tokens(str(user.id))

    @post("/refresh", status_code=HTTP_200_OK)
    @rate_limit(requests=5, window=60)
    async def refresh_token(
        self,
        request: Request[Any, Any, Any],
        data: JSONBody[RefreshTokenRequest],
        db: DBSession,
    ) -> TokenResponse:
        """Refresh access token using refresh token (with rotation)."""
        payload = decode_token(data.refresh_token)
        if payload.token_type != "refresh":  # noqa: S105
            raise unauthorized("Invalid token type")
        ttl = _remaining_ttl(payload)
        if ttl <= 0:
            raise unauthorized("Token expired")
        # Atomically claim the refresh token: first caller wins, replays are rejected.
        if not await revoke_if_not_revoked(payload.jti, ttl):
            raise unauthorized("Token has been revoked")
        if not await AuthRepository(db).get_user_by_id(payload.user_id):
            raise unauthorized("User not found")
        return issue_tokens(payload.user_id)

    @post("/logout", status_code=HTTP_204_NO_CONTENT, guards=[require_auth_guard])
    async def logout(
        self, request: Request[Any, Any, Any], data: JSONBody[RefreshTokenRequest]
    ) -> None:
        """Logout: revoke both the access token and the refresh token."""
        await revoke(request.auth.jti, _remaining_ttl(request.auth))
        with contextlib.suppress(HTTPException):  # already invalid: nothing to revoke
            payload = decode_token(data.refresh_token)
            await revoke(payload.jti, _remaining_ttl(payload))

    @get("/me", status_code=HTTP_200_OK, guards=[require_auth_guard])
    async def get_me(self, current_user: CurrentUser, db: DBSession) -> UserResponse:
        """Return the current authenticated user."""
        user = await AuthRepository(db).get_user_by_id(current_user.id)
        if not user:
            raise unauthorized("User not found")
        return UserResponse(
            id=str(user.id),
            email=user.email,
            name=user.name,
            image=user.image,
            email_verified=user.email_verified,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )


class OAuthController(Controller):
    """OAuth 2.0 Authorization Code + PKCE endpoints."""

    path = "/oauth"

    @get("/{provider:str}/authorize", status_code=HTTP_302_FOUND)
    @rate_limit(requests=5, window=60)
    async def oauth_authorize(
        self,
        request: Request[Any, Any, Any],
        provider: FromPath[OAuthProvider],
        redirect_uri: FromQuery[str],
        return_to: FromQuery[str] = "/",
        code_challenge: FromQuery[str | None] = None,
        code_challenge_method: FromQuery[str | None] = None,
    ) -> Redirect:
        """Start an OAuth Authorization Code + PKCE transaction."""
        authorization_url = await create_authorization_url(
            provider,
            redirect_uri,
            return_to,
            client_code_challenge=code_challenge,
            client_code_challenge_method=code_challenge_method,
        )
        return Redirect(path=authorization_url, status_code=HTTP_302_FOUND)

    @get("/{provider:str}/callback", status_code=HTTP_302_FOUND)
    async def oauth_callback(
        self,
        provider: FromPath[OAuthProvider],
        db: DBSession,
        oauth_state: Annotated[str, QueryParameter(name="state")],
        code: FromQuery[str | None] = None,
        error: FromQuery[str | None] = None,
    ) -> Redirect:
        """Handle the provider callback and redirect with a one-time login code."""
        if error or not code:
            uri, return_to = await cancel_oauth_callback(provider, oauth_state)
            return _redirect_to(
                uri, error=error or "access_denied", return_to=return_to
            )
        exchange_code, uri, return_to = await complete_oauth_callback(
            AuthRepository(db), provider=provider, code=code, state=oauth_state
        )
        return _redirect_to(uri, code=exchange_code, return_to=return_to)

    @post("/exchange", status_code=HTTP_200_OK)
    @rate_limit(requests=10, window=60)
    async def oauth_exchange(
        self, request: Request[Any, Any, Any], data: JSONBody[OAuthExchangeRequest]
    ) -> TokenResponse:
        """Exchange a single-use OAuth code for access and refresh tokens."""
        return issue_tokens(await consume_exchange_code(data.code, data.code_verifier))


class PasskeyController(Controller):
    """WebAuthn passkey registration and authentication endpoints."""

    path = "/passkeys"

    @post("/register/options", status_code=HTTP_200_OK, guards=[require_auth_guard])
    @rate_limit(requests=10, window=60)
    async def passkey_registration_options(
        self,
        current_user: CurrentUser,
        request: Request[Any, Any, Any],
        db: DBSession,
    ) -> dict[str, object]:
        """Create options for registering a passkey to the signed-in account."""
        return await create_registration_options(AuthRepository(db), current_user.id)

    @post(
        "/register/verify",
        status_code=HTTP_204_NO_CONTENT,
        guards=[require_auth_guard],
    )
    @rate_limit(requests=10, window=60)
    async def passkey_registration_verify(
        self,
        current_user: CurrentUser,
        request: Request[Any, Any, Any],
        data: JSONBody[PasskeyRegistrationVerifyRequest],
        db: DBSession,
    ) -> None:
        """Verify and store a new passkey."""
        await verify_registration(AuthRepository(db), current_user.id, data)

    @post("/authenticate/options", status_code=HTTP_200_OK)
    @rate_limit(requests=10, window=60)
    async def passkey_authentication_options(
        self,
        request: Request[Any, Any, Any],
        data: JSONBody[PasskeyAuthenticationOptionsRequest],
        db: DBSession,
    ) -> dict[str, object]:
        """Create options for signing in with a passkey."""
        return await create_authentication_options(AuthRepository(db), data.email)

    @post("/authenticate/verify", status_code=HTTP_200_OK)
    @rate_limit(requests=10, window=60)
    async def passkey_authentication_verify(
        self,
        request: Request[Any, Any, Any],
        data: JSONBody[PasskeyAuthenticationVerifyRequest],
        db: DBSession,
    ) -> TokenResponse:
        """Verify a passkey assertion and issue first-party tokens."""
        return await verify_authentication(AuthRepository(db), data)


router = Router(
    path="/api/auth",
    tags=["authentication"],
    route_handlers=[AuthController, OAuthController, PasskeyController],
)
