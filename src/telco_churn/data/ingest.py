"""Load local raw datasets into pandas DataFrames."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from telco_churn.data.schema import TELCO_COLUMNS, expected_column_set
from telco_churn.exceptions import DataIngestionError
from telco_churn.logging_config import get_logger

logger = get_logger(__name__)


class DataIngestor:
    """File-level ingestion with existence checks and schema awareness.

    Column-level validation beyond presence of headers is deferred to Phase 3.
    """

    def __init__(self, *, expect_telco_columns: bool = True) -> None:
        self._expect_telco_columns = expect_telco_columns

    def load_csv(self, path: Path | str) -> pd.DataFrame:
        """Load a CSV from disk into a DataFrame.

        Parameters
        ----------
        path:
            Path to a CSV file.

        Returns
        -------
        pd.DataFrame
            Loaded dataset.

        Raises
        ------
        DataIngestionError
            If the file is missing, empty, unreadable, or missing required headers.
        """
        csv_path = Path(path)
        if not csv_path.exists():
            raise DataIngestionError(f"Dataset file does not exist: {csv_path}")
        if not csv_path.is_file():
            raise DataIngestionError(f"Dataset path is not a file: {csv_path}")
        if csv_path.stat().st_size == 0:
            raise DataIngestionError(f"Dataset file is empty: {csv_path}")

        logger.info("Ingesting CSV from %s", csv_path)
        try:
            frame = pd.read_csv(csv_path)
        except Exception as exc:  # noqa: BLE001 - normalize pandas/parser errors
            raise DataIngestionError(f"Failed to read CSV {csv_path}: {exc}") from exc

        if frame.empty:
            raise DataIngestionError(f"Dataset CSV has no rows: {csv_path}")

        if self._expect_telco_columns:
            self._assert_required_columns(frame, csv_path)

        logger.info(
            "Ingested %s rows and %s columns from %s",
            len(frame),
            frame.shape[1],
            csv_path,
        )
        return frame

    def _assert_required_columns(self, frame: pd.DataFrame, csv_path: Path) -> None:
        missing = expected_column_set() - set(frame.columns)
        if missing:
            ordered_missing = [col for col in TELCO_COLUMNS if col in missing]
            raise DataIngestionError(
                f"Dataset at {csv_path} is missing required columns: {ordered_missing}"
            )
