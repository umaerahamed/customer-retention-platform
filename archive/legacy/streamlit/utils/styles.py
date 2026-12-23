import streamlit as st

def apply_custom_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        /* Modern Professional Corporate Theme */
        :root {
            --bg-color: #f8fafc;
            --surface-color: #ffffff;
            --surface-border: #e2e8f0;
            --accent-primary: #2563eb;
            --text-primary: #0f172a;
            --text-secondary: #64748b;
        }

        .stApp {
            background-color: var(--bg-color);
            color: var(--text-primary);
            font-family: 'Inter', sans-serif;
        }

        [data-testid="stSidebar"] {
            background-color: var(--surface-color);
            border-right: 1px solid var(--surface-border);
        }

        h1, h2, h3, h4, h5, h6 {
            font-family: 'Inter', sans-serif;
            font-weight: 600;
            color: var(--text-primary);
        }

        /* Metric Cards */
        div[data-testid="stMetric"] {
            background: var(--surface-color);
            padding: 1.5rem;
            border-radius: 12px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05), 0 1px 2px rgba(0,0,0,0.03);
            border: 1px solid var(--surface-border);
            transition: box-shadow 0.2s ease, transform 0.2s ease;
        }
        
        div[data-testid="stMetric"]:hover {
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06);
            transform: translateY(-2px);
        }

        div[data-testid="stMetric"] label {
            color: var(--text-secondary) !important;
            font-weight: 600;
            font-size: 0.875rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: var(--text-primary) !important;
            font-weight: 700;
            font-size: 2rem;
            margin-top: 0.25rem;
        }

        /* Buttons */
        .stButton>button {
            background-color: var(--accent-primary);
            color: white;
            border-radius: 6px;
            border: none;
            font-weight: 500;
            padding: 0.5rem 1rem;
            box-shadow: 0 1px 2px rgba(0,0,0,0.05);
            transition: background-color 0.2s ease;
        }
        
        .stButton>button:hover {
            background-color: #1d4ed8;
            color: white;
        }

        .stDataFrame {
            background: var(--surface-color);
            border-radius: 8px;
            border: 1px solid var(--surface-border);
        }

        /* Tabs */
        .stTabs [data-baseweb="tab"] {
            color: var(--text-secondary);
            font-weight: 500;
        }
        .stTabs [aria-selected="true"] {
            color: var(--accent-primary) !important;
            border-bottom-color: var(--accent-primary) !important;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Custom Footer */
        .custom-footer {
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            background-color: var(--surface-color);
            border-top: 1px solid var(--surface-border);
            padding: 10px 0;
            text-align: center;
            font-size: 0.875rem;
            color: var(--text-secondary);
            z-index: 999;
        }
        </style>
    """, unsafe_allow_html=True)
