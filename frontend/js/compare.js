/* compare.js */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  runCompare();
});

async function runCompare() {
  const syms = ['sym1','sym2','sym3','sym4'].map(id => {
    const v = document.getElementById(id)?.value?.trim().toUpperCase();
    return v && !['HDFC (OPTIONAL)', 'INFY (OPTIONAL)'].includes(v) ? v : null;
  }).filter(Boolean);

  if (syms.length < 2) { showToast('Enter at least 2 stock symbols', 'warning'); return; }

  document.getElementById('compare-loading').style.display = 'block';
  document.getElementById('compare-result').style.display = 'none';

  try {
    const data = await api.compare(syms);
    renderCompare(data.comparison);
    document.getElementById('compare-result').style.display = 'block';
  } catch (e) {
    showToast('Comparison failed: ' + e.message, 'error');
  } finally {
    document.getElementById('compare-loading').style.display = 'none';
  }
}

function renderCompare(stocks) {
  const metrics = [
    { label: 'Current Price', fmt: s => `₹${Number(s.current_price||0).toLocaleString('en-IN',{maximumFractionDigits:2})}`, higher: true },
    { label: 'Change %',      fmt: s => `${Number(s.change_percent||0).toFixed(2)}%`, higher: true, color: true },
    { label: 'Market Cap',    fmt: s => formatINR(s.market_cap), higher: true },
    { label: 'Sector',        fmt: s => s.sector || '—', higher: null },
    { label: 'Cap Category',  fmt: s => s.market_cap_category || '—', higher: null },
    { label: 'P/E Ratio',     fmt: s => s.pe_ratio ? `${parseFloat(s.pe_ratio).toFixed(2)}x` : 'N/A', higher: false },
    { label: 'EPS',           fmt: s => s.eps ? `₹${parseFloat(s.eps).toFixed(2)}` : 'N/A', higher: true },
    { label: 'ROE',           fmt: s => s.roe ? `${(s.roe*100).toFixed(2)}%` : 'N/A', higher: true },
    { label: 'Net Margin',    fmt: s => s.net_margin ? `${(s.net_margin*100).toFixed(2)}%` : 'N/A', higher: true },
    { label: 'D/E Ratio',     fmt: s => s.debt_to_equity != null ? parseFloat(s.debt_to_equity).toFixed(2) : 'N/A', higher: false },
    { label: '52W High',      fmt: s => s.week_52_high ? `₹${Number(s.week_52_high).toLocaleString('en-IN',{maximumFractionDigits:2})}` : 'N/A', higher: null },
    { label: '52W Low',       fmt: s => s.week_52_low ? `₹${Number(s.week_52_low).toLocaleString('en-IN',{maximumFractionDigits:2})}` : 'N/A', higher: null },
    { label: 'Beta',          fmt: s => s.beta ? parseFloat(s.beta).toFixed(2) : 'N/A', higher: null },
    { label: 'Div. Yield',    fmt: s => s.dividend_yield ? `${(s.dividend_yield*100).toFixed(2)}%` : 'N/A', higher: true },
  ];

  const table = document.getElementById('compare-table');
  const symRow = `<thead><tr>
    <th style="min-width:120px;">Metric</th>
    ${stocks.map(s => {
      const sym = s.symbol?.replace('.NS','').replace('.BO','') || '';
      return `<th><a href="stock.html?symbol=${encodeURIComponent(s.symbol)}" style="color:var(--accent-light);">${sym}</a></th>`;
    }).join('')}
  </tr></thead>`;

  const bodyRows = metrics.map(m => {
    const vals = stocks.map(s => m.fmt(s));
    let bestIdx = -1;
    if (m.higher !== null) {
      const nums = stocks.map(s => parseFloat(m.fmt(s).replace(/[^0-9.-]/g,'')) || 0);
      bestIdx = m.higher ? nums.indexOf(Math.max(...nums)) : nums.indexOf(Math.min(...nums));
    }

    const cells = vals.map((v, i) => {
      let cls = '';
      let style = '';
      if (m.color) { style = parseFloat(v) >= 0 ? 'color:var(--green)' : 'color:var(--red)'; }
      if (i === bestIdx && m.higher !== null) cls = 'winner-cell';
      return `<td class="${cls}" style="${style}">${v}</td>`;
    }).join('');

    return `<tr><td style="color:var(--text-muted);font-size:.8rem;">${m.label}</td>${cells}</tr>`;
  }).join('');

  table.innerHTML = `${symRow}<tbody>${bodyRows}</tbody>`;

  // Radar chart
  renderRadarChart('radar-chart', stocks);
}

function clearCompare() {
  ['sym1','sym2','sym3','sym4'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
  document.getElementById('compare-result').style.display = 'none';
}
