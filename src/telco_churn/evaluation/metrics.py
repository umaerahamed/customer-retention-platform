"""Evaluation metrics, threshold optimization, and business impact."""

from __future__ import annotations

from typing import Any
import numpy as np
from sklearn.metrics import precision_recall_curve

from telco_churn.config import BusinessMetricsConfig


class BusinessMetricsCalculator:
    """Calculates economic impact of the churn model."""
    
    def __init__(self, config: BusinessMetricsConfig) -> None:
        self.config = config
        
    def calculate_roi(self, y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
        """Calculates expected savings based on the model's predictions."""
        # True Positives: Churners we correctly identified and targeted.
        # False Positives: Non-churners we incorrectly targeted.
        tp = np.sum((y_true == 1) & (y_pred == 1))
        fp = np.sum((y_true == 0) & (y_pred == 1))
        
        cost_of_intervention = (tp + fp) * self.config.offer_cost
        revenue_saved = tp * self.config.offer_success_rate * self.config.arpu
        net_savings = revenue_saved - cost_of_intervention
        
        return {
            "targeted_customers": int(tp + fp),
            "true_churners_targeted": int(tp),
            "cost_of_intervention": float(cost_of_intervention),
            "revenue_saved": float(revenue_saved),
            "net_savings": float(net_savings),
            "roi_percentage": float((net_savings / cost_of_intervention * 100) if cost_of_intervention > 0 else 0.0)
        }


def optimize_threshold_f1(y_true: np.ndarray, y_probs: np.ndarray) -> tuple[float, float]:
    """Finds the probability threshold that maximizes F1 score."""
    precisions, recalls, thresholds = precision_recall_curve(y_true, y_probs)
    
    denominator = precisions + recalls
    f1_scores = np.divide(
        2 * precisions * recalls, 
        denominator, 
        out=np.zeros_like(denominator), 
        where=(denominator != 0)
    )
    
    best_idx = np.argmax(f1_scores)
    # thresholds has len(precisions) - 1, safely pick the threshold
    best_threshold = thresholds[best_idx] if best_idx < len(thresholds) else thresholds[-1]
    best_f1 = f1_scores[best_idx]
    
    return float(best_threshold), float(best_f1)


def benchmark_latency(pipeline: Any, X_test: Any, n_runs: int = 5) -> dict[str, float]:
    """Measures prediction latency for single rows and batches."""
    import time
    
    # Single row latency
    if hasattr(X_test, "iloc"):
        single_row = X_test.iloc[0:1]
    else:
        single_row = X_test[0:1]
        
    single_times = []
    # Warmup
    pipeline.predict(single_row)
    for _ in range(n_runs * 10):
        t0 = time.perf_counter()
        pipeline.predict(single_row)
        single_times.append(time.perf_counter() - t0)
        
    avg_single_ms = (sum(single_times) / len(single_times)) * 1000
    
    # Batch latency
    batch_times = []
    # Warmup
    pipeline.predict(X_test)
    for _ in range(n_runs):
        t0 = time.perf_counter()
        pipeline.predict(X_test)
        batch_times.append(time.perf_counter() - t0)
        
    avg_batch_ms = (sum(batch_times) / len(batch_times)) * 1000
    batch_size = len(X_test) if hasattr(X_test, "__len__") else 1
    throughput = batch_size / (avg_batch_ms / 1000) if avg_batch_ms > 0 else 0
    
    return {
        "average_prediction_latency_ms": float(avg_single_ms),
        "batch_latency_ms": float(avg_batch_ms),
        "throughput_rows_per_sec": float(throughput),
        "batch_size": int(batch_size)
    }
