"""Unit tests for DataValidator and validation reporting."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from telco_churn.data.ingest import DataIngestor
from telco_churn.data.validate import DataValidator, ValidationSettings
from telco_churn.data.validation_pipeline import ValidationPipeline
from telco_churn.reporting.validation_report import ValidationReportWriter


def test_valid_sample_passes(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    result = DataValidator().validate(frame)
    assert result.is_valid
    assert result.row_count == 3
    assert result.errors == ()
    assert result.churn_rate == pytest.approx(1 / 3)


def test_missing_column_fails() -> None:
    frame = pd.DataFrame({"customerID": ["a"], "Churn": ["Yes"]})
    result = DataValidator().validate(frame)
    assert not result.is_valid
    assert any(issue.code == "missing_columns" for issue in result.errors)


def test_invalid_target_fails(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    frame.loc[0, "Churn"] = "Maybe"
    result = DataValidator().validate(frame)
    assert not result.is_valid
    assert any(issue.code == "invalid_target_values" for issue in result.errors)


def test_duplicate_customer_id_fails(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    frame.loc[1, "customerID"] = frame.loc[0, "customerID"]
    result = DataValidator().validate(frame)
    assert not result.is_valid
    assert result.duplicate_id_count == 1
    assert any(issue.code == "duplicate_customer_ids" for issue in result.errors)


def test_blank_total_charges_is_warning(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    frame["TotalCharges"] = frame["TotalCharges"].astype(object)
    frame.loc[0, "TotalCharges"] = " "
    result = DataValidator().validate(frame)
    assert result.is_valid
    assert any(issue.code == "blank_total_charges" for issue in result.warnings)


def test_invalid_category_fails(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    frame.loc[0, "Contract"] = "Lifetimely"
    result = DataValidator().validate(frame)
    assert not result.is_valid
    assert any(issue.code == "invalid_category" for issue in result.errors)


def test_negative_tenure_fails(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    frame.loc[0, "tenure"] = -5
    result = DataValidator().validate(frame)
    assert not result.is_valid
    assert any(issue.code == "negative_tenure" for issue in result.errors)


def test_null_fraction_threshold(telco_sample_csv: Path) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    frame.loc[:, "gender"] = pd.NA
    result = DataValidator(ValidationSettings(max_null_fraction=0.05)).validate(frame)
    assert not result.is_valid
    assert any(issue.code == "null_fraction_exceeded" for issue in result.errors)


def test_report_writer_creates_metrics_and_summary(
    telco_sample_csv: Path,
    tmp_path: Path,
) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    result = DataValidator().validate(frame)
    metrics = tmp_path / "metrics.csv"
    summary = tmp_path / "summary.md"
    ValidationReportWriter(metrics_csv=metrics, summary_md=summary).write(result)

    metrics_text = metrics.read_text(encoding="utf-8")
    summary_text = summary.read_text(encoding="utf-8")
    assert "row_count" in metrics_text
    assert "Data Validation" in summary_text
    assert "PASSED" in summary_text


def test_validation_pipeline_end_to_end(
    telco_sample_csv: Path,
    tmp_path: Path,
) -> None:
    pipeline = ValidationPipeline(
        metrics_csv=tmp_path / "metrics.csv",
        summary_md=tmp_path / "summary.md",
    )
    result = pipeline.run(telco_sample_csv)
    assert result.is_valid
    assert (tmp_path / "metrics.csv").is_file()
    assert (tmp_path / "summary.md").is_file()


def test_validation_pipeline_failure_still_writes_report(
    telco_sample_csv: Path,
    tmp_path: Path,
) -> None:
    frame = DataIngestor().load_csv(telco_sample_csv)
    bad = tmp_path / "bad.csv"
    frame.loc[0, "Churn"] = "Nope"
    frame.to_csv(bad, index=False)

    pipeline = ValidationPipeline(
        metrics_csv=tmp_path / "metrics.csv",
        summary_md=tmp_path / "summary.md",
    )
    result = pipeline.run(bad)
    assert not result.is_valid
    assert "FAILED" in (tmp_path / "summary.md").read_text(encoding="utf-8")
