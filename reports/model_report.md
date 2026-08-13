# Telco Churn Model Evaluation Report
        
## Executive Summary
This report evaluates the deployed churn model (version: 2026-08-08T09:43:35Z). 
The model achieves an ROC-AUC of **0.845** and an F1 score of **0.641** at the optimal threshold of **0.346**.

## Business Interpretation & ROI
Targeting customers with a probability >= 0.346:
- **True Churners Targeted**: 272
- **Cost of Intervention**: $4,750.00
- **Revenue Saved**: $4,080.00
- **Net Savings**: $-670.00 (ROI: -14.1%)

## Model Comparison & Final Chosen Model
The final model is the one encapsulated in `churn_pipeline.joblib`. Its calibration Brier score is **0.135** (closer to 0 is better).

## Performance Metrics
- **Average Prediction Latency (Single row)**: 39.53 ms
- **Batch Latency (1409 rows)**: 77.73 ms
- **Throughput**: 18,127 rows/sec

## Explainability
See `shap_summary.png` and `shap_local_explanations.json` for global and local feature importance.
