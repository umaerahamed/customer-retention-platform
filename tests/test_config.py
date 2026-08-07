"""Unit tests for YAML configuration loading."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from telco_churn.config import ConfigurationError, load_config
from telco_churn.data.schema import TELCO_COLUMNS


def test_load_config_from_fixture(test_config_yaml: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    project_root = test_config_yaml.parents[2]
    monkeypatch.chdir(project_root)
    config = load_config(test_config_yaml)

    assert config.project.name == "telco-churn-test"
    assert config.project.random_state == 42
    assert config.split.stratify_column == "Churn"
    assert config.assistant.enabled is False
    assert config.validation.max_null_fraction == 0.05
    assert config.validation.fail_on_duplicate_ids is True
    assert config.data_source.fallback_order == ("public_csv", "kaggle")
    assert config.data_source.public_csv.url.endswith("telco.csv")
    assert config.paths.raw_data_path.name == "telco_customer_churn.csv"
    assert config.paths.raw_dir.is_absolute()


def test_load_config_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "missing.yaml"
    with pytest.raises(ConfigurationError, match="not found"):
        load_config(missing)


def test_load_config_missing_key(
    tmp_path: Path,
    test_config_yaml: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    project_root = test_config_yaml.parents[2]
    monkeypatch.chdir(project_root)
    payload = yaml.safe_load(test_config_yaml.read_text(encoding="utf-8"))
    del payload["data_source"]
    broken = tmp_path / "broken.yaml"
    broken.write_text(yaml.safe_dump(payload), encoding="utf-8")

    with pytest.raises(ConfigurationError, match="Missing required"):
        load_config(broken)


def test_schema_matches_fixture_headers(telco_sample_csv: Path) -> None:
    header = telco_sample_csv.read_text(encoding="utf-8").splitlines()[0].split(",")
    assert tuple(header) == TELCO_COLUMNS
