import streamlit as st

from components.charts import price_chart
from components.theme import COLORS
from services.market_data import load_market_data
from services.prediction_service import get_reference_forecasts
import matplotlib.pyplot as plt


def render() -> None:
    st.title("Reference forecasts")
    st.write("Choose a horizon to inspect the reference forecast. Persistence assumes the latest available observed close remains unchanged through that horizon.")
    try:
        forecasts = get_reference_forecasts()
        horizon = st.radio("Forecast horizon", [1, 2, 7, 10, 14], horizontal=True,
                           format_func=lambda value: f"{value} session" + ("" if value == 1 else "s"))
        selected = forecasts.loc[forecasts.horizon_sessions.eq(horizon)].iloc[0]
        a, b, c = st.columns(3)
        a.metric("Current observed close", f"${selected.current_price_usd_oz:,.2f} / oz")
        b.metric("Reference price", f"${selected.forecast_price_usd_oz:,.2f} / oz", f"{selected.change_usd_oz:+.2f} ({selected.change_percent:+.2f}%)")
        c.metric("Forecast date estimate", selected.forecast_date_estimate.date().isoformat())
        st.caption(f"Origin observation: {selected.origin_date.date()} · forecast date estimate: {selected.forecast_date_estimate.date()}. Weekday estimates do not account for exchange holidays.")
        st.subheader("Forecast schedule")
        view = forecasts[["horizon_sessions", "origin_date", "forecast_date_estimate", "current_price_usd_oz", "forecast_price_usd_oz", "change_usd_oz", "change_percent"]].copy()
        view["direction"] = "Unchanged"
        view.columns = ["Horizon (sessions)", "Origin date", "Forecast date estimate", "Current price (USD/oz)", "Forecast price (USD/oz)", "Change (USD/oz)", "Change (%)", "Direction"]
        st.dataframe(view, hide_index=True, width="stretch", column_config={
            "Horizon (sessions)": st.column_config.NumberColumn(format="%d"),
            "Current price (USD/oz)": st.column_config.NumberColumn(format="$%.2f"),
            "Forecast price (USD/oz)": st.column_config.NumberColumn(format="$%.2f"),
            "Change (USD/oz)": st.column_config.NumberColumn(format="$%.2f"),
            "Change (%)": st.column_config.NumberColumn(format="%.2f%%"),
        })
        observed = load_market_data()
        history = observed.loc[observed.date <= selected.origin_date].tail(120)
        fig = price_chart(history, f"Observed history and {horizon}-session reference")
        ax = fig.axes[0]
        ax.plot([selected.origin_date, selected.forecast_date_estimate],
                [selected.current_price_usd_oz, selected.forecast_price_usd_oz],
                color=COLORS["blue"], linestyle=(0, (4, 3)), marker="o", markersize=5,
                linewidth=2.2, label="Persistence forecast · reference")
        ax.legend(facecolor=COLORS["surface"], edgecolor=COLORS["border"], labelcolor=COLORS["text"], framealpha=1)
        fig.tight_layout(); st.pyplot(fig, width="stretch"); plt.close(fig)
        st.info("This is a reference assumption, not a learned ML forecast or guaranteed outcome. Future prices are unknown.")
    except (OSError, ValueError, KeyError) as exc:
        st.error(f"Forecasts are unavailable: {exc}")
