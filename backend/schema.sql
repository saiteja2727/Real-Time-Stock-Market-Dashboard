-- ============================================================
-- ShareSense - Indian Stock Intelligence Platform
-- MySQL Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS sharesense CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sharesense;

-- ============================================================
-- STOCKS - Master stock registry
-- ============================================================
CREATE TABLE IF NOT EXISTS stocks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,
    exchange ENUM('NSE', 'BSE', 'BOTH') DEFAULT 'NSE',
    sector VARCHAR(100),
    industry VARCHAR(150),
    market_cap_category ENUM('Small-Cap', 'Mid-Cap', 'Large-Cap') DEFAULT 'Mid-Cap',
    market_cap BIGINT,
    current_price DECIMAL(12, 2),
    previous_close DECIMAL(12, 2),
    change_percent DECIMAL(6, 2),
    week_52_high DECIMAL(12, 2),
    week_52_low DECIMAL(12, 2),
    volume BIGINT,
    avg_volume BIGINT,
    beta DECIMAL(6, 4),
    description TEXT,
    website VARCHAR(300),
    logo_url VARCHAR(500),
    is_active BOOLEAN DEFAULT TRUE,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_sector (sector),
    INDEX idx_market_cap_cat (market_cap_category)
);

-- ============================================================
-- FUNDAMENTALS - Multi-year financial data
-- ============================================================
CREATE TABLE IF NOT EXISTS fundamentals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stock_id INT NOT NULL,
    fiscal_year INT NOT NULL,
    -- Income Statement
    revenue BIGINT,
    gross_profit BIGINT,
    operating_income BIGINT,
    net_income BIGINT,
    ebitda BIGINT,
    eps DECIMAL(10, 4),
    -- Balance Sheet
    total_assets BIGINT,
    total_liabilities BIGINT,
    total_equity BIGINT,
    long_term_debt BIGINT,
    cash_and_equivalents BIGINT,
    -- Key Ratios
    pe_ratio DECIMAL(10, 4),
    pb_ratio DECIMAL(10, 4),
    ps_ratio DECIMAL(10, 4),
    roe DECIMAL(8, 4),
    roa DECIMAL(8, 4),
    roce DECIMAL(8, 4),
    debt_to_equity DECIMAL(8, 4),
    current_ratio DECIMAL(8, 4),
    quick_ratio DECIMAL(8, 4),
    gross_margin DECIMAL(8, 4),
    operating_margin DECIMAL(8, 4),
    net_margin DECIMAL(8, 4),
    revenue_growth DECIMAL(8, 4),
    earnings_growth DECIMAL(8, 4),
    dividend_yield DECIMAL(8, 4),
    payout_ratio DECIMAL(8, 4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (stock_id) REFERENCES stocks(id) ON DELETE CASCADE,
    UNIQUE KEY unique_stock_year (stock_id, fiscal_year),
    INDEX idx_stock_id (stock_id),
    INDEX idx_fiscal_year (fiscal_year)
);

-- ============================================================
-- NEWS - Aggregated news articles
-- ============================================================
CREATE TABLE IF NOT EXISTS news (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stock_id INT,
    title VARCHAR(500) NOT NULL,
    summary TEXT,
    source VARCHAR(200),
    url VARCHAR(1000),
    published_at DATETIME,
    sentiment ENUM('Positive', 'Negative', 'Neutral') DEFAULT 'Neutral',
    sentiment_score DECIMAL(5, 4),
    category ENUM('Market', 'Stock', 'Sector', 'Economy', 'IPO', 'Results') DEFAULT 'Stock',
    impact ENUM('High', 'Medium', 'Low') DEFAULT 'Medium',
    is_featured BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (stock_id) REFERENCES stocks(id) ON DELETE SET NULL,
    INDEX idx_stock_id (stock_id),
    INDEX idx_published_at (published_at),
    INDEX idx_sentiment (sentiment),
    INDEX idx_category (category)
);

-- ============================================================
-- SENTIMENT - Aggregated sentiment analysis
-- ============================================================
CREATE TABLE IF NOT EXISTS sentiment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stock_id INT NOT NULL,
    analysis_date DATE NOT NULL,
    overall_sentiment ENUM('Bullish', 'Bearish', 'Neutral') DEFAULT 'Neutral',
    sentiment_score DECIMAL(5, 4) DEFAULT 0.5000,
    confidence DECIMAL(5, 4) DEFAULT 0.5000,
    news_sentiment_score DECIMAL(5, 4),
    forum_sentiment_score DECIMAL(5, 4),
    positive_count INT DEFAULT 0,
    negative_count INT DEFAULT 0,
    neutral_count INT DEFAULT 0,
    trending_keywords JSON,
    summary TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (stock_id) REFERENCES stocks(id) ON DELETE CASCADE,
    UNIQUE KEY unique_stock_date (stock_id, analysis_date),
    INDEX idx_stock_id (stock_id),
    INDEX idx_date (analysis_date)
);

-- ============================================================
-- RECOMMENDATIONS - AI-generated recommendations
-- ============================================================
CREATE TABLE IF NOT EXISTS recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stock_id INT NOT NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Recommendations per horizon
    short_term ENUM('Buy', 'Hold', 'Sell') DEFAULT 'Hold',
    mid_term ENUM('Buy', 'Hold', 'Sell') DEFAULT 'Hold',
    long_term ENUM('Buy', 'Hold', 'Sell') DEFAULT 'Hold',
    -- Scoring
    overall_score DECIMAL(5, 2),
    fundamental_score DECIMAL(5, 2),
    sentiment_score DECIMAL(5, 2),
    momentum_score DECIMAL(5, 2),
    -- Risk
    risk_level ENUM('Low', 'Medium', 'High') DEFAULT 'Medium',
    risk_factors JSON,
    -- Price targets
    entry_zone_low DECIMAL(12, 2),
    entry_zone_high DECIMAL(12, 2),
    exit_zone_low DECIMAL(12, 2),
    exit_zone_high DECIMAL(12, 2),
    stop_loss DECIMAL(12, 2),
    -- AI Reasoning (explainable)
    strengths JSON,
    weaknesses JSON,
    reasoning TEXT,
    short_term_outlook TEXT,
    mid_term_outlook TEXT,
    long_term_outlook TEXT,
    future_direction ENUM('Up', 'Down', 'Sideways') DEFAULT 'Sideways',
    is_latest BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (stock_id) REFERENCES stocks(id) ON DELETE CASCADE,
    INDEX idx_stock_id (stock_id),
    INDEX idx_generated_at (generated_at),
    INDEX idx_is_latest (is_latest)
);

-- ============================================================
-- WATCHLIST - User watchlist
-- ============================================================
CREATE TABLE IF NOT EXISTS watchlist (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id VARCHAR(100) NOT NULL,
    stock_id INT NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes VARCHAR(500),
    alert_price DECIMAL(12, 2),
    FOREIGN KEY (stock_id) REFERENCES stocks(id) ON DELETE CASCADE,
    UNIQUE KEY unique_session_stock (session_id, stock_id),
    INDEX idx_session_id (session_id),
    INDEX idx_stock_id (stock_id)
);

-- ============================================================
-- SAMPLE DATA - Popular Indian Stocks
-- ============================================================
INSERT IGNORE INTO stocks (symbol, name, exchange, sector, industry, market_cap_category) VALUES
('RELIANCE.NS', 'Reliance Industries Ltd', 'NSE', 'Energy', 'Oil & Gas Integrated', 'Large-Cap'),
('TCS.NS', 'Tata Consultancy Services', 'NSE', 'Technology', 'IT Services', 'Large-Cap'),
('INFY.NS', 'Infosys Ltd', 'NSE', 'Technology', 'IT Services', 'Large-Cap'),
('HDFCBANK.NS', 'HDFC Bank Ltd', 'NSE', 'Financial Services', 'Banks - Private', 'Large-Cap'),
('ICICIBANK.NS', 'ICICI Bank Ltd', 'NSE', 'Financial Services', 'Banks - Private', 'Large-Cap'),
('HINDUNILVR.NS', 'Hindustan Unilever Ltd', 'NSE', 'Consumer Goods', 'FMCG', 'Large-Cap'),
('WIPRO.NS', 'Wipro Ltd', 'NSE', 'Technology', 'IT Services', 'Large-Cap'),
('BAJFINANCE.NS', 'Bajaj Finance Ltd', 'NSE', 'Financial Services', 'NBFC', 'Large-Cap'),
('MARUTI.NS', 'Maruti Suzuki India Ltd', 'NSE', 'Automobiles', 'Auto - Passenger Vehicle', 'Large-Cap'),
('SBIN.NS', 'State Bank of India', 'NSE', 'Financial Services', 'Banks - Public', 'Large-Cap'),
('ADANIENT.NS', 'Adani Enterprises Ltd', 'NSE', 'Conglomerate', 'Diversified', 'Large-Cap'),
('SUNPHARMA.NS', 'Sun Pharmaceutical Industries', 'NSE', 'Healthcare', 'Pharmaceuticals', 'Large-Cap'),
('TATAMOTORS.NS', 'Tata Motors Ltd', 'NSE', 'Automobiles', 'Auto - Commercial Vehicles', 'Large-Cap'),
('KOTAKBANK.NS', 'Kotak Mahindra Bank Ltd', 'NSE', 'Financial Services', 'Banks - Private', 'Large-Cap'),
('AXISBANK.NS', 'Axis Bank Ltd', 'NSE', 'Financial Services', 'Banks - Private', 'Large-Cap'),
('ITC.NS', 'ITC Ltd', 'NSE', 'Consumer Goods', 'Tobacco & FMCG', 'Large-Cap'),
('LT.NS', 'Larsen & Toubro Ltd', 'NSE', 'Infrastructure', 'Engineering', 'Large-Cap'),
('ASIANPAINT.NS', 'Asian Paints Ltd', 'NSE', 'Consumer Goods', 'Paints', 'Large-Cap'),
('ULTRACEMCO.NS', 'UltraTech Cement Ltd', 'NSE', 'Materials', 'Cement', 'Large-Cap'),
('NESTLEIND.NS', 'Nestle India Ltd', 'NSE', 'Consumer Goods', 'Food & Beverages', 'Large-Cap'),
('DMART.NS', 'Avenue Supermarts Ltd (DMart)', 'NSE', 'Consumer Cyclical', 'Retail - Grocery', 'Large-Cap'),
('TITAN.NS', 'Titan Company Ltd', 'NSE', 'Consumer Cyclical', 'Jewellery & Watches', 'Large-Cap'),
('HCLTECH.NS', 'HCL Technologies Ltd', 'NSE', 'Technology', 'IT Services', 'Large-Cap'),
('TECHM.NS', 'Tech Mahindra Ltd', 'NSE', 'Technology', 'IT Services', 'Large-Cap'),
('BAJAJFINSV.NS', 'Bajaj Finserv Ltd', 'NSE', 'Financial Services', 'Insurance & NBFC', 'Large-Cap'),
-- Mid Cap
('MPHASIS.NS', 'Mphasis Ltd', 'NSE', 'Technology', 'IT Services', 'Mid-Cap'),
('PERSISTENT.NS', 'Persistent Systems Ltd', 'NSE', 'Technology', 'IT Services', 'Mid-Cap'),
('TRENT.NS', 'Trent Ltd', 'NSE', 'Consumer Cyclical', 'Retail - Apparel', 'Mid-Cap'),
('PAGEIND.NS', 'Page Industries Ltd', 'NSE', 'Consumer Goods', 'Apparel & Innerwear', 'Mid-Cap'),
('PIIND.NS', 'PI Industries Ltd', 'NSE', 'Materials', 'Agrochemicals', 'Mid-Cap'),
-- Small Cap
('HAPPSTMNDS.NS', 'Happiest Minds Technologies', 'NSE', 'Technology', 'IT Services', 'Small-Cap'),
('LATENTVIEW.NS', 'LatentView Analytics Ltd', 'NSE', 'Technology', 'Data Analytics', 'Small-Cap'),
('ROUTE.NS', 'Route Mobile Ltd', 'NSE', 'Technology', 'Telecom Software', 'Small-Cap');
