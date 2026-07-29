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

# ---------------- FOREX/GOLD (via yfinance — cloud compatible) ----------------
# Display name -> yfinance ticker
YF_FOREX_MAP = {
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
    "XAUUSD": "XAUUSD=X",  # Gold
}

# yfinance interval + period settings per timeframe label
# (H4 ko 60m data resample karke banaya jayega, kyunki yfinance seedha 4h nahi deta)
YF_TF_SETTINGS = {
    "M1":  {"interval": "1m",  "period": "5d"},
    "M5":  {"interval": "5m",  "period": "60d"},
    "M15": {"interval": "15m", "period": "60d"},
    "M30": {"interval": "30m", "period": "60d"},
    "H1":  {"interval": "60m", "period": "730d"},
    "H4":  {"interval": "60m", "period": "730d"},  # resampled to 4H in code
    "D1":  {"interval": "1d",  "period": "2y"},
}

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

# Kitne candles fetch karne hain trend calculate karne ke liye
CANDLE_LOOKBACK = 200

# Trend engine settings
EMA_FAST = 20
EMA_SLOW = 50

# Dashboard auto-refresh (seconds) — Streamlit mein use hoga
REFRESH_INTERVAL_SEC = 60
