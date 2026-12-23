from typing import Literal
from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    """Input schema matching the 19 raw customer features of the Telco churn pipeline."""

    gender: Literal["Male", "Female"] = Field(
        ..., description="Customer gender", examples=["Male"]
    )
    SeniorCitizen: Literal[0, 1] = Field(
        ..., description="1 for senior citizen, 0 otherwise", examples=[0]
    )
    Partner: Literal["Yes", "No"] = Field(
        ..., description="Whether the customer has a partner", examples=["Yes"]
    )
    Dependents: Literal["Yes", "No"] = Field(
        ..., description="Whether the customer has dependents", examples=["Yes"]
    )
    tenure: int = Field(
        ..., ge=0, le=120, description="Months with the company", examples=[12]
    )
    PhoneService: Literal["Yes", "No"] = Field(
        ..., description="Phone service subscription", examples=["Yes"]
    )
    MultipleLines: Literal["Yes", "No", "No phone service"] = Field(
        ..., description="Multiple phone lines status", examples=["No"]
    )
    InternetService: Literal["DSL", "Fiber optic", "No"] = Field(
        ..., description="Internet service type", examples=["Fiber optic"]
    )
    OnlineSecurity: Literal["Yes", "No", "No internet service"] = Field(
        ..., description="Online security add-on", examples=["No"]
    )
    OnlineBackup: Literal["Yes", "No", "No internet service"] = Field(
        ..., description="Online backup add-on", examples=["No"]
    )
    DeviceProtection: Literal["Yes", "No", "No internet service"] = Field(
        ..., description="Device protection add-on", examples=["Yes"]
    )
    TechSupport: Literal["Yes", "No", "No internet service"] = Field(
        ..., description="Tech support add-on", examples=["No"]
    )
    StreamingTV: Literal["Yes", "No", "No internet service"] = Field(
        ..., description="Streaming TV add-on", examples=["Yes"]
    )
    StreamingMovies: Literal["Yes", "No", "No internet service"] = Field(
        ..., description="Streaming movies add-on", examples=["Yes"]
    )
    Contract: Literal["Month-to-month", "One year", "Two year"] = Field(
        ..., description="Contract term", examples=["Month-to-month"]
    )
    PaperlessBilling: Literal["Yes", "No"] = Field(
        ..., description="Paperless billing enrollment", examples=["Yes"]
    )
    PaymentMethod: Literal[
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    ] = Field(
        ..., description="Payment method", examples=["Electronic check"]
    )
    MonthlyCharges: float = Field(
        ..., ge=0.0, le=1000.0, description="Monthly charge amount ($)", examples=[89.5]
    )
    TotalCharges: float = Field(
        ..., ge=0.0, le=100000.0, description="Total charge amount ($)", examples=[1050.0]
    )
