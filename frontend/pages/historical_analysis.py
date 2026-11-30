from datetime import timedelta

import pandas as pd
import streamlit as st

from components.charts import price_chart
from services.market_data import historical_gold, load_market_data


def render() -> None:
    st.title("Historical gold analysis")
    st.caption("Explore observed gold futures closes in USD per troy ounce. Select a calendar range to compare market periods.")
    try:
        all_data = load_market_data()
        if all_data.empty:
            st.info("No valid gold observations are available in the cleaned market dataset.")
            return

        minimum = all_data.date.min().date()
        maximum = all_data.date.max().date()
        default_start = max(minimum, maximum - timedelta(days=29))
        recent_data = historical_gold(default_start, maximum)
        if len(recent_data) < 2:
            default_start = minimum

        date_col_a, date_col_b = st.columns(2)
        with date_col_a:
            start = st.date_input("From", value=default_start, min_value=minimum, max_value=maximum, key="history_start_date")
        with date_col_b:
            end = st.date_input("Through (inclusive)", value=maximum, min_value=minimum, max_value=maximum, key="history_end_date")
        if start > end:
            st.warning("The start date must be on or before the end date.")
            return

        data = historical_gold(start, end)
        if data.empty:
            st.info(f"No saved market observations fall between {start:%b %d, %Y} and {end:%b %d, %Y}. Calendar gaps are preserved; no rows have been filled or duplicated.")
            return

        observation_count = len(data)
        first, last = data.iloc[0], data.iloc[-1]
        period_change = ((last.gold_close / first.gold_close) - 1) * 100 if observation_count >= 2 and first.gold_close != 0 else None
        returns = data.gold_close.pct_change().dropna()
        annualized_vol = returns.std(ddof=1) * (252 ** 0.5) * 100 if len(returns) >= 2 else None

        count_col, change_col, volatility_col = st.columns(3)
        count_col.metric("Observation count", f"{observation_count:,}", help="Actual rows from the cleaned dataset within the selected inclusive calendar range.")
        count_col.caption(f"{first.date.date()} through {last.date.date()} · available observations only")
        if period_change is None:
            change_col.metric("Period change", "Unavailable", help="At least two observations are needed to calculate a change.")
        else:
            change_col.metric("Period change", f"{period_change:+.2f}%", help="First available close to last available close in the selected range.")
        if annualized_vol is None:
            volatility_col.metric("Annualized realized volatility", "Insufficient data", help="At least three prices (two observed returns) are needed for a sample volatility estimate.")
        else:
            volatility_col.metric("Annualized realized volatility", f"{annualized_vol:.2f}%", help="Sample standard deviation of observed percentage returns, annualized using 252 sessions. Historical statistic, not a forecast.")

        chart_title = f"Gold futures · {start:%b %d, %Y} to {end:%b %d, %Y}"
        st.pyplot(price_chart(data, chart_title, date_range=(start, end)), width="stretch")
        st.caption(f"Chart includes {observation_count:,} actual observations. Non-trading days and missing dates are not interpolated.")

        st.subheader("Calendar-year comparison")
        summary_data = data.assign(year=data.date.dt.year)
        period = summary_data.groupby("year").gold_close.agg(first="first", last="last", mean="mean", observations="count")
        period["period_change_pct"] = (period["last"] / period["first"] - 1) * 100
        summary = period.reset_index().rename(columns={
            "year": "Year", "first": "First close (USD/oz)", "last": "Last close (USD/oz)",
            "mean": "Mean close (USD/oz)", "observations": "Observations",
            "period_change_pct": "Within-period change (%)",
        })
        st.dataframe(summary, hide_index=True, width="stretch", column_config={
            "Year": st.column_config.NumberColumn(format="%d"),
            "First close (USD/oz)": st.column_config.NumberColumn(format="$%.2f"),
            "Last close (USD/oz)": st.column_config.NumberColumn(format="$%.2f"),
            "Mean close (USD/oz)": st.column_config.NumberColumn(format="$%.2f"),
            "Observations": st.column_config.NumberColumn(format="%d"),
            "Within-period change (%)": st.column_config.NumberColumn(format="%.2f%%"),
        })
        st.caption("Volatility is a historical summary and does not predict future volatility.")
    except (OSError, ValueError, KeyError) as exc:
        st.error(f"Historical analysis is unavailable: {exc}")
