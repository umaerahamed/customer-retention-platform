#!/usr/bin/env python3
"""CLI: download the Telco churn dataset via configured DataSource adapters."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from telco_churn.config import ConfigurationError, load_config
from telco_churn.data.download import acquire_raw_dataset
from telco_churn.data.ingest import DataIngestor
from telco_churn.exceptions import DataAcquisitionError, DataIngestionError
from telco_churn.logging_config import get_logger, setup_logging

logger = get_logger(__name__)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Download the IBM Telco Customer Churn dataset using the configured "
            "DataSource chain (public CSV, then optional Kaggle fallback)."
        )
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path to configs/config.yaml (defaults to repository configs/config.yaml)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Re-download even if the raw CSV already exists",
    )
    parser.add_argument(
        "--skip-ingest-check",
        action="store_true",
        help="Skip loading the CSV after download",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        config = load_config(args.config)
        setup_logging(level=config.logging.level, log_format=config.logging.format)
        path = acquire_raw_dataset(config, overwrite=args.overwrite)
        logger.info("Raw dataset available at %s", path)

        if not args.skip_ingest_check:
            frame = DataIngestor().load_csv(path)
            logger.info(
                "Ingest check passed: %s rows, %s columns",
                len(frame),
                frame.shape[1],
            )
        return 0
    except (ConfigurationError, DataAcquisitionError, DataIngestionError, ValueError) as exc:
        setup_logging(level="ERROR")
        logger.error("%s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
