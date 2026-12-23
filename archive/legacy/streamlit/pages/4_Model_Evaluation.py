import streamlit as st
import streamlit.components.v1 as components
from app.utils.styles import apply_custom_css
from app.utils.data_loader import REPORTS_DIR, load_json, show_missing_artifact_error

st.set_page_config(page_title="Model Evaluation", page_icon="📈", layout="wide")
apply_custom_css()

st.title("Model Evaluation Metrics")
st.markdown("Detailed diagnostic plots assessing the predictive performance of the deployed classifier.")

eval_summary = load_json(REPORTS_DIR / "evaluation_summary.json")
if eval_summary is None:
    show_missing_artifact_error("reports/evaluation_summary.json", "6 (Evaluation)", "python scripts/run_evaluation.py")

st.markdown(f"**Optimal Classification Threshold**: `{eval_summary.get('Optimal threshold', 0.5):.3f}`")

figs_dir = REPORTS_DIR / "figures"

def render_html_plot(path):
    if path.exists():
        with path.open() as f:
            components.html(f.read(), height=500)
    else:
        st.warning(f"Plot {path.name} not found.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("ROC Curve")
    render_html_plot(figs_dir / "roc_curve.html")
    
    st.subheader("Confusion Matrix")
    render_html_plot(figs_dir / "confusion_matrix.html")

with col2:
    st.subheader("Precision-Recall Curve")
    render_html_plot(figs_dir / "pr_curve.html")
    
    st.subheader("Calibration Curve")
    render_html_plot(figs_dir / "calibration_curve.html")
