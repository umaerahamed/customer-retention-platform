"""Unit tests for the run_validation CLI (entrypoint only)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from telco_churn.config import load_config
from telco_churn.data.validate import ValidationIssue, ValidationResult


def _load_cli():
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "run_validation.py"
    spec = importlib.util.spec_from_file_location("run_validation_cli", script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["run_validation_cli"] = module
    spec.loader.exec_module(module)
    return module


def test_validation_cli_success(
    test_config_yaml: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(test_config_yaml.parents[2])
    cli = _load_cli()
    config = load_config(test_config_yaml)
    ok_result = ValidationResult(
        row_count=3,
        column_count=21,
        issues=(),
        null_counts={},
        duplicate_id_count=0,
        churn_rate=0.3,
    )
    pipeline = MagicMock()
    pipeline.run.return_value = ok_result

    with patch.object(cli, "load_config", return_value=config):
        with patch.object(cli.ValidationPipeline, "from_config", return_value=pipeline):
            code = cli.main(["--config", str(test_config_yaml), "--input", "unused.csv"])

    assert code == 0
    pipeline.run.assert_called_once()


def test_validation_cli_failure_exit_code(
    test_config_yaml: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(test_config_yaml.parents[2])
    cli = _load_cli()
    config = load_config(test_config_yaml)
    bad_result = ValidationResult(
        row_count=3,
        column_count=21,
        issues=(
            ValidationIssue(
                severity="error",
                code="invalid_target_values",
                message="bad target",
            ),
        ),
        null_counts={},
        duplicate_id_count=0,
        churn_rate=None,
    )
    pipeline = MagicMock()
    pipeline.run.return_value = bad_result

    with patch.object(cli, "load_config", return_value=config):
        with patch.object(cli.ValidationPipeline, "from_config", return_value=pipeline):
            code = cli.main(["--config", str(test_config_yaml)])

    assert code == 1
