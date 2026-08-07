from typing import Any
from pydantic import BaseModel

class PredictionResult(BaseModel):
    probability: float
    predicted_class: str
    confidence_score: float
    customer_segment: str
    top_factors: list[dict[str, Any]]
    recommendation: str
    model_version: str
    prediction_timestamp: str

class PredictionResponse(BaseModel):
    status: str = "success"
    request_id: str
    prediction: PredictionResult

class BatchPredictionResponse(BaseModel):
    status: str = "success"
    request_id: str
    predictions: list[PredictionResult]

class HealthResponse(BaseModel):
    status: str
    version: str

class MetricsResponse(BaseModel):
    startup_time_ms: float
    average_prediction_latency_ms: float
    throughput_rows_per_sec: float

class ModelInfoResponse(BaseModel):
    model_version: str
    optimal_threshold: float
    
class SegmentationResponse(BaseModel):
    segments: list[dict[str, Any]]

class EvaluationResponse(BaseModel):
    metrics: dict[str, Any]
    global_shap: list[dict[str, Any]] = []
