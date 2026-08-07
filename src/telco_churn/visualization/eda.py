"""Orchestration for EDA figure generation and persistence."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from plotly.graph_objects import Figure

from telco_churn.logging_config import get_logger
from telco_churn.visualization import plots

logger = get_logger(__name__)


@dataclass(frozen=True)
class EdaArtifact:
    """A single saved EDA figure."""

    name: str
    path: Path


@dataclass(frozen=True)
class EdaReport:
    """Collection of generated EDA artifacts."""

    artifacts: tuple[EdaArtifact, ...]
    row_count: int
    churn_rate: float


class EdaReportService:
    """Generate and persist standard Telco EDA Plotly figures."""

    _CHARTS: tuple[tuple[str, str], ...] = (
        ("churn_overview", "churn_overview_pie"),
        ("churn_by_contract", "contract_churn_chart"),
        ("churn_by_internet_service", "internet_service_churn_chart"),
        ("churn_by_tenure", "tenure_churn_chart"),
        ("monthly_charges_by_churn", "monthly_charges_by_churn"),
        ("numeric_correlation", "numeric_correlation_heatmap"),
        ("missingness", "missingness_bar"),
    )

    def __init__(self, figures_dir: Path) -> None:
        self._figures_dir = figures_dir

    def generate(self, frame: pd.DataFrame) -> EdaReport:
        """Build all EDA charts and write HTML files to ``figures_dir``."""
        if frame.empty:
            raise ValueError("Cannot generate EDA report from an empty DataFrame")

        self._figures_dir.mkdir(parents=True, exist_ok=True)
        artifacts: list[EdaArtifact] = []

        for slug, plot_fn_name in self._CHARTS:
            plot_fn = getattr(plots, plot_fn_name)
            figure = plot_fn(frame)
            path = self._figures_dir / f"{slug}.html"
            self._save_figure(figure, path)
            artifacts.append(EdaArtifact(name=slug, path=path))
            logger.info("Saved EDA figure %s -> %s", slug, path)

        churn_rate = float((frame["Churn"] == "Yes").mean())
        return EdaReport(
            artifacts=tuple(artifacts),
            row_count=len(frame),
            churn_rate=churn_rate,
        )

    @staticmethod
    def _save_figure(figure: Figure, path: Path) -> None:
        figure.write_html(str(path), include_plotlyjs="cdn", full_html=True)
