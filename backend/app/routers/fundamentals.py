from fastapi import APIRouter, HTTPException
from app.services.data_provider import data_provider
from app.services.ai_engine import analyze_fundamentals
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/fundamentals", tags=["Fundamentals"])


@router.get("/{symbol}")
async def get_fundamentals(symbol: str):
    """Get multi-year financial statements."""
    data = data_provider.get_financials(symbol)
    if not data:
        raise HTTPException(status_code=404, detail="No financial data found")
    return {
        "symbol": symbol.upper(),
        "years": len(data),
        "financials": data,
    }


@router.get("/{symbol}/ratios")
async def get_ratios(symbol: str):
    """Get current key financial ratios with analysis."""
    info = data_provider.get_stock_info(symbol)
    if not info:
        raise HTTPException(status_code=404, detail="Stock not found")

    financials = data_provider.get_financials(symbol)
    analysis = analyze_fundamentals(info, financials)

    return {
        "symbol": symbol.upper(),
        "ratios": {
            "pe_ratio": info.get("pe_ratio"),
            "eps": info.get("eps"),
            "roe": info.get("roe"),
            "roa": info.get("roa"),
            "debt_to_equity": info.get("debt_to_equity"),
            "current_ratio": info.get("current_ratio"),
            "gross_margin": info.get("gross_margin"),
            "operating_margin": info.get("operating_margin"),
            "net_margin": info.get("net_margin"),
            "dividend_yield": info.get("dividend_yield"),
        },
        "analysis": analysis,
    }
