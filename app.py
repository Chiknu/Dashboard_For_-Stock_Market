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
from volatility_engine import calculate_atr, volatility_label
from levels_engine import calculate_pivot_levels, calculate_weekly_open
from correlation_engine import build_correlation_matrix
from session_engine import get_active_sessions, session_notes
from sentiment_engine import get_fear_greed_index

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

st.divider()

# ---------------- COLLECT DAILY DATA (reused for volatility, levels, correlation) ----------------
all_pairs_daily = {}  # {display_name: daily_ohlcv_df}

with st.spinner("Fetching daily data for analysis..."):
    for pair in config.CRYPTO_PAIRS:
        df = get_crypto_ohlcv(exchange, pair, config.CRYPTO_TIMEFRAMES["D1"], limit=100)
        if not df.empty:
            all_pairs_daily[pair] = df

    for display_name, yf_ticker in config.YF_FOREX_MAP.items():
        df = get_forex_ohlcv_yf(yf_ticker, "D1", limit=100)
        if not df.empty:
            all_pairs_daily[display_name] = df

# ---------------- VOLATILITY & RISK METER ----------------
st.header("⚡ Volatility & Risk Meter")

vol_rows = []
for pair, df in all_pairs_daily.items():
    atr = calculate_atr(df)
    last_price = df["close"].iloc[-1] if not df.empty else None
    vol = volatility_label(atr, last_price)
    vol_rows.append({
        "Pair": pair,
        "ATR (abs)": round(atr, 5) if atr else "N/A",
        "ATR %": vol["atr_pct"],
        "Risk Level": vol["label"],
    })

vol_df = pd.DataFrame(vol_rows)


def style_risk(val):
    return {
        "Low": "background-color: #1e5631; color: white",
        "Medium": "background-color: #7a6a1f; color: white",
        "High": "background-color: #7a1f1f; color: white",
    }.get(val, "")


if not vol_df.empty:
    try:
        st.dataframe(vol_df.style.map(style_risk, subset=["Risk Level"]), use_container_width=True)
    except AttributeError:
        st.dataframe(vol_df.style.applymap(style_risk, subset=["Risk Level"]), use_container_width=True)
    st.caption("High volatility = zyada risk — position size chhota rakho is pair mein.")
else:
    st.info("Volatility data abhi available nahi.")

st.divider()

# ---------------- SUPPORT/RESISTANCE & KEY LEVELS ----------------
st.header("📐 Support/Resistance & Key Levels")

levels_rows = []
for pair, df in all_pairs_daily.items():
    levels = calculate_pivot_levels(df)
    weekly_open = calculate_weekly_open(df)
    if levels:
        levels_rows.append({
            "Pair": pair,
            "Prev Day High": levels["prev_day_high"],
            "Prev Day Low": levels["prev_day_low"],
            "Pivot": levels["pivot"],
            "R1": levels["r1"],
            "S1": levels["s1"],
            "Weekly Open": weekly_open,
        })

if levels_rows:
    st.dataframe(pd.DataFrame(levels_rows), use_container_width=True)
    st.caption("Pivot/R1/S1 classic formula se calculate kiye gaye hain (prev day H/L/C ke basis par).")
else:
    st.info("Levels data abhi available nahi.")

st.divider()

# ---------------- CORRELATION MATRIX ----------------
st.header("🔗 Correlation Matrix")

price_series = {
    pair: df.set_index("time")["close"] for pair, df in all_pairs_daily.items() if not df.empty
}
corr_matrix = build_correlation_matrix(price_series)

if not corr_matrix.empty:
    st.dataframe(
        corr_matrix.style.background_gradient(cmap="RdYlGn", vmin=-1, vmax=1),
        use_container_width=True,
    )
    st.caption("1.0 = perfectly correlated (sath move karte hain), -1.0 = opposite move, 0 = koi relation nahi. "
               "High correlation wale pairs mein ek sath trade lena risk double kar sakta hai.")
else:
    st.info("Correlation calculate karne ke liye kaafi data nahi mila.")

st.divider()

# ---------------- SESSION-WISE INFO ----------------
st.header("🕐 Trading Session")

active = get_active_sessions()
notes = session_notes()
st.write(f"**Abhi active session(s):** {', '.join(active)}")
for session in active:
    if session in notes:
        st.caption(f"**{session}:** {notes[session]}")

st.divider()

# ---------------- SENTIMENT (FEAR & GREED) ----------------
st.header("😨😎 Market Sentiment — Fear & Greed Index (Crypto)")

fng = get_fear_greed_index()
if fng:
    st.metric(label="Fear & Greed Index", value=fng["value"], delta=fng["classification"])
    st.caption("0 = Extreme Fear, 100 = Extreme Greed. Extreme fear kabhi kabhi buying opportunity hoti hai, "
               "extreme greed correction ka signal ho sakta hai — lekin ye standalone signal nahi hai.")
else:
    st.info("Fear & Greed data abhi fetch nahi ho paya.")

st.divider()

st.caption(f"Auto-refresh interval suggested: {config.REFRESH_INTERVAL_SEC}s — abhi manual refresh use karo (top-right ⟳ ya page reload).")
