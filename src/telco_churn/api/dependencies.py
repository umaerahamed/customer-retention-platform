from fastapi import Request
from telco_churn.api.services.evaluation_service import EvaluationService
from telco_churn.api.services.prediction_service import PredictionService


def get_prediction_service(request: Request) -> PredictionService:
    return request.app.state.prediction_service


def get_evaluation_service(request: Request) -> EvaluationService:
    return request.app.state.evaluation_service


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")
