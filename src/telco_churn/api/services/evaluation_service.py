import json
from pathlib import Path
from telco_churn.api.middleware.logging import settings

class EvaluationService:
    def __init__(self):
        self.eval_path = Path(settings.report_dir) / "evaluation_summary.json"
        
    def get_evaluation_metrics(self) -> dict:
        if not self.eval_path.exists():
            raise FileNotFoundError("Evaluation metrics not found.")
            
        with self.eval_path.open() as f:
            data = json.load(f)
            
        metrics = {k: v for k, v in data.items() if k != "global_shap"}
        global_shap = data.get("global_shap", [])
        return {"metrics": metrics, "global_shap": global_shap}
