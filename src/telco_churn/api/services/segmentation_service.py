import json
import joblib
import pandas as pd
from pathlib import Path
from telco_churn.api.middleware.logging import settings

class SegmentationService:
    def __init__(self):
        self.seg_path = Path(settings.report_dir) / "segment_statistics.json"
        self.model_path = Path(settings.model_dir) / "customer_segmentation.joblib"
        self.preprocessor_path = Path(settings.model_dir) / "feature_pipeline.joblib"
        self._model = None
        self._preprocessor = None
        self._load_models()
        
    def _load_models(self):
        if self.model_path.exists() and self.preprocessor_path.exists():
            self._model = joblib.load(self.model_path)
            self._preprocessor = joblib.load(self.preprocessor_path)

    def get_segments(self) -> list[dict]:
        if not self.seg_path.exists():
            raise FileNotFoundError("Segmentation statistics not found.")
            
        with self.seg_path.open() as f:
            return json.load(f)
            
    def predict_segment(self, df: pd.DataFrame) -> str:
        if not self._model or not self._preprocessor:
            return "Unknown Segment"
            
        try:
            X_transformed = self._preprocessor.transform(df)
            cluster_id = self._model.predict(X_transformed)[0]
            segments = self.get_segments()
            for seg in segments:
                if seg["cluster"] == cluster_id:
                    return seg["name"]
            return f"Cluster {cluster_id}"
        except Exception:
            return "Unknown Segment"
