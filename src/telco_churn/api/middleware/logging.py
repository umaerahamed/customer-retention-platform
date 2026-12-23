import logging
import sys
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    api_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    model_dir: str = "models"
    report_dir: str = "reports"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()


def setup_loggers():
    class RequestIdFilter(logging.Filter):
        def filter(self, record):
            if not hasattr(record, "request_id"):
                from telco_churn.api.middleware.timing import request_id_contextvars

                req_id = request_id_contextvars.get()
                record.request_id = req_id if req_id else "system"
            return True

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | [%(request_id)s] | %(name)s | %(message)s"
    )
    req_filter = RequestIdFilter()

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    stream_handler.addFilter(req_filter)

    telco_logger = logging.getLogger("telco_churn")
    telco_logger.setLevel(settings.log_level)
    if not telco_logger.handlers:
        telco_logger.addHandler(stream_handler)
    telco_logger.propagate = False

    pred_logger = logging.getLogger("telco_churn.predictions")
    pred_logger.setLevel(logging.INFO)
    if not pred_logger.handlers:
        pred_logger.addHandler(stream_handler)
    pred_logger.propagate = False

    err_logger = logging.getLogger("telco_churn.errors")
    err_logger.setLevel(logging.ERROR)
    if not err_logger.handlers:
        err_logger.addHandler(stream_handler)
    err_logger.propagate = False

    return telco_logger, pred_logger, err_logger


api_logger, pred_logger, err_logger = setup_loggers()
