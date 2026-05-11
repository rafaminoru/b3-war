"""Gera HTML autocontido com todos os dados B3 embutidos."""
import json
from pathlib import Path

SRC = Path(r"C:\Users\rmino\Documents\b3-war-bi\frontend\public\data\b3.json")
OUT = Path(r"C:\Users\rmino\Downloads\b3_war_bi.html")

data = json.loads(SRC.read_text(encoding="utf-8"))
data_js = json.dumps(data, ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>B3 War BI — Conflito Israel × Irã</title>
<script src="https://cdn.tailwindcss.com"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<style>
  .tab-btn.active {{ @apply bg-indigo-600 text-white; background:#4f46e5;color:#fff; }}
  body {{ font-family: system-ui,sans-serif; }}
  th {{ white-space:nowrap; }}
  .sortable {{ cursor:pointer;user-select:none; }}
  .sortable:hover {{ background:#f3f4f6; }}
  .badge-pos {{ color:#059669;font-weight:600; }}
  .badge-neg {{ color:#dc2626;font-weight:600; }}
  .badge-neu {{ color:#6b7280; }}
  tr:hover td {{ background:#f9fafb; }}
  .timeline-dot-critical {{ background:#dc2626; }}
  .timeline-dot-high {{ background:#f97316; }}
  .timeline-dot-medium {{ background:#eab308; }}
  .timeline-dot-low {{ background:#60a5fa; }}
  #chart-container {{ position:relative;height:380px; }}
</style>
</head>
<body class="bg-gray-50 min-h-screen">

<!-- NAV -->
<header class="bg-white border-b border-gray-200 sticky top-0 z-10 shadow-sm">
  <div class="max-w-7xl mx-auto px-4 py-3 flex items-center gap-6 flex-wrap">
    <div class="font-bold text-indigo-700 text-lg flex items-center gap-2">
      📊 B3 War BI
    </div>
    <nav class="flex gap-1">
      <button onclick="showTab('dashboard')" id="tab-dashboard"
        class="tab-btn px-4 py-1.5 rounded-lg text-sm font-medium transition-colors active">
        Dashboard
      </button>
      <button onclick="showTab('war')" id="tab-war"
        class="tab-btn px-4 py-1.5 rounded-lg text-sm font-medium transition-colors text-gray-600 hover:bg-gray-100">
        Impacto Guerra
      </button>
    </nav>
    <span class="ml-auto text-xs text-gray-400 hidden sm:block">
      B3 via Yahoo Finance · Conflito Israel × Irã 2025-26
    </span>
  </div>
</header>

<!-- DASHBOARD TAB -->
<div id="tab-content-dashboard" class="max-w-7xl mx-auto px-4 py-6">
  <h1 class="text-2xl font-bold text-gray-900 mb-1">Painel B3 — Preços Mensais</h1>
  <p class="text-sm text-gray-500 mb-5" id="subtitle"></p>

  <!-- Date selector -->
  <div class="flex flex-wrap gap-2 mb-4" id="date-chips"></div>

  <!-- Search -->
  <div class="flex gap-3 mb-4 flex-wrap">
    <input id="search-input" type="text" placeholder="Buscar ticker ou setor…"
      class="border border-gray-300 rounded-lg px-3 py-1.5 text-sm flex-1 min-w-52 focus:outline-none focus:ring-2 focus:ring-indigo-400"
      oninput="renderTable()">
    <select id="sector-filter" onchange="renderTable()"
      class="border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400">
      <option value="">Todos os setores</option>
    </select>
  </div>

  <div class="grid grid-cols-1 xl:grid-cols-3 gap-6">
    <!-- Table -->
    <div class="xl:col-span-2 overflow-x-auto rounded-xl border border-gray-200 bg-white">
      <table class="min-w-full text-sm" id="stock-table">
        <thead class="bg-gray-50 text-gray-600 text-xs">
          <tr>
            <th class="sortable px-3 py-2.5 text-left" onclick="sortBy('ticker')">Ticker <span id="s-ticker"></span></th>
            <th class="sortable px-3 py-2.5 text-left" onclick="sortBy('sector')">Setor <span id="s-sector"></span></th>
            <th class="sortable px-3 py-2.5 text-right" onclick="sortBy('open')">Abertura <span id="s-open"></span></th>
            <th class="sortable px-3 py-2.5 text-right" onclick="sortBy('high')">Máxima <span id="s-high"></span></th>
            <th class="sortable px-3 py-2.5 text-right" onclick="sortBy('low')">Mínima <span id="s-low"></span></th>
            <th class="sortable px-3 py-2.5 text-right" onclick="sortBy('close')">Fechamento <span id="s-close"></span></th>
            <th class="sortable px-3 py-2.5 text-right" onclick="sortBy('change_pct')">Var% dia <span id="s-change_pct"></span></th>
            <th class="sortable px-3 py-2.5 text-right" onclick="sortBy('max_drop')">Pior Var% <span id="s-max_drop"></span></th>
          </tr>
        </thead>
        <tbody id="table-body" class="divide-y divide-gray-100"></tbody>
      </table>
    </div>

    <!-- Ranking -->
    <div class="bg-white rounded-xl border border-gray-200 p-5">
      <div class="flex items-center justify-between mb-3">
        <h3 class="font-semibold text-gray-700 flex items-center gap-1.5">📉 Top 10 Maiores Quedas</h3>
        <div class="flex gap-1">
          <button onclick="setRankMode('period')" id="rank-period"
            class="px-2 py-0.5 rounded-full text-xs font-medium border border-indigo-600 bg-indigo-600 text-white">
            Período
          </button>
          <button onclick="setRankMode('date')" id="rank-date"
            class="px-2 py-0.5 rounded-full text-xs font-medium border border-gray-300 text-gray-600">
            Data
          </button>
        </div>
      </div>
      <ol id="ranking-list" class="space-y-2 text-sm"></ol>
    </div>
  </div>
</div>

<!-- WAR TAB -->
<div id="tab-content-war" class="max-w-7xl mx-auto px-4 py-6 hidden">
  <h1 class="text-2xl font-bold text-gray-900 mb-1">Impacto do Conflito Israel × Irã nas Ações B3</h1>
  <p class="text-sm text-gray-500 mb-6">Análise das maiores quedas e correlação com eventos do conflito · Dez/25 – Abr/26</p>

  <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
    <!-- Timeline -->
    <div class="bg-white rounded-xl border border-gray-200 p-5">
      <h3 class="font-semibold text-gray-700 mb-4 flex items-center gap-2">🎯 Linha do Tempo — Conflito 2025-26</h3>
      <div class="relative pl-6">
        <div class="absolute left-2 top-0 bottom-0 w-0.5 bg-gray-200"></div>
        <ol id="timeline-list" class="space-y-4"></ol>
      </div>
    </div>

    <!-- Sector impact -->
    <div class="bg-white rounded-xl border border-gray-200 p-5">
      <h3 class="font-semibold text-gray-700 mb-4">📊 Impacto Médio por Setor (Pior Var%)</h3>
      <ul id="sector-impact" class="space-y-3 text-sm"></ul>
    </div>
  </div>

  <!-- Chart -->
  <div class="bg-white rounded-xl border border-gray-200 p-5 mb-6">
    <div class="flex items-center justify-between mb-3 flex-wrap gap-2">
      <h3 class="font-semibold text-gray-700">📈 Top 5 Maiores Quedas — Evolução Comparada (Base 100)</h3>
    </div>
    <p class="text-xs text-gray-400 mb-3">Base 100 = Dez/25. Linhas verticais vermelhas = eventos críticos do conflito.</p>
    <div id="chart-container"><canvas id="myChart"></canvas></div>
  </div>

  <!-- Full drop ranking on war page -->
  <div class="bg-white rounded-xl border border-gray-200 p-5">
    <h3 class="font-semibold text-gray-700 mb-4">🏆 Ranking Completo — Pior Variação no Período</h3>
    <ol id="war-ranking" class="space-y-2 text-sm"></ol>
  </div>
</div>

<script>
const B3 = {data_js};

const DATE_LABELS = {{
  "2025-12-30":"Dez/25","2026-01-30":"Jan/26",
  "2026-02-27":"Fev/26","2026-03-02":"Mar/26","2026-04-10":"Abr/26"
}};

const SECTORS = [...new Set(Object.values(B3.data).map(d=>d.sector))].sort();
let currentDate = B3.dates[B3.dates.length-1];
let sortKey = 'change_pct', sortAsc = true;
let rankMode = 'period';
let chartInstance = null;

function fmtBRL(v) {{
  if(v==null) return '—';
  return 'R$ '+Number(v).toLocaleString('pt-BR',{{minimumFractionDigits:2,maximumFractionDigits:2}});
}}
function fmtPct(v) {{
  if(v==null) return '—';
  return (v>=0?'+':'')+Number(v).toFixed(2)+'%';
}}
function fmtDate(iso) {{
  const [y,m,d]=iso.split('-'); return `${{d}}/${{m}}/${{y}}`;
}}
function pctClass(v) {{
  if(v==null) return 'badge-neu';
  if(v<=-5) return 'badge-neg font-black';
  if(v<0) return 'badge-neg';
  if(v>0) return 'badge-pos';
  return 'badge-neu';
}}

// Populate sector filter
const sel = document.getElementById('sector-filter');
SECTORS.forEach(s=>{{ const o=document.createElement('option'); o.value=s; o.textContent=s; sel.appendChild(o); }});

// Subtitle
function updateSubtitle() {{
  const withData = B3.tickers.filter(t=>B3.data[t]?.records?.length>0).length;
  document.getElementById('subtitle').textContent =
    `${{withData}}/${{B3.tickers.length}} ações com dados · ${{B3.dates.map(d=>DATE_LABELS[d]||d).join(' · ')}}`;
}}

// Date chips
function renderDateChips() {{
  const el = document.getElementById('date-chips');
  el.innerHTML = B3.dates.map(d=>
    `<button onclick="selectDate('${{d}}')" id="chip-${{d}}"
      class="px-3 py-1 rounded-full text-xs font-medium border transition-colors cursor-pointer ${{
        d===currentDate?'bg-indigo-600 text-white border-indigo-600':'bg-white text-gray-600 border-gray-300 hover:border-indigo-400'
      }}">${{DATE_LABELS[d]||d}}</button>`
  ).join('');
}}

function selectDate(d) {{
  currentDate=d;
  renderDateChips();
  renderTable();
  renderRanking();
}}

// Sort
function sortBy(key) {{
  if(sortKey===key) sortAsc=!sortAsc;
  else {{ sortKey=key; sortAsc=true; }}
  ['ticker','sector','open','high','low','close','change_pct','max_drop'].forEach(k=>{{
    document.getElementById('s-'+k).textContent='';
  }});
  document.getElementById('s-'+sortKey).textContent = sortAsc?' ▲':' ▼';
  renderTable();
}}

function getRows() {{
  return B3.tickers
    .filter(t=>B3.data[t]?.records?.length>0)
    .map(t=>{{
      const rec = B3.data[t].records.find(r=>r.date===currentDate)||null;
      return {{ticker:t, sector:B3.data[t].sector, max_drop:B3.data[t].max_drop, rec}};
    }});
}}

function renderTable() {{
  const q = document.getElementById('search-input').value.toLowerCase();
  const sf = document.getElementById('sector-filter').value;
  let rows = getRows().filter(r=>
    (!q || r.ticker.toLowerCase().includes(q) || r.sector.toLowerCase().includes(q)) &&
    (!sf || r.sector===sf)
  );
  rows.sort((a,b)=>{{
    let av,bv;
    if(sortKey==='ticker'){{av=a.ticker;bv=b.ticker;}}
    else if(sortKey==='sector'){{av=a.sector;bv=b.sector;}}
    else if(sortKey==='max_drop'){{av=a.max_drop??-Infinity;bv=b.max_drop??-Infinity;}}
    else{{av=a.rec?.[sortKey]??-Infinity;bv=b.rec?.[sortKey]??-Infinity;}}
    if(av<bv) return sortAsc?-1:1;
    if(av>bv) return sortAsc?1:-1;
    return 0;
  }});
  document.getElementById('table-body').innerHTML = rows.map(r=>{{
    const rec=r.rec;
    const pct=rec?.change_pct??null;
    const mp=r.max_drop;
    return `<tr>
      <td class="px-3 py-2 font-bold text-indigo-700">${{r.ticker}}</td>
      <td class="px-3 py-2"><span class="bg-indigo-100 text-indigo-700 text-xs px-2 py-0.5 rounded-full font-medium">${{r.sector}}</span></td>
      <td class="px-3 py-2 text-right font-mono text-gray-700">${{rec?fmtBRL(rec.open):'—'}}</td>
      <td class="px-3 py-2 text-right font-mono text-emerald-700">${{rec?fmtBRL(rec.high):'—'}}</td>
      <td class="px-3 py-2 text-right font-mono text-red-600">${{rec?fmtBRL(rec.low):'—'}}</td>
      <td class="px-3 py-2 text-right font-mono font-semibold">${{rec?fmtBRL(rec.close):'—'}}</td>
      <td class="px-3 py-2 text-right ${{pctClass(pct)}}">${{fmtPct(pct)}}</td>
      <td class="px-3 py-2 text-right ${{pctClass(mp)}}">${{fmtPct(mp)}}</td>
    </tr>`;
  }}).join('');
}}

// Ranking
function setRankMode(m) {{
  rankMode=m;
  document.getElementById('rank-period').className = m==='period'
    ?'px-2 py-0.5 rounded-full text-xs font-medium border border-indigo-600 bg-indigo-600 text-white'
    :'px-2 py-0.5 rounded-full text-xs font-medium border border-gray-300 text-gray-600';
  document.getElementById('rank-date').className = m==='date'
    ?'px-2 py-0.5 rounded-full text-xs font-medium border border-indigo-600 bg-indigo-600 text-white'
    :'px-2 py-0.5 rounded-full text-xs font-medium border border-gray-300 text-gray-600';
  renderRanking();
}}

function renderRanking() {{
  const rows = getRows().map(r=>{{
    const pct = rankMode==='period'
      ? r.max_drop
      : r.rec?.change_pct??null;
    return {{ticker:r.ticker,pct}};
  }}).filter(r=>r.pct!==null).sort((a,b)=>a.pct-b.pct).slice(0,10);

  document.getElementById('ranking-list').innerHTML = rows.map((r,i)=>{{
    const barW = Math.min(Math.abs(r.pct)*10,100);
    return `<li class="flex items-center gap-2">
      <span class="w-5 text-xs text-gray-400 text-right">${{i+1}}.</span>
      <span class="font-bold text-indigo-700 w-14">${{r.ticker}}</span>
      <div class="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
        <div class="bg-red-500 h-full rounded-full" style="width:${{barW}}%"></div>
      </div>
      <span class="${{pctClass(r.pct)}} w-16 text-right">${{fmtPct(r.pct)}}</span>
    </li>`;
  }}).join('');
}}

// WAR TAB
function renderTimeline() {{
  const events = [...B3.war_events].sort((a,b)=>a.date.localeCompare(b.date));
  const colors = {{critical:'bg-red-600',high:'bg-orange-500',medium:'bg-yellow-400',low:'bg-blue-400'}};
  const cardColors = {{
    critical:'bg-red-600 text-white',high:'bg-orange-500 text-white',
    medium:'bg-yellow-400 text-gray-900',low:'bg-blue-400 text-white'
  }};
  document.getElementById('timeline-list').innerHTML = events.map(ev=>
    `<li class="relative">
      <span class="absolute -left-4 top-3 w-2.5 h-2.5 rounded-full border-2 border-white ${{colors[ev.severity]||'bg-gray-400'}}"></span>
      <div class="p-3 rounded-lg ${{cardColors[ev.severity]||'bg-gray-200 text-gray-900'}}">
        <p class="text-xs font-semibold opacity-80">${{fmtDate(ev.date)}}</p>
        <p class="font-bold text-sm">${{ev.label}}</p>
        <p class="text-xs mt-0.5 opacity-90">${{ev.description}}</p>
      </div>
    </li>`
  ).join('');
}}

function renderSectorImpact() {{
  const sectorMap = {{}};
  B3.tickers.forEach(t=>{{
    const d=B3.data[t];
    if(!d?.records?.length||d.max_drop==null) return;
    if(!sectorMap[d.sector]) sectorMap[d.sector]={{sum:0,count:0}};
    sectorMap[d.sector].sum+=d.max_drop;
    sectorMap[d.sector].count++;
  }});
  const sorted = Object.entries(sectorMap)
    .map(([s,v])=>{{return{{sector:s,avg:v.sum/v.count}}}})
    .sort((a,b)=>a.avg-b.avg).slice(0,8);
  document.getElementById('sector-impact').innerHTML = sorted.map(s=>
    `<li class="flex items-center gap-3">
      <span class="w-32 text-gray-700 font-medium truncate" title="${{s.sector}}">${{s.sector}}</span>
      <div class="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
        <div class="bg-red-500 h-full rounded-full" style="width:${{Math.min(Math.abs(s.avg)*8,100)}}%"></div>
      </div>
      <span class="${{pctClass(s.avg)}} w-16 text-right">${{fmtPct(s.avg)}}</span>
    </li>`
  ).join('');
}}

function renderWarRanking() {{
  const rows = B3.tickers
    .filter(t=>B3.data[t]?.records?.length>0&&B3.data[t].max_drop!=null)
    .map(t=>{{return{{ticker:t,sector:B3.data[t].sector,pct:B3.data[t].max_drop}}}})
    .sort((a,b)=>a.pct-b.pct);
  document.getElementById('war-ranking').innerHTML = rows.map((r,i)=>{{
    const barW=Math.min(Math.abs(r.pct)*10,100);
    return `<li class="flex items-center gap-2">
      <span class="w-6 text-xs text-gray-400 text-right">${{i+1}}.</span>
      <span class="font-bold text-indigo-700 w-14">${{r.ticker}}</span>
      <span class="bg-indigo-100 text-indigo-700 text-xs px-2 py-0.5 rounded-full w-28 truncate">${{r.sector}}</span>
      <div class="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
        <div class="bg-red-500 h-full rounded-full" style="width:${{barW}}%"></div>
      </div>
      <span class="${{pctClass(r.pct)}} w-16 text-right font-semibold">${{fmtPct(r.pct)}}</span>
    </li>`;
  }}).join('');
}}

function renderChart() {{
  const top5 = B3.tickers
    .filter(t=>B3.data[t]?.records?.length>0&&B3.data[t].max_drop!=null)
    .sort((a,b)=>B3.data[a].max_drop-B3.data[b].max_drop)
    .slice(0,5);

  const labels = B3.dates.map(d=>DATE_LABELS[d]||d);
  const colors=['#6366f1','#ef4444','#f59e0b','#10b981','#8b5cf6'];

  const datasets = top5.map((t,i)=>{{
    const base = B3.data[t].records[0]?.close||1;
    return {{
      label:t,
      data: B3.dates.map(d=>{{
        const rec=B3.data[t].records.find(r=>r.date===d);
        return rec?parseFloat(((rec.close/base)*100).toFixed(2)):null;
      }}),
      borderColor:colors[i],backgroundColor:colors[i]+'22',
      borderWidth:2,pointRadius:5,tension:0.1,spanGaps:true
    }};
  }});

  const annotations = {{}};
  B3.war_events.filter(e=>e.severity==='critical'||e.severity==='high').forEach((ev,i)=>{{
    const nearIdx = B3.dates.findIndex(d=>d>=ev.date.slice(0,10));
    if(nearIdx>=0) annotations['line'+i]={{
      type:'line',xMin:nearIdx,xMax:nearIdx,
      borderColor:ev.severity==='critical'?'#dc2626':'#f97316',
      borderWidth:1.5,borderDash:[4,3],
      label:{{content:'⚡',display:true,position:'start',color:'#dc2626',font:{{size:11}}}}
    }};
  }});

  if(chartInstance) chartInstance.destroy();
  chartInstance = new Chart(document.getElementById('myChart'),{{
    type:'line',
    data:{{labels,datasets}},
    options:{{
      responsive:true,maintainAspectRatio:false,
      plugins:{{
        legend:{{position:'top',labels:{{boxWidth:12,font:{{size:11}}}}}},
        tooltip:{{callbacks:{{label:ctx=>`${{ctx.dataset.label}}: ${{ctx.parsed.y?.toFixed(1)}} (base 100)`)}}}}
      }},
      scales:{{
        x:{{ticks:{{font:{{size:11}}}}}},
        y:{{ticks:{{font:{{size:11}}}},title:{{display:true,text:'Base 100',font:{{size:11}}}}}}
      }}
    }}
  }});
}}

// Tab switching
function showTab(tab) {{
  ['dashboard','war'].forEach(t=>{{
    document.getElementById('tab-content-'+t).classList.toggle('hidden',t!==tab);
    const btn=document.getElementById('tab-'+t);
    if(t===tab){{ btn.style.background='#4f46e5'; btn.style.color='#fff'; }}
    else{{ btn.style.background=''; btn.style.color=''; btn.className='tab-btn px-4 py-1.5 rounded-lg text-sm font-medium transition-colors text-gray-600 hover:bg-gray-100'; }}
  }});
  if(tab==='war') renderChart();
}}

// Init
updateSubtitle();
renderDateChips();
renderTable();
renderRanking();
renderTimeline();
renderSectorImpact();
renderWarRanking();
sortBy('change_pct');
</script>
</body>
</html>"""

OUT.write_text(html, encoding="utf-8")
print(f"HTML gerado: {OUT}")
print(f"Tamanho: {OUT.stat().st_size/1024:.1f} KB")
