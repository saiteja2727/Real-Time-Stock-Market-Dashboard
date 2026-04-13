"""
ShareSense — Indian Stock Intelligence Platform
FastAPI Backend Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.config import get_settings
from app.utils.logger import get_logger
from app.routers.stocks import router as stocks_router
from app.routers.fundamentals import router as fundamentals_router
from app.routers.news import router as news_router
from app.routers.sentiment import router as sentiment_router
from app.routers.recommendations import router as recommendations_router
from app.routers.compare import router as compare_router
from app.routers.watchlist import router as watchlist_router

logger = get_logger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 ShareSense API starting up...")
    try:
        from app.database import create_tables
        create_tables()
    except Exception as e:
        logger.warning(f"DB setup skipped: {e}")
    logger.info(f"✅ ShareSense API ready at http://localhost:{8000}")
    yield
    logger.info("👋 ShareSense API shutting down")


app = FastAPI(
    title="ShareSense API",
    description="🇮🇳 Indian Stock Intelligence Platform — Fundamentals, News, Sentiment, AI Recommendations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ─── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ─────────────────────────────────────────────────────────────────
app.include_router(stocks_router)
app.include_router(fundamentals_router)
app.include_router(news_router)
app.include_router(sentiment_router)
app.include_router(recommendations_router)
app.include_router(compare_router)
app.include_router(watchlist_router)


# ─── Root ────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    return {
        "service": "ShareSense API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "market": "NSE/BSE — Indian Markets",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "service": "ShareSense"}


# ─── Global error handler ─────────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )
