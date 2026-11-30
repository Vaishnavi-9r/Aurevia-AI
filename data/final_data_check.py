
import pandas as pd

df = pd.read_csv(
    "data/processed/market_cleaned.csv",
    parse_dates=["date"]
)

price_columns = [
    "gold_close",
    "silver_close",
    "usd_inr_close",
    "dxy_close",
    "wti_crude_close",
    "brent_crude_close"
]

volume_columns = [
    "gold_volume",
    "silver_volume",
    "wti_crude_volume",
    "brent_crude_volume"
]

print("\nFINAL DATA QUALITY REPORT")
print("=" * 55)

# 1. Date integrity
print("\n1. DATE CHECK")
print("Duplicate dates:", df["date"].duplicated().sum())
print("Dates sorted:", df["date"].is_monotonic_increasing)

# 2. Price integrity
print("\n2. PRICE CHECK")
for column in price_columns:
    print(f"\n{column}")
    print("Minimum:", df[column].min())
    print("Maximum:", df[column].max())
    print("Non-positive values:", (df[column] <= 0).sum())

# 3. Volume integrity
print("\n3. VOLUME CHECK")
for column in volume_columns:
    print(f"\n{column}")
    print("Zero values:", (df[column] == 0).sum())
    print("Negative values:", (df[column] < 0).sum())

# 4. WTI historical event
print("\n4. WTI NEGATIVE PRICE EVENT")
print(df.loc[
    df["wti_negative_event"] == 1,
    ["date", "wti_crude_close"]
])

# 5. Final integrity
print("\n5. FINAL CHECK")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))
print("Missing values:", df.isna().sum().sum())

print("\nDATA QUALITY CHECK FINISHED")
