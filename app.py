
#!/usr/bin/env python3
import pandas as pd
import requests
import yfinance as yf
import streamlit as st
from typing import List

st.set_page_config(page_title="Crypto & Stocks Tracker", page_icon="📈", layout="wide")

# ---------------- Utilities ----------------
@st.cache_data(ttl=120)
def fetch_stock_history(ticker: str, period: str = "1mo", interval: str = "1d") -> pd.DataFrame:
    df = yf.Ticker(ticker).history(period=period, interval=interval, auto_adjust=True)
    return df

@st.cache_data(ttl=60)
def fetch_stock_quote(ticker: str) -> dict:
    info = yf.Ticker(ticker).fast_info
    return {
        "last": float(info.last_price) if getattr(info, "last_price", None) is not None else None,
        "prev_close": float(info.previous_close) if getattr(info, "previous_close", None) is not None else None,
        "currency": getattr(info, "currency", ""),
    }

@st.cache_data(ttl=60)
def fetch_crypto_prices(ids: list[str], vs: str = "usd") -> dict:
    # CoinGecko simple price API (no key required)
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {"ids": ",".join(ids), "vs_currencies": vs, "include_24hr_change": "true"}
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    return r.json()

def pct_change(a, b):
    try:
        return (a - b) / b * 100.0
    except Exception:
        return None

def format_delta(x):
    if x is None:
        return "—"
    return f"{x:+.2f}%"
# ---------------- Sidebar Config ----------------
st.sidebar.title("⚙️ Settings")

default_stocks = ["AAPL", "MSFT", "GOOGL", "NVDA", "TSLA"]
default_crypto = ["bitcoin", "ethereum", "solana", "binancecoin", "dogecoin"]

stocks = st.sidebar.text_input("Stocks (comma-separated)", ",".join(default_stocks)).upper()
cryptos = st.sidebar.text_input("Crypto IDs (CoinGecko)", ",".join(default_crypto)).lower()

period = st.sidebar.selectbox("History Period", ["5d","1mo","3mo","6mo","1y","2y"], index=2)
interval = st.sidebar.selectbox("Interval", ["30m","1h","1d","1wk"], index=2)

st.sidebar.caption("Tip: CoinGecko IDs are like 'bitcoin', 'ethereum', 'solana'.")

# ---------------- Stocks Section ----------------
st.markdown("# 📈 Stocks")
stock_list = [s.strip() for s in stocks.split(",") if s.strip()]
if stock_list:
    cols = st.columns([2,1])
    with cols[0]:
        choice = st.selectbox("Select a stock", stock_list, index=0)
        try:
            hist = fetch_stock_history(choice, period=period, interval=interval)
            if hist.empty:
                st.warning("No historical data returned. Try a different period/interval.")
            else:
                price_col = "Close" if "Close" in hist.columns else hist.columns[-1]
                st.line_chart(hist[price_col], height=320)
                # Simple moving averages
                with st.expander("Technical indicators (SMA 20/50)"):
                    sma20 = hist[price_col].rolling(20).mean().rename("SMA20")
                    sma50 = hist[price_col].rolling(50).mean().rename("SMA50")
                    st.line_chart(pd.concat([hist[price_col], sma20, sma50], axis=1))
        except Exception as e:
            st.error(f"Failed to fetch history for {choice}: {e}")

    with cols[1]:
        st.subheader("Quotes")
        quotes = []
        for t in stock_list:
            try:
                q = fetch_stock_quote(t)
                chg = pct_change(q["last"], q["prev_close"]) if (q["last"] and q["prev_close"]) else None
                quotes.append({"Ticker": t, "Last": q["last"], "Prev Close": q["prev_close"], "Δ 1D": format_delta(chg), "Currency": q["currency"]})
            except Exception as e:
                quotes.append({"Ticker": t, "Last": None, "Prev Close": None, "Δ 1D": "ERR", "Currency": ""})
        st.dataframe(pd.DataFrame(quotes), use_container_width=True)

# ---------------- Crypto Section ----------------
st.markdown("---")
st.markdown("# 🪙 Crypto")
crypto_list = [c.strip() for c in cryptos.split(",") if c.strip()]
if crypto_list:
    try:
        data = fetch_crypto_prices(crypto_list, vs="usd")
        rows = []
        for cid in crypto_list:
            entry = data.get(cid, {})
            rows.append({
                "Coin": cid,
                "Price (USD)": entry.get("usd"),
                "Δ 24h": format_delta(entry.get("usd_24h_change"))
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True)
    except Exception as e:
        st.error(f"Failed to fetch crypto prices: {e}")

st.caption("Data sources: Yahoo Finance (yfinance), CoinGecko public API")
