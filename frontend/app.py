"""Aurevia AI market dashboard."""

from pathlib import Path
import sys

import streamlit as st

FRONTEND = Path(__file__).resolve().parent
if str(FRONTEND) not in sys.path:
    sys.path.insert(0, str(FRONTEND))

from components.sidebar import render_sidebar
from components.theme import apply_theme
from pages import ai_assistant, dashboard, gold_calculator, historical_analysis, predictions

ROOT = Path(__file__).resolve().parents[1]

st.set_page_config(page_title="Aurevia AI | Gold", page_icon="◆", layout="wide")
apply_theme()
render_sidebar()

pages = [
    st.Page(dashboard.render, title="Dashboard", url_path="dashboard", icon="📊", default=True),
    st.Page(predictions.render, title="Reference forecasts", url_path="predictions", icon="🔭"),
    st.Page(historical_analysis.render, title="Historical analysis", url_path="history", icon="📈"),
    st.Page(gold_calculator.render, title="Gold calculator", url_path="calculator", icon="⚖️"),
    st.Page(ai_assistant.render, title="AI assistant", url_path="assistant", icon="💬"),
]
navigation = st.navigation(pages, position="sidebar")
navigation.run()
