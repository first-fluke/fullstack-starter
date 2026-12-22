"""Structured logging: JSON lines in deployed environments, colored text locally."""

import logging
import sys
from typing import Any

import structlog
from litestar.logging.config import StructlogEventFilter, StructLoggingConfig
from opentelemetry import trace
from structlog.stdlib import ProcessorFormatter


def add_trace_context(
    _logger: object, _method: str, event_dict: dict[str, Any]
) -> dict[str, Any]:
    """Add the active OpenTelemetry trace and span ids."""
    context = trace.get_current_span().get_span_context()
    if context.is_valid:
        event_dict["trace_id"] = trace.format_trace_id(context.trace_id)
        event_dict["span_id"] = trace.format_span_id(context.span_id)
    return event_dict


def configure_logging(project_env: str) -> StructLoggingConfig:
    """Render structlog and standard library records with one formatter.

    Pass the result to Litestar as ``logging_config``, so that
    ``request.logger`` goes the same way.
    """
    local = project_env == "local"
    shared: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
        add_trace_context,
    ]
    renderers: list[Any] = (
        [structlog.dev.ConsoleRenderer(colors=True)]
        if local
        else [
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ]
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        ProcessorFormatter(
            foreign_pre_chain=[
                *shared,
                structlog.stdlib.ExtraAdder(),
                StructlogEventFilter(["color_message"]),
            ],
            processors=[ProcessorFormatter.remove_processors_meta, *renderers],
        )
    )
    logging.basicConfig(
        handlers=[handler], level=logging.DEBUG if local else logging.INFO
    )
    for noisy in ("uvicorn.access", "httpx"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    # uvicorn prints plain text through its own handler. Use the one above.
    uvicorn = logging.getLogger("uvicorn")
    uvicorn.handlers.clear()
    uvicorn.propagate = True

    config = StructLoggingConfig(
        processors=[*shared, ProcessorFormatter.wrap_for_formatter],
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
    )
    config.configure()
    return config
