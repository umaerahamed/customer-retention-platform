"""CLI tests for run_preprocessing (thin wrapper)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from telco_churn.config import load_config
from telco_churn.preprocessing.pipeline import PreprocessingArtifacts


def _load_cli():
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "run_preprocessing.py"
    spec = importlib.util.spec_from_file_location("run_preprocessing_cli", script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["run_preprocessing_cli"] = module
    spec.loader.exec_module(module)
    return module


def test_preprocessing_cli_success(
    test_config_yaml: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(test_config_yaml.parents[2])
    cli = _load_cli()
    config = load_config(test_config_yaml)
    artifacts = PreprocessingArtifacts(
        pipeline_path=Path("models/feature_pipeline.joblib"),
        feature_names_path=Path("models/feature_names.json"),
        metadata_path=Path("models/pipeline_metadata.json"),
        train_path=Path("data/processed/train.csv"),
        test_path=Path("data/processed/test.csv"),
        n_train=80,
        n_test=20,
        n_features=40,
        feature_names=tuple(f"f{i}" for i in range(40)),
    )

    with patch.object(cli, "load_config", return_value=config):
        with patch.object(cli, "DataIngestor") as mock_ingestor:
            mock_ingestor.return_value.load_csv.return_value = MagicMock()
            with patch.object(cli, "PreprocessingService") as mock_service:
                mock_service.return_value.run.return_value = artifacts
                code = cli.main(["--config", str(test_config_yaml)])

    assert code == 0
    mock_service.assert_called_once()
    mock_service.return_value.run.assert_called_once()
