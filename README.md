
# Crypto & Stocks Tracker

A polished **Streamlit dashboard** + simple **CLI** to track stocks and crypto in real time.

## Features
- Stocks via **yfinance** (Yahoo Finance): quotes, charts, SMA(20/50).
- Crypto via **CoinGecko** public API: price + 24h change.
- Editable watchlists from the sidebar.
- Cached requests for speed.
- CLI for quick terminal checks.

## Repo Layout
```
crypto-stocks-tracker/
├─ app.py             # Streamlit dashboard
├─ tracker_cli.py     # Terminal utility
├─ requirements.txt
└─ config/            # (reserved for future settings)
```

## Quickstart
```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows:
# .venv\\Scripts\\activate

pip install -r requirements.txt
streamlit run app.py
```

## CLI
```bash
python tracker_cli.py --stocks AAPL,MSFT,NVDA --crypto bitcoin,ethereum,solana
```


# My Project

Here is a screenshot:

![App Screenshot](1.PNG)

## Notes
- No API keys required. Heavy usage might be rate-limited by providers.
- For stable deployments consider adding retries/backoff and a tiny server cache.
