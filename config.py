"""
Central config — pairs, timeframes, and settings.
Edit yahan se pairs/timeframes add/remove kar sakte ho.
"""

# ---------------- CRYPTO (via Binance / ccxt) ----------------
CRYPTO_PAIRS = [
    "BTC/USDT",
    "ETH/USDT",
    "SOL/USDT",
    "BNB/USDT",
    "XRP/USDT",
]

# ---------------- FOREX (via MT5) ----------------
# Apne broker (Exness) ke symbol names yahan daalo — 'm' suffix ho sakta hai
FOREX_PAIRS = [
    "EURUSDm",
    "GBPUSDm",
    "USDJPYm",
    "XAUUSDm",  # Gold
]

# ---------------- TIMEFRAMES ----------------
# ccxt (crypto) ke liye format
CRYPTO_TIMEFRAMES = {
    "M1": "1m",
    "M5": "5m",
    "M15": "15m",
    "M30": "30m",
    "H1": "1h",
    "H4": "4h",
    "D1": "1d",
}

# MT5 (forex) ke liye format — MetaTrader5 constants ka use hoga (data_fetcher mein)
MT5_TIMEFRAMES = ["M1", "M5", "M15", "M30", "H1", "H4", "D1"]

# Kitne candles fetch karne hain trend calculate karne ke liye
CANDLE_LOOKBACK = 200

# Trend engine settings
EMA_FAST = 20
EMA_SLOW = 50

# Dashboard auto-refresh (seconds) — Streamlit mein use hoga
REFRESH_INTERVAL_SEC = 60
