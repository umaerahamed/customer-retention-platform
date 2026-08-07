"""Unit tests for EDA visualization helpers."""

from __future__ import annotations

from pathlib import Path

import pytest

go = pytest.importorskip("plotly.graph_objects")

from telco_churn.data.ingest import DataIngestor
from telco_churn.visualization.eda import EdaReportService
from telco_churn.visualization import plots


@pytest.fixture
def eda_frame(fixtures_dir: Path):
    return DataIngestor().load_csv(fixtures_dir / "telco_sample_large.csv")


@pytest.mark.parametrize(
    "plot_fn",
    [
        plots.churn_overview_pie,
        plots.contract_churn_chart,
        plots.internet_service_churn_chart,
        plots.tenure_churn_chart,
        plots.monthly_charges_by_churn,
        plots.numeric_correlation_heatmap,
        plots.missingness_bar,
    ],
)
def test_plot_helpers_return_figure(eda_frame, plot_fn) -> None:
    fig = plot_fn(eda_frame)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) >= 1


def test_eda_report_service_writes_html(eda_frame, tmp_path: Path) -> None:
    report = EdaReportService(figures_dir=tmp_path).generate(eda_frame)
    assert report.row_count == len(eda_frame)
    assert 0.0 <= report.churn_rate <= 1.0
    assert len(report.artifacts) == 7
    for artifact in report.artifacts:
        assert artifact.path.is_file()
        assert artifact.path.suffix == ".html"
        assert "plotly" in artifact.path.read_text(encoding="utf-8").lower()
