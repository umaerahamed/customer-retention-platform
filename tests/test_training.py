"""Unit tests for the training module."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from telco_churn.config import TrainingConfig
from telco_churn.training.factory import ModelFactory
from telco_churn.training.trainer import ModelTrainer


@pytest.fixture
def mock_training_config():
    return TrainingConfig(
        cv_folds=2,
        n_iter=1,
        random_state=42,
        scoring_metric="accuracy",
        enabled_models=("logistic_regression",),
        search_spaces={
            "logistic_regression": {"C": [1.0]}
        }
    )

@pytest.fixture
def mock_feature_pipeline():
    pipeline = Pipeline([("scaler", StandardScaler())])
    X = pd.DataFrame({"feature1": [1, 2, 3, 4], "feature2": [1, 0, 1, 0]})
    pipeline.fit(X)
    return pipeline

@pytest.fixture
def mock_metadata(tmp_path: Path):
    meta_path = tmp_path / "pipeline_metadata.json"
    with meta_path.open("w") as f:
        json.dump({"feature_names": ["feature1", "feature2"]}, f)
    return meta_path


def test_model_factory_get_estimator():
    estimator = ModelFactory.get_estimator("logistic_regression", 42)
    assert isinstance(estimator, LogisticRegression)
    assert estimator.random_state == 42


def test_model_factory_unsupported():
    with pytest.raises(ValueError, match="Unsupported model"):
        ModelFactory.get_estimator("unknown_model", 42)


def test_model_trainer(mock_training_config, mock_feature_pipeline, mock_metadata, tmp_path: Path):
    X_train = pd.DataFrame({"feature1": [0.1, 0.2, 0.3, 0.4], "feature2": [1, 0, 1, 0]})
    y_train = pd.Series([0, 1, 0, 1])
    
    models_dir = tmp_path / "models"
    reports_dir = tmp_path / "reports"
    models_dir.mkdir()
    reports_dir.mkdir()
    
    # Write feature_names.json to models_dir for feature importance logic
    with (models_dir / "feature_names.json").open("w") as f:
        json.dump(["feature1", "feature2"], f)
    
    trainer = ModelTrainer(
        config=mock_training_config, 
        models_dir=models_dir,
        reports_dir=reports_dir,
        feature_pipeline=mock_feature_pipeline,
        metadata_path=mock_metadata
    )
    
    best_model_name = trainer.train_all(X_train, y_train)
    
    assert best_model_name == "logistic_regression"
    
    # Verify artifacts
    assert (models_dir / "logistic_regression.joblib").is_file()
    assert (models_dir / "best_model.joblib").is_file()
    assert (models_dir / "churn_pipeline.joblib").is_file()
    assert (models_dir / "churn_pipeline_metadata.json").is_file()
    
    assert (reports_dir / "model_comparison.csv").is_file()
    assert (reports_dir / "best_hyperparameters.json").is_file()
    assert (reports_dir / "feature_importance.csv").is_file()
    
    # Verify the deployed pipeline performs prediction without refitting
    pipeline = joblib.load(models_dir / "churn_pipeline.joblib")
    assert "preprocessing" in pipeline.named_steps
    assert "model" in pipeline.named_steps
    
    # This should succeed without NotFittedError
    preds = pipeline.predict(X_train)
    assert len(preds) == 4


def test_model_trainer_no_models(mock_training_config, mock_feature_pipeline, mock_metadata, tmp_path: Path):
    config = TrainingConfig(
        cv_folds=2, n_iter=1, random_state=42, scoring_metric="accuracy",
        enabled_models=(), search_spaces={}
    )
    trainer = ModelTrainer(
        config=config, 
        models_dir=tmp_path,
        reports_dir=tmp_path,
        feature_pipeline=mock_feature_pipeline,
        metadata_path=mock_metadata
    )
    X_train = pd.DataFrame({"f1": [1, 2]})
    y_train = pd.Series([0, 1])
    
    with pytest.raises(RuntimeError, match="No models were successfully trained"):
        trainer.train_all(X_train, y_train)
