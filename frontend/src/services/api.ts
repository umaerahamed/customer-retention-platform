import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1",
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 15000,
});

export interface PredictionRequest {
  gender: "Male" | "Female";
  SeniorCitizen: 0 | 1;
  Partner: "Yes" | "No";
  Dependents: "Yes" | "No";
  tenure: number;
  PhoneService: "Yes" | "No";
  MultipleLines: "Yes" | "No" | "No phone service";
  InternetService: "DSL" | "Fiber optic" | "No";
  OnlineSecurity: "Yes" | "No" | "No internet service";
  OnlineBackup: "Yes" | "No" | "No internet service";
  DeviceProtection: "Yes" | "No" | "No internet service";
  TechSupport: "Yes" | "No" | "No internet service";
  StreamingTV: "Yes" | "No" | "No internet service";
  StreamingMovies: "Yes" | "No" | "No internet service";
  Contract: "Month-to-month" | "One year" | "Two year";
  PaperlessBilling: "Yes" | "No";
  PaymentMethod:
    | "Electronic check"
    | "Mailed check"
    | "Bank transfer (automatic)"
    | "Credit card (automatic)";
  MonthlyCharges: number;
  TotalCharges: number;
}

export interface FeatureContribution {
  feature: string;
  value: string;
  impact: number;
  direction: "increases_risk" | "decreases_risk";
  constituent_count: number;
}

export interface PredictionResult {
  probability: number;
  threshold: number;
  predicted_class: "Churn" | "Retained";
  shap_unit: "log_odds";
  base_value: number;
  total_shap_contribution: number;
  top_factors: FeatureContribution[];
  suggested_next_step: string;
  model_version: string;
  prediction_timestamp: string;
}

export interface PredictionResponse {
  status: string;
  request_id: string;
  prediction: PredictionResult;
}

export interface EvaluationResponse {
  roc_auc: number;
  accuracy: number;
  precision: number;
  recall: number;
  f1: number;
  optimal_threshold: number;
  brier_score: number;
  model_version: string;
  evaluated_at: string;
  total_dataset_rows: number;
  train_rows: number;
  test_rows: number;
  methodology_note: string;
}

export interface HealthResponse {
  status: string;
  version: string;
  model_loaded: boolean;
  explainer_loaded: boolean;
}

export interface ModelInfoResponse {
  model_version: string;
  model_type: string;
  optimal_threshold: number;
  raw_features: number;
  transformed_features: number;
}

export function extractApiError(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data = error.response?.data as
      | { message?: string; detail?: string; details?: Array<{ loc?: string[]; msg?: string }> }
      | undefined;
    if (data?.details && Array.isArray(data.details) && data.details.length > 0) {
      const first = data.details[0];
      const field = first.loc ? first.loc.join(".") : "input";
      return `${data.message || "Validation failed"} (${field}: ${first.msg || "invalid value"})`;
    }
    if (data?.message) return data.message;
    if (data?.detail) return data.detail;
    if (error.code === "ECONNABORTED") return "Request timed out while waiting for the prediction API.";
    if (!error.response) {
      return "Unable to reach the prediction API. Verify the FastAPI server is running.";
    }
    return `API returned status ${error.response.status}.`;
  }
  return "An unexpected error occurred while requesting a prediction.";
}

export async function predictChurn(payload: PredictionRequest): Promise<PredictionResult> {
  const { data } = await api.post<PredictionResponse>("/predict", payload);
  return data.prediction;
}

export async function fetchEvaluation(): Promise<EvaluationResponse> {
  const { data } = await api.get<EvaluationResponse>("/evaluation");
  return data;
}

export async function fetchHealth(): Promise<HealthResponse> {
  const { data } = await api.get<HealthResponse>("/health");
  return data;
}

export async function fetchModelInfo(): Promise<ModelInfoResponse> {
  const { data } = await api.get<ModelInfoResponse>("/model_info");
  return data;
}
