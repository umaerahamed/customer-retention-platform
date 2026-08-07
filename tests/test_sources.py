"""Unit tests for DataSource adapters and acquisition orchestration."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from telco_churn.config import load_config
from telco_churn.data.download import DataAcquisitionService, build_data_sources
from telco_churn.data.sources import (
    FutureDatabaseDataSource,
    KaggleDataSource,
    PublicCSVDataSource,
)
from telco_churn.exceptions import (
    DataAcquisitionError,
    DataSourceFetchError,
    DataSourceUnavailableError,
)
from telco_churn.interfaces import DataSource


class _FakeSource:
    def __init__(
        self,
        name: str,
        *,
        available: bool = True,
        fail: bool = False,
        content: str = "ok",
    ) -> None:
        self._name = name
        self._available = available
        self._fail = fail
        self._content = content
        self.fetch_calls = 0

    @property
    def name(self) -> str:
        return self._name

    def is_available(self) -> bool:
        return self._available

    def fetch(self, destination: Path) -> Path:
        self.fetch_calls += 1
        if self._fail:
            raise DataSourceFetchError(f"{self._name} failed")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(self._content, encoding="utf-8")
        return destination


def test_public_csv_source_implements_protocol() -> None:
    source = PublicCSVDataSource("https://example.com/data.csv", timeout_seconds=10)
    assert isinstance(source, DataSource)
    assert source.name == "public_csv"
    assert source.is_available() is True


def test_public_csv_fetch_writes_file(tmp_path: Path) -> None:
    destination = tmp_path / "raw" / "telco.csv"
    source = PublicCSVDataSource("https://example.com/telco.csv", timeout_seconds=5)

    mock_response = MagicMock()
    mock_response.__enter__.return_value = mock_response
    mock_response.__exit__.return_value = None
    mock_response.iter_content.return_value = [b"a,b\n1,2\n"]
    mock_response.raise_for_status.return_value = None

    with patch("telco_churn.data.sources.requests.get", return_value=mock_response) as mock_get:
        path = source.fetch(destination)

    mock_get.assert_called_once()
    assert path == destination.resolve()
    assert destination.read_text(encoding="utf-8") == "a,b\n1,2\n"


def test_public_csv_fetch_error(tmp_path: Path) -> None:
    import requests

    source = PublicCSVDataSource("https://example.com/telco.csv")
    with patch(
        "telco_churn.data.sources.requests.get",
        side_effect=requests.ConnectionError("boom"),
    ):
        with pytest.raises(DataSourceFetchError, match="Failed to download"):
            source.fetch(tmp_path / "out.csv")


def test_kaggle_unavailable_without_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("KAGGLE_USERNAME", raising=False)
    monkeypatch.delenv("KAGGLE_KEY", raising=False)
    monkeypatch.setattr(Path, "home", lambda: Path("/tmp/no-kaggle-home-for-tests"))

    source = KaggleDataSource("blastchar/telco-customer-churn", "file.csv", enabled=True)
    assert source.is_available() is False
    with pytest.raises(DataSourceUnavailableError):
        source.fetch(Path("unused.csv"))


def test_kaggle_disabled() -> None:
    source = KaggleDataSource("blastchar/telco-customer-churn", "file.csv", enabled=False)
    assert source.is_available() is False


def test_future_database_source_is_unavailable(tmp_path: Path) -> None:
    source = FutureDatabaseDataSource()
    assert isinstance(source, DataSource)
    assert source.is_available() is False
    with pytest.raises(DataSourceUnavailableError, match="not implemented"):
        source.fetch(tmp_path / "db.csv")


def test_acquisition_uses_first_available_source(tmp_path: Path) -> None:
    primary = _FakeSource("primary", content="from-primary")
    secondary = _FakeSource("secondary", content="from-secondary")
    service = DataAcquisitionService([primary, secondary])

    path = service.acquire(tmp_path / "data.csv")
    assert path.read_text(encoding="utf-8") == "from-primary"
    assert primary.fetch_calls == 1
    assert secondary.fetch_calls == 0


def test_acquisition_falls_back_when_primary_unavailable(tmp_path: Path) -> None:
    primary = _FakeSource("primary", available=False)
    secondary = _FakeSource("secondary", content="fallback")
    service = DataAcquisitionService([primary, secondary])

    path = service.acquire(tmp_path / "data.csv")
    assert path.read_text(encoding="utf-8") == "fallback"
    assert secondary.fetch_calls == 1


def test_acquisition_falls_back_when_primary_fails(tmp_path: Path) -> None:
    primary = _FakeSource("primary", fail=True)
    secondary = _FakeSource("secondary", content="recovered")
    service = DataAcquisitionService([primary, secondary])

    path = service.acquire(tmp_path / "data.csv")
    assert path.read_text(encoding="utf-8") == "recovered"


def test_acquisition_raises_when_all_sources_fail(tmp_path: Path) -> None:
    service = DataAcquisitionService(
        [
            _FakeSource("a", available=False),
            _FakeSource("b", fail=True),
        ]
    )
    with pytest.raises(DataAcquisitionError, match="Unable to acquire"):
        service.acquire(tmp_path / "data.csv")


def test_acquisition_skips_when_file_exists(tmp_path: Path) -> None:
    target = tmp_path / "existing.csv"
    target.write_text("cached", encoding="utf-8")
    source = _FakeSource("primary", content="new")
    service = DataAcquisitionService([source])

    path = service.acquire(target, overwrite=False)
    assert path.read_text(encoding="utf-8") == "cached"
    assert source.fetch_calls == 0


def test_build_data_sources_from_config(
    test_config_yaml: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(test_config_yaml.parents[2])
    config = load_config(test_config_yaml)
    sources = build_data_sources(config.data_source)

    assert [source.name for source in sources] == ["public_csv", "kaggle"]
    assert isinstance(sources[0], PublicCSVDataSource)
    assert isinstance(sources[1], KaggleDataSource)


def test_build_data_sources_unknown_name(
    test_config_yaml: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from dataclasses import replace

    monkeypatch.chdir(test_config_yaml.parents[2])
    config = load_config(test_config_yaml)
    broken_cfg = replace(config.data_source, fallback_order=("not_a_source",))
    with pytest.raises(ValueError, match="Unknown data source"):
        build_data_sources(broken_cfg)
