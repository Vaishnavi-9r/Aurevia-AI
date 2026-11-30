from functools import lru_cache
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEANED_PATH = ROOT / "data" / "processed" / "market_cleaned.csv"
PREDICTIONS_PATH = ROOT / "models" / "gold" / "test_predictions.csv"
HORIZONS = (1, 2, 7, 10, 14)
TROY_OUNCE_GRAMS = 31.1034768


@lru_cache(maxsize=2)
def load_market_data() -> pd.DataFrame:
    if not CLEANED_PATH.exists():
        raise FileNotFoundError(f"Market data was not found: {CLEANED_PATH}")
    frame = pd.read_csv(CLEANED_PATH, parse_dates=["date"])
    required = {"date", "gold_close"}
    if not required.issubset(frame.columns):
        raise ValueError(f"Market data needs columns: {sorted(required)}")
    frame = frame.dropna(subset=["date", "gold_close"]).sort_values("date").drop_duplicates("date")
    return frame.reset_index(drop=True)


def latest_observation(frame: pd.DataFrame | None = None) -> pd.Series:
    data = frame if frame is not None else load_market_data()
    if data.empty:
        raise ValueError("No gold observations are available.")
    return data.iloc[-1]


def historical_gold(start=None, end=None) -> pd.DataFrame:
    frame = load_market_data()[["date", "gold_close"]].copy()
    dates = pd.to_datetime(frame["date"], errors="coerce")
    if dates.dt.tz is not None:
        dates = dates.dt.tz_localize(None)
    frame["date"] = dates
    frame = frame.dropna(subset=["date", "gold_close"])
    if start is not None:
        start_date = pd.Timestamp(start).normalize()
        frame = frame.loc[frame.date >= start_date]
    if end is not None:
        # Use an exclusive next-day bound so the chosen end calendar date is
        # included even when timestamps carry a non-midnight time component.
        end_exclusive = pd.Timestamp(end).normalize() + pd.Timedelta(days=1)
        frame = frame.loc[frame.date < end_exclusive]
    return frame.reset_index(drop=True)


def forecast_dates(origin, horizons=HORIZONS) -> dict[int, pd.Timestamp]:
    """Approximate trading-session dates using weekdays; exchange holidays are unknown."""
    dates = pd.bdate_range(pd.Timestamp(origin).normalize() + pd.offsets.Day(1), periods=max(horizons))
    return {h: dates[h - 1] for h in horizons}


def reference_forecasts(frame: pd.DataFrame | None = None) -> pd.DataFrame:
    row = latest_observation(frame)
    price = float(row["gold_close"])
    fx = float(row["usd_inr_close"]) if "usd_inr_close" in row and pd.notna(row["usd_inr_close"]) else None
    dates = forecast_dates(row["date"])
    return pd.DataFrame([{
        "horizon_sessions": h,
        "forecast_date_estimate": dates[h],
        "origin_date": row["date"],
        "current_price_usd_oz": price,
        "forecast_price_usd_oz": price,
        "change_usd_oz": 0.0,
        "change_percent": 0.0,
        "usd_inr": fx,
    } for h in HORIZONS])


def parity_estimate(gold_usd_oz: float, usd_inr: float, purity: int = 24) -> float:
    if purity not in (22, 24):
        raise ValueError("Purity must be 22K or 24K.")
    base = gold_usd_oz * usd_inr * 10 / TROY_OUNCE_GRAMS
    return base * purity / 24


def market_context() -> str:
    frame = load_market_data()
    row = latest_observation(frame)
    previous = frame.iloc[-2] if len(frame) > 1 else None
    daily_change = ((float(row.gold_close) / float(previous.gold_close) - 1) * 100) if previous is not None else None
    fx = float(row.usd_inr_close) if "usd_inr_close" in row and pd.notna(row.usd_inr_close) else None
    forecast = reference_forecasts(frame)
    yearly = frame.assign(year=frame.date.dt.year).groupby("year").gold_close.agg(first="first", last="last", low="min", high="max", observations="count")
    yearly_summary = "; ".join(
        f"{int(year)}: first {values['first']:.2f}, last {values['last']:.2f}, range {values['low']:.2f}-{values['high']:.2f} USD/oz ({int(values['observations'])} observations)"
        for year, values in yearly.tail(11).iterrows()
    )
    parity = (
        f"24K parity estimate {parity_estimate(float(row.gold_close), fx, 24):.2f} INR per 10g and "
        f"22K estimate {parity_estimate(float(row.gold_close), fx, 22):.2f} INR per 10g"
        if fx is not None else "INR parity estimate unavailable because USD/INR is missing"
    )
    forecast_summary = "; ".join(
        f"{int(item.horizon_sessions)} sessions: {item.forecast_date_estimate.date()} weekday estimate at {item.forecast_price_usd_oz:.2f} USD/oz"
        for item in forecast.itertuples()
    )
    return (
        f"Latest available gold futures observation: {float(row.gold_close):.2f} USD per troy ounce, "
        f"dated {row.date.date()}. It is historical market data, not a live rate. "
        f"Previous-observation change: {daily_change:.3f}% if available. USD/INR: {fx if fx is not None else 'unavailable'}. "
        f"Dataset coverage: {frame.date.min().date()} through {frame.date.max().date()}. Yearly observed price summaries (USD/oz): {yearly_summary}. "
        f"Persistence references: {forecast_summary}. They hold the latest observed close constant and are not ML predictions. "
        f"International parity: {parity}. It is not a jeweller retail price."
    )
