import streamlit as st


def render_sidebar() -> None:
    st.sidebar.markdown(
        '<div class="av-brand"><span class="av-brand-mark">◈</span>'
        '<span class="av-brand-name">AUREVIA <b>AI</b></span></div>'
        '<div class="av-brand-subtitle">GOLD MARKET INTELLIGENCE</div>',
        unsafe_allow_html=True,
    )
    st.sidebar.divider()
    st.sidebar.caption("Historical market data · USD per troy ounce")
    st.sidebar.caption("Not a live quote or investment advice.")
