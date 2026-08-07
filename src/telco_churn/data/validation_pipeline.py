"""Application service orchestrating ingest → validate → report."""

from __future__ import annotations

from pathlib import Path

from telco_churn.config import AppConfig, ValidationConfig
from telco_churn.data.ingest import DataIngestor
from telco_churn.data.validate import DataValidator, ValidationResult, ValidationSettings
from telco_churn.logging_config import get_logger
from telco_churn.reporting.validation_report import ValidationReportWriter

logger = get_logger(__name__)


class ValidationPipeline:
    """Coordinates file ingest, validation, and report writing.

    CLI scripts depend on this service rather than embedding business rules.
    """

    def __init__(
        self,
        *,
        ingestor: DataIngestor | None = None,
        validator: DataValidator | None = None,
        report_writer: ValidationReportWriter | None = None,
        validation_config: ValidationConfig | None = None,
        metrics_csv: Path | None = None,
        summary_md: Path | None = None,
    ) -> None:
        settings = None
        if validation_config is not None:
            settings = ValidationSettings(
                max_null_fraction=validation_config.max_null_fraction,
                fail_on_duplicate_ids=validation_config.fail_on_duplicate_ids,
                fail_on_invalid_target=validation_config.fail_on_invalid_target,
            )
        self._ingestor = ingestor or DataIngestor()
        self._validator = validator or DataValidator(settings)
        if report_writer is not None:
            self._report_writer = report_writer
        elif metrics_csv is not None and summary_md is not None:
            self._report_writer = ValidationReportWriter(
                metrics_csv=metrics_csv,
                summary_md=summary_md,
            )
        else:
            raise ValueError(
                "Provide report_writer or both metrics_csv and summary_md paths"
            )

    @classmethod
    def from_config(cls, config: AppConfig) -> ValidationPipeline:
        """Build a pipeline from application configuration."""
        return cls(
            validation_config=config.validation,
            metrics_csv=config.paths.metrics_csv,
            summary_md=config.paths.summary_md,
        )

    def run(self, csv_path: Path | str) -> ValidationResult:
        """Load ``csv_path``, validate, write reports, and return the result."""
        path = Path(csv_path)
        logger.info("Starting validation pipeline for %s", path)
        frame = self._ingestor.load_csv(path)
        result = self._validator.validate(frame)
        self._report_writer.write(result)
        if result.is_valid:
            logger.info("Validation pipeline completed successfully")
        else:
            logger.error(
                "Validation pipeline failed with %s error(s)",
                len(result.errors),
            )
        return result
