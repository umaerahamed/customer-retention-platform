"""Domain exceptions for data acquisition and ingestion."""

from __future__ import annotations


class DataSourceError(Exception):
    """Base error for data-source failures."""


class DataSourceUnavailableError(DataSourceError):
    """Raised when a data source cannot be used in the current environment."""


class DataSourceFetchError(DataSourceError):
    """Raised when a data source is available but fetch fails."""


class DataIngestionError(Exception):
    """Raised when a local dataset cannot be loaded or validated at the file level."""


class DataAcquisitionError(Exception):
    """Raised when every configured data source fails to produce a dataset."""


class DataValidationError(Exception):
    """Raised when dataset validation fails with one or more hard errors."""
