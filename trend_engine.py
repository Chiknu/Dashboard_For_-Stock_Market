"""
Part 1: Multi-timeframe Bullish/Bearish Detector
Logic: EMA crossover (fast vs slow) + simple market structure (HH/HL vs LH/LL)
"""

import pandas as pd


def calculate_trend(df: pd.DataFrame, ema_fast: int = 20, ema_slow: int = 50) -> dict:
    """
    df: OHLCV dataframe (columns: time, open, high, low, close, volume)
    Returns: {"trend": "Bullish"/"Bearish"/"Neutral", "strength": float, "detail": str}
    """
    if df.empty or len(df) < ema_slow + 5:
        return {"trend": "No Data", "strength": 0, "detail": "insufficient candles"}

    df = df.copy()
    df["ema_fast"] = df["close"].ewm(span=ema_fast, adjust=False).mean()
    df["ema_slow"] = df["close"].ewm(span=ema_slow, adjust=False).mean()

    last = df.iloc[-1]
    ema_signal = "Bullish" if last["ema_fast"] > last["ema_slow"] else "Bearish"

    # --- simple market structure check on last ~30 candles ---
    recent = df.tail(30).reset_index(drop=True)
    highs = recent["high"]
    lows = recent["low"]

    # naive swing check: compare recent half vs earlier half
    mid = len(recent) // 2
    higher_highs = highs[mid:].max() > highs[:mid].max()
    higher_lows = lows[mid:].min() > lows[:mid].min()
    lower_highs = highs[mid:].max() < highs[:mid].max()
    lower_lows = lows[mid:].min() < lows[:mid].min()

    if higher_highs and higher_lows:
        structure = "Bullish"
    elif lower_highs and lower_lows:
        structure = "Bearish"
    else:
        structure = "Neutral"

    # --- combine EMA + structure ---
    if ema_signal == structure:
        final_trend = ema_signal
        strength = 1.0  # dono agree kar rahe hain -> strong signal
    elif structure == "Neutral":
        final_trend = ema_signal
        strength = 0.6  # sirf EMA confirm kar raha hai
    else:
        final_trend = "Neutral"
        strength = 0.3  # EMA aur structure disagree -> conflicting

    # distance between EMAs (% of price) -> momentum strength ka rough proxy
    ema_gap_pct = abs(last["ema_fast"] - last["ema_slow"]) / last["close"] * 100

    return {
        "trend": final_trend,
        "strength": round(strength, 2),
        "ema_gap_pct": round(ema_gap_pct, 3),
        "detail": f"EMA:{ema_signal} | Structure:{structure}",
    }


def build_trend_matrix(pairs: list, timeframes: dict, fetch_fn, **fetch_kwargs) -> pd.DataFrame:
    """
    pairs: list of symbol names
    timeframes: dict {label: tf_code} e.g. config.CRYPTO_TIMEFRAMES
    fetch_fn: function(symbol, tf_code, limit) -> df   (already bound to exchange/mt5)
    Returns a DataFrame: rows=pairs, cols=timeframes, values="Bullish"/"Bearish"/"Neutral"
    """
    rows = []
    for pair in pairs:
        row = {"Pair": pair}
        for label, tf_code in timeframes.items():
            df = fetch_fn(pair, tf_code, **fetch_kwargs)
            result = calculate_trend(df)
            row[label] = result["trend"]
        rows.append(row)
    return pd.DataFrame(rows)
