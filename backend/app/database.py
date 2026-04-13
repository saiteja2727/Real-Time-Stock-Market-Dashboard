from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import StaticPool
from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Try MySQL; fall back to SQLite for demo without MySQL
try:
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
        echo=settings.debug,
    )
    # Test connection
    with engine.connect() as conn:
        logger.info("✅ MySQL connection established")
except Exception as e:
    logger.warning(f"⚠️  MySQL unavailable ({e}), falling back to SQLite")
    engine = create_engine(
        "sqlite:///./sharesense_demo.db",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=settings.debug,
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency for FastAPI route handlers."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all tables (used on startup when DB is fresh)."""
    from app.models import stock, fundamental, news, sentiment, recommendation, watchlist  # noqa: F401
    Base.metadata.create_all(bind=engine)
    logger.info("📦 Database tables ensured")
