/* ================================================================
   stock.js — Stock detail page logic
   ================================================================ */

let currentSymbol = null;
let stockData = null;
let currentPeriod = '1y';
let inWatchlist = false;

document.addEventListener('DOMContentLoaded', async () => {
  initTheme();
  initNavSearch();

  const params = new URLSearchParams(window.location.search);
  const sym = params.get('symbol');
  if (!sym) { showError('No stock symbol provided.'); return; }

  currentSymbol = sym.toUpperCase();
  await loadAll(currentSymbol);
});

async function loadAll(symbol) {
  showLoading(true);
  try {
    await Promise.all([
      loadStockOverview(symbol),
      loadHistory(symbol, currentPeriod),
      loadRecommendation(symbol),
      loadSentiment(symbol),
      loadFundamentals(symbol),
      loadNews(symbol),
    ]);
    checkWatchlistState(symbol);
    showLoading(false);
  } catch (e) {
    showError(e.message || 'Failed to load stock data.');
  }
}

// ── Stock Overview ───────────────────────────────────────────────────
async function loadStockOverview(symbol) {
  stockData = await api.getStock(symbol);
  renderPriceHero(stockData);
}

function renderPriceHero(s) {
  document.title = `${s.symbol?.replace('.NS','').replace('.BO','')} — ${s.name} | ShareSense`;

  const sym = s.symbol?.replace('.NS','').replace('.BO','') || '';
  const colors = [
    'linear-gradient(135deg,#3b82f6,#8b5cf6)',
    'linear-gradient(135deg,#10b981,#06b6d4)',
    'linear-gradient(135deg,#f59e0b,#ef4444)',
  ];
  const ci = sym.charCodeAt(0) % colors.length;

  // Avatar
  const av = document.getElementById('stock-avatar-hero');
  if (av) { av.style.background = colors[ci]; av.textContent = sym.slice(0,2); }

  document.getElementById('stock-name-hero').textContent = s.name || sym;
  document.getElementById('stock-symbol-hero').textContent = sym + ' · ' + (s.exchange || 'NSE');
  document.getElementById('exchange-badge').textContent = s.exchange || 'NSE';

  const sector = document.getElementById('sector-badge');
  if (sector) { sector.textContent = s.sector || '—'; }

  const capBadge = document.getElementById('cap-badge');
  if (capBadge) {
    capBadge.textContent = s.market_cap_category || '—';
    capBadge.className = 'badge ' + capColorClass(s.market_cap_category);
  }

  // Price
  const price = parseFloat(s.current_price || 0);
  const change = parseFloat(s.change_percent || 0);
  document.getElementById('current-price-hero').textContent =
    `₹${price.toLocaleString('en-IN', {minimumFractionDigits:2, maximumFractionDigits:2})}`;

  const chgEl = document.getElementById('price-change-hero');
  chgEl.className = `price-change ${change >= 0 ? 'change-positive' : 'change-negative'}`;
  chgEl.innerHTML = `${change >= 0 ? '▲' : '▼'} ${Math.abs(change).toFixed(2)}% today`;

  // 52w
  const high = parseFloat(s.week_52_high || price * 1.2);
  const low  = parseFloat(s.week_52_low  || price * 0.8);
  const pos  = high > low ? ((price - low) / (high - low)) * 100 : 50;

  document.getElementById('week52-low').textContent  = `₹${low.toLocaleString('en-IN',{maximumFractionDigits:2})}`;
  document.getElementById('week52-high').textContent = `₹${high.toLocaleString('en-IN',{maximumFractionDigits:2})}`;
  document.getElementById('week52-fill').style.width = `${Math.min(100, pos)}%`;
  document.getElementById('week52-dot').style.left   = `${Math.min(100, pos)}%`;

  // Meta row
  const meta = [
    { label: 'Market Cap', value: formatINR(s.market_cap) },
    { label: 'P/E Ratio',  value: s.pe_ratio ? parseFloat(s.pe_ratio).toFixed(2) + 'x' : 'N/A' },
    { label: 'EPS',        value: s.eps ? `₹${parseFloat(s.eps).toFixed(2)}` : 'N/A' },
    { label: 'Beta',       value: s.beta ? parseFloat(s.beta).toFixed(2) : 'N/A' },
    { label: 'Volume',     value: formatLargeNum(s.volume) },
    { label: 'Avg Volume', value: formatLargeNum(s.avg_volume) },
    { label: 'ROE',        value: s.roe ? formatPct(s.roe * 100) : 'N/A' },
    { label: 'Net Margin', value: s.net_margin ? formatPct(s.net_margin * 100) : 'N/A' },
  ];
  document.getElementById('stock-meta-row').innerHTML = meta.map(m =>
    `<div class="stock-meta-item">
      <div class="stock-meta-label">${m.label}</div>
      <div class="stock-meta-value">${m.value}</div>
    </div>`
  ).join('');
}

// ── History / Chart ──────────────────────────────────────────────────
async function loadHistory(symbol, period) {
  const data = await api.getHistory(symbol, period);
  renderPriceChart('price-chart', data.data);
}

async function changePeriod(period) {
  currentPeriod = period;
  document.querySelectorAll('#period-tabs .tab-btn').forEach(b =>
    b.classList.toggle('active', b.textContent.toLowerCase().replace(' ','') === period)
  );
  try {
    const data = await api.getHistory(currentSymbol, period);
    renderPriceChart('price-chart', data.data);
  } catch (e) { showToast('Failed to load chart data', 'error'); }
}

// ── Fundamentals ─────────────────────────────────────────────────────
async function loadFundamentals(symbol) {
  try {
    const [ratiosData, fundData] = await Promise.all([
      api.getRatios(symbol),
      api.getFundamentals(symbol),
    ]);
    renderRatios(ratiosData.ratios);
    renderFinancialChart('financial-chart', fundData.financials);
    renderFinancialsTable(fundData.financials);
    renderTrends(fundData.financials);
    renderStrengthsWeaknesses(ratiosData.analysis);
  } catch (e) { console.warn('Fundamentals error:', e); }
}

function renderRatios(ratios) {
  const items = [
    { label: 'P/E Ratio',     value: ratios.pe_ratio ? `${parseFloat(ratios.pe_ratio).toFixed(2)}x` : 'N/A', hint: 'Price to Earnings' },
    { label: 'EPS',           value: ratios.eps ? `₹${parseFloat(ratios.eps).toFixed(2)}` : 'N/A', hint: 'Earnings per Share' },
    { label: 'ROE',           value: ratios.roe ? `${(ratios.roe*100).toFixed(2)}%` : 'N/A', hint: 'Return on Equity' },
    { label: 'ROA',           value: ratios.roa ? `${(ratios.roa*100).toFixed(2)}%` : 'N/A', hint: 'Return on Assets' },
    { label: 'D/E Ratio',     value: ratios.debt_to_equity != null ? parseFloat(ratios.debt_to_equity).toFixed(2) : 'N/A', hint: 'Debt to Equity' },
    { label: 'Current Ratio', value: ratios.current_ratio ? parseFloat(ratios.current_ratio).toFixed(2) : 'N/A', hint: 'Current Ratio' },
    { label: 'Gross Margin',  value: ratios.gross_margin ? `${(ratios.gross_margin*100).toFixed(2)}%` : 'N/A', hint: 'Gross Profit Margin' },
    { label: 'Net Margin',    value: ratios.net_margin ? `${(ratios.net_margin*100).toFixed(2)}%` : 'N/A', hint: 'Net Profit Margin' },
    { label: 'Op. Margin',    value: ratios.operating_margin ? `${(ratios.operating_margin*100).toFixed(2)}%` : 'N/A', hint: 'Operating Margin' },
    { label: 'Div. Yield',    value: ratios.dividend_yield ? `${(ratios.dividend_yield*100).toFixed(2)}%` : 'N/A', hint: 'Dividend Yield' },
  ];

  document.getElementById('ratios-grid').innerHTML = items.map(r => `
    <div class="metric-card" title="${r.hint}">
      <div class="metric-label">${r.label}</div>
      <div class="metric-value">${r.value}</div>
      <div class="metric-sub">${r.hint}</div>
    </div>
  `).join('');
}

function renderFinancialsTable(financials) {
  if (!financials?.length) return;
  const sorted = [...financials].sort((a,b) => a.fiscal_year - b.fiscal_year);
  const rows = [
    { label: 'Revenue', key: 'revenue', fmt: v => formatINR(v) },
    { label: 'Net Income', key: 'net_income', fmt: v => formatINR(v) },
    { label: 'EBITDA', key: 'ebitda', fmt: v => formatINR(v) },
    { label: 'EPS (₹)', key: 'eps', fmt: v => v ? `₹${parseFloat(v).toFixed(2)}` : 'N/A' },
    { label: 'Rev. Growth', key: 'revenue_growth', fmt: v => v != null ? `${parseFloat(v).toFixed(1)}%` : 'N/A' },
  ];

  const html = `<table class="compare-table">
    <thead><tr><th></th>${sorted.map(y=>`<th>FY${y.fiscal_year}</th>`).join('')}</tr></thead>
    <tbody>${rows.map(r => `
      <tr>
        <td style="color:var(--text-muted);font-size:.8rem;">${r.label}</td>
        ${sorted.map(y => `<td style="font-weight:600;">${r.fmt(y[r.key])}</td>`).join('')}
      </tr>`).join('')}
    </tbody>
  </table>`;
  document.getElementById('financials-table').innerHTML = html;
}

function renderTrends(financials) {
  if (!financials?.length) { return; }
  const sorted = [...financials].sort((a,b) => b.fiscal_year - a.fiscal_year);
  const rows = sorted.slice(0, 5).map(f => {
    const growth = f.revenue_growth;
    const earningsGrowth = f.earnings_growth;
    return `<div class="growth-row">
      <span class="growth-label">FY${f.fiscal_year}</span>
      <span style="color:var(--text-muted);font-size:.8rem;">Revenue</span>
      <span class="growth-val">${formatINR(f.revenue)}</span>
      <span class="growth-val ${growth >= 0 ? 'text-green' : 'text-red'}">${growth != null ? (growth >= 0 ? '▲ ' : '▼ ') + Math.abs(growth).toFixed(1) + '%' : '—'}</span>
    </div>`;
  }).join('');
  document.getElementById('trends-content').innerHTML = rows || '<p style="color:var(--text-muted)">No trend data</p>';
}

function renderStrengthsWeaknesses(analysis) {
  if (!analysis) return;
  const strEl  = document.getElementById('strengths-list');
  const weaEl  = document.getElementById('weaknesses-list');
  const strs   = analysis.strengths || [];
  const weas   = analysis.weaknesses || [];

  strEl.innerHTML = strs.length
    ? strs.map(s => `<li class="sw-item"><span class="sw-icon strength-icon">✓</span><span>${s}</span></li>`).join('')
    : '<li class="sw-item"><span style="color:var(--text-muted)">No data available</span></li>';

  weaEl.innerHTML = weas.length
    ? weas.map(w => `<li class="sw-item"><span class="sw-icon weakness-icon">✗</span><span>${w}</span></li>`).join('')
    : '<li class="sw-item"><span style="color:var(--green)">No major weaknesses identified</span></li>';
}

// ── Fin Tabs ─────────────────────────────────────────────────────────
function showFinTab(tab) {
  document.querySelectorAll('.fin-tabs-content > div').forEach(d => d.classList.remove('active'));
  document.querySelectorAll('#fin-tabs .tab-btn').forEach((b,i) => {
    b.classList.toggle('active', ['ratios','financials','trends'][i] === tab);
  });
  document.getElementById(`fin-tab-${tab}`)?.classList.add('active');
}

// ── Recommendation ───────────────────────────────────────────────────
async function loadRecommendation(symbol) {
  try {
    const rec = await api.getRecommendation(symbol);
    renderRecommendation(rec);
  } catch (e) { console.warn('Recommendation error:', e); }
}

function renderRecommendation(rec) {
  const overall = rec.short_term || 'Hold';
  const badge = document.getElementById('rec-overall-badge');
  badge.textContent = overall;
  badge.className = `rec-badge rec-${overall.toLowerCase()}`;

  document.getElementById('overall-score-val').textContent = Math.round(rec.overall_score || 50);

  const actionClass = { Buy: 'action-buy', Hold: 'action-hold', Sell: 'action-sell' };
  document.getElementById('rec-short').className = `rec-horizon-action ${actionClass[rec.short_term] || ''}`;
  document.getElementById('rec-short').textContent = rec.short_term || '—';
  document.getElementById('rec-mid').className = `rec-horizon-action ${actionClass[rec.mid_term] || ''}`;
  document.getElementById('rec-mid').textContent = rec.mid_term || '—';
  document.getElementById('rec-long').className = `rec-horizon-action ${actionClass[rec.long_term] || ''}`;
  document.getElementById('rec-long').textContent = rec.long_term || '—';

  document.getElementById('rec-reasoning').textContent = rec.reasoning || '—';

  const dirMap = { Up: { icon: '📈', label: 'Upward Trend', color: 'var(--green)' }, Down: { icon: '📉', label: 'Downward Trend', color: 'var(--red)' }, Sideways: { icon: '➡️', label: 'Sideways', color: 'var(--yellow)' } };
  const dir = dirMap[rec.future_direction] || dirMap['Sideways'];
  document.getElementById('future-direction-icon').textContent = dir.icon;
  const dirText = document.getElementById('future-direction-text');
  dirText.textContent = dir.label;
  dirText.style.color = dir.color;
  document.getElementById('rec-lt-outlook').textContent = rec.long_term_outlook || rec.mid_term_outlook || '—';

  // Score breakdown
  const scores = [
    { label: 'Fundamental', value: rec.fundamental_score || 50 },
    { label: 'Sentiment',   value: rec.sentiment_score   || 50 },
    { label: 'Momentum',    value: rec.momentum_score    || 50 },
  ];
  document.getElementById('score-breakdown').innerHTML = scores.map(sc => `
    <div style="margin-bottom:0.75rem;">
      <div class="flex-between mb-1" style="font-size:.78rem;">
        <span style="color:var(--text-secondary);">${sc.label}</span>
        <span style="font-weight:700;">${Math.round(sc.value)}/100</span>
      </div>
      <div class="progress-bar">
        <div class="progress-fill" style="width:${sc.value}%"></div>
      </div>
    </div>
  `).join('');

  // Risk card
  const rl = rec.risk_level || 'Medium';
  const riskCard = document.getElementById('risk-card');
  riskCard.classList.add(`risk-${rl.toLowerCase()}`);
  const rBadge = document.getElementById('risk-badge');
  rBadge.textContent = `${rl} Risk`;
  rBadge.className = `badge risk-badge-${rl.toLowerCase()}`;
  const capRisk = document.getElementById('cap-badge-risk');
  if (capRisk && stockData) {
    capRisk.textContent = stockData.market_cap_category || '—';
    capRisk.className = `badge ${capColorClass(stockData.market_cap_category)}`;
  }

  const riskFactors = rec.risk_factors || [];
  document.getElementById('risk-factors').innerHTML = riskFactors.length
    ? '<ul class="sw-list">' + riskFactors.map(f => `<li class="sw-item"><span class="sw-icon weakness-icon">⚡</span><span>${f}</span></li>`).join('') + '</ul>'
    : '<p style="color:var(--green);font-size:.85rem;">✓ No major risk factors identified</p>';

  // Zones
  const zones = [
    { label: 'Entry Zone', val: `₹${rec.entry_zone_low?.toFixed(2)} – ₹${rec.entry_zone_high?.toFixed(2)}`, icon: '🎯', cls: 'zone-entry' },
    { label: 'Exit Zone',  val: `₹${rec.exit_zone_low?.toFixed(2)} – ₹${rec.exit_zone_high?.toFixed(2)}`,   icon: '💰', cls: 'zone-exit' },
    { label: 'Stop Loss',  val: `₹${rec.stop_loss?.toFixed(2)}`,                                             icon: '🛑', cls: 'zone-stop' },
  ];
  document.getElementById('zones-content').innerHTML = zones.map(z => `
    <div class="zone-row ${z.cls}">
      <span class="zone-icon">${z.icon}</span>
      <span class="zone-label">${z.label}</span>
      <span class="zone-value" style="font-size:.9rem;">${z.val || 'N/A'}</span>
    </div>`).join('');
}

// ── Sentiment ─────────────────────────────────────────────────────────
async function loadSentiment(symbol) {
  try {
    const sent = await api.getSentiment(symbol);
    renderSentiment(sent);
    renderSentimentChart('sentiment-chart', sent);
  } catch (e) { console.warn('Sentiment error:', e); }
}

function renderSentiment(s) {
  const sentMap = {
    Bullish: { cls: 'text-green', barCls: 'bullish', conf: s.confidence },
    Bearish: { cls: 'text-red',   barCls: 'bearish', conf: s.confidence },
    Neutral: { cls: 'text-yellow',barCls: 'neutral-sent', conf: s.confidence },
  };
  const sm = sentMap[s.overall_sentiment] || sentMap['Neutral'];
  const el = document.getElementById('sentiment-label');
  el.textContent = s.overall_sentiment || '—';
  el.className = sm.cls;

  document.getElementById('sentiment-confidence').textContent =
    s.confidence ? `${Math.round(s.confidence * 100)}%` : '—';

  const wrap = document.getElementById('sentiment-bar-wrap');
  wrap.className = `sentiment-bar ${sm.barCls}`;
  document.getElementById('sentiment-fill').style.width =
    `${Math.round((s.sentiment_score || 0.5) * 100)}%`;

  document.getElementById('sentiment-summary').textContent = s.summary || '—';

  const kw = s.trending_keywords || [];
  document.getElementById('trending-keywords').innerHTML = kw.length
    ? kw.map(k => `<span class="badge badge-neutral">#${k}</span>`).join('')
    : '';
}

// ── News ──────────────────────────────────────────────────────────────
async function loadNews(symbol) {
  try {
    const data = await api.getStockNews(symbol, 10);
    renderNewsList(data.news);
    document.getElementById('news-count-badge').textContent = `${data.count} articles`;
  } catch (e) { console.warn('News error:', e); }
}

function renderNewsList(news) {
  const el = document.getElementById('news-list');
  if (!news?.length) { el.innerHTML = '<p style="color:var(--text-muted)">No news found</p>'; return; }
  el.innerHTML = news.map(n => {
    const sentCls = (n.sentiment || 'neutral').toLowerCase();
    const impMap = { High: 'badge-red', Medium: 'badge-yellow', Low: 'badge-neutral' };
    return `
      <a class="news-card" href="${n.url || '#'}" target="_blank" rel="noopener" style="text-decoration:none;">
        <span class="news-sentiment-dot ${sentCls}"></span>
        <div style="flex:1;min-width:0;">
          <div class="news-title">${n.title}</div>
          <div class="news-meta">
            <span>${n.source || 'News'}</span>
            <span>${relativeTime(n.published_at)}</span>
            <span class="badge ${impMap[n.impact] || 'badge-neutral'}" style="font-size:.65rem;">${n.impact || 'Medium'} Impact</span>
          </div>
        </div>
      </a>`;
  }).join('');
}

// ── Watchlist ─────────────────────────────────────────────────────────
function checkWatchlistState(symbol) {
  const sessionId = getSessionId();
  api.getWatchlist(sessionId).then(data => {
    const items = data.watchlist || [];
    inWatchlist = items.some(w => w.symbol === symbol || w.symbol === symbol + '.NS');
    updateWatchlistBtn();
  }).catch(() => {});
}

function updateWatchlistBtn() {
  const btn = document.getElementById('watchlist-btn');
  if (!btn) return;
  btn.textContent = inWatchlist ? '★ Watchlist' : '+ Watchlist';
  btn.className = inWatchlist ? 'btn btn-primary btn-sm' : 'btn btn-outline btn-sm';
}

async function toggleWatchlist() {
  const sessionId = getSessionId();
  const sym = currentSymbol;
  try {
    if (inWatchlist) {
      await api.removeFromWatchlist(sessionId, sym);
      inWatchlist = false;
      showToast(`${sym} removed from watchlist`, 'info');
    } else {
      await api.addToWatchlist(sessionId, sym);
      inWatchlist = true;
      showToast(`${sym} added to watchlist`, 'success');
    }
    updateWatchlistBtn();
  } catch (e) { showToast('Watchlist update failed', 'error'); }
}

// ── Nav Search ────────────────────────────────────────────────────────
function initNavSearch() {
  const input = document.getElementById('nav-search-input');
  const dropdown = document.getElementById('nav-search-dropdown');
  if (!input || !dropdown) return;

  const doSearch = debounce(async (q) => {
    if (!q) { dropdown.classList.remove('open'); return; }
    try {
      const data = await api.searchStocks(q);
      if (data.results?.length) {
        dropdown.innerHTML = data.results.map(s => `
          <div class="dropdown-item" onclick="window.location.href='stock.html?symbol=${encodeURIComponent(s.symbol)}'">
            ${stockAvatar(s.symbol.replace('.NS',''))}
            <span class="symbol">${s.symbol.replace('.NS','')}</span>
            <span class="name">${s.name}</span>
          </div>`).join('');
        dropdown.classList.add('open');
      }
    } catch {}
  }, 300);

  input.addEventListener('input', () => doSearch(input.value.trim()));
  document.addEventListener('click', e => {
    if (!e.target.closest('#nav-search-input') && !e.target.closest('#nav-search-dropdown'))
      dropdown.classList.remove('open');
  });
}

// ── Utils ─────────────────────────────────────────────────────────────
function capColorClass(cat) {
  if (!cat) return 'badge-neutral';
  if (cat.includes('Large')) return 'badge-blue';
  if (cat.includes('Mid'))   return 'badge-purple';
  return 'badge-yellow';
}

function showLoading(loading) {
  document.getElementById('loading-state').style.display = loading ? 'flex' : 'none';
  document.getElementById('stock-content').style.display = loading ? 'none' : 'block';
  document.getElementById('error-state').style.display = 'none';
}

function showError(msg) {
  document.getElementById('loading-state').style.display = 'none';
  document.getElementById('stock-content').style.display = 'none';
  document.getElementById('error-state').style.display = 'block';
  document.getElementById('error-msg').textContent = msg;
}
