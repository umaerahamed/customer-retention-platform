# 🚀 AI-Powered Customer Retention Platform

Enterprise SaaS platform for predicting customer churn using Machine Learning, FastAPI, and Next.js with real-time explainability, customer segmentation, and business analytics.

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green?logo=fastapi)
![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB?logo=react)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

# 📌 Project Overview

Customer churn is one of the biggest challenges faced by subscription-based businesses. Losing existing customers directly impacts revenue and long-term growth.

This project is a production-style AI-powered customer retention platform that predicts customer churn using Machine Learning while providing explainable predictions, customer segmentation, and actionable business insights through a modern SaaS dashboard.

Unlike traditional ML notebooks, this project follows an enterprise architecture with a decoupled FastAPI backend and a modern React-based frontend.

---

# ✨ Features

- 🤖 Real-time Customer Churn Prediction
- 📊 Interactive SaaS Dashboard
- 🧠 SHAP Explainability
- 👥 Customer Segmentation using K-Means
- 📈 Model Evaluation Dashboard
- 📉 ROC Curve & Precision-Recall Analysis
- 📋 Business Insights & Reports
- ⚡ FastAPI REST APIs
- 🎨 Next.js + React Frontend
- 🐳 Docker Support
- 📡 Monitoring Endpoints
- 🔄 CI/CD Ready

---

# 🏗️ System Architecture

```
                        +-----------------------+
                        |   Customer Data       |
                        +-----------+-----------+
                                    |
                                    v
                        +-----------------------+
                        |   FastAPI Backend     |
                        |  REST API Endpoints   |
                        +-----------+-----------+
                                    |
               +--------------------+--------------------+
               |                    |                    |
               v                    v                    v
     +----------------+    +----------------+    +----------------+
     | Churn Model    |    | SHAP           |    | K-Means        |
     | Scikit-learn   |    | Explainability |    | Segmentation   |
     +----------------+    +----------------+    +----------------+
               \                    |                    /
                \                   |                   /
                 +------------------+------------------+
                                    |
                                    v
                        +-----------------------+
                        |   Next.js Frontend    |
                        |   React + TypeScript  |
                        +-----------+-----------+
                                    |
        +-------------+-------------+-------------+-------------+
        |             |             |             |             |
        v             v             v             v             v
 +-------------+ +-------------+ +-------------+ +-------------+ +-------------+
 | Dashboard   | | Prediction  | | SHAP View   | | Segments    | | Monitoring |
 +-------------+ +-------------+ +-------------+ +-------------+ +-------------+
```
```

---

# 🛠 Tech Stack

| Category | Technologies |
|-----------|--------------|
| Programming Language | Python, TypeScript |
| Backend | FastAPI |
| Frontend | Next.js 15, React, Tailwind CSS |
| Machine Learning | Scikit-learn, SHAP, XGBoost, Random Forest, Logistic Regression |
| Customer Segmentation | K-Means, PCA |
| Data Visualization | Recharts |
| Database | PostgreSQL |
| API Communication | Axios, TanStack Query |
| Deployment | Docker |
| Monitoring | Prometheus, Grafana |
| Version Control | Git & GitHub |

---

# 🧠 Machine Learning Pipeline

The project follows a complete end-to-end Machine Learning workflow:

- Data Ingestion
- Data Validation
- Exploratory Data Analysis (EDA)
- Feature Engineering
- Data Preprocessing
- Multi-Model Training
- Hyperparameter Optimization
- Model Evaluation
- SHAP Explainability
- Customer Segmentation
- FastAPI Model Serving
- Interactive SaaS Dashboard

---

# 🌐 REST API Endpoints

## General

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | /api/v1/ | API Home |
| GET | /api/v1/health | Health Check |
| GET | /api/v1/model_info | Model Information |
| GET | /api/v1/metrics | Monitoring Metrics |

## Model

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | /api/v1/predict | Predict Customer Churn |
| POST | /api/v1/batch_predict | Batch Prediction |

## Analytics

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | /api/v1/evaluation | Model Evaluation |
| GET | /api/v1/segments | Customer Segmentation |

---

# 📂 Project Structure

```
customer-retention-platform
│
├── frontend/
├── src/
│   └── telco_churn/
│
├── models/
├── configs/
├── scripts/
├── tests/
├── reports/
├── notebooks/
├── prometheus/
├── grafana/
└── Dockerfile
```

---

# 🚀 Getting Started

## Clone Repository

```bash
git clone https://github.com/umaerahamed/customer-retention-platform.git

cd customer-retention-platform
```

## Create Virtual Environment

```bash
python -m venv venv
```

Activate Environment

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

Install Dependencies

```bash
pip install -r requirements.txt
```

---

# ▶ Run FastAPI Backend

```bash
uvicorn src.telco_churn.api.main:app --reload
```

Backend URL

```
http://localhost:8000
```

Swagger UI

```
http://localhost:8000/docs
```

---

# ▶ Run Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend URL

```
http://localhost:3000
```

---

# 📊 Dashboard Modules

The platform includes multiple enterprise-style dashboards:

- Executive Dashboard
- Customer Prediction
- Customer Segmentation
- SHAP Explainability
- Model Evaluation
- Reports
- Monitoring
- Business Insights

---

# 📸 Application Screenshots

> Screenshots will be added soon.

- Executive Dashboard
- Customer Prediction
- SHAP Explainability
- Segmentation
- Monitoring
- Reports

---

# 🚧 Future Roadmap

- MLflow Integration
- DVC Pipeline
- Docker Deployment
- Prometheus Monitoring
- Grafana Dashboards
- CI/CD Pipeline
- Kubernetes Deployment
- Cloud Deployment (AWS/Azure/GCP)

---

# 👨‍💻 Author

**Umaer Ahamed**

GitHub: https://github.com/umaerahamed

LinkedIn: *(Add your LinkedIn profile here)*

---

# ⭐ Support

If you found this project useful, consider giving it a ⭐ on GitHub.

It helps others discover the project and motivates further development.

---

## 📄 License

This project is licensed under the MIT License.
