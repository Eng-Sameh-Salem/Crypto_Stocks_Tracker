
#!/usr/bin/env python3
import argparse, sys, requests, pandas as pd, yfinance as yf

def crypto_prices(ids, vs="usd"):
    url = "https://api.coingecko.com/api/v3/simple/price"
    r = requests.get(url, params={"ids": ",".join(ids), "vs_currencies": vs, "include_24hr_change":"true"}, timeout=15)
    r.raise_for_status()
    return r.json()

def stocks_quote(tickers):
    out = []
    for t in tickers:
        info = yf.Ticker(t).fast_info
        last = float(getattr(info, "last_price", 0)) if getattr(info, "last_price", None) is not None else None
        prev = float(getattr(info, "previous_close", 0)) if getattr(info, "previous_close", None) is not None else None
        chg = (last - prev)/prev*100 if (last is not None and prev not in (None, 0)) else None
        out.append({"ticker": t, "last": last, "prev_close": prev, "pct_1d": chg})
    return pd.DataFrame(out)

def main():
    ap = argparse.ArgumentParser(description="Crypto & Stocks Tracker (CLI)")
    ap.add_argument("--stocks", type=str, default="AAPL,MSFT,GOOGL")
    ap.add_argument("--crypto", type=str, default="bitcoin,ethereum,solana")
    args = ap.parse_args()

    tickers = [x.strip().upper() for x in args.stocks.split(",") if x.strip()]
    coins = [x.strip().lower() for x in args.crypto.split(",") if x.strip()]

    print("=== Stocks ===")
    print(stocks_quote(tickers).to_string(index=False))

    print("\n=== Crypto (USD) ===")
    data = crypto_prices(coins, "usd")
    rows = []
    for cid in coins:
        e = data.get(cid, {})
        rows.append({"coin": cid, "price_usd": e.get("usd"), "chg_24h": e.get("usd_24h_change")})
    print(pd.DataFrame(rows).to_string(index=False))

if __name__ == "__main__":
    sys.exit(main())
