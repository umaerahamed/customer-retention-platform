# Customer Retention Platform 2.0

A streamlined, explainable Telco customer churn prediction application built with **FastAPI**, **scikit-learn**, **SHAP**, and a single-page **Next.js** interface.

This v2 refactor preserves the verified **GradientBoostingClassifier** pipeline (`0.845` holdout ROC-AUC, `0.631511` probability on the baseline sample) while removing redundant runtime complexity (Prometheus, Grafana, MLflow server, DVC orchestration, drift mocks, K-Means segmentation endpoints, legacy Streamlit, and placeholder dashboard pages).

---

## Architecture

### Before (v1) vs. After (v2)

| Layer | v1 (Original) | v2 (Streamlined) |
| :--- | :--- | :--- |
| **Frontend** | 9-page Next.js dashboard with sidebar, placeholder charts, hardcoded 89% demo gauge, and a 5-field prediction form causing `422` errors | Single-page light-mode Next.js app with 3 presets, all 19 validated fields, empty pre-prediction state, probability cutoff bar, grouped SHAP chart, and real model metrics |
| **API Endpoints** | 9+ endpoints (`/predict`, `/batch_predict`, `/segments`, `/metrics`, `/monitoring/drift`, `/evaluation`, `/health`, `/model_info`, `/`) | 4 primary endpoints (`/api/v1/health`, `/api/v1/model_info`, `/api/v1/predict`, `/api/v1/evaluation`) |
| **SHAP Explainability** | Un-grouped raw features (`Contract_Month-to-month` + `is_month_to_month` duplicated) with silent fallback | Additive log-odds grouping per customer concept (`Contract`, `Tenure`, `Internet Service`, `Payment Method`, etc.) with explicit log-odds unit disclosure |
| **Evaluation Response** | Double-nested `/evaluation` (`data.metrics.metrics`) + ROI/discount claims | Flat `/evaluation` response + explicit holdout-threshold limitation disclosure |
| **Dependencies** | Single `requirements.txt` mixing inference, Streamlit, MLflow, DVC, Evidently, Jupyter, Kaggle | Split `requirements-inference.txt` (runtime only) and `requirements-offline.txt` (training, plotting, pytest) |

### Runtime Flow

```text
Next.js Single-Page UI (port 3000)
  └── POST /api/v1/predict (19 raw customer fields)
        └── FastAPI + PredictionRequest validation (Pydantic v2)
              └── PredictionService (loaded once at lifespan startup)
                    ├── models/churn_pipeline.joblib
                    │     ├── preprocessing (TotalChargesCleaner -> FeatureEngineer -> ColumnDropper -> ColumnTransformer -> 57 features)
                    │     └── GradientBoostingClassifier -> churn probability
                    ├── Cutoff check against reports/evaluation_summary.json ("Optimal threshold": 0.3463)
                    └── shap.TreeExplainer -> grouped additive log-odds feature contributions
```

---

## Project Structure

```text
customer-retention-platform-v2/
├── archive/                     # Archived v1 modules (Streamlit, Prometheus/Grafana, DVC, MLflow, drift, segmentation, old UI pages)
├── configs/config.yaml          # Training/evaluation configuration
├── data/                        # Raw and processed IBM Telco datasets (7,043 rows)
├── frontend/                    # Single-page Next.js 16 + Tailwind CSS UI
│   └── src/
│       ├── app/page.tsx         # Predictor, SHAP explanation, and About the Model
│       ├── data/samples.ts      # Sample customer presets (all 19 fields)
│       └── services/api.ts      # Typed Axios API client
├── models/
│   ├── churn_pipeline.joblib    # Preserved preprocessing + GradientBoostingClassifier pipeline
│   ├── feature_names.json       # 57 transformed feature names
│   └── pipeline_metadata.json   # Split sizes & engineered feature metadata
├── reports/
│   └── evaluation_summary.json  # Saved holdout evaluation metrics & optimal threshold (0.3463)
├── scripts/                     # Offline pipeline CLIs (download, validate, preprocess, train, evaluate)
├── src/telco_churn/
│   ├── api/                     # Streamlined FastAPI app, routers, schemas, middleware, services
│   ├── data/                    # Ingestion & schema validation
│   ├── preprocessing/           # Required sklearn transformers & feature registry (used by churn_pipeline.joblib)
│   ├── training/                # Offline model training
│   └── evaluation/              # Offline evaluation & SHAP reports
├── tests/                       # Unit and API integration tests
├── requirements-inference.txt   # Lean runtime dependencies
├── requirements-offline.txt     # Offline training, plotting, and test dependencies
├── requirements.txt             # Points to requirements-inference.txt
├── render.yaml                  # Two-service Render deployment blueprint
└── verify_api.py                # Live API baseline verification script
```

---

## Local Setup & Execution

### 1. Python Backend

```powershell
# Create and activate isolated virtual environment (Python 3.12+ / verified on 3.14.0)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install lean runtime dependencies + editable package (or requirements-offline.txt for training/tests)
pip install -r requirements-offline.txt
pip install --no-deps -e .

# Start the FastAPI backend
python -m uvicorn telco_churn.api.main:app --host 127.0.0.1 --port 8000
```

- API docs: `http://127.0.0.1:8000/docs`
- Smoke verification (in a second terminal): `python verify_api.py`
- Run test suite (Windows temp-safe command): `pytest tests -v --basetemp=$env:TEMP\pytest_telco`

### 2. Next.js Frontend

```powershell
cd frontend
npm install
npm run dev
```

- App URL: `http://localhost:3000`
- Optional override: set `NEXT_PUBLIC_API_URL` in `frontend/.env.local` (defaults to `http://localhost:8000/api/v1`).

---

## Model & Evaluation Caveats

- **Dataset:** Public IBM Telco Customer Churn benchmark (`7,043` rows: `5,634` train / `1,409` stratified holdout test).
- **Holdout Threshold Limitation:** The decision cutoff (`0.3463`) was selected by maximizing F1 on the `1,409`-row holdout test set (`reports/evaluation_summary.json`). Therefore, threshold-dependent metrics (`Accuracy: 78.4%`, `Precision: 57.3%`, `Recall: 72.7%`, `F1: 0.641`) are not an independent evaluation on unseen production data.
- **SHAP Interpretation:** Contributions are reported in additive **log-odds** relative to the model baseline (`-1.472`), not probability percentage points, and do not imply causal relationships.

---

## Render Deployment

The root `render.yaml` defines two Render web services. The backend installs inference dependencies and serves FastAPI on Render's assigned port. The frontend builds with `npm ci && npm run build` and starts with `npm run start`.

1. In Render, create a Blueprint from this GitHub repository and select the branch containing V2.
2. Confirm the backend's public URL after its first deployment. Set the frontend's `NEXT_PUBLIC_API_URL` to that URL followed by `/api/v1` and rebuild the frontend if the URL differs from the example in `render.yaml`.
3. Confirm the frontend's assigned URL matches the backend's configured `CORS_ORIGINS` value.
4. Open the frontend, check the API status, and run the baseline sample. The backend health endpoint is `/api/v1/health`.

The service names and URLs in the blueprint are defaults. Render may assign different public URLs. No deployment has been performed as part of local verification.

## Baseline verification

The sample in verify_api.py must return probability 0.6315110717701137, threshold 0.3462836128402705, and class Churn. The verification script uses an absolute probability tolerance of 1e-9. API tests compare direct model and API probabilities and reconstruct probability from the SHAP base value plus total log-odds contributions using the sigmoid function. Displayed top factors are a subset of grouped contributions.


## Local verification results

- Pytest: 83 passed, 69 warnings.
- Frontend ESLint and production build passed.
- Live baseline: 0.6315110717701137, Churn, cutoff 0.3462836128402705.
- Ten sequential local HTTP predictions, including SHAP, had median latency 260.6 ms and maximum 385.8 ms. Results depend on the machine and concurrent load.
- The installed offline environment contained 59 Python distributions.
- Backend lifespan model and explainer initialization took approximately 16.2 seconds in the observed startup log, excluding interpreter launch.
