"""
Part 2: News Impact Predictor
News fetch (NewsAPI) + sentiment analysis (VADER, free/no-key) se batata hai
kis pair pe kaunsi news ka kya impact ho sakta hai (bullish/bearish bias).

NOTE: Ye ek PROBABILISTIC bias hai, guaranteed price direction nahi.
"""

import requests
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()


def fetch_news(keyword: str, api_key: str, page_size: int = 5) -> list:
    """
    NewsAPI se recent headlines fetch karta hai given keyword ke liye.
    Returns list of {"title": str, "description": str, "url": str, "published_at": str, "source": str}
    """
    if not api_key or api_key.startswith("YAHA_"):
        return []

    try:
        resp = requests.get(
            "https://newsapi.org/v2/everything",
            params={
                "q": keyword,
                "sortBy": "publishedAt",
                "language": "en",
                "pageSize": page_size,
                "apiKey": api_key,
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        articles = data.get("articles", [])
        return [
            {
                "title": a.get("title") or "",
                "description": a.get("description") or "",
                "url": a.get("url"),
                "published_at": a.get("publishedAt"),
                "source": (a.get("source") or {}).get("name", ""),
            }
            for a in articles
        ]
    except Exception as e:
        print(f"[ERROR] news fetch failed for '{keyword}': {e}")
        return []


def analyze_sentiment(text: str) -> dict:
    """
    VADER sentiment score. Returns {"compound": float, "label": "Positive"/"Negative"/"Neutral"}
    compound: -1 (most negative) to +1 (most positive)
    """
    if not text:
        return {"compound": 0.0, "label": "Neutral"}

    scores = _analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.15:
        label = "Positive"
    elif compound <= -0.15:
        label = "Negative"
    else:
        label = "Neutral"

    return {"compound": round(compound, 3), "label": label}


def bias_from_sentiment(avg_compound: float) -> str:
    """Average sentiment score ko ek trading bias mein convert karta hai."""
    if avg_compound >= 0.15:
        return "Bullish Bias"
    elif avg_compound <= -0.15:
        return "Bearish Bias"
    return "Neutral / No Clear Bias"


def build_news_impact_table(pair_keywords: dict, api_key: str, articles_per_pair: int = 5) -> list:
    """
    pair_keywords: {"BTC/USDT": "bitcoin", ...}
    Returns list of rows: [{"Pair": ..., "Headline": ..., "Sentiment": ..., "Score": ..., "Source": ..., "Published": ...}]
    Plus a separate summary dict: {pair: {"avg_score": float, "bias": str, "article_count": int}}
    """
    rows = []
    summary = {}

    for pair, keyword in pair_keywords.items():
        articles = fetch_news(keyword, api_key, page_size=articles_per_pair)
        scores = []

        for a in articles:
            text = f"{a['title']}. {a['description']}"
            sentiment = analyze_sentiment(text)
            scores.append(sentiment["compound"])
            rows.append({
                "Pair": pair,
                "Headline": a["title"],
                "Sentiment": sentiment["label"],
                "Score": sentiment["compound"],
                "Source": a["source"],
                "Published": a["published_at"],
            })

        if scores:
            avg = sum(scores) / len(scores)
            summary[pair] = {
                "avg_score": round(avg, 3),
                "bias": bias_from_sentiment(avg),
                "article_count": len(scores),
            }
        else:
            summary[pair] = {"avg_score": None, "bias": "No Data", "article_count": 0}

    return rows, summary
