"""S3-compatible storage (MinIO, Amazon S3, Backblaze B2) and Google Cloud Storage."""

from collections.abc import Callable
from contextlib import suppress
from datetime import timedelta
from functools import lru_cache
from typing import TYPE_CHECKING
from urllib.parse import quote

import obstore
from obstore.store import GCSStore, S3Store

from src.lib.config import settings
from src.lib.storage.base import StorageProvider

if TYPE_CHECKING:
    from obstore.store import S3Credential


class ObjectStoreProvider(StorageProvider):
    """StorageProvider backed by one ``obstore`` client per bucket."""

    def __init__(
        self, base_url: str, open_bucket: Callable[[str], S3Store | GCSStore]
    ) -> None:
        self._base_url = base_url
        self._bucket = lru_cache(open_bucket)

    async def upload(
        self,
        bucket: str,
        key: str,
        data: bytes,
        content_type: str | None = None,
    ) -> str:
        await self._bucket(bucket).put_async(
            key,
            data,
            attributes={"Content-Type": content_type} if content_type else None,
        )
        return f"{self._base_url}/{bucket}/{quote(key)}"

    async def download(self, bucket: str, key: str) -> bytes:
        result = await self._bucket(bucket).get_async(key)
        return bytes(await result.bytes_async())

    async def delete(self, bucket: str, key: str) -> None:
        with suppress(FileNotFoundError):
            await self._bucket(bucket).delete_async(key)

    async def get_signed_url(
        self, bucket: str, key: str, expires_in: int = 3600
    ) -> str:
        return await obstore.sign_async(
            self._bucket(bucket), "GET", key, timedelta(seconds=expires_in)
        )


def s3_provider() -> ObjectStoreProvider:
    """Amazon S3. Credentials and region come from the AWS environment."""
    return ObjectStoreProvider("https://s3.amazonaws.com", S3Store)


def gcs_provider() -> ObjectStoreProvider:
    """Google Cloud Storage with Application Default Credentials."""
    return ObjectStoreProvider("https://storage.googleapis.com", GCSStore)


def minio_provider() -> ObjectStoreProvider:
    """MinIO, or any other S3-compatible service behind ``MINIO_ENDPOINT``."""
    endpoint = settings.MINIO_ENDPOINT
    if "://" not in endpoint:
        endpoint = f"http://{endpoint}"

    # A provider, not plain keys: with plain keys the client also sends an
    # AWS_SESSION_TOKEN from the environment, which belongs to other keys.
    def credentials() -> S3Credential:
        return {
            "access_key_id": settings.MINIO_ACCESS_KEY,
            "secret_access_key": settings.MINIO_SECRET_KEY,
            "expires_at": None,
        }

    return ObjectStoreProvider(
        endpoint,
        lambda bucket: S3Store(
            bucket,
            endpoint=endpoint,
            region="us-east-1",
            credential_provider=credentials,
            client_options={"allow_http": True},
        ),
    )
