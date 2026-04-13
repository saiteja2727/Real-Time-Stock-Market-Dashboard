/* ================================================================
   dashboard.js — Home page logic
   ================================================================ */

const POPULAR = ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK', 'WIPRO', 'BAJFINANCE', 'MARUTI', 'SBIN', 'ITC'];

document.addEventListener('DOMContentLoaded', async () => {
  initTheme();
  initSearch('hero-search-input', 'hero-search-dropdown');
  initSearch('nav-search-input', 'nav-search-dropdown');
  renderPopularChips();
  await Promise.all([loadGainers(), loadLosers(), loadMarketNews()]);
  loadTicker();
});

// ── Popular Stock Chips ──────────────────────────────────────────────
function renderPopularChips() {
  const el = document.getElementById('popular-chips');
  if (!el) return;
  el.innerHTML = POPULAR.map(sym =>
    `<span class="stock-chip" onclick="goToStock('${sym}')">${sym}</span>`
  ).join('');
}

function goToStock(symbol) {
  window.location.href = `stock.html?symbol=${encodeURIComponent(symbol)}`;
}

// ── Search ───────────────────────────────────────────────────────────
function initSearch(inputId, dropdownId) {
  const input = document.getElementById(inputId);
  const dropdown = document.getElementById(dropdownId);
  if (!input || !dropdown) return;

  const doSearch = debounce(async (q) => {
    if (!q || q.length < 1) { dropdown.classList.remove('open'); return; }
    try {
      const data = await api.searchStocks(q);
      if (data.results?.length) {
        dropdown.innerHTML = data.results.map(s => `
          <div class="dropdown-item" onclick="goToStock('${s.symbol}')">
            ${stockAvatar(s.symbol.replace('.NS','').replace('.BO',''))}
            <span class="symbol">${s.symbol.replace('.NS','').replace('.BO','')}</span>
            <span class="name">${s.name}</span>
            <span class="badge badge-blue sector-badge">${s.sector || ''}</span>
          </div>
        `).join('');
        dropdown.classList.add('open');
      } else {
        dropdown.innerHTML = '<div class="dropdown-item"><span class="name" style="color:var(--text-muted)">No results found</span></div>';
        dropdown.classList.add('open');
      }
    } catch (e) {
      dropdown.classList.remove('open');
    }
  }, 300);

  input.addEventListener('input', () => doSearch(input.value.trim()));
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && input.value.trim()) {
      dropdown.classList.remove('open');
      goToStock(input.value.trim().toUpperCase());
    }
  });
  document.addEventListener('click', (e) => {
    if (!e.target.closest(`#${inputId}`) && !e.target.closest(`#${dropdownId}`))
      dropdown.classList.remove('open');
  });
}

function heroSearch() {
  const q = document.getElementById('hero-search-input').value.trim();
  if (q) goToStock(q.toUpperCase());
}

// ── Top Gainers ──────────────────────────────────────────────────────
async function loadGainers() {
  const grid = document.getElementById('gainers-grid');
  try {
    const data = await api.getTopGainers(8);
    grid.innerHTML = data.data.map(s => renderMoverCard(s, true)).join('');
  } catch {
    grid.innerHTML = '<p style="color:var(--text-muted);font-size:.85rem;padding:.5rem">Unable to load gainers</p>';
  }
}

async function loadLosers() {
  const grid = document.getElementById('losers-grid');
  try {
    const data = await api.getTopLosers(8);
    grid.innerHTML = data.data.map(s => renderMoverCard(s, false)).join('');
  } catch {
    grid.innerHTML = '<p style="color:var(--text-muted);font-size:.85rem;padding:.5rem">Unable to load losers</p>';
  }
}

function renderMoverCard(s, isGainer) {
  const sym = s.symbol.replace('.NS','').replace('.BO','');
  const chg = parseFloat(s.change_percent || 0);
  const cls = chg >= 0 ? 'change-positive' : 'change-negative';
  const arrow = chg >= 0 ? '▲' : '▼';
  return `
    <a class="stock-mover-card" href="stock.html?symbol=${encodeURIComponent(s.symbol)}" onclick="return true">
      ${stockAvatar(sym)}
      <div class="stock-mover-info">
        <div class="stock-mover-symbol">${sym}</div>
        <div class="stock-mover-name truncate">${s.name || sym}</div>
      </div>
      <div class="stock-mover-right">
        <div class="stock-price">₹${Number(s.current_price).toLocaleString('en-IN', {maximumFractionDigits:2})}</div>
        <div class="change-pct ${cls}">${arrow} ${Math.abs(chg).toFixed(2)}%</div>
      </div>
    </a>`;
}

// ── Market News ──────────────────────────────────────────────────────
async function loadMarketNews() {
  const grid = document.getElementById('market-news-grid');
  try {
    const data = await api.getMarketNews(9);
    grid.innerHTML = data.news.map(n => renderNewsCard(n)).join('');
  } catch {
    grid.innerHTML = '<p style="color:var(--text-muted);font-size:.85rem;padding:.5rem">Unable to load news</p>';
  }
}

function renderNewsCard(n) {
  const sentMap = { Positive: 'green', Negative: 'red', Neutral: 'yellow' };
  const color = sentMap[n.sentiment] || 'yellow';
  const badgeMap = { Positive: 'badge-green', Negative: 'badge-red', Neutral: 'badge-yellow' };
  return `
    <a class="news-article-card" href="${n.url || '#'}" target="_blank" rel="noopener">
      <div class="flex-between">
        <span class="badge ${badgeMap[n.sentiment] || 'badge-neutral'}">${n.sentiment}</span>
        <span class="badge badge-neutral">${n.category || 'Market'}</span>
      </div>
      <p class="news-title">${n.title}</p>
      <div class="news-meta">
        <span>${n.source || 'News'}</span>
        <span>${relativeTime(n.published_at)}</span>
      </div>
    </a>`;
}

// ── Market Ticker ─────────────────────────────────────────────────────
async function loadTicker() {
  try {
    const [gainers, losers] = await Promise.all([api.getTopGainers(6), api.getTopLosers(6)]);
    const all = [...(gainers.data || []), ...(losers.data || [])];
    if (!all.length) return;

    const track = document.getElementById('ticker-track');
    const makeItems = () => all.map(s => {
      const sym = s.symbol.replace('.NS','').replace('.BO','');
      const chg = parseFloat(s.change_percent || 0);
      const cls = chg >= 0 ? 'text-green' : 'text-red';
      return `<span class="ticker-item">
        <span class="ticker-sym">${sym}</span>
        <span>₹${Number(s.current_price).toLocaleString('en-IN',{maximumFractionDigits:2})}</span>
        <span class="${cls}">${chg >= 0 ? '▲' : '▼'} ${Math.abs(chg).toFixed(2)}%</span>
      </span>`;
    }).join('');

    // Duplicate for seamless loop
    track.innerHTML = makeItems() + makeItems();
  } catch { /* Keep placeholder */ }
}
