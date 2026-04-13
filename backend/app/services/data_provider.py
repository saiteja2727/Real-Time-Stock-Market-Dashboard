"""
Data Provider Service
Abstracted data source layer — supports yfinance (real) and mock data (demo).
Replace the provider class to switch data sources.
"""
import random
from datetime import datetime, timedelta
from typing import Optional
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ─── Constants ────────────────────────────────────────────────────────────────
SECTOR_PE = {
    "Technology": 28,
    "Financial Services": 18,
    "Energy": 14,
    "Consumer Goods": 40,
    "Healthcare": 32,
    "Automobiles": 22,
    "Infrastructure": 20,
    "Materials": 16,
    "Consumer Cyclical": 35,
    "Conglomerate": 25,
}

POPULAR_STOCKS = {
    "RELIANCE.NS": {"name": "Reliance Industries Ltd", "sector": "Energy", "industry": "Oil & Gas Integrated", "cap": "Large-Cap"},
    "TCS.NS": {"name": "Tata Consultancy Services", "sector": "Technology", "industry": "IT Services", "cap": "Large-Cap"},
    "INFY.NS": {"name": "Infosys Ltd", "sector": "Technology", "industry": "IT Services", "cap": "Large-Cap"},
    "HDFCBANK.NS": {"name": "HDFC Bank Ltd", "sector": "Financial Services", "industry": "Banks - Private", "cap": "Large-Cap"},
    "ICICIBANK.NS": {"name": "ICICI Bank Ltd", "sector": "Financial Services", "industry": "Banks - Private", "cap": "Large-Cap"},
    "HINDUNILVR.NS": {"name": "Hindustan Unilever Ltd", "sector": "Consumer Goods", "industry": "FMCG", "cap": "Large-Cap"},
    "WIPRO.NS": {"name": "Wipro Ltd", "sector": "Technology", "industry": "IT Services", "cap": "Large-Cap"},
    "BAJFINANCE.NS": {"name": "Bajaj Finance Ltd", "sector": "Financial Services", "industry": "NBFC", "cap": "Large-Cap"},
    "MARUTI.NS": {"name": "Maruti Suzuki India Ltd", "sector": "Automobiles", "industry": "Auto - Passenger Vehicle", "cap": "Large-Cap"},
    "SBIN.NS": {"name": "State Bank of India", "sector": "Financial Services", "industry": "Banks - Public", "cap": "Large-Cap"},
    "ADANIENT.NS": {"name": "Adani Enterprises Ltd", "sector": "Conglomerate", "industry": "Diversified", "cap": "Large-Cap"},
    "SUNPHARMA.NS": {"name": "Sun Pharmaceutical Industries", "sector": "Healthcare", "industry": "Pharmaceuticals", "cap": "Large-Cap"},
    "TATAMOTORS.NS": {"name": "Tata Motors Ltd", "sector": "Automobiles", "industry": "Auto - Commercial Vehicles", "cap": "Large-Cap"},
    "KOTAKBANK.NS": {"name": "Kotak Mahindra Bank Ltd", "sector": "Financial Services", "industry": "Banks - Private", "cap": "Large-Cap"},
    "AXISBANK.NS": {"name": "Axis Bank Ltd", "sector": "Financial Services", "industry": "Banks - Private", "cap": "Large-Cap"},
    "ITC.NS": {"name": "ITC Ltd", "sector": "Consumer Goods", "industry": "Tobacco & FMCG", "cap": "Large-Cap"},
    "LT.NS": {"name": "Larsen & Toubro Ltd", "sector": "Infrastructure", "industry": "Engineering", "cap": "Large-Cap"},
    "ASIANPAINT.NS": {"name": "Asian Paints Ltd", "sector": "Consumer Goods", "industry": "Paints", "cap": "Large-Cap"},
    "HCLTECH.NS": {"name": "HCL Technologies Ltd", "sector": "Technology", "industry": "IT Services", "cap": "Large-Cap"},
    "TECHM.NS": {"name": "Tech Mahindra Ltd", "sector": "Technology", "industry": "IT Services", "cap": "Large-Cap"},
    "BAJAJFINSV.NS": {"name": "Bajaj Finserv Ltd", "sector": "Financial Services", "industry": "Insurance & NBFC", "cap": "Large-Cap"},
    "TITAN.NS": {"name": "Titan Company Ltd", "sector": "Consumer Cyclical", "industry": "Jewellery & Watches", "cap": "Large-Cap"},
    "DMART.NS": {"name": "Avenue Supermarts Ltd", "sector": "Consumer Cyclical", "industry": "Retail - Grocery", "cap": "Large-Cap"},
    "NESTLEIND.NS": {"name": "Nestle India Ltd", "sector": "Consumer Goods", "industry": "Food & Beverages", "cap": "Large-Cap"},
    "ULTRACEMCO.NS": {"name": "UltraTech Cement Ltd", "sector": "Materials", "industry": "Cement", "cap": "Large-Cap"},
    "MPHASIS.NS": {"name": "Mphasis Ltd", "sector": "Technology", "industry": "IT Services", "cap": "Mid-Cap"},
    "PERSISTENT.NS": {"name": "Persistent Systems Ltd", "sector": "Technology", "industry": "IT Services", "cap": "Mid-Cap"},
    "TRENT.NS": {"name": "Trent Ltd", "sector": "Consumer Cyclical", "industry": "Retail - Apparel", "cap": "Mid-Cap"},
    "PAGEIND.NS": {"name": "Page Industries Ltd", "sector": "Consumer Goods", "industry": "Apparel", "cap": "Mid-Cap"},
    "HAPPSTMNDS.NS": {"name": "Happiest Minds Technologies", "sector": "Technology", "industry": "IT Services", "cap": "Small-Cap"},
    "LATENTVIEW.NS": {"name": "LatentView Analytics Ltd", "sector": "Technology", "industry": "Data Analytics", "cap": "Small-Cap"},
}

# Base prices (approximate INR)
BASE_PRICES = {
    "RELIANCE.NS": 2850, "TCS.NS": 3800, "INFY.NS": 1480, "HDFCBANK.NS": 1650,
    "ICICIBANK.NS": 1120, "HINDUNILVR.NS": 2350, "WIPRO.NS": 470, "BAJFINANCE.NS": 6800,
    "MARUTI.NS": 10500, "SBIN.NS": 780, "ADANIENT.NS": 2400, "SUNPHARMA.NS": 1680,
    "TATAMOTORS.NS": 920, "KOTAKBANK.NS": 1790, "AXISBANK.NS": 1100, "ITC.NS": 460,
    "LT.NS": 3650, "ASIANPAINT.NS": 2750, "HCLTECH.NS": 1560, "TECHM.NS": 1280,
    "BAJAJFINSV.NS": 1640, "TITAN.NS": 3400, "DMART.NS": 4800, "NESTLEIND.NS": 2400,
    "ULTRACEMCO.NS": 10200, "MPHASIS.NS": 2600, "PERSISTENT.NS": 4900, "TRENT.NS": 5400,
    "PAGEIND.NS": 44000, "HAPPSTMNDS.NS": 720, "LATENTVIEW.NS": 350,
}


class DataProvider:
    """
    Abstracted data provider.
    Uses yfinance when available; falls back to intelligent mock data.
    """

    def __init__(self):
        self._yf_available = self._check_yfinance()

    def _check_yfinance(self) -> bool:
        try:
            import yfinance  # noqa: F401
            return True
        except ImportError:
            logger.warning("yfinance not installed — using mock data")
            return False

    def _get_base_price(self, symbol: str) -> float:
        return BASE_PRICES.get(symbol.upper(), random.uniform(100, 5000))

    def get_stock_info(self, symbol: str) -> Optional[dict]:
        """Return stock overview data."""
        symbol = symbol.upper()
        if not symbol.endswith(".NS") and not symbol.endswith(".BO"):
            symbol = symbol + ".NS"

        if self._yf_available:
            try:
                return self._yf_stock_info(symbol)
            except Exception as e:
                logger.warning(f"yfinance error for {symbol}: {e} — using mock")

        return self._mock_stock_info(symbol)

    def _yf_stock_info(self, symbol: str) -> Optional[dict]:
        import yfinance as yf
        ticker = yf.Ticker(symbol)
        info = ticker.info
        if not info or "regularMarketPrice" not in info:
            return self._mock_stock_info(symbol)

        price = info.get("regularMarketPrice") or info.get("currentPrice") or 0
        prev_close = info.get("previousClose") or price
        change_pct = ((price - prev_close) / prev_close * 100) if prev_close else 0
        mc = info.get("marketCap", 0) or 0
        cap_cat = "Large-Cap" if mc > 2e12 else ("Mid-Cap" if mc > 2.5e11 else "Small-Cap")

        return {
            "symbol": symbol,
            "name": info.get("longName") or info.get("shortName") or symbol,
            "exchange": "NSE" if symbol.endswith(".NS") else "BSE",
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "market_cap_category": cap_cat,
            "market_cap": mc,
            "current_price": round(float(price), 2),
            "previous_close": round(float(prev_close), 2),
            "change_percent": round(change_pct, 2),
            "week_52_high": info.get("fiftyTwoWeekHigh"),
            "week_52_low": info.get("fiftyTwoWeekLow"),
            "volume": info.get("regularMarketVolume") or info.get("volume"),
            "avg_volume": info.get("averageVolume"),
            "beta": info.get("beta"),
            "description": info.get("longBusinessSummary", ""),
            "website": info.get("website", ""),
            "pe_ratio": info.get("trailingPE"),
            "eps": info.get("trailingEps"),
            "roe": info.get("returnOnEquity"),
            "roa": info.get("returnOnAssets"),
            "debt_to_equity": info.get("debtToEquity"),
            "current_ratio": info.get("currentRatio"),
            "gross_margin": info.get("grossMargins"),
            "operating_margin": info.get("operatingMargins"),
            "net_margin": info.get("profitMargins"),
            "dividend_yield": info.get("dividendYield"),
        }

    def _mock_stock_info(self, symbol: str) -> dict:
        meta = POPULAR_STOCKS.get(symbol, {
            "name": symbol.replace(".NS", "").replace(".BO", "") + " Ltd",
            "sector": "Technology",
            "industry": "Mixed",
            "cap": "Mid-Cap",
        })
        seed = sum(ord(c) for c in symbol)
        rng = random.Random(seed)

        base = self._get_base_price(symbol) or rng.uniform(200, 5000)
        change_pct = rng.uniform(-3.5, 4.0)
        prev_close = base / (1 + change_pct / 100)
        high_52 = base * rng.uniform(1.05, 1.45)
        low_52 = base * rng.uniform(0.55, 0.92)

        sector = meta.get("sector", "Technology")
        avg_pe = SECTOR_PE.get(sector, 22)
        pe = rng.uniform(avg_pe * 0.6, avg_pe * 1.6)

        cap_map = {"Large-Cap": rng.randint(50_000, 2_000_000) * 1_00_00_000,
                   "Mid-Cap": rng.randint(5_000, 50_000) * 1_00_00_000,
                   "Small-Cap": rng.randint(500, 5_000) * 1_00_00_000}
        mc = cap_map.get(meta.get("cap", "Mid-Cap"), 10_000 * 1_00_00_000)

        return {
            "symbol": symbol,
            "name": meta["name"],
            "exchange": "NSE" if symbol.endswith(".NS") else "BSE",
            "sector": sector,
            "industry": meta.get("industry", "Mixed"),
            "market_cap_category": meta.get("cap", "Mid-Cap"),
            "market_cap": mc,
            "current_price": round(base, 2),
            "previous_close": round(prev_close, 2),
            "change_percent": round(change_pct, 2),
            "week_52_high": round(high_52, 2),
            "week_52_low": round(low_52, 2),
            "volume": rng.randint(500_000, 10_000_000),
            "avg_volume": rng.randint(800_000, 8_000_000),
            "beta": round(rng.uniform(0.5, 1.8), 2),
            "description": f"{meta['name']} is a leading Indian company in the {sector} sector, listed on NSE/BSE.",
            "website": f"https://www.{symbol.replace('.NS','').replace('.BO','').lower()}.com",
            "pe_ratio": round(pe, 2),
            "eps": round(base / pe, 2),
            "roe": round(rng.uniform(0.08, 0.32), 4),
            "roa": round(rng.uniform(0.03, 0.18), 4),
            "debt_to_equity": round(rng.uniform(0.1, 2.5), 2),
            "current_ratio": round(rng.uniform(0.8, 3.0), 2),
            "gross_margin": round(rng.uniform(0.15, 0.60), 4),
            "operating_margin": round(rng.uniform(0.08, 0.35), 4),
            "net_margin": round(rng.uniform(0.04, 0.25), 4),
            "dividend_yield": round(rng.uniform(0, 0.04), 4),
        }

    def get_historical_prices(self, symbol: str, period: str = "1y") -> list:
        """Return list of {date, open, high, low, close, volume}."""
        symbol = symbol.upper()
        if not symbol.endswith(".NS") and not symbol.endswith(".BO"):
            symbol += ".NS"

        if self._yf_available:
            try:
                return self._yf_history(symbol, period)
            except Exception as e:
                logger.warning(f"yfinance history error: {e}")

        return self._mock_history(symbol, period)

    def _yf_history(self, symbol: str, period: str) -> list:
        import yfinance as yf
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period)
        if df.empty:
            return self._mock_history(symbol, period)
        result = []
        for date, row in df.iterrows():
            result.append({
                "date": date.strftime("%Y-%m-%d"),
                "open": round(float(row["Open"]), 2),
                "high": round(float(row["High"]), 2),
                "low": round(float(row["Low"]), 2),
                "close": round(float(row["Close"]), 2),
                "volume": int(row["Volume"]),
            })
        return result

    def _mock_history(self, symbol: str, period: str) -> list:
        period_days = {"1mo": 30, "3mo": 90, "6mo": 180, "1y": 365, "2y": 730, "5y": 1825}
        days = period_days.get(period, 365)
        base = self._get_base_price(symbol)
        result = []
        price = base * random.uniform(0.7, 0.95)
        end_date = datetime.now()
        for i in range(days - 1, -1, -1):
            date = end_date - timedelta(days=i)
            if date.weekday() >= 5:
                continue
            change = random.gauss(0.0005, 0.018)
            price = max(price * (1 + change), 1)
            daily_range = price * random.uniform(0.008, 0.025)
            result.append({
                "date": date.strftime("%Y-%m-%d"),
                "open": round(price, 2),
                "high": round(price + daily_range, 2),
                "low": round(price - daily_range, 2),
                "close": round(price * (1 + random.gauss(0, 0.005)), 2),
                "volume": random.randint(500_000, 8_000_000),
            })
        return result

    def get_financials(self, symbol: str) -> list:
        """Return multi-year financial data."""
        symbol = symbol.upper()
        if not symbol.endswith(".NS") and not symbol.endswith(".BO"):
            symbol += ".NS"

        if self._yf_available:
            try:
                return self._yf_financials(symbol)
            except Exception as e:
                logger.warning(f"yfinance financials error: {e}")

        return self._mock_financials(symbol)

    def _yf_financials(self, symbol: str) -> list:
        import yfinance as yf
        ticker = yf.Ticker(symbol)
        income = ticker.financials
        balance = ticker.balance_sheet
        if income is None or income.empty:
            return self._mock_financials(symbol)

        result = []
        for col in income.columns[:5]:
            year = col.year if hasattr(col, 'year') else int(str(col)[:4])
            rev = self._safe_val(income, "Total Revenue", col)
            gp = self._safe_val(income, "Gross Profit", col)
            ni = self._safe_val(income, "Net Income", col)
            ta = self._safe_val(balance, "Total Assets", col) if balance is not None and not balance.empty else None
            tl = self._safe_val(balance, "Total Liabilities Net Minority Interest", col) if balance is not None and not balance.empty else None
            te = self._safe_val(balance, "Stockholders Equity", col) if balance is not None and not balance.empty else None
            ltd = self._safe_val(balance, "Long Term Debt", col) if balance is not None and not balance.empty else None

            result.append({
                "fiscal_year": year,
                "revenue": rev,
                "gross_profit": gp,
                "net_income": ni,
                "total_assets": ta,
                "total_liabilities": tl,
                "total_equity": te,
                "long_term_debt": ltd,
                "revenue_growth": None,
                "earnings_growth": None,
            })
        # Calculate growth
        for i in range(1, len(result)):
            prev_rev = result[i]["revenue"]
            curr_rev = result[i-1]["revenue"]
            if prev_rev and curr_rev:
                result[i-1]["revenue_growth"] = round((curr_rev - prev_rev) / abs(prev_rev) * 100, 2)
        return result

    def _safe_val(self, df, key, col):
        try:
            if key in df.index and col in df.columns:
                v = df.loc[key, col]
                if v is not None and str(v) != "nan":
                    return int(v)
        except Exception:
            pass
        return None

    def _mock_financials(self, symbol: str) -> list:
        seed = sum(ord(c) for c in symbol)
        rng = random.Random(seed)
        base_rev = rng.randint(10_000, 5_00_000) * 1_00_00_000
        result = []
        rev = base_rev
        ni = base_rev * rng.uniform(0.06, 0.22)

        for year in range(2023, 2018, -1):
            growth = rng.uniform(-0.03, 0.22)
            prev_rev = rev / (1 + growth)
            result.append({
                "fiscal_year": year,
                "revenue": int(rev),
                "gross_profit": int(rev * rng.uniform(0.25, 0.55)),
                "operating_income": int(rev * rng.uniform(0.10, 0.28)),
                "net_income": int(ni),
                "ebitda": int(rev * rng.uniform(0.15, 0.35)),
                "total_assets": int(rev * rng.uniform(1.2, 3.5)),
                "total_liabilities": int(rev * rng.uniform(0.5, 1.8)),
                "total_equity": int(rev * rng.uniform(0.6, 1.8)),
                "long_term_debt": int(rev * rng.uniform(0.1, 0.8)),
                "cash_and_equivalents": int(rev * rng.uniform(0.05, 0.3)),
                "revenue_growth": round(growth * 100, 2),
                "earnings_growth": round(rng.uniform(-5, 30), 2),
                "eps": round(ni / rng.randint(50_000_000, 500_000_000), 2),
            })
            rev = prev_rev
            ni = ni / (1 + rng.uniform(-0.05, 0.25))

        return result

    def search_stocks(self, query: str) -> list:
        """Search stocks by name or symbol."""
        query_lower = query.lower()
        results = []
        for sym, meta in POPULAR_STOCKS.items():
            if query_lower in sym.lower() or query_lower in meta["name"].lower():
                results.append({
                    "symbol": sym,
                    "name": meta["name"],
                    "sector": meta["sector"],
                    "market_cap_category": meta["cap"],
                    "exchange": "NSE",
                })
        return results[:15]

    def get_top_movers(self, mover_type: str = "gainers", limit: int = 10) -> list:
        """Return top gainers or losers."""
        seed = int(datetime.now().strftime("%Y%m%d"))
        rng = random.Random(seed)
        stocks = list(POPULAR_STOCKS.keys())
        rng.shuffle(stocks)

        results = []
        for sym in stocks[:limit * 2]:
            meta = POPULAR_STOCKS[sym]
            base = self._get_base_price(sym)
            if mover_type == "gainers":
                chg = rng.uniform(1.5, 6.5)
            else:
                chg = rng.uniform(-6.5, -1.5)
            price = base * (1 + chg / 100)
            results.append({
                "symbol": sym,
                "name": meta["name"],
                "sector": meta["sector"],
                "market_cap_category": meta["cap"],
                "current_price": round(price, 2),
                "change_percent": round(chg, 2),
            })

        results.sort(key=lambda x: x["change_percent"], reverse=(mover_type == "gainers"))
        return results[:limit]


# Singleton
data_provider = DataProvider()
