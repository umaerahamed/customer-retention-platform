import streamlit as st
from app.utils.styles import apply_custom_css
from app.utils.data_loader import REPORTS_DIR, load_json, show_missing_artifact_error
from PIL import Image

st.set_page_config(page_title="Explainability (SHAP)", page_icon="🧠", layout="wide")
apply_custom_css()

st.title("Model Explainability")
st.markdown("Understand what drives the model's decisions globally and for individual high-risk customers.")

tab1, tab2 = st.tabs(["Global Explainability", "Individual Customer Explanations"])

with tab1:
    st.header("Global Feature Importance")
    st.markdown("This summary plot shows the overall impact of features on churn across the entire test set. Red indicates higher feature values, blue indicates lower.")
    
    shap_png = REPORTS_DIR / "shap_summary.png"
    if shap_png.exists():
        st.image(Image.open(shap_png), use_container_width=True)
    else:
        st.warning("Global SHAP summary plot not found. Run Phase 6 with SHAP installed.")

with tab2:
    st.header("Individual Explanations")
    local_exp = load_json(REPORTS_DIR / "shap_local_explanations.json")
    
    if local_exp is None:
        st.warning("Local SHAP explanations not found. Run Phase 6.")
    else:
        st.subheader("Highest Risk Customer Profile")
        high_risk = local_exp.get("highest_risk", {})
        if high_risk:
            st.markdown(f"**Predicted Probability**: `{high_risk.get('probability', 0):.1%}`")
            st.write("Top driving factors for this customer:")
            import pandas as pd
            df = pd.DataFrame(high_risk.get("top_features", []))
            if not df.empty:
                st.dataframe(df, use_container_width=True)
                
        st.divider()
        
        st.subheader("Lowest Risk Customer Profile")
        low_risk = local_exp.get("lowest_risk", {})
        if low_risk:
            st.markdown(f"**Predicted Probability**: `{low_risk.get('probability', 0):.1%}`")
            st.write("Top protective factors for this customer:")
            df = pd.DataFrame(low_risk.get("top_features", []))
            if not df.empty:
                st.dataframe(df, use_container_width=True)
