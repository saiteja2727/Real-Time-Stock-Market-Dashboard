from fastapi import APIRouter, HTTPException, Query
from app.services.data_provider import data_provider
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/stocks", tags=["Stocks"])


@router.get("/search")
async def search_stocks(q: str = Query(..., min_length=1, description="Stock name or symbol")):
    """Search Indian stocks by name or symbol."""
    results = data_provider.search_stocks(q)
    if not results:
        raise HTTPException(status_code=404, detail=f"No stocks found for '{q}'")
    return {"query": q, "count": len(results), "results": results}


@router.get("/top-gainers")
async def top_gainers(limit: int = Query(10, le=20)):
    """Get today's top gaining stocks."""
    return {"type": "gainers", "data": data_provider.get_top_movers("gainers", limit)}


@router.get("/top-losers")
async def top_losers(limit: int = Query(10, le=20)):
    """Get today's top losing stocks."""
    return {"type": "losers", "data": data_provider.get_top_movers("losers", limit)}


@router.get("/{symbol}")
async def get_stock(symbol: str):
    """Get complete stock overview by symbol (e.g. RELIANCE, TCS, INFY)."""
    info = data_provider.get_stock_info(symbol)
    if not info:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' not found")
    return info


@router.get("/{symbol}/history")
async def get_history(symbol: str, period: str = Query("1y", regex="^(1mo|3mo|6mo|1y|2y|5y)$")):
    """Get historical price data."""
    data = data_provider.get_historical_prices(symbol, period)
    if not data:
        raise HTTPException(status_code=404, detail="No historical data found")
    return {
        "symbol": symbol.upper(),
        "period": period,
        "count": len(data),
        "data": data,
    }
