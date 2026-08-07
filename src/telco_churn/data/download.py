"""Orchestration for acquiring raw datasets via ``DataSource`` adapters."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

from telco_churn.config import AppConfig, DataSourceConfig
from telco_churn.data.sources import (
    FutureDatabaseDataSource,
    KaggleDataSource,
    PublicCSVDataSource,
)
from telco_churn.exceptions import (
    DataAcquisitionError,
    DataSourceError,
    DataSourceUnavailableError,
)
from telco_churn.interfaces import DataSource
from telco_churn.logging_config import get_logger

logger = get_logger(__name__)


class DataAcquisitionService:
    """Try configured data sources in order until one succeeds.

    Depends only on the ``DataSource`` abstraction so new providers can be
    injected without changing this service.
    """

    def __init__(self, sources: Sequence[DataSource]) -> None:
        if not sources:
            raise ValueError("At least one DataSource must be provided")
        self._sources = tuple(sources)

    @property
    def sources(self) -> tuple[DataSource, ...]:
        return self._sources

    def acquire(self, destination: Path, *, overwrite: bool = False) -> Path:
        """Acquire a dataset file at ``destination``.

        Parameters
        ----------
        destination:
            Target path for the raw CSV.
        overwrite:
            When False and the file already exists, skip download and return it.
        """
        destination = destination.resolve()
        if destination.is_file() and not overwrite:
            logger.info("Raw dataset already present at %s; skipping download", destination)
            return destination

        destination.parent.mkdir(parents=True, exist_ok=True)
        errors: list[str] = []

        for source in self._sources:
            if not source.is_available():
                message = f"{source.name}: unavailable in current environment"
                logger.warning(message)
                errors.append(message)
                continue
            try:
                logger.info("Attempting data source: %s", source.name)
                path = source.fetch(destination)
                if not path.is_file():
                    raise DataSourceError(f"{source.name} did not create file: {path}")
                logger.info("Acquired dataset via %s -> %s", source.name, path)
                return path
            except DataSourceUnavailableError as exc:
                logger.warning("%s unavailable: %s", source.name, exc)
                errors.append(f"{source.name}: {exc}")
            except DataSourceError as exc:
                logger.error("%s failed: %s", source.name, exc)
                errors.append(f"{source.name}: {exc}")

        detail = "; ".join(errors) if errors else "no sources configured"
        raise DataAcquisitionError(
            f"Unable to acquire dataset at {destination}. Attempts: {detail}"
        )


def build_data_sources(config: DataSourceConfig) -> list[DataSource]:
    """Construct ``DataSource`` adapters from configuration in fallback order."""
    registry: dict[str, DataSource] = {
        "public_csv": PublicCSVDataSource(
            url=config.public_csv.url,
            timeout_seconds=config.public_csv.timeout_seconds,
        ),
        "kaggle": KaggleDataSource(
            dataset=config.kaggle.dataset,
            file_name=config.kaggle.file_name,
            enabled=config.kaggle.enabled,
        ),
        "database": FutureDatabaseDataSource(),
    }

    sources: list[DataSource] = []
    for name in config.fallback_order:
        key = name.strip().lower()
        if key not in registry:
            raise ValueError(
                f"Unknown data source {name!r}. "
                f"Known sources: {sorted(registry)}"
            )
        sources.append(registry[key])
    return sources


def acquire_raw_dataset(config: AppConfig, *, overwrite: bool = False) -> Path:
    """Convenience entrypoint: build sources from config and acquire the raw CSV."""
    sources = build_data_sources(config.data_source)
    service = DataAcquisitionService(sources)
    return service.acquire(config.paths.raw_data_path, overwrite=overwrite)
