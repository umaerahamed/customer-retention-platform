"""Data quality validation for the Telco churn dataset."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import pandas as pd

from telco_churn.data.allowlists import CATEGORICAL_ALLOWLISTS, SENIOR_CITIZEN_ALLOWED
from telco_churn.data.schema import ID_COLUMN, TARGET_COLUMN, TELCO_COLUMNS, expected_column_set
from telco_churn.logging_config import get_logger

logger = get_logger(__name__)

Severity = Literal["error", "warning"]


@dataclass(frozen=True)
class ValidationIssue:
    """A single validation finding."""

    severity: Severity
    code: str
    message: str


@dataclass(frozen=True)
class ValidationResult:
    """Outcome of running ``DataValidator`` on a DataFrame."""

    row_count: int
    column_count: int
    issues: tuple[ValidationIssue, ...]
    null_counts: dict[str, int] = field(default_factory=dict)
    duplicate_id_count: int = 0
    churn_rate: float | None = None

    @property
    def errors(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "error")

    @property
    def warnings(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "warning")

    @property
    def is_valid(self) -> bool:
        return not self.errors


@dataclass(frozen=True)
class ValidationSettings:
    """Thresholds controlling soft vs hard validation failures."""

    max_null_fraction: float = 0.05
    fail_on_duplicate_ids: bool = True
    fail_on_invalid_target: bool = True


class DataValidator:
    """Validate Telco churn DataFrames against schema and quality rules.

    Hard errors fail the pipeline. Warnings are logged and written to reports
    but do not fail validation by themselves.
    """

    def __init__(self, settings: ValidationSettings | None = None) -> None:
        self._settings = settings or ValidationSettings()

    def validate(self, frame: pd.DataFrame) -> ValidationResult:
        """Run all validation checks and return a structured result."""
        if frame is None:
            raise ValueError("frame must not be None")

        issues: list[ValidationIssue] = []
        logger.info("Validating dataset with shape %s", frame.shape)

        issues.extend(self._check_required_columns(frame))
        null_counts = self._null_counts(frame)
        issues.extend(self._check_null_fractions(frame, null_counts))

        duplicate_id_count = 0
        if ID_COLUMN in frame.columns:
            duplicate_id_count = int(frame[ID_COLUMN].duplicated().sum())
            issues.extend(self._check_duplicate_ids(duplicate_id_count))

        if TARGET_COLUMN in frame.columns:
            issues.extend(self._check_target_values(frame))

        issues.extend(self._check_senior_citizen(frame))
        issues.extend(self._check_numeric_ranges(frame))
        issues.extend(self._check_total_charges(frame))
        issues.extend(self._check_categorical_allowlists(frame))

        churn_rate = self._compute_churn_rate(frame)

        result = ValidationResult(
            row_count=int(len(frame)),
            column_count=int(frame.shape[1]),
            issues=tuple(issues),
            null_counts=null_counts,
            duplicate_id_count=duplicate_id_count,
            churn_rate=churn_rate,
        )
        logger.info(
            "Validation finished: valid=%s errors=%s warnings=%s",
            result.is_valid,
            len(result.errors),
            len(result.warnings),
        )
        return result

    def _check_required_columns(self, frame: pd.DataFrame) -> list[ValidationIssue]:
        missing = expected_column_set() - set(frame.columns)
        if not missing:
            return []
        ordered = [col for col in TELCO_COLUMNS if col in missing]
        return [
            ValidationIssue(
                severity="error",
                code="missing_columns",
                message=f"Missing required columns: {ordered}",
            )
        ]

    def _null_counts(self, frame: pd.DataFrame) -> dict[str, int]:
        counts: dict[str, int] = {}
        for column in frame.columns:
            counts[str(column)] = int(frame[column].isna().sum())
        return counts

    def _check_null_fractions(
        self,
        frame: pd.DataFrame,
        null_counts: dict[str, int],
    ) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        n_rows = len(frame)
        if n_rows == 0:
            return [
                ValidationIssue(
                    severity="error",
                    code="empty_frame",
                    message="Dataset contains zero rows",
                )
            ]

        for column, null_count in null_counts.items():
            if column == "TotalCharges":
                continue
            fraction = null_count / n_rows
            if fraction > self._settings.max_null_fraction:
                issues.append(
                    ValidationIssue(
                        severity="error",
                        code="null_fraction_exceeded",
                        message=(
                            f"Column {column!r} null fraction {fraction:.4f} exceeds "
                            f"max_null_fraction={self._settings.max_null_fraction}"
                        ),
                    )
                )
            elif null_count > 0:
                issues.append(
                    ValidationIssue(
                        severity="warning",
                        code="nulls_present",
                        message=f"Column {column!r} has {null_count} null values",
                    )
                )
        return issues

    def _check_duplicate_ids(self, duplicate_id_count: int) -> list[ValidationIssue]:
        if duplicate_id_count <= 0:
            return []
        severity: Severity = (
            "error" if self._settings.fail_on_duplicate_ids else "warning"
        )
        return [
            ValidationIssue(
                severity=severity,
                code="duplicate_customer_ids",
                message=f"Found {duplicate_id_count} duplicate {ID_COLUMN} values",
            )
        ]

    def _check_target_values(self, frame: pd.DataFrame) -> list[ValidationIssue]:
        allowed = CATEGORICAL_ALLOWLISTS[TARGET_COLUMN]
        invalid_mask = ~frame[TARGET_COLUMN].isin(allowed) & frame[TARGET_COLUMN].notna()
        invalid_count = int(invalid_mask.sum())
        if invalid_count == 0:
            return []
        examples = (
            frame.loc[invalid_mask, TARGET_COLUMN].astype(str).unique()[:5].tolist()
        )
        severity: Severity = (
            "error" if self._settings.fail_on_invalid_target else "warning"
        )
        return [
            ValidationIssue(
                severity=severity,
                code="invalid_target_values",
                message=(
                    f"Found {invalid_count} invalid {TARGET_COLUMN} values; "
                    f"examples={examples}; allowed={sorted(allowed)}"
                ),
            )
        ]

    def _check_senior_citizen(self, frame: pd.DataFrame) -> list[ValidationIssue]:
        if "SeniorCitizen" not in frame.columns:
            return []
        series = pd.to_numeric(frame["SeniorCitizen"], errors="coerce")
        invalid = ~series.isin(list(SENIOR_CITIZEN_ALLOWED)) & series.notna()
        invalid_count = int(invalid.sum())
        if invalid_count == 0:
            return []
        return [
            ValidationIssue(
                severity="error",
                code="invalid_senior_citizen",
                message=(
                    f"SeniorCitizen has {invalid_count} values outside "
                    f"{sorted(SENIOR_CITIZEN_ALLOWED)}"
                ),
            )
        ]

    def _check_numeric_ranges(self, frame: pd.DataFrame) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        if "tenure" in frame.columns:
            tenure = pd.to_numeric(frame["tenure"], errors="coerce")
            negative = int((tenure < 0).sum())
            if negative:
                issues.append(
                    ValidationIssue(
                        severity="error",
                        code="negative_tenure",
                        message=f"tenure has {negative} negative values",
                    )
                )
        if "MonthlyCharges" in frame.columns:
            charges = pd.to_numeric(frame["MonthlyCharges"], errors="coerce")
            negative = int((charges < 0).sum())
            if negative:
                issues.append(
                    ValidationIssue(
                        severity="error",
                        code="negative_monthly_charges",
                        message=f"MonthlyCharges has {negative} negative values",
                    )
                )
        return issues

    def _check_total_charges(self, frame: pd.DataFrame) -> list[ValidationIssue]:
        if "TotalCharges" not in frame.columns:
            return []
        raw = frame["TotalCharges"]
        blank_mask = raw.isna() | raw.astype(str).str.strip().eq("")
        blank_count = int(blank_mask.sum())
        if blank_count == 0:
            return []
        return [
            ValidationIssue(
                severity="warning",
                code="blank_total_charges",
                message=(
                    f"TotalCharges has {blank_count} blank/whitespace values "
                    "(common for new customers; handle in preprocessing)"
                ),
            )
        ]

    def _check_categorical_allowlists(self, frame: pd.DataFrame) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        for column, allowed in CATEGORICAL_ALLOWLISTS.items():
            if column == TARGET_COLUMN or column not in frame.columns:
                continue
            invalid_mask = ~frame[column].isin(allowed) & frame[column].notna()
            invalid_count = int(invalid_mask.sum())
            if invalid_count == 0:
                continue
            examples = frame.loc[invalid_mask, column].astype(str).unique()[:5].tolist()
            issues.append(
                ValidationIssue(
                    severity="error",
                    code="invalid_category",
                    message=(
                        f"Column {column!r} has {invalid_count} values outside "
                        f"allow-list; examples={examples}"
                    ),
                )
            )
        return issues

    def _compute_churn_rate(self, frame: pd.DataFrame) -> float | None:
        if TARGET_COLUMN not in frame.columns or frame.empty:
            return None
        yes_count = int((frame[TARGET_COLUMN] == "Yes").sum())
        return yes_count / len(frame)
