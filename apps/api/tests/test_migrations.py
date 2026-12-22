"""Alembic migrations run from an empty database and from an existing one."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from alembic.config import Config

from alembic import command
from src.lib.config import settings
from src.lib.database import Base

ALEMBIC_DIR = Path(__file__).parent.parent / "alembic"


@pytest.fixture
def database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "migrations.db"
    monkeypatch.setattr(settings, "DATABASE_URL", f"sqlite+aiosqlite:///{path}")
    return path


def _upgrade() -> None:
    config = Config()
    config.set_main_option("script_location", str(ALEMBIC_DIR))
    command.upgrade(config, "head")


def _columns(database: Path, table: str) -> set[str]:
    with closing(sqlite3.connect(database)) as connection:
        rows = connection.execute("SELECT name FROM pragma_table_info(?)", (table,))
        return {name for (name,) in rows}


def test_upgrade_from_an_empty_database_creates_every_model(database: Path) -> None:
    _upgrade()
    for table in Base.metadata.sorted_tables:
        assert _columns(database, table.name) == set(table.columns.keys())


def test_upgrade_keeps_an_existing_users_table(database: Path) -> None:
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            "CREATE TABLE users (id CHAR(32) PRIMARY KEY, email VARCHAR(255))"
        )
        connection.execute("INSERT INTO users VALUES ('1', 'grace@gmail.com')")
        connection.commit()

    _upgrade()

    with closing(sqlite3.connect(database)) as connection:
        assert connection.execute(
            "SELECT email, password_hash FROM users"
        ).fetchall() == [("grace@gmail.com", None)]


def test_upgrade_accepts_a_percent_sign_in_the_database_url(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A password with special characters is percent-encoded in the URL."""
    url = f"sqlite+aiosqlite:///{tmp_path}/p%40ss.db"
    monkeypatch.setattr(settings, "DATABASE_URL", url)
    _upgrade()
    assert "password_hash" in _columns(tmp_path / "p@ss.db", "users")
