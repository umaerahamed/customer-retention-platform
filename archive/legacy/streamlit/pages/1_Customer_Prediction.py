import streamlit as st
import pandas as pd
import numpy as np
from app.utils.styles import apply_custom_css
from app.utils.data_loader import MODELS_DIR, REPORTS_DIR, load_model, load_json, show_missing_artifact_error

import os
import requests

st.set_page_config(page_title="Customer Prediction", page_icon="🔮", layout="wide")
apply_custom_css()

API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")

st.title("Customer Churn Prediction")
st.markdown("Enter customer details below to generate a live churn probability, risk level, and retention recommendation via the REST API.")

with st.form("prediction_form"):
    st.subheader("Demographics")
    col1, col2, col3 = st.columns(3)
    with col1:
        gender = st.selectbox("Gender", ["Male", "Female"])
        senior = st.selectbox("Senior Citizen", [0, 1])
    with col2:
        partner = st.selectbox("Partner", ["Yes", "No"])
    with col3:
        dependents = st.selectbox("Dependents", ["Yes", "No"])
        
    st.subheader("Account Information")
    col4, col5, col6 = st.columns(3)
    with col4:
        tenure = st.number_input("Tenure (months)", min_value=0, max_value=100, value=12)
        contract = st.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
    with col5:
        paperless = st.selectbox("Paperless Billing", ["Yes", "No"])
        payment = st.selectbox("Payment Method", ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"])
    with col6:
        monthly = st.number_input("Monthly Charges ($)", min_value=0.0, value=50.0)
        total = st.number_input("Total Charges ($)", min_value=0.0, value=600.0)
        
    st.subheader("Services")
    col7, col8, col9 = st.columns(3)
    with col7:
        phone = st.selectbox("Phone Service", ["Yes", "No"])
        multiple = st.selectbox("Multiple Lines", ["Yes", "No", "No phone service"])
    with col8:
        internet = st.selectbox("Internet Service", ["Fiber optic", "DSL", "No"])
        security = st.selectbox("Online Security", ["Yes", "No", "No internet service"])
        backup = st.selectbox("Online Backup", ["Yes", "No", "No internet service"])
    with col9:
        protection = st.selectbox("Device Protection", ["Yes", "No", "No internet service"])
        support = st.selectbox("Tech Support", ["Yes", "No", "No internet service"])
        streaming_tv = st.selectbox("Streaming TV", ["Yes", "No", "No internet service"])
        streaming_movies = st.selectbox("Streaming Movies", ["Yes", "No", "No internet service"])
        
    submit = st.form_submit_button("Predict Churn Risk", type="primary")
    
if submit:
    with st.spinner("Analyzing customer risk via API..."):
        try:
            payload = input_data.to_dict(orient="records")[0]
            response = requests.post(f"{API_URL}/predict", json=payload)
            response.raise_for_status()
            result = response.json().get("prediction", {})
            
            prob = result.get("probability", 0.0)
            risk = result.get("risk_level", "Unknown")
            action = result.get("action", "No action")
            
            if risk == "High": color = "red"
            elif risk == "Medium": color = "orange"
            else: color = "green"
            
            st.subheader("Prediction Results")
            
            r1, r2, r3 = st.columns(3)
            with r1:
                st.metric("Churn Probability", f"{prob:.1%}")
            with r2:
                st.markdown(f"**Risk Level**: <span style='color:{color}; font-size:1.2rem; font-weight:bold;'>{risk}</span>", unsafe_allow_html=True)
            with r3:
                st.info(f"**Action**: {action}")
                
        except Exception as e:
            st.error(f"Failed to connect to Prediction API: {e}")
            
        # We can no longer do live SHAP purely from the API response unless we build an endpoint for it.
        # But we can still load the model locally just for SHAP if we want, or skip it.
        # Given the requirements "consume FastAPI endpoints wherever practical", let's skip live SHAP or wrap it in a try/except for local fallback.
        try:
            pipeline = load_model(MODELS_DIR / "churn_pipeline.joblib")
            if pipeline:
                import shap
                st.markdown("#### Top Contributing Factors")
                preprocessor = pipeline.named_steps.get("preprocessor")
                clf = pipeline.named_steps.get("classifier")
                
                # Convert back to DataFrame for preprocessor
                df = pd.DataFrame([input_data])
                X_trans = preprocessor.transform(df)
                if hasattr(X_trans, "toarray"):
                    X_trans = X_trans.toarray()
                    
                explainer = shap.TreeExplainer(clf)
                shap_vals = explainer.shap_values(X_trans)
                if isinstance(shap_vals, list):
                    shap_vals = shap_vals[1]
                    
                fn_path = MODELS_DIR / "feature_names.json"
                if fn_path.exists():
                    import json
                    with fn_path.open() as f:
                        feature_names = json.load(f)
                else:
                    feature_names = [f"Feature {i}" for i in range(X_trans.shape[1])]
                    
                contribs = pd.DataFrame({
                    "Feature": feature_names,
                    "Impact": shap_vals[0]
                })
                contribs["Absolute Impact"] = contribs["Impact"].abs()
                contribs = contribs.sort_values(by="Absolute Impact", ascending=False).head(5)
                
                import plotly.express as px
                contribs["Direction"] = np.where(contribs["Impact"] > 0, "Increases Risk", "Decreases Risk")
                fig = px.bar(contribs, x="Impact", y="Feature", color="Direction", orientation="h",
                             color_discrete_map={"Increases Risk": "red", "Decreases Risk": "green"})
                fig.update_layout(yaxis={'categoryorder':'total ascending'})
                st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.warning("Live SHAP explanations are unavailable.")
