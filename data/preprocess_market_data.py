
import pandas as pd
from pathlib import Path

# Paths
INPUT_FILE = Path("data/processed/market_merged.csv")
OUTPUT_FILE = Path("data/processed/market_cleaned.csv")

# Load merged dataset
df = pd.read_csv(INPUT_FILE, parse_dates=["date"])

df = df.sort_values("date").reset_index(drop=True)

# Keep dates where both gold and silver prices exist.
# These are our primary forecasting observations.
df = df.dropna(subset=["gold_close", "silver_close"]).copy()

# Economic indicators to align with the latest known observation.
indicator_columns = [
    "usd_inr_close",
    "dxy_close",
    "wti_crude_close",
    "brent_crude_close"
]

# Create missingness indicators before filling.
for column in indicator_columns:
    df[f"{column}_was_missing"] = df[column].isna().astype(int)

# Forward-fill indicators only.
# Never use backward filling because it can introduce future information.
df[indicator_columns] = df[indicator_columns].ffill()

# Remove any initial rows that still lack indicator history.
df = df.dropna(subset=indicator_columns).copy()

# Reset index
df = df.reset_index(drop=True)

# Save processed data
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

# Validation report
print("\nPREPROCESSING COMPLETE")
print("=" * 50)

print("Rows:", len(df))
print("Start date:", df["date"].min())
print("End date:", df["date"].max())

print("\nRemaining missing values:")
print(df.isna().sum())

print("\nMissingness indicator columns:")
print([
    col for col in df.columns
    if col.endswith("_was_missing")
])

print("\nSaved to:", OUTPUT_FILE)
