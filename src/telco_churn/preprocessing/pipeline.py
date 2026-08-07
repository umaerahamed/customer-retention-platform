"""Preprocessing pipeline assembly and train-only fit orchestration."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from telco_churn.data.schema import ID_COLUMN, TARGET_COLUMN
from telco_churn.logging_config import get_logger
from telco_churn.preprocessing.feature_registry import feature_rationales, list_feature_specs
from telco_churn.preprocessing.features import FeatureEngineer
from telco_churn.preprocessing.transformers import (
    ColumnDropper,
    DataFrameColumnTransformer,
    TotalChargesCleaner,
)

logger = get_logger(__name__)

BASE_NUMERIC_FEATURES: tuple[str, ...] = (
    "SeniorCitizen",
    "tenure",
    "MonthlyCharges",
    "TotalCharges",
)

BASE_CATEGORICAL_FEATURES: tuple[str, ...] = (
    "gender",
    "Partner",
    "Dependents",
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "Contract",
    "PaperlessBilling",
    "PaymentMethod",
)


@dataclass(frozen=True)
class PreprocessingArtifacts:
    """Paths and metadata produced by a preprocessing run."""

    pipeline_path: Path
    feature_names_path: Path
    metadata_path: Path
    train_path: Path
    test_path: Path
    n_train: int
    n_test: int
    n_features: int
    feature_names: tuple[str, ...]


def build_feature_pipeline() -> Pipeline:
    """Construct the end-to-end sklearn preprocessing Pipeline.

    Stages:
    1. Clean TotalCharges blanks
    2. Engineer registered business features (row-wise; no target leakage)
    3. Drop identifier column
    4. Impute / scale / one-hot using statistics from the fitted split only
    """
    engineered = list_feature_specs()
    numeric = BASE_NUMERIC_FEATURES + tuple(
        spec.name for spec in engineered if spec.kind == "numeric"
    )
    binary = tuple(spec.name for spec in engineered if spec.kind == "binary")
    categorical = BASE_CATEGORICAL_FEATURES + tuple(
        spec.name for spec in engineered if spec.kind == "categorical"
    )

    return Pipeline(
        steps=[
            ("clean_total_charges", TotalChargesCleaner(column="TotalCharges")),
            ("engineer_features", FeatureEngineer()),
            ("drop_identifiers", ColumnDropper(columns=[ID_COLUMN])),
            (
                "encode",
                DataFrameColumnTransformer(
                    numeric_features=numeric,
                    categorical_features=categorical,
                    binary_features=binary,
                ),
            ),
        ]
    )


class PreprocessingService:
    """Split data, fit preprocessing on train only, persist artifacts."""

    def __init__(
        self,
        *,
        processed_dir: Path,
        models_dir: Path,
        test_size: float,
        random_state: int,
        stratify_column: str = TARGET_COLUMN,
        train_filename: str = "train.csv",
        test_filename: str = "test.csv",
        pipeline_filename: str = "feature_pipeline.joblib",
        feature_names_filename: str = "feature_names.json",
        metadata_filename: str = "pipeline_metadata.json",
    ) -> None:
        self._processed_dir = processed_dir
        self._models_dir = models_dir
        self._test_size = test_size
        self._random_state = random_state
        self._stratify_column = stratify_column
        self._train_filename = train_filename
        self._test_filename = test_filename
        self._pipeline_filename = pipeline_filename
        self._feature_names_filename = feature_names_filename
        self._metadata_filename = metadata_filename

    def run(self, frame: pd.DataFrame) -> PreprocessingArtifacts:
        """Execute leakage-safe preprocessing and write artifacts to disk."""
        self._validate_frame(frame)
        features, target = self._split_xy(frame)

        X_train, X_test, y_train, y_test = train_test_split(
            features,
            target,
            test_size=self._test_size,
            random_state=self._random_state,
            stratify=target,
        )
        logger.info(
            "Stratified split complete: train=%s test=%s (test_size=%s, seed=%s)",
            len(X_train),
            len(X_test),
            self._test_size,
            self._random_state,
        )

        pipeline = build_feature_pipeline()
        # Fit exclusively on the training split to prevent leakage.
        pipeline.fit(X_train, y_train)
        logger.info("Feature pipeline fitted on training split only")

        X_train_processed = pipeline.transform(X_train)
        X_test_processed = pipeline.transform(X_test)
        feature_names = self._extract_feature_names(pipeline)

        train_df = self._combine_xy(X_train_processed, y_train, feature_names)
        test_df = self._combine_xy(X_test_processed, y_test, feature_names)

        self._processed_dir.mkdir(parents=True, exist_ok=True)
        self._models_dir.mkdir(parents=True, exist_ok=True)

        train_path = self._processed_dir / self._train_filename
        test_path = self._processed_dir / self._test_filename
        pipeline_path = self._models_dir / self._pipeline_filename
        feature_names_path = self._models_dir / self._feature_names_filename
        metadata_path = self._models_dir / self._metadata_filename

        train_df.to_csv(train_path, index=False)
        test_df.to_csv(test_path, index=False)
        joblib.dump(pipeline, pipeline_path)
        feature_names_path.write_text(
            json.dumps(list(feature_names), indent=2),
            encoding="utf-8",
        )
        metadata = self._build_metadata(
            feature_names=feature_names,
            n_train=len(train_df),
            n_test=len(test_df),
        )
        metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

        logger.info(
            "Persisted preprocessing artifacts: pipeline=%s features=%s metadata=%s",
            pipeline_path,
            feature_names_path,
            metadata_path,
        )
        return PreprocessingArtifacts(
            pipeline_path=pipeline_path,
            feature_names_path=feature_names_path,
            metadata_path=metadata_path,
            train_path=train_path,
            test_path=test_path,
            n_train=len(train_df),
            n_test=len(test_df),
            n_features=len(feature_names),
            feature_names=feature_names,
        )

    def _validate_frame(self, frame: pd.DataFrame) -> None:
        if self._stratify_column not in frame.columns:
            raise ValueError(f"Missing stratify column: {self._stratify_column}")
        if TARGET_COLUMN not in frame.columns:
            raise ValueError(f"Missing target column: {TARGET_COLUMN}")
        if len(frame) < 5:
            raise ValueError("Need at least 5 rows to create a stratified train/test split")

    def _split_xy(self, frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
        target = frame[TARGET_COLUMN].map({"Yes": 1, "No": 0})
        if target.isna().any():
            raise ValueError("Target contains values other than Yes/No")
        features = frame.drop(columns=[TARGET_COLUMN])
        return features, target.astype(int)

    def _combine_xy(
        self,
        features: pd.DataFrame,
        target: pd.Series,
        feature_names: tuple[str, ...],
    ) -> pd.DataFrame:
        out = features.copy()
        out.columns = list(feature_names)
        out[TARGET_COLUMN] = target.to_numpy()
        return out

    def _extract_feature_names(self, pipeline: Pipeline) -> tuple[str, ...]:
        encoder = pipeline.named_steps["encode"]
        names = encoder.get_feature_names_out()
        return tuple(str(name) for name in names)

    def _build_metadata(
        self,
        *,
        feature_names: tuple[str, ...],
        n_train: int,
        n_test: int,
    ) -> dict[str, Any]:
        return {
            "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "random_state": self._random_state,
            "test_size": self._test_size,
            "stratify_column": self._stratify_column,
            "fitted_on": "train_split_only",
            "n_train_rows": n_train,
            "n_test_rows": n_test,
            "n_output_features": len(feature_names),
            "engineered_features": [
                {
                    "name": spec.name,
                    "kind": spec.kind,
                    "rationale": spec.rationale,
                    "dependencies": list(spec.dependencies),
                }
                for spec in list_feature_specs()
            ],
            "feature_rationales": feature_rationales(),
            "artifacts": {
                "feature_pipeline": self._pipeline_filename,
                "feature_names": self._feature_names_filename,
                "pipeline_metadata": self._metadata_filename,
                "train": self._train_filename,
                "test": self._test_filename,
            },
        }
