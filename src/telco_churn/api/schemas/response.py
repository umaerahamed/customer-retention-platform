from typing import Literal
from pydantic import BaseModel


class FeatureContribution(BaseModel):
    feature: str
    value: str
    impact: float
    direction: Literal["increases_risk", "decreases_risk"]
    constituent_count: int = 1


class PredictionResult(BaseModel):
    probability: float
    threshold: float
    predicted_class: Literal["Churn", "Retained"]
    shap_unit: Literal["log_odds"] = "log_odds"
    base_value: float
    total_shap_contribution: float
    top_factors: list[FeatureContribution]
    suggested_next_step: str
    model_version: str
    prediction_timestamp: str


class PredictionResponse(BaseModel):
    status: str = "success"
    request_id: str
    prediction: PredictionResult


class HealthResponse(BaseModel):
    status: str
    version: str
    model_loaded: bool
    explainer_loaded: bool


class ModelInfoResponse(BaseModel):
    model_version: str
    model_type: str
    optimal_threshold: float
    raw_features: int
    transformed_features: int


class EvaluationResponse(BaseModel):
    roc_auc: float
    accuracy: float
    precision: float
    recall: float
    f1: float
    optimal_threshold: float
    brier_score: float
    model_version: str
    evaluated_at: str
    total_dataset_rows: int
    train_rows: int
    test_rows: int
    methodology_note: str
