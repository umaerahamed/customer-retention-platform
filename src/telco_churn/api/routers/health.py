from fastapi import APIRouter, Depends
from telco_churn.api.schemas.response import HealthResponse, ModelInfoResponse
from telco_churn.api.services.prediction_service import PredictionService
from telco_churn.api.dependencies import get_prediction_service

router = APIRouter(tags=["System"])

@router.get("/health", response_model=HealthResponse)
def health_check():
    """Check API health status."""
    return {"status": "healthy", "version": "1.0.0"}

@router.get("/model_info", response_model=ModelInfoResponse)
def model_info(service: PredictionService = Depends(get_prediction_service)):
    """Retrieve currently active model version and threshold."""
    return service.get_model_info()
