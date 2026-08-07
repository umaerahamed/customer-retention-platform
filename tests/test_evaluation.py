"""Unit tests for the evaluation module."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import joblib

from telco_churn.config import EvaluationConfig, BusinessMetricsConfig
from telco_churn.evaluation.metrics import BusinessMetricsCalculator, optimize_threshold_f1
from telco_churn.evaluation.evaluator import ModelEvaluator


def test_business_metrics_calculator():
    config = BusinessMetricsConfig(arpu=50.0, offer_cost=10.0, offer_success_rate=0.30)
    calc = BusinessMetricsCalculator(config)
    
    y_true = np.array([1, 1, 0, 0])
    y_pred = np.array([1, 0, 1, 0])
    
    res = calc.calculate_roi(y_true, y_pred)
    assert res["targeted_customers"] == 2
    assert res["true_churners_targeted"] == 1
    assert res["cost_of_intervention"] == 20.0
    assert res["revenue_saved"] == 15.0
    assert res["net_savings"] == -5.0


def test_optimize_threshold_f1():
    y_true = np.array([0, 0, 1, 1])
    y_probs = np.array([0.1, 0.4, 0.35, 0.8])
    
    threshold, f1 = optimize_threshold_f1(y_true, y_probs)
    assert threshold > 0.0
    assert f1 > 0.0


@pytest.fixture
def mock_pipeline_path(tmp_path: Path):
    pipeline = Pipeline([
        ("preprocessing", StandardScaler()),
        ("model", LogisticRegression())
    ])
    X = np.array([[1], [2], [3], [4]])
    y = np.array([0, 1, 0, 1])
    pipeline.fit(X, y)
    
    p = tmp_path / "churn_pipeline.joblib"
    joblib.dump(pipeline, p)
    return p


@mock.patch("telco_churn.evaluation.evaluator.DataIngestor")
def test_evaluator(mock_ingestor_class, mock_pipeline_path, tmp_path: Path):
    mock_ingestor = mock_ingestor_class.return_value
    mock_df = pd.DataFrame({
        "feature1": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "Churn": ["No", "Yes", "No", "Yes", "No", "Yes", "No", "Yes", "No", "Yes"]
    })
    mock_ingestor.load_csv.return_value = mock_df
    
    config = EvaluationConfig(
        business_metrics=BusinessMetricsConfig(arpu=50.0, offer_cost=10.0, offer_success_rate=0.30),
        shap_sample_size=10,
        shap_local_samples=1
    )
    
    reports_dir = tmp_path / "reports"
    evaluator = ModelEvaluator(
        config=config,
        pipeline_path=mock_pipeline_path,
        reports_dir=reports_dir,
        raw_data_path=tmp_path / "dummy.csv",
        test_size=0.4,
        random_state=42
    )
    
    evaluator.evaluate()
    
    # Check outputs
    assert (reports_dir / "evaluation_summary.json").is_file()
    assert (reports_dir / "confusion_matrix.json").is_file()
    assert (reports_dir / "performance_metrics.json").is_file()
    assert (reports_dir / "model_report.md").is_file()
    
    from telco_churn.evaluation.plots import HAS_PLOTLY
    if HAS_PLOTLY:
        assert (reports_dir / "figures" / "roc_curve.html").is_file()
        assert (reports_dir / "figures" / "pr_curve.html").is_file()
        assert (reports_dir / "figures" / "confusion_matrix.html").is_file()
        assert (reports_dir / "figures" / "calibration_curve.html").is_file()
    
    if (reports_dir / "shap_local_explanations.json").exists():
        with (reports_dir / "shap_local_explanations.json").open() as f:
            local_exp = json.load(f)
            assert "highest_risk" in local_exp
            assert "lowest_risk" in local_exp


def test_inference_reproducibility(mock_pipeline_path):
    # Load pipeline twice
    pipeline1 = joblib.load(mock_pipeline_path)
    pipeline2 = joblib.load(mock_pipeline_path)
    
    # Dummy data
    X_test = pd.DataFrame({
        "feature1": [1, 2, 3, 4, 5]
    })
    
    preds1 = pipeline1.predict(X_test)
    preds2 = pipeline2.predict(X_test)
    
    probs1 = pipeline1.predict_proba(X_test)
    probs2 = pipeline2.predict_proba(X_test)
    
    np.testing.assert_array_equal(preds1, preds2)
    np.testing.assert_array_almost_equal(probs1, probs2)
