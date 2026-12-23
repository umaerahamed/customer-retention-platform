"""Service for training and selecting the best model."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.model_selection import RandomizedSearchCV

from telco_churn.config import TrainingConfig, MlflowConfig
from telco_churn.logging_config import get_logger
from telco_churn.training.factory import ModelFactory

logger = get_logger(__name__)


class ModelTrainer:
    """Orchestrates model training, evaluation, and selection."""

    def __init__(
        self,
        config: TrainingConfig,
        models_dir: Path,
        reports_dir: Path,
        feature_pipeline: Any,
        metadata_path: Path,
        mlflow_config: MlflowConfig = None
    ) -> None:
        self.config = config
        self.models_dir = models_dir
        self.reports_dir = reports_dir
        self.feature_pipeline = feature_pipeline
        self.metadata_path = metadata_path
        self.mlflow_config = mlflow_config

    def train_all(self, X_train: pd.DataFrame, y_train: Any) -> str:
        """Trains all enabled models and returns the name of the best one."""
        self.reports_dir.mkdir(parents=True, exist_ok=True)

        results = []
        best_hyperparameters = {}
        best_score = -float("inf")
        best_model_name = None
        best_model = None

        models_to_train = list(self.config.enabled_models)

        scoring = {
            "roc_auc": "roc_auc",
            "accuracy": "accuracy",
            "precision": "precision",
            "recall": "recall",
            "f1": "f1"
        }

        from contextlib import nullcontext
        try:
            import mlflow
            from mlflow import MlflowClient
            from mlflow.models.signature import infer_signature
            has_mlflow = True
        except ImportError:
            has_mlflow = False
            logger.info("MLflow not installed; training without MLflow tracking.")

        if has_mlflow:
            if self.mlflow_config:
                mlflow.set_tracking_uri(self.mlflow_config.tracking_uri)
                mlflow.set_experiment(self.mlflow_config.experiment_name)
            else:
                mlflow.set_tracking_uri("sqlite:///mlruns.db")
                mlflow.set_experiment("Telco_Churn_Prediction")
            parent_ctx = mlflow.start_run(run_name="Training_Pipeline")
        else:
            parent_ctx = nullcontext()

        with parent_ctx as parent_run:
            if has_mlflow and parent_run is not None:
                with open(self.models_dir / "mlflow_run_id.txt", "w") as f:
                    f.write(parent_run.info.run_id)
            for model_name in models_to_train:
                if model_name == "xgboost" and not ModelFactory.is_available("xgboost"):
                    logger.warning("XGBoost not available. Falling back to gradient_boosting.")
                    model_name = "gradient_boosting"

                if model_name not in self.config.search_spaces:
                    logger.warning("No search space for %s, skipping.", model_name)
                    continue

                logger.info("Training %s...", model_name)
                try:
                    estimator = ModelFactory.get_estimator(model_name, self.config.random_state)
                except Exception as exc:
                    logger.error("Failed to initialize %s: %s. Skipping.", model_name, exc)
                    continue

                space = self.config.search_spaces[model_name]
                search = RandomizedSearchCV(
                    estimator=estimator,
                    param_distributions=space,
                    n_iter=self.config.n_iter,
                    scoring=scoring,
                    refit=self.config.scoring_metric,
                    cv=self.config.cv_folds,
                    random_state=self.config.random_state,
                    n_jobs=-1,
                )

                start_time = time.time()
                child_ctx = mlflow.start_run(run_name=model_name, nested=True) if has_mlflow else nullcontext()
                with child_ctx:
                    search.fit(X_train, y_train)
                    duration = time.time() - start_time

                    cv_res = search.cv_results_
                    best_idx = search.best_index_

                    roc_auc = cv_res.get('mean_test_roc_auc', [0.0])[best_idx]
                    accuracy = cv_res.get('mean_test_accuracy', [0.0])[best_idx]
                    precision = cv_res.get('mean_test_precision', [0.0])[best_idx]
                    recall = cv_res.get('mean_test_recall', [0.0])[best_idx]
                    f1 = cv_res.get('mean_test_f1', [0.0])[best_idx]

                    refit_metric = f"mean_test_{self.config.scoring_metric}"
                    refit_std_metric = f"std_test_{self.config.scoring_metric}"

                    cv_mean = cv_res.get(refit_metric, [roc_auc])[best_idx]
                    cv_std = cv_res.get(refit_std_metric, [0.0])[best_idx]

                    logger.info(
                        "%s completed in %.2fs. Best %s: %.4f",
                        model_name, duration, self.config.scoring_metric, cv_mean
                    )

                    if has_mlflow:
                        mlflow.log_params(search.best_params_)
                        mlflow.log_metrics({
                            "roc_auc": roc_auc,
                            "accuracy": accuracy,
                            "precision": precision,
                            "recall": recall,
                            "f1": f1,
                            "cv_mean": cv_mean,
                            "cv_std": cv_std,
                            "training_time": duration
                        })
                        signature = infer_signature(X_train.head(10), search.best_estimator_.predict(X_train.head(10)))
                        mlflow.sklearn.log_model(
                            search.best_estimator_,
                            artifact_path="model",
                            signature=signature,
                            serialization_format="cloudpickle"
                        )

                    # Save individual model
                    model_path = self.models_dir / f"{model_name}.joblib"
                    joblib.dump(search.best_estimator_, model_path)

                    results.append({
                        "Algorithm": model_name,
                        "ROC-AUC": roc_auc,
                        "Accuracy": accuracy,
                        "Precision": precision,
                        "Recall": recall,
                        "F1": f1,
                        "Cross-validation mean": cv_mean,
                        "Cross-validation std": cv_std,
                        "Training time": duration,
                    })
                    best_hyperparameters[model_name] = search.best_params_

                    if cv_mean > best_score:
                        best_score = cv_mean
                        best_model_name = model_name
                        best_model = search.best_estimator_

            if not best_model:
                raise RuntimeError("No models were successfully trained.")

            logger.info("Best model overall: %s with score %.4f", best_model_name, best_score)

            # 1. Full Deployable Pipeline
            from sklearn.pipeline import Pipeline
            full_pipeline = Pipeline([
                ("preprocessing", self.feature_pipeline),
                ("model", best_model)
            ])
            joblib.dump(full_pipeline, self.models_dir / "churn_pipeline.joblib")

            if has_mlflow:
                signature = infer_signature(X_train.head(10), best_model.predict(X_train.head(10)))
                model_info = mlflow.sklearn.log_model(
                    full_pipeline,
                    artifact_path="champion_pipeline",
                    signature=signature,
                    registered_model_name="TelcoChurnChampion",
                    serialization_format="cloudpickle"
                )
                client = MlflowClient()
                client.set_registered_model_alias("TelcoChurnChampion", "Development", model_info.registered_model_version)

            joblib.dump(best_model, self.models_dir / "best_model.joblib")

            # 2. Model Comparison CSV
            comp_df = pd.DataFrame(results)
            comp_path = self.reports_dir / "model_comparison.csv"
            comp_df.to_csv(comp_path, index=False)
            if has_mlflow:
                mlflow.log_artifact(str(comp_path), "reports")

            # 3. Best Hyperparameters JSON
            hp_path = self.reports_dir / "best_hyperparameters.json"
            with hp_path.open("w", encoding="utf-8") as f:
                json.dump(best_hyperparameters, f, indent=2)
            if has_mlflow:
                mlflow.log_artifact(str(hp_path), "reports")

            # 4. Feature Importance
            import numpy as np
            if hasattr(best_model, "feature_importances_"):
                importances = best_model.feature_importances_
            elif hasattr(best_model, "coef_"):
                importances = np.abs(best_model.coef_[0])
            else:
                importances = None

            if importances is not None:
                feature_names_path = self.models_dir / "feature_names.json"
                if feature_names_path.is_file():
                    with feature_names_path.open("r", encoding="utf-8") as f:
                        feature_names = json.load(f)
                else:
                    feature_names = [f"feature_{i}" for i in range(len(importances))]

                if len(feature_names) == len(importances):
                    fi_df = pd.DataFrame({
                        "Feature": feature_names,
                        "Importance": importances
                    }).sort_values(by="Importance", ascending=False)
                    fi_path = self.reports_dir / "feature_importance.csv"
                    fi_df.to_csv(fi_path, index=False)
                    if has_mlflow:
                        mlflow.log_artifact(str(fi_path), "reports")

            # 5. Pipeline Metadata
            from datetime import datetime, timezone
            if self.metadata_path.is_file():
                with self.metadata_path.open("r", encoding="utf-8") as f:
                    preprocessing_meta = json.load(f)
            else:
                preprocessing_meta = {}

            combined_meta = {
                "training_time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "best_model_algorithm": best_model_name,
                "best_hyperparameters": best_hyperparameters[best_model_name],
                "metrics": comp_df[comp_df["Algorithm"] == best_model_name].to_dict(orient="records")[0],
                "preprocessing_metadata": preprocessing_meta
            }
            meta_path = self.models_dir / "churn_pipeline_metadata.json"
            with meta_path.open("w", encoding="utf-8") as f:
                json.dump(combined_meta, f, indent=2)
            if has_mlflow:
                mlflow.log_artifact(str(meta_path), "metadata")

        return best_model_name
