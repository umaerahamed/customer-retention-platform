#!/usr/bin/env python3
"""CLI: run preprocessing / feature engineering (entrypoint only)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from telco_churn.config import ConfigurationError, load_config
from telco_churn.data.ingest import DataIngestor
from telco_churn.exceptions import DataIngestionError
from telco_churn.logging_config import get_logger, setup_logging
from telco_churn.preprocessing.pipeline import PreprocessingService

logger = get_logger(__name__)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Fit the Telco feature pipeline on the training split only and "
            "persist processed datasets plus pipeline artifacts."
        )
    )
    parser.add_argument("--config", type=Path, default=None)
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help="Optional CSV override (defaults to configured raw dataset)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        config = load_config(args.config)
        setup_logging(level=config.logging.level, log_format=config.logging.format)
        csv_path = args.input or config.paths.raw_data_path
        frame = DataIngestor().load_csv(csv_path)
        artifacts = PreprocessingService(
            processed_dir=config.paths.processed_dir,
            models_dir=config.paths.models_dir,
            test_size=config.split.test_size,
            random_state=config.split.random_state,
            stratify_column=config.split.stratify_column,
        ).run(frame)
        logger.info(
            "Preprocessing complete: train=%s test=%s features=%s",
            artifacts.n_train,
            artifacts.n_test,
            artifacts.n_features,
        )
        return 0
    except (ConfigurationError, DataIngestionError, ValueError, FileNotFoundError) as exc:
        setup_logging(level="ERROR")
        logger.error("%s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
