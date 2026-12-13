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

    # In-process cron for single-instance deployments (apps/infra/vm). Leave
    # unset on managed stacks, which schedule through Cloud Scheduler instead.
    # Run exactly one worker process when this is set.
    WORKER_SCHEDULES_FILE: Path | None = None

    @model_validator(mode="after")
    def _require_audience_when_verify_enabled(self) -> Settings:
        """Fail closed: audience must be set when OIDC verification is enabled.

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
        return self

    @model_validator(mode="after")
    def _require_oidc_in_prod(self) -> Settings:
        """Fail closed in production: task endpoints must verify OIDC.

        A "no secret configured means accept" branch must never be active
        in prod. Local and staging may run with verification off; prod
        requires ``WORKER_VERIFY_OIDC=True`` (which in turn requires an
        audience, enforced above).
        """
        if self.PROJECT_ENV == "prod" and not self.WORKER_VERIFY_OIDC:
            raise ValueError(
                "WORKER_VERIFY_OIDC must be True when PROJECT_ENV=prod. "
                "Production task endpoints must verify caller OIDC tokens; "
                "set WORKER_VERIFY_OIDC=true and WORKER_OIDC_AUDIENCE."
            )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
