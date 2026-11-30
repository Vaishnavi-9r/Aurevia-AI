import streamlit as st
import pandas as pd

from components.charts import price_chart
from components.metric_cards import render_price_cards
from services.market_data import load_market_data
from services.prediction_service import get_reference_forecasts


def render() -> None:
    st.title("Gold market dashboard")
    st.caption("Historical international futures observations and a persistence reference. This is not a live quote.")
    try:
        data = load_market_data()
        latest = data.iloc[-1]
        daily = ((latest.gold_close / data.iloc[-2].gold_close - 1) * 100) if len(data) > 1 else None
        fx = float(latest.usd_inr_close) if "usd_inr_close" in latest and latest.usd_inr_close == latest.usd_inr_close else None
        render_price_cards(float(latest.gold_close), latest.date, daily, fx)
        st.caption(f"Source: `data/processed/market_cleaned.csv` · USD per troy ounce · latest saved observation: {latest.date.date()}.")
        range_label = st.selectbox("Chart history", ["3 months", "6 months", "1 year", "3 years", "All history"], index=3)
        if range_label == "All history":
            chart_data = data
        else:
            offset = {"3 months": pd.DateOffset(months=3), "6 months": pd.DateOffset(months=6), "1 year": pd.DateOffset(years=1), "3 years": pd.DateOffset(years=3)}[range_label]
            chart_data = data.loc[data.date >= latest.date - offset]
        forecasts = get_reference_forecasts(data)
        st.pyplot(price_chart(chart_data, f"Gold futures · {range_label.lower()}", forecasts), width="stretch")
        st.caption("Gold line: observed historical closes. Blue dashed line: persistence reference, which holds the latest close constant.")
        st.subheader("Forecast reference")
        st.info("Persistence holds the latest known close constant. Validation experiments found it more reliable than the learned models so far; this reference is not an ML prediction.")
        forecasts["forecast_date_estimate"] = forecasts.forecast_date_estimate.dt.strftime("%Y-%m-%d (weekday estimate)")
        forecast_view = forecasts[["horizon_sessions", "forecast_date_estimate", "forecast_price_usd_oz"]].rename(columns={
            "horizon_sessions": "Horizon (sessions)", "forecast_date_estimate": "Forecast date estimate",
            "forecast_price_usd_oz": "Reference price (USD/oz)"
        })
        st.dataframe(forecast_view, hide_index=True, width="stretch", column_config={
            "Horizon (sessions)": st.column_config.NumberColumn(format="%d"),
            "Reference price (USD/oz)": st.column_config.NumberColumn(format="$%.2f"),
        })
        st.caption("Dates advance by weekdays only. Exchange holidays are not accounted for; future observations are not known or fabricated.")
        st.caption("INR parity estimates exclude import duties, taxes, local premiums, and jewellery charges. They are not Indian retail quotes.")
    except (OSError, ValueError, KeyError) as exc:
        st.error(f"Dashboard data could not be loaded: {exc}")
