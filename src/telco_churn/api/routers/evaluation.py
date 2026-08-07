from fastapi import APIRouter, Depends
from telco_churn.api.schemas.response import EvaluationResponse
from telco_churn.api.services.evaluation_service import EvaluationService
from telco_churn.api.dependencies import get_evaluation_service

router = APIRouter(tags=["Reporting"])

@router.get("/evaluation", response_model=EvaluationResponse)
def get_evaluation(service: EvaluationService = Depends(get_evaluation_service)):
    """Retrieve model evaluation metrics and business ROI."""
    metrics = service.get_evaluation_metrics()
    return EvaluationResponse(metrics=metrics)
