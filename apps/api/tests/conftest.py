import asyncio
import os
import tempfile
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from litestar import Litestar
from litestar.testing import TestClient

TEST_DB_PATH = (
    Path(tempfile.gettempdir()) / f"fullstack-starter-api-tests-{os.getpid()}.db"
)
os.environ["PROJECT_ENV"] = "staging"
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{TEST_DB_PATH}"
os.environ["DATABASE_URL_SYNC"] = f"sqlite:///{TEST_DB_PATH}"

from src.lib.database import Base, engine  # noqa: E402
from src.main import app  # noqa: E402

if TEST_DB_PATH.exists():
    TEST_DB_PATH.unlink()


@pytest.fixture(autouse=True)
def _stub_email_deliverability(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep sign-up tests hermetic: never query real DNS.

    ``validate_email`` is stubbed to accept-only unless a test installs its
    own fake. Tests that exercise deliverability outcomes give
    ``validate_email`` a fake resolver (see ``test_email_validation.py``).
    """
    import src.lib.email_validation as email_validation_module

    real_validate = email_validation_module.validate_email

    class _AcceptOnlyValidate:
        def __init__(self, real: Callable[..., object]) -> None:
            self._real_validate = real

        def __call__(
            self,
            email: str,
            *,
            check_deliverability: bool = True,
            timeout: int | None = None,
            **kwargs: Any,
        ) -> object:
            if check_deliverability:
                # Accept without touching DNS.
                return object()
            return self._real_validate(
                email,
                check_deliverability=False,
                timeout=timeout,
                **kwargs,
            )

    monkeypatch.setattr(
        email_validation_module,
        "validate_email",
        _AcceptOnlyValidate(real_validate),
    )


@pytest.fixture(autouse=True)
def reset_rate_limits() -> None:
    """Give each test its own rate-limit counts."""
    asyncio.run(app.stores.get("rate_limit").delete_all())


@pytest.fixture(autouse=True)
def reset_database() -> None:
    """Reset the SQLite test database for each test."""

    async def _reset() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
            await connection.run_sync(Base.metadata.create_all)

    asyncio.run(_reset())
    return


@pytest.fixture
def client() -> Iterator[TestClient[Litestar]]:
    """Test client fixture."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_database() -> Iterator[None]:
    """Remove the process-local SQLite file after the test session."""
    yield
    asyncio.run(engine.dispose())
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
