"""Unit tests for the download_data CLI."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from telco_churn.config import load_config
from telco_churn.exceptions import DataAcquisitionError


def _load_download_cli():
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "download_data.py"
    spec = importlib.util.spec_from_file_location("download_data_cli", script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["download_data_cli"] = module
    spec.loader.exec_module(module)
    return module


def test_download_cli_success(
    test_config_yaml: Path,
    telco_sample_csv: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(test_config_yaml.parents[2])
    cli = _load_download_cli()
    config = load_config(test_config_yaml)

    with patch.object(cli, "load_config", return_value=config):
        with patch.object(cli, "acquire_raw_dataset", return_value=telco_sample_csv):
            code = cli.main(["--config", str(test_config_yaml)])

    assert code == 0


def test_download_cli_failure_returns_nonzero(
    test_config_yaml: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(test_config_yaml.parents[2])
    cli = _load_download_cli()
    config = load_config(test_config_yaml)

    with patch.object(cli, "load_config", return_value=config):
        with patch.object(
            cli,
            "acquire_raw_dataset",
            side_effect=DataAcquisitionError("boom"),
        ):
            code = cli.main(["--config", str(test_config_yaml)])

    assert code == 1
