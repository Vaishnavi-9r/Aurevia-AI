# Aurevia AI

Aurevia AI explores historical gold and silver prices alongside currency, dollar index, and crude oil data. The Streamlit application presents the project's historical gold observations, a persistence reference forecast, historical analysis, a parity calculator, and an optional bilingual assistant.

Gold data is international futures (`GC=F`) quoted in USD per troy ounce. The dashboard labels its data date and never describes a historical observation as live. Forecast dates are weekday estimates because the project has no exchange holiday calendar.

## Start the application

From the project root in PowerShell:

```powershell
python -m streamlit run frontend/app.py
```

The application reads existing datasets from `data/processed/market_cleaned.csv`. It does not require API credentials for its dashboard, historical analysis, calculator, or persistence reference forecasts.


## Dashboard pages

- **Dashboard:** Latest historical gold observation, source date, historical price chart, parity estimate, and persistence reference summary.
- **Reference forecasts:** 1, 2, 7, 10, and 14 session persistence values, date estimates, changes, and a chart. Persistence holds the latest observed price constant and is not an ML prediction.
- **Historical analysis:** Date range selection, price trends, calendar-year comparison, percentage change, and realized volatility.
- **Gold calculator:** 22K/24K parity value by gram weight or budget-based quantity estimate.
- **AI assistant:** Typed English/Telugu chat, browser microphone recognition with editable transcript, and browser speech playback with stop controls where supported.

The parity conversion is:

```python
INR_per_10g_24K = gold_usd_per_oz * usd_inr * 10 / 31.1034768
INR_per_10g_22K = INR_per_10g_24K * 22 / 24
```

These are international-parity estimates. They exclude duties, taxes, local premiums, purity verification, and jewellery charges, and are not verified Indian retail rates. No city-specific rate is supplied.

## Data and machine-learning workflow

- Raw snapshots and source scripts: `data/raw/market/` and `data/`
- Cleaned data: `data/processed/market_cleaned.csv`
- Engineered data: `data/processed/market_features.csv`
- Existing gold models and saved holdout predictions: `models/gold/`
- Experiments and audit reports: `reports/`
- Notebook workflow: `notebooks/`

Historical evaluation found the persistence reference more reliable than the learned gold models on validation. The app therefore uses persistence as its current forecast reference. Existing learned model artifacts and metrics are retained and are not silently presented as a superior forecast. The application does not implement silver forecasting.

## Environment and notebooks

The project uses the existing Python installation. Install project dependencies only when needed:

```powershell
python -m pip install -r requirements.txt
python -m ipykernel install --user --name aurevia-ai --display-name "Aurevia AI"
```

Launch Jupyter Notebook with `python -m notebook` from the project root. The Streamlit UI is separate and launches with the command above.
