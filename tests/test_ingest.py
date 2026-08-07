"""Unit tests for CSV ingestion."""

from __future__ import annotations

from pathlib import Path

import pytest

from telco_churn.data.ingest import DataIngestor
from telco_churn.exceptions import DataIngestionError


def test_load_csv_success(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    assert len(frame) == 3
    assert "Churn" in frame.columns
    assert "customerID" in frame.columns


def test_load_csv_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "missing.csv"
    with pytest.raises(DataIngestionError, match="does not exist"):
        DataIngestor().load_csv(missing)


def test_load_csv_empty_file(tmp_path: Path) -> None:
    empty = tmp_path / "empty.csv"
    empty.write_text("", encoding="utf-8")
    with pytest.raises(DataIngestionError, match="empty"):
        DataIngestor().load_csv(empty)


def test_load_csv_missing_required_columns(tmp_path: Path) -> None:
    bad = tmp_path / "bad.csv"
    bad.write_text("customerID,Churn\na,Yes\n", encoding="utf-8")
    with pytest.raises(DataIngestionError, match="missing required columns"):
        DataIngestor().load_csv(bad)


def test_load_csv_can_skip_schema_check(tmp_path: Path) -> None:
    path = tmp_path / "minimal.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8")
    frame = DataIngestor(expect_telco_columns=False).load_csv(path)
    assert list(frame.columns) == ["a", "b"]
