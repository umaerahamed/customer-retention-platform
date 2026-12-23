from fastapi import APIRouter, Depends
from telco_churn.api.dependencies import get_evaluation_service
from telco_churn.api.schemas.response import EvaluationResponse
from telco_churn.api.services.evaluation_service import EvaluationService

router = APIRouter(tags=["Evaluation"])


@router.get("/evaluation", response_model=EvaluationResponse)
def get_evaluation(service: EvaluationService = Depends(get_evaluation_service)):
    """Retrieve flat holdout evaluation metrics and methodology caveats."""
    return service.get_evaluation_metrics()
