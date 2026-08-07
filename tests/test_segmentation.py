"""Unit tests for the segmentation module."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pytest
import joblib

from telco_churn.config import SegmentationConfig
from telco_churn.segmentation.cluster import ClusterOptimizer, SegmentationOrchestrator
from telco_churn.segmentation.analyzer import SegmentAnalyzer

@pytest.fixture
def mock_segmentation_config():
    return SegmentationConfig(
        k_min=2,
        k_max=4,
        random_state=42,
        pca_components=2
    )

def test_cluster_optimizer(mock_segmentation_config):
    # Dummy data with 2 clear clusters
    np.random.seed(42)
    c1 = np.random.normal(loc=0, scale=0.1, size=(50, 5))
    c2 = np.random.normal(loc=10, scale=0.1, size=(50, 5))
    X = np.vstack([c1, c2])
    
    optimizer = ClusterOptimizer(mock_segmentation_config)
    optimal_k, metrics = optimizer.find_optimal_k(X)
    
    # Given the clear separation, optimal K should be 2
    assert optimal_k == 2
    assert "k_values" in metrics
    assert "silhouette_scores" in metrics
    assert metrics["silhouette_scores"][0] > 0.5  # Should be very high
    
    model = optimizer.fit_optimal_model(X, optimal_k)
    assert model.n_clusters == 2
    assert len(model.labels_) == 100


def test_segment_analyzer():
    df = pd.DataFrame({
        "Cluster": [0, 0, 1, 1],
        "Numeric1": [1.0, 2.0, 10.0, 20.0],
        "Cat1": ["A", "A", "B", "B"],
        "Churn": ["Yes", "No", "Yes", "Yes"] # Using standard Yes/No
    })
    
    analyzer = SegmentAnalyzer(df)
    profiles = analyzer.generate_profiles()
    
    assert len(profiles) == 2
    # Check numeric aggregation
    assert profiles.loc[0, "Mean_Numeric1"] == 1.5
    assert profiles.loc[1, "Mean_Numeric1"] == 15.0
    
    # Check categorical mode
    assert profiles.loc[0, "Mode_Cat1"] == "A"
    assert profiles.loc[1, "Mode_Cat1"] == "B"
    
    # Check target churn rate (Cluster 0: 50%, Cluster 1: 100%)
    assert profiles.loc[0, "Churn_Rate"] == 0.5
    assert profiles.loc[1, "Churn_Rate"] == 1.0


@mock.patch("telco_churn.data.ingest.DataIngestor.load_csv")
def test_segmentation_orchestrator(mock_load_csv, mock_segmentation_config, tmp_path: Path):
    mock_df = pd.DataFrame({
        "feature1": np.random.normal(0, 1, 100),
        "feature2": np.random.normal(0, 1, 100),
        "Churn": ["No", "Yes"] * 50
    })
    mock_load_csv.return_value = mock_df
    
    # Create a dummy preprocessor joblib
    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    scaler.fit(mock_df[["feature1", "feature2"]])
    pipeline_path = tmp_path / "feature_pipeline.joblib"
    joblib.dump(scaler, pipeline_path)
    
    models_dir = tmp_path / "models"
    reports_dir = tmp_path / "reports"
    
    orchestrator = SegmentationOrchestrator(
        config=mock_segmentation_config,
        feature_pipeline_path=pipeline_path,
        raw_data_path=tmp_path / "dummy.csv",
        models_dir=models_dir,
        reports_dir=reports_dir
    )
    
    orchestrator.run()
    
    assert (models_dir / "customer_segmentation.joblib").is_file()
    assert (reports_dir / "kmeans_search_metrics.json").is_file()
    assert (reports_dir / "segment_profiles.csv").is_file()
    assert (reports_dir / "segment_summary.md").is_file()
    assert (reports_dir / "segment_statistics.json").is_file()
    
    try:
        import plotly.express as px
        HAS_PLOTLY = True
    except ImportError:
        HAS_PLOTLY = False
        
    if HAS_PLOTLY:
        assert (reports_dir / "pca_projection.csv").is_file()
        assert (reports_dir / "figures" / "clusters_2d.html").is_file()

def test_deterministic_clustering(tmp_path: Path):
    # Dummy data
    X = np.random.normal(0, 1, (100, 5))
    
    # Fit and save model
    from sklearn.cluster import KMeans
    model = KMeans(n_clusters=3, random_state=42, n_init=10)
    model.fit(X)
    
    model_path = tmp_path / "customer_segmentation.joblib"
    joblib.dump(model, model_path)
    
    # Load twice
    model1 = joblib.load(model_path)
    model2 = joblib.load(model_path)
    
    # Predict
    preds1 = model1.predict(X)
    preds2 = model2.predict(X)
    
    np.testing.assert_array_equal(preds1, preds2)
