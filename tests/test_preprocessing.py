"""Unit tests for leakage-safe preprocessing pipeline service."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
import pytest
from sklearn.pipeline import Pipeline

from telco_churn.data.ingest import DataIngestor
from telco_churn.preprocessing.pipeline import (
    PreprocessingService,
    build_feature_pipeline,
)


@pytest.fixture
def large_telco_frame(fixtures_dir: Path) -> pd.DataFrame:
    path = fixtures_dir / "telco_sample_large.csv"
    return DataIngestor().load_csv(path)


def test_build_feature_pipeline_returns_sklearn_pipeline() -> None:
    pipeline = build_feature_pipeline()
    assert isinstance(pipeline, Pipeline)
    assert list(pipeline.named_steps) == [
        "clean_total_charges",
        "engineer_features",
        "drop_identifiers",
        "encode",
    ]


def test_preprocessing_service_persists_required_artifacts(
    large_telco_frame: pd.DataFrame,
    tmp_path: Path,
) -> None:
    service = PreprocessingService(
        processed_dir=tmp_path / "processed",
        models_dir=tmp_path / "models",
        test_size=0.25,
        random_state=42,
    )
    artifacts = service.run(large_telco_frame)

    assert artifacts.pipeline_path.is_file()
    assert artifacts.feature_names_path.is_file()
    assert artifacts.metadata_path.is_file()
    assert artifacts.train_path.is_file()
    assert artifacts.test_path.is_file()

    pipeline = joblib.load(artifacts.pipeline_path)
    assert isinstance(pipeline, Pipeline)

    feature_names = json.loads(artifacts.feature_names_path.read_text(encoding="utf-8"))
    assert feature_names == list(artifacts.feature_names)
    assert len(feature_names) == artifacts.n_features

    metadata = json.loads(artifacts.metadata_path.read_text(encoding="utf-8"))
    assert metadata["fitted_on"] == "train_split_only"
    assert metadata["random_state"] == 42
    assert "engineered_features" in metadata
    assert all("rationale" in item for item in metadata["engineered_features"])

    train = pd.read_csv(artifacts.train_path)
    test = pd.read_csv(artifacts.test_path)
    assert "Churn" in train.columns
    assert "Churn" in test.columns
    assert len(train) == artifacts.n_train
    assert len(test) == artifacts.n_test
    assert train.shape[1] == artifacts.n_features + 1


def test_pipeline_fit_on_train_only_transform_test(
    large_telco_frame: pd.DataFrame,
) -> None:
    y = large_telco_frame["Churn"].map({"Yes": 1, "No": 0})
    X = large_telco_frame.drop(columns=["Churn"])
    from sklearn.model_selection import train_test_split

    X_train, X_test, _, _ = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    pipeline = build_feature_pipeline()
    pipeline.fit(X_train)
    train_out = pipeline.transform(X_train)
    test_out = pipeline.transform(X_test)
    assert train_out.shape[1] == test_out.shape[1]
    assert train_out.shape[0] == len(X_train)
    assert test_out.shape[0] == len(X_test)


def test_no_target_in_transformed_features(large_telco_frame: pd.DataFrame) -> None:
    X = large_telco_frame.drop(columns=["Churn"])
    pipeline = build_feature_pipeline().fit(X)
    out = pipeline.transform(X)
    assert "Churn" not in out.columns
    assert "customerID" not in out.columns


def test_preprocessing_rejects_tiny_frames(telco_sample_csv: Path, tmp_path: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    service = PreprocessingService(
        processed_dir=tmp_path / "processed",
        models_dir=tmp_path / "models",
        test_size=0.2,
        random_state=42,
    )
    with pytest.raises(ValueError, match="at least 5 rows"):
        service.run(frame)
