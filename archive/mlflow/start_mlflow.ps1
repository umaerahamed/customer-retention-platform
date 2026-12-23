# Start the local MLflow Tracking Server
Write-Host "Starting MLflow Tracking Server on http://localhost:5000..."
mlflow ui --backend-store-uri sqlite:///mlruns.db --port 5000
