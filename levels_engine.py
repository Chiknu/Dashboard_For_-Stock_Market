"""
Part 4: Support/Resistance & Key Levels
Previous day high/low, classic pivot points (P, R1, S1), weekly open.
"""

import pandas as pd


def calculate_pivot_levels(daily_df: pd.DataFrame) -> dict:
    """
    daily_df: D1 OHLCV dataframe (kam se kam 2 candles chahiye).
    Returns previous day's high/low/close based classic pivot levels.
    """
    if daily_df.empty or len(daily_df) < 2:
        return {}

    prev = daily_df.iloc[-2]  # aaj wala candle abhi complete nahi, isliye pichla din lo
    high, low, close = prev["high"], prev["low"], prev["close"]

    pivot = (high + low + close) / 3
    r1 = (2 * pivot) - low
    s1 = (2 * pivot) - high
    r2 = pivot + (high - low)
    s2 = pivot - (high - low)

    return {
        "prev_day_high": round(high, 5),
        "prev_day_low": round(low, 5),
        "pivot": round(pivot, 5),
        "r1": round(r1, 5),
        "s1": round(s1, 5),
        "r2": round(r2, 5),
        "s2": round(s2, 5),
    }


def calculate_weekly_open(daily_df: pd.DataFrame) -> float:
    """Daily candles ko weekly mein resample karke current week ka open nikalta hai."""
    if daily_df.empty or len(daily_df) < 5:
        return None
    df = daily_df.copy().set_index("time")
    weekly = df.resample("W-MON", label="left", closed="left").agg({"open": "first"})
    if weekly.empty:
        return None
    return round(weekly["open"].iloc[-1], 5)
