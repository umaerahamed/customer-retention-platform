"""Smoke tests for Phase 1 repository bootstrap."""

from __future__ import annotations

import logging

from telco_churn import __version__
from telco_churn.interfaces import ExecutiveAssistantPort
from telco_churn.logging_config import get_logger, setup_logging


def test_package_version_is_set() -> None:
    assert __version__ == "0.1.0"


def test_setup_logging_configures_root_logger() -> None:
    setup_logging(level="INFO")
    root = logging.getLogger()
    assert root.level == logging.INFO
    assert root.handlers


def test_get_logger_returns_named_logger() -> None:
    logger = get_logger("telco_churn.tests.smoke")
    assert logger.name == "telco_churn.tests.smoke"


def test_executive_assistant_port_is_runtime_checkable() -> None:
    assert issubclass(ExecutiveAssistantPort, object)
