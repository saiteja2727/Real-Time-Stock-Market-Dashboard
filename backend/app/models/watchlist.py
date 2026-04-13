from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, UniqueConstraint, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Watchlist(Base):
    __tablename__ = "watchlist"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(100), nullable=False, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False, index=True)
    added_at = Column(TIMESTAMP, server_default=func.now())
    notes = Column(String(500))
    alert_price = Column(Numeric(12, 2))

    stock = relationship("Stock", back_populates="watchlist_items")

    __table_args__ = (
        UniqueConstraint("session_id", "stock_id", name="unique_session_stock"),
    )
