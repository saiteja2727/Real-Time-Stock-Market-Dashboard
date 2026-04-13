from fastapi import APIRouter, HTTPException, Query
from app.services.data_provider import data_provider
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/compare", tags=["Compare"])


@router.get("")
async def compare_stocks(symbols: str = Query(..., description="Comma-separated stock symbols e.g. RELIANCE,TCS")):
    """Compare multiple stocks side by side."""
    symbol_list = [s.strip().upper() for s in symbols.split(",") if s.strip()]
    if len(symbol_list) < 2:
        raise HTTPException(status_code=400, detail="Provide at least 2 symbols to compare")
    if len(symbol_list) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 symbols allowed for comparison")

    results = []
    for sym in symbol_list:
        info = data_provider.get_stock_info(sym)
        if info:
            results.append(info)

    if not results:
        raise HTTPException(status_code=404, detail="No valid stocks found")

    return {
        "symbols": symbol_list,
        "count": len(results),
        "comparison": results,
    }
