"""Deployed environments log one JSON object per line, tracebacks included."""

import json
import logging
from collections.abc import Callable, Iterator
from typing import Any

import pytest
import structlog
from core.logging import configure_logging


@pytest.fixture
def start_logging(monkeypatch: pytest.MonkeyPatch) -> Iterator[Callable[[], None]]:
    """Return a function to call in the test, where pytest has set ``sys.stdout``."""
    previous = structlog.get_config()

    def start() -> None:
        # pytest puts its own handlers on the root logger.
        monkeypatch.setattr(logging.root, "handlers", [])
        configure_logging("prod")

    yield start
    structlog.configure(**previous)


def _entries(capsys: pytest.CaptureFixture[str]) -> list[dict[str, Any]]:
    return [json.loads(line) for line in capsys.readouterr().out.splitlines()]


@pytest.mark.parametrize(
    "logger",
    [
        structlog.stdlib.get_logger("app"),
        logging.getLogger("apscheduler"),
        logging.getLogger("uvicorn.error"),
    ],
    ids=["structlog", "standard library", "uvicorn"],
)
def test_exception_is_one_json_line(
    logger: structlog.stdlib.BoundLogger | logging.Logger,
    start_logging: Callable[[], None],
    capsys: pytest.CaptureFixture[str],
) -> None:
    start_logging()
    try:
        raise RuntimeError("boom")
    except RuntimeError:
        logger.exception("job failed")

    (entry,) = _entries(capsys)
    assert entry["event"] == "job failed"
    assert entry["level"] == "error"
    assert "RuntimeError: boom" in entry["exception"]


def test_fields_stay_at_the_top_level(
    start_logging: Callable[[], None], capsys: pytest.CaptureFixture[str]
) -> None:
    start_logging()
    with structlog.contextvars.bound_contextvars(request_id="r-1"):
        structlog.stdlib.get_logger("app").info("started", job="report")
        logging.getLogger("library").warning("slow", extra={"seconds": 3})

    ours, library = _entries(capsys)
    assert (ours["event"], ours["job"]) == ("started", "report")
    assert (library["event"], library["seconds"]) == ("slow", 3)
    assert ours["request_id"] == library["request_id"] == "r-1"
