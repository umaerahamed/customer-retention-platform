#!/usr/bin/env python3
"""CLI: run customer segmentation (Phase 7)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from telco_churn.config import ConfigurationError, load_config
from telco_churn.logging_config import get_logger, setup_logging
from telco_churn.segmentation.cluster import SegmentationOrchestrator

logger = get_logger(__name__)

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Phase 7 customer segmentation.")
    parser.add_argument("--config", type=Path, default=None)
    return parser.parse_args(argv)

def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        config = load_config(args.config)
        setup_logging(level=config.logging.level, log_format=config.logging.format)
        
        feature_pipeline_path = config.paths.models_dir / "feature_pipeline.joblib"
        if not feature_pipeline_path.is_file():
            logger.error("Feature pipeline not found. Please run Phase 4 first.")
            return 1
            
        orchestrator = SegmentationOrchestrator(
            config=config.segmentation,
            feature_pipeline_path=feature_pipeline_path,
            raw_data_path=config.paths.raw_data_path,
            models_dir=config.paths.models_dir,
            reports_dir=config.paths.reports_dir
        )
        orchestrator.run()
        
        return 0
    except (ConfigurationError, ValueError, RuntimeError, FileNotFoundError) as exc:
        setup_logging(level="ERROR")
        logger.error("%s", exc)
        return 1

if __name__ == "__main__":
    sys.exit(main())
