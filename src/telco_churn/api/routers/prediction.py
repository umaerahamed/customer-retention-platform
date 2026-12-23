from fastapi import APIRouter, Depends
from telco_churn.api.dependencies import get_prediction_service, get_request_id
from telco_churn.api.schemas.request import PredictionRequest
from telco_churn.api.schemas.response import PredictionResponse
from telco_churn.api.services.prediction_service import PredictionService

router = APIRouter(tags=["Prediction"])


@router.post("/predict", response_model=PredictionResponse)
def predict_churn(
    request: PredictionRequest,
    req_id: str = Depends(get_request_id),
    service: PredictionService = Depends(get_prediction_service),
):
    """Predict churn probability and grouped SHAP contributions for one customer."""
    result = service.predict(request, req_id)
    return PredictionResponse(request_id=req_id, prediction=result)
