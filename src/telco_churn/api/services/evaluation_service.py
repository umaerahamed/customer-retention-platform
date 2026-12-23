import json
from pathlib import Path
from typing import Any

from telco_churn.api.middleware.logging import settings


class EvaluationService:
    """Serves verified evaluation metrics from saved offline evaluation artifacts."""

    def __init__(self, model_dir: Path | None = None, report_dir: Path | None = None) -> None:
        self.model_dir = Path(model_dir or settings.model_dir)
        self.report_dir = Path(report_dir or settings.report_dir)
        self.eval_path = self.report_dir / "evaluation_summary.json"
        self.meta_path = self.model_dir / "pipeline_metadata.json"

    def get_evaluation_metrics(self) -> dict[str, Any]:
        if not self.eval_path.is_file():
            raise FileNotFoundError(f"Evaluation metrics not found: {self.eval_path}")

        with self.eval_path.open(encoding="utf-8") as f:
            data = json.load(f)

        train_rows = 5634
        test_rows = 1409
        if self.meta_path.is_file():
            with self.meta_path.open(encoding="utf-8") as mf:
                meta = json.load(mf)
                train_rows = int(meta.get("n_train_rows", train_rows))
                test_rows = int(meta.get("n_test_rows", test_rows))

        return {
            "roc_auc": float(data["ROC-AUC"]),
            "accuracy": float(data["Accuracy"]),
            "precision": float(data["Precision"]),
            "recall": float(data["Recall"]),
            "f1": float(data["F1"]),
            "optimal_threshold": float(data["Optimal threshold"]),
            "brier_score": float(data["Calibration score"]),
            "model_version": str(data.get("Model version", "unknown")),
            "evaluated_at": str(data.get("Timestamp", "unknown")),
            "total_dataset_rows": train_rows + test_rows,
            "train_rows": train_rows,
            "test_rows": test_rows,
            "methodology_note": (
                "Metrics were measured on the 20% stratified holdout split (1,409 rows) of the "
                "public IBM Telco dataset (7,043 rows). Because the optimal classification threshold "
                "(0.3463) was selected to maximize F1 on this same holdout split, threshold-dependent "
                "metrics (accuracy, precision, recall, F1) are not an independent validation on "
                "unseen production data."
            ),
        }
