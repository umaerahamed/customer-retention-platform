import sys
import streamlit as st
import subprocess
from app.utils.styles import apply_custom_css
from app.utils.data_loader import REPORTS_DIR, MODELS_DIR, load_json

st.set_page_config(page_title="System Information", page_icon="⚙️", layout="wide")
apply_custom_css()

st.title("System Information")
st.markdown("Telemetry, metadata, and benchmarking for the active pipeline.")

col1, col2 = st.columns(2)

perf = load_json(REPORTS_DIR / "performance_metrics.json")
pipe_meta = load_json(MODELS_DIR / "churn_pipeline_metadata.json")

def get_git_hash():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"]).decode("utf-8").strip()
    except Exception:
        return "Not available"

with col1:
    st.subheader("System Versions")
    st.code(f"Python Version: {sys.version.split(' ')[0]}")
    st.code(f"Git Hash: {get_git_hash()}")
    if pipe_meta:
        st.code(f"Model Pipeline: {pipe_meta.get('model_type', 'Unknown')}")
        st.code(f"Dataset Version Checksum: {pipe_meta.get('dataset_checksum', 'Unknown')}")
        st.code(f"Build Timestamp: {pipe_meta.get('training_time_utc', 'Unknown')}")
    else:
        st.warning("Pipeline metadata not found.")
        
with col2:
    st.subheader("Prediction Latency Benchmark")
    if perf:
        st.metric("Avg Single Row Latency", f"{perf.get('average_prediction_latency_ms', 0):.2f} ms")
        st.metric(f"Batch Latency ({perf.get('batch_size', 0)} rows)", f"{perf.get('batch_latency_ms', 0):.2f} ms")
        st.metric("Throughput", f"{perf.get('throughput_rows_per_sec', 0):,.0f} rows/sec")
    else:
        st.warning("Performance benchmark not found. Run Phase 6 evaluation.")
