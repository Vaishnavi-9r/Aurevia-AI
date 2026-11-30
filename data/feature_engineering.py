
import pandas as pd
from pathlib import Path

INPUT_FILE = Path("data/processed/market_cleaned.csv")
OUTPUT_FILE = Path("data/processed/market_features.csv")

df = pd.read_csv(INPUT_FILE, parse_dates=["date"])
df = df.sort_values("date").reset_index(drop=True)

# --------------------------------------------------
# 1. PRICE LAG FEATURES
# --------------------------------------------------

price_columns = ["gold_close", "silver_close"]

for column in price_columns:
    for lag in [1, 2, 3, 5, 7, 10, 20]:
        df[f"{column}_lag_{lag}"] = df[column].shift(lag)

# --------------------------------------------------
# 2. DAILY RETURNS
# --------------------------------------------------

for column in price_columns:
    df[f"{column}_daily_return"] = df[column].pct_change()

# --------------------------------------------------
# 3. MOVING AVERAGES AND VOLATILITY
# --------------------------------------------------

for column in price_columns:
    for window in [5, 10, 20]:
        df[f"{column}_ma_{window}"] = (
            df[column].rolling(window=window).mean()
        )

        df[f"{column}_volatility_{window}"] = (
            df[f"{column}_daily_return"]
            .rolling(window=window)
            .std()
        )

# --------------------------------------------------
# 4. ECONOMIC INDICATOR FEATURES
# --------------------------------------------------

# Percentage changes for positive-valued indicators
positive_indicators = [
    "usd_inr_close",
    "dxy_close",
    "brent_crude_close"
]

for column in positive_indicators:
    df[f"{column}_daily_return"] = df[column].pct_change()

# WTI can contain negative prices.
# Use absolute price change instead of percentage change.
df["wti_crude_change"] = df["wti_crude_close"].diff()

# --------------------------------------------------
# 5. CALENDAR FEATURES
# --------------------------------------------------

df["day_of_week"] = df["date"].dt.dayofweek
df["month"] = df["date"].dt.month

# --------------------------------------------------
# 6. FORECAST TARGETS
# --------------------------------------------------

# Predict the closing price after 1 and 7 trading observations.
df["gold_target_1"] = df["gold_close"].shift(-1)
df["gold_target_7"] = df["gold_close"].shift(-7)

df["silver_target_1"] = df["silver_close"].shift(-1)
df["silver_target_7"] = df["silver_close"].shift(-7)

# --------------------------------------------------
# 7. REMOVE ROWS WITHOUT REQUIRED FEATURES/TARGETS
# --------------------------------------------------

df = df.replace([float("inf"), float("-inf")], pd.NA)
df = df.dropna().reset_index(drop=True)

# --------------------------------------------------
# 8. SAVE
# --------------------------------------------------

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

print("\nFEATURE ENGINEERING COMPLETED")
print("=" * 55)

print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Start date:", df["date"].min())
print("End date:", df["date"].max())

print("\nMissing values:", df.isna().sum().sum())

print("\nGenerated target columns:")
print([
    "gold_target_1",
    "gold_target_7",
    "silver_target_1",
    "silver_target_7"
])

print("\nSaved to:", OUTPUT_FILE)
