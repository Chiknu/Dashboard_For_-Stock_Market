"""
Main Dashboard — Streamlit
Master summary + Multi-timeframe Bullish/Bearish + Volatility + Levels + Correlation +
Session + Sentiment + News Impact + Order Book (Crypto).
Crypto via KuCoin (ccxt), Forex/Gold via Yahoo Finance (yfinance) — dono cloud-compatible.

Run karne ke liye:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

import config
from fetcher import init_binance_exchange, get_crypto_ohlcv, get_forex_ohlcv_yf
from trend_engine import build_trend_matrix
from volatility_engine import calculate_atr, volatility_label
from levels_engine import calculate_pivot_levels, calculate_weekly_open
from correlation_engine import build_correlation_matrix
from session_engine import get_active_sessions, session_notes
from sentiment_engine import get_fear_greed_index
from news_engine import build_news_impact_table
from master_engine import build_master_summary
from orderbook_engine import build_order_book_summary

st.set_page_config(page_title="Trend Dashboard", page_icon="📊", layout="wide")

# ==================== CUSTOM STYLING ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .block-container { padding-top: 1.5rem; max-width: 1300px; }

    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #1a1d24;
        border-radius: 8px 8px 0 0;
        padding: 10px 18px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2b6cb0 !important;
        color: white !important;
    }

    .summary-card {
        background: linear-gradient(145deg, #1e2129, #23262e);
        border: 1px solid #333844;
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
    }
    .summary-card .label { font-size: 0.8rem; color: #9aa4b2; font-weight: 600; letter-spacing: .03em; text-transform: uppercase; }
    .summary-card .value { font-size: 1.6rem; font-weight: 800; margin-top: 4px; }

    div[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }

    hr { margin: 0.6rem 0 1.2rem 0; }

    div[data-testid="stVerticalBlockBorderWrapper"] > div {
        background-color: #12151c;
        border: 1px solid #262a35;
        border-radius: 14px;
        padding: 6px 10px 14px 10px;
    }
</style>
""", unsafe_allow_html=True)


def card_header(title: str, label: str = ""):
    """Card ke top pe title (left) + chhota grey label (right)."""
    c1, c2 = st.columns([4, 1])
    with c1:
        st.markdown(f"<div style='font-weight:700; font-size:1.15rem; padding-top:4px;'>{title}</div>", unsafe_allow_html=True)
    with c2:
        if label:
            st.markdown(f"<div style='text-align:right; color:#8b93a3; font-size:0.85rem; padding-top:10px;'>{label}</div>", unsafe_allow_html=True)


# ==================== REFRESH BUTTON ====================
_, col_refresh = st.columns([5, 1])
with col_refresh:
    if st.button("🔄 Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

st.title("📊 Multi-Timeframe Bullish/Bearish Dashboard")
st.caption("Crypto + Forex/Gold trend, volatility, levels, correlation, sentiment, news aur order book — ek dashboard mein.")

# ==================== TOP SUMMARY CARDS ====================
_active_sessions = get_active_sessions()
_fng = get_fear_greed_index()

card1, card2, card3 = st.columns(3)
with card1:
    st.markdown(f"""
    <div class="summary-card">
        <div class="label">🕐 Active Session</div>
        <div class="value" style="font-size:1.1rem;">{', '.join(_active_sessions)}</div>
    </div>
    """, unsafe_allow_html=True)
with card2:
    fng_val = _fng["value"] if _fng else "N/A"
    fng_class = _fng["classification"] if _fng else "No Data"
    st.markdown(f"""
    <div class="summary-card">
        <div class="label">😨😎 Fear &amp; Greed</div>
        <div class="value">{fng_val} <span style="font-size:0.9rem; font-weight:600; color:#9aa4b2;">({fng_class})</span></div>
    </div>
    """, unsafe_allow_html=True)
with card3:
    st.markdown(f"""
    <div class="summary-card">
        <div class="label">📡 Pairs Tracked</div>
        <div class="value">{len(config.CRYPTO_PAIRS) + len(config.YF_FOREX_MAP)}</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# ==================== STYLING HELPERS ====================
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
        return df.style.map(style_trend, subset=trend_cols)
    except AttributeError:
        return df.style.applymap(style_trend, subset=trend_cols)


def style_risk(val):
    return {
        "Low": "background-color: #1e5631; color: white",
        "Medium": "background-color: #7a6a1f; color: white",
        "High": "background-color: #7a1f1f; color: white",
    }.get(val, "")


def style_risk_df(df):
    try:
        return df.style.map(style_risk, subset=["Risk Level"])
    except AttributeError:
        return df.style.applymap(style_risk, subset=["Risk Level"])


def style_signal(val):
    v = str(val)
    if "Strong Bullish" in v:
        return "background-color: #164d29; color: white; font-weight:700;"
    if "Bullish" in v:
        return "background-color: #1e5631; color: white"
    if "Strong Bearish" in v:
        return "background-color: #5c1414; color: white; font-weight:700;"
    if "Bearish" in v:
        return "background-color: #7a1f1f; color: white"
    if "Mixed" in v:
        return "background-color: #7a6a1f; color: white"
    return "background-color: #2a2a2a; color: #888"


def style_master_df(df):
    style_map = {}
    for col in df.columns:
        if col == "Overall Signal":
            style_map[col] = style_signal
        elif col == "Risk Level":
            style_map[col] = style_risk
        elif col.startswith("TF: ") or col == "News Bias":
            style_map[col] = style_trend if col.startswith("TF: ") else style_signal

    styler = df.style
    for col, fn in style_map.items():
        try:
            styler = styler.map(fn, subset=[col])
        except AttributeError:
            styler = styler.applymap(fn, subset=[col])
    return styler


def style_pressure(val):
    v = str(val)
    if "Buy" in v:
        return "background-color: #1e5631; color: white"
    if "Sell" in v:
        return "background-color: #7a1f1f; color: white"
    return "background-color: #2a2a2a; color: #888"


def style_orderbook_df(df):
    try:
        return df.style.map(style_pressure, subset=["Pressure"])
    except AttributeError:
        return df.style.applymap(style_pressure, subset=["Pressure"])


# ==================== SHARED DATA (computed once, reused across tabs) ====================
exchange = init_binance_exchange()


@st.cache_data(ttl=config.REFRESH_INTERVAL_SEC)
def get_crypto_trend_matrix():
    def crypto_fetch(symbol, tf_code):
        return get_crypto_ohlcv(exchange, symbol, tf_code, limit=config.CANDLE_LOOKBACK)
    return build_trend_matrix(config.CRYPTO_PAIRS, config.CRYPTO_TIMEFRAMES, crypto_fetch)


@st.cache_data(ttl=config.REFRESH_INTERVAL_SEC)
def get_forex_trend_matrix():
    def forex_fetch(display_name, tf_label):
        yf_ticker = config.YF_FOREX_MAP[display_name]
        return get_forex_ohlcv_yf(yf_ticker, tf_label, limit=config.CANDLE_LOOKBACK)
    yf_tf_dict = {tf: tf for tf in config.YF_TF_SETTINGS}
    return build_trend_matrix(list(config.YF_FOREX_MAP.keys()), yf_tf_dict, forex_fetch)


@st.cache_data(ttl=config.REFRESH_INTERVAL_SEC)
def get_all_daily_data():
    data = {}
    for pair in config.CRYPTO_PAIRS:
        df = get_crypto_ohlcv(exchange, pair, config.CRYPTO_TIMEFRAMES["D1"], limit=100)
        if not df.empty:
            data[pair] = df
    for display_name, yf_ticker in config.YF_FOREX_MAP.items():
        df = get_forex_ohlcv_yf(yf_ticker, "D1", limit=100)
        if not df.empty:
            data[display_name] = df
    return data


@st.cache_data(ttl=config.REFRESH_INTERVAL_SEC)
def get_news_summary():
    if config.NEWSAPI_KEY.startswith("YAHA_"):
        return [], {}
    return build_news_impact_table(config.PAIR_NEWS_KEYWORDS, config.NEWSAPI_KEY, config.NEWS_ARTICLES_PER_PAIR)


@st.cache_data(ttl=config.REFRESH_INTERVAL_SEC)
def get_orderbook_summaries():
    """
    Crypto pairs ke liye order book summary (Buy Wall / Sell Wall / Pressure).
    Forex/Gold (yfinance) ke liye order book data available nahi hai, isliye
    ye sirf config.CRYPTO_PAIRS pe chalta hai.
    """
    summaries = {}
    for pair in config.CRYPTO_PAIRS:
        try:
            summaries[pair] = build_order_book_summary(exchange, pair, limit=50)
        except Exception as e:
            st.session_state[f"_orderbook_error_{pair}"] = str(e)
    return summaries


try:
    crypto_matrix = get_crypto_trend_matrix()
except Exception as e:
    crypto_matrix = pd.DataFrame()
    st.session_state["_crypto_error"] = str(e)

try:
    forex_matrix = get_forex_trend_matrix()
except Exception as e:
    forex_matrix = pd.DataFrame()
    st.session_state["_forex_error"] = str(e)

all_pairs_daily = get_all_daily_data()
news_rows, news_summary = get_news_summary()

try:
    orderbook_summaries = get_orderbook_summaries()
except Exception as e:
    orderbook_summaries = {}
    st.session_state["_orderbook_error"] = str(e)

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

price_series = {
    pair: df.set_index("time")["close"] for pair, df in all_pairs_daily.items() if not df.empty
}
corr_matrix = build_correlation_matrix(price_series)

# Combined trend matrix (crypto + forex) for the Master tab
combined_trend_matrix = pd.concat([crypto_matrix, forex_matrix], ignore_index=True) if not crypto_matrix.empty or not forex_matrix.empty else pd.DataFrame()
_timeframe_cols = [c for c in combined_trend_matrix.columns if c != "Pair"] if not combined_trend_matrix.empty else []

master_df = pd.DataFrame()
if not combined_trend_matrix.empty:
    master_df = build_master_summary(combined_trend_matrix, _timeframe_cols, vol_df, levels_rows, news_summary)

# Orderbook summary table (Pair / Buy Wall / Sell Wall / Pressure)
orderbook_rows = []
for pair, ob in orderbook_summaries.items():
    buy_wall = ob.get("buy_wall", {})
    sell_wall = ob.get("sell_wall", {})
    orderbook_rows.append({
        "Pair": pair,
        "Buy Wall Price": buy_wall.get("price"),
        "Buy Wall Qty": buy_wall.get("qty"),
        "Sell Wall Price": sell_wall.get("price"),
        "Sell Wall Qty": sell_wall.get("qty"),
        "Total Bid Qty": ob.get("total_bid_qty"),
        "Total Ask Qty": ob.get("total_ask_qty"),
        "Pressure": ob.get("pressure"),
    })
orderbook_df = pd.DataFrame(orderbook_rows)

SIGNAL_COLORS = {
    "Strong Bullish": "#1e8449",
    "Bullish": "#2ecc71",
    "Bullish (caution)": "#82e0aa",
    "Mixed / Wait": "#f4d03f",
    "Bearish (caution)": "#f1948a",
    "Bearish": "#e74c3c",
    "Strong Bearish": "#943126",
    "No Data": "#555555",
}
RISK_COLORS = {"Low": "#2ecc71", "Medium": "#f4d03f", "High": "#e74c3c"}


def _plotly_dark(fig, height=320):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#d7dce3"),
        margin=dict(l=10, r=10, t=30, b=10),
        height=height,
    )
    return fig


def signal_distribution_chart(master_df: pd.DataFrame):
    counts = master_df["Overall Signal"].value_counts()
    colors = [SIGNAL_COLORS.get(label, "#888888") for label in counts.index]
    fig = go.Figure(data=[go.Pie(
        labels=counts.index, values=counts.values, hole=0.55,
        marker=dict(colors=colors), textinfo="value+label",
    )])
    return _plotly_dark(fig)


def volatility_bar_chart(vol_df: pd.DataFrame):
    df = vol_df[vol_df["ATR %"].apply(lambda x: isinstance(x, (int, float)))].copy()
    if df.empty:
        return None
    colors = [RISK_COLORS.get(r, "#888888") for r in df["Risk Level"]]
    fig = go.Figure(data=[go.Bar(
        x=df["Pair"], y=df["ATR %"], marker_color=colors, text=df["Risk Level"], textposition="outside",
    )])
    fig.update_layout(yaxis_title="ATR %", xaxis_title="")
    return _plotly_dark(fig)


def orderbook_depth_chart(bid_df: pd.DataFrame, ask_df: pd.DataFrame):
    """Bid/Ask depth chart — cumulative quantity vs price."""
    fig = go.Figure()
    if not bid_df.empty:
        bids_sorted = bid_df.sort_values("price", ascending=False).copy()
        bids_sorted["cum_qty"] = bids_sorted["qty"].cumsum()
        fig.add_trace(go.Scatter(
            x=bids_sorted["price"], y=bids_sorted["cum_qty"],
            mode="lines", fill="tozeroy", name="Bids (Buy)",
            line=dict(color="#2ecc71"),
        ))
    if not ask_df.empty:
        asks_sorted = ask_df.sort_values("price", ascending=True).copy()
        asks_sorted["cum_qty"] = asks_sorted["qty"].cumsum()
        fig.add_trace(go.Scatter(
            x=asks_sorted["price"], y=asks_sorted["cum_qty"],
            mode="lines", fill="tozeroy", name="Asks (Sell)",
            line=dict(color="#e74c3c"),
        ))
    fig.update_layout(xaxis_title="Price", yaxis_title="Cumulative Qty")
    return _plotly_dark(fig, height=350)


tab_master, tab_crypto, tab_forex, tab_vol, tab_levels, tab_corr, tab_session, tab_sentiment, tab_news, tab_orderbook = st.tabs(
    ["🧭 Master", "🪙 Crypto", "💱 Forex/Gold", "⚡ Volatility", "📐 S/R Levels", "🔗 Correlation", "🕐 Session", "😨😎 Sentiment", "📰 News Impact", "📖 Order Book"]
)

# ---------------- TAB: MASTER DASHBOARD ----------------
with tab_master:
    with st.container(border=True):
        card_header("🧭 Master Dashboard", "all signals combined")
        st.caption("Har pair ke liye trend (har timeframe), volatility, levels, aur news — sab ek "
                   "wide table mein. Dayen scroll karke saare columns dekho. Ye final trading advice "
                   "NAHI hai — sirf ek quick, ek-nazar-mein overview hai.")
        if master_df.empty:
            st.info("Master summary abhi available nahi — pehle Crypto/Forex tabs load hone do.")
        else:
            st.dataframe(style_master_df(master_df), use_container_width=True)
            st.caption("**Trend Consensus** = kitne timeframes bullish hain (total ke against). "
                       "**News Bias** sirf tab dikhega jab NewsAPI key set ho.")

    st.write("")

    chart1, chart2 = st.columns(2)
    with chart1:
        with st.container(border=True):
            card_header("📊 Signal Distribution", "all pairs")
            if not master_df.empty:
                st.plotly_chart(signal_distribution_chart(master_df), use_container_width=True)
            else:
                st.info("Chart ke liye data available nahi.")
    with chart2:
        with st.container(border=True):
            card_header("⚡ Volatility Comparison", "ATR %")
            if not vol_df.empty:
                fig = volatility_bar_chart(vol_df)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Volatility chart ke liye data available nahi.")
            else:
                st.info("Volatility chart ke liye data available nahi.")

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        with st.container(border=True):
            card_header("🔗 Correlation Matrix", "daily closes")
            if not corr_matrix.empty:
                try:
                    st.dataframe(
                        corr_matrix.style.background_gradient(cmap="RdYlGn", vmin=-1, vmax=1),
                        use_container_width=True,
                    )
                except ImportError:
                    st.dataframe(corr_matrix, use_container_width=True)
            else:
                st.info("Correlation ke liye kaafi data nahi mila.")

    with col_m2:
        with st.container(border=True):
            card_header("🕐 Session + 😨😎 Sentiment", "live")
            st.write(f"**Active session(s):** {', '.join(_active_sessions)}")
            notes = session_notes()
            for session in _active_sessions:
                if session in notes:
                    st.caption(f"**{session}:** {notes[session]}")
            st.divider()
            if _fng:
                st.metric(label="Fear & Greed Index (Crypto)", value=_fng["value"], delta=_fng["classification"])
            else:
                st.caption("Fear & Greed data abhi available nahi.")

# ---------------- TAB: CRYPTO TREND ----------------
with tab_crypto:
    with st.container(border=True):
        card_header("🪙 Crypto (KuCoin)", "by timeframe")
        if "_crypto_error" in st.session_state:
            st.error(f"Crypto data fetch failed: {st.session_state['_crypto_error']}")
        elif crypto_matrix.empty:
            st.info("Crypto data load ho raha hai...")
        else:
            st.dataframe(style_matrix(crypto_matrix), use_container_width=True)

# ---------------- TAB: FOREX/GOLD TREND ----------------
with tab_forex:
    with st.container(border=True):
        card_header("💱 Forex / Gold (Yahoo Finance)", "by timeframe")
        if "_forex_error" in st.session_state:
            st.error(f"Forex data fetch failed: {st.session_state['_forex_error']}")
        elif forex_matrix.empty:
            st.info("Forex data load ho raha hai...")
        else:
            st.dataframe(style_matrix(forex_matrix), use_container_width=True)

# ---------------- TAB: VOLATILITY ----------------
with tab_vol:
    with st.container(border=True):
        card_header("⚡ Volatility & Risk Meter", "ATR based")
        if not vol_df.empty:
            st.dataframe(style_risk_df(vol_df), use_container_width=True)
            st.caption("High volatility = zyada risk — position size chhota rakho is pair mein.")
        else:
            st.info("Volatility data abhi available nahi.")

# ---------------- TAB: S/R LEVELS ----------------
with tab_levels:
    with st.container(border=True):
        card_header("📐 Support/Resistance & Key Levels", "daily pivots")
        if levels_rows:
            st.dataframe(pd.DataFrame(levels_rows), use_container_width=True)
            st.caption("Pivot/R1/S1 classic formula se calculate kiye gaye hain (prev day H/L/C ke basis par).")
        else:
            st.info("Levels data abhi available nahi.")

# ---------------- TAB: CORRELATION ----------------
with tab_corr:
    with st.container(border=True):
        card_header("🔗 Correlation Matrix", "daily closes")
        if not corr_matrix.empty:
            try:
                st.dataframe(
                    corr_matrix.style.background_gradient(cmap="RdYlGn", vmin=-1, vmax=1),
                    use_container_width=True,
                )
            except ImportError:
                st.dataframe(corr_matrix, use_container_width=True)
            st.caption("1.0 = perfectly correlated (sath move karte hain), -1.0 = opposite move, 0 = koi relation nahi. "
                       "High correlation wale pairs mein ek sath trade lena risk double kar sakta hai.")
        else:
            st.info("Correlation calculate karne ke liye kaafi data nahi mila.")

# ---------------- TAB: SESSION ----------------
with tab_session:
    with st.container(border=True):
        card_header("🕐 Trading Session", "live")
        notes = session_notes()
        st.write(f"**Abhi active session(s):** {', '.join(_active_sessions)}")
        for session in _active_sessions:
            if session in notes:
                st.caption(f"**{session}:** {notes[session]}")

# ---------------- TAB: SENTIMENT ----------------
with tab_sentiment:
    with st.container(border=True):
        card_header("😨😎 Market Sentiment", "Fear & Greed Index")
        if _fng:
            st.metric(label="Fear & Greed Index", value=_fng["value"], delta=_fng["classification"])
            st.caption("0 = Extreme Fear, 100 = Extreme Greed. Extreme fear kabhi kabhi buying opportunity hoti hai, "
                       "extreme greed correction ka signal ho sakta hai — lekin ye standalone signal nahi hai.")
        else:
            st.info("Fear & Greed data abhi fetch nahi ho paya.")

# ---------------- TAB: NEWS IMPACT ----------------
with tab_news:
    with st.container(border=True):
        card_header("📰 News Impact Predictor", "sentiment based")
        st.caption("Recent news headlines ka sentiment analyze karke har pair ke liye ek probabilistic "
                   "bullish/bearish bias diya gaya hai. Ye guaranteed direction NAHI hai — sirf ek signal hai.")

        if config.NEWSAPI_KEY.startswith("YAHA_"):
            st.warning(
                "NewsAPI key set nahi hai. https://newsapi.org/register se free key lo aur "
                "config.py mein `NEWSAPI_KEY` variable mein daal do."
            )
        else:
            st.subheader("Pair-wise Bias Summary")
            summary_rows = [
                {
                    "Pair": pair,
                    "Bias": info["bias"],
                    "Avg Sentiment Score": info["avg_score"],
                    "Articles Analyzed": info["article_count"],
                }
                for pair, info in news_summary.items()
            ]
            summary_df = pd.DataFrame(summary_rows)

            def style_bias(val):
                if "Bullish" in str(val):
                    return "background-color: #1e5631; color: white"
                elif "Bearish" in str(val):
                    return "background-color: #7a1f1f; color: white"
                return "background-color: #4a4a4a; color: white"

            if not summary_df.empty:
                try:
                    st.dataframe(summary_df.style.map(style_bias, subset=["Bias"]), use_container_width=True)
                except AttributeError:
                    st.dataframe(summary_df.style.applymap(style_bias, subset=["Bias"]), use_container_width=True)

            st.subheader("Individual Headlines")
            if news_rows:
                st.dataframe(pd.DataFrame(news_rows), use_container_width=True)
            else:
                st.info("Koi headlines nahi mili — API key check karo ya thodi der baad try karo.")

# ---------------- TAB: ORDER BOOK ----------------
with tab_orderbook:
    with st.container(border=True):
        card_header("📖 Order Book — Buy Wall / Sell Wall", "Crypto only (KuCoin)")
        st.caption("Ye batata hai sabse bada Buy Wall aur Sell Wall kaha lage hue hain — matlab kis price pe "
                   "sabse zyada buy/sell orders queue mein khade hain. **NOTE:** Forex/Gold (yfinance) ke liye "
                   "ye feature kaam nahi karta kyunki yfinance L2 order book data nahi deta, sirf OHLCV deta hai — "
                   "isliye ye sirf Crypto pairs ke liye available hai.")

        if "_orderbook_error" in st.session_state:
            st.error(f"Order book fetch failed: {st.session_state['_orderbook_error']}")

        if orderbook_df.empty:
            st.info("Order book data abhi available nahi.")
        else:
            st.dataframe(style_orderbook_df(orderbook_df), use_container_width=True)
            st.caption("**Pressure** = total bid qty vs total ask qty ke basis par — jiska total zyada hai "
                       "wahi 'pressure' dikhaya gaya hai. Ye sirf snapshot hai, guaranteed direction nahi.")

        st.write("")
        st.subheader("Depth Chart (per pair)")
        selected_pair = st.selectbox("Pair chuno", list(orderbook_summaries.keys())) if orderbook_summaries else None
        if selected_pair:
            ob = orderbook_summaries[selected_pair]
            c1, c2, c3 = st.columns(3)
            with c1:
                bw = ob.get("buy_wall", {})
                st.metric("🟢 Buy Wall", f"{bw.get('price', 'N/A')}", f"Qty: {bw.get('qty', 'N/A')}")
            with c2:
                sw = ob.get("sell_wall", {})
                st.metric("🔴 Sell Wall", f"{sw.get('price', 'N/A')}", f"Qty: {sw.get('qty', 'N/A')}")
            with c3:
                st.metric("⚖️ Pressure", ob.get("pressure", "N/A"))
            fig = orderbook_depth_chart(ob.get("bid_df", pd.DataFrame()), ob.get("ask_df", pd.DataFrame()))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Depth chart dekhne ke liye pair select karo.")
