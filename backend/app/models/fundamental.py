from sqlalchemy import Column, Integer, BigInteger, Numeric, ForeignKey, UniqueConstraint, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Fundamental(Base):
    __tablename__ = "fundamentals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False, index=True)
    fiscal_year = Column(Integer, nullable=False)

    # Income Statement
    revenue = Column(BigInteger)
    gross_profit = Column(BigInteger)
    operating_income = Column(BigInteger)
    net_income = Column(BigInteger)
    ebitda = Column(BigInteger)
    eps = Column(Numeric(10, 4))

    # Balance Sheet
    total_assets = Column(BigInteger)
    total_liabilities = Column(BigInteger)
    total_equity = Column(BigInteger)
    long_term_debt = Column(BigInteger)
    cash_and_equivalents = Column(BigInteger)

    # Ratios
    pe_ratio = Column(Numeric(10, 4))
    pb_ratio = Column(Numeric(10, 4))
    ps_ratio = Column(Numeric(10, 4))
    roe = Column(Numeric(8, 4))
    roa = Column(Numeric(8, 4))
    roce = Column(Numeric(8, 4))
    debt_to_equity = Column(Numeric(8, 4))
    current_ratio = Column(Numeric(8, 4))
    quick_ratio = Column(Numeric(8, 4))
    gross_margin = Column(Numeric(8, 4))
    operating_margin = Column(Numeric(8, 4))
    net_margin = Column(Numeric(8, 4))
    revenue_growth = Column(Numeric(8, 4))
    earnings_growth = Column(Numeric(8, 4))
    dividend_yield = Column(Numeric(8, 4))
    payout_ratio = Column(Numeric(8, 4))

    created_at = Column(TIMESTAMP, server_default=func.now())

    stock = relationship("Stock", back_populates="fundamentals")

    __table_args__ = (
        UniqueConstraint("stock_id", "fiscal_year", name="unique_stock_year"),
    )
