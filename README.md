<<<<<<< HEAD
# PYTHON--PYTHON
fullstack-python project
=======
# ShareSense — Indian Stock Intelligence Platform

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org)

> 🇮🇳 A production-ready Indian stock intelligence platform with AI recommendations, fundamental analysis, sentiment scoring, and news aggregation.

---

## 📂 Project Structure

```
shares app/
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI entry point
│   │   ├── config.py           # Settings
│   │   ├── database.py         # MySQL + SQLite fallback
│   │   ├── models/             # SQLAlchemy ORM
│   │   ├── routers/            # API route handlers
│   │   ├── services/           # Business logic
│   │   │   ├── data_provider.py  # yfinance + mock data
│   │   │   ├── ai_engine.py      # Explainable AI
│   │   │   └── news_service.py   # News + sentiment
│   │   └── utils/
│   ├── schema.sql              # MySQL DDL
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── index.html              # Dashboard
    ├── stock.html              # Stock detail
    ├── compare.html            # Comparison
    ├── watchlist.html          # Watchlist
    ├── css/main.css
    └── js/ (api, dashboard, stock, charts, compare, watchlist)
```

---

## 🚀 Quick Start

### 1. Backend Setup

```powershell
cd "backend"

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment (copy and edit)
copy .env.example .env

# Run server
uvicorn app.main:app --reload --port 8000
```

> **Note:** MySQL is optional. Without it, the app uses SQLite automatically.

### 2. Frontend

Simply open `frontend/index.html` in your browser, or use a local server:

```powershell
# Using Python's built-in server
cd frontend
python -m http.server 3000
# Then open: http://localhost:3000
```

---

## 🗄️ MySQL Setup (Optional)

```sql
-- Run schema.sql in MySQL Workbench or CLI:
mysql -u root -p < backend/schema.sql
```

Update `backend/.env`:
```
DB_HOST=localhost
DB_PORT=3306
DB_NAME=sharesense
DB_USER=root
DB_PASSWORD=your_password
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/stocks/search?q=TCS` | Search stocks |
| GET | `/api/stocks/{symbol}` | Stock overview |
| GET | `/api/stocks/{symbol}/history?period=1y` | Price history |
| GET | `/api/stocks/top-gainers` | Top gainers |
| GET | `/api/stocks/top-losers` | Top losers |
| GET | `/api/fundamentals/{symbol}` | Financial statements |
| GET | `/api/fundamentals/{symbol}/ratios` | Key ratios + analysis |
| GET | `/api/news/{symbol}` | Stock-specific news |
| GET | `/api/news/market` | Indian market news |
| GET | `/api/sentiment/{symbol}` | Sentiment analysis |
| GET | `/api/recommendations/{symbol}` | AI Buy/Hold/Sell |
| GET | `/api/compare?symbols=RELIANCE,TCS` | Side-by-side compare |
| GET | `/api/watchlist/{session_id}` | View watchlist |
| POST | `/api/watchlist` | Add to watchlist |
| DELETE | `/api/watchlist/{session}/{symbol}` | Remove from watchlist |

**Interactive docs:** http://localhost:8000/docs

---

## 🤖 AI Engine

The AI recommendation engine is **rule-based and explainable** — no hallucination:

```
Score = 
  50% Fundamentals  (PE vs sector, ROE, D/E, margins, growth)
  25% Sentiment     (news sentiment scoring)
  25% Momentum      (52-week position + daily change)

Score > 68  →  Buy
Score 42-68 →  Hold
Score < 42  →  Sell

Short-term: Momentum-dominant (45%)
Mid-term:   Balanced
Long-term:  Fundamentals-dominant (70%)
```

---

## 🔌 Data Sources

| Source | Usage | Cost |
|--------|-------|------|
| `yfinance` | Live prices, financials (NSE via .NS suffix) | Free |
| RSS feeds | News (ET, Moneycontrol, NDTV Profit) | Free |
| Mock data | Fallback when APIs are unavailable | Built-in |

---

## 🎨 Features

- ✅ Stock search (NSE/BSE)
- ✅ Price dashboard with 52-week range
- ✅ Interactive price chart (1M to 5Y)
- ✅ Multi-year financial statements + bar chart
- ✅ Key ratios grid (PE, ROE, D/E, margins…)
- ✅ AI buy/hold/sell (3 horizons: ST/MT/LT)
- ✅ Explainable AI reasoning
- ✅ Sentiment analysis with doughnut chart
- ✅ News aggregation (sectored & categorized)
- ✅ Risk classification + Entry/Exit zones
- ✅ Watchlist (browser-persisted)
- ✅ Stock comparison with radar chart
- ✅ Dark/Light mode
- ✅ Mobile responsive

---

## ⚠️ Disclaimer

ShareSense is for **informational and educational purposes only**. Not financial advice. Always consult a SEBI-registered advisor before investing.
>>>>>>> d38d7bf (Initial commit)
