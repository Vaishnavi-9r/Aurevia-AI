
import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw/market")
PROCESSED_DIR = Path("data/processed")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

FILES = {
    "gold": "gold.csv",
    "silver": "silver.csv",
    "usd_inr": "usd_inr.csv",
    "dxy": "dxy.csv",
    "wti_crude": "wti_crude.csv",
    "brent_crude": "brent_crude.csv",
}

merged_df = None

for name, filename in FILES.items():
    path = RAW_DIR / filename

    df = pd.read_csv(path)
    df.columns = df.columns.str.lower().str.strip()

    df["date"] = pd.to_datetime(df["date"])

    # Keep only useful fields.
    # Volume is excluded because some sources report zero.
    selected_columns = ["date", "close"]

    if "volume" in df.columns and name in [
        "gold", "silver", "wti_crude", "brent_crude"
    ]:
        selected_columns.append("volume")

    df = df[selected_columns].copy()

    # Give each feature a clear name.
    rename_columns = {
        "close": f"{name}_close",
        "volume": f"{name}_volume"
    }

    df.rename(columns=rename_columns, inplace=True)

    if merged_df is None:
        merged_df = df
    else:
        merged_df = pd.merge(
            merged_df,
            df,
            on="date",
            how="outer"
        )

# Sort chronologically
merged_df.sort_values("date", inplace=True)
merged_df.reset_index(drop=True, inplace=True)

# Mark dates with exceptional negative WTI prices.
merged_df["wti_negative_event"] = (
    merged_df["wti_crude_close"] < 0
).astype(int)

output_path = PROCESSED_DIR / "market_merged.csv"

merged_df.to_csv(output_path, index=False)

print("Merged dataset saved:", output_path)
print("Total rows:", len(merged_df))
print("Date range:", merged_df["date"].min(),
      "to", merged_df["date"].max())

print("\nMissing values:")
print(merged_df.isnull().sum())

print("\nDataset columns:")
print(merged_df.columns.tolist())

print("\nWTI negative event dates:")
print(
    merged_df.loc[
        merged_df["wti_negative_event"] == 1,
        ["date", "wti_crude_close", "wti_negative_event"]
    ]
)
