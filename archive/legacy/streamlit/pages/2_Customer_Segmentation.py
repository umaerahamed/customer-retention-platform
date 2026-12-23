import streamlit as st
import pandas as pd
from app.utils.styles import apply_custom_css
from app.utils.data_loader import REPORTS_DIR, load_json, load_csv, load_markdown, show_missing_artifact_error

st.set_page_config(page_title="Customer Segmentation", page_icon="🎯", layout="wide")
apply_custom_css()

st.title("Customer Segmentation")
st.markdown("Unsupervised K-Means clustering applied to the customer base to discover behavioral segments.")

pca_df = load_csv(REPORTS_DIR / "pca_projection.csv")
if pca_df is None:
    show_missing_artifact_error("reports/pca_projection.csv", "7 (Segmentation)", "python scripts/run_segmentation.py")

seg_stats = load_json(REPORTS_DIR / "segment_statistics.json")
seg_md = load_markdown(REPORTS_DIR / "segment_summary.md")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("2D Segment Projection (PCA)")
    import plotly.express as px
    
    # Ensure Cluster is string for discrete colors
    pca_df["Cluster"] = pca_df["Cluster"].astype(str)
    
    # Map cluster to segment name if possible
    if seg_stats:
        cluster_map = {str(s["cluster_id"]): s["segment_name"] for s in seg_stats}
        pca_df["Segment"] = pca_df["Cluster"].map(cluster_map)
        color_col = "Segment"
    else:
        color_col = "Cluster"
        
    fig = px.scatter(
        pca_df, x="PCA1", y="PCA2", color=color_col,
        opacity=0.6,
        color_discrete_sequence=px.colors.qualitative.Bold
    )
    fig.update_layout(margin=dict(t=0, b=0, l=0, r=0))
    st.plotly_chart(fig, use_container_width=True)
    
with col2:
    st.subheader("Segment Explorer")
    if seg_stats:
        selected_seg = st.selectbox("Select Segment to inspect", [s["segment_name"] for s in seg_stats])
        
        stat = next((s for s in seg_stats if s["segment_name"] == selected_seg), None)
        if stat:
            st.metric("Segment Size", f"{stat['size']:,} customers", f"{stat['percentage_of_customers']:.1f}% of base")
            st.metric("Segment Churn Rate", f"{stat['churn_rate']:.1%}")
            
    st.divider()
    st.subheader("Business-Friendly Descriptions")
    if seg_md:
        st.markdown(seg_md)
    else:
        st.warning("Detailed segment descriptions are unavailable.")
