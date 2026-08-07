"""Evaluation plotting utilities."""

from __future__ import annotations

from pathlib import Path
import numpy as np
from sklearn.metrics import roc_curve, auc, precision_recall_curve, confusion_matrix
from sklearn.calibration import calibration_curve

try:
    import plotly.graph_objects as go
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False


def plot_roc_curve(y_true: np.ndarray, y_probs: np.ndarray, output_path: Path) -> None:
    if not HAS_PLOTLY:
        return
    fpr, tpr, _ = roc_curve(y_true, y_probs)
    roc_auc = auc(fpr, tpr)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=fpr, y=tpr, name=f'ROC curve (AUC = {roc_auc:.3f})', mode='lines'))
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], name='Random Guess', mode='lines', line=dict(dash='dash', color='gray')))
    
    fig.update_layout(title="Receiver Operating Characteristic (ROC)", xaxis_title="False Positive Rate", yaxis_title="True Positive Rate")
    fig.write_html(output_path)


def plot_pr_curve(y_true: np.ndarray, y_probs: np.ndarray, output_path: Path) -> None:
    if not HAS_PLOTLY:
        return
    precisions, recalls, _ = precision_recall_curve(y_true, y_probs)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=recalls, y=precisions, name='PR curve', mode='lines'))
    
    fig.update_layout(title="Precision-Recall Curve", xaxis_title="Recall", yaxis_title="Precision")
    fig.write_html(output_path)


def plot_confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray, output_path: Path) -> None:
    if not HAS_PLOTLY:
        return
    cm = confusion_matrix(y_true, y_pred)
    
    fig = px.imshow(cm, text_auto=True, color_continuous_scale='Blues',
                    labels=dict(x="Predicted Label", y="True Label", color="Count"),
                    x=['Retained (0)', 'Churned (1)'], y=['Retained (0)', 'Churned (1)'])
    
    fig.update_layout(title="Confusion Matrix")
    fig.write_html(output_path)


def plot_calibration_curve(y_true: np.ndarray, y_probs: np.ndarray, output_path: Path) -> None:
    if not HAS_PLOTLY:
        return
    prob_true, prob_pred = calibration_curve(y_true, y_probs, n_bins=10)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=prob_pred, y=prob_true, mode='lines+markers', name='Model Calibration'))
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode='lines', line=dict(dash='dash', color='gray'), name='Perfectly Calibrated'))
    
    fig.update_layout(title="Calibration Curve", xaxis_title="Mean Predicted Probability", yaxis_title="Fraction of Positives")
    fig.write_html(output_path)
