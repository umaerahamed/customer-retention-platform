from fastapi import APIRouter, Depends
from telco_churn.api.schemas.response import SegmentationResponse
from telco_churn.api.services.segmentation_service import SegmentationService
from telco_churn.api.dependencies import get_segmentation_service

router = APIRouter(tags=["Reporting"])

@router.get("/segments", response_model=SegmentationResponse)
def get_segments(service: SegmentationService = Depends(get_segmentation_service)):
    """Retrieve customer segmentation statistics and profiles."""
    segments = service.get_segments()
    return SegmentationResponse(segments=segments)
