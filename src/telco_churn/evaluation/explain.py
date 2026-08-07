"""SHAP explainability."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from telco_churn.logging_config import get_logger

logger = get_logger(__name__)

def generate_shap_explanations(
    pipeline: Pipeline, 
    X_test: pd.DataFrame, 
    output_dir: Path, 
    sample_size: int = 1000, 
    local_samples: int = 5
) -> None:
    try:
        import shap
    except ImportError:
        logger.warning("SHAP is not installed. Skipping explanations.")
        return

    preprocessor = pipeline.named_steps["preprocessing"]
    model = pipeline.named_steps["model"]
    
    # Transform data for SHAP
    X_transformed = preprocessor.transform(X_test)
    if isinstance(X_transformed, pd.DataFrame):
        feature_names = X_transformed.columns.tolist()
        X_array = X_transformed.values
    else:
        X_array = X_transformed
        try:
            feature_names = list(preprocessor.get_feature_names_out())
        except Exception:
            feature_names = [f"feature_{i}" for i in range(X_array.shape[1])]

    if X_array.shape[0] > sample_size:
        np.random.seed(42)
        indices = np.random.choice(X_array.shape[0], sample_size, replace=False)
        X_sample = X_array[indices]
    else:
        X_sample = X_array

    logger.info("Calculating SHAP values for %d samples...", X_sample.shape[0])
    
    try:
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_sample)
        if isinstance(shap_values, list) and len(shap_values) == 2:
            shap_values_to_plot = shap_values[1]
        else:
            shap_values_to_plot = shap_values
    except Exception:
        # Fallback for linear/other models
        explainer = shap.Explainer(model.predict_proba, X_sample)
        shap_values_obj = explainer(X_sample)
        shap_values_to_plot = shap_values_obj.values[:, :, 1]
    
    # Try generating a summary plot
    try:
        import matplotlib.pyplot as plt
        plt.figure()
        shap.summary_plot(shap_values_to_plot, X_sample, feature_names=feature_names, show=False)
        plt.savefig(output_dir / "shap_summary.png", bbox_inches='tight', dpi=300)
        plt.close()
    except Exception as e:
        logger.warning("Failed to generate SHAP summary plot: %s", e)
    
    # Local explanations for extremes
    probs = pipeline.predict_proba(X_test)[:, 1]
    top_indices = np.argsort(probs)[-local_samples:][::-1]
    bottom_indices = np.argsort(probs)[:local_samples]
    
    local_exp = {"highest_risk": [], "lowest_risk": []}
    
    for idx_group, group_name in [(top_indices, "highest_risk"), (bottom_indices, "lowest_risk")]:
        for original_idx in idx_group:
            x_inst = X_array[original_idx].reshape(1, -1)
            try:
                # Need to use the same logic for tree vs non-tree
                if isinstance(explainer, shap.TreeExplainer):
                    sv = explainer.shap_values(x_inst)
                    if isinstance(sv, list) and len(sv) == 2:
                        sv = sv[1][0]
                    else:
                        sv = sv[0]
                else:
                    sv_obj = explainer(x_inst)
                    sv = sv_obj.values[0, :, 1]
                
                contributions = sorted(zip(feature_names, sv), key=lambda x: abs(x[1]), reverse=True)
                
                local_exp[group_name].append({
                    "test_index": int(original_idx),
                    "probability": float(probs[original_idx]),
                    "top_contributions": [{"feature": str(k), "shap_value": float(v)} for k, v in contributions[:5]]
                })
            except Exception as e:
                logger.error("Failed to generate local SHAP for index %s: %s", original_idx, e)
                
    with (output_dir / "shap_local_explanations.json").open("w") as f:
        json.dump(local_exp, f, indent=2)
