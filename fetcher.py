"""
OHLCV data fetch karta hai — crypto (ccxt/Binance) aur forex (MT5) dono se.
Har function ek pandas DataFrame return karta hai columns ke saath:
['time', 'open', 'high', 'low', 'close', 'volume']
"""

import pandas as pd

# ---------------- CRYPTO FETCH (ccxt) ----------------
def get_crypto_ohlcv(exchange, symbol: str, timeframe: str, limit: int = 200) -> pd.DataFrame:
    """
    exchange: ek already-initialized ccxt exchange object (Binance)
    symbol: e.g. 'BTC/USDT'
    timeframe: ccxt format e.g. '5m', '1h', '1d'
    """
    try:
        raw = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        df = pd.DataFrame(raw, columns=["time", "open", "high", "low", "close", "volume"])
        df["time"] = pd.to_datetime(df["time"], unit="ms")
        return df
    except Exception as e:
        print(f"[ERROR] crypto fetch failed for {symbol} {timeframe}: {e}")
        return pd.DataFrame()


def init_binance_exchange():
    """
    Public OHLCV data ke liye — API key ki zaroorat nahi.
    NOTE: Binance apni API ko US-based cloud servers (jaise Streamlit Cloud) se
    block karta hai (HTTP 451 error). Isliye yaha KuCoin use kar rahe hain,
    jo free public data deta hai aur cloud se block nahi hota.
    """
    import ccxt
    return ccxt.kucoin({"enableRateLimit": True})


# ---------------- FOREX/GOLD FETCH (yfinance — cloud compatible) ----------------
def get_forex_ohlcv_yf(yf_ticker: str, timeframe_label: str, limit: int = 200) -> pd.DataFrame:
    """
    yf_ticker: e.g. 'EURUSD=X', 'XAUUSD=X'
    timeframe_label: 'M1', 'M5', 'M15', 'M30', 'H1', 'H4', 'D1'
    H4 yfinance se seedha nahi milta -> H1 (60m) data ko resample karke banaya jata hai.
    """
    import yfinance as yf
    import config

    try:
        settings = config.YF_TF_SETTINGS[timeframe_label]
        raw = yf.download(
            yf_ticker,
            interval=settings["interval"],
            period=settings["period"],
            progress=False,
            auto_adjust=False,
        )
        if raw is None or raw.empty:
            print(f"[WARN] no yfinance data for {yf_ticker} {timeframe_label}")
            return pd.DataFrame()

        raw = raw.reset_index()
        # yfinance multi-index columns aa sakte hain single ticker ke sath bhi -> flatten
        if isinstance(raw.columns, pd.MultiIndex):
            raw.columns = [c[0] for c in raw.columns]

        time_col = "Datetime" if "Datetime" in raw.columns else "Date"
        rename_map = {
            time_col: "time", "Open": "open", "High": "high",
            "Low": "low", "Close": "close", "Volume": "volume",
        }
        df = raw.rename(columns=rename_map)

        # Forex/commodity/index tickers pe 'Volume' column kabhi missing ya sab NaN/0 hota hai —
        # isse handle karo taaki dropna() galti se valid candles na drop kare.
        if "volume" not in df.columns:
            df["volume"] = 0
        df["volume"] = df["volume"].fillna(0)

        df = df[["time", "open", "high", "low", "close", "volume"]]

        if timeframe_label == "H4":
            df = (
                df.set_index("time")
                .resample("4h")
                .agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
                .dropna(subset=["open", "high", "low", "close"])  # sirf price data ke basis par drop karo, volume ke nahi
                .reset_index()
            )

        return df.tail(limit).reset_index(drop=True)
    except Exception as e:
        print(f"[ERROR] forex fetch failed for {yf_ticker} {timeframe_label}: {e}")
        return pd.DataFrame()
