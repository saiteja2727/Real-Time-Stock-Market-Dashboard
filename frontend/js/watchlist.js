/* watchlist.js */

const session = getSessionId();

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  loadWatchlist();

  const input = document.getElementById('add-symbol-input');
  input?.addEventListener('keydown', e => { if (e.key === 'Enter') addStock(); });
});

async function loadWatchlist() {
  const body = document.getElementById('watchlist-body');
  try {
    const data = await api.getWatchlist(session);
    const items = data.watchlist || [];
    if (!items.length) {
      body.innerHTML = `<div class="empty-watchlist">
        <p style="font-size:2rem;margin-bottom:.75rem;">📋</p>
        <p>Your watchlist is empty.</p>
        <p style="font-size:.85rem;margin-top:.5rem;color:var(--text-muted)">Search any stock on the dashboard and click "Watchlist" to add.</p>
      </div>`;
      return;
    }

    body.innerHTML = items.map(item => renderWLRow(item)).join('');

    // Show compare link if 2+
    if (items.length >= 2) {
      const btn = document.getElementById('compare-selected-btn');
      if (btn) {
        btn.style.display = 'flex';
        const syms = items.map(i => i.symbol?.replace('.NS','').replace('.BO','')).join(',');
        btn.href = `compare.html#${syms}`;
        btn.onclick = (e) => { e.preventDefault(); window.location.href = `compare.html`; };
      }
    }
  } catch (e) {
    body.innerHTML = `<div class="empty-watchlist"><p>Failed to load watchlist: ${e.message}</p></div>`;
  }
}

function renderWLRow(item) {
  const s = item.stock || {};
  const sym = s.symbol?.replace('.NS','').replace('.BO','') || item.symbol?.replace('.NS','') || '';
  const price = parseFloat(s.current_price || 0);
  const change = parseFloat(s.change_percent || 0);
  const cls = change >= 0 ? 'text-green' : 'text-red';
  const arrow = change >= 0 ? '▲' : '▼';

  const colors = ['linear-gradient(135deg,#3b82f6,#8b5cf6)', 'linear-gradient(135deg,#10b981,#06b6d4)', 'linear-gradient(135deg,#f59e0b,#ef4444)','linear-gradient(135deg,#8b5cf6,#ec4899)'];
  const bg = colors[sym.charCodeAt(0) % colors.length];

  return `<div class="wl-row" onclick="goToStock('${s.symbol || item.symbol}')">
    <div class="stock-avatar" style="background:${bg};width:36px;height:36px;font-size:.75rem;border-radius:8px;">${sym.slice(0,2)}</div>
    <div>
      <div style="font-weight:700;font-size:.9rem;">${sym}</div>
      <div style="font-size:.75rem;color:var(--text-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:180px;">${s.name || ''}</div>
    </div>
    <div style="font-weight:700;">₹${price.toLocaleString('en-IN',{maximumFractionDigits:2})}</div>
    <div class="${cls} fw-700">${arrow} ${Math.abs(change).toFixed(2)}%</div>
    <div style="font-size:.85rem;">${formatINR(s.market_cap)}</div>
    <div style="font-size:.85rem;">${s.pe_ratio ? parseFloat(s.pe_ratio).toFixed(1)+'x' : '—'}</div>
    <div><span class="badge badge-purple" style="font-size:.7rem;">${s.sector || '—'}</span></div>
    <button class="btn btn-ghost btn-sm" style="color:var(--red);font-size:.9rem;" onclick="removeStock(event, '${item.symbol || sym}')">✕</button>
  </div>`;
}

function goToStock(symbol) {
  window.location.href = `stock.html?symbol=${encodeURIComponent(symbol)}`;
}

async function addStock() {
  const input = document.getElementById('add-symbol-input');
  const sym = input?.value?.trim().toUpperCase();
  if (!sym) { showToast('Enter a stock symbol', 'warning'); return; }
  try {
    await api.addToWatchlist(session, sym);
    showToast(`${sym} added to watchlist`, 'success');
    input.value = '';
    await loadWatchlist();
  } catch (e) { showToast('Failed to add: ' + e.message, 'error'); }
}

async function removeStock(e, symbol) {
  e.stopPropagation();
  const sym = symbol.toUpperCase();
  try {
    await api.removeFromWatchlist(session, sym);
    showToast(`${sym.replace('.NS','')} removed`, 'info');
    await loadWatchlist();
  } catch (e) { showToast('Remove failed', 'error'); }
}
