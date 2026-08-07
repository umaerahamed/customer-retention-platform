import time
import streamlit as st
import pandas as pd
from app.utils.styles import apply_custom_css
from app.utils.data_loader import REPORTS_DIR, load_json, show_missing_artifact_error

st.set_page_config(
    page_title="Telco Churn | Executive Dashboard",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)
apply_custom_css()

# Sidebar Branding & Navigation
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/GitHub_Invertocat_Logo.svg/200px-GitHub_Invertocat_Logo.svg.png", width=50)
    st.markdown("## Telco Churn ML")
    st.markdown("Enterprise MLOps Platform")
    st.markdown("---")
    st.markdown("### ⚙️ Navigation")
    st.info("Use the pages menu above to explore Predictions, Segments, and Reports.")
    st.markdown("---")
    st.markdown("**System Status:** 🟢 All Systems Operational")

st.title("🏢 Executive Dashboard")
st.markdown("High-level key performance indicators and business overview of the deployed Customer Churn System.")

# Skeleton Loader Simulation & Progress Bar
progress_bar = st.progress(0)
status_text = st.empty()

for percent_complete in range(0, 101, 20):
    time.sleep(0.1)
    progress_bar.progress(percent_complete)
    status_text.text(f"Initializing dashboard modules... {percent_complete}%")

progress_bar.empty()
status_text.empty()

# Load required artifacts (Empty State Handling)
eval_summary = load_json(REPORTS_DIR / "evaluation_summary.json")
seg_stats = load_json(REPORTS_DIR / "segment_statistics.json")

if eval_summary is None or seg_stats is None:
    # Professional Empty State
    st.warning("⚠️ **Data Not Available**")
    st.markdown(
        """
        The Executive Dashboard requires evaluation and segmentation artifacts to render.
        It appears the training or evaluation pipelines have not been executed yet.
        
        **Action Required:**
        Please execute `python scripts/run_training.py` manually to generate the required artifacts.
        """
    )
    st.stop()

st.success("Dashboard components loaded successfully.", icon="✅")
time.sleep(1)
st.empty() # Clear success after showing

# KPI Cards
st.subheader("Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

roi_data = eval_summary.get("ROI", {})
net_savings = roi_data.get("net_savings", 0)
roi_pct = roi_data.get("roi_percentage", 0)

with col1:
    total_cust = sum(seg["size"] for seg in seg_stats)
    st.metric("👥 Total Active Base", f"{total_cust:,}")
    
with col2:
    global_churn = sum(seg["size"] * seg["churn_rate"] for seg in seg_stats) / total_cust
    st.metric("📉 Global Churn Rate", f"{global_churn:.1%}")
    
with col3:
    st.metric("🎯 Model ROC-AUC", f"{eval_summary.get('ROC-AUC', 0):.3f}")
    
with col4:
    st.metric("💰 Est. Net Savings", f"${net_savings:,.0f}", f"{roi_pct:.1f}% ROI")

st.divider()

col_a, col_b = st.columns([1.5, 1])

with col_a:
    st.subheader("📊 Customer Segments Distribution")
    seg_df = pd.DataFrame(seg_stats)
    if not seg_df.empty:
        import plotly.express as px
        # Modern Plotly theme
        fig = px.pie(seg_df, values='size', names='segment_name', hole=0.5,
                     color_discrete_sequence=px.colors.qualitative.Prism)
        fig.update_layout(
            margin=dict(t=20, b=20, l=0, r=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", size=14),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig, use_container_width=True)
        
with col_b:
    st.subheader("⚙️ Pipeline Status")
    with st.container(border=True):
        st.markdown(f"**🏷️ Active Model Version**: `{eval_summary.get('Model version', 'Unknown')}`")
        st.markdown(f"**⚖️ Optimal Threshold**: `{eval_summary.get('Optimal threshold', 0):.3f}`")
        st.markdown(f"**🎯 F1 Score**: `{eval_summary.get('F1', 0):.3f}`")
    
    st.markdown("#### 🔑 Top Driving Factors")
    fi_df = pd.read_csv(REPORTS_DIR / "feature_importance.csv") if (REPORTS_DIR / "feature_importance.csv").exists() else None
    if fi_df is not None and not fi_df.empty:
        fi_df = fi_df.sort_values(by="Importance", ascending=False).head(5)
        # Better Table UI
        st.dataframe(
            fi_df, 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "Importance": st.column_config.ProgressColumn(
                    "Impact Score",
                    help="Model feature importance weight",
                    format="%.3f",
                    min_value=0,
                    max_value=max(fi_df["Importance"])
                )
            }
        )
    else:
        st.info("Feature importance not available. Run Phase 5 training.")

# Professional Footer
st.markdown('<div class="custom-footer">Telco Churn ML System © 2026 | Built for Enterprise MLOps</div>', unsafe_allow_html=True)
