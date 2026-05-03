/* ============================================================
   app.js — US vs India YouTube Trending Dashboard
   Plotly.js interactive comparative charts
   ============================================================ */

// ── Shared Plotly theme — warm parchment ─────────────────────
const PLOT_BG  = '#f0ebe0';
const PAPER_BG = '#f2ede3';
const AXIS_COL = '#b8b0a0';
const GRID_COL = '#ddd8ce';
const TEXT_COL = '#6b6055';
const FIRA     = "'Fira Code', monospace";

// Country colours — India: deep red, US: navy blue
const C_COLORS = { India: '#b91c1c', US: '#1e3a8a' };
const COUNTRIES = ['India', 'US'];

const BASE_LAYOUT = {
  paper_bgcolor: PAPER_BG,
  plot_bgcolor:  PLOT_BG,
  font:   { family: FIRA, color: TEXT_COL, size: 11 },
  margin: { t: 24, r: 24, b: 48, l: 24, pad: 4 },
  hoverlabel: {
    bgcolor: '#1a1710', bordercolor: '#b91c1c',
    font: { family: FIRA, color: '#f2ede3', size: 11 },
  },
  xaxis: { gridcolor: GRID_COL, linecolor: AXIS_COL,
           tickcolor: AXIS_COL, tickfont: { size: 10 }, zerolinecolor: AXIS_COL },
  yaxis: { gridcolor: GRID_COL, linecolor: AXIS_COL,
           tickcolor: AXIS_COL, tickfont: { size: 10 }, zerolinecolor: AXIS_COL },
  showlegend: true,
  legend: { font: { family: FIRA, color: TEXT_COL, size: 10 },
            bgcolor: PAPER_BG, bordercolor: GRID_COL, borderwidth: 1 },
};

const CONFIG = {
  responsive: true, displaylogo: false,
  modeBarButtonsToRemove: ['lasso2d','select2d','toImage'],
};

// ── Placeholder ───────────────────────────────────────────────
function renderPlaceholder(el) {
  const ph = document.createElement('div');
  ph.className = 'chart-placeholder';
  ph.innerHTML = `Chart data not yet exported<br/><code>python main.py</code>`;
  el.parentElement.replaceChild(ph, el);
}

// ── Chart renderers ───────────────────────────────────────────

// Grouped horizontal bars — one trace per country
function renderGroupedHBar(el, data, xKey, yKey) {
  // Build union of all y labels across countries
  const allY = [...new Set(COUNTRIES.flatMap(c => (data[c]?.[yKey] || [])))];

  const traces = COUNTRIES.filter(c => data[c]).map(c => {
    const sub = data[c];
    // Align values to allY order
    const vals = allY.map(label => {
      const idx = sub[yKey].indexOf(label);
      return idx >= 0 ? sub[xKey][idx] : 0;
    });
    return {
      type: 'bar', orientation: 'h', name: c,
      x: vals, y: allY,
      marker: { color: C_COLORS[c] },
      hovertemplate: `<b>${c}</b><br>%{y}<br>%{x:,}<extra></extra>`,
    };
  });

  Plotly.newPlot(el, traces, {
    ...BASE_LAYOUT, barmode: 'group',
    margin: { ...BASE_LAYOUT.margin, l: 170 },
    xaxis: { ...BASE_LAYOUT.xaxis, tickformat: '~s' },
    yaxis: { ...BASE_LAYOUT.yaxis, automargin: true, tickfont: { size: 9.5 } },
  }, CONFIG);
}

// Grouped vertical bars — one trace per country
function renderGroupedVBar(el, data, xKey, yKey, sorter) {
  const traces = COUNTRIES.filter(c => data[c]).map(c => {
    const sub = data[c];
    let pairs = sub[xKey].map((x, i) => ({ x, y: sub[yKey][i] }));
    if (sorter) pairs = pairs.sort((a, b) => sorter.indexOf(a.x) - sorter.indexOf(b.x));
    return {
      type: 'bar', name: c,
      x: pairs.map(p => p.x), y: pairs.map(p => p.y),
      marker: { color: C_COLORS[c] },
      hovertemplate: `<b>${c}</b><br>%{x}: %{y:,}<extra></extra>`,
    };
  });

  Plotly.newPlot(el, traces, {
    ...BASE_LAYOUT, barmode: 'group',
    xaxis: { ...BASE_LAYOUT.xaxis },
    yaxis: { ...BASE_LAYOUT.yaxis, tickformat: '~s' },
  }, CONFIG);
}

// Dual-line chart — one line per country
function renderDualLine(el, data, xKey, yKey) {
  const traces = COUNTRIES.filter(c => data[c]).map(c => {
    const sub  = data[c];
    const pairs = sub[xKey].map((x, i) => ({ x, y: sub[yKey][i] }))
                            .sort((a, b) => a.x - b.x);
    return {
      type: 'scatter', mode: 'lines+markers', name: c,
      x: pairs.map(p => p.x), y: pairs.map(p => p.y),
      line:   { color: C_COLORS[c], width: 2 },
      marker: { color: C_COLORS[c], size: 5 },
      fill: 'tozeroy',
      fillcolor: C_COLORS[c].replace(')', ', 0.08)').replace('rgb', 'rgba'),
      hovertemplate: `<b>${c}</b><br>Hour %{x}:00 UTC<br>%{y:,} videos<extra></extra>`,
    };
  });

  Plotly.newPlot(el, traces, {
    ...BASE_LAYOUT,
    xaxis: { ...BASE_LAYOUT.xaxis, dtick: 2, ticksuffix: ':00' },
    yaxis: { ...BASE_LAYOUT.yaxis, tickformat: '~s' },
  }, CONFIG);
}

// Scatter — coloured by category, shaped by country
function renderScatter(el, data) {
  const views   = data['view_count'];
  const likes   = data['likes'];
  const cats    = data['category_name'];
  const country = data['country'];

  // Group by country + category
  const groups = {};
  cats.forEach((cat, i) => {
    const key = `${country[i]}|${cat}`;
    if (!groups[key]) groups[key] = { x: [], y: [], country: country[i], cat };
    groups[key].x.push(views[i]);
    groups[key].y.push(likes[i]);
  });

  const traces = Object.entries(groups).map(([key, g]) => ({
    type: 'scatter', mode: 'markers',
    name: `${g.country} · ${g.cat}`,
    x: g.x, y: g.y,
    marker: {
      color: C_COLORS[g.country],
      symbol: g.country === 'India' ? 'circle' : 'diamond',
      size: 4, opacity: 0.4,
    },
    hovertemplate:
      `<b>${g.country}</b> · ${g.cat}<br>Views: %{x:,.0f}<br>Likes: %{y:,.0f}<extra></extra>`,
    legendgroup: g.country,
    showlegend: false,
  }));

  // Add legend-only traces per country
  COUNTRIES.forEach(c => traces.push({
    type: 'scatter', mode: 'markers', name: c,
    x: [null], y: [null],
    marker: { color: C_COLORS[c], size: 8,
              symbol: c === 'India' ? 'circle' : 'diamond' },
    legendgroup: c,
  }));

  Plotly.newPlot(el, traces, {
    ...BASE_LAYOUT,
    xaxis: { ...BASE_LAYOUT.xaxis, title: { text: 'View Count', font: { size: 10.5 } }, tickformat: '~s' },
    yaxis: { ...BASE_LAYOUT.yaxis, title: { text: 'Likes',      font: { size: 10.5 } }, tickformat: '~s' },
  }, CONFIG);
}

// ── Chart dispatcher ──────────────────────────────────────────
async function initChart(el) {
  const src  = el.dataset.src;
  const type = el.dataset.type;
  try {
    const res = await fetch(src);
    if (!res.ok) throw new Error(res.status);
    const data = await res.json();

    switch (type) {
      case 'grouped-hbar': {
        // If data-country attr is set, render only that country's data as a single bar
        const singleCountry = el.dataset.country;
        if (singleCountry && data[singleCountry]) {
          const sub = data[singleCountry];
          // Sort by x descending
          const pairs = sub[el.dataset.y].map((y, i) => ({ y, x: sub[el.dataset.x][i] }))
                                          .sort((a, b) => b.x - a.x);
          Plotly.newPlot(el, [{
            type: 'bar', orientation: 'h', name: singleCountry,
            x: pairs.map(p => p.x), y: pairs.map(p => p.y),
            marker: { color: C_COLORS[singleCountry] },
            hovertemplate: `<b>%{y}</b><br>%{x:,}<extra></extra>`,
          }], {
            ...BASE_LAYOUT,
            showlegend: false,
            margin: { ...BASE_LAYOUT.margin, l: 170 },
            xaxis: { ...BASE_LAYOUT.xaxis, tickformat: '~s' },
            yaxis: { ...BASE_LAYOUT.yaxis, automargin: true, tickfont: { size: 9.5 } },
          }, CONFIG);
        } else {
          renderGroupedHBar(el, data, el.dataset.x, el.dataset.y);
        }
        break;
      }
      case 'grouped-vbar': {
        const sorter = el.dataset.sortorder
          ? JSON.parse(el.dataset.sortorder) : null;
        renderGroupedVBar(el, data, el.dataset.x, el.dataset.y, sorter); break;
      }
      case 'dual-line':
        renderDualLine(el, data, el.dataset.x, el.dataset.y); break;
      case 'scatter':
        renderScatter(el, data); break;
    }
  } catch (_) {
    renderPlaceholder(el);
  }
}

// ── Nav ───────────────────────────────────────────────────────
const nav = document.getElementById('nav');
const allSections = document.querySelectorAll('section[id]');
const navLinks    = document.querySelectorAll('.nav-links a');

window.addEventListener('scroll', () => {
  nav.classList.toggle('raised', window.scrollY > 10);
  let cur = '';
  allSections.forEach(s => { if (window.scrollY >= s.offsetTop - 80) cur = s.id; });
  navLinks.forEach(a => a.classList.toggle('active', a.getAttribute('href') === `#${cur}`));
}, { passive: true });

// ── Scroll reveal ─────────────────────────────────────────────
const revealObs = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (!entry.isIntersecting) return;
    const siblings = [...entry.target.parentElement.querySelectorAll('.reveal')];
    entry.target.style.transitionDelay = `${siblings.indexOf(entry.target) * 80}ms`;
    entry.target.classList.add('visible');
    revealObs.unobserve(entry.target);
  });
}, { threshold: 0.08 });
document.querySelectorAll('.reveal').forEach(el => revealObs.observe(el));

// ── KPI counters ──────────────────────────────────────────────
function runCounter(el, target, ms = 1400) {
  const t0 = performance.now();
  const tick = now => {
    const p = Math.min((now - t0) / ms, 1);
    el.textContent = Math.round((1 - (1 - p) ** 3) * target).toLocaleString();
    if (p < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
const kpiObs = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (!e.isIntersecting) return;
    runCounter(e.target, +e.target.dataset.target);
    kpiObs.unobserve(e.target);
  });
}, { threshold: 0.6 });
document.querySelectorAll('.kpi-n[data-target]').forEach(el => kpiObs.observe(el));

// ── Lazy Plotly init ──────────────────────────────────────────
window.addEventListener('load', () => {
  if (typeof Plotly === 'undefined') return;
  const chartObs = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      chartObs.unobserve(entry.target);
      initChart(entry.target);
    });
  }, { threshold: 0.05 });
  document.querySelectorAll('.plotly-chart[data-src]').forEach(el => chartObs.observe(el));
});
