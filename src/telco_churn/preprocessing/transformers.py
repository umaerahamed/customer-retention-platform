"""Independently testable custom sklearn transformers for preprocessing."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from telco_churn.logging_config import get_logger

logger = get_logger(__name__)


class TotalChargesCleaner(BaseEstimator, TransformerMixin):
    """Convert blank ``TotalCharges`` values to numeric NaN.

    IBM Telco stores TotalCharges as strings with blanks for brand-new
    customers (tenure 0). Cleaning must happen before numeric imputation.
    """

    def __init__(self, column: str = "TotalCharges") -> None:
        self.column = column

    def fit(self, X: pd.DataFrame, y: Any = None) -> TotalChargesCleaner:
        frame = _require_dataframe(X)
        if self.column not in frame.columns:
            raise ValueError(f"Column {self.column!r} not found for TotalChargesCleaner")
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        frame = _require_dataframe(X).copy()
        raw = frame[self.column]
        as_str = raw.astype(str).str.strip()
        blank = raw.isna() | as_str.eq("") | as_str.eq("nan")
        cleaned = pd.to_numeric(as_str.where(~blank, other=np.nan), errors="coerce")
        frame[self.column] = cleaned
        logger.debug(
            "TotalChargesCleaner coerced %s blank/invalid values",
            int(blank.sum()),
        )
        return frame


class ColumnDropper(BaseEstimator, TransformerMixin):
    """Drop identifier / leakage columns from the modeling matrix."""

    def __init__(self, columns: list[str] | tuple[str, ...] | None = None) -> None:
        self.columns = list(columns or [])

    def fit(self, X: pd.DataFrame, y: Any = None) -> ColumnDropper:
        _require_dataframe(X)
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        frame = _require_dataframe(X)
        drop_cols = [col for col in self.columns if col in frame.columns]
        return frame.drop(columns=drop_cols)


class DataFrameColumnTransformer(BaseEstimator, TransformerMixin):
    """Fit numeric/categorical preprocessing using columns present at fit time.

    Fitting occurs only on the provided ``X`` (training split when called from
    the preprocessing service), preventing leakage of test-set statistics into
    imputers, scalers, and one-hot category levels.
    """

    def __init__(
        self,
        *,
        numeric_features: tuple[str, ...] | None = None,
        categorical_features: tuple[str, ...] | None = None,
        binary_features: tuple[str, ...] | None = None,
    ) -> None:
        self.numeric_features = numeric_features
        self.categorical_features = categorical_features
        self.binary_features = binary_features
        self.column_transformer_: ColumnTransformer | None = None
        self.feature_names_out_: list[str] = []

    def fit(self, X: pd.DataFrame, y: Any = None) -> DataFrameColumnTransformer:
        frame = _require_dataframe(X)
        numeric, categorical, binary = self._resolve_columns(frame)
        transformers: list[tuple[str, Pipeline | str, list[str]]] = []

        if numeric:
            transformers.append(
                (
                    "numeric",
                    Pipeline(
                        steps=[
                            ("imputer", SimpleImputer(strategy="median")),
                            ("scaler", StandardScaler()),
                        ]
                    ),
                    numeric,
                )
            )
        if binary:
            transformers.append(
                (
                    "binary",
                    Pipeline(
                        steps=[
                            ("imputer", SimpleImputer(strategy="most_frequent")),
                        ]
                    ),
                    binary,
                )
            )
        if categorical:
            transformers.append(
                (
                    "categorical",
                    Pipeline(
                        steps=[
                            ("imputer", SimpleImputer(strategy="most_frequent")),
                            (
                                "onehot",
                                OneHotEncoder(
                                    handle_unknown="ignore",
                                    sparse_output=False,
                                ),
                            ),
                        ]
                    ),
                    categorical,
                )
            )

        if not transformers:
            raise ValueError("No features available for DataFrameColumnTransformer")

        self.column_transformer_ = ColumnTransformer(
            transformers=transformers,
            remainder="drop",
            verbose_feature_names_out=False,
        )
        self.column_transformer_.fit(frame, y)
        self.feature_names_out_ = list(self.column_transformer_.get_feature_names_out())
        logger.info(
            "Fitted column transformer with %s output features "
            "(numeric=%s binary=%s categorical=%s)",
            len(self.feature_names_out_),
            len(numeric),
            len(binary),
            len(categorical),
        )
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        if self.column_transformer_ is None:
            raise RuntimeError("DataFrameColumnTransformer must be fitted before transform")
        frame = _require_dataframe(X)
        matrix = self.column_transformer_.transform(frame)
        return pd.DataFrame(matrix, columns=self.feature_names_out_, index=frame.index)

    def get_feature_names_out(self, input_features: Any = None) -> np.ndarray:
        if not self.feature_names_out_:
            raise RuntimeError("Transformer is not fitted")
        return np.asarray(self.feature_names_out_, dtype=object)

    def _resolve_columns(
        self,
        frame: pd.DataFrame,
    ) -> tuple[list[str], list[str], list[str]]:
        numeric = [
            col
            for col in (self.numeric_features or ())
            if col in frame.columns
        ]
        categorical = [
            col
            for col in (self.categorical_features or ())
            if col in frame.columns
        ]
        binary = [
            col
            for col in (self.binary_features or ())
            if col in frame.columns
        ]
        return numeric, categorical, binary


def _require_dataframe(X: Any) -> pd.DataFrame:
    if not isinstance(X, pd.DataFrame):
        raise TypeError(f"Expected pandas DataFrame, got {type(X)!r}")
    return X
