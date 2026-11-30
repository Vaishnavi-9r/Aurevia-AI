# Aurevia AI

Aurevia AI explores historical gold and silver prices alongside currency, dollar index, and crude oil data. The Streamlit application presents the project's historical gold observations, a persistence reference forecast, historical analysis, a parity calculator, and an optional bilingual assistant.

Gold data is international futures (`GC=F`) quoted in USD per troy ounce. The dashboard labels its data date and never describes a historical observation as live. Forecast dates are weekday estimates because the project has no exchange holiday calendar.

## Start the application

From the project root in PowerShell:

```powershell
python -m streamlit run frontend/app.py
```

The application reads existing datasets from `data/processed/market_cleaned.csv`. It does not require API credentials for its dashboard, historical analysis, calculator, or persistence reference forecasts.

## Optional assistant configuration

Copy `.env.example` to `.env`. The default assistant provider is Google Gemini, using the application-allowlisted free-tier model `gemini-3.5-flash-lite`. Create a key in [Google AI Studio](https://aistudio.google.com/apikey) and set `GEMINI_API_KEY` in your local `.env`; keep `LLM_MODEL=gemini-3.5-flash-lite`. The integration does not switch to another or paid model if a request fails. Gemini free-tier quotas depend on the Google AI Studio project and are shown in its rate-limit dashboard. `.env` is ignored by Git.

| Feature | Environment variables | Behavior without credentials |
| --- | --- | --- |
| Typed English/Telugu assistant | `LLM_PROVIDER=gemini`, `GEMINI_API_KEY`, `LLM_MODEL=gemini-3.5-flash-lite` | Assistant explains setup; other pages continue working |
| Speech-to-text | Browser Web Speech API; no API key | If browser recognition is unsupported or microphone permission is denied, typed chat remains usable |
| Text-to-speech | Browser `speechSynthesis`; no API key | Playback reports when the browser or selected language voice is unavailable |

The assistant uses only Gemini for generated answers. Browser speech recognition requests `en-IN` or `te-IN`; browser support and recognition service behavior vary, and some browsers may use their own online recognition service. Aurevia does not send recordings to a paid OpenAI speech API or fall back to another transcription provider. Spoken replies use the browser's installed voices; Telugu playback is available only when a Telugu voice is installed and exposed by that browser. Microphone access generally requires localhost or HTTPS. Keep the Gemini key in local `.env`, never in `.env.example` or source control.

The assistant receives the latest available project observation, the persistence reference, and the parity estimate context. It is instructed not to invent market values or make guaranteed purchase or investment recommendations. Do not enter sensitive personal information into third-party AI or speech services.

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
