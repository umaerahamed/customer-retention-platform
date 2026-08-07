from fastapi import APIRouter, Depends
from telco_churn.api.schemas.request import PredictionRequest, BatchPredictionRequest
from telco_churn.api.schemas.response import PredictionResponse, BatchPredictionResponse
from telco_churn.api.services.prediction_service import PredictionService
from telco_churn.api.services.segmentation_service import SegmentationService
from telco_churn.api.dependencies import get_prediction_service, get_segmentation_service, get_request_id

router = APIRouter(tags=["Prediction"])

@router.post("/predict", response_model=PredictionResponse)
def predict_churn(
    request: PredictionRequest,
    req_id: str = Depends(get_request_id),
    service: PredictionService = Depends(get_prediction_service),
    segmentation_service: SegmentationService = Depends(get_segmentation_service)
):
    """Predict churn probability for a single customer."""
    result = service.predict(request, req_id, segmentation_service)
    return PredictionResponse(request_id=req_id, prediction=result)

@router.post("/batch_predict", response_model=BatchPredictionResponse)
def batch_predict_churn(
    request: BatchPredictionRequest,
    req_id: str = Depends(get_request_id),
    service: PredictionService = Depends(get_prediction_service),
    segmentation_service: SegmentationService = Depends(get_segmentation_service)
):
    """Predict churn probability for a batch of customers."""
    results = service.batch_predict(request.customers, req_id, segmentation_service)
    return BatchPredictionResponse(request_id=req_id, predictions=results)
