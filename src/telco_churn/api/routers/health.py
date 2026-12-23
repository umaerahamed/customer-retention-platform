from fastapi import APIRouter, Depends
from telco_churn.api.dependencies import get_prediction_service
from telco_churn.api.schemas.response import HealthResponse, ModelInfoResponse
from telco_churn.api.services.prediction_service import PredictionService

router = APIRouter(tags=["System"])


@router.get("/health", response_model=HealthResponse)
def health_check(service: PredictionService = Depends(get_prediction_service)):
    """Check API health status and artifact readiness."""
    return HealthResponse(
        status="healthy" if service.is_ready else "degraded",
        version="2.0.0",
        model_loaded=service._model is not None,
        explainer_loaded=service._explainer is not None,
    )


@router.get("/model_info", response_model=ModelInfoResponse)
def model_info(service: PredictionService = Depends(get_prediction_service)):
    """Retrieve currently active model version, type, and classification threshold."""
    return service.get_model_info()
