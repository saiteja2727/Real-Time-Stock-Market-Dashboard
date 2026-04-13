/* ================================================================
   ShareSense — Centralized API Client
   All backend calls go through this module.
   ================================================================ */

const API_BASE = 'http://localhost:8000';

const api = {
  async _fetch(url, options = {}) {
    try {
      const res = await fetch(`${API_BASE}${url}`, {
        headers: { 'Content-Type': 'application/json', ...options.headers },
        ...options,
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail || `API error ${res.status}`);
      }
      return res.json();
    } catch (e) {
      console.error(`API Error [${url}]:`, e.message);
      throw e;
    }
  },

  // ── Stocks ──────────────────────────────────────────────────────
  searchStocks: (q)           => api._fetch(`/api/stocks/search?q=${encodeURIComponent(q)}`),
  getStock: (symbol)          => api._fetch(`/api/stocks/${symbol}`),
  getHistory: (symbol, period)=> api._fetch(`/api/stocks/${symbol}/history?period=${period}`),
  getTopGainers: (limit = 10) => api._fetch(`/api/stocks/top-gainers?limit=${limit}`),
  getTopLosers: (limit = 10)  => api._fetch(`/api/stocks/top-losers?limit=${limit}`),

  // ── Fundamentals ─────────────────────────────────────────────────
  getFundamentals: (symbol)   => api._fetch(`/api/fundamentals/${symbol}`),
  getRatios: (symbol)         => api._fetch(`/api/fundamentals/${symbol}/ratios`),

  // ── News ────────────────────────────────────────────────────────
  getStockNews: (symbol, limit = 10) => api._fetch(`/api/news/${symbol}?limit=${limit}`),
  getMarketNews: (limit = 12)        => api._fetch(`/api/news/market?limit=${limit}`),

  // ── Sentiment ─────────────────────────────────────────────────────
  getSentiment: (symbol)      => api._fetch(`/api/sentiment/${symbol}`),

  // ── Recommendations ──────────────────────────────────────────────
  getRecommendation: (symbol) => api._fetch(`/api/recommendations/${symbol}`),

  // ── Compare ────────────────────────────────────────────────────────
  compare: (symbols)          => api._fetch(`/api/compare?symbols=${symbols.join(',')}`),

  // ── Watchlist ──────────────────────────────────────────────────────
  getWatchlist: (sessionId)   => api._fetch(`/api/watchlist/${sessionId}`),
  addToWatchlist: (sessionId, symbol, notes) => api._fetch('/api/watchlist', {
    method: 'POST',
    body: JSON.stringify({ session_id: sessionId, symbol, notes }),
  }),
  removeFromWatchlist: (sessionId, symbol) => api._fetch(`/api/watchlist/${sessionId}/${symbol}`, { method: 'DELETE' }),
};

// ── Session ID (persistent per browser) ────────────────────────────
function getSessionId() {
  let id = localStorage.getItem('ss_session');
  if (!id) {
    id = 'ss_' + Math.random().toString(36).slice(2, 11) + Date.now();
    localStorage.setItem('ss_session', id);
  }
  return id;
}

// ── Formatting helpers ──────────────────────────────────────────────
function formatINR(val) {
  if (val == null || isNaN(val)) return 'N/A';
  const n = parseFloat(val);
  if (Math.abs(n) >= 1e12) return `₹${(n / 1e7).toFixed(0)} Cr`;
  if (Math.abs(n) >= 1e7)  return `₹${(n / 1e7).toFixed(2)} Cr`;
  if (Math.abs(n) >= 1e5)  return `₹${(n / 1e5).toFixed(2)} L`;
  return `₹${n.toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;
}

function formatNum(val, decimals = 2) {
  if (val == null || isNaN(val)) return 'N/A';
  return parseFloat(val).toFixed(decimals);
}

function formatPct(val, decimals = 2) {
  if (val == null || isNaN(val)) return 'N/A';
  return `${parseFloat(val).toFixed(decimals)}%`;
}

function formatLargeNum(val) {
  if (val == null || isNaN(val)) return 'N/A';
  const n = parseFloat(val);
  if (n >= 1e12) return `${(n / 1e12).toFixed(2)}T`;
  if (n >= 1e9)  return `${(n / 1e9).toFixed(2)}B`;
  if (n >= 1e6)  return `${(n / 1e6).toFixed(2)}M`;
  if (n >= 1e3)  return `${(n / 1e3).toFixed(1)}K`;
  return n.toFixed(2);
}

function relativeTime(dateStr) {
  const diff = Date.now() - new Date(dateStr).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1)   return 'Just now';
  if (mins < 60)  return `${mins}m ago`;
  if (mins < 1440) return `${Math.floor(mins/60)}h ago`;
  return `${Math.floor(mins/1440)}d ago`;
}

function getChangeClass(val) {
  return parseFloat(val) >= 0 ? 'change-positive' : 'change-negative';
}

function stockAvatar(symbol) {
  const colors = [
    'linear-gradient(135deg,#3b82f6,#8b5cf6)',
    'linear-gradient(135deg,#10b981,#06b6d4)',
    'linear-gradient(135deg,#f59e0b,#ef4444)',
    'linear-gradient(135deg,#8b5cf6,#ec4899)',
    'linear-gradient(135deg,#06b6d4,#3b82f6)',
  ];
  const idx = symbol.charCodeAt(0) % colors.length;
  return `<div class="stock-avatar" style="background:${colors[idx]}">${symbol.replace('.NS','').replace('.BO','').slice(0,2)}</div>`;
}

// ── Toast notifications ─────────────────────────────────────────────
function showToast(msg, type = 'info') {
  const container = document.getElementById('toast-container') || (() => {
    const c = document.createElement('div');
    c.id = 'toast-container';
    c.className = 'toast-container';
    document.body.appendChild(c);
    return c;
  })();

  const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${icons[type] || 'ℹ️'}</span><span>${msg}</span>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3500);
}

// ── Theme toggle ────────────────────────────────────────────────────
function initTheme() {
  const saved = localStorage.getItem('ss_theme') || 'dark';
  document.body.classList.toggle('light-mode', saved === 'light');
  return saved;
}

function toggleTheme() {
  const isLight = document.body.classList.toggle('light-mode');
  localStorage.setItem('ss_theme', isLight ? 'light' : 'dark');
  const btn = document.getElementById('theme-btn');
  if (btn) btn.textContent = isLight ? '🌙' : '☀️';
}

// ── Debounce ─────────────────────────────────────────────────────────
function debounce(fn, delay = 350) {
  let timer;
  return (...args) => { clearTimeout(timer); timer = setTimeout(() => fn(...args), delay); };
}
