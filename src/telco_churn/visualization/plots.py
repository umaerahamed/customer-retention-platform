"""Plotly chart builders for Telco churn exploratory analysis."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.graph_objects import Figure

from telco_churn.data.schema import NUMERIC_COLUMNS, TARGET_COLUMN


def churn_overview_pie(frame: pd.DataFrame) -> Figure:
    """Pie chart of churn vs non-churn distribution."""
    counts = frame[TARGET_COLUMN].value_counts().reset_index()
    counts.columns = ["Churn", "count"]
    return px.pie(
        counts,
        names="Churn",
        values="count",
        title="Customer Churn Distribution",
        color="Churn",
        color_discrete_map={"Yes": "#ef553b", "No": "#636efa"},
    )


def churn_rate_by_column(frame: pd.DataFrame, column: str, *, title: str | None = None) -> Figure:
    """Bar chart of churn rate grouped by a categorical column."""
    grouped = (
        frame.groupby(column, observed=True)[TARGET_COLUMN]
        .apply(lambda s: (s == "Yes").mean())
        .reset_index(name="churn_rate")
        .sort_values("churn_rate", ascending=False)
    )
    return px.bar(
        grouped,
        x=column,
        y="churn_rate",
        title=title or f"Churn Rate by {column}",
        labels={"churn_rate": "Churn Rate", column: column},
        text=grouped["churn_rate"].map(lambda v: f"{v:.1%}"),
    )


def tenure_churn_chart(frame: pd.DataFrame) -> Figure:
    """Churn rate across tenure buckets."""
    tenure = pd.to_numeric(frame["tenure"], errors="coerce")
    bucketed = frame.copy()
    bucketed["tenure_bucket"] = pd.cut(
        tenure,
        bins=[-0.1, 12, 24, 48, float("inf")],
        labels=["0-12", "13-24", "25-48", "49+"],
    )
    return churn_rate_by_column(
        bucketed,
        "tenure_bucket",
        title="Churn Rate by Tenure Bucket",
    )


def monthly_charges_by_churn(frame: pd.DataFrame) -> Figure:
    """Box plot of monthly charges split by churn label."""
    plot_df = frame.copy()
    plot_df["MonthlyCharges"] = pd.to_numeric(plot_df["MonthlyCharges"], errors="coerce")
    return px.box(
        plot_df,
        x=TARGET_COLUMN,
        y="MonthlyCharges",
        color=TARGET_COLUMN,
        title="Monthly Charges by Churn Status",
        labels={TARGET_COLUMN: "Churn", "MonthlyCharges": "Monthly Charges"},
        color_discrete_map={"Yes": "#ef553b", "No": "#636efa"},
    )


def numeric_correlation_heatmap(frame: pd.DataFrame) -> Figure:
    """Heatmap of numeric feature correlations (excludes target)."""
    numeric_cols = [c for c in NUMERIC_COLUMNS if c in frame.columns]
    plot_df = frame[numeric_cols].apply(pd.to_numeric, errors="coerce")
    if "TotalCharges" in frame.columns:
        total = frame["TotalCharges"].astype(str).str.strip()
        plot_df["TotalCharges"] = pd.to_numeric(
            total.where(~total.eq(""), other=pd.NA),
            errors="coerce",
        )
    corr = plot_df.corr(numeric_only=True)
    return px.imshow(
        corr,
        text_auto=".2f",
        title="Numeric Feature Correlation Heatmap",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
    )


def missingness_bar(frame: pd.DataFrame) -> Figure:
    """Bar chart of null counts per column."""
    nulls = frame.isna().sum().reset_index()
    nulls.columns = ["column", "null_count"]
    nulls = nulls.sort_values("null_count", ascending=False)
    blank_total = 0
    if "TotalCharges" in frame.columns:
        blank_total = int(
            frame["TotalCharges"].isna().sum()
            + frame["TotalCharges"].astype(str).str.strip().eq("").sum()
        )
    if blank_total:
        mask = nulls["column"] == "TotalCharges"
        if mask.any():
            nulls.loc[mask, "null_count"] += blank_total
        else:
            nulls = pd.concat(
                [pd.DataFrame([{"column": "TotalCharges", "null_count": blank_total}]), nulls],
                ignore_index=True,
            )
    return px.bar(
        nulls,
        x="column",
        y="null_count",
        title="Missing / Blank Values by Column",
        labels={"null_count": "Missing Count", "column": "Column"},
    )


def contract_churn_chart(frame: pd.DataFrame) -> Figure:
    return churn_rate_by_column(frame, "Contract", title="Churn Rate by Contract Type")


def internet_service_churn_chart(frame: pd.DataFrame) -> Figure:
    return churn_rate_by_column(
        frame,
        "InternetService",
        title="Churn Rate by Internet Service",
    )
