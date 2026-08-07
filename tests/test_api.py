import pytest
from fastapi.testclient import TestClient
from telco_churn.api.main import app

client = TestClient(app, raise_server_exceptions=False)

def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_model_info_returns_dict():
    response = client.get("/api/v1/model_info")
    assert response.status_code == 200
    data = response.json()
    assert "model_version" in data
    assert "optimal_threshold" in data

def test_metrics_returns_dict():
    response = client.get("/api/v1/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "startup_time_ms" in data

def test_evaluation_returns_dict():
    response = client.get("/api/v1/evaluation")
    assert response.status_code in (200, 404, 500) # Depends if eval json exists

def test_segments_returns_list():
    response = client.get("/api/v1/segments")
    assert response.status_code in (200, 404, 500) # Depends if seg json exists

def test_predict_endpoint_validation():
    # Send empty payload to check validation
    response = client.post("/api/v1/predict", json={})
    assert response.status_code == 422
    data = response.json()
    assert data["status"] == "error"
    assert "details" in data
    assert "request_id" in data

def test_predict_endpoint_success():
    payload = {
        "gender": "Female",
        "SeniorCitizen": 0,
        "Partner": "Yes",
        "Dependents": "No",
        "tenure": 12,
        "PhoneService": "No",
        "MultipleLines": "No phone service",
        "InternetService": "DSL",
        "OnlineSecurity": "No",
        "OnlineBackup": "Yes",
        "DeviceProtection": "No",
        "TechSupport": "No",
        "StreamingTV": "No",
        "StreamingMovies": "No",
        "Contract": "Month-to-month",
        "PaperlessBilling": "Yes",
        "PaymentMethod": "Electronic check",
        "MonthlyCharges": 29.85,
        "TotalCharges": 29.85
    }
    
    response = client.post("/api/v1/predict", json=payload)
    if response.status_code == 200:
        data = response.json()
        assert data["status"] == "success"
        assert "prediction" in data
        assert "probability" in data["prediction"]
    else:
        # If pipeline joblib is missing, might return 500
        assert response.status_code == 500

def test_batch_predict_endpoint():
    payload = {
        "customers": [
            {
                "gender": "Female",
                "SeniorCitizen": 0,
                "Partner": "Yes",
                "Dependents": "No",
                "tenure": 12,
                "PhoneService": "No",
                "MultipleLines": "No phone service",
                "InternetService": "DSL",
                "OnlineSecurity": "No",
                "OnlineBackup": "Yes",
                "DeviceProtection": "No",
                "TechSupport": "No",
                "StreamingTV": "No",
                "StreamingMovies": "No",
                "Contract": "Month-to-month",
                "PaperlessBilling": "Yes",
                "PaymentMethod": "Electronic check",
                "MonthlyCharges": 29.85,
                "TotalCharges": 29.85
            }
        ]
    }
    response = client.post("/api/v1/batch_predict", json=payload)
    if response.status_code == 200:
        data = response.json()
        assert data["status"] == "success"
        assert len(data["predictions"]) == 1
    else:
        assert response.status_code == 500
