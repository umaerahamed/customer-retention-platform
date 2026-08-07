# AI-Powered Customer Retention Platform

> Enterprise-grade SaaS platform for customer churn prediction, explainable AI, customer segmentation, and business intelligence.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Next.js](https://img.shields.io/badge/Next.js-15-black)
![React](https://img.shields.io/badge/React-19-61DAFB)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-ML-orange)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Project Overview

The AI-Powered Customer Retention Platform is an enterprise-style machine learning SaaS application designed to help telecom companies identify customers who are likely to churn.

Instead of simply predicting whether a customer will leave, the platform also explains **why** the prediction was made using Explainable AI (SHAP), groups customers into meaningful business segments using K-Means clustering, and presents actionable insights through an interactive dashboard.

The project demonstrates a complete end-to-end machine learning workflow—from data preprocessing and model training to deployment with FastAPI and a modern Next.js frontend.

---

## Key Features

- End-to-end Machine Learning pipeline
- Customer churn prediction
- Explainable AI using SHAP
- Customer segmentation using K-Means
- FastAPI REST backend
- Next.js 15 frontend
- Interactive analytics dashboard
- Real-time prediction APIs
- Model evaluation metrics
- Production-ready architecture


---

# Tech Stack

| Category | Technologies |
|----------|--------------|
| Frontend | Next.js 15, React, TypeScript, Tailwind CSS, shadcn/ui, Recharts |
| Backend | FastAPI, Pydantic, Uvicorn |
| Machine Learning | Scikit-learn, SHAP, K-Means |
| Database | PostgreSQL |
| Data Processing | Pandas, NumPy |
| Visualization | Matplotlib, Recharts |
| API | REST APIs, Axios, TanStack Query |
| Deployment | Docker (Phase 10) |
| MLOps | MLflow, DVC, Prometheus, Grafana (Upcoming) |

---
# System Architecture

```text
                    ┌──────────────────────────────┐
                    │      Next.js Frontend        │
                    │ React • TypeScript • UI      │
                    └──────────────┬───────────────┘
                                   │
                              Axios REST API
                                   │
                    ┌──────────────▼───────────────┐
                    │      FastAPI Backend         │
                    │ Prediction & Business Logic  │
                    └──────────────┬───────────────┘
                                   │
      ┌────────────────────────────┼─────────────────────────────┐
      │                            │                             │
      ▼                            ▼                             ▼
 Churn Model                 SHAP Explainability          Customer Segmentation
(Random Forest)              Feature Importance             K-Means + PCA
      │                            │                             │
      └────────────────────────────┼─────────────────────────────┘
                                   │
                           Business Recommendations
```

---
# Features

### Machine Learning

- Customer churn prediction
- Automated preprocessing pipeline
- Multiple model training and evaluation
- Random Forest champion model
- Probability-based predictions

### Explainable AI

- SHAP feature importance
- Local prediction explanations
- Global feature importance
- Business-friendly explanations

### Customer Analytics

- Customer segmentation
- K-Means clustering
- PCA visualization
- Business insights dashboard

### Enterprise SaaS

- FastAPI REST backend
- Next.js frontend
- Responsive dashboard
- Interactive charts
- REST API integration
- Health monitoring

