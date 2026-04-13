from fastapi import APIRouter, HTTPException
from app.services.data_provider import data_provider
from app.services.news_service import fetch_stock_news, compute_sentiment
from app.services.ai_engine import generate_recommendation
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/recommendations", tags=["Recommendations"])


@router.get("/{symbol}")
async def get_recommendation(symbol: str):
    """Get AI-generated buy/hold/sell recommendation for a stock."""
    info = data_provider.get_stock_info(symbol)
    if not info:
        raise HTTPException(status_code=404, detail="Stock not found")

    financials = data_provider.get_financials(symbol)
    news = fetch_stock_news(
        symbol=symbol,
        name=info.get("name", symbol),
        sector=info.get("sector", ""),
        limit=10,
    )
    sentiment = compute_sentiment(news)

    recommendation = generate_recommendation(info, financials, sentiment)

    return {
        "symbol": symbol.upper(),
        "stock_name": info.get("name"),
        "sector": info.get("sector"),
        "market_cap_category": info.get("market_cap_category"),
        **recommendation,
    }
