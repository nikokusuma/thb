/* Urutan Goresan Hanzi v1.0.0 — Ruang Aplikasi THB
   Guru menulis hanzi; goresan tampil satu per satu sesuai urutan baku.
   Data goresan: folder data/ (00.json–ff.json), cadangan dari CDN jsDelivr. */
(() => {
'use strict';

const VERSION = '1.0.0';
const CDN = 'https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0.1/';
const NS = 'http://www.w3.org/2000/svg';
const COL = { ink: '#14213d', red: '#e63946', blue: '#1d4ed8', yellow: '#ffc928', ghost: '#e7e1d3', grid: '#ef8f97' };
const SPEEDS = [0.2, 0.32, 0.5, 0.8, 1.3];
const SPEED_LBL = ['Sangat lambat', 'Lambat', 'Sedang', 'Cepat', 'Sangat cepat'];
const PAUSES = [0.3, 0.8, 1.5, 3];
const GRIDS = [['tian', '田字格'], ['mi', '米字格'], ['kosong', 'Polos']];
const EXAMPLES = ['你好', '谢谢', '我爱中国', '老师', '学生', '永', '一二三'];
const MAX_CHARS = 30;
const HAN = /\p{Script=Han}/u;
const $ = id => document.getElementById(id);

/* ---------- simpan pengaturan ---------- */
function readLS(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
function writeLS(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* mode privat */ } }
const DEF = { speed: 2, pause: 0.8, outline: true, nums: true, rad: false, loop: false, auto: true, grid: 'tian' };
const S = Object.assign({}, DEF, readLS('ugh-set', {}));
if (!SPEEDS[S.speed]) S.speed = DEF.speed;
const saveSet = () => writeLS('ugh-set', S);

/* ---------- data goresan ---------- */
const shardP = new Map(), charP = new Map();
const shardName = ch => (ch.codePointAt(0) % 256).toString(16).padStart(2, '0');
function loadShard(h) {
  if (!shardP.has(h)) {
    shardP.set(h, fetch('data/' + h + '.json')
      .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .catch(() => { shardP.delete(h); return {}; }));
  }
  return shardP.get(h);
}
function loadChar(ch) {
  if (!charP.has(ch)) {
    charP.set(ch, (async () => {
      const sh = await loadShard(shardName(ch));
      if (sh && sh[ch]) return sh[ch];
      try { const r = await fetch(CDN + encodeURIComponent(ch) + '.json'); if (r.ok) return await r.json(); } catch (e) { /* luring */ }
      charP.delete(ch);
      return null;
    })());
  }
  return charP.get(ch);
}

/* ---------- geometri ---------- */
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
function polyLen(p) { let L = 0; for (let i = 1; i < p.length; i++) L += dist(p[i - 1], p[i]); return L; }
function prepare(ch, data) {
  const rad = new Set(data.radStrokes || []);
  const strokes = data.strokes.map((d, i) => {
    const pts = data.medians[i];
    const a = pts[0];
    let j = 1; while (j < pts.length - 1 && dist(pts[j], a) < 2) j++;
    const b = pts[Math.min(j, pts.length - 1)];
    const l = dist(a, b) || 1, ux = (a[0] - b[0]) / l, uy = (a[1] - b[1]) / l;
    const mp = [[a[0] + ux * 100, a[1] + uy * 100], ...pts];   // ujung diperpanjang agar kepala goresan tertutup
    return {
      d, rad: rad.has(i), len: polyLen(pts),
      mpath: 'M' + mp.map(p => p[0].toFixed(0) + ' ' + p[1].toFixed(0)).join('L'),
      dash: polyLen(mp) + 100,
      label: [clamp(a[0] + ux * 64, 44, 980), clamp(900 - (a[1] + uy * 64), 44, 980)]
    };
  });
  return { ch, strokes, n: strokes.length };
}

/* ---------- SVG ---------- */
function svgEl(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
function drawGrid(g, type, color, w) {
  svgEl('rect', { x: w / 2, y: w / 2, width: 1024 - w, height: 1024 - w, fill: 'none', stroke: color, 'stroke-width': w }, g);
  if (type === 'kosong') return;
  const dash = { stroke: color, 'stroke-width': w * 0.6, 'stroke-dasharray': '28 22', fill: 'none' };
  svgEl('line', Object.assign({ x1: 512, y1: 0, x2: 512, y2: 1024 }, dash), g);
  svgEl('line', Object.assign({ x1: 0, y1: 512, x2: 1024, y2: 512 }, dash), g);
  if (type === 'mi') {
    svgEl('line', Object.assign({ x1: 0, y1: 0, x2: 1024, y2: 1024 }, dash), g);
    svgEl('line', Object.assign({ x1: 1024, y1: 0, x2: 0, y2: 1024 }, dash), g);
  }
}
/* gambar diam: goresan 1..upto (terbaru merah bila red), sisanya bayangan bila ghost */
function miniSVG(c, upto, o = {}) {
  const svg = svgEl('svg', { viewBox: '0 0 1024 1024', 'aria-hidden': 'true' });
  if (o.grid) drawGrid(svg, o.gridType || S.grid, o.gridColor || COL.grid, o.gridW || 12);
  const g = svgEl('g', { transform: 'matrix(1 0 0 -1 0 900)' }, svg);
  c.strokes.forEach((s, i) => {
    if (i < upto) svgEl('path', { d: s.d, fill: (o.red && i === upto - 1) ? COL.red : (o.rad && s.rad ? COL.blue : (o.ink || COL.ink)) }, g);
    else if (o.ghost) svgEl('path', { d: s.d, fill: o.ghostColor || COL.ghost }, g);
  });
  return svg;
}

/* ---------- status ---------- */
const st = { chars: [], ci: 0, shown: 0, anim: null, playing: false, paused: false, allInk: false, timer: 0, raf: 0, last: 0, mode: 'demo', text: '' };
const stage = { c: null, fill: [], mask: [], outline: null, nums: null, grid: null };

function buildStage(c) {
  const svg = $('svg');
  svg.textContent = '';
  stage.grid = svgEl('g', {}, svg);
  drawGrid(stage.grid, S.grid, COL.grid, 8);
  const g = svgEl('g', { class: 'glyph', transform: 'matrix(1 0 0 -1 0 900)' }, svg);
  const defs = svgEl('defs', {}, g);
  stage.outline = svgEl('g', {}, g);
  const fg = svgEl('g', {}, g), mg = svgEl('g', {}, g);
  stage.fill = []; stage.mask = [];
  const uid = 'ugh' + Date.now().toString(36);
  c.strokes.forEach((s, i) => {
    const id = uid + '-' + i;
    svgEl('path', { d: s.d }, svgEl('clipPath', { id }, defs));
    svgEl('path', { d: s.d, fill: COL.ghost }, stage.outline);
    stage.fill.push(svgEl('path', { d: s.d }, fg));
    const m = svgEl('path', {
      d: s.mpath, fill: 'none', stroke: COL.red, 'stroke-width': 200, 'stroke-linecap': 'round', 'stroke-linejoin': 'round',
      'clip-path': `url(#${id})`, 'stroke-dasharray': s.dash + ' ' + s.dash, 'stroke-dashoffset': s.dash
    }, mg);
    m.style.display = 'none';
    stage.mask.push(m);
  });
  stage.nums = svgEl('g', { class: 'nums' }, svg);
  stage.c = c;
}
function rebuildGrid() {
  if (!stage.grid) return;
  stage.grid.textContent = '';
  drawGrid(stage.grid, S.grid, COL.grid, 8);
}

function colorFor(i) {
  const newest = st.anim ? -1 : st.shown - 1;
  if (!st.allInk && i === newest) return COL.red;
  if (S.rad && stage.c.strokes[i].rad) return COL.blue;
  return COL.ink;
}
function setMask(i, p) {
  const m = stage.mask[i], s = stage.c.strokes[i];
  m.style.display = p > 0 ? '' : 'none';
  m.setAttribute('stroke-dashoffset', (s.dash * (1 - p)).toFixed(1));
}
function current() { return st.anim ? st.anim.i + 1 : st.shown; }

function render() {
  const c = stage.c;
  if (!c) return;
  stage.outline.style.display = S.outline ? '' : 'none';
  c.strokes.forEach((s, i) => {
    const anim = st.anim && st.anim.i === i;
    stage.fill[i].style.display = (i < st.shown && !anim) ? '' : 'none';
    stage.fill[i].setAttribute('fill', colorFor(i));
    if (!anim) stage.mask[i].style.display = 'none';
  });
  const upto = current();
  stage.nums.textContent = '';
  if (S.nums) {
    for (let i = 0; i < upto; i++) {
      const s = c.strokes[i];
      const g = svgEl('g', { class: 'num' + (!st.allInk && i === upto - 1 ? ' now' : '') }, stage.nums);
      svgEl('circle', { cx: s.label[0], cy: s.label[1], r: 34 }, g);
      svgEl('text', { x: s.label[0], y: s.label[1] }, g).textContent = i + 1;
    }
  }
  setCount(upto, c.n);
  document.querySelectorAll('#chart .step').forEach((b, k) => b.classList.toggle('on', k + 1 === upto));
  $('prev').disabled = upto === 0 && st.ci === 0;
  $('next').disabled = upto >= c.n && !st.anim && st.ci >= st.chars.length - 1;
}
function setCount(k, n) { $('count').innerHTML = `Goresan <b>${k}</b> / ${n}`; }

/* ---------- animasi ---------- */
const ease = t => 0.55 * t + 0.45 * (0.5 - 0.5 * Math.cos(Math.PI * t));
const durOf = s => (s.len + 600) / (3 * SPEEDS[S.speed]);
function clearTimer() { if (st.timer) { clearTimeout(st.timer); st.timer = 0; } }
function cancelAnim() {
  if (st.raf) { cancelAnimationFrame(st.raf); st.raf = 0; }
  const a = st.anim; st.anim = null; st.paused = false;
  return a;
}
function stopAll() { clearTimer(); cancelAnim(); st.playing = false; updatePlay(); }
function loop() { if (!st.raf) st.raf = requestAnimationFrame(tick); }
function tick(t) {
  st.raf = 0;
  const a = st.anim;
  if (!a || st.paused) { st.last = 0; return; }
  if (st.last) a.el += Math.min(64, t - st.last);
  st.last = t;
  const p = Math.min(1, a.el / a.dur);
  setMask(a.i, ease(p));
  if (p >= 1) finishStroke(); else loop();
}
function startStroke(i) {
  clearTimer();
  if (!stage.c || i >= stage.c.n) return;
  st.allInk = false;
  st.anim = { i, el: 0, dur: durOf(stage.c.strokes[i]) };
  st.paused = false; st.last = 0;
  render(); setMask(i, 0); loop();
}
function finishStroke() {
  const a = cancelAnim();
  if (!a) return;
  st.shown = a.i + 1;
  render();
  afterStroke();
}
function afterStroke() {
  const n = stage.c.n;
  if (st.shown < n) {
    if (st.playing) st.timer = setTimeout(() => startStroke(st.shown), S.pause * 1000);
    return;
  }
  st.timer = setTimeout(() => {
    st.allInk = true; render();
    if (st.playing && S.loop) {
      st.timer = setTimeout(() => {
        st.shown = 0; st.allInk = false; render();
        st.timer = setTimeout(() => startStroke(0), 500);
      }, 1600);
    } else if (st.playing && S.auto && st.ci < st.chars.length - 1) {
      st.timer = setTimeout(() => selectChar(st.ci + 1, true), 1200);
    } else { st.playing = false; updatePlay(); }
  }, 700);
}

function play() {
  if (!stage.c || st.mode !== 'demo') return;
  if (st.playing) {                          // jeda
    st.playing = false; clearTimer();
    if (st.anim) st.paused = true;
    updatePlay(); return;
  }
  st.playing = true; updatePlay();
  if (st.anim) { st.paused = false; st.last = 0; loop(); return; }
  if (st.shown >= stage.c.n) {
    st.shown = 0; st.allInk = false; render();
    st.timer = setTimeout(() => startStroke(0), 350);
  } else startStroke(st.shown);
}
function next() {
  if (!stage.c) return;
  clearTimer(); st.playing = false; updatePlay();
  const a = cancelAnim();
  if (a) { st.shown = a.i + 1; render(); afterStroke(); return; }
  if (st.shown < stage.c.n) { startStroke(st.shown); return; }
  if (st.ci < st.chars.length - 1) selectChar(st.ci + 1, false);
}
function prev() {
  if (!stage.c) return;
  clearTimer(); st.playing = false; updatePlay();
  const a = cancelAnim();
  if (a) st.shown = a.i;
  else if (st.shown > 0) st.shown--;
  else if (st.ci > 0) { selectChar(st.ci - 1, false, true); return; }
  st.allInk = false; render();
}
function reset() { stopAll(); st.shown = 0; st.allInk = false; render(); }
function jump(k) {
  if (st.mode !== 'demo') setMode('demo');
  stopAll(); st.shown = k; st.allInk = false; render();
}
function updatePlay() {
  const b = $('play');
  b.innerHTML = st.playing
    ? '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg><span>Jeda</span>'
    : '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l12.5-7.5z"/></svg><span>Putar</span>';
  b.setAttribute('aria-label', st.playing ? 'Jeda' : 'Putar');
}

/* ---------- daftar hanzi ---------- */
function pinyinOf(chars) {
  try {
    if (window.pinyinPro) {
      const arr = window.pinyinPro.pinyin(chars.join(''), { type: 'array' });
      if (arr.length === chars.length) return arr.map((p, i) => (p && p !== chars[i]) ? p : '');
      return chars.map(ch => { const p = window.pinyinPro.pinyin(ch); return p !== ch ? p : ''; });
    }
  } catch (e) { /* abaikan */ }
  return chars.map(() => '');
}
function show(text, autoplay = true) {
  const all = [...text].filter(ch => HAN.test(ch));
  if (!all.length) { flash('Tulis minimal satu hanzi, contoh: 你好'); return; }
  const list = all.slice(0, MAX_CHARS);
  flash(all.length > MAX_CHARS ? `Hanya ${MAX_CHARS} hanzi pertama yang ditampilkan.` : '');
  const pys = pinyinOf(list);
  st.text = list.join('');
  st.chars = list.map((ch, k) => {
    const it = { ch, py: pys[k], c: null, done: false };
    it.p = loadChar(ch).then(d => { it.c = d ? prepare(ch, d) : null; it.done = true; renderTile(k); return it; });
    return it;
  });
  $('teks').value = st.text;
  try { history.replaceState(null, '', '#' + encodeURIComponent(st.text)); } catch (e) { /* abaikan */ }
  pushRecent(st.text);
  renderTiles();
  selectChar(0, autoplay);
}
function renderTiles() {
  const box = $('chars');
  box.textContent = '';
  st.chars.forEach((it, k) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'tile';
    b.onclick = () => selectChar(k, st.mode === 'demo');
    box.appendChild(b);
    renderTile(k);
  });
  markTiles();
}
function renderTile(k) {
  const b = $('chars').children[k], it = st.chars[k];
  if (!b || !it) return;
  b.textContent = '';
  const p = document.createElement('span'); p.className = 'p'; p.textContent = it.py || '\u00a0'; b.appendChild(p);
  if (it.c) b.appendChild(miniSVG(it.c, it.c.n));
  else { const z = document.createElement('span'); z.className = 'z'; z.textContent = it.ch; b.appendChild(z); }
  b.classList.toggle('miss', it.done && !it.c);
  b.setAttribute('aria-label', `${it.ch} ${it.py}${it.done && !it.c ? ' (data belum ada)' : ''}`);
  b.title = it.done && !it.c ? 'Data goresan belum ada' : `${it.ch} · ${it.py}`;
}
function markTiles() {
  [...$('chars').children].forEach((b, k) => b.setAttribute('aria-current', k === st.ci ? 'true' : 'false'));
  const cur = $('chars').children[st.ci];
  if (cur && cur.scrollIntoView) cur.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  $('pos').textContent = `${st.ci + 1}/${st.chars.length}`;
  $('prevChar').disabled = st.ci <= 0;
  $('nextChar').disabled = st.ci >= st.chars.length - 1;
  $('qNext').disabled = st.ci >= st.chars.length - 1;
}

async function selectChar(i, autoplay, full) {
  if (i < 0 || i >= st.chars.length) return;
  stopAll();
  st.ci = i;
  const it = st.chars[i];
  markTiles();
  $('py').textContent = it.py || '—';
  if (!it.done) { setEmpty('Memuat goresan…'); await it.p; if (st.ci !== i || st.chars[i] !== it) return; }
  if (!it.c) {
    stage.c = null; $('svg').textContent = ''; drawGrid(svgEl('g', {}, $('svg')), S.grid, COL.grid, 8);
    setEmpty(`Data goresan untuk 「${it.ch}」 belum tersedia${navigator.onLine === false ? ' (periksa internet)' : ''}.`);
    $('chart').textContent = ''; $('chartTitle').textContent = 'Tabel urutan goresan';
    setCount(0, 0); toggleCtrl(false);
    if (st.mode === 'quiz') startQuiz();
    return;
  }
  setEmpty('');
  toggleCtrl(true);
  buildStage(it.c);
  st.shown = full ? it.c.n : 0;
  st.allInk = !!full;
  buildChart(it.c);
  render(); updatePlay();
  if (st.mode === 'quiz') startQuiz();
  else if (autoplay) st.timer = setTimeout(play, 350);
}
function setEmpty(t) { const e = $('empty'); e.textContent = t; e.hidden = !t; }
function toggleCtrl(on) { ['reset', 'prev', 'play', 'next', 'qAgain', 'qShow'].forEach(id => { $(id).disabled = !on; }); }

function buildChart(c) {
  const wrap = $('chart');
  wrap.textContent = '';
  $('chartTitle').textContent = `Tabel urutan goresan ${c.ch} · ${c.n} goresan`;
  for (let k = 1; k <= c.n; k++) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'step';
    b.setAttribute('aria-label', `Tampilkan sampai goresan ${k}`);
    b.appendChild(miniSVG(c, k, { grid: true, red: true, rad: S.rad, gridW: 16 }));
    const sp = document.createElement('span'); sp.textContent = k; b.appendChild(sp);
    b.onclick = () => jump(k);
    wrap.appendChild(b);
  }
}

/* ---------- latihan menulis (Hanzi Writer) ---------- */
let writer = null, quizSize = 0;
function boxSize() { return Math.round($('box').getBoundingClientRect().width) || 320; }
function qmsg(t, cls) { const m = $('qmsg'); m.textContent = t; m.className = 'qmsg' + (cls ? ' ' + cls : ''); }
function startQuiz() {
  const it = st.chars[st.ci];
  const host = $('quiz');
  host.textContent = ''; writer = null;
  if (!it || !it.c || typeof HanziWriter === 'undefined') { qmsg(it && !it.c ? 'Data goresan hanzi ini belum ada.' : 'Tulis hanzi dulu di kotak atas.', 'bad'); return; }
  const n = it.c.n;
  quizSize = boxSize();
  writer = HanziWriter.create(host, it.ch, {
    width: quizSize, height: quizSize, padding: 0,
    showCharacter: false, showOutline: S.outline,
    strokeColor: COL.ink, radicalColor: S.rad ? COL.blue : null, outlineColor: COL.ghost,
    highlightColor: COL.yellow, drawingColor: COL.blue, drawingWidth: Math.max(6, Math.round(quizSize / 42)),
    strokeAnimationSpeed: SPEEDS[S.speed] * 2, delayBetweenStrokes: S.pause * 1000,
    charDataLoader: (ch, ok, err) => loadChar(ch).then(d => (d ? ok(d) : err(new Error('tidak ada data'))))
  });
  setCount(0, n);
  qmsg(`Tulis goresan ke-1 dari ${n}. Mulai dari ujung yang benar!`, '');
  writer.quiz({
    showHintAfterMisses: 2, highlightOnComplete: true, leniency: 1,
    onCorrectStroke: d => {
      setCount(d.strokeNum + 1, n);
      if (d.strokesRemaining > 0) qmsg(`Benar! Sekarang goresan ke-${d.strokeNum + 2} dari ${n}.`, 'ok');
    },
    onMistake: d => {
      qmsg(d.mistakesOnStroke >= 2
        ? `Lihat petunjuk kuning, lalu tulis lagi goresan ke-${d.strokeNum + 1}.`
        : `Belum tepat. Perhatikan urutan dan arah goresan ke-${d.strokeNum + 1}.`, 'bad');
    },
    onComplete: d => {
      const m = d.totalMistakes, stars = m === 0 ? 3 : m <= 2 ? 2 : 1;
      qmsg(`${'★'.repeat(stars)}${'☆'.repeat(3 - stars)}  Hebat, 「${it.ch}」 selesai! ${m ? m + ' kali salah.' : 'Tanpa salah!'}`, 'done');
    }
  });
}
function showExample() {
  if (!writer) return;
  try { writer.cancelQuiz(); } catch (e) { /* abaikan */ }
  qmsg('Perhatikan urutan goresannya…', '');
  writer.hideCharacter();
  writer.animateCharacter({ onComplete: () => setTimeout(() => { if (st.mode === 'quiz') startQuiz(); }, 900) });
}
function setMode(m) {
  st.mode = m;
  stopAll();
  $('tabDemo').setAttribute('aria-selected', m === 'demo');
  $('tabQuiz').setAttribute('aria-selected', m === 'quiz');
  $('box').classList.toggle('quizmode', m === 'quiz');
  $('quiz').hidden = m !== 'quiz';
  $('ctrl').hidden = m === 'quiz';
  $('qbar').hidden = m !== 'quiz';
  $('keys').hidden = m === 'quiz';
  if (m === 'quiz') { if (document.body.classList.contains('big')) toggleBig(); startQuiz(); }
  else { $('quiz').textContent = ''; writer = null; if (stage.c) { st.shown = 0; st.allInk = false; render(); } }
}

/* ---------- layar penuh ---------- */
function toggleBig() {
  const on = document.body.classList.contains('big');
  if (on) {
    document.body.classList.remove('big');
    if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
  } else {
    document.body.classList.add('big');
    const el = document.documentElement;
    if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
  }
}
document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) document.body.classList.remove('big'); });

/* ---------- lembar latihan cetak ---------- */
async function printSheet() {
  if (!st.chars.length) { flash('Tulis hanzi dulu.'); return; }
  await Promise.all(st.chars.map(it => it.p));
  const P = $('print');
  P.textContent = '';
  const h = document.createElement('h1'); h.textContent = 'Lembar Latihan Urutan Goresan · 笔顺练习'; P.appendChild(h);
  const who = document.createElement('p'); who.className = 'who';
  who.textContent = 'Nama: ______________________   Kelas: ________   Tanggal: ____________';
  P.appendChild(who);
  const gc = '#f2a3aa';
  st.chars.forEach(it => {
    if (!it.c) return;
    const c = it.c, sec = document.createElement('section'); sec.className = 'sheet';
    const hd = document.createElement('div'); hd.className = 'hd';
    const b = document.createElement('b'); b.textContent = c.ch; hd.appendChild(b);
    const sp = document.createElement('span'); sp.textContent = `${it.py ? it.py + ' · ' : ''}${c.n} goresan`; hd.appendChild(sp);
    sec.appendChild(hd);
    const ord = document.createElement('div'); ord.className = 'ord';
    for (let k = 1; k <= c.n; k++) ord.appendChild(miniSVG(c, k, { grid: true, red: true, gridColor: gc, gridW: 14 }));
    sec.appendChild(ord);
    const r1 = document.createElement('div'); r1.className = 'rw';
    r1.appendChild(miniSVG(c, c.n, { grid: true, gridColor: gc, gridW: 8 }));
    for (let k = 0; k < 7; k++) r1.appendChild(miniSVG(c, 0, { grid: true, ghost: true, ghostColor: '#d4d4d4', gridColor: gc, gridW: 8 }));
    const r2 = document.createElement('div'); r2.className = 'rw';
    for (let k = 0; k < 8; k++) r2.appendChild(miniSVG(c, 0, { grid: true, gridColor: gc, gridW: 8 }));
    sec.appendChild(r1); sec.appendChild(r2);
    P.appendChild(sec);
  });
  setTimeout(() => window.print(), 60);
}

/* ---------- riwayat & pesan ---------- */
function pushRecent(t) {
  let r = readLS('ugh-recent', []).filter(x => x !== t);
  r.unshift(t); r = r.slice(0, 8);
  writeLS('ugh-recent', r);
  renderRecent();
}
function renderRecent() {
  const r = readLS('ugh-recent', []), row = $('recentRow');
  row.querySelectorAll('.chip').forEach(x => x.remove());
  r.forEach(t => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'chip recent'; b.textContent = t;
    b.onclick = () => show(t); row.appendChild(b);
  });
  row.hidden = !r.length;
}
function flash(t) { const m = $('msg'); m.textContent = t; m.hidden = !t; }
let toastT = 0;
function toast(t) {
  let e = document.querySelector('.toast');
  if (!e) { e = document.createElement('div'); e.className = 'toast'; e.setAttribute('role', 'status'); document.body.appendChild(e); }
  e.textContent = t; e.hidden = false;
  clearTimeout(toastT); toastT = setTimeout(() => { e.hidden = true; }, 2200);
}

/* ---------- pengaturan UI ---------- */
function initSettings() {
  const sp = $('speed');
  sp.value = S.speed; $('speedLbl').textContent = SPEED_LBL[S.speed];
  sp.oninput = () => { S.speed = +sp.value; $('speedLbl').textContent = SPEED_LBL[S.speed]; saveSet(); if (st.anim) { const a = st.anim, p = a.el / a.dur; a.dur = durOf(stage.c.strokes[a.i]); a.el = p * a.dur; } };
  const ps = $('pauseSeg');
  PAUSES.forEach(v => {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = String(v).replace('.', ',') + ' dtk';
    b.onclick = () => { S.pause = v; saveSet(); markSeg(); };
    b.dataset.v = v; ps.appendChild(b);
  });
  const gs = $('gridSeg');
  GRIDS.forEach(([v, lbl]) => {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = lbl; b.dataset.v = v;
    if (v !== 'kosong') b.className = 'zh';
    b.onclick = () => { S.grid = v; saveSet(); markSeg(); rebuildGrid(); if (stage.c) buildChart(stage.c); render(); };
    gs.appendChild(b);
  });
  markSeg();
  const bind = (id, key, after) => { const el = $(id); el.checked = S[key]; el.onchange = () => { S[key] = el.checked; saveSet(); after && after(); }; };
  bind('optOutline', 'outline', () => { render(); if (st.mode === 'quiz' && writer) S.outline ? writer.showOutline() : writer.hideOutline(); });
  bind('optNums', 'nums', render);
  bind('optRad', 'rad', () => { render(); if (stage.c) buildChart(stage.c); render(); });
  bind('optLoop', 'loop');
  bind('optAuto', 'auto');
}
function markSeg() {
  $('pauseSeg').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.v === S.pause));
  $('gridSeg').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === S.grid));
}

/* ---------- sambungan tombol ---------- */
function init() {
  $('ver').textContent = 'v' + VERSION;
  const ex = $('examples');
  EXAMPLES.forEach(t => { const b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = t; b.onclick = () => show(t); ex.appendChild(b); });
  renderRecent();
  initSettings();
  updatePlay();
  $('form').onsubmit = e => { e.preventDefault(); $('teks').blur(); show($('teks').value); };
  $('play').onclick = play;
  $('next').onclick = next;
  $('prev').onclick = prev;
  $('reset').onclick = reset;
  $('bigOn').onclick = toggleBig;
  $('bigOff').onclick = toggleBig;
  $('prevChar').onclick = () => selectChar(st.ci - 1, st.mode === 'demo');
  $('nextChar').onclick = () => selectChar(st.ci + 1, st.mode === 'demo');
  $('tabDemo').onclick = () => setMode('demo');
  $('tabQuiz').onclick = () => setMode('quiz');
  $('qAgain').onclick = startQuiz;
  $('qShow').onclick = showExample;
  $('qNext').onclick = () => selectChar(st.ci + 1, false);
  $('printBtn').onclick = printSheet;
  $('copyLink').onclick = async () => {
    const url = location.href.split('#')[0] + '#' + encodeURIComponent(st.text);
    try { await navigator.clipboard.writeText(url); toast('Tautan disalin. Bagikan ke siswa!'); }
    catch (e) { window.prompt('Salin tautan ini:', url); }
  };
  $('py').onclick = () => {
    const it = st.chars[st.ci];
    if (!it) return;
    const v = window.prompt(`Ubah pinyin untuk 「${it.ch}」:`, it.py);
    if (v === null) return;
    it.py = v.trim(); $('py').textContent = it.py || '—'; renderTile(st.ci);
  };
  document.addEventListener('keydown', e => {
    const tg = e.target;
    if (tg.closest && tg.closest('input:not([type=checkbox]),textarea,select,[contenteditable]')) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (st.mode !== 'demo') return;
    const onBtn = tg.closest && tg.closest('button,input[type=checkbox]');
    switch (e.key) {
      case ' ': if (onBtn) return; e.preventDefault(); play(); break;
      case 'ArrowRight': case 'PageDown': e.preventDefault(); next(); break;
      case 'ArrowLeft': case 'PageUp': e.preventDefault(); prev(); break;
      case 'r': case 'R': case 'Home': e.preventDefault(); reset(); break;
      case 'f': case 'F': e.preventDefault(); toggleBig(); break;
      case 'Escape': if (document.body.classList.contains('big') && !document.fullscreenElement) toggleBig(); break;
    }
  });
  let rt = 0;
  window.addEventListener('resize', () => {
    clearTimeout(rt);
    rt = setTimeout(() => {
      if (st.mode === 'quiz' && writer) {
        const s = boxSize();
        if (Math.abs(s - quizSize) > 4 && writer.updateDimensions) { quizSize = s; writer.updateDimensions({ width: s, height: s }); }
      }
    }, 150);
  });
  let start = '';
  try { start = decodeURIComponent(location.hash.slice(1)); } catch (e) { start = ''; }
  show(start && [...start].some(ch => HAN.test(ch)) ? start : '你好');
}
init();
})();
