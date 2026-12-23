from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from telco_churn.api.middleware.exception_handler import (
    global_exception_handler,
    validation_exception_handler,
)
from telco_churn.api.middleware.logging import api_logger, settings
from telco_churn.api.middleware.timing import TimingAndRequestIdMiddleware
from telco_churn.api.routers import evaluation, health, prediction
from telco_churn.api.services.evaluation_service import EvaluationService
from telco_churn.api.services.prediction_service import PredictionService


@asynccontextmanager
async def lifespan(app: FastAPI):
    api_logger.info("Loading churn pipeline, SHAP explainer, and evaluation summary...")
    app.state.prediction_service = PredictionService()
    app.state.evaluation_service = EvaluationService()
    api_logger.info(
        "Startup complete: model=%s threshold=%.4f",
        app.state.prediction_service._model_type,
        app.state.prediction_service._threshold,
    )
    yield
    api_logger.info("Shutting down API...")


def create_app() -> FastAPI:
    app = FastAPI(
        title="Customer Retention Platform API",
        description="Focused FastAPI service for Telco customer churn prediction and SHAP explainability.",
        version="2.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    app.add_middleware(TimingAndRequestIdMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, global_exception_handler)

    @app.get("/", tags=["System"], include_in_schema=False)
    @app.get("/api/v1/", tags=["System"], include_in_schema=False)
    def root():
        return {
            "service": "Customer Retention Platform API",
            "version": "2.0.0",
            "docs": "/docs",
        }

    app.include_router(health.router, prefix="/api/v1")
    app.include_router(prediction.router, prefix="/api/v1")
    app.include_router(evaluation.router, prefix="/api/v1")

    return app


app = create_app()
