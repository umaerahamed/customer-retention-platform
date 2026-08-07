"""Registry of engineered features with explicit business rationales."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Final, Literal

import pandas as pd

FeatureKind = Literal["numeric", "binary", "categorical"]
FeatureFn = Callable[[pd.DataFrame], pd.Series]


@dataclass(frozen=True)
class FeatureSpec:
    """Definition of a single engineered feature.

    Attributes
    ----------
    name:
        Output column name written by the feature engineer.
    kind:
        Downstream encoding hint for the preprocessing ColumnTransformer.
    rationale:
        Business justification for why this signal should predict churn.
    dependencies:
        Source columns required before this feature can be computed.
    compute:
        Pure function that maps a DataFrame to the engineered Series.
    """

    name: str
    kind: FeatureKind
    rationale: str
    dependencies: tuple[str, ...]
    compute: FeatureFn


def _tenure_bucket(frame: pd.DataFrame) -> pd.Series:
    tenure = pd.to_numeric(frame["tenure"], errors="coerce").fillna(0)
    return pd.cut(
        tenure,
        bins=[-0.1, 12, 24, 48, float("inf")],
        labels=["0-12", "13-24", "25-48", "49+"],
    ).astype(str)


def _avg_charge_intensity(frame: pd.DataFrame) -> pd.Series:
    tenure = pd.to_numeric(frame["tenure"], errors="coerce")
    total = pd.to_numeric(frame["TotalCharges"], errors="coerce")
    monthly = pd.to_numeric(frame["MonthlyCharges"], errors="coerce")
    intensity = total / tenure.replace(0, pd.NA)
    return intensity.fillna(monthly).astype(float)


def _num_optional_services(frame: pd.DataFrame) -> pd.Series:
    service_cols = [
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "TechSupport",
        "StreamingTV",
        "StreamingMovies",
        "MultipleLines",
    ]
    count = pd.Series(0, index=frame.index, dtype=int)
    for column in service_cols:
        count = count + (frame[column] == "Yes").astype(int)
    return count


def _has_fiber(frame: pd.DataFrame) -> pd.Series:
    return (frame["InternetService"] == "Fiber optic").astype(int)


def _is_month_to_month(frame: pd.DataFrame) -> pd.Series:
    return (frame["Contract"] == "Month-to-month").astype(int)


def _has_streaming_bundle(frame: pd.DataFrame) -> pd.Series:
    return (
        (frame["StreamingTV"] == "Yes") | (frame["StreamingMovies"] == "Yes")
    ).astype(int)


def _uses_autopay(frame: pd.DataFrame) -> pd.Series:
    autopay = {
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    }
    return frame["PaymentMethod"].isin(autopay).astype(int)


def _household_size_signal(frame: pd.DataFrame) -> pd.Series:
    partner = (frame["Partner"] == "Yes").astype(int)
    dependents = (frame["Dependents"] == "Yes").astype(int)
    return partner + dependents


def _support_security_stack(frame: pd.DataFrame) -> pd.Series:
    return (
        (frame["OnlineSecurity"] == "Yes").astype(int)
        + (frame["TechSupport"] == "Yes").astype(int)
        + (frame["DeviceProtection"] == "Yes").astype(int)
    )


FEATURE_REGISTRY: Final[dict[str, FeatureSpec]] = {
    "tenure_bucket": FeatureSpec(
        name="tenure_bucket",
        kind="categorical",
        rationale=(
            "Customer lifecycle stage is a primary churn driver: early-tenure "
            "subscribers churn at higher rates before habit and switching costs form."
        ),
        dependencies=("tenure",),
        compute=_tenure_bucket,
    ),
    "avg_charge_intensity": FeatureSpec(
        name="avg_charge_intensity",
        kind="numeric",
        rationale=(
            "Effective spend intensity (total charges normalized by tenure) "
            "captures price perception better than monthly charge alone and "
            "flags bill-shock risk associated with churn."
        ),
        dependencies=("TotalCharges", "tenure", "MonthlyCharges"),
        compute=_avg_charge_intensity,
    ),
    "num_optional_services": FeatureSpec(
        name="num_optional_services",
        kind="numeric",
        rationale=(
            "Broader product adoption increases switching costs and engagement; "
            "low service counts often indicate shallow relationships more likely to churn."
        ),
        dependencies=(
            "OnlineSecurity",
            "OnlineBackup",
            "DeviceProtection",
            "TechSupport",
            "StreamingTV",
            "StreamingMovies",
            "MultipleLines",
        ),
        compute=_num_optional_services,
    ),
    "has_fiber": FeatureSpec(
        name="has_fiber",
        kind="binary",
        rationale=(
            "Fiber customers face different competitive pressure and price "
            "sensitivity than DSL/no-internet cohorts, altering churn propensity."
        ),
        dependencies=("InternetService",),
        compute=_has_fiber,
    ),
    "is_month_to_month": FeatureSpec(
        name="is_month_to_month",
        kind="binary",
        rationale=(
            "Month-to-month contracts remove contractual lock-in, making churn "
            "operationally frictionless relative to one- and two-year terms."
        ),
        dependencies=("Contract",),
        compute=_is_month_to_month,
    ),
    "has_streaming_bundle": FeatureSpec(
        name="has_streaming_bundle",
        kind="binary",
        rationale=(
            "Streaming add-ons signal entertainment engagement; absence of "
            "bundled content correlates with weaker product stickiness."
        ),
        dependencies=("StreamingTV", "StreamingMovies"),
        compute=_has_streaming_bundle,
    ),
    "uses_autopay": FeatureSpec(
        name="uses_autopay",
        kind="binary",
        rationale=(
            "Automatic payment methods reduce involuntary churn from failed "
            "manual payments and indicate higher payment convenience / loyalty."
        ),
        dependencies=("PaymentMethod",),
        compute=_uses_autopay,
    ),
    "household_size_signal": FeatureSpec(
        name="household_size_signal",
        kind="numeric",
        rationale=(
            "Partner and dependent relationships increase household switching "
            "costs; multi-person accounts typically retain longer than solo users."
        ),
        dependencies=("Partner", "Dependents"),
        compute=_household_size_signal,
    ),
    "support_security_stack": FeatureSpec(
        name="support_security_stack",
        kind="numeric",
        rationale=(
            "Security and support add-ons indicate proactive protection needs "
            "and deeper service integration, which historically reduce churn."
        ),
        dependencies=("OnlineSecurity", "TechSupport", "DeviceProtection"),
        compute=_support_security_stack,
    ),
}


def list_feature_specs() -> tuple[FeatureSpec, ...]:
    """Return registered feature specs in deterministic registry order."""
    return tuple(FEATURE_REGISTRY.values())


def feature_rationales() -> dict[str, str]:
    """Return mapping of engineered feature name → business rationale."""
    return {spec.name: spec.rationale for spec in list_feature_specs()}
