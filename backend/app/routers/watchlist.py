from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import Optional
from app.services.data_provider import data_provider
from app.utils.logger import get_logger
import json, os

logger = get_logger(__name__)
router = APIRouter(prefix="/api/watchlist", tags=["Watchlist"])

# Simple file-based watchlist (no auth needed for local demo)
WATCHLIST_FILE = "watchlist_store.json"


def _load() -> dict:
    if os.path.exists(WATCHLIST_FILE):
        with open(WATCHLIST_FILE) as f:
            return json.load(f)
    return {}


def _save(data: dict):
    with open(WATCHLIST_FILE, "w") as f:
        json.dump(data, f)


class WatchlistItem(BaseModel):
    session_id: str
    symbol: str
    notes: Optional[str] = None
    alert_price: Optional[float] = None


@router.get("/{session_id}")
async def get_watchlist(session_id: str):
    """Get user's watchlist with live stock data."""
    store = _load()
    items = store.get(session_id, [])
    enriched = []
    for item in items:
        info = data_provider.get_stock_info(item["symbol"])
        if info:
            enriched.append({**item, "stock": info})
    return {"session_id": session_id, "count": len(enriched), "watchlist": enriched}


@router.post("")
async def add_to_watchlist(item: WatchlistItem):
    """Add a stock to watchlist."""
    sym = item.symbol.upper()
    info = data_provider.get_stock_info(sym)
    if not info:
        raise HTTPException(status_code=404, detail=f"Stock '{sym}' not found")

    store = _load()
    if item.session_id not in store:
        store[item.session_id] = []

    existing = [x for x in store[item.session_id] if x["symbol"] != sym]
    existing.append({
        "symbol": sym,
        "notes": item.notes,
        "alert_price": item.alert_price,
    })
    store[item.session_id] = existing
    _save(store)

    return {"message": f"{sym} added to watchlist", "symbol": sym}


@router.delete("/{session_id}/{symbol}")
async def remove_from_watchlist(session_id: str, symbol: str):
    """Remove a stock from watchlist."""
    sym = symbol.upper()
    store = _load()
    if session_id not in store:
        raise HTTPException(status_code=404, detail="Watchlist not found")

    store[session_id] = [x for x in store[session_id] if x["symbol"] != sym]
    _save(store)
    return {"message": f"{sym} removed from watchlist"}
