"""Feature-engineering transformer backed by ``feature_registry``."""

from __future__ import annotations

from typing import Any

import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

from telco_churn.logging_config import get_logger
from telco_churn.preprocessing.feature_registry import (
    FEATURE_REGISTRY,
    FeatureSpec,
    list_feature_specs,
)

logger = get_logger(__name__)


class FeatureEngineer(BaseEstimator, TransformerMixin):
    """Apply registered engineered features as row-wise transforms.

    This transformer does not learn from the training distribution (no
    target leakage). It only validates required dependencies at ``fit`` time.
    Feature engineering logic is separated from scaling/encoding preprocessing.
    """

    def __init__(self, feature_names: tuple[str, ...] | None = None) -> None:
        names = feature_names or tuple(FEATURE_REGISTRY.keys())
        missing = [name for name in names if name not in FEATURE_REGISTRY]
        if missing:
            raise ValueError(f"Unknown features in registry request: {missing}")
        self.feature_names = tuple(names)

    def fit(self, X: pd.DataFrame, y: Any = None) -> FeatureEngineer:
        frame = self._as_dataframe(X)
        for spec in self._selected_specs():
            missing = [col for col in spec.dependencies if col not in frame.columns]
            if missing:
                raise ValueError(
                    f"Feature {spec.name!r} missing dependencies: {missing}"
                )
        logger.info(
            "Fitted FeatureEngineer with %s registered features",
            len(self.feature_names),
        )
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        frame = self._as_dataframe(X).copy()
        for spec in self._selected_specs():
            frame[spec.name] = spec.compute(frame)
            logger.debug("Engineered feature %s (%s)", spec.name, spec.kind)
        return frame

    def get_feature_specs(self) -> tuple[FeatureSpec, ...]:
        """Return specs that this engineer will emit."""
        return self._selected_specs()

    def _selected_specs(self) -> tuple[FeatureSpec, ...]:
        return tuple(FEATURE_REGISTRY[name] for name in self.feature_names)

    @staticmethod
    def _as_dataframe(X: pd.DataFrame | Any) -> pd.DataFrame:
        if isinstance(X, pd.DataFrame):
            return X
        raise TypeError("FeatureEngineer requires a pandas DataFrame input")


def engineered_feature_names() -> tuple[str, ...]:
    """Convenience accessor for all registry feature names."""
    return tuple(spec.name for spec in list_feature_specs())
