from fastapi import APIRouter, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from telco_churn.api.metrics_registry import update_system_metrics

router = APIRouter(tags=["System"])

@router.get("/metrics")
def get_metrics():
    """Expose Prometheus metrics."""
    update_system_metrics()
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
