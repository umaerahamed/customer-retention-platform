# Telco Customer Churn Prediction

Enterprise-quality classic ML system for subscriber churn / retention prediction on the IBM Telco Customer Churn dataset.

## Purpose

This repository demonstrates a production-style machine learning workflow suitable for a Data Scientist portfolio:

- Data ingestion and validation
- Preprocessing and feature engineering
- Exploratory data analysis
- Customer segmentation (K-Means)
- Multi-model churn prediction (Logistic Regression, Random Forest, XGBoost with RandomizedSearchCV)
- Evaluation and SHAP explainability
- Multi-page Streamlit SaaS dashboard
- Docker deployment and GitHub Actions CI

## Requirements

- Python 3.12+

## Quick setup (Phase 1)

```bash
cd telco-churn-ml
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
pip install -e .
```

Verify the package:

```bash
python -c "from telco_churn.logging_config import setup_logging; setup_logging()"
pytest
```

## Project layout

| Path | Role |
|------|------|
| `src/telco_churn/` | Installable application package |
| `src/telco_churn/interfaces/` | Ports for DI and future Executive AI Assistant |
| `configs/` | YAML configuration (`assistant.enabled: false` until wired) |
| `data/` | Raw / interim / processed datasets |
| `models/` | Joblib artifacts and champion pointer |
| `reports/` | `figures/`, `metrics.csv`, `summary.md` |
| `app/` | Streamlit SaaS (later phase) |
| `scripts/` | CLI entrypoints (later phases) |
| `tests/` | Pytest suite |

## Data download (Phase 2)

Primary source (documented public CSV):

`https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv`

Optional fallback: Kaggle API (`blastchar/telco-customer-churn`) when `KAGGLE_USERNAME` / `KAGGLE_KEY` or `~/.kaggle/kaggle.json` are present.

## 4. Evaluate the Model (Phase 6)
```bash
python scripts/run_evaluation.py
```

## 5. Segment Customers (Phase 7)
```bash
python scripts/run_segmentation.py
```

---

# 🚀 Production Deployment (Phase 8 & 9)

The project includes a full-stack containerized production deployment utilizing **FastAPI** (Backend REST API) and a modern **Next.js 15 React Frontend** (Enterprise SaaS Dashboard).

## Architecture
The system follows a microservice MLOps architecture leveraging React, FastAPI, MLflow, and Grafana:

1. **Next.js React Frontend** → Enterprise SaaS Dashboard UI built with TailwindCSS, shadcn/ui, TanStack Query, and Recharts.
2. **FastAPI (REST API)** → Serves real-time predictions via Joblib pipelines (Integration in Phase 9).
3. **MLflow** → Centralizes Experiment Tracking and Model Registry.
4. **Prometheus & Grafana** → Captures and visualizes inference telemetry and performance metrics.
5. **Evidently AI & DVC** → Handles dataset drift detection and Data Version Control.

## Environment Setup
Configuration is strictly managed through `.env` files. Ensure you have the required variables (see `.env.example`).

```bash
cp .env.example .env.production
```

## Running via Docker Compose

To spin up the entire application stack seamlessly:

```bash
docker compose up --build -d
```

### Accessing the Services
- **React Frontend**: `http://localhost:3000`
- **FastAPI Swagger UI**: `http://localhost:8000/docs`
- **FastAPI ReDoc**: `http://localhost:8000/redoc`
- **MLflow UI**: `http://localhost:5000`
- **Grafana Dashboard**: `http://localhost:3000` (Data Source: Prometheus)

## API Usage Examples

### 1. Health Check
```bash
curl -X GET "http://localhost:8000/health"
```

### 2. Predict Customer Churn
```bash
curl -X POST "http://localhost:8000/api/v1/predict" \
     -H "Content-Type: application/json" \
     -d '{
       "gender": "Female",
       "SeniorCitizen": 0,
       "Partner": "Yes",
       "Dependents": "No",
       "tenure": 12,
       "PhoneService": "No",
       "MultipleLines": "No phone service",
       "InternetService": "DSL",
       "OnlineSecurity": "No",
       "OnlineBackup": "Yes",
       "DeviceProtection": "No",
       "TechSupport": "No",
       "StreamingTV": "No",
       "StreamingMovies": "No",
       "Contract": "Month-to-month",
       "PaperlessBilling": "Yes",
       "PaymentMethod": "Electronic check",
       "MonthlyCharges": 29.85,
       "TotalCharges": 29.85
     }'
```

```bash
python scripts/download_data.py
python scripts/run_validation.py
python scripts/run_preprocessing.py
```

Ingestion depends on a `DataSource` abstraction (`PublicCSVDataSource`, `KaggleDataSource`, reserved `FutureDatabaseDataSource`).

Validation writes to `reports/metrics.csv` and `reports/summary.md` (no JSON validation report).

Preprocessing fits exclusively on the training split and persists:
- `models/feature_pipeline.joblib`
- `models/feature_names.json`
- `models/pipeline_metadata.json` (includes engineered-feature business rationales)
- `data/processed/train.csv` / `test.csv`

## Status

**Phase 4 (preprocessing + feature engineering) complete.** Further phases require explicit approval before implementation.

## License

MIT (portfolio / educational use).
