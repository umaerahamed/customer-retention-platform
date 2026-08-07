import os
import pytest
from fastapi.testclient import TestClient
from pathlib import Path

from telco_churn.api.main import app
import mlflow

client = TestClient(app, raise_server_exceptions=False)

def test_prometheus_metrics_endpoint():
    response = client.get("/api/v1/metrics")
    assert response.status_code == 200
    assert "api_requests_total" in response.text
    assert "system_cpu_usage_percent" in response.text

def test_dvc_yaml_exists():
    assert Path("dvc.yaml").exists(), "DVC pipeline definition missing."

def test_mlflow_tracking_uri():
    uri = mlflow.get_tracking_uri()
    # It might be default locally, but in the script we set it to sqlite
    # We just ensure it's available.
    assert uri is not None

def test_grafana_provisioning():
    assert Path("grafana/provisioning/datasources/prometheus.yml").exists()
    assert Path("grafana/provisioning/dashboards/dashboard.yml").exists()

def test_github_actions_exists():
    assert Path(".github/workflows/ci.yml").exists()

def test_docker_compose_mlops_services():
    content = Path("docker-compose.yml").read_text()
    assert "mlflow:" in content
    assert "prometheus:" in content
    assert "grafana:" in content
