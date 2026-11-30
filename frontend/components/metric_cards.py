import streamlit as st


def render_price_cards(price: float, observed_date, change_pct: float | None, usd_inr: float | None) -> None:
    c1, c2, c3 = st.columns(3)
    c1.metric("Gold futures close", f"${price:,.2f}", None if change_pct is None else f"{change_pct:+.2f}% vs previous observation", help="International gold futures quoted in USD per troy ounce.")
    c2.metric("Latest observation", observed_date.date().isoformat(), help="Date of the latest saved market-data row. This is not a live quote.")
    if usd_inr is None:
        c3.metric("USD / INR", "Unavailable")
    else:
        c3.metric("24K parity estimate", f"₹{price * usd_inr * 10 / 31.1034768:,.0f}", "INR per 10 g · international parity", help="Excludes duties, taxes, local premiums and jewellery charges.")
