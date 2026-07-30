"""
Master Summary Engine
Trend matrix, volatility, levels, aur news bias — sabko combine karke
har pair ke liye ek "Overall Verdict" banata hai.
"""

import pandas as pd


def trend_consensus(row: dict, timeframe_cols: list) -> dict:
    """
    Ek pair ke row (trend matrix se) mein saare timeframes ka Bullish/Bearish count karke
    overall majority verdict deta hai.
    """
    vals = [row.get(c) for c in timeframe_cols]
    bullish = vals.count("Bullish")
    bearish = vals.count("Bearish")
    neutral = vals.count("Neutral")
    total_valid = bullish + bearish + neutral

    if total_valid == 0:
        return {"verdict": "No Data", "bullish": 0, "bearish": 0, "total": 0}

    if bullish > bearish:
        verdict = "Bullish"
    elif bearish > bullish:
        verdict = "Bearish"
    else:
        verdict = "Mixed"

    return {"verdict": verdict, "bullish": bullish, "bearish": bearish, "total": total_valid}


def combine_signal(trend_verdict: str, news_bias: str = None) -> dict:
    """
    Trend consensus + news bias ko mila kar ek final "Overall Signal" aur
    confidence note deta hai. Trend ko zyada weight diya gaya hai (news sirf modifier hai).
    """
    news_bullish = news_bias and "Bullish" in news_bias
    news_bearish = news_bias and "Bearish" in news_bias

    if trend_verdict == "Bullish":
        if news_bullish:
            return {"signal": "Strong Bullish", "note": "Trend aur news dono bullish hain."}
        elif news_bearish:
            return {"signal": "Bullish (caution)", "note": "Trend bullish hai lekin news thodi bearish hai — dhyan se."}
        return {"signal": "Bullish", "note": "Trend bullish, news neutral/no data."}

    elif trend_verdict == "Bearish":
        if news_bearish:
            return {"signal": "Strong Bearish", "note": "Trend aur news dono bearish hain."}
        elif news_bullish:
            return {"signal": "Bearish (caution)", "note": "Trend bearish hai lekin news thodi bullish hai — dhyan se."}
        return {"signal": "Bearish", "note": "Trend bearish, news neutral/no data."}

    elif trend_verdict == "Mixed":
        return {"signal": "Mixed / Wait", "note": "Timeframes aapas mein disagree kar rahe hain — clear signal nahi."}

    return {"signal": "No Data", "note": "Insufficient data."}


def build_master_summary(
    trend_matrix: pd.DataFrame,
    timeframe_cols: list,
    vol_df: pd.DataFrame,
    levels_rows: list,
    news_summary: dict = None,
) -> pd.DataFrame:
    """
    Sab engines ka POORA output ek wide table mein combine karta hai:
    - Overall Signal + Note (computed verdict)
    - Trend Consensus + har timeframe ka individual trend
    - Volatility: ATR (abs), ATR %, Risk Level
    - Levels: Prev Day High/Low, Pivot, R1, S1, Weekly Open
    - News: Bias, Avg Sentiment Score, Articles Analyzed
    """
    vol_lookup = {row["Pair"]: row for row in vol_df.to_dict("records")} if not vol_df.empty else {}
    levels_lookup = {row["Pair"]: row for row in levels_rows}
    news_summary = news_summary or {}

    master_rows = []
    for _, row in trend_matrix.iterrows():
        row_dict = row.to_dict()
        pair = row_dict["Pair"]
        tc = trend_consensus(row_dict, timeframe_cols)

        news_info = news_summary.get(pair, {})
        news_bias = news_info.get("bias")

        combined = combine_signal(tc["verdict"], news_bias)

        vol_info = vol_lookup.get(pair, {})
        levels_info = levels_lookup.get(pair, {})

        record = {
            "Pair": pair,
            "Overall Signal": combined["signal"],
            "Note": combined["note"],
            "Trend Consensus": f"{tc['bullish']}/{tc['total']} Bullish" if tc["total"] else "No Data",
        }

        # Individual timeframe trends
        for tf in timeframe_cols:
            record[f"TF: {tf}"] = row_dict.get(tf, "No Data")

        # Volatility details
        record["ATR (abs)"] = vol_info.get("ATR (abs)", "N/A")
        record["ATR %"] = vol_info.get("ATR %", "N/A")
        record["Risk Level"] = vol_info.get("Risk Level", "N/A")

        # Levels details
        record["Prev Day High"] = levels_info.get("Prev Day High", "N/A")
        record["Prev Day Low"] = levels_info.get("Prev Day Low", "N/A")
        record["Pivot"] = levels_info.get("Pivot", "N/A")
        record["R1"] = levels_info.get("R1", "N/A")
        record["S1"] = levels_info.get("S1", "N/A")
        record["Weekly Open"] = levels_info.get("Weekly Open", "N/A")

        # News details
        record["News Bias"] = news_bias or "N/A"
        record["Avg Sentiment Score"] = news_info.get("avg_score", "N/A")
        record["Articles Analyzed"] = news_info.get("article_count", "N/A")

        master_rows.append(record)

    return pd.DataFrame(master_rows)
