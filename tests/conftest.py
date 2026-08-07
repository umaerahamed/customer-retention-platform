"""Shared pytest fixtures for Phase 2+."""

from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES_DIR


@pytest.fixture
def telco_sample_csv(fixtures_dir: Path) -> Path:
    return fixtures_dir / "telco_sample.csv"


@pytest.fixture
def test_config_yaml(fixtures_dir: Path) -> Path:
    return fixtures_dir / "test_config.yaml"
