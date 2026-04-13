"""
News Service
Fetches and aggregates news for Indian stocks.
Uses RSS feeds (free) and mock data fallback.
"""
import random
from datetime import datetime, timedelta
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Curated RSS feeds for Indian markets
RSS_FEEDS = [
    "https://economictimes.indiatimes.com/markets/rss.cms",
    "https://www.moneycontrol.com/rss/latestnews.xml",
    "https://feeds.feedburner.com/ndtvprofit-latest",
]

# Mock news templates for demo
MARKET_NEWS_TEMPLATES = [
    {"title": "Sensex rallies 500 points as FIIs turn buyers; Nifty crosses 22,000", "source": "Economic Times", "category": "Market", "sentiment": "Positive"},
    {"title": "RBI keeps repo rate unchanged at 6.5%, signals cautious stance on inflation", "source": "Mint", "category": "Economy", "sentiment": "Neutral"},
    {"title": "India's GDP growth projected at 7.2% for FY25, beats global peers", "source": "Business Standard", "category": "Economy", "sentiment": "Positive"},
    {"title": "Mid-cap rally continues; small-cap index hits all-time high", "source": "Moneycontrol", "category": "Market", "sentiment": "Positive"},
    {"title": "FII outflows worth ₹12,000 Cr in September amid global risk-off sentiment", "source": "NDTV Profit", "category": "Market", "sentiment": "Negative"},
    {"title": "SEBI tightens norms for IPO pricing; new rules effective from Q1 2025", "source": "Economic Times", "category": "IPO", "sentiment": "Neutral"},
    {"title": "Crude oil spikes to $92/barrel — downstream sectors under pressure", "source": "Mint", "category": "Economy", "sentiment": "Negative"},
    {"title": "Infrastructure spend to hit record ₹11 lakh crore in Union Budget 2025", "source": "Business Standard", "category": "Economy", "sentiment": "Positive"},
    {"title": "IT sector outlook: Deal wins remain robust despite global macro uncertainty", "source": "NDTV Profit", "category": "Sector", "sentiment": "Positive"},
    {"title": "Pharma stocks rise on strong export data; USFDA approvals pick up", "source": "Economic Times", "category": "Sector", "sentiment": "Positive"},
]

STOCK_NEWS_TEMPLATES = {
    "Technology": [
        ("reports strong Q2 with 18% revenue growth, beats analyst estimates", "Positive", "Results"),
        ("bags ₹2,500 Cr deal from European financial services firm", "Positive", "Stock"),
        ("faces margin pressure as attrition rises to 23%", "Negative", "Stock"),
        ("announces ₹5,000 Cr buyback at ₹15 premium to market price", "Positive", "Stock"),
        ("cloud revenue grows 35% YoY, drives overall business mix shift", "Positive", "Stock"),
    ],
    "Financial Services": [
        ("Q2 net profit surges 28%, NPA ratio improves to 1.8%", "Positive", "Results"),
        ("announces strategic acquisition of fintech startup for ₹800 Cr", "Positive", "Stock"),
        ("RBI flags concern over retail loan growth pace", "Negative", "Stock"),
        ("credit card spends hit all-time high of ₹1.8 lakh Cr", "Positive", "Stock"),
        ("raises ₹10,000 Cr via QIP to boost capital adequacy", "Neutral", "Stock"),
    ],
    "Energy": [
        ("refinery capacity expansion on track for commissioning by Q4", "Positive", "Stock"),
        ("retail fuel margins under pressure as crude surges", "Negative", "Stock"),
        ("signs MoU for 5 GW green hydrogen project", "Positive", "Stock"),
        ("petrochemical segment margins recover to 3-year high", "Positive", "Results"),
    ],
    "Consumer Goods": [
        ("rural demand revival boosts Q2 volume growth to 9%", "Positive", "Results"),
        ("launches premium product line targeting urban millennials", "Positive", "Stock"),
        ("raw material costs ease, operating margins expand 120 bps", "Positive", "Stock"),
        ("faces competition pressure from regional brands in South India", "Negative", "Stock"),
    ],
    "Automobiles": [
        ("monthly sales jump 22% YoY; EV segment shows 4x growth", "Positive", "Stock"),
        ("export volumes hit record high of 45,000 units in September", "Positive", "Stock"),
        ("faces supply disruption due to semiconductor shortage", "Negative", "Stock"),
        ("launches long-range EV at ₹24 lakh; pre-bookings cross 10,000 on Day 1", "Positive", "Stock"),
    ],
    "Healthcare": [
        ("receives USFDA approval for generic drug — ₹800 Cr market opportunity", "Positive", "Stock"),
        ("Q2 domestic formulations grow 15%; exports remain muted", "Neutral", "Results"),
        ("API business margins recover after China supply chain normalization", "Positive", "Stock"),
        ("faces pricing pressure in US generics market", "Negative", "Stock"),
    ],
}

# Default templates for unknown sectors
DEFAULT_STOCK_TEMPLATES = [
    ("Q2 results in line with expectations; management raises FY25 guidance", "Neutral", "Results"),
    ("board approves 1:1 bonus share issue", "Positive", "Stock"),
    ("promoter stake increases by 2% via open market purchase", "Positive", "Stock"),
    ("annual report highlights strong cash flow generation", "Positive", "Stock"),
    ("global macro headwinds a short-term concern, long-term fundamentals intact", "Neutral", "Stock"),
]


def _get_stock_templates(sector: str) -> list:
    return STOCK_NEWS_TEMPLATES.get(sector, DEFAULT_STOCK_TEMPLATES)


def fetch_stock_news(symbol: str, name: str, sector: str, limit: int = 10) -> list:
    """Fetch news for a specific stock (tries RSS, falls back to mock)."""
    try:
        return _try_rss_news(name, limit) or _mock_stock_news(symbol, name, sector, limit)
    except Exception as e:
        logger.warning(f"News fetch error: {e}")
        return _mock_stock_news(symbol, name, sector, limit)


def _try_rss_news(name: str, limit: int) -> list:
    try:
        import feedparser
        results = []
        name_words = name.lower().split()[:2]
        for feed_url in RSS_FEEDS[:2]:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:30]:
                title = entry.get("title", "")
                if any(word in title.lower() for word in name_words):
                    results.append({
                        "title": title,
                        "summary": entry.get("summary", title)[:300],
                        "source": feed.feed.get("title", "Financial News"),
                        "url": entry.get("link", "#"),
                        "published_at": _parse_date(entry.get("published", "")),
                        "sentiment": "Neutral",
                        "sentiment_score": 0.5,
                        "category": "Stock",
                        "impact": "Medium",
                    })
        return results[:limit] if results else []
    except Exception:
        return []


def _parse_date(date_str: str) -> str:
    try:
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(date_str).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _mock_stock_news(symbol: str, name: str, sector: str, limit: int) -> list:
    seed = sum(ord(c) for c in symbol)
    rng = random.Random(seed)
    templates = _get_stock_templates(sector)
    results = []
    now = datetime.now()

    for i, (suffix, sentiment, category) in enumerate(templates[:limit]):
        days_ago = rng.randint(0, 14)
        pub = now - timedelta(days=days_ago, hours=rng.randint(0, 23))
        impact = "High" if sentiment != "Neutral" and i < 2 else "Medium"
        score = 0.75 if sentiment == "Positive" else (0.25 if sentiment == "Negative" else 0.5)
        results.append({
            "title": f"{name} {suffix}",
            "summary": f"In a significant development, {name} {suffix.lower()}. Analysts are watching this closely for its implications on the stock's near-term performance.",
            "source": rng.choice(["Economic Times", "Moneycontrol", "Mint", "Business Standard", "NDTV Profit"]),
            "url": f"https://economictimes.com/{symbol.replace('.NS','').lower()}-news-{i}",
            "published_at": pub.strftime("%Y-%m-%d %H:%M:%S"),
            "sentiment": sentiment,
            "sentiment_score": score + rng.uniform(-0.1, 0.1),
            "category": category,
            "impact": impact,
        })

    results.sort(key=lambda x: x["published_at"], reverse=True)
    return results


def fetch_market_news(limit: int = 15) -> list:
    """Fetch top Indian market news."""
    try:
        rss_news = _try_market_rss(limit)
        if rss_news:
            return rss_news
    except Exception:
        pass
    return _mock_market_news(limit)


def _try_market_rss(limit: int) -> list:
    try:
        import feedparser
        results = []
        for feed_url in RSS_FEEDS:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:10]:
                title = entry.get("title", "")
                sent = _quick_sentiment(title)
                results.append({
                    "title": title,
                    "summary": entry.get("summary", title)[:400],
                    "source": feed.feed.get("title", "Financial News"),
                    "url": entry.get("link", "#"),
                    "published_at": _parse_date(entry.get("published", "")),
                    "sentiment": sent["label"],
                    "sentiment_score": sent["score"],
                    "category": "Market",
                    "impact": "Medium",
                    "is_featured": False,
                })
        seen = set()
        unique = []
        for item in results:
            if item["title"] not in seen:
                seen.add(item["title"])
                unique.append(item)
        unique.sort(key=lambda x: x["published_at"], reverse=True)
        return unique[:limit]
    except Exception:
        return []


def _mock_market_news(limit: int) -> list:
    rng = random.Random(int(datetime.now().strftime("%Y%m%d")))
    templates = rng.sample(MARKET_NEWS_TEMPLATES, min(limit, len(MARKET_NEWS_TEMPLATES)))
    results = []
    now = datetime.now()
    for i, t in enumerate(templates):
        score = 0.75 if t["sentiment"] == "Positive" else (0.25 if t["sentiment"] == "Negative" else 0.5)
        pub = now - timedelta(hours=i * rng.randint(1, 6))
        results.append({
            "title": t["title"],
            "summary": t["title"] + " — Markets responded swiftly to the development.",
            "source": t["source"],
            "url": f"https://economictimes.com/market-news-{i}",
            "published_at": pub.strftime("%Y-%m-%d %H:%M:%S"),
            "sentiment": t["sentiment"],
            "sentiment_score": score,
            "category": t["category"],
            "impact": "High" if i < 3 else "Medium",
            "is_featured": i < 3,
        })
    return results


def _quick_sentiment(text: str) -> dict:
    """Fast rule-based sentiment for titles."""
    text_l = text.lower()
    pos_words = ["rise", "surges", "rally", "growth", "profit", "strong", "beats", "gain", "high", "record", "positive", "boost"]
    neg_words = ["fall", "drop", "decline", "loss", "weak", "concern", "pressure", "risk", "crash", "outflow", "negative"]
    pos = sum(1 for w in pos_words if w in text_l)
    neg = sum(1 for w in neg_words if w in text_l)
    if pos > neg:
        return {"label": "Positive", "score": min(0.5 + pos * 0.1, 0.95)}
    elif neg > pos:
        return {"label": "Negative", "score": max(0.5 - neg * 0.1, 0.05)}
    return {"label": "Neutral", "score": 0.5}


def compute_sentiment(news_items: list) -> dict:
    """Compute aggregate sentiment from news list."""
    if not news_items:
        return {"overall_sentiment": "Neutral", "sentiment_score": 0.5, "confidence": 0.3,
                "positive_count": 0, "negative_count": 0, "neutral_count": 0}

    scores = [item.get("sentiment_score", 0.5) for item in news_items]
    avg_score = sum(scores) / len(scores)

    pos = sum(1 for i in news_items if i.get("sentiment") == "Positive")
    neg = sum(1 for i in news_items if i.get("sentiment") == "Negative")
    neu = len(news_items) - pos - neg

    if avg_score >= 0.60:
        overall = "Bullish"
    elif avg_score <= 0.40:
        overall = "Bearish"
    else:
        overall = "Neutral"

    confidence = min(0.95, 0.4 + abs(avg_score - 0.5) * 2 + len(news_items) * 0.02)

    # Trending keywords
    all_text = " ".join(i.get("title", "") for i in news_items).lower()
    keywords = ["growth", "profit", "revenue", "loss", "expansion", "deal", "acquisition",
                "results", "guidance", "buyback", "dividend", "npa", "margin"]
    trending = [kw for kw in keywords if kw in all_text][:6]

    return {
        "overall_sentiment": overall,
        "sentiment_score": round(avg_score, 4),
        "confidence": round(confidence, 4),
        "news_sentiment_score": round(avg_score, 4),
        "forum_sentiment_score": None,
        "positive_count": pos,
        "negative_count": neg,
        "neutral_count": neu,
        "trending_keywords": trending,
        "summary": _sentiment_summary(overall, avg_score, pos, neg, neu),
    }


def _sentiment_summary(overall, score, pos, neg, neu) -> str:
    total = pos + neg + neu
    pct = int(pos / total * 100) if total else 50
    tone = "dominated by positive news" if pct > 60 else ("mixed" if pct > 40 else "skewed negative")
    return (f"Market sentiment is {overall.lower()} with a score of {score:.2f}. "
            f"News coverage is {tone} — {pos} positive, {neg} negative, {neu} neutral articles analyzed.")
