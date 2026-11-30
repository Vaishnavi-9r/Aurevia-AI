
import pandas as pd

df = pd.read_csv(
    "data/processed/market_merged.csv",
    parse_dates=["date"]
)

columns = [
    "gold_close",
    "silver_close",
    "usd_inr_close",
    "dxy_close",
    "wti_crude_close",
    "brent_crude_close"
]

print("\nMISSING DATE PATTERN ANALYSIS")
print("=" * 60)

for column in columns:
    missing_dates = df.loc[df[column].isna(), "date"]

    # Calculate consecutive missing-date groups
    date_diff = missing_dates.diff().dt.days

    groups = (date_diff.ne(1)).cumsum()

    streaks = (
        missing_dates.groupby(groups)
        .agg(["first", "last", "count"])
    )

    print(f"\n{column}")
    print("-" * 40)
    print("Total missing:", len(missing_dates))
    print("Longest consecutive missing period:")

    if streaks.empty:
        print("No missing values")
    else:
        print(streaks.loc[streaks["count"].idxmax()])

print("\nOVERALL MISSINGNESS")
print("=" * 60)

print(
    df[columns].isna().sum()
)

print("\nRows with at least one missing value:",
      df[columns].isna().any(axis=1).sum())

print("Rows with no missing values:",
      df[columns].notna().all(axis=1).sum())
