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


# ---------------- FOREX FETCH (MT5) ----------------
# NOTE: Ye function sirf Windows par chalega jaha MetaTrader5 terminal installed ho.
_MT5_TF_MAP = None  # lazy init, kyunki MetaTrader5 import sirf Windows pe available hai


def init_mt5():
    """MT5 terminal se connect karta hai. Terminal already open + logged in hona chahiye."""
    import MetaTrader5 as mt5
    global _MT5_TF_MAP
    if not mt5.initialize():
        raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()}")

    _MT5_TF_MAP = {
        "M1": mt5.TIMEFRAME_M1,
        "M5": mt5.TIMEFRAME_M5,
        "M15": mt5.TIMEFRAME_M15,
        "M30": mt5.TIMEFRAME_M30,
        "H1": mt5.TIMEFRAME_H1,
        "H4": mt5.TIMEFRAME_H4,
        "D1": mt5.TIMEFRAME_D1,
    }
    return mt5


def get_forex_ohlcv(mt5, symbol: str, timeframe_label: str, limit: int = 200) -> pd.DataFrame:
    """
    mt5: init_mt5() se return hua module
    symbol: e.g. 'EURUSDm'
    timeframe_label: 'M1', 'M5', 'H1', etc. (config.MT5_TIMEFRAMES se)
    """
    try:
        tf = _MT5_TF_MAP[timeframe_label]
        rates = mt5.copy_rates_from_pos(symbol, tf, 0, limit)
        if rates is None or len(rates) == 0:
            print(f"[WARN] no data for {symbol} {timeframe_label}: {mt5.last_error()}")
            return pd.DataFrame()
        df = pd.DataFrame(rates)
        df["time"] = pd.to_datetime(df["time"], unit="s")
        df = df.rename(columns={"tick_volume": "volume"})
        return df[["time", "open", "high", "low", "close", "volume"]]
    except Exception as e:
        print(f"[ERROR] forex fetch failed for {symbol} {timeframe_label}: {e}")
        return pd.DataFrame()
