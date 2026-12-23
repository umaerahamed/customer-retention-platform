#!/usr/bin/env python3
"""CLI: run model evaluation (Phase 6)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from telco_churn.config import ConfigurationError, load_config
from telco_churn.logging_config import get_logger, setup_logging
from telco_churn.evaluation.evaluator import ModelEvaluator

logger = get_logger(__name__)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Phase 6 model evaluation and business impact analysis."
    )
    parser.add_argument("--config", type=Path, default=None)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        config = load_config(args.config)
        setup_logging(level=config.logging.level, log_format=config.logging.format)
        
        pipeline_path = config.paths.models_dir / "churn_pipeline.joblib"
        if not pipeline_path.is_file():
            logger.error("Pipeline artifact not found at %s. Please run Phase 5 first.", pipeline_path)
            return 1
            
        evaluator = ModelEvaluator(
            config=config.evaluation,
            pipeline_path=pipeline_path,
            reports_dir=config.paths.reports_dir,
            raw_data_path=config.paths.raw_data_path,
            test_size=config.split.test_size,
            random_state=config.split.random_state,
            mlflow_config=config.mlflow
        )
        evaluator.evaluate()
        
        return 0
    except (ConfigurationError, ValueError, RuntimeError, FileNotFoundError) as exc:
        setup_logging(level="ERROR")
        logger.error("%s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
