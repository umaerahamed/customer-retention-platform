import streamlit as st
from app.utils.styles import apply_custom_css
from app.utils.data_loader import REPORTS_DIR

st.set_page_config(page_title="Reports", page_icon="📄", layout="wide")
apply_custom_css()

st.title("Downloadable Reports")
st.markdown("Preview and export generated artifacts for stakeholders.")

def display_file(filename, mime_type="text/plain"):
    path = REPORTS_DIR / filename
    if path.exists():
        st.subheader(filename)
        with path.open("r", encoding="utf-8") as f:
            content = f.read()
            
        with st.expander(f"Preview {filename}"):
            if filename.endswith(".md"):
                st.markdown(content)
            elif filename.endswith(".json"):
                st.json(content)
            else:
                st.text(content)
                
        st.download_button(
            label=f"Download {filename}",
            data=content,
            file_name=filename,
            mime=mime_type,
            type="primary"
        )
        st.divider()

display_file("evaluation_summary.json", "application/json")
display_file("segment_summary.md", "text/markdown")
display_file("segment_statistics.json", "application/json")
display_file("model_report.md", "text/markdown")
display_file("feature_importance.csv", "text/csv")
display_file("pca_projection.csv", "text/csv")
