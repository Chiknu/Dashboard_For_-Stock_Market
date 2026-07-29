"""
Main Dashboard — Streamlit
Phase 1: Multi-timeframe Bullish/Bearish matrix for Crypto (Binance) + Forex (MT5)

Run karne ke liye:
    streamlit run app.py

NOTE:
- Crypto (ccxt/Binance) kahi se bhi chalega, internet chahiye.
- Forex (MT5) sirf Windows par chalega jaha MT5 terminal installed + logged-in ho.
  Agar MT5 terminal nahi chal raha to Forex section skip ho jayega (error nahi aayega).
"""

import streamlit as st
import pandas as pd

import config
from fetcher import init_binance_exchange, get_crypto_ohlcv, get_forex_ohlcv_yf
from trend_engine import build_trend_matrix

st.set_page_config(page_title="Multi-TF Trend Dashboard", layout="wide")
st.title("📊 Multi-Timeframe Bullish/Bearish Dashboard")

COLOR_MAP = {
    "Bullish": "background-color: #1e5631; color: white",
    "Bearish": "background-color: #7a1f1f; color: white",
    "Neutral": "background-color: #4a4a4a; color: white",
    "No Data": "background-color: #2a2a2a; color: #888",
}


def style_trend(val):
    return COLOR_MAP.get(val, "")


def style_matrix(df):
    trend_cols = df.columns[1:]
    try:
        # naye pandas (2.1+) mein .map() use hota hai
        return df.style.map(style_trend, subset=trend_cols)
    except AttributeError:
        # purane pandas ke liye fallback
        return df.style.applymap(style_trend, subset=trend_cols)


# ---------------- CRYPTO SECTION ----------------
st.header("🪙 Crypto (KuCoin)")

with st.spinner("Fetching crypto data..."):
    try:
        exchange = init_binance_exchange()

        def crypto_fetch(symbol, tf_code):
            return get_crypto_ohlcv(exchange, symbol, tf_code, limit=config.CANDLE_LOOKBACK)

        crypto_matrix = build_trend_matrix(
            config.CRYPTO_PAIRS, config.CRYPTO_TIMEFRAMES, crypto_fetch
        )
        st.dataframe(
            style_matrix(crypto_matrix),
            use_container_width=True,
        )
    except Exception as e:
        st.error(f"Crypto data fetch failed: {e}")

st.divider()

# ---------------- FOREX/GOLD SECTION ----------------
st.header("💱 Forex / Gold (Yahoo Finance)")

with st.spinner("Fetching forex data..."):
    try:
        def forex_fetch(display_name, tf_label):
            yf_ticker = config.YF_FOREX_MAP[display_name]
            return get_forex_ohlcv_yf(yf_ticker, tf_label, limit=config.CANDLE_LOOKBACK)

        # timeframe dict: {label: label}, kyunki actual mapping YF_TF_SETTINGS mein hai
        yf_tf_dict = {tf: tf for tf in config.YF_TF_SETTINGS}

        forex_matrix = build_trend_matrix(
            list(config.YF_FOREX_MAP.keys()), yf_tf_dict, forex_fetch
        )
        st.dataframe(
            style_matrix(forex_matrix),
            use_container_width=True,
        )
    except Exception as e:
        st.error(f"Forex data fetch failed: {e}")

st.caption(f"Auto-refresh interval suggested: {config.REFRESH_INTERVAL_SEC}s — abhi manual refresh use karo (top-right ⟳ ya page reload).")
