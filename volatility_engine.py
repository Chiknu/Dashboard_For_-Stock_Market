"""
Part 3: Volatility & Risk Meter
ATR (Average True Range) se batata hai pair kitna volatile hai abhi.
"""

import pandas as pd


def calculate_atr(df: pd.DataFrame, period: int = 14) -> float:
    """Standard ATR calculation. Returns latest ATR value (price units mein)."""
    if df.empty or len(df) < period + 1:
        return None

    df = df.copy()
    df["prev_close"] = df["close"].shift(1)
    df["tr"] = df[["high", "prev_close"]].max(axis=1) - df[["low", "prev_close"]].min(axis=1)
    # simpler/robust TR calc:
    df["tr"] = df.apply(
        lambda r: max(
            r["high"] - r["low"],
            abs(r["high"] - r["prev_close"]) if pd.notna(r["prev_close"]) else 0,
            abs(r["low"] - r["prev_close"]) if pd.notna(r["prev_close"]) else 0,
        ),
        axis=1,
    )
    atr_series = df["tr"].rolling(window=period).mean()
    return atr_series.iloc[-1] if not atr_series.empty else None


def volatility_label(atr: float, last_price: float) -> dict:
    """
    ATR ko price ke % mein convert karke Low/Medium/High risk label deta hai.
    Thresholds rough/general hain — crypto naturally forex se zyada volatile hota hai.
    """
    if atr is None or last_price in (None, 0):
        return {"label": "No Data", "atr_pct": None}

    atr_pct = (atr / last_price) * 100

    if atr_pct < 0.3:
        label = "Low"
    elif atr_pct < 1.0:
        label = "Medium"
    else:
        label = "High"

    return {"label": label, "atr_pct": round(atr_pct, 3)}
