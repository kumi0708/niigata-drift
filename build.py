import json

with open(r'C:/Users/Shirai Naoya/AppData/Local/Temp/niigata_data.json', encoding='utf-8') as f:
    base_data = json.load(f)

with open(r'C:/Users/Shirai Naoya/AppData/Local/Temp/regional_flows.json', encoding='utf-8') as f:
    regional_flows = json.load(f)

data = {
    'cities': {
        'niigata': {'coord': [139.0364, 37.9161], 'name': '新潟市', 'region': '下越'},
        'nagaoka': {'coord': [138.8507, 37.4474], 'name': '長岡市', 'region': '中越'},
        'joetsu':  {'coord': [138.2460, 37.1473], 'name': '上越市', 'region': '上越'},
    },
    'prefCaps': base_data['prefCaps'],
    'flows': {
        'niigata': regional_flows['niigata'],
        'nagaoka': regional_flows['nagaoka'],
        'joetsu':  regional_flows['joetsu'],
    },
    'geo': base_data['geo'],
}

data_json = json.dumps(data, ensure_ascii=False, separators=(',', ':'))

html = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>新潟 転入超過・転出超過フロー</title>
<style>
  :root { color-scheme: dark; }
  html, body {
    margin: 0; padding: 0;
    background: #0a1430;
    color: #e3eaf6;
    font-family: "Hiragino Sans", "Yu Gothic", "Meiryo", sans-serif;
    overflow: hidden; height: 100%;
  }
  #stage {
    position: relative; width: 100vw; height: 100vh;
    background: radial-gradient(ellipse at center, #142142 0%, #060c20 75%);
  }
  canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
  .ui { position: absolute; pointer-events: none; color: #e3eaf6; }
  #title {
    top: 18px; left: 22px;
    font-size: clamp(18px, 1.8vw, 26px);
    font-weight: 700; letter-spacing: 0.05em;
    text-shadow: 0 2px 6px rgba(0,0,0,0.6);
  }
  #subtitle {
    top: calc(18px + clamp(22px, 2.4vw, 36px)); left: 22px;
    font-size: clamp(11px, 1vw, 14px);
    color: #95a8c7; text-shadow: 0 1px 3px rgba(0,0,0,0.6);
  }
  #legend {
    bottom: 110px; right: 22px;
    background: rgba(8, 14, 36, 0.62);
    padding: 14px 16px; border-radius: 6px;
    border: 1px solid rgba(255,255,255,0.08);
    font-size: clamp(11px, 0.95vw, 13px); line-height: 1.55;
    min-width: 200px; pointer-events: auto;
  }
  #daycount {
    bottom: 110px; left: 22px;
    background: rgba(8, 14, 36, 0.62);
    padding: 10px 16px; border-radius: 6px;
    border: 1px solid rgba(255,255,255,0.08);
    line-height: 1.25; pointer-events: auto; min-width: 130px;
  }
  #daycount .dc-label { font-size: clamp(10px, 0.85vw, 12px); color: #95a8c7; letter-spacing: 0.06em; }
  #daycount .dc-day {
    font-family: "Menlo","Consolas",monospace;
    font-size: clamp(24px, 2.4vw, 32px); font-weight: 700;
    color: #ffffff; line-height: 1.05; margin: 2px 0;
  }
  #daycount .dc-unit { font-size: clamp(12px, 1.1vw, 15px); font-weight: 400; color: #b9c7e0; margin-left: 4px; }
  #daycount .dc-date { font-size: clamp(11px, 0.95vw, 13px); color: #b9c7e0; }
  #legend h3 { margin: 0 0 8px 0; font-size: clamp(12px, 1.05vw, 14px); font-weight: 600; color: #ffffff; letter-spacing: 0.03em; }
  .legend-row { display: flex; align-items: center; gap: 10px; margin: 4px 0; }
  .swatch { display: inline-block; width: 38px; height: 3px; border-radius: 2px; }
  .dot-sample { display: inline-block; border-radius: 50%; background: #ffffff; }
  #disclaimer {
    top: 22px; left: 22px;
    transform: translateY(calc(clamp(22px, 2.4vw, 36px) + clamp(11px, 1vw, 14px) + 22px));
    max-width: clamp(280px, 26vw, 380px);
    padding: 10px 32px 10px 14px;
    background: rgba(8, 14, 36, 0.55);
    border-left: 2px solid rgba(255, 90, 120, 0.55);
    border-radius: 4px;
    font-size: clamp(10px, 0.78vw, 11.5px); line-height: 1.55;
    color: #b9c7e0; pointer-events: auto;
    transition: opacity 0.25s ease, transform 0.25s ease;
  }
  #disclaimer.is-minimized { padding-top: 6px; padding-bottom: 6px; }
  #disclaimer.is-minimized p { display: none; }
  #disclaimer.is-minimized .dc-title { margin-bottom: 0; }
  #disclaimer-toggle {
    position: absolute; top: 4px; right: 6px;
    width: 22px; height: 22px; border: 0;
    background: transparent; color: #95a8c7;
    font-size: 18px; line-height: 1; cursor: pointer; padding: 0;
    border-radius: 4px; transition: background 0.15s ease, color 0.15s ease;
  }
  #disclaimer-toggle:hover { background: rgba(255,255,255,0.08); color: #ffffff; }
  #disclaimer .dc-title { color: #ff8aa0; font-weight: 700; margin-bottom: 4px; font-size: clamp(11px, 0.85vw, 12.5px); letter-spacing: 0.04em; }
  #disclaimer p { margin: 3px 0; }
  #disclaimer .dc-credit { margin-top: 6px; padding-top: 6px; border-top: 1px dashed rgba(255,255,255,0.1); color: #95a8c7; }
  #disclaimer .dc-credit-tight { margin-top: 4px; padding-top: 0; border-top: 0; }
  #disclaimer a { color: #88c4ff; text-decoration: none; border-bottom: 1px dotted rgba(136,196,255,0.5); }
  #disclaimer a:hover { color: #b8dcff; border-bottom-color: rgba(184,220,255,0.8); }
  #legend hr { border: 0; border-top: 1px solid rgba(255,255,255,0.08); margin: 8px 0; }
  .scale-row { display: flex; align-items: center; gap: 8px; margin: 3px 0; }
  #topflows {
    top: calc(22px + clamp(22px, 2.4vw, 36px) + clamp(11px, 1vw, 14px) + 22px);
    right: 22px;
    background: rgba(8, 14, 36, 0.62);
    padding: 12px 32px 12px 14px; border-radius: 6px;
    border: 1px solid rgba(255,255,255,0.08);
    font-size: clamp(11px, 0.92vw, 13px); min-width: 220px;
    pointer-events: auto; position: absolute;
  }
  #topflows h3 { margin: 0 0 8px 0; font-size: clamp(12px, 1vw, 14px); font-weight: 600; color: #ffffff; }
  #topflows.is-minimized { padding-top: 8px; padding-bottom: 8px; min-width: 180px; }
  #topflows.is-minimized h3 { margin-bottom: 0; }
  #topflows.is-minimized #topflows-body { display: none; }
  #topflows-toggle {
    position: absolute; top: 4px; right: 6px;
    width: 22px; height: 22px; border: 0;
    background: transparent; color: #95a8c7;
    font-size: 18px; line-height: 1; cursor: pointer; padding: 0;
    border-radius: 4px; transition: background 0.15s ease, color 0.15s ease;
  }
  #topflows-toggle:hover { background: rgba(255,255,255,0.08); color: #ffffff; }
  .tf-row { display: grid; grid-template-columns: 1fr auto; gap: 8px; padding: 2px 0; line-height: 1.4; }
  .tf-in  { color: #ff8aa0; }
  .tf-out { color: #88ddff; }
  .tf-name { color: #d6e1f2; }
  .tf-section { margin-top: 6px; color: #9fb0cf; font-size: 0.88em; letter-spacing: 0.04em; }

  /* Region control at bottom center */
  #region-control {
    position: absolute;
    bottom: 22px;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    align-items: center;
    gap: 10px;
    pointer-events: auto;
    user-select: none;
  }
  #autoplay-btn {
    background: rgba(8,14,36,0.75);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 8px;
    color: #95a8c7;
    width: 52px; height: 54px;
    cursor: pointer;
    font-size: 15px;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    gap: 2px;
    transition: background 0.15s, color 0.15s, border-color 0.15s;
    flex-shrink: 0;
    font-family: inherit;
    padding: 0;
  }
  #autoplay-btn .btn-icon { font-size: 16px; line-height: 1; }
  #autoplay-btn .btn-label { font-size: 9px; letter-spacing: 0.05em; }
  #autoplay-btn:hover { background: rgba(48,200,224,0.15); color: #ffffff; }
  #autoplay-btn.playing { color: #30c8e0; border-color: rgba(48,200,224,0.45); }
  #slider-wrap {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 0;
    background: rgba(8,14,36,0.75);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 10px;
    padding: 8px 16px 6px 16px;
    min-width: 260px;
  }
  #region-slider {
    -webkit-appearance: none;
    appearance: none;
    width: 100%;
    height: 4px;
    background: rgba(255,255,255,0.12);
    border-radius: 2px;
    outline: none;
    cursor: pointer;
    margin-bottom: 6px;
  }
  #region-slider::-webkit-slider-thumb {
    -webkit-appearance: none;
    appearance: none;
    width: 18px; height: 18px;
    border-radius: 50%;
    background: #30c8e0;
    box-shadow: 0 0 8px rgba(48,200,224,0.6);
    cursor: pointer;
    transition: box-shadow 0.15s;
  }
  #region-slider::-moz-range-thumb {
    width: 18px; height: 18px;
    border-radius: 50%;
    background: #30c8e0;
    box-shadow: 0 0 8px rgba(48,200,224,0.6);
    cursor: pointer;
    border: none;
  }
  #region-slider:hover::-webkit-slider-thumb {
    box-shadow: 0 0 14px rgba(48,200,224,0.9);
  }
  #slider-labels {
    display: flex;
    justify-content: space-between;
    margin-bottom: 4px;
  }
  .slider-label {
    font-size: 11px;
    color: #95a8c7;
    text-align: center;
    line-height: 1.3;
    cursor: pointer;
    transition: color 0.2s;
    min-width: 52px;
  }
  .slider-label:first-child { text-align: left; }
  .slider-label:last-child { text-align: right; }
  .slider-label.active {
    color: #ffffff;
    font-weight: 600;
  }
  .slider-label .sl-region { font-size: 13px; letter-spacing: 0.04em; }
  .slider-label .sl-city { font-size: 10px; color: inherit; opacity: 0.75; }
  #autoplay-progress {
    height: 5px;
    background: rgba(255,255,255,0.1);
    border-radius: 3px;
    overflow: hidden;
    margin-top: 4px;
  }
  #autoplay-progress-bar {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #30c8e0, #88e8f0);
    border-radius: 1px;
    transition: none;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="cv"></canvas>
  <div class="ui" id="title">新潟市 転入超過・転出超過フロー</div>
  <div class="ui" id="subtitle">新潟県人口移動調査（令和4年度）第6表・第7表 ｜ 令和4年10月〜令和5年9月 ｜ 住民基本台帳</div>
  <div class="ui" id="legend">
    <h3>凡例</h3>
    <div class="legend-row"><span class="swatch" style="background: linear-gradient(90deg,#ff4b6e,#ffb19a);"></span>転入超過（→市）</div>
    <div class="legend-row"><span class="swatch" style="background: linear-gradient(90deg,#5ec8ff,#3b6dff);"></span>転出超過（市→）</div>
    <hr/>
    <div class="scale-row"><span class="dot-sample" style="width:10px;height:10px;"></span><span style="color:#d6e1f2;">ドット1個 = 10人</span></div>
    <div style="color:#9fb0cf;margin-top:6px;font-size:0.92em;line-height:1.5;">
      頻度＝超過人数に比例<br/>
      1年間を1分間に圧縮
    </div>
  </div>
  <div class="ui" id="daycount">
    <div class="dc-label">令和4年度</div>
    <div class="dc-day"><span id="dc-day-num">1</span><span class="dc-unit">日目</span></div>
    <div class="dc-date" id="dc-date">10月1日</div>
  </div>
  <div class="ui" id="topflows">
    <button type="button" id="topflows-toggle" aria-label="最小化" title="最小化">−</button>
    <h3 id="topflows-title">主な超過（令和4年度）</h3>
    <div id="topflows-body"></div>
  </div>
  <div class="ui" id="disclaimer">
    <button type="button" id="disclaimer-toggle" aria-label="最小化" title="最小化">−</button>
    <div class="dc-title">【ご注意】</div>
    <p>出典：新潟県人口移動調査（令和4年度）第6表・第7表。令和4年10月〜令和5年9月、住民基本台帳。</p>
    <p>表示は転入と転出の差し引き（純流動）であり、グロスの移動量ではありません。</p>
    <p>1ドット＝10人、1年間を1分に圧縮。曲線・速度は演出で、実際の移動経路や所要時間とは無関係です。</p>
    <p>県内市区町村間移動・国外移動は含まれていません。</p>
    <p>個人作成の可視化であり、正確性を保証するものではありません。</p>
    <p class="dc-credit">広島市版（<a href="https://hiroshimacity-tenshutsu.vercel.app/" target="_blank" rel="noopener noreferrer">hiroshimacity-tenshutsu</a>）にインスパイアされて作成。元コード: <a href="https://github.com/tatsuya1970/hiroshimacity-tenshutsu" target="_blank" rel="noopener noreferrer">tatsuya1970</a>氏。</p>
    <p class="dc-credit dc-credit-tight">地図データ：<a href="https://github.com/dataofjapan/land" target="_blank" rel="noopener noreferrer">dataofjapan/land</a> 経由で使用。</p>
  </div>

  <!-- Region switcher at bottom center -->
  <div id="region-control">
    <button type="button" id="autoplay-btn" class="playing" aria-label="自動切替を停止" title="自動切替 ON/OFF"><span class="btn-icon">⏸</span><span class="btn-label">停止</span></button>
    <div id="slider-wrap">
      <input type="range" id="region-slider" min="0" max="2" step="1" value="0" aria-label="地域切替">
      <div id="slider-labels">
        <div class="slider-label active" data-idx="0">
          <div class="sl-region">下越</div>
          <div class="sl-city">新潟市</div>
        </div>
        <div class="slider-label" data-idx="1">
          <div class="sl-region">中越</div>
          <div class="sl-city">長岡市</div>
        </div>
        <div class="slider-label" data-idx="2">
          <div class="sl-region">上越</div>
          <div class="sl-city">上越市</div>
        </div>
      </div>
      <div id="autoplay-progress">
        <div id="autoplay-progress-bar"></div>
      </div>
    </div>
  </div>
</div>

<script>
const DATA = """ + data_json + r""";

(function () {
  const canvas = document.getElementById('cv');
  const ctx = canvas.getContext('2d');

  let dpr = Math.max(1, window.devicePixelRatio || 1);
  let W = 0, H = 0;

  const VIEW = {
    lngMin: 127.0, lngMax: 146.5,
    latMin: 25.0,  latMax: 45.5,
  };

  function project(lng, lat) {
    const midLat = (VIEW.latMin + VIEW.latMax) / 2;
    const cosFactor = Math.cos(midLat * Math.PI / 180);
    const geoW = (VIEW.lngMax - VIEW.lngMin) * cosFactor;
    const geoH = (VIEW.latMax - VIEW.latMin);
    const aspectGeo = geoW / geoH;
    const aspectCv = W / H;
    let s, padX = 0, padY = 0;
    if (aspectCv > aspectGeo) {
      s = H / geoH;
      padX = (W - s * geoW) / 2;
    } else {
      s = W / geoW;
      padY = (H - s * geoH) / 2;
    }
    const x = padX + (lng - VIEW.lngMin) * cosFactor * s;
    const y = padY + (VIEW.latMax - lat) * s;
    return [x, y];
  }

  function resize() {
    dpr = Math.max(1, window.devicePixelRatio || 1);
    W = window.innerWidth;
    H = window.innerHeight;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    canvas.style.width = W + 'px';
    canvas.style.height = H + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  window.addEventListener('resize', () => { resize(); recomputeBeziers(); });
  resize();

  const FOCUS = new Set(['東京都','埼玉県','神奈川県','千葉県','山形県','愛知県','大阪府','宮城県','長野県','福島県']);

  const CITY_KEYS = ['niigata', 'nagaoka', 'joetsu'];
  let currentCityKey = 'niigata';
  let autoPlay = true;
  let autoTimer = 0;
  const AUTO_DURATION = 20;

  const PARTICLES = [];
  const PREF_STATE = new Map();

  const COLOR_IN = '#ff4b6e';
  const COLOR_IN_BRIGHT = '#ffd1d8';
  const COLOR_OUT = '#5ec8ff';
  const COLOR_OUT_BRIGHT = '#dff0ff';

  const SEC_PER_YEAR = 60;
  const PEOPLE_PER_DOT = 10;
  const PARTICLES_PER_SEC_PER_PERSON = 1 / (PEOPLE_PER_DOT * SEC_PER_YEAR);
  const DOT_RADIUS = 6.8;

  function speedFor() { return 1.2; }

  function pathLength(bz) {
    let len = 0;
    let lastX = bz.hx, lastY = bz.hy;
    const N = 18;
    for (let i = 1; i <= N; i++) {
      const t = i / N;
      const x = qbez(t, bz.hx, bz.cx, bz.px);
      const y = qbez(t, bz.hy, bz.cy, bz.py);
      len += Math.hypot(x - lastX, y - lastY);
      lastX = x; lastY = y;
    }
    return len;
  }

  function qbez(t, a, b, c) {
    const it = 1 - t;
    return it * it * a + 2 * it * t * b + t * t * c;
  }

  function computeBezier(flow) {
    const cityCoord = DATA.cities[currentCityKey].coord;
    const [hx, hy] = project(cityCoord[0], cityCoord[1]);
    const [px, py] = project(flow.cap[0], flow.cap[1]);
    const mx = (hx + px) / 2;
    const my = (hy + py) / 2;
    const dx = px - hx;
    const dy = py - hy;
    const len = Math.hypot(dx, dy);
    let nx = -dy / (len || 1);
    let ny = dx / (len || 1);
    if (ny > 0) { nx = -nx; ny = -ny; }
    const bow = Math.min(0.32, 60 / Math.max(40, len)) * len;
    const cx = mx + nx * bow;
    const cy = my + ny * bow;
    return { hx, hy, px, py, cx, cy };
  }

  function buildFlowList() {
    const flowData = DATA.flows[currentCityKey];
    const list = [];
    for (const name in flowData) {
      const f = flowData[name];
      if (!f.net) continue;
      const cap = DATA.prefCaps[name];
      if (!cap) continue;
      const abs = Math.abs(f.net);
      list.push({ name, net: f.net, abs, cap, in: f.in, out: f.out });
    }
    return list;
  }

  function rebuildState() {
    PARTICLES.length = 0;
    PREF_STATE.clear();
    const flowList = buildFlowList();
    for (const fl of flowList) {
      const bz = computeBezier(fl);
      PREF_STATE.set(fl.name, {
        flow: fl,
        bezier: bz,
        pathLen: pathLength(bz),
        emitAcc: Math.random(),
      });
    }
    seedParticles();
  }

  function seedParticles() {
    for (const st of PREF_STATE.values()) {
      const isIn = st.flow.net > 0;
      const dur = speedFor(st.pathLen);
      const rate = st.flow.abs * PARTICLES_PER_SEC_PER_PERSON;
      const expected = Math.max(0, Math.round(rate * dur + 0.5));
      for (let i = 0; i < expected; i++) {
        PARTICLES.push({
          st, forward: !isIn, duration: dur, age: Math.random() * dur,
          radius: DOT_RADIUS,
          color: isIn ? COLOR_IN : COLOR_OUT,
          colorBright: isIn ? COLOR_IN_BRIGHT : COLOR_OUT_BRIGHT,
        });
      }
    }
  }

  function recomputeBeziers() {
    for (const st of PREF_STATE.values()) {
      st.bezier = computeBezier(st.flow);
      st.pathLen = pathLength(st.bezier);
    }
  }

  rebuildState();

  // --- Region switching ---
  function switchRegion(key) {
    if (key === currentCityKey) return;
    currentCityKey = key;
    autoTimer = 0;
    rebuildState();
    updateRegionUI();
    populateTopFlows();
  }

  function updateRegionUI() {
    const city = DATA.cities[currentCityKey];
    const idx = CITY_KEYS.indexOf(currentCityKey);

    document.getElementById('title').textContent = city.name + ' 転入超過・転出超過フロー';

    // Slider position
    document.getElementById('region-slider').value = idx;

    // Label highlights
    document.querySelectorAll('.slider-label').forEach((el, i) => {
      el.classList.toggle('active', i === idx);
    });

    // Reset progress bar
    document.getElementById('autoplay-progress-bar').style.width = '0%';
  }

  function updateAutoPlayBtn() {
    const btn = document.getElementById('autoplay-btn');
    btn.querySelector('.btn-icon').textContent = autoPlay ? '⏸' : '▶';
    btn.querySelector('.btn-label').textContent = autoPlay ? '停止' : '自動';
    btn.classList.toggle('playing', autoPlay);
    btn.setAttribute('aria-label', autoPlay ? '自動切替を停止' : '自動切替を開始');
    btn.setAttribute('title', autoPlay ? '自動切替 ON' : '自動切替 OFF');
  }

  // Slider interaction
  const slider = document.getElementById('region-slider');
  slider.addEventListener('input', () => {
    autoPlay = false;
    autoTimer = 0;
    updateAutoPlayBtn();
    const key = CITY_KEYS[parseInt(slider.value)];
    if (key !== currentCityKey) {
      currentCityKey = key;
      dayElapsed = 0;
      rebuildState();
      updateRegionUI();
      populateTopFlows();
    }
  });

  // Click on slider labels
  document.querySelectorAll('.slider-label').forEach((el) => {
    el.style.cursor = 'pointer';
    el.addEventListener('click', () => {
      const key = CITY_KEYS[parseInt(el.dataset.idx)];
      autoPlay = false;
      autoTimer = 0;
      updateAutoPlayBtn();
      if (key !== currentCityKey) {
        currentCityKey = key;
        dayElapsed = 0;
        rebuildState();
        updateRegionUI();
        populateTopFlows();
      }
    });
  });

  // Auto-play button: toggle, and if turning ON advance to next region immediately
  document.getElementById('autoplay-btn').addEventListener('click', () => {
    autoPlay = !autoPlay;
    autoTimer = 0;
    updateAutoPlayBtn();
    if (!autoPlay) {
      document.getElementById('autoplay-progress-bar').style.width = '0%';
    } else {
      // Immediately advance to next region so the effect is obvious
      const curIdx = CITY_KEYS.indexOf(currentCityKey);
      currentCityKey = CITY_KEYS[(curIdx + 1) % CITY_KEYS.length];
      dayElapsed = 0;
      rebuildState();
      updateRegionUI();
      populateTopFlows();
    }
  });

  // --- Drawing ---
  function prefStyle(name) {
    const isFocus = FOCUS.has(name);
    let fill = isFocus ? 'rgba(70, 110, 180, 0.85)' : 'rgba(48, 70, 120, 0.55)';
    if (name === '新潟県') fill = 'rgba(30, 90, 110, 0.9)';
    let stroke = 'rgba(180, 210, 255, 0.18)';
    if (isFocus) stroke = 'rgba(200, 220, 255, 0.4)';
    if (name === '新潟県') stroke = 'rgba(80, 200, 230, 0.5)';
    return { fill, stroke };
  }

  function drawPrefectures() {
    ctx.lineJoin = 'round';
    for (const f of DATA.geo.features) {
      const name = f.properties.name;
      const { fill, stroke } = prefStyle(name);
      const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
      ctx.beginPath();
      for (const poly of polys) {
        for (let ringIdx = 0; ringIdx < poly.length; ringIdx++) {
          const ring = poly[ringIdx];
          for (let i = 0; i < ring.length; i++) {
            const [lng, lat] = ring[i];
            const [x, y] = project(lng, lat);
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
          ctx.closePath();
        }
      }
      ctx.fillStyle = fill;
      ctx.fill('evenodd');
      ctx.strokeStyle = stroke;
      ctx.lineWidth = 0.8;
      ctx.stroke();
    }
  }

  function drawCityMarker() {
    const city = DATA.cities[currentCityKey];
    const [x, y] = project(city.coord[0], city.coord[1]);
    const t = performance.now() / 1000;
    const pulse = 0.5 + 0.5 * Math.sin(t * 2.0);
    const r1 = 22 + pulse * 8;
    const grad = ctx.createRadialGradient(x, y, 1, x, y, r1);
    grad.addColorStop(0, 'rgba(80,210,240,0.75)');
    grad.addColorStop(0.5, 'rgba(80,210,240,0.22)');
    grad.addColorStop(1, 'rgba(80,210,240,0)');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(x, y, r1, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(x, y, 6.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#30c8e0';
    ctx.beginPath();
    ctx.arc(x, y, 4.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.font = '700 15px "Hiragino Sans","Yu Gothic","Meiryo",sans-serif';
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'left';
    ctx.shadowColor = 'rgba(0,0,0,0.8)';
    ctx.shadowBlur = 6;
    ctx.fillText(city.name, x + 12, y - 14);
    ctx.shadowBlur = 0;
  }

  function drawFlowPath(st) {
    const bz = st.bezier;
    const isIn = st.flow.net > 0;
    const baseColor = isIn ? COLOR_IN : COLOR_OUT;
    const absN = st.flow.abs;
    const w = Math.max(0.6, Math.min(1.8, 0.6 + absN / 1200));
    const alpha = Math.max(0.18, Math.min(0.55, 0.18 + absN / 2200));
    ctx.beginPath();
    ctx.moveTo(bz.hx, bz.hy);
    ctx.quadraticCurveTo(bz.cx, bz.cy, bz.px, bz.py);
    ctx.lineWidth = w;
    ctx.strokeStyle = baseColor + alphaToHex(alpha);
    ctx.stroke();
  }

  function alphaToHex(a) {
    const v = Math.max(0, Math.min(255, Math.round(a * 255)));
    return ('0' + v.toString(16)).slice(-2);
  }

  const LABEL_OFFSET = {
    '東京都':   { dx:  8, dy: -12, align: 'left'  },
    '神奈川県': { dx: -8, dy:  10, align: 'right' },
    '埼玉県':   { dx: -8, dy: -12, align: 'right' },
    '千葉県':   { dx:  8, dy: -10, align: 'left'  },
    '山形県':   { dx: -8, dy:  10, align: 'right' },
    '愛知県':   { dx:  8, dy:  10, align: 'left'  },
    '大阪府':   { dx: -8, dy: -10, align: 'right' },
    '宮城県':   { dx:  8, dy: -10, align: 'left'  },
    '長野県':   { dx: -8, dy: -10, align: 'right' },
    '福島県':   { dx:  8, dy:  10, align: 'left'  },
  };

  function drawPrefLabels() {
    ctx.font = '600 12px "Hiragino Sans","Yu Gothic","Meiryo",sans-serif';
    ctx.textBaseline = 'middle';
    const draw = (name) => {
      const cap = DATA.prefCaps[name];
      if (!cap) return;
      const [x, y] = project(cap[0], cap[1]);
      const off = LABEL_OFFSET[name] || { dx: 6, dy: -10, align: 'left' };
      const isFocus = FOCUS.has(name);
      ctx.fillStyle = isFocus ? 'rgba(255,255,255,0.92)' : 'rgba(220,232,255,0.75)';
      ctx.beginPath();
      ctx.arc(x, y, isFocus ? 3.2 : 2.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = isFocus ? '#ffffff' : 'rgba(220,232,255,0.85)';
      ctx.textAlign = off.align;
      ctx.shadowColor = 'rgba(0,0,0,0.7)';
      ctx.shadowBlur = 4;
      ctx.fillText(name.replace(/県|府|都|道/, ''), x + off.dx, y + off.dy);
      ctx.shadowBlur = 0;
    };
    for (const name of FOCUS) draw(name);
  }

  function tickEmissionAndUpdate(dt) {
    for (const st of PREF_STATE.values()) {
      const rate = st.flow.abs * PARTICLES_PER_SEC_PER_PERSON;
      st.emitAcc += rate * dt;
      while (st.emitAcc >= 1) {
        st.emitAcc -= 1;
        const isIn = st.flow.net > 0;
        PARTICLES.push({
          st, forward: !isIn,
          duration: speedFor(st.pathLen), age: 0,
          radius: DOT_RADIUS,
          color: isIn ? COLOR_IN : COLOR_OUT,
          colorBright: isIn ? COLOR_IN_BRIGHT : COLOR_OUT_BRIGHT,
        });
      }
    }
    for (let i = PARTICLES.length - 1; i >= 0; i--) {
      const p = PARTICLES[i];
      p.age += dt;
      if (p.age >= p.duration) PARTICLES.splice(i, 1);
    }
  }

  function drawParticles() {
    ctx.globalCompositeOperation = 'lighter';
    for (const p of PARTICLES) {
      const f = p.age / p.duration;
      const t = p.forward ? f : (1 - f);
      const bz = p.st.bezier;
      const x = qbez(t, bz.hx, bz.cx, bz.px);
      const y = qbez(t, bz.hy, bz.cy, bz.py);
      const fade = Math.sin(Math.PI * f);
      const glowR = p.radius * 2.4;
      const grad = ctx.createRadialGradient(x, y, 0, x, y, glowR);
      grad.addColorStop(0, p.color);
      grad.addColorStop(1, p.color + '00');
      ctx.globalAlpha = 0.35 * fade;
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(x, y, glowR, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalCompositeOperation = 'source-over';
    for (const p of PARTICLES) {
      const f = p.age / p.duration;
      const t = p.forward ? f : (1 - f);
      const bz = p.st.bezier;
      const x = qbez(t, bz.hx, bz.cx, bz.px);
      const y = qbez(t, bz.hy, bz.cy, bz.py);
      const fade = Math.sin(Math.PI * f);
      const a = 0.55 + 0.45 * fade;
      ctx.fillStyle = p.colorBright;
      ctx.globalAlpha = a;
      ctx.beginPath();
      ctx.arc(x, y, p.radius, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = a * 0.85;
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.arc(x, y, p.radius * 0.4, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  function setupMinimizeToggle(panelId, btnId) {
    const el = document.getElementById(panelId);
    const btn = document.getElementById(btnId);
    if (!el || !btn) return;
    btn.addEventListener('click', () => {
      const minimized = el.classList.toggle('is-minimized');
      btn.textContent = minimized ? '+' : '−';
      btn.setAttribute('aria-label', minimized ? '展開' : '最小化');
      btn.setAttribute('title', minimized ? '展開' : '最小化');
    });
  }
  setupMinimizeToggle('disclaimer', 'disclaimer-toggle');
  setupMinimizeToggle('topflows', 'topflows-toggle');

  function populateTopFlows() {
    const body = document.getElementById('topflows-body');
    if (!body) return;
    const flowData = DATA.flows[currentCityKey];
    const items = [];
    for (const name in flowData) {
      const f = flowData[name];
      if (!f.net) continue;
      items.push({ name, net: f.net });
    }
    const ins = items.filter((x) => x.net > 0).sort((a, b) => b.net - a.net).slice(0, 3);
    const outs = items.filter((x) => x.net < 0).sort((a, b) => a.net - b.net).slice(0, 5);
    let html = '<div class="tf-section">転入超過（流入）</div>';
    for (const it of ins) {
      html += `<div class="tf-row"><span class="tf-name">${it.name}</span><span class="tf-in">+${it.net.toLocaleString()}</span></div>`;
    }
    html += '<div class="tf-section">転出超過（流出）</div>';
    for (const it of outs) {
      html += `<div class="tf-row"><span class="tf-name">${it.name}</span><span class="tf-out">${it.net.toLocaleString()}</span></div>`;
    }
    body.innerHTML = html;
  }
  populateTopFlows();

  // Day counter
  const DAYS_PER_YEAR = 365;
  const MONTH_LENS = [31,30,31,31,28,31,30,31,30,31,31,30];
  const MONTH_NAMES = [10,11,12,1,2,3,4,5,6,7,8,9];
  const dcDayNum = document.getElementById('dc-day-num');
  const dcDate   = document.getElementById('dc-date');
  let dayElapsed = 0;

  function dayToMonthDay(d) {
    let rem = Math.max(1, Math.min(DAYS_PER_YEAR, Math.floor(d)));
    for (let m = 0; m < 12; m++) {
      if (rem <= MONTH_LENS[m]) return [MONTH_NAMES[m], rem];
      rem -= MONTH_LENS[m];
    }
    return [9, 30];
  }

  const progressBar = document.getElementById('autoplay-progress-bar');

  let lastTime = performance.now();
  function frame(now) {
    const dt = Math.min(0.05, (now - lastTime) / 1000);
    lastTime = now;

    // Auto-play cycling
    if (autoPlay) {
      autoTimer += dt;
      const pct = Math.min(100, (autoTimer / AUTO_DURATION) * 100);
      progressBar.style.width = pct + '%';
      if (autoTimer >= AUTO_DURATION) {
        autoTimer = 0;
        const curIdx = CITY_KEYS.indexOf(currentCityKey);
        currentCityKey = CITY_KEYS[(curIdx + 1) % CITY_KEYS.length];
        dayElapsed = 0;
        rebuildState();
        updateRegionUI();
        populateTopFlows();
      }
    }

    // Day counter
    dayElapsed += dt * (DAYS_PER_YEAR / SEC_PER_YEAR);
    if (dayElapsed >= DAYS_PER_YEAR) dayElapsed -= DAYS_PER_YEAR;
    const dayInt = Math.floor(dayElapsed) + 1;
    if (dcDayNum) dcDayNum.textContent = dayInt;
    if (dcDate) {
      const [mo, da] = dayToMonthDay(dayInt);
      dcDate.textContent = `${mo}月${da}日`;
    }

    ctx.clearRect(0, 0, W, H);
    drawPrefectures();
    for (const st of PREF_STATE.values()) drawFlowPath(st);
    drawPrefLabels();
    drawCityMarker();
    tickEmissionAndUpdate(dt);
    drawParticles();
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
</script>
</body>
</html>"""

with open(r'C:/Users/Shirai Naoya/Documents/claude/Go2Out/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print(f'Written: {len(html)} chars')
