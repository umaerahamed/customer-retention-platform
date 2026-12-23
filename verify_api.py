import json
import sys
import requests

base_url = "http://127.0.0.1:8000/api/v1"

endpoints = [
    ("GET", "/"),
    ("GET", "/health"),
    ("GET", "/model_info"),
    ("GET", "/evaluation"),
]

payload = {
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

for method, path in endpoints:
    print(f"\n--- Testing {method} {path} ---")
    res = requests.request(method, base_url + path, timeout=10)
    print(f"Status: {res.status_code}")
    res.raise_for_status()
    print(json.dumps(res.json(), indent=2))

print("\n--- Testing POST /predict ---")
res = requests.post(base_url + "/predict", json=payload, timeout=10)
print(f"Status: {res.status_code}")
res.raise_for_status()
data = res.json()
print(json.dumps(data, indent=2))

expected_prob = 0.6315110717701137
actual_prob = data["prediction"]["probability"]
assert abs(actual_prob - expected_prob) < 1e-9, f"Expected {expected_prob}, got {actual_prob}"
assert data["prediction"]["predicted_class"] == "Churn"
print("\nBaseline verification passed!")
sys.exit(0)
