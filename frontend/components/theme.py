from pathlib import Path

import streamlit as st

COLORS = {
    "background": "#0B1220",
    "sidebar": "#111827",
    "card": "#172235",
    "surface": "#1E293B",
    "gold": "#E8BE65",
    "gold_deep": "#B98B36",
    "text": "#F8FAFC",
    "muted": "#A8B3C7",
    "border": "#334155",
    "success": "#22C55E",
    "error": "#EF4444",
    "blue": "#60A5FA",
}


def apply_theme() -> None:
    css_path = Path(__file__).resolve().parents[1] / "styles" / "theme.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
