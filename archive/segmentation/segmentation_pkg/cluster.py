"""K-Means clustering and optimization."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib

from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA
from telco_churn.logging_config import get_logger
from telco_churn.config import SegmentationConfig

logger = get_logger(__name__)

class ClusterOptimizer:
    """Finds optimal K and fits KMeans model."""
    def __init__(self, config: SegmentationConfig):
        self.config = config
        
    def find_optimal_k(self, X: np.ndarray) -> tuple[int, dict[str, list[float]]]:
        """Runs KMeans for k_min to k_max to find best K via silhouette score."""
        silhouettes = []
        inertias = []
        k_range = range(self.config.k_min, self.config.k_max + 1)
        
        logger.info("Searching for optimal K between %d and %d...", self.config.k_min, self.config.k_max)
        
        best_k = self.config.k_min
        best_score = -1
        
        for k in k_range:
            kmeans = KMeans(n_clusters=k, random_state=self.config.random_state, n_init=10)
            labels = kmeans.fit_predict(X)
            
            score = silhouette_score(X, labels)
            silhouettes.append(float(score))
            inertias.append(float(kmeans.inertia_))
            
            if score > best_score:
                best_score = score
                best_k = k
                
        metrics = {
            "k_values": list(k_range),
            "silhouette_scores": silhouettes,
            "inertias": inertias
        }
        
        logger.info("Optimal K found: %d (Silhouette: %.4f)", best_k, best_score)
        return best_k, metrics
        
    def fit_optimal_model(self, X: np.ndarray, optimal_k: int) -> KMeans:
        kmeans = KMeans(n_clusters=optimal_k, random_state=self.config.random_state, n_init=10)
        kmeans.fit(X)
        return kmeans


class SegmentationOrchestrator:
    """Orchestrates Phase 7 segmentation pipeline."""
    
    def __init__(
        self,
        config: SegmentationConfig,
        feature_pipeline_path: Path,
        raw_data_path: Path,
        models_dir: Path,
        reports_dir: Path
    ):
        self.config = config
        self.feature_pipeline_path = feature_pipeline_path
        self.raw_data_path = raw_data_path
        self.models_dir = models_dir
        self.reports_dir = reports_dir
        self.figures_dir = reports_dir / "figures"
        
    def run(self) -> None:
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.figures_dir.mkdir(parents=True, exist_ok=True)
        
        # Load Raw Data
        from telco_churn.data.ingest import DataIngestor
        from telco_churn.data.schema import TARGET_COLUMN
        
        logger.info("Loading raw data from %s", self.raw_data_path)
        frame = DataIngestor().load_csv(self.raw_data_path)
        features_raw = frame.drop(columns=[TARGET_COLUMN], errors="ignore")
        
        # Load Preprocessor
        logger.info("Loading feature pipeline from %s", self.feature_pipeline_path)
        preprocessor = joblib.load(self.feature_pipeline_path)
        
        # Transform data
        logger.info("Transforming features for clustering...")
        X_transformed = preprocessor.transform(features_raw)
        
        if hasattr(X_transformed, "toarray"):
            X_transformed = X_transformed.toarray()
            
        optimizer = ClusterOptimizer(self.config)
        optimal_k, search_metrics = optimizer.find_optimal_k(X_transformed)
        
        logger.info("Fitting final KMeans model with k=%d", optimal_k)
        model = optimizer.fit_optimal_model(X_transformed, optimal_k)
        
        # Save model
        joblib.dump(model, self.models_dir / "customer_segmentation.joblib")
        
        # Save search metrics
        with (self.reports_dir / "kmeans_search_metrics.json").open("w") as f:
            json.dump(search_metrics, f, indent=2)
            
        # Assign clusters to original dataframe for profiling
        labels = model.labels_
        frame["Cluster"] = labels
        
        # Analyzer profiling
        from telco_churn.segmentation.analyzer import SegmentAnalyzer
        analyzer = SegmentAnalyzer(frame)
        profile_df = analyzer.generate_profiles()
        profile_df.to_csv(self.reports_dir / "segment_profiles.csv")
        logger.info("Saved segment profiles to %s", self.reports_dir / "segment_profiles.csv")
        
        # Generate new reports
        best_silhouette = -1.0
        if "silhouette_scores" in search_metrics and search_metrics["silhouette_scores"]:
            best_idx = search_metrics["k_values"].index(optimal_k)
            best_silhouette = search_metrics["silhouette_scores"][best_idx]
            
        analyzer.generate_reports(self.reports_dir, best_silhouette)
        
        # Plot PCA projection and save coordinates
        try:
            import plotly.express as px
            logger.info("Applying PCA for 2D visualization...")
            pca = PCA(n_components=self.config.pca_components, random_state=self.config.random_state)
            X_pca = pca.fit_transform(X_transformed)
            
            plot_df = pd.DataFrame(X_pca, columns=[f"PCA{i+1}" for i in range(self.config.pca_components)])
            plot_df["Cluster"] = labels.astype(str)
            
            # Save PCA coordinates
            plot_df.to_csv(self.reports_dir / "pca_projection.csv", index=False)
            logger.info("Saved PCA projection to pca_projection.csv")
            
            if self.config.pca_components >= 2:
                fig = px.scatter(
                    plot_df, x="PCA1", y="PCA2", color="Cluster",
                    title="Customer Segments (2D PCA Projection)",
                    opacity=0.6
                )
                fig.write_html(self.figures_dir / "clusters_2d.html")
                logger.info("Saved 2D PCA cluster visualization.")
        except ImportError:
            pass
