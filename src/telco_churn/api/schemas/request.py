from pydantic import BaseModel, Field

class PredictionRequest(BaseModel):
    gender: str = Field(..., description="Male or Female", examples=["Female"])
    SeniorCitizen: int = Field(..., description="1 for senior citizen, 0 otherwise", examples=[0])
    Partner: str = Field(..., description="Yes or No", examples=["Yes"])
    Dependents: str = Field(..., description="Yes or No", examples=["No"])
    tenure: int = Field(..., ge=0, description="Number of months with the company", examples=[1])
    PhoneService: str = Field(..., description="Yes or No", examples=["No"])
    MultipleLines: str = Field(..., description="Yes, No, or No phone service", examples=["No phone service"])
    InternetService: str = Field(..., description="DSL, Fiber optic, or No", examples=["DSL"])
    OnlineSecurity: str = Field(..., description="Yes, No, or No internet service", examples=["No"])
    OnlineBackup: str = Field(..., description="Yes, No, or No internet service", examples=["Yes"])
    DeviceProtection: str = Field(..., description="Yes, No, or No internet service", examples=["No"])
    TechSupport: str = Field(..., description="Yes, No, or No internet service", examples=["No"])
    StreamingTV: str = Field(..., description="Yes, No, or No internet service", examples=["No"])
    StreamingMovies: str = Field(..., description="Yes, No, or No internet service", examples=["No"])
    Contract: str = Field(..., description="Month-to-month, One year, or Two year", examples=["Month-to-month"])
    PaperlessBilling: str = Field(..., description="Yes or No", examples=["Yes"])
    PaymentMethod: str = Field(..., description="Electronic check, Mailed check, Bank transfer (automatic), Credit card (automatic)", examples=["Electronic check"])
    MonthlyCharges: float = Field(..., ge=0.0, description="Monthly charge amount", examples=[29.85])
    TotalCharges: float = Field(..., ge=0.0, description="Total charge amount", examples=[29.85])

class BatchPredictionRequest(BaseModel):
    customers: list[PredictionRequest] = Field(..., min_length=1, max_length=1000)
