
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/market")

for filename in ["wti_crude.csv"]:
    path = DATA_DIR / filename
    df = pd.read_csv(path)

    print(f"\nInspecting {filename}")

    price_columns = ["open", "high", "low", "close", "adj_close"]

    for col in price_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    negative_rows = df[
        (df[price_columns] < 0).any(axis=1)
    ]

    print("\nRows containing negative prices:")
    print(negative_rows.to_string(index=False))

    print("\nNumber of affected dates:", len(negative_rows))
