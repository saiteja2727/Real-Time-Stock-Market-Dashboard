from sqlalchemy import Column, Integer, Numeric, Date, Text, Enum, ForeignKey, UniqueConstraint, TIMESTAMP, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Sentiment(Base):
    __tablename__ = "sentiment"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_date = Column(Date, nullable=False, index=True)
    overall_sentiment = Column(Enum("Bullish", "Bearish", "Neutral"), default="Neutral")
    sentiment_score = Column(Numeric(5, 4), default=0.5)
    confidence = Column(Numeric(5, 4), default=0.5)
    news_sentiment_score = Column(Numeric(5, 4))
    forum_sentiment_score = Column(Numeric(5, 4))
    positive_count = Column(Integer, default=0)
    negative_count = Column(Integer, default=0)
    neutral_count = Column(Integer, default=0)
    trending_keywords = Column(JSON)
    summary = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    stock = relationship("Stock", back_populates="sentiment")

    __table_args__ = (
        UniqueConstraint("stock_id", "analysis_date", name="unique_stock_date"),
    )
