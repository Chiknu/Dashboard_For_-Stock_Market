"""
Part 9: Sentiment Score
Fear & Greed Index (crypto) — free public API, no key chahiye.
"""

import requests


def get_fear_greed_index() -> dict:
    """
    alternative.me ka free Fear & Greed Index API.
    Returns {"value": int, "classification": str} ya None agar fail ho.
    """
    try:
        resp = requests.get("https://api.alternative.me/fng/?limit=1", timeout=10)
        resp.raise_for_status()
        data = resp.json()["data"][0]
        return {
            "value": int(data["value"]),
            "classification": data["value_classification"],
        }
    except Exception as e:
        print(f"[ERROR] fear/greed fetch failed: {e}")
        return None
