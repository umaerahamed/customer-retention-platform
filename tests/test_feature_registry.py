"""Unit tests for feature registry rationales and FeatureEngineer."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from telco_churn.data.ingest import DataIngestor
from telco_churn.preprocessing.feature_registry import (
    FEATURE_REGISTRY,
    feature_rationales,
    list_feature_specs,
)
from telco_churn.preprocessing.features import FeatureEngineer


def test_every_registered_feature_has_business_rationale() -> None:
    specs = list_feature_specs()
    assert len(specs) >= 5
    for spec in specs:
        assert spec.name in FEATURE_REGISTRY
        assert isinstance(spec.rationale, str)
        assert len(spec.rationale.strip()) > 20
        assert spec.dependencies


def test_feature_rationales_mapping_complete() -> None:
    rationales = feature_rationales()
    assert set(rationales) == set(FEATURE_REGISTRY)


def test_feature_engineer_adds_registry_columns(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv).drop(columns=["Churn"])
    engineer = FeatureEngineer().fit(frame)
    out = engineer.transform(frame)
    for name in FEATURE_REGISTRY:
        assert name in out.columns


def test_feature_engineer_requires_dataframe() -> None:
    with pytest.raises(TypeError):
        FeatureEngineer().fit([[1, 2, 3]])


def test_is_month_to_month_signal(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    series = FEATURE_REGISTRY["is_month_to_month"].compute(frame)
    assert series.tolist() == [1, 0, 1]
