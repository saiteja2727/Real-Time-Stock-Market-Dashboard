from sqlalchemy import Column, Integer, Numeric, Text, Boolean, Enum, ForeignKey, TIMESTAMP, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False, index=True)
    generated_at = Column(TIMESTAMP, server_default=func.now(), index=True)

    short_term = Column(Enum("Buy", "Hold", "Sell"), default="Hold")
    mid_term = Column(Enum("Buy", "Hold", "Sell"), default="Hold")
    long_term = Column(Enum("Buy", "Hold", "Sell"), default="Hold")

    overall_score = Column(Numeric(5, 2))
    fundamental_score = Column(Numeric(5, 2))
    sentiment_score = Column(Numeric(5, 2))
    momentum_score = Column(Numeric(5, 2))

    risk_level = Column(Enum("Low", "Medium", "High"), default="Medium")
    risk_factors = Column(JSON)

    entry_zone_low = Column(Numeric(12, 2))
    entry_zone_high = Column(Numeric(12, 2))
    exit_zone_low = Column(Numeric(12, 2))
    exit_zone_high = Column(Numeric(12, 2))
    stop_loss = Column(Numeric(12, 2))

    strengths = Column(JSON)
    weaknesses = Column(JSON)
    reasoning = Column(Text)
    short_term_outlook = Column(Text)
    mid_term_outlook = Column(Text)
    long_term_outlook = Column(Text)
    future_direction = Column(Enum("Up", "Down", "Sideways"), default="Sideways")
    is_latest = Column(Boolean, default=True, index=True)

    stock = relationship("Stock", back_populates="recommendations")
