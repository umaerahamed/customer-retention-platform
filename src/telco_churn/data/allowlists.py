"""Validation configuration defaults and categorical allow-lists."""

from __future__ import annotations

from typing import Final

from telco_churn.data.schema import TARGET_COLUMN

# Stable allow-lists for IBM Telco Customer Churn categoricals.
CATEGORICAL_ALLOWLISTS: Final[dict[str, frozenset[str]]] = {
    "gender": frozenset({"Female", "Male"}),
    "Partner": frozenset({"Yes", "No"}),
    "Dependents": frozenset({"Yes", "No"}),
    "PhoneService": frozenset({"Yes", "No"}),
    "MultipleLines": frozenset({"Yes", "No", "No phone service"}),
    "InternetService": frozenset({"DSL", "Fiber optic", "No"}),
    "OnlineSecurity": frozenset({"Yes", "No", "No internet service"}),
    "OnlineBackup": frozenset({"Yes", "No", "No internet service"}),
    "DeviceProtection": frozenset({"Yes", "No", "No internet service"}),
    "TechSupport": frozenset({"Yes", "No", "No internet service"}),
    "StreamingTV": frozenset({"Yes", "No", "No internet service"}),
    "StreamingMovies": frozenset({"Yes", "No", "No internet service"}),
    "Contract": frozenset({"Month-to-month", "One year", "Two year"}),
    "PaperlessBilling": frozenset({"Yes", "No"}),
    "PaymentMethod": frozenset(
        {
            "Electronic check",
            "Mailed check",
            "Bank transfer (automatic)",
            "Credit card (automatic)",
        }
    ),
    TARGET_COLUMN: frozenset({"Yes", "No"}),
}

SENIOR_CITIZEN_ALLOWED: Final[frozenset[int]] = frozenset({0, 1})
