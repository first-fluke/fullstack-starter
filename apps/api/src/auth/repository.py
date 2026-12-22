"""Persistence operations for users and authentication credentials."""

from uuid import UUID

from sqlalchemy import select

from src.lib.auth import normalize_email
from src.lib.database import DBSession
from src.users.model import OAuthIdentity, PasskeyCredential, User


class AuthRepository:
    """Database access for authentication services."""

    def __init__(self, db: DBSession) -> None:
        self._db = db

    async def get_user_by_id(self, user_id: str) -> User | None:
        return await self._db.get(User, UUID(user_id))

    async def get_user_by_email(self, email: str) -> User | None:
        return await self._db.scalar(
            select(User).where(User.email == normalize_email(email))
        )

    async def create_user(
        self,
        *,
        email: str,
        name: str | None = None,
        image: str | None = None,
        email_verified: bool = False,
        password_hash: str | None = None,
    ) -> User:
        user = User(
            email=normalize_email(email),
            name=name,
            image=image,
            email_verified=email_verified,
            password_hash=password_hash,
        )
        self._db.add(user)
        await self._db.flush()
        await self._db.refresh(user)
        return user

    async def get_oauth_user(self, provider: str, subject: str) -> User | None:
        return await self._db.scalar(
            select(User)
            .join(OAuthIdentity, OAuthIdentity.user_id == User.id)
            .where(OAuthIdentity.provider == provider, OAuthIdentity.subject == subject)
        )

    async def add(self, credential: OAuthIdentity | PasskeyCredential) -> None:
        self._db.add(credential)
        await self._db.flush()

    async def list_passkeys(self, user_id: UUID) -> list[PasskeyCredential]:
        result = await self._db.scalars(
            select(PasskeyCredential).where(PasskeyCredential.user_id == user_id)
        )
        return list(result)

    async def get_passkey(self, credential_id: bytes) -> PasskeyCredential | None:
        return await self._db.scalar(
            select(PasskeyCredential).where(
                PasskeyCredential.credential_id == credential_id
            )
        )
