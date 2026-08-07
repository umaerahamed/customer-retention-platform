"""Unit tests for Telco schema constants."""

from __future__ import annotations

from telco_churn.data.schema import (
    ID_COLUMN,
    TARGET_COLUMN,
    TELCO_COLUMNS,
    TELCO_COLUMN_SPECS,
    expected_column_set,
)


def test_target_and_id_columns() -> None:
    assert TARGET_COLUMN == "Churn"
    assert ID_COLUMN == "customerID"
    assert TARGET_COLUMN in TELCO_COLUMNS
    assert ID_COLUMN in TELCO_COLUMNS


def test_column_specs_align_with_column_tuple() -> None:
    assert tuple(spec.name for spec in TELCO_COLUMN_SPECS) == TELCO_COLUMNS
    assert len(TELCO_COLUMNS) == 21


def test_expected_column_set() -> None:
    assert expected_column_set() == frozenset(TELCO_COLUMNS)
