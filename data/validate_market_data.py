
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/market")

FILES = [
    "gold.csv",
    "silver.csv",
    "usd_inr.csv",
    "dxy.csv",
    "wti_crude.csv",
    "brent_crude.csv",
]

for filename in FILES:
    file_path = DATA_DIR / filename

    print("\n" + "=" * 55)
    print(f"VALIDATING: {filename}")
    print("=" * 55)

    if not file_path.exists():
        print("ERROR: File not found!")
        continue

    df = pd.read_csv(file_path)

    df.columns = df.columns.str.lower().str.strip()

    print("Total rows:", len(df))
    print("Columns:", df.columns.tolist())

    if "date" not in df.columns:
        print("ERROR: Date column missing!")
        continue

    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    print("Start date:", df["date"].min())
    print("End date:", df["date"].max())

    print("Duplicate dates:", df["date"].duplicated().sum())
    print("Missing dates:", df["date"].isna().sum())

    print("\nMissing values:")
    print(df.isnull().sum())

    price_columns = [
        col for col in
        ["open", "high", "low", "close", "adj_close", "volume"]
        if col in df.columns
    ]

    for col in price_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    print("\nNumeric column summary:")
    print(df[price_columns].describe())

    for col in ["open", "high", "low", "close"]:
        if col in df.columns:
            invalid = (df[col].dropna() <= 0).sum()
            print(f"Invalid non-positive {col} values:", invalid)

    print("\nValidation inspection completed.")
