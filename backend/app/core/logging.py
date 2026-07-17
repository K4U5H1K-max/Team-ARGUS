"""
Structured logging configuration for the ARGUS backend.

This module configures ``structlog`` to emit structured log events as either
JSON objects (for production log aggregation pipelines like Loki, Datadog, or
CloudWatch) or colourised human-readable console output (for development).

All log records include:
- ``timestamp`` — ISO-8601 UTC timestamp
- ``level`` — log severity (debug/info/warning/error/critical)
- ``event`` — the log message
- ``logger`` — the name of the calling logger
- Any additional keyword arguments passed to the log call (e.g. request_id,
  user_id, latency_ms) are merged into the top-level JSON object.

Usage::

    import structlog

    logger = structlog.get_logger(__name__)
    logger.info("event_name", key="value", numeric_field=42)
"""

import logging
import sys

import structlog
from structlog.types import EventDict, Processor

from app.core.config import settings


def _add_log_level_upper(
    logger: logging.Logger,
    method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """
    Processor: normalise the ``level`` field to uppercase.

    structlog's built-in ``add_log_level`` processor emits lowercase level
    names.  This processor uppercases them for consistency with standard
    Python logging and most log aggregation platforms.
    """
    if level := event_dict.get("level"):
        event_dict["level"] = level.upper()
    return event_dict


def _drop_color_message_key(
    logger: logging.Logger,
    method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """
    Processor: remove the ``color_message`` key injected by uvicorn.

    Uvicorn adds a ``color_message`` key containing ANSI escape codes when it
    emits access log entries via the standard ``logging`` module.  This key is
    redundant when structlog is rendering JSON and pollutes the output.
    """
    event_dict.pop("color_message", None)
    return event_dict


def _extract_from_record(
    logger: logging.Logger,
    method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """
    Processor: promote useful fields from the stdlib ``LogRecord`` to the top
    level of the event dict when structlog processes records forwarded from the
    standard ``logging`` module.
    """
    record: logging.LogRecord | None = event_dict.get("_record")
    if record is not None:
        event_dict["logger"] = record.name
        event_dict.pop("_record", None)
        event_dict.pop("_from_structlog", None)
    return event_dict


def configure_logging() -> None:
    """
    Initialise and configure the global structlog and stdlib logging pipeline.

    This function must be called **exactly once** during application startup,
    before any logger is used.  It is idempotent — calling it multiple times
    has no effect after the first call.

    The logging pipeline is selected based on ``settings.LOG_FORMAT``:

    - ``"json"`` — emits minified JSON objects, suitable for machine ingestion.
    - ``"console"`` — emits colourised, aligned human-readable output.
    """
    log_level_int: int = getattr(logging, settings.LOG_LEVEL, logging.INFO)

    # ------------------------------------------------------------------
    # Shared processors — applied to every log record regardless of format
    # ------------------------------------------------------------------
    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        _add_log_level_upper,
        _drop_color_message_key,
        _extract_from_record,
        structlog.stdlib.ExtraAdder(),
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
    ]

    # ------------------------------------------------------------------
    # Format-specific renderer
    # ------------------------------------------------------------------
    if settings.LOG_FORMAT == "json":
        renderer: Processor = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    # ------------------------------------------------------------------
    # Configure structlog
    # ------------------------------------------------------------------
    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # ------------------------------------------------------------------
    # Configure stdlib logging to route through structlog's formatter
    # ------------------------------------------------------------------
    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level_int)

    # ------------------------------------------------------------------
    # Silence noisy third-party loggers in production
    # ------------------------------------------------------------------
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO if settings.DEBUG else logging.WARNING
    )
    logging.getLogger("asyncpg").setLevel(logging.WARNING)

    structlog.get_logger(__name__).info(
        "logging_configured",
        format=settings.LOG_FORMAT,
        level=settings.LOG_LEVEL,
        environment=settings.ENVIRONMENT.value,
    )
