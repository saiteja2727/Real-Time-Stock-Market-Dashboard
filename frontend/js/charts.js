/* ================================================================
   charts.js — Chart.js powered visualizations
   ================================================================ */

// ── Price Chart ─────────────────────────────────────────────────────
let priceChartInstance = null;

function renderPriceChart(canvasId, historyData) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || !historyData?.length) return;

  if (priceChartInstance) { priceChartInstance.destroy(); priceChartInstance = null; }

  const labels = historyData.map(d => d.date);
  const prices = historyData.map(d => d.close);
  const first = prices[0], last = prices[prices.length - 1];
  const isUp = last >= first;
  const color = isUp ? '#10b981' : '#ef4444';
  const gradientStart = isUp ? 'rgba(16,185,129,0.25)' : 'rgba(239,68,68,0.25)';

  const gradient = ctx.getContext('2d').createLinearGradient(0, 0, 0, ctx.height || 280);
  gradient.addColorStop(0, gradientStart);
  gradient.addColorStop(1, 'rgba(0,0,0,0)');

  priceChartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Close Price',
        data: prices,
        borderColor: color,
        borderWidth: 2,
        fill: true,
        backgroundColor: gradient,
        tension: 0.3,
        pointRadius: 0,
        pointHoverRadius: 5,
        pointHoverBackgroundColor: color,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#111827',
          borderColor: '#1e2d4d',
          borderWidth: 1,
          titleColor: '#94a3b8',
          bodyColor: '#f1f5f9',
          callbacks: {
            label: (ctx) => ` ₹${Number(ctx.parsed.y).toLocaleString('en-IN', { minimumFractionDigits: 2 })}`,
          },
        },
      },
      scales: {
        x: {
          grid: { color: 'rgba(148,163,184,0.05)', drawBorder: false },
          ticks: { color: '#64748b', maxTicksLimit: 8, maxRotation: 0, font: { size: 11 } },
        },
        y: {
          position: 'right',
          grid: { color: 'rgba(148,163,184,0.05)', drawBorder: false },
          ticks: {
            color: '#64748b',
            font: { size: 11 },
            callback: (v) => `₹${Number(v).toLocaleString('en-IN', { maximumFractionDigits: 0 })}`,
          },
        },
      },
    },
  });
}

// ── Revenue / Profit Bar Chart ──────────────────────────────────────
let finChartInstance = null;

function renderFinancialChart(canvasId, financials) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || !financials?.length) return;

  if (finChartInstance) { finChartInstance.destroy(); finChartInstance = null; }

  const sorted = [...financials].sort((a, b) => a.fiscal_year - b.fiscal_year);
  const labels = sorted.map(d => `FY${d.fiscal_year}`);
  const revenue = sorted.map(d => d.revenue ? d.revenue / 1e7 : 0);
  const netIncome = sorted.map(d => d.net_income ? d.net_income / 1e7 : 0);

  finChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        {
          label: 'Revenue (₹ Cr)',
          data: revenue,
          backgroundColor: 'rgba(59,130,246,0.7)',
          borderColor: '#3b82f6',
          borderWidth: 1,
          borderRadius: 6,
        },
        {
          label: 'Net Profit (₹ Cr)',
          data: netIncome,
          backgroundColor: 'rgba(16,185,129,0.7)',
          borderColor: '#10b981',
          borderWidth: 1,
          borderRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: { color: '#94a3b8', font: { size: 12 }, boxWidth: 12, padding: 16 },
        },
        tooltip: {
          backgroundColor: '#111827',
          borderColor: '#1e2d4d',
          borderWidth: 1,
          titleColor: '#94a3b8',
          bodyColor: '#f1f5f9',
          callbacks: {
            label: (ctx) => ` ₹${Number(ctx.parsed.y).toFixed(0)} Cr`,
          },
        },
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { color: '#64748b', font: { size: 11 } },
        },
        y: {
          grid: { color: 'rgba(148,163,184,0.05)' },
          ticks: {
            color: '#64748b',
            font: { size: 11 },
            callback: (v) => `₹${Number(v).toFixed(0)} Cr`,
          },
        },
      },
    },
  });
}

// ── Sentiment Doughnut ──────────────────────────────────────────────
let sentimentChartInstance = null;

function renderSentimentChart(canvasId, sentiment) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  if (sentimentChartInstance) { sentimentChartInstance.destroy(); sentimentChartInstance = null; }

  const pos = sentiment.positive_count || 1;
  const neg = sentiment.negative_count || 1;
  const neu = sentiment.neutral_count || 1;

  sentimentChartInstance = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Positive', 'Negative', 'Neutral'],
      datasets: [{
        data: [pos, neg, neu],
        backgroundColor: ['rgba(16,185,129,0.85)', 'rgba(239,68,68,0.85)', 'rgba(245,158,11,0.8)'],
        borderColor: ['#10b981', '#ef4444', '#f59e0b'],
        borderWidth: 2,
        hoverOffset: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '72%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: { color: '#94a3b8', font: { size: 11 }, boxWidth: 10, padding: 12 },
        },
        tooltip: {
          backgroundColor: '#111827',
          borderColor: '#1e2d4d',
          borderWidth: 1,
          titleColor: '#94a3b8',
          bodyColor: '#f1f5f9',
        },
      },
    },
  });
}

// ── Radar Comparison Chart ──────────────────────────────────────────
let radarChartInstance = null;

function renderRadarChart(canvasId, stocksData) {
  const ctx = document.getElementById(canvasId);
  if (!ctx || !stocksData?.length) return;

  if (radarChartInstance) { radarChartInstance.destroy(); radarChartInstance = null; }

  const labels = ['PE Score', 'ROE', 'Net Margin', 'Revenue Growth', 'Debt Safety'];

  const colors = [
    { border: '#3b82f6', bg: 'rgba(59,130,246,0.1)' },
    { border: '#10b981', bg: 'rgba(16,185,129,0.1)' },
    { border: '#f59e0b', bg: 'rgba(245,158,11,0.1)' },
    { border: '#8b5cf6', bg: 'rgba(139,92,246,0.1)' },
    { border: '#ef4444', bg: 'rgba(239,68,68,0.1)' },
  ];

  const datasets = stocksData.map((stock, i) => {
    const pe = stock.pe_ratio ? Math.max(0, 100 - stock.pe_ratio) : 50;
    const roe = stock.roe ? Math.min(100, stock.roe * 500) : 50;
    const nm = stock.net_margin ? Math.min(100, stock.net_margin * 500) : 50;
    const growth = 60;
    const debt = stock.debt_to_equity ? Math.max(0, 100 - stock.debt_to_equity * 25) : 60;

    return {
      label: stock.symbol?.replace('.NS','') || `Stock ${i+1}`,
      data: [pe, roe, nm, growth, debt],
      borderColor: colors[i % colors.length].border,
      backgroundColor: colors[i % colors.length].bg,
      borderWidth: 2,
      pointBackgroundColor: colors[i % colors.length].border,
      pointRadius: 4,
    };
  });

  radarChartInstance = new Chart(ctx, {
    type: 'radar',
    data: { labels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: { color: '#94a3b8', font: { size: 12 }, boxWidth: 12, padding: 16 },
        },
      },
      scales: {
        r: {
          min: 0,
          max: 100,
          grid: { color: 'rgba(148,163,184,0.1)' },
          angleLines: { color: 'rgba(148,163,184,0.1)' },
          pointLabels: { color: '#94a3b8', font: { size: 11 } },
          ticks: { display: false },
        },
      },
    },
  });
}

// ── Score ring animates on demand ─────────────────────────────────
function animateScore(elementId, score, maxScore = 100) {
  const el = document.getElementById(elementId);
  if (!el) return;
  let current = 0;
  const target = Math.round(score);
  const step = Math.ceil(target / 40);
  const timer = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = current;
    if (current >= target) clearInterval(timer);
  }, 25);
}
