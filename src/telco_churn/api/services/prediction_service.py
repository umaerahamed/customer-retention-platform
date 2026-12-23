import datetime
import json
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from telco_churn.api.middleware.logging import pred_logger, settings
from telco_churn.api.schemas.request import PredictionRequest
from telco_churn.api.schemas.response import FeatureContribution, PredictionResult


def _group_name_for_feature(raw_name: str) -> str:
    """Map an encoded pipeline feature name to a unified, non-duplicate group name."""
    name = raw_name.replace("cat__", "").replace("num__", "")

    if name == "is_month_to_month" or name.startswith("Contract_"):
        return "Contract"
    if name == "tenure" or name.startswith("tenure_bucket_"):
        return "Tenure"
    if name == "has_fiber" or name.startswith("InternetService_"):
        return "Internet Service"
    if name == "uses_autopay" or name.startswith("PaymentMethod_"):
        return "Payment Method"

    prefix_groups = (
        ("OnlineSecurity_", "Online Security"),
        ("TechSupport_", "Tech Support"),
        ("OnlineBackup_", "Online Backup"),
        ("DeviceProtection_", "Device Protection"),
        ("StreamingTV_", "Streaming TV"),
        ("StreamingMovies_", "Streaming Movies"),
        ("MultipleLines_", "Multiple Lines"),
        ("PhoneService_", "Phone Service"),
        ("PaperlessBilling_", "Paperless Billing"),
        ("gender_", "Gender"),
        ("Partner_", "Partner"),
        ("Dependents_", "Dependents"),
    )
    for prefix, label in prefix_groups:
        if name.startswith(prefix):
            return label

    exact_groups = {
        "SeniorCitizen": "Senior Citizen",
        "MonthlyCharges": "Monthly Charges",
        "TotalCharges": "Total Charges",
        "avg_charge_intensity": "Avg. Spend Intensity",
        "num_optional_services": "Optional Add-ons Count",
        "household_size_signal": "Household Ties",
        "support_security_stack": "Security & Support Stack",
        "has_streaming_bundle": "Streaming Bundle",
    }
    return exact_groups.get(name, name)


def _display_value_for_group(group: str, req: PredictionRequest) -> str:
    """Format the customer's actual input value for a grouped feature."""
    optional_cols = (
        req.OnlineSecurity,
        req.OnlineBackup,
        req.DeviceProtection,
        req.TechSupport,
        req.StreamingTV,
        req.StreamingMovies,
        req.MultipleLines,
    )
    support_cols = (req.OnlineSecurity, req.TechSupport, req.DeviceProtection)

    mapping = {
        "Contract": req.Contract,
        "Tenure": f"{req.tenure} months",
        "Internet Service": req.InternetService,
        "Payment Method": req.PaymentMethod,
        "Online Security": req.OnlineSecurity,
        "Tech Support": req.TechSupport,
        "Online Backup": req.OnlineBackup,
        "Device Protection": req.DeviceProtection,
        "Streaming TV": req.StreamingTV,
        "Streaming Movies": req.StreamingMovies,
        "Multiple Lines": req.MultipleLines,
        "Phone Service": req.PhoneService,
        "Paperless Billing": req.PaperlessBilling,
        "Gender": req.gender,
        "Partner": req.Partner,
        "Dependents": req.Dependents,
        "Senior Citizen": "Yes" if req.SeniorCitizen == 1 else "No",
        "Monthly Charges": f"${req.MonthlyCharges:.2f}",
        "Total Charges": f"${req.TotalCharges:.2f}",
        "Avg. Spend Intensity": (
            f"${(req.TotalCharges / req.tenure if req.tenure > 0 else req.MonthlyCharges):.2f}/mo"
        ),
        "Optional Add-ons Count": f"{sum(v == 'Yes' for v in optional_cols)} of 7 active",
        "Household Ties": (
            f"{int(req.Partner == 'Yes') + int(req.Dependents == 'Yes')} of 2 (Partner/Dependents)"
        ),
        "Security & Support Stack": f"{sum(v == 'Yes' for v in support_cols)} of 3 active",
        "Streaming Bundle": (
            "Yes"
            if (req.StreamingTV == "Yes" or req.StreamingMovies == "Yes")
            else "No"
        ),
    }
    return mapping.get(group, "N/A")


class PredictionService:
    """Loads the trained churn pipeline + SHAP explainer once and serves predictions."""

    def __init__(self, model_dir: Path | None = None, report_dir: Path | None = None) -> None:
        self.model_dir = Path(model_dir or settings.model_dir)
        self.report_dir = Path(report_dir or settings.report_dir)
        self.model_path = self.model_dir / "churn_pipeline.joblib"
        self.eval_path = self.report_dir / "evaluation_summary.json"
        self.feature_names_path = self.model_dir / "feature_names.json"

        self._model: Any = None
        self._explainer: Any = None
        self._threshold: float | None = None
        self._version: str = ""
        self._model_type: str = "unknown"
        self._feature_names: list[str] = []
        self._feature_groups: list[str] = []
        self._base_value: float = 0.0

        self._load_artifacts()

    def _load_artifacts(self) -> None:
        if not self.model_path.is_file():
            raise FileNotFoundError(f"Model pipeline artifact missing: {self.model_path}")
        if not self.eval_path.is_file():
            raise FileNotFoundError(
                f"Evaluation summary artifact missing (required for classification threshold): {self.eval_path}"
            )

        with self.eval_path.open(encoding="utf-8") as f:
            eval_data = json.load(f)

        threshold = eval_data.get("Optimal threshold")
        if not isinstance(threshold, (int, float)) or not (0.0 < float(threshold) < 1.0):
            raise RuntimeError(
                f"Invalid or missing 'Optimal threshold' in {self.eval_path}; refusing silent fallback."
            )

        self._threshold = float(threshold)
        self._version = str(eval_data.get("Model version") or "unknown")
        self._model = joblib.load(self.model_path)

        classifier = self._model.named_steps["model"]
        preprocessor = self._model.named_steps["preprocessing"]
        self._model_type = type(classifier).__name__

        # Extract encoded feature names once at startup (avoiding Pipeline.get_feature_names_out bug)
        if hasattr(preprocessor, "named_steps") and "encode" in preprocessor.named_steps:
            self._feature_names = [
                str(n) for n in preprocessor.named_steps["encode"].get_feature_names_out()
            ]
        elif self.feature_names_path.is_file():
            with self.feature_names_path.open(encoding="utf-8") as f:
                self._feature_names = [str(n) for n in json.load(f)]
        else:
            raise RuntimeError("Could not resolve transformed feature names for SHAP explainability.")

        self._feature_groups = [_group_name_for_feature(name) for name in self._feature_names]

        import shap

        self._explainer = shap.TreeExplainer(classifier)
        expected = self._explainer.expected_value
        self._base_value = float(expected[0]) if hasattr(expected, "__len__") else float(expected)

    @property
    def is_ready(self) -> bool:
        return (
            self._model is not None
            and self._explainer is not None
            and self._threshold is not None
        )

    def get_model_info(self) -> dict[str, Any]:
        if not self.is_ready or self._threshold is None:
            raise RuntimeError("PredictionService is not initialized.")
        return {
            "model_version": self._version,
            "model_type": self._model_type,
            "optimal_threshold": self._threshold,
            "raw_features": 19,
            "transformed_features": len(self._feature_names),
        }

    def _classify(self, prob: float) -> tuple[str, str]:
        assert self._threshold is not None
        if prob >= self._threshold * 1.5:
            return (
                "Churn",
                "High priority for account review: verify billing/contract expectations and consider proactive outreach.",
            )
        if prob >= self._threshold:
            return (
                "Churn",
                "Elevated churn score above cutoff: schedule a routine check-in to review service satisfaction and plan fit.",
            )
        return (
            "Retained",
            "Below churn cutoff: maintain standard customer communication and periodic account monitoring.",
        )

    def _explain_grouped(
        self, df: pd.DataFrame, req: PredictionRequest, top_k: int = 6
    ) -> tuple[list[FeatureContribution], float]:
        preprocessor = self._model.named_steps["preprocessing"]
        X_transformed = preprocessor.transform(df)

        sv = self._explainer.shap_values(X_transformed)
        if isinstance(sv, list):
            sv = sv[1]
        contributions = np.asarray(sv[0], dtype=float)

        grouped_totals: dict[str, float] = {}
        grouped_counts: dict[str, int] = {}
        for group_name, val in zip(self._feature_groups, contributions):
            grouped_totals[group_name] = grouped_totals.get(group_name, 0.0) + float(val)
            grouped_counts[group_name] = grouped_counts.get(group_name, 0) + 1

        total_shap = float(np.sum(contributions))
        sorted_groups = sorted(
            grouped_totals.items(), key=lambda kv: abs(kv[1]), reverse=True
        )[:top_k]

        factors = [
            FeatureContribution(
                feature=group,
                value=_display_value_for_group(group, req),
                impact=impact,
                direction="increases_risk" if impact >= 0 else "decreases_risk",
                constituent_count=grouped_counts[group],
            )
            for group, impact in sorted_groups
        ]
        return factors, total_shap

    def predict(self, req: PredictionRequest, request_id: str) -> PredictionResult:
        if not self.is_ready or self._threshold is None:
            raise RuntimeError("Model pipeline or explainer is not loaded.")

        start = time.perf_counter()
        df = pd.DataFrame([req.model_dump()])
        prob = float(self._model.predict_proba(df)[0][1])

        predicted_class, next_step = self._classify(prob)
        top_factors, total_shap = self._explain_grouped(df, req)
        latency_ms = (time.perf_counter() - start) * 1000.0

        pred_logger.info(
            "Prediction generated | latency_ms=%.2f prob=%.6f class=%s",
            latency_ms,
            prob,
            predicted_class,
            extra={"request_id": request_id},
        )

        return PredictionResult(
            probability=prob,
            threshold=self._threshold,
            predicted_class=predicted_class,
            shap_unit="log_odds",
            base_value=self._base_value,
            total_shap_contribution=total_shap,
            top_factors=top_factors,
            suggested_next_step=next_step,
            model_version=self._version,
            prediction_timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        )
