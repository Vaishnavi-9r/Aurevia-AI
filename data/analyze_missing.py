
import pandas as pd

df = pd.read_csv("data/processed/market_merged.csv")

df["date"] = pd.to_datetime(df["date"])

print("MISSING VALUE ANALYSIS")
print("=" * 50)

columns = [
    "gold_close",
    "silver_close",
    "usd_inr_close",
    "dxy_close",
    "wti_crude_close",
    "brent_crude_close"
]

for col in columns:
    missing = df[df[col].isna()]

    print(f"\n{col}")
    print("Missing count:", len(missing))

    if not missing.empty:
        print("First missing date:", missing["date"].min())
        print("Last missing date:", missing["date"].max())

# Dates where both gold and silver are available
common_metals = df[
    df["gold_close"].notna() &
    df["silver_close"].notna()
]

print("\nCOMMON GOLD AND SILVER DATES")
print("Rows:", len(common_metals))
print("Start:", common_metals["date"].min())
print("End:", common_metals["date"].max())

# Dates where all six closing prices are available
all_available = df[columns].notna().all(axis=1)

print("\nCOMPLETE FEATURE ROWS")
print("Rows:", all_available.sum())
print("Removed by complete-case filtering:",
      len(df) - all_available.sum())
