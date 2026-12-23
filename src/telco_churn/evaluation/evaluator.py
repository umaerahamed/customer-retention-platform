"""Orchestrator for model evaluation."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, brier_score_loss, confusion_matrix
)
from datetime import datetime, timezone

from telco_churn.config import EvaluationConfig, MlflowConfig
from telco_churn.data.ingest import DataIngestor
from telco_churn.data.schema import TARGET_COLUMN
from telco_churn.logging_config import get_logger
from telco_churn.evaluation.metrics import BusinessMetricsCalculator, optimize_threshold_f1, benchmark_latency
from telco_churn.evaluation.plots import plot_roc_curve, plot_pr_curve, plot_confusion_matrix, plot_calibration_curve
from telco_churn.evaluation.explain import generate_shap_explanations

logger = get_logger(__name__)

class ModelEvaluator:
    def __init__(
        self,
        config: EvaluationConfig,
        pipeline_path: Path,
        reports_dir: Path,
        raw_data_path: Path,
        test_size: float,
        random_state: int,
        mlflow_config: MlflowConfig = None
    ) -> None:
        self.config = config
        self.pipeline_path = pipeline_path
        self.reports_dir = reports_dir
        self.raw_data_path = raw_data_path
        self.test_size = test_size
        self.random_state = random_state
        self.mlflow_config = mlflow_config

        self.figures_dir = self.reports_dir / "figures"

    def evaluate(self) -> None:
        logger.info("Starting Phase 6 Evaluation...")

        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.figures_dir.mkdir(parents=True, exist_ok=True)

        # Load pipeline
        logger.info("Loading deployed pipeline from %s", self.pipeline_path)
        pipeline = joblib.load(self.pipeline_path)

        # Load raw data and recreate test split exactly
        logger.info("Loading raw data to recreate test set...")
        frame = DataIngestor().load_csv(self.raw_data_path)

        if TARGET_COLUMN not in frame.columns:
            raise ValueError(f"Missing target column: {TARGET_COLUMN}")

        target = frame[TARGET_COLUMN].map({"Yes": 1, "No": 0})
        features = frame.drop(columns=[TARGET_COLUMN])

        _, X_test, _, y_test = train_test_split(
            features, target.astype(int),
            test_size=self.test_size,
            random_state=self.random_state,
            stratify=target.astype(int)
        )

        logger.info("Predicting on %d test samples...", len(X_test))
        y_probs = pipeline.predict_proba(X_test)[:, 1]

        # Threshold optimization
        best_threshold, opt_f1 = optimize_threshold_f1(y_test.values, y_probs)
        logger.info("Optimized Threshold: %.3f (F1: %.3f)", best_threshold, opt_f1)

        y_pred = (y_probs >= best_threshold).astype(int)

        # Comprehensive Metrics
        acc = accuracy_score(y_test.values, y_pred)
        prec = precision_score(y_test.values, y_pred)
        rec = recall_score(y_test.values, y_pred)
        f1 = f1_score(y_test.values, y_pred)
        roc_auc = roc_auc_score(y_test.values, y_probs)
        brier = brier_score_loss(y_test.values, y_probs)

        # Business metrics
        biz_calc = BusinessMetricsCalculator(self.config.business_metrics)
        biz_results = biz_calc.calculate_roi(y_test.values, y_pred)

        # Save evaluation summary
        try:
            model_meta_path = self.pipeline_path.parent / "churn_pipeline_metadata.json"
            if model_meta_path.is_file():
                with model_meta_path.open() as mf:
                    model_version = json.load(mf).get("training_time_utc", "unknown")
            else:
                model_version = "unknown"
        except Exception:
            model_version = "unknown"

        summary = {
            "ROC-AUC": roc_auc,
            "Accuracy": acc,
            "Precision": prec,
            "Recall": rec,
            "F1": f1,
            "Optimal threshold": best_threshold,
            "Calibration score": brier,
            "ROI": biz_results,
            "Timestamp": datetime.now(timezone.utc).isoformat(),
            "Model version": model_version
        }
        with (self.reports_dir / "evaluation_summary.json").open("w") as f:
            json.dump(summary, f, indent=2)

        # Confusion matrix
        cm = confusion_matrix(y_test.values, y_pred)
        tn, fp, fn, tp = map(int, cm.ravel())
        with (self.reports_dir / "confusion_matrix.json").open("w") as f:
            json.dump({"TN": tn, "FP": fp, "FN": fn, "TP": tp}, f, indent=2)

        # Benchmarking
        logger.info("Benchmarking latency...")
        perf = benchmark_latency(pipeline, X_test, n_runs=5)
        with (self.reports_dir / "performance_metrics.json").open("w") as f:
            json.dump(perf, f, indent=2)

        # Plots
        logger.info("Generating evaluation plots...")
        plot_roc_curve(y_test.values, y_probs, self.figures_dir / "roc_curve.html")
        plot_pr_curve(y_test.values, y_probs, self.figures_dir / "pr_curve.html")
        from telco_churn.evaluation.plots import plot_confusion_matrix as plt_cm
        plt_cm(y_test.values, y_pred, self.figures_dir / "confusion_matrix.html")
        plot_calibration_curve(y_test.values, y_probs, self.figures_dir / "calibration_curve.html")

        # SHAP
        logger.info("Generating SHAP explanations...")
        generate_shap_explanations(
            pipeline=pipeline,
            X_test=X_test,
            output_dir=self.reports_dir,
            sample_size=self.config.shap_sample_size,
            local_samples=self.config.shap_local_samples
        )

        # Markdown Report
        md = f"""# Telco Churn Model Evaluation Report

## Executive Summary
This report evaluates the deployed churn model (version: {model_version}).
The model achieves an ROC-AUC of **{roc_auc:.3f}** and an F1 score of **{f1:.3f}** at the optimal threshold of **{best_threshold:.3f}**.

## Business Interpretation & ROI
Targeting customers with a probability >= {best_threshold:.3f}:
- **True Churners Targeted**: {biz_results['true_churners_targeted']}
- **Cost of Intervention**: ${biz_results['cost_of_intervention']:,.2f}
- **Revenue Saved**: ${biz_results['revenue_saved']:,.2f}
- **Net Savings**: ${biz_results['net_savings']:,.2f} (ROI: {biz_results['roi_percentage']:.1f}%)

## Model Comparison & Final Chosen Model
The final model is the one encapsulated in `churn_pipeline.joblib`. Its calibration Brier score is **{brier:.3f}** (closer to 0 is better).

## Performance Metrics
- **Average Prediction Latency (Single row)**: {perf['average_prediction_latency_ms']:.2f} ms
- **Batch Latency ({perf['batch_size']} rows)**: {perf['batch_latency_ms']:.2f} ms
- **Throughput**: {perf['throughput_rows_per_sec']:,.0f} rows/sec

## Explainability
See `shap_summary.png` and `shap_local_explanations.json` for global and local feature importance.
"""
        with (self.reports_dir / "model_report.md").open("w") as f:
            f.write(md)

        try:
            import mlflow
        except ImportError:
            logger.info("MLflow not installed; skipping MLflow evaluation logging.")
            logger.info("Evaluation complete! Metrics saved to %s.", self.reports_dir)
            return

        if self.mlflow_config:
            mlflow.set_tracking_uri(self.mlflow_config.tracking_uri)
            mlflow.set_experiment(self.mlflow_config.experiment_name)
        else:
            mlflow.set_tracking_uri("sqlite:///mlruns.db")
            mlflow.set_experiment("Telco_Churn_Prediction")

        run_id_file = self.pipeline_path.parent / "mlflow_run_id.txt"

        # Determine how to start the run
        if run_id_file.is_file():
            with open(run_id_file, "r") as f:
                run_id = f.read().strip()
            run_context = mlflow.start_run(run_id=run_id)
        else:
            run_context = mlflow.start_run(run_name="Evaluation_Pipeline")

        with run_context:
            mlflow.log_metrics({
                "eval_roc_auc": roc_auc,
                "eval_accuracy": acc,
                "eval_precision": prec,
                "eval_recall": rec,
                "eval_f1": f1,
                "eval_brier_score": brier,
                "eval_optimal_threshold": best_threshold,
                "roi_percentage": biz_results["roi_percentage"]
            })
            mlflow.log_artifact(str(self.reports_dir / "evaluation_summary.json"), "evaluation")
            mlflow.log_artifact(str(self.reports_dir / "confusion_matrix.json"), "evaluation")
            mlflow.log_artifact(str(self.reports_dir / "performance_metrics.json"), "evaluation")
            mlflow.log_artifact(str(self.figures_dir / "roc_curve.html"), "evaluation")
            mlflow.log_artifact(str(self.figures_dir / "pr_curve.html"), "evaluation")
            mlflow.log_artifact(str(self.figures_dir / "confusion_matrix.html"), "evaluation")
            mlflow.log_artifact(str(self.figures_dir / "calibration_curve.html"), "evaluation")
            mlflow.log_artifact(str(self.reports_dir / "model_report.md"), "evaluation")

            # Log SHAP artifacts
            if (self.reports_dir / "shap_summary.png").exists():
                mlflow.log_artifact(str(self.reports_dir / "shap_summary.png"), "evaluation/shap")
            if (self.reports_dir / "shap_local_explanations.json").exists():
                mlflow.log_artifact(str(self.reports_dir / "shap_local_explanations.json"), "evaluation/shap")

        logger.info("Evaluation complete! Metrics saved to %s and logged to MLflow.", self.reports_dir)
