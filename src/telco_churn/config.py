"""Typed configuration loading from YAML."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

import yaml

from telco_churn.logging_config import get_logger

logger = get_logger(__name__)


class ConfigurationError(Exception):
    """Raised when configuration is missing or invalid."""


@dataclass(frozen=True)
class ProjectConfig:
    """Top-level project metadata."""

    name: str
    random_state: int


@dataclass(frozen=True)
class PathsConfig:
    """Filesystem locations used across the pipeline."""

    raw_dir: Path
    interim_dir: Path
    processed_dir: Path
    models_dir: Path
    reports_dir: Path
    figures_dir: Path
    metrics_csv: Path
    summary_md: Path
    raw_filename: str
    config_dir: Path

    @property
    def raw_data_path(self) -> Path:
        """Absolute path to the raw Telco CSV artifact."""
        return self.raw_dir / self.raw_filename


@dataclass(frozen=True)
class SplitConfig:
    """Train/test split parameters."""

    test_size: float
    random_state: int
    stratify_column: str


@dataclass(frozen=True)
class AssistantConfig:
    """Future Executive AI Assistant settings (disabled by default)."""

    enabled: bool
    provider: str | None
    model: str | None


@dataclass(frozen=True)
class LoggingConfig:
    """Logging level and format."""

    level: str
    format: str


@dataclass(frozen=True)
class PublicCsvSourceConfig:
    """Settings for the public HTTP CSV data source."""

    url: str
    timeout_seconds: int


@dataclass(frozen=True)
class KaggleSourceConfig:
    """Settings for the optional Kaggle API data source."""

    enabled: bool
    dataset: str
    file_name: str


@dataclass(frozen=True)
class DataSourceConfig:
    """Ordered data-source strategy for acquisition."""

    fallback_order: tuple[str, ...]
    public_csv: PublicCsvSourceConfig
    kaggle: KaggleSourceConfig


@dataclass(frozen=True)
class ValidationConfig:
    """Data-quality thresholds for ``DataValidator``."""

    max_null_fraction: float
    fail_on_duplicate_ids: bool
    fail_on_invalid_target: bool


@dataclass(frozen=True)
class TrainingConfig:
    """Model training configuration."""

    cv_folds: int
    n_iter: int
    random_state: int
    scoring_metric: str
    enabled_models: tuple[str, ...]
    search_spaces: Mapping[str, Mapping[str, list[Any]]]


@dataclass(frozen=True)
class BusinessMetricsConfig:
    """Economic assumptions for evaluation."""

    arpu: float
    offer_cost: float
    offer_success_rate: float


@dataclass(frozen=True)
class EvaluationConfig:
    """Settings for Phase 6 evaluation."""

    business_metrics: BusinessMetricsConfig
    shap_sample_size: int
    shap_local_samples: int


@dataclass(frozen=True)
class SegmentationConfig:
    """Settings for Phase 7 segmentation."""

    k_min: int
    k_max: int
    random_state: int
    pca_components: int


@dataclass(frozen=True)
class MlflowConfig:
    """Settings for MLflow tracking."""

    tracking_uri: str
    experiment_name: str


@dataclass(frozen=True)
class AppConfig:
    """Root application configuration object."""

    project: ProjectConfig
    paths: PathsConfig
    split: SplitConfig
    assistant: AssistantConfig
    logging: LoggingConfig
    data_source: DataSourceConfig
    validation: ValidationConfig
    training: TrainingConfig
    evaluation: EvaluationConfig
    segmentation: SegmentationConfig
    mlflow: MlflowConfig
    project_root: Path


def load_config(config_path: Path | str | None = None) -> AppConfig:
    """Load and validate application configuration from YAML.

    Parameters
    ----------
    config_path:
        Path to ``config.yaml``. Defaults to ``<project_root>/configs/config.yaml``.

    Returns
    -------
    AppConfig
        Fully resolved configuration with paths anchored to the project root.

    Raises
    ------
    ConfigurationError
        If the file is missing or required keys are absent/invalid.
    """
    root = _detect_project_root()
    resolved_path = Path(config_path) if config_path is not None else root / "configs" / "config.yaml"
    if not resolved_path.is_file():
        raise ConfigurationError(f"Configuration file not found: {resolved_path}")

    logger.info("Loading configuration from %s", resolved_path)
    raw = _read_yaml(resolved_path)
    return _parse_app_config(raw, project_root=root)


def _detect_project_root() -> Path:
    """Locate the repository root by walking parents for ``pyproject.toml``."""
    current = Path.cwd().resolve()
    for candidate in (current, *current.parents):
        if (candidate / "pyproject.toml").is_file() and (candidate / "configs").is_dir():
            return candidate
    package_root = Path(__file__).resolve().parents[2]
    if (package_root / "pyproject.toml").is_file():
        return package_root
    raise ConfigurationError(
        "Unable to detect project root. Run from the repository root "
        "or ensure pyproject.toml and configs/ are present."
    )


def _read_yaml(path: Path) -> Mapping[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as handle:
            payload = yaml.safe_load(handle)
    except OSError as exc:
        raise ConfigurationError(f"Failed to read configuration: {path}") from exc
    if not isinstance(payload, dict):
        raise ConfigurationError(f"Configuration root must be a mapping: {path}")
    return payload


def _parse_app_config(raw: Mapping[str, Any], *, project_root: Path) -> AppConfig:
    try:
        project = ProjectConfig(
            name=str(raw["project"]["name"]),
            random_state=int(raw["project"]["random_state"]),
        )
        paths_raw = raw["paths"]
        paths = PathsConfig(
            raw_dir=_resolve_path(project_root, paths_raw["raw_dir"]),
            interim_dir=_resolve_path(project_root, paths_raw["interim_dir"]),
            processed_dir=_resolve_path(project_root, paths_raw["processed_dir"]),
            models_dir=_resolve_path(project_root, paths_raw["models_dir"]),
            reports_dir=_resolve_path(project_root, paths_raw["reports_dir"]),
            figures_dir=_resolve_path(project_root, paths_raw["figures_dir"]),
            metrics_csv=_resolve_path(project_root, paths_raw["metrics_csv"]),
            summary_md=_resolve_path(project_root, paths_raw["summary_md"]),
            raw_filename=str(paths_raw["raw_filename"]),
            config_dir=_resolve_path(project_root, paths_raw["config_dir"]),
        )
        split = SplitConfig(
            test_size=float(raw["split"]["test_size"]),
            random_state=int(raw["split"]["random_state"]),
            stratify_column=str(raw["split"]["stratify_column"]),
        )
        assistant = AssistantConfig(
            enabled=bool(raw["assistant"]["enabled"]),
            provider=raw["assistant"].get("provider"),
            model=raw["assistant"].get("model"),
        )
        logging_cfg = LoggingConfig(
            level=str(raw["logging"]["level"]),
            format=str(raw["logging"]["format"]),
        )
        ds_raw = raw["data_source"]
        data_source = DataSourceConfig(
            fallback_order=tuple(str(item) for item in ds_raw["fallback_order"]),
            public_csv=PublicCsvSourceConfig(
                url=str(ds_raw["public_csv"]["url"]),
                timeout_seconds=int(ds_raw["public_csv"]["timeout_seconds"]),
            ),
            kaggle=KaggleSourceConfig(
                enabled=bool(ds_raw["kaggle"]["enabled"]),
                dataset=str(ds_raw["kaggle"]["dataset"]),
                file_name=str(ds_raw["kaggle"]["file_name"]),
            ),
        )
        val_raw = raw["validation"]
        validation = ValidationConfig(
            max_null_fraction=float(val_raw["max_null_fraction"]),
            fail_on_duplicate_ids=bool(val_raw["fail_on_duplicate_ids"]),
            fail_on_invalid_target=bool(val_raw["fail_on_invalid_target"]),
        )
        train_raw = raw["training"]

        # Convert nested search spaces to properly typed dictionary
        search_spaces: dict[str, dict[str, list[Any]]] = {}
        for model_name, space in train_raw["search_spaces"].items():
            search_spaces[model_name] = {k: list(v) for k, v in space.items()}

        training = TrainingConfig(
            cv_folds=int(train_raw["cv_folds"]),
            n_iter=int(train_raw["n_iter"]),
            random_state=int(train_raw["random_state"]),
            scoring_metric=str(train_raw["scoring_metric"]),
            enabled_models=tuple(str(m) for m in train_raw["enabled_models"]),
            search_spaces=search_spaces,
        )

        eval_raw = raw["evaluation"]
        biz_raw = eval_raw["business_metrics"]
        evaluation = EvaluationConfig(
            business_metrics=BusinessMetricsConfig(
                arpu=float(biz_raw["arpu"]),
                offer_cost=float(biz_raw["offer_cost"]),
                offer_success_rate=float(biz_raw["offer_success_rate"]),
            ),
            shap_sample_size=int(eval_raw["shap_sample_size"]),
            shap_local_samples=int(eval_raw["shap_local_samples"]),
        )

        seg_raw = raw.get("segmentation", {})
        segmentation = SegmentationConfig(
            k_min=int(seg_raw.get("k_min", 2)),
            k_max=int(seg_raw.get("k_max", 8)),
            random_state=int(seg_raw.get("random_state", 42)),
            pca_components=int(seg_raw.get("pca_components", 2)),
        )

        mlflow_raw = raw.get("mlflow", {})
        mlflow_config = MlflowConfig(
            tracking_uri=str(mlflow_raw.get("tracking_uri", "sqlite:///mlruns.db")),
            experiment_name=str(mlflow_raw.get("experiment_name", "Telco_Churn_Prediction"))
        )
    except KeyError as exc:
        raise ConfigurationError(f"Missing required configuration key: {exc}") from exc
    except (TypeError, ValueError) as exc:
        raise ConfigurationError(f"Invalid configuration value: {exc}") from exc

    if not data_source.fallback_order:
        raise ConfigurationError("data_source.fallback_order must not be empty")
    if not 0.0 <= validation.max_null_fraction <= 1.0:
        raise ConfigurationError("validation.max_null_fraction must be between 0 and 1")

    return AppConfig(
        project=project,
        paths=paths,
        split=split,
        assistant=assistant,
        logging=logging_cfg,
        data_source=data_source,
        validation=validation,
        training=training,
        evaluation=evaluation,
        segmentation=segmentation,
        mlflow=mlflow_config,
        project_root=project_root,
    )


def _resolve_path(project_root: Path, value: str | Path) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return (project_root / path).resolve()
