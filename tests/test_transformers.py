"""Unit tests for custom preprocessing transformers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from telco_churn.data.ingest import DataIngestor
from telco_churn.preprocessing.transformers import (
    ColumnDropper,
    DataFrameColumnTransformer,
    TotalChargesCleaner,
)


def test_total_charges_cleaner_converts_blanks(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    frame["TotalCharges"] = frame["TotalCharges"].astype(object)
    frame.loc[0, "TotalCharges"] = " "
    cleaned = TotalChargesCleaner().fit(frame).transform(frame)
    assert pd.isna(cleaned.loc[0, "TotalCharges"])
    assert cleaned["TotalCharges"].dtype.kind in {"f", "i"}


def test_column_dropper_removes_identifiers(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    out = ColumnDropper(columns=["customerID", "Churn"]).fit(frame).transform(frame)
    assert "customerID" not in out.columns
    assert "Churn" not in out.columns
    assert "tenure" in out.columns


def test_dataframe_column_transformer_fit_transform(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv).drop(columns=["Churn", "customerID"])
    # Ensure TotalCharges numeric for this unit test
    frame["TotalCharges"] = pd.to_numeric(frame["TotalCharges"], errors="coerce")
    transformer = DataFrameColumnTransformer(
        numeric_features=("tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"),
        categorical_features=("Contract", "InternetService"),
        binary_features=(),
    )
    out = transformer.fit_transform(frame)
    assert len(out) == len(frame)
    assert len(transformer.get_feature_names_out()) == out.shape[1]


def test_dataframe_column_transformer_requires_fit(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    transformer = DataFrameColumnTransformer(
        numeric_features=("tenure",),
        categorical_features=(),
        binary_features=(),
    )
    with pytest.raises(RuntimeError, match="must be fitted"):
        transformer.transform(frame)
