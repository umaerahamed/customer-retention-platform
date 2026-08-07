"""Schema definitions for the IBM Telco Customer Churn dataset."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class ColumnSpec:
    """Specification for a single dataset column."""

    name: str
    dtype: str
    description: str


TARGET_COLUMN: Final[str] = "Churn"
ID_COLUMN: Final[str] = "customerID"

TELCO_COLUMN_SPECS: Final[tuple[ColumnSpec, ...]] = (
    ColumnSpec("customerID", "string", "Unique customer identifier"),
    ColumnSpec("gender", "categorical", "Customer gender"),
    ColumnSpec("SeniorCitizen", "integer", "1 if senior citizen else 0"),
    ColumnSpec("Partner", "categorical", "Whether the customer has a partner"),
    ColumnSpec("Dependents", "categorical", "Whether the customer has dependents"),
    ColumnSpec("tenure", "integer", "Number of months the customer has stayed"),
    ColumnSpec("PhoneService", "categorical", "Whether the customer has phone service"),
    ColumnSpec("MultipleLines", "categorical", "Multiple phone lines status"),
    ColumnSpec("InternetService", "categorical", "Internet service provider type"),
    ColumnSpec("OnlineSecurity", "categorical", "Online security add-on status"),
    ColumnSpec("OnlineBackup", "categorical", "Online backup add-on status"),
    ColumnSpec("DeviceProtection", "categorical", "Device protection add-on status"),
    ColumnSpec("TechSupport", "categorical", "Tech support add-on status"),
    ColumnSpec("StreamingTV", "categorical", "Streaming TV add-on status"),
    ColumnSpec("StreamingMovies", "categorical", "Streaming movies add-on status"),
    ColumnSpec("Contract", "categorical", "Contract term"),
    ColumnSpec("PaperlessBilling", "categorical", "Paperless billing enrollment"),
    ColumnSpec("PaymentMethod", "categorical", "Payment method"),
    ColumnSpec("MonthlyCharges", "float", "Monthly charge amount"),
    ColumnSpec("TotalCharges", "string", "Total charges (may contain blanks)"),
    ColumnSpec("Churn", "categorical", "Churn label: Yes or No"),
)

TELCO_COLUMNS: Final[tuple[str, ...]] = tuple(spec.name for spec in TELCO_COLUMN_SPECS)

CATEGORICAL_COLUMNS: Final[tuple[str, ...]] = tuple(
    spec.name for spec in TELCO_COLUMN_SPECS if spec.dtype == "categorical"
)

NUMERIC_COLUMNS: Final[tuple[str, ...]] = (
    "SeniorCitizen",
    "tenure",
    "MonthlyCharges",
)

YES_NO_COLUMNS: Final[tuple[str, ...]] = (
    "Partner",
    "Dependents",
    "PhoneService",
    "PaperlessBilling",
    "Churn",
)


def expected_column_set() -> frozenset[str]:
    """Return the set of required Telco column names."""
    return frozenset(TELCO_COLUMNS)
