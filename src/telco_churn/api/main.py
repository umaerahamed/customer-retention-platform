from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from telco_churn.api.middleware.logging import settings, api_logger
from telco_churn.api.middleware.timing import TimingAndRequestIdMiddleware
from telco_churn.api.middleware.exception_handler import validation_exception_handler, global_exception_handler
from telco_churn.api.routers import health, prediction, evaluation, segmentation, metrics

from telco_churn.api.services.prediction_service import PredictionService
from telco_churn.api.services.evaluation_service import EvaluationService
from telco_churn.api.services.segmentation_service import SegmentationService

@asynccontextmanager
async def lifespan(app: FastAPI):
    api_logger.info("Starting up and loading ML models/artifacts...")
    app.state.prediction_service = PredictionService()
    app.state.evaluation_service = EvaluationService()
    app.state.segmentation_service = SegmentationService()
    yield
    api_logger.info("Shutting down...")

def create_app() -> FastAPI:
    app = FastAPI(
        title="Telco Churn Prediction API",
        description="Production-ready REST API for customer churn prediction, evaluation, and segmentation.",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )
    
    # Middleware
    app.add_middleware(TimingAndRequestIdMiddleware)
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Exception Handlers
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, global_exception_handler)
    
    # Routers
    @app.get("/api/v1/", tags=["System"])
    @app.get("/", tags=["System"], include_in_schema=False)
    def root():
        return {"message": "Welcome to the Telco Churn API. Visit /docs for OpenAPI documentation."}
        
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(metrics.router, prefix="/api/v1")
    
    # Versioned API
    app.include_router(prediction.router, prefix="/api/v1")
    app.include_router(evaluation.router, prefix="/api/v1")
    app.include_router(segmentation.router, prefix="/api/v1")
    
    api_logger.info("FastAPI application initialized in %s mode", settings.api_env)
    return app

app = create_app()
