import requests
import json

base_url = "http://127.0.0.1:8000/api/v1"

endpoints = [
    ("GET", "/"),
    ("GET", "/health"),
    ("GET", "/model_info"),
    ("GET", "/metrics"),
    ("GET", "/evaluation"),
    ("GET", "/segments"),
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
    "TotalCharges": 1050.0
}

for method, path in endpoints:
    print(f"\n--- Testing {method} {path} ---")
    res = requests.request(method, base_url + path)
    print(f"Status: {res.status_code}")
    if res.status_code == 200:
        try:
            print(json.dumps(res.json(), indent=2)[:300] + ("..." if len(json.dumps(res.json())) > 300 else ""))
        except:
            print("Content:", res.text[:200])

print(f"\n--- Testing POST /predict ---")
res = requests.post(base_url + "/predict", json=payload)
print(f"Status: {res.status_code}")
print(json.dumps(res.json(), indent=2)[:500])

print(f"\n--- Testing POST /batch_predict ---")
res = requests.post(base_url + "/batch_predict", json=[payload, payload])
print(f"Status: {res.status_code}")
print(json.dumps(res.json(), indent=2)[:500])
