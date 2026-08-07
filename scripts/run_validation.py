#!/usr/bin/env python3
"""CLI: validate the raw Telco churn dataset (entrypoint only)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from telco_churn.config import ConfigurationError, load_config
from telco_churn.data.validation_pipeline import ValidationPipeline
from telco_churn.exceptions import DataIngestionError
from telco_churn.logging_config import get_logger, setup_logging

logger = get_logger(__name__)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate the IBM Telco Customer Churn raw dataset."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path to configs/config.yaml",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help="Optional CSV path override (defaults to configured raw dataset path)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        config = load_config(args.config)
        setup_logging(level=config.logging.level, log_format=config.logging.format)
        csv_path = args.input or config.paths.raw_data_path
        result = ValidationPipeline.from_config(config).run(csv_path)
        return 0 if result.is_valid else 1
    except (ConfigurationError, DataIngestionError, ValueError, FileNotFoundError) as exc:
        setup_logging(level="ERROR")
        logger.error("%s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
