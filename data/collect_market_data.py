
import yfinance as yf
import pandas as pd
from pathlib import Path

# Project data directory
OUTPUT_DIR = Path("data/raw/market")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Only the selected instruments for Aurevia AI
TICKERS = {
    "gold": "GC=F",
    "silver": "SI=F",
    "usd_inr": "INR=X",
    "dxy": "DX-Y.NYB",
    "wti_crude": "CL=F",
    "brent_crude": "BZ=F",
}

START_DATE = "2016-01-01"

for name, ticker in TICKERS.items():
    print(f"\nDownloading {name}: {ticker}")

    try:
        df = yf.download(
            ticker,
            start=START_DATE,
            interval="1d",
            auto_adjust=False,
            progress=False
        )

        if df.empty:
            print(f"WARNING: No data returned for {ticker}")
            continue

        # Handle MultiIndex columns returned by yfinance
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df.reset_index()

        # Save original market fields
        df.columns = [
            str(col).replace(" ", "_").lower()
            for col in df.columns
        ]

        output_file = OUTPUT_DIR / f"{name}.csv"
        df.to_csv(output_file, index=False)

        print(f"Saved: {output_file}")
        print(f"Rows: {len(df)}")
        print(f"Date range: {df.iloc[0, 0]} to {df.iloc[-1, 0]}")

    except Exception as error:
        print(f"ERROR downloading {ticker}: {error}")

print("\nRaw market data collection finished.")
