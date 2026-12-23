#!/usr/bin/env python3
"""CLI: run model training (Phase 5)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from telco_churn.config import ConfigurationError, load_config
from telco_churn.logging_config import get_logger, setup_logging
from telco_churn.training.trainer import ModelTrainer

logger = get_logger(__name__)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Phase 5 model training and hyperparameter tuning."
    )
    parser.add_argument("--config", type=Path, default=None)
    parser.add_argument(
        "--train-data",
        type=Path,
        default=None,
        help="Optional processed train CSV override",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        config = load_config(args.config)
        setup_logging(level=config.logging.level, log_format=config.logging.format)
        
        train_csv = args.train_data or (config.paths.processed_dir / "train.csv")
        
        if not train_csv.is_file():
            logger.error("Training data not found at %s. Did you run preprocessing (Phase 4)?", train_csv)
            return 1
            
        logger.info("Loading training data from %s", train_csv)
        df = pd.read_csv(train_csv)
        
        if config.split.stratify_column not in df.columns:
            logger.error("Target column '%s' not found in training data.", config.split.stratify_column)
            return 1
            
        X_train = df.drop(columns=[config.split.stratify_column])
        y_train = df[config.split.stratify_column]
        
        import joblib
        pipeline_path = config.paths.models_dir / "feature_pipeline.joblib"
        if not pipeline_path.is_file():
            logger.error("Feature pipeline not found at %s.", pipeline_path)
            return 1
            
        feature_pipeline = joblib.load(pipeline_path)
        
        metadata_path = config.paths.models_dir / "pipeline_metadata.json"
        
        trainer = ModelTrainer(
            config=config.training, 
            models_dir=config.paths.models_dir,
            reports_dir=config.paths.reports_dir,
            feature_pipeline=feature_pipeline,
            metadata_path=metadata_path,
            mlflow_config=config.mlflow
        )
        best_model_name = trainer.train_all(X_train, y_train)
        
        logger.info("Training complete. Champion model: %s", best_model_name)
        
        return 0
    except (ConfigurationError, ValueError, RuntimeError, FileNotFoundError) as exc:
        setup_logging(level="ERROR")
        logger.error("%s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
