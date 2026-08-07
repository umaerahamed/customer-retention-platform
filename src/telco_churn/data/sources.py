"""Concrete ``DataSource`` adapters for dataset acquisition."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import requests

from telco_churn.exceptions import DataSourceFetchError, DataSourceUnavailableError
from telco_churn.logging_config import get_logger

logger = get_logger(__name__)


class PublicCSVDataSource:
    """Download a dataset CSV from a documented public HTTP(S) URL."""

    def __init__(self, url: str, *, timeout_seconds: int = 60) -> None:
        if not url:
            raise ValueError("Public CSV URL must not be empty")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        self._url = url
        self._timeout_seconds = timeout_seconds

    @property
    def name(self) -> str:
        return "public_csv"

    @property
    def url(self) -> str:
        return self._url

    def is_available(self) -> bool:
        return bool(self._url)

    def fetch(self, destination: Path) -> Path:
        if not self.is_available():
            raise DataSourceUnavailableError("Public CSV URL is not configured")

        destination = destination.resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        temp_path = destination.with_suffix(destination.suffix + ".partial")

        logger.info("Fetching dataset from public CSV URL: %s", self._url)
        try:
            with requests.get(
                self._url,
                stream=True,
                timeout=self._timeout_seconds,
            ) as response:
                response.raise_for_status()
                with temp_path.open("wb") as handle:
                    for chunk in response.iter_content(chunk_size=1024 * 64):
                        if chunk:
                            handle.write(chunk)
            temp_path.replace(destination)
        except requests.RequestException as exc:
            if temp_path.exists():
                temp_path.unlink(missing_ok=True)
            raise DataSourceFetchError(
                f"Failed to download public CSV from {self._url}: {exc}"
            ) from exc
        except OSError as exc:
            if temp_path.exists():
                temp_path.unlink(missing_ok=True)
            raise DataSourceFetchError(
                f"Failed to write public CSV to {destination}: {exc}"
            ) from exc

        logger.info("Public CSV written to %s", destination)
        return destination


class KaggleDataSource:
    """Optional Kaggle API fallback when credentials and package are available."""

    def __init__(
        self,
        dataset: str,
        file_name: str,
        *,
        enabled: bool = True,
    ) -> None:
        if not dataset:
            raise ValueError("Kaggle dataset slug must not be empty")
        if not file_name:
            raise ValueError("Kaggle file_name must not be empty")
        self._dataset = dataset
        self._file_name = file_name
        self._enabled = enabled

    @property
    def name(self) -> str:
        return "kaggle"

    @property
    def dataset(self) -> str:
        return self._dataset

    @property
    def file_name(self) -> str:
        return self._file_name

    def is_available(self) -> bool:
        if not self._enabled:
            logger.debug("Kaggle data source is disabled in configuration")
            return False
        if not self._has_credentials():
            logger.debug("Kaggle credentials not found in environment or ~/.kaggle")
            return False
        try:
            import kaggle  # noqa: F401
        except ImportError:
            logger.debug("kaggle package is not installed")
            return False
        return True

    def fetch(self, destination: Path) -> Path:
        if not self.is_available():
            raise DataSourceUnavailableError(
                "Kaggle data source is unavailable (disabled, missing credentials, "
                "or kaggle package not installed)"
            )

        destination = destination.resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        download_dir = destination.parent / ".kaggle_download_tmp"
        if download_dir.exists():
            shutil.rmtree(download_dir)
        download_dir.mkdir(parents=True, exist_ok=True)

        logger.info(
            "Fetching dataset via Kaggle API: dataset=%s file=%s",
            self._dataset,
            self._file_name,
        )
        try:
            from kaggle.api.kaggle_api_extended import KaggleApi

            api = KaggleApi()
            api.authenticate()
            api.dataset_download_file(
                self._dataset,
                self._file_name,
                path=str(download_dir),
                force=True,
                quiet=True,
            )
            downloaded = self._locate_downloaded_file(download_dir)
            shutil.copy2(downloaded, destination)
        except Exception as exc:  # noqa: BLE001 - surface any Kaggle/SDK failure cleanly
            raise DataSourceFetchError(
                f"Failed to download Kaggle dataset {self._dataset}: {exc}"
            ) from exc
        finally:
            if download_dir.exists():
                shutil.rmtree(download_dir, ignore_errors=True)

        logger.info("Kaggle dataset written to %s", destination)
        return destination

    def _has_credentials(self) -> bool:
        if os.getenv("KAGGLE_USERNAME") and os.getenv("KAGGLE_KEY"):
            return True
        kaggle_json = Path.home() / ".kaggle" / "kaggle.json"
        return kaggle_json.is_file()

    def _locate_downloaded_file(self, download_dir: Path) -> Path:
        direct = download_dir / self._file_name
        if direct.is_file():
            return direct
        zip_candidate = download_dir / f"{self._file_name}.zip"
        if zip_candidate.is_file():
            extract_dir = download_dir / "extracted"
            extract_dir.mkdir(parents=True, exist_ok=True)
            shutil.unpack_archive(zip_candidate, extract_dir)
            nested = extract_dir / self._file_name
            if nested.is_file():
                return nested
            matches = list(extract_dir.rglob("*.csv"))
            if len(matches) == 1:
                return matches[0]
        matches = list(download_dir.rglob("*.csv"))
        if len(matches) == 1:
            return matches[0]
        raise DataSourceFetchError(
            f"Kaggle download completed but file {self._file_name!r} was not found"
        )


class FutureDatabaseDataSource:
    """Placeholder adapter reserved for a future database-backed dataset.

    Intentionally unimplemented so the architecture remains open without
    coupling callers to a concrete database technology today.
    """

    def __init__(self, connection_uri: str | None = None) -> None:
        self._connection_uri = connection_uri

    @property
    def name(self) -> str:
        return "database"

    def is_available(self) -> bool:
        return False

    def fetch(self, destination: Path) -> Path:
        raise DataSourceUnavailableError(
            "FutureDatabaseDataSource is not implemented yet. "
            "Configure public_csv or kaggle sources instead."
        )
