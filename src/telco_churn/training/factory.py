"""Model factory for instantiating untuned estimators."""

from __future__ import annotations

from typing import Any
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

try:
    from xgboost import XGBClassifier
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False


class ModelFactory:
    """Creates base estimator instances for training."""

    @staticmethod
    def is_available(model_name: str) -> bool:
        """Check if a model is available to be instantiated."""
        if model_name == "xgboost":
            return HAS_XGBOOST
        return True

    @staticmethod
    def get_estimator(model_name: str, random_state: int) -> Any:
        """Get an uninitialized sklearn-compatible estimator."""
        if model_name == "logistic_regression":
            return LogisticRegression(random_state=random_state, solver="liblinear")
        elif model_name == "random_forest":
            return RandomForestClassifier(random_state=random_state)
        elif model_name == "gradient_boosting":
            return GradientBoostingClassifier(random_state=random_state)
        elif model_name == "xgboost":
            if not HAS_XGBOOST:
                raise RuntimeError("XGBoost is not installed but was requested.")
            # Use logloss to avoid deprecation warnings, but evaluation will still use ROC-AUC in GridSearchCV
            return XGBClassifier(random_state=random_state, eval_metric="logloss")
        else:
            raise ValueError(f"Unsupported model: {model_name}")
