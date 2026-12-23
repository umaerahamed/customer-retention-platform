import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from telco_churn.api.main import app
from telco_churn.api.services.prediction_service import PredictionService


@pytest.fixture(scope="module")
def client():
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


BASELINE_PAYLOAD = {
    "gender": "Male",
    "SeniorCitizen": 0,
    "Partner": "Yes",
    "Dependents": "Yes",
    "tenure": 12,
    "PhoneService": "Yes",
    "MultipleLines": "No",
    "InternetService": "Fiber optic",
    "OnlineSecurity": "No",
    "OnlineBackup": "No",
    "DeviceProtection": "Yes",
    "TechSupport": "No",
    "StreamingTV": "Yes",
    "StreamingMovies": "Yes",
    "Contract": "Month-to-month",
    "PaperlessBilling": "Yes",
    "PaymentMethod": "Electronic check",
    "MonthlyCharges": 89.5,
    "TotalCharges": 1050.0,
}

LOW_RISK_PAYLOAD = {
    "gender": "Female",
    "SeniorCitizen": 0,
    "Partner": "Yes",
    "Dependents": "Yes",
    "tenure": 64,
    "PhoneService": "Yes",
    "MultipleLines": "Yes",
    "InternetService": "DSL",
    "OnlineSecurity": "Yes",
    "OnlineBackup": "Yes",
    "DeviceProtection": "Yes",
    "TechSupport": "Yes",
    "StreamingTV": "No",
    "StreamingMovies": "No",
    "Contract": "Two year",
    "PaperlessBilling": "No",
    "PaymentMethod": "Bank transfer (automatic)",
    "MonthlyCharges": 58.2,
    "TotalCharges": 3725.0,
}


def test_health_check(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["model_loaded"] is True
    assert data["explainer_loaded"] is True


def test_model_info(client):
    response = client.get("/api/v1/model_info")
    assert response.status_code == 200
    data = response.json()
    assert data["model_version"] == "2026-08-08T09:43:35Z"
    assert data["model_type"] == "GradientBoostingClassifier"
    assert data["raw_features"] == 19
    assert data["transformed_features"] == 57
    assert np.isclose(data["optimal_threshold"], 0.3462836128402705, atol=1e-9)


def test_evaluation_flat_response(client):
    response = client.get("/api/v1/evaluation")
    assert response.status_code == 200
    data = response.json()
    # Flat structure (not double-nested)
    assert "metrics" not in data
    assert np.isclose(data["roc_auc"], 0.8451574569221628, atol=1e-9)
    assert np.isclose(data["optimal_threshold"], 0.3462836128402705, atol=1e-9)
    assert data["total_dataset_rows"] == 7043
    assert data["test_rows"] == 1409
    assert "holdout" in data["methodology_note"].lower()


def test_predict_validation_rejects_empty_and_invalid_category(client):
    empty_res = client.post("/api/v1/predict", json={})
    assert empty_res.status_code == 422
    assert empty_res.json()["status"] == "error"

    bad_payload = dict(BASELINE_PAYLOAD, Contract="Invalid-Term")
    bad_res = client.post("/api/v1/predict", json=bad_payload)
    assert bad_res.status_code == 422

    neg_res = client.post("/api/v1/predict", json=dict(BASELINE_PAYLOAD, tenure=-5))
    assert neg_res.status_code == 422


def test_predict_matches_direct_model_and_baseline(client):
    response = client.post("/api/v1/predict", json=BASELINE_PAYLOAD)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    pred = body["prediction"]

    pipeline = joblib.load(Path("models/churn_pipeline.joblib"))
    direct_prob = float(pipeline.predict_proba(pd.DataFrame([BASELINE_PAYLOAD]))[0][1])

    assert np.isclose(pred["probability"], direct_prob, atol=1e-12)
    assert np.isclose(pred["probability"], 0.6315110717701137, atol=1e-9)
    assert np.isclose(pred["threshold"], 0.3462836128402705, atol=1e-9)
    assert pred["predicted_class"] == "Churn"
    assert pred["shap_unit"] == "log_odds"
    assert "customer_segment" not in pred
    assert "confidence_score" not in pred
    assert "discount" not in pred["suggested_next_step"].lower()

    # No duplicate Contract / is_month_to_month signal in grouped top_factors
    factor_names = [f["feature"] for f in pred["top_factors"]]
    assert len(factor_names) == len(set(factor_names))
    assert "Contract" in factor_names
    contract_factor = next(f for f in pred["top_factors"] if f["feature"] == "Contract")
    assert contract_factor["constituent_count"] == 4

    # Additive SHAP identity: sigmoid(base_value + total_shap_contribution) == probability
    margin = pred["base_value"] + pred["total_shap_contribution"]
    reconstructed_prob = 1.0 / (1.0 + np.exp(-margin))
    assert np.isclose(reconstructed_prob, pred["probability"], atol=1e-9)


def test_predict_low_risk_retained(client):
    response = client.post("/api/v1/predict", json=LOW_RISK_PAYLOAD)
    assert response.status_code == 200
    pred = response.json()["prediction"]
    assert pred["probability"] < pred["threshold"]
    assert pred["predicted_class"] == "Retained"


def test_missing_evaluation_artifact_fails_fast(tmp_path: Path):
    models_dir = tmp_path / "models"
    reports_dir = tmp_path / "reports"
    models_dir.mkdir()
    reports_dir.mkdir()
    # Copy only model file, omit evaluation_summary.json
    (models_dir / "churn_pipeline.joblib").write_bytes(
        Path("models/churn_pipeline.joblib").read_bytes()
    )
    with pytest.raises(FileNotFoundError, match="Evaluation summary artifact missing"):
        PredictionService(model_dir=models_dir, report_dir=reports_dir)


def test_corrupt_threshold_fails_fast(tmp_path: Path):
    models_dir = tmp_path / "models"
    reports_dir = tmp_path / "reports"
    models_dir.mkdir()
    reports_dir.mkdir()
    (models_dir / "churn_pipeline.joblib").write_bytes(
        Path("models/churn_pipeline.joblib").read_bytes()
    )
    (reports_dir / "evaluation_summary.json").write_text(
        json.dumps({"Model version": "v-test"}), encoding="utf-8"
    )
    with pytest.raises(RuntimeError, match="Optimal threshold"):
        PredictionService(model_dir=models_dir, report_dir=reports_dir)
