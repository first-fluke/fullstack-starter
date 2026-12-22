from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=True,
        extra="ignore",
    )

    PROJECT_NAME: str = "fullstack-starter"
    PROJECT_ENV: Literal["local", "staging", "prod"] = "local"

    GOOGLE_CLOUD_PROJECT: str | None = None
    CLOUD_TASKS_QUEUE: str = "default"
    CLOUD_TASKS_LOCATION: str = "asia-northeast3"

    WORKER_VERIFY_OIDC: bool = False
    WORKER_OIDC_AUDIENCE: str | None = None
    # Service account emails that may call task routes with an OIDC token.
    WORKER_OIDC_ALLOWED_ACCOUNTS: list[str] = []
    # Shared secret callers must present in the X-Internal-Key header on task
    # routes. Optional locally; required in staging/prod (fail closed below).
    WORKER_INTERNAL_KEY: str | None = None

    # In-process cron for single-instance deployments (apps/infra/vm). Leave
    # unset on managed stacks, which schedule through Cloud Scheduler instead.
    # Run exactly one worker process when this is set.
    WORKER_SCHEDULES_FILE: Path | None = None

    @model_validator(mode="after")
    def _require_oidc_settings_when_verify_enabled(self) -> Settings:
        """Fail closed: OIDC verification needs an audience and allowed accounts.

        google-auth skips audience verification when ``audience=None``, which
        would silently accept tokens issued for any service.  Reject the
        configuration before any request is ever handled.
        """
        if self.WORKER_VERIFY_OIDC and not self.WORKER_OIDC_AUDIENCE:
            raise ValueError(
                "WORKER_OIDC_AUDIENCE must be set when WORKER_VERIFY_OIDC is True. "
                "Leaving audience empty causes google-auth to skip audience "
                "verification, accepting tokens for any service."
            )
        if self.WORKER_VERIFY_OIDC and not self.WORKER_OIDC_ALLOWED_ACCOUNTS:
            raise ValueError(
                "WORKER_OIDC_ALLOWED_ACCOUNTS must be set when WORKER_VERIFY_OIDC "
                "is True. Any Google account can get a token for this audience."
            )
        return self

    @model_validator(mode="after")
    def _require_internal_key_in_deployed_envs(self) -> Settings:
        """Fail closed: staging/prod must configure ``WORKER_INTERNAL_KEY``.

        Mirrors the API's ``JWE_SECRET_KEY`` requirement: a deployed worker
        without an internal key would accept task calls from anyone who can
        reach it, leaving network isolation as the only line of defence.
        """
        if self.PROJECT_ENV in ("staging", "prod") and not (
            self.WORKER_INTERNAL_KEY and self.WORKER_INTERNAL_KEY.strip()
        ):
            raise ValueError(
                "WORKER_INTERNAL_KEY must be set when PROJECT_ENV is "
                f"'{self.PROJECT_ENV}'. Refusing to start without caller "
                "authentication on task routes."
            )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
