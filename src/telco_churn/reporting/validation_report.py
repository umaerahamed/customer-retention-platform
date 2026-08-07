"""Writers for simplified reporting artifacts (metrics.csv + summary.md)."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from telco_churn.data.validate import ValidationResult
from telco_churn.logging_config import get_logger

logger = get_logger(__name__)

METRICS_HEADER = (
    "timestamp_utc",
    "stage",
    "metric",
    "value",
    "status",
)


class ValidationReportWriter:
    """Persist validation outcomes to ``metrics.csv`` and ``summary.md``."""

    def __init__(self, *, metrics_csv: Path, summary_md: Path) -> None:
        self._metrics_csv = metrics_csv
        self._summary_md = summary_md

    def write(self, result: ValidationResult) -> None:
        """Append validation metrics and a markdown section for this run."""
        self._metrics_csv.parent.mkdir(parents=True, exist_ok=True)
        self._summary_md.parent.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        self._append_metrics(result, timestamp=timestamp)
        self._append_summary(result, timestamp=timestamp)
        logger.info(
            "Wrote validation report to %s and %s",
            self._metrics_csv,
            self._summary_md,
        )

    def _append_metrics(self, result: ValidationResult, *, timestamp: str) -> None:
        rows = [
            (timestamp, "validation", "row_count", result.row_count, "ok"),
            (timestamp, "validation", "column_count", result.column_count, "ok"),
            (
                timestamp,
                "validation",
                "error_count",
                len(result.errors),
                "ok" if result.is_valid else "fail",
            ),
            (
                timestamp,
                "validation",
                "warning_count",
                len(result.warnings),
                "ok",
            ),
            (
                timestamp,
                "validation",
                "duplicate_id_count",
                result.duplicate_id_count,
                "ok" if result.duplicate_id_count == 0 else "fail",
            ),
        ]
        if result.churn_rate is not None:
            rows.append(
                (
                    timestamp,
                    "validation",
                    "churn_rate",
                    f"{result.churn_rate:.6f}",
                    "ok",
                )
            )

        write_header = (
            not self._metrics_csv.exists() or self._metrics_csv.stat().st_size == 0
        )
        with self._metrics_csv.open("a", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            if write_header:
                writer.writerow(METRICS_HEADER)
            writer.writerows(rows)

    def _append_summary(self, result: ValidationResult, *, timestamp: str) -> None:
        status = "PASSED" if result.is_valid else "FAILED"
        lines = [
            f"## Data Validation ({timestamp})",
            "",
            f"- Status: **{status}**",
            f"- Rows: {result.row_count}",
            f"- Columns: {result.column_count}",
            f"- Errors: {len(result.errors)}",
            f"- Warnings: {len(result.warnings)}",
            f"- Duplicate customer IDs: {result.duplicate_id_count}",
        ]
        if result.churn_rate is not None:
            lines.append(f"- Churn rate: {result.churn_rate:.4%}")
        lines.append("")

        if result.errors:
            lines.append("### Errors")
            for issue in result.errors:
                lines.append(f"- `{issue.code}`: {issue.message}")
            lines.append("")

        if result.warnings:
            lines.append("### Warnings")
            for issue in result.warnings:
                lines.append(f"- `{issue.code}`: {issue.message}")
            lines.append("")

        existing = ""
        if self._summary_md.exists():
            existing = self._summary_md.read_text(encoding="utf-8")
            if existing and not existing.endswith("\n"):
                existing += "\n"
            if existing and not existing.endswith("\n\n"):
                existing += "\n"

        self._summary_md.write_text(existing + "\n".join(lines), encoding="utf-8")
