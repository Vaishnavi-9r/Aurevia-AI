
import pandas as pd

df = pd.read_csv(
    "data/processed/market_features.csv",
    parse_dates=["date"]
)

print("\nFEATURE DATASET INSPECTION")
print("=" * 55)

print("\nDataset shape:")
print(df.shape)

print("\nAll columns:")
for column in df.columns:
    print(column)

print("\nSample observations:")
print(
    df[
        [
            "date",
            "gold_close",
            "gold_close_lag_1",
            "gold_close_ma_5",
            "gold_target_1",
            "gold_target_7",
            "silver_close",
            "silver_target_1",
            "silver_target_7"
        ]
    ].head(10).to_string(index=False)
)

print("\nTarget statistics:")
target_columns = [
    "gold_target_1",
    "gold_target_7",
    "silver_target_1",
    "silver_target_7"
]

print(df[target_columns].describe())

print("\nDuplicate dates:", df["date"].duplicated().sum())
print("Missing values:", df.isna().sum().sum())
