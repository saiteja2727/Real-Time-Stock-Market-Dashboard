from sqlalchemy import Column, Integer, String, Text, Numeric, DateTime, Boolean, ForeignKey, Enum, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class News(Base):
    __tablename__ = "news"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(500), nullable=False)
    summary = Column(Text)
    source = Column(String(200))
    url = Column(String(1000))
    published_at = Column(DateTime, index=True)
    sentiment = Column(Enum("Positive", "Negative", "Neutral"), default="Neutral")
    sentiment_score = Column(Numeric(5, 4))
    category = Column(Enum("Market", "Stock", "Sector", "Economy", "IPO", "Results"), default="Stock")
    impact = Column(Enum("High", "Medium", "Low"), default="Medium")
    is_featured = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

    stock = relationship("Stock", back_populates="news")
