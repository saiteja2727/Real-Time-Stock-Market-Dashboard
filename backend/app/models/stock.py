from sqlalchemy import Column, Integer, String, BigInteger, Numeric, Boolean, Enum, Text, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class ExchangeType(str, enum.Enum):
    NSE = "NSE"
    BSE = "BSE"
    BOTH = "BOTH"


class MarketCapCategory(str, enum.Enum):
    SMALL = "Small-Cap"
    MID = "Mid-Cap"
    LARGE = "Large-Cap"


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, unique=True, index=True)
    name = Column(String(200), nullable=False)
    exchange = Column(Enum("NSE", "BSE", "BOTH"), default="NSE")
    sector = Column(String(100))
    industry = Column(String(150))
    market_cap_category = Column(Enum("Small-Cap", "Mid-Cap", "Large-Cap"), default="Mid-Cap")
    market_cap = Column(BigInteger)
    current_price = Column(Numeric(12, 2))
    previous_close = Column(Numeric(12, 2))
    change_percent = Column(Numeric(6, 2))
    week_52_high = Column(Numeric(12, 2))
    week_52_low = Column(Numeric(12, 2))
    volume = Column(BigInteger)
    avg_volume = Column(BigInteger)
    beta = Column(Numeric(6, 4))
    description = Column(Text)
    website = Column(String(300))
    logo_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    last_updated = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    fundamentals = relationship("Fundamental", back_populates="stock", cascade="all, delete-orphan")
    news = relationship("News", back_populates="stock")
    sentiment = relationship("Sentiment", back_populates="stock", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="stock", cascade="all, delete-orphan")
    watchlist_items = relationship("Watchlist", back_populates="stock", cascade="all, delete-orphan")
