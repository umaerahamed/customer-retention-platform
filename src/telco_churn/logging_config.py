"""Centralized logging configuration for the telco churn package."""

from __future__ import annotations

import logging
import sys
from typing import TextIO


DEFAULT_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DEFAULT_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(
    level: int | str = logging.INFO,
    *,
    log_format: str = DEFAULT_LOG_FORMAT,
    date_format: str = DEFAULT_DATE_FORMAT,
    stream: TextIO | None = None,
) -> None:
    """Configure root logging once for CLIs, apps, and notebooks.

    Parameters
    ----------
    level:
        Logging level name or numeric level.
    log_format:
        Log record format string.
    date_format:
        Timestamp format string.
    stream:
        Output stream; defaults to ``sys.stderr``.
    """
    resolved_level = _resolve_level(level)
    root_logger = logging.getLogger()

    if root_logger.handlers:
        root_logger.setLevel(resolved_level)
        for handler in root_logger.handlers:
            handler.setLevel(resolved_level)
            handler.setFormatter(logging.Formatter(log_format, datefmt=date_format))
        return

    handler = logging.StreamHandler(stream if stream is not None else sys.stderr)
    handler.setLevel(resolved_level)
    handler.setFormatter(logging.Formatter(log_format, datefmt=date_format))

    root_logger.setLevel(resolved_level)
    root_logger.addHandler(handler)
    root_logger.propagate = False

    logging.getLogger("telco_churn").debug("Logging configured at level %s", resolved_level)


def get_logger(name: str) -> logging.Logger:
    """Return a module logger under the ``telco_churn`` namespace.

    Parameters
    ----------
    name:
        Logger name, typically ``__name__``.

    Returns
    -------
    logging.Logger
        Configured logger instance.
    """
    return logging.getLogger(name)


def _resolve_level(level: int | str) -> int:
    """Convert a level name or int into a logging level."""
    if isinstance(level, int):
        return level
    resolved = logging.getLevelNamesMapping().get(level.upper())
    if resolved is None:
        raise ValueError(f"Unknown logging level: {level!r}")
    return resolved
