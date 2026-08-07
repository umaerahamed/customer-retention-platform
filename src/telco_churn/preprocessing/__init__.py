"""Preprocessing package exports."""

from __future__ import annotations

from telco_churn.preprocessing.feature_registry import (
    FEATURE_REGISTRY,
    FeatureSpec,
    feature_rationales,
    list_feature_specs,
)
from telco_churn.preprocessing.features import FeatureEngineer, engineered_feature_names
from telco_churn.preprocessing.pipeline import (
    PreprocessingArtifacts,
    PreprocessingService,
    build_feature_pipeline,
)
from telco_churn.preprocessing.transformers import (
    ColumnDropper,
    DataFrameColumnTransformer,
    TotalChargesCleaner,
)

__all__ = [
    "FEATURE_REGISTRY",
    "ColumnDropper",
    "DataFrameColumnTransformer",
    "FeatureEngineer",
    "FeatureSpec",
    "PreprocessingArtifacts",
    "PreprocessingService",
    "TotalChargesCleaner",
    "build_feature_pipeline",
    "engineered_feature_names",
    "feature_rationales",
    "list_feature_specs",
]
