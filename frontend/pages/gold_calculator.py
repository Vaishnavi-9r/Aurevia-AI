import streamlit as st

from services.market_data import load_market_data, latest_observation, parity_estimate


def render() -> None:
    st.title("Gold parity calculator")
    st.caption("Estimate international-parity value from the latest available gold and USD/INR observations.")
    try:
        row = latest_observation(load_market_data())
        if "usd_inr_close" not in row or row.usd_inr_close != row.usd_inr_close:
            st.warning("USD/INR data is unavailable for the latest observation, so an INR estimate cannot be calculated.")
            return
        gold, fx = float(row.gold_close), float(row.usd_inr_close)
        st.markdown(f"<div class='av-source-pill'>SOURCE OBSERVATION · {row.date.date()}</div>", unsafe_allow_html=True)
        source_a, source_b = st.columns(2)
        source_a.metric("Gold futures input", f"${gold:,.2f} / troy oz")
        source_b.metric("USD / INR input", f"₹{fx:,.4f}")

        purity = st.segmented_control("Gold purity", ["24K", "22K"], default="24K", selection_mode="single")
        mode = st.segmented_control("Estimate by", ["Weight", "Budget"], default="Weight", selection_mode="single")
        purity_value = int(purity[:2])
        rate_per_gram = parity_estimate(gold, fx, purity_value) / 10
        if mode == "Weight":
            grams = st.number_input("Weight (grams)", min_value=0.0, value=10.0, step=0.5)
            estimate = rate_per_gram * grams
            st.metric(f"Estimated {purity} parity value", f"₹{estimate:,.2f}", help="International-parity estimate before taxes, duties, premiums, or making charges.")
        else:
            budget = st.number_input("Budget (INR)", min_value=0.0, value=10000.0, step=500.0)
            grams = budget / rate_per_gram if rate_per_gram > 0 else 0
            st.metric(f"Estimated {purity} parity weight", f"{grams:,.3f} g", help="Estimated quantity from the international-parity estimate per gram.")
        st.info("International-parity estimate only. Actual retail prices vary with import duties, GST and other taxes, local premiums, purity verification, and making charges. This is not a jeweller quote.")
    except (OSError, ValueError, KeyError) as exc:
        st.error(f"Calculator inputs are unavailable: {exc}")
