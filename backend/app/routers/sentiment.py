from fastapi import APIRouter, HTTPException
from app.services.news_service import fetch_stock_news, compute_sentiment
from app.services.data_provider import data_provider
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/sentiment", tags=["Sentiment"])


@router.get("/{symbol}")
async def get_sentiment(symbol: str):
    """Get aggregated sentiment analysis for a stock."""
    info = data_provider.get_stock_info(symbol)
    if not info:
        raise HTTPException(status_code=404, detail="Stock not found")

    news = fetch_stock_news(
        symbol=symbol,
        name=info.get("name", symbol),
        sector=info.get("sector", ""),
        limit=15,
    )

    sentiment = compute_sentiment(news)

    return {
        "symbol": symbol.upper(),
        "stock_name": info.get("name"),
        **sentiment,
    }
