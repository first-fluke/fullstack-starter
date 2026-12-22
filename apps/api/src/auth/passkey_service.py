"""WebAuthn passkey registration and authentication services."""

import json
import secrets
from typing import Any
from uuid import UUID

from litestar.exceptions import (
    ClientException,
    NotAuthorizedException,
    NotFoundException,
)
from webauthn import (
    base64url_to_bytes,
    generate_authentication_options,
    generate_registration_options,
    options_to_json,
    verify_authentication_response,
    verify_registration_response,
)
from webauthn.helpers import bytes_to_base64url
from webauthn.helpers.exceptions import WebAuthnException
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    PublicKeyCredentialCreationOptions,
    PublicKeyCredentialDescriptor,
    PublicKeyCredentialRequestOptions,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

from src.auth.repository import AuthRepository
from src.auth.schemas import (
    PasskeyAuthenticationVerifyRequest,
    PasskeyRegistrationVerifyRequest,
)
from src.lib.auth import TokenResponse, issue_tokens
from src.lib.config import settings
from src.lib.email_validation import validate_login_email
from src.lib.stores import put_once, take_once
from src.users.model import PasskeyCredential, User

_PASSKEY_CHALLENGE_TTL = 300


async def _start_ceremony(
    kind: str,
    user: User,
    options: PublicKeyCredentialCreationOptions | PublicKeyCredentialRequestOptions,
) -> dict[str, Any]:
    ceremony_id = secrets.token_urlsafe(32)
    ceremony = {
        "challenge": bytes_to_base64url(options.challenge),
        "user_id": str(user.id),
    }
    await put_once(kind, ceremony_id, ceremony, _PASSKEY_CHALLENGE_TTL)
    return {
        "ceremony_id": ceremony_id,
        "public_key": json.loads(options_to_json(options)),
    }


async def create_registration_options(
    repository: AuthRepository, user_id: str
) -> dict[str, Any]:
    """Start registering a passkey for a signed-in user."""
    user = await repository.get_user_by_id(user_id)
    if user is None:
        raise NotFoundException("User not found")
    options = generate_registration_options(
        rp_id=settings.WEBAUTHN_RP_ID,
        rp_name=settings.WEBAUTHN_RP_NAME,
        user_id=user.id.bytes,
        user_name=user.email,
        user_display_name=user.name or user.email,
        challenge=secrets.token_bytes(32),
        exclude_credentials=[
            PublicKeyCredentialDescriptor(id=item.credential_id)
            for item in await repository.list_passkeys(user.id)
        ],
        authenticator_selection=AuthenticatorSelectionCriteria(
            resident_key=ResidentKeyRequirement.PREFERRED,
            user_verification=UserVerificationRequirement.REQUIRED,
        ),
    )
    return await _start_ceremony("passkey-registration", user, options)


async def verify_registration(
    repository: AuthRepository, user_id: str, data: PasskeyRegistrationVerifyRequest
) -> None:
    """Check the authenticator's answer and store the new passkey."""
    ceremony = await take_once("passkey-registration", data.ceremony_id)
    if ceremony is None or ceremony["user_id"] != user_id:
        raise ClientException("Invalid or expired passkey registration ceremony")
    try:
        verification = verify_registration_response(
            credential=data.credential,
            expected_challenge=base64url_to_bytes(ceremony["challenge"]),
            expected_rp_id=settings.WEBAUTHN_RP_ID,
            expected_origin=settings.WEBAUTHN_ORIGINS,
            require_user_verification=True,
        )
    except WebAuthnException as exc:
        raise ClientException("Passkey registration verification failed") from exc

    transports = data.credential.get("response", {}).get("transports")
    await repository.add(
        PasskeyCredential(
            user_id=UUID(user_id),
            credential_id=verification.credential_id,
            public_key=verification.credential_public_key,
            sign_count=verification.sign_count,
            transports=json.dumps(transports) if transports else None,
            device_type=verification.credential_device_type.value,
            backed_up=verification.credential_backed_up,
        )
    )


async def create_authentication_options(
    repository: AuthRepository, email: str
) -> dict[str, Any]:
    """Start signing in with one of the account's passkeys."""
    user = await repository.get_user_by_email(await validate_login_email(email))
    credentials = await repository.list_passkeys(user.id) if user else []
    if not user or not credentials:
        raise NotAuthorizedException("No passkey is available for this account")
    options = generate_authentication_options(
        rp_id=settings.WEBAUTHN_RP_ID,
        challenge=secrets.token_bytes(32),
        allow_credentials=[
            PublicKeyCredentialDescriptor(id=item.credential_id) for item in credentials
        ],
        user_verification=UserVerificationRequirement.REQUIRED,
    )
    return await _start_ceremony("passkey-authentication", user, options)


async def verify_authentication(
    repository: AuthRepository, data: PasskeyAuthenticationVerifyRequest
) -> TokenResponse:
    """Check the signed challenge, update the counter, and issue tokens."""
    ceremony = await take_once("passkey-authentication", data.ceremony_id)
    if ceremony is None:
        raise ClientException("Invalid or expired passkey authentication ceremony")
    credential_id = data.credential.get("id")
    if not isinstance(credential_id, str):
        raise ClientException("Passkey credential ID is missing")
    stored = await repository.get_passkey(base64url_to_bytes(credential_id))
    if stored is None or str(stored.user_id) != ceremony["user_id"]:
        raise NotAuthorizedException("Passkey credential was not recognized")
    try:
        verification = verify_authentication_response(
            credential=data.credential,
            expected_challenge=base64url_to_bytes(ceremony["challenge"]),
            expected_rp_id=settings.WEBAUTHN_RP_ID,
            expected_origin=settings.WEBAUTHN_ORIGINS,
            credential_public_key=stored.public_key,
            credential_current_sign_count=stored.sign_count,
            require_user_verification=True,
        )
    except WebAuthnException as exc:
        raise NotAuthorizedException(
            "Passkey authentication verification failed"
        ) from exc

    stored.sign_count = verification.new_sign_count
    stored.device_type = verification.credential_device_type.value
    stored.backed_up = verification.credential_backed_up
    return issue_tokens(str(stored.user_id))
