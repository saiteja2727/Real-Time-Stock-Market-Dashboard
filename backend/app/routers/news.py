from fastapi import APIRouter, HTTPException, Query
from app.services.news_service import fetch_stock_news, fetch_market_news
from app.services.data_provider import data_provider
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/news", tags=["News"])


@router.get("/market")
async def market_news(limit: int = Query(15, le=30)):
    """Get top Indian market news."""
    news = fetch_market_news(limit)
    return {"count": len(news), "news": news}


@router.get("/{symbol}")
async def stock_news(symbol: str, limit: int = Query(10, le=20)):
    """Get stock-specific news with sentiment."""
    info = data_provider.get_stock_info(symbol)
    if not info:
        raise HTTPException(status_code=404, detail="Stock not found")

    news = fetch_stock_news(
        symbol=symbol,
        name=info.get("name", symbol),
        sector=info.get("sector", ""),
        limit=limit
    )
    return {
        "symbol": symbol.upper(),
        "stock_name": info.get("name"),
        "count": len(news),
        "news": news,
    }
