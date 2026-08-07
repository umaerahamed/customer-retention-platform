import logging
import logging.handlers
from pathlib import Path
import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    api_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: list[str] = ["*"]
    model_dir: str = "models"
    report_dir: str = "reports"
    log_dir: str = "logs"
    log_level: str = "INFO"
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding='utf-8')

settings = Settings()

def setup_loggers():
    log_dir = Path(settings.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    
    class RequestIdFilter(logging.Filter):
        def filter(self, record):
            if not hasattr(record, 'request_id'):
                from telco_churn.api.middleware.timing import request_id_contextvars
                req_id = request_id_contextvars.get()
                record.request_id = req_id if req_id else "system"
            return True

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | [%(request_id)s] | %(name)s | %(message)s"
    )
    
    # Base configuration for all logs
    root_logger = logging.getLogger()
    root_logger.setLevel(settings.log_level)
    
    req_filter = RequestIdFilter()
    
    # API logger
    api_handler = logging.handlers.RotatingFileHandler(
        log_dir / "api.log", maxBytes=10485760, backupCount=5
    )
    api_handler.setFormatter(formatter)
    api_handler.addFilter(req_filter)
    
    # Predictions logger
    pred_logger = logging.getLogger("predictions")
    pred_logger.setLevel(logging.INFO)
    pred_logger.propagate = False
    pred_handler = logging.handlers.RotatingFileHandler(
        log_dir / "predictions.log", maxBytes=10485760, backupCount=5
    )
    pred_handler.setFormatter(formatter)
    pred_handler.addFilter(req_filter)
    pred_logger.addHandler(pred_handler)
    
    # Errors logger
    err_logger = logging.getLogger("errors")
    err_logger.setLevel(logging.ERROR)
    err_logger.propagate = False
    err_handler = logging.handlers.RotatingFileHandler(
        log_dir / "errors.log", maxBytes=10485760, backupCount=5
    )
    err_handler.setFormatter(formatter)
    err_handler.addFilter(req_filter)
    err_logger.addHandler(err_handler)
    
    # Add handler to telco_churn
    telco_logger = logging.getLogger("telco_churn")
    telco_logger.setLevel(settings.log_level)
    telco_logger.addHandler(api_handler)
    
    return telco_logger, pred_logger, err_logger

api_logger, pred_logger, err_logger = setup_loggers()
