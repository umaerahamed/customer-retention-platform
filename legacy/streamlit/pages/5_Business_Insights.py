import streamlit as st
from app.utils.styles import apply_custom_css
from app.utils.data_loader import REPORTS_DIR, load_json, load_markdown, show_missing_artifact_error

st.set_page_config(page_title="Business Insights", page_icon="💼", layout="wide")
apply_custom_css()

st.title("Business Insights & ROI")
st.markdown("Translating machine learning performance into actionable business impact.")

eval_summary = load_json(REPORTS_DIR / "evaluation_summary.json")
if eval_summary is None:
    show_missing_artifact_error("reports/evaluation_summary.json", "6 (Evaluation)", "python scripts/run_evaluation.py")

roi_data = eval_summary.get("ROI", {})

st.subheader("Retention Campaign ROI Estimation")
st.markdown("Based on applying retention interventions to customers above the optimal risk threshold.")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("High-Risk Targets", f"{roi_data.get('true_churners_targeted', 0):,}")
with col2:
    st.metric("Cost of Intervention", f"${roi_data.get('cost_of_intervention', 0):,.2f}")
with col3:
    st.metric("Revenue Saved", f"${roi_data.get('revenue_saved', 0):,.2f}")
with col4:
    st.metric("Net Savings", f"${roi_data.get('net_savings', 0):,.2f}", f"{roi_data.get('roi_percentage', 0):.1f}% ROI")

st.divider()

st.subheader("Executive Recommendations")

md_report = load_markdown(REPORTS_DIR / "model_report.md")
if md_report:
    # We can extract or just display the whole report
    st.markdown(md_report)
else:
    st.warning("Executive Markdown report is unavailable. Ensure Phase 6 completed.")
