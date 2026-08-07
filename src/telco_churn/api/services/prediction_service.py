import time
import datetime
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from telco_churn.api.middleware.logging import settings, pred_logger
from telco_churn.api.schemas.request import PredictionRequest
from telco_churn.api.schemas.response import PredictionResult
from telco_churn.api.services.segmentation_service import SegmentationService

class PredictionService:
    def __init__(self):
        self.model_path = Path(settings.model_dir) / "churn_pipeline.joblib"
        self.eval_path = Path(settings.report_dir) / "evaluation_summary.json"
        self._model = None
        self._explainer = None
        self._threshold = 0.5
        self._version = "unknown"
        self._load_model()
        
    def _load_model(self):
        if self.model_path.exists():
            self._model = joblib.load(self.model_path)
            try:
                import shap
                classifier = self._model.named_steps["model"]
                self._explainer = shap.TreeExplainer(classifier)
            except Exception as e:
                pred_logger.warning("Could not initialize SHAP explainer: %s", str(e))
                self._explainer = None
            
        import json
        if self.eval_path.exists():
            with self.eval_path.open() as f:
                data = json.load(f)
                self._threshold = data.get("Optimal threshold", 0.5)
                self._version = data.get("Model version", "unknown")
                
    def get_model_info(self):
        return {
            "model_version": self._version,
            "optimal_threshold": self._threshold
        }
        
    def _interpret_prediction(self, prob: float) -> tuple[str, str, float]:
        confidence = abs(prob - self._threshold) / max(self._threshold, 1 - self._threshold)
        if prob >= self._threshold * 1.5:
            return "Churn", "Immediate intervention: Offer 20% discount on 1-year upgrade.", confidence
        elif prob >= self._threshold:
            return "Churn", "Proactive retention: Reach out for feedback and offer premium add-on trial.", confidence
        return "Retained", "Monitor: Maintain standard communication.", confidence

    def _get_shap_factors(self, df: pd.DataFrame) -> list[dict]:
        if not self._explainer or not self._model:
            return []
        try:
            preprocessor = self._model.named_steps["preprocessing"]
            X_transformed = preprocessor.transform(df)
            
            sv = self._explainer.shap_values(X_transformed)
            if isinstance(sv, list):
                sv = sv[1]
                
            contributions = sv[0]
            try:
                feature_names = preprocessor.get_feature_names_out()
            except Exception:
                # Fallback to feature_names.json if exists, else generic
                fn_path = Path(settings.model_dir) / "feature_names.json"
                if fn_path.exists():
                    import json
                    with fn_path.open() as f:
                        feature_names = json.load(f)
                else:
                    feature_names = [f"feature_{i}" for i in range(len(contributions))]
            
            top_indices = np.argsort(np.abs(contributions))[::-1][:5]
            return [
                {"name": feature_names[i].replace("cat__", "").replace("num__", ""), "impact": float(contributions[i]), "type": "positive" if contributions[i] > 0 else "negative"}
                for i in top_indices
            ]
        except Exception as e:
            pred_logger.error("SHAP explanation failed: %s", str(e))
            return []

    def predict(self, req: PredictionRequest, request_id: str, segmentation_service: SegmentationService) -> PredictionResult:
        start = time.time()
        
        if not self._model:
            raise RuntimeError("Model pipeline not loaded.")
            
        df = pd.DataFrame([req.model_dump()])
        prob = float(self._model.predict_proba(df)[0][1])
        
        pred_class, action, confidence = self._interpret_prediction(prob)
        segment = segmentation_service.predict_segment(df)
        top_factors = self._get_shap_factors(df)
        
        latency = (time.time() - start) * 1000
        
        from telco_churn.api.metrics_registry import PREDICTION_COUNT, PREDICTION_PROBABILITY
        PREDICTION_COUNT.labels(model_version=self._version, risk_level=pred_class).inc()
        PREDICTION_PROBABILITY.labels(model_version=self._version).observe(prob)
        
        pred_logger.info(
            "Prediction generated",
            extra={
                "request_id": request_id,
                "model_version": self._version,
                "latency_ms": latency,
                "probability": prob,
                "predicted_class": pred_class
            }
        )
        
        return PredictionResult(
            probability=prob,
            predicted_class=pred_class,
            confidence_score=confidence,
            customer_segment=segment,
            top_factors=top_factors,
            recommendation=action,
            model_version=self._version,
            prediction_timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
        )
        
    def batch_predict(self, reqs: list[PredictionRequest], request_id: str, segmentation_service: SegmentationService) -> list[PredictionResult]:
        # For simplicity, loops over single predict logic (can be optimized for pure batch)
        return [self.predict(r, request_id, segmentation_service) for r in reqs]
