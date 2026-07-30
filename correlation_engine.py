"""
Part 6: Correlation Matrix
Kaunse pairs aapas mein correlated hain — daily closing prices ke basis par.
"""

import pandas as pd


def build_correlation_matrix(price_series_dict: dict) -> pd.DataFrame:
    """
    price_series_dict: { "BTC/USDT": pd.Series(close prices indexed by time), ... }
    Returns correlation matrix (pandas DataFrame), values -1 to 1.
    """
    if not price_series_dict:
        return pd.DataFrame()

    combined = pd.DataFrame(price_series_dict)
    combined = combined.dropna(how="all")
    if combined.shape[0] < 5 or combined.shape[1] < 2:
        return pd.DataFrame()

    return combined.corr().round(2)
