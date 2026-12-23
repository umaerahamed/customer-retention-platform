import json
import streamlit as st
import joblib
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"
MODELS_DIR = PROJECT_ROOT / "models"
DATA_DIR = PROJECT_ROOT / "data"

@st.cache_data
def load_json(path: Path) -> dict | list | None:
    if not path.exists():
        return None
    with path.open() as f:
        return json.load(f)

@st.cache_resource
def load_model(path: Path):
    if not path.exists():
        return None
    return joblib.load(path)

@st.cache_data
def load_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    return pd.read_csv(path)

@st.cache_data
def load_markdown(path: Path) -> str | None:
    if not path.exists():
        return None
    with path.open() as f:
        return f.read()

def show_missing_artifact_error(artifact_name: str, phase_name: str, command: str):
    st.error(f"⚠️ **Missing Artifact**: `{artifact_name}`")
    st.warning(f"This indicates that **Phase {phase_name}** has not been fully run or the artifact is missing.")
    st.info(f"Please run the following command in your terminal:\n\n`{command}`")
    st.stop()
