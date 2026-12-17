/* Lengkapi Goresan Hanzi v1.0.0 — Ruang Aplikasi THB
   Guru menulis hanzi; 1–2 goresan dihilangkan secara acak, atau guru memilih sendiri goresan yang hilang.
   Siswa melengkapi goresan yang hilang langsung di kotak (jari, pena, atau tetikus).
   Data goresan: ../urutan-goresan/data/ (dipakai bersama aplikasi Urutan Goresan), cadangan dari CDN jsDelivr.
   Pemeriksa goresan mengikuti algoritma Hanzi Writer (MIT, David Chanin). */
(() => {
'use strict';

const VERSION = '1.0.0';
const DATA = '../urutan-goresan/data/';
const CDN = 'https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0.1/';
const NS = 'http://www.w3.org/2000/svg';
const COL = { ink: '#14213d', red: '#e63946', blue: '#1d4ed8', yellow: '#ffc928', ghost: '#ebe5d8', grid: '#ef8f97', miss: '#ffd6d9', soft: '#d9dbe3' };
const EXAMPLES = ['你好', '谢谢', '老师', '学生', '朋友', '我爱中国', '永'];
const MAX_CHARS = 30;
const HAN = /\p{Script=Han}/u;
const $ = id => document.getElementById(id);

const CARA = [['acak', 'Acak otomatis'], ['pilih', 'Guru pilih sendiri']];
const JUMLAH = [['1', '1 goresan'], ['2', '2 goresan'], ['12', '1–2 acak']];
const HINTS = [[0, 'Tidak ada'], [2, '2× salah'], [3, '3× salah']];
const LENS = [['l', 'Longgar', 1.35], ['n', 'Normal', 1], ['k', 'Ketat', 0.75]];
const GRIDS = [['tian', '田字格'], ['mi', '米字格'], ['kosong', 'Polos']];

/* ---------- simpan pengaturan ---------- */
function readLS(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
function writeLS(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* mode privat */ } }
const DEF = { cara: 'acak', jumlah: '12', perSiswa: false, urut: true, pinyin: true, bayang: false, hint: 3, len: 'l', grid: 'tian', kunci: true, sound: true };
const S = Object.assign({}, DEF, readLS('lgh-set', {}));
(function fixSet() {
  if (!CARA.some(x => x[0] === S.cara)) S.cara = DEF.cara;
  if (!JUMLAH.some(x => x[0] === S.jumlah)) S.jumlah = DEF.jumlah;
  if (!HINTS.some(x => x[0] === S.hint)) S.hint = DEF.hint;
  if (!LENS.some(x => x[0] === S.len)) S.len = DEF.len;
  if (!GRIDS.some(x => x[0] === S.grid)) S.grid = DEF.grid;
})();
const saveSet = () => writeLS('lgh-set', S);

/* ---------- data goresan ---------- */
const shardP = new Map(), charP = new Map();
const shardName = ch => (ch.codePointAt(0) % 256).toString(16).padStart(2, '0');
function loadShard(h) {
  if (!shardP.has(h)) {
    shardP.set(h, fetch(DATA + h + '.json')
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
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const mag = v => Math.hypot(v[0], v[1]);
const avg = a => a.reduce((x, y) => x + y, 0) / a.length;
function polyLen(p) { let L = 0; for (let i = 1; i < p.length; i++) L += dist(p[i - 1], p[i]); return L; }
function vecs(p) { const v = []; for (let i = 1; i < p.length; i++) v.push(sub(p[i], p[i - 1])); return v; }
const P = p => p[0].toFixed(0) + ' ' + p[1].toFixed(0);

function prepare(ch, data) {
  const strokes = data.strokes.map((d, i) => {
    let med = (data.medians[i] || []).map(p => [p[0], p[1]]);
    if (med.length === 1) med = [med[0], [med[0][0] + 1, med[0][1] - 1]];
    const a = med[0];
    let j = 1; while (j < med.length - 1 && dist(med[j], a) < 2) j++;
    const b = med[Math.min(j, med.length - 1)];
    const l = dist(a, b) || 1, ux = (a[0] - b[0]) / l, uy = (a[1] - b[1]) / l;
    const mp = [[a[0] + ux * 100, a[1] + uy * 100], ...med];   // ujung diperpanjang agar kepala goresan tertutup
    return {
      i, d, med, vec: vecs(med), len: polyLen(med),
      mpath: 'M' + mp.map(P).join('L'),
      dash: polyLen(mp) + 100,
      label: [clamp(a[0] + ux * 64, 44, 980), clamp(900 - (a[1] + uy * 64), 44, 980)]
    };
  });
  return { ch, strokes, n: strokes.length };
}

/* ---------- pemeriksa goresan (mengikuti Hanzi Writer, MIT) ---------- */
const AVG_DIST = 350, SE_DIST = 250, FRECHET = 0.4, MIN_LEN = 0.35;
const ROTS = [Math.PI / 16, Math.PI / 32, 0, -Math.PI / 32, -Math.PI / 16];
function cosSim(a, b) { const m = mag(a) * mag(b); return m ? (a[0] * b[0] + a[1] * b[1]) / m : 0; }
function stripDup(p) { const o = [p[0]]; for (let i = 1; i < p.length; i++) { const l = o[o.length - 1]; if (p[i][0] !== l[0] || p[i][1] !== l[1]) o.push(p[i]); } return o; }
function avgDistTo(pts, s) { return avg(pts.map(p => { let m = Infinity; for (const q of s.med) { const d = dist(p, q); if (d < m) m = d; } return m; })); }
function extend(p1, p2, d) { const v = sub(p2, p1), m = mag(v) || 1, n = d / m; return [p2[0] + n * v[0], p2[1] + n * v[1]]; }
function outline(curve, num = 30) {
  const L = polyLen(curve);
  if (!L) return Array.from({ length: num }, () => curve[0].slice());
  const seg = L / (num - 1), out = [curve[0]], end = curve[curve.length - 1], rest = curve.slice(1);
  for (let i = 0; i < num - 2; i++) {
    let last = out[out.length - 1], rem = seg;
    for (;;) {
      if (!rest.length) { out.push(end); break; }
      const nd = dist(last, rest[0]);
      if (nd < rem) { rem -= nd; last = rest.shift(); }
      else { out.push(extend(last, rest[0], rem - nd)); break; }
    }
  }
  out.push(end);
  return out;
}
function subdivide(curve, maxLen = 0.05) {
  const out = curve.slice(0, 1);
  for (const p of curve.slice(1)) {
    const prev = out[out.length - 1], L = dist(p, prev);
    if (L > maxLen) { const n = Math.ceil(L / maxLen), st = L / n; for (let i = 0; i < n; i++) out.push(extend(p, prev, -st * (i + 1))); }
    else out.push(p);
  }
  return out;
}
function normalize(curve) {
  const oc = outline(curve);
  const mean = [avg(oc.map(p => p[0])), avg(oc.map(p => p[1]))];
  const tc = oc.map(p => sub(p, mean));
  const f = tc[0], l = tc[tc.length - 1];
  const sc = Math.sqrt(avg([f[0] * f[0] + f[1] * f[1], l[0] * l[0] + l[1] * l[1]])) || 1;
  return subdivide(tc.map(p => [p[0] / sc, p[1] / sc]));
}
function frechet(c1, c2) {
  const a = c1.length >= c2.length ? c1 : c2, b = a === c1 ? c2 : c1, m = b.length;
  let prev = new Float64Array(m), cur = new Float64Array(m);
  for (let i = 0; i < a.length; i++) {
    for (let j = 0; j < m; j++) {
      const d = dist(a[i], b[j]);
      if (i === 0 && j === 0) cur[j] = d;
      else if (i === 0) cur[j] = Math.max(cur[j - 1], d);
      else if (j === 0) cur[j] = Math.max(prev[0], d);
      else cur[j] = Math.max(Math.min(prev[j], prev[j - 1], cur[j - 1]), d);
    }
    [prev, cur] = [cur, prev];
  }
  return prev[m - 1];
}
function rotate(c, t) { const co = Math.cos(t), si = Math.sin(t); return c.map(p => [co * p[0] - si * p[1], si * p[0] + co * p[1]]); }
function shapeFit(c1, c2, len) {
  const a = normalize(c1), b = normalize(c2);
  let mn = Infinity;
  for (const t of ROTS) mn = Math.min(mn, frechet(a, rotate(b, t)));
  return mn <= FRECHET * len;
}
/* o: { len: kelonggaran, ctx: bayangan tampak, back: periksa arah terbalik } */
function matchData(pts, s, o) {
  const len = o.len, ad = avgDistTo(pts, s);
  const mod = (o.ctx || s.i > 0) ? 0.5 : 1;
  if (ad > AVG_DIST * mod * len) return { ok: false, ad, back: false };
  const se = dist(s.med[0], pts[0]) <= SE_DIST * len && dist(s.med[s.med.length - 1], pts[pts.length - 1]) <= SE_DIST * len;
  const dir = avg(vecs(pts).map(e => Math.max(...s.vec.map(v => cosSim(v, e))))) > 0;
  const lenOk = len * (polyLen(pts) + 25) / (s.len + 25) >= MIN_LEN;
  const ok = se && dir && lenOk && shapeFit(pts, s.med, len);
  if (!ok && o.back !== false) {
    const r = matchData(pts.slice().reverse(), s, Object.assign({}, o, { back: false }));
    if (r.ok) return { ok: false, ad, back: true };
  }
  return { ok, ad, back: false };
}
/* nilai satu goresan siswa (koordinat data: y ke atas) */
function judge(it, raw, O) {
  const pts = stripDup(raw);
  if (pts.length < 2) return null;
  const strokes = it.c.strokes, len = lenVal(O.len), o = { len, ctx: O.bayang };
  const undone = it.order.filter(i => !it.done.has(i));
  if (!undone.length) return null;
  const visible = i => !it.hidden.has(i) || it.done.has(i);
  const cands = O.urut ? [undone[0]] : undone;
  let best = null, back = false;
  for (const i of cands) {
    const r = matchData(pts, strokes[i], o);
    if (r.ok && (!best || r.ad < best.ad)) best = { i, ad: r.ad };
    if (r.back) back = true;
  }
  const o2 = Object.assign({}, o, { back: false });
  if (!best) {
    if (O.urut) for (const i of undone.slice(1)) if (matchData(pts, strokes[i], o2).ok) return { ok: false, why: 'urut' };
    if (back) return { ok: false, why: 'balik' };
    for (const s of strokes) if (visible(s.i) && matchData(pts, s, o2).ok) return { ok: false, why: 'ada' };
    return { ok: false, why: 'salah' };
  }
  /* bila goresan lain lebih mirip, kelonggaran dikurangi (cara Hanzi Writer) */
  let closest = best.ad, who = -1;
  for (const s of strokes) {
    if (s.i === best.i) continue;
    const r = matchData(pts, s, o2);
    if (r.ok && r.ad < closest) { closest = r.ad; who = s.i; }
  }
  if (who >= 0) {
    const adj = 0.6 * (closest + best.ad) / (2 * best.ad);
    if (!matchData(pts, strokes[best.i], Object.assign({}, o2, { len: len * adj })).ok) {
      return { ok: false, why: visible(who) ? 'ada' : (O.urut ? 'urut' : 'salah') };
    }
  }
  return { ok: true, i: best.i };
}
const lenVal = k => (LENS.find(x => x[0] === k) || LENS[1])[2];

/* ---------- acak goresan ---------- */
function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
function rollSet(n, spec) {
  const k = spec === '12' ? (n >= 3 ? 1 + (Math.random() < 0.5 ? 1 : 0) : 1) : Math.min(+spec || 1, Math.max(1, n - 1));
  return new Set(shuffle([...Array(n).keys()]).slice(0, k));
}
const sameSet = (a, b) => a.size === b.size && [...a].every(x => b.has(x));
const sorted = s => [...s].sort((a, b) => a - b);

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
/* mode: guru (hilang = merah muda putus-putus) · soal (hilang tidak digambar) · isi (hilang biru) · jawab (hilang merah) · satu (o.one merah, lainnya abu) */
function miniSVG(c, hidden, mode, o = {}) {
  const svg = svgEl('svg', { viewBox: '0 0 1024 1024', 'aria-hidden': 'true' });
  if (o.grid) drawGrid(svg, o.gridType || S.grid, o.gridColor || COL.grid, o.gridW || 12);
  const g = svgEl('g', { transform: 'matrix(1 0 0 -1 0 900)' }, svg);
  c.strokes.forEach((s, i) => {
    const h = hidden && hidden.has(i);
    let attrs = null;
    if (mode === 'satu') attrs = { fill: i === o.one ? COL.red : COL.soft };
    else if (!h) attrs = { fill: COL.ink };
    else if (mode === 'guru') attrs = { fill: COL.miss, stroke: COL.red, 'stroke-width': 12, 'stroke-dasharray': '28 18' };
    else if (mode === 'isi') attrs = { fill: COL.blue };
    else if (mode === 'jawab') attrs = { fill: COL.red };
    if (attrs) svgEl('path', Object.assign({ d: s.d }, attrs), g);
  });
  if (o.nums && hidden) {
    const ng = svgEl('g', { class: 'num' }, svg);
    sorted(hidden).forEach(i => {
      const s = c.strokes[i];
      svgEl('circle', { cx: s.label[0], cy: s.label[1], r: 58, fill: COL.red, stroke: '#fff', 'stroke-width': 8 }, ng);
      const t = svgEl('text', { x: s.label[0], y: s.label[1], fill: '#fff', 'font-size': 70, 'font-weight': 800, 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-family': 'Arial,sans-serif' }, ng);
      t.textContent = i + 1;
    });
  }
  return svg;
}

/* ---------- pinyin ---------- */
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

/* ---------- satu set soal ---------- */
function buildSet(text, specs, pys) {
  const all = [...String(text || '')].filter(ch => HAN.test(ch));
  if (!all.length) return null;
  const list = all.slice(0, MAX_CHARS);
  const auto = pinyinOf(list);
  const items = list.map((ch, k) => {
    const own = pys && pys[k] ? String(pys[k]).trim() : '';
    const it = { ch, py: own || auto[k], pyEdit: !!own, c: null, done: false, hidden: new Set(), manual: false, spec: specs && k < specs.length ? specs[k] : null };
    it.p = loadChar(ch).then(d => { it.c = d ? prepare(ch, d) : null; it.done = true; return it; });
    return it;
  });
  items.over = all.length > MAX_CHARS;
  return items;
}
const parseIdx = (sp, n) => String(sp).split('.').filter(x => x !== '').map(Number).filter(x => Number.isInteger(x) && x >= 0 && x < n);

/* ===================================================================
   MODE GURU
   =================================================================== */
const T = { items: [], ci: 0, text: '' };
let tStage = null;

function applySpec(it) {
  if (!it.c) return;
  const sp = it.spec, n = it.c.n;
  if (sp && typeof sp === 'object') { it.hidden = new Set(parseIdx((sp.h || []).join('.'), n)); it.manual = !!sp.m; return; }
  const r = typeof sp === 'string' ? /^r(1|2|12)$/.exec(sp) : null;
  if (sp == null || r) {
    if (r || S.cara === 'acak') { it.hidden = rollSet(n, r ? r[1] : S.jumlah); it.manual = false; }
    else { it.hidden = new Set(); it.manual = true; }
    return;
  }
  it.hidden = new Set(parseIdx(sp, n)); it.manual = true;
}

function tShow(text, specs, pys) {
  const items = buildSet(text, specs, pys);
  if (!items) { flash('Tulis minimal satu hanzi, contoh: 你好'); return false; }
  flash(items.over ? `Hanya ${MAX_CHARS} hanzi pertama yang dipakai.` : '');
  T.items = items; T.ci = 0; T.text = items.map(i => i.ch).join('');
  $('teks').value = T.text;
  renderTTiles();
  items.forEach((it, k) => it.p.then(() => {
    if (T.items !== items) return;
    applySpec(it);
    renderTTile(k);
    if (k === T.ci) tSelect(k);
    if (items.every(x => x.done)) saveDraft();
  }));
  tSelect(0);
  return true;
}
function renderTTiles() {
  const box = $('tChars');
  box.textContent = '';
  T.items.forEach((it, k) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'tile';
    b.onclick = () => tSelect(k);
    box.appendChild(b);
    renderTTile(k);
  });
  markTTiles();
}
function renderTTile(k) {
  const b = $('tChars').children[k], it = T.items[k];
  if (!b || !it) return;
  b.textContent = '';
  const p = document.createElement('span'); p.className = 'p'; p.textContent = it.py || '\u00a0'; b.appendChild(p);
  if (it.c) b.appendChild(miniSVG(it.c, it.hidden, 'guru'));
  else { const z = document.createElement('span'); z.className = 'z'; z.textContent = it.ch; b.appendChild(z); }
  const miss = it.done && !it.c, zero = it.c && !it.hidden.size;
  b.classList.toggle('miss', miss);
  b.classList.toggle('warn', !!zero);
  if (it.c) {
    const bd = document.createElement('span');
    bd.className = 'bdg' + (zero ? ' zero' : '');
    bd.textContent = zero ? '0' : '−' + it.hidden.size;
    b.appendChild(bd);
  }
  b.setAttribute('aria-label', miss ? `${it.ch} (data goresan belum ada)` : `${it.ch} ${it.py}, ${it.hidden.size} goresan hilang`);
  b.title = miss ? 'Data goresan belum ada — dilewati' : `${it.ch} · ${it.py} · ${it.hidden.size} goresan hilang`;
}
function markTTiles() {
  [...$('tChars').children].forEach((b, k) => b.setAttribute('aria-current', k === T.ci ? 'true' : 'false'));
  const cur = $('tChars').children[T.ci];
  if (cur && cur.scrollIntoView) cur.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  $('tPos').textContent = `${T.ci + 1}/${T.items.length}`;
  $('tPrev').disabled = T.ci <= 0;
  $('tNext').disabled = T.ci >= T.items.length - 1;
}
function tEmpty(t) { const e = $('tEmpty'); e.textContent = t; e.hidden = !t; }
function tSelect(i) {
  if (i < 0 || i >= T.items.length) return;
  T.ci = i;
  const it = T.items[i];
  markTTiles();
  $('tPy').textContent = it.py || '—';
  const svg = $('tBoard');
  const blank = () => { svg.textContent = ''; drawGrid(svgEl('g', {}, svg), S.grid, COL.grid, 8); $('tStrokes').textContent = ''; tStage = null; };
  const on = v => { $('tRoll').disabled = !v; $('tClear').disabled = !v; };
  if (!it.done) { blank(); tEmpty('Memuat goresan…'); on(false); $('tCount').innerHTML = 'Hilang <b>0</b> / 0'; return; }
  if (!it.c) {
    blank(); on(false);
    tEmpty(`Data goresan untuk 「${it.ch}」 belum tersedia${navigator.onLine === false ? ' (periksa internet)' : ''}. Hanzi ini dilewati.`);
    $('tCount').innerHTML = 'Hilang <b>0</b> / 0';
    return;
  }
  tEmpty(''); on(true);
  tBuild(it);
}
function tBuild(it) {
  const svg = $('tBoard');
  svg.textContent = '';
  drawGrid(svgEl('g', {}, svg), S.grid, COL.grid, 8);
  const g = svgEl('g', { transform: 'matrix(1 0 0 -1 0 900)' }, svg);
  const fills = it.c.strokes.map(s => { const p = svgEl('path', { d: s.d, class: 'stk' }, g); p.dataset.i = s.i; return p; });
  const nums = svgEl('g', { class: 'num' }, svg);
  tStage = { it, fills, nums };
  hovI = -1;
  const box = $('tStrokes');
  box.textContent = '';
  it.c.strokes.forEach(s => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'sb';
    b.appendChild(miniSVG(it.c, null, 'satu', { one: s.i }));
    const sp = document.createElement('span'); sp.textContent = s.i + 1; b.appendChild(sp);
    b.onclick = () => tToggle(s.i);
    box.appendChild(b);
  });
  tPaint();
}
function tPaint() {
  if (!tStage) return;
  const { it, fills, nums } = tStage;
  fills.forEach((f, i) => {
    const h = it.hidden.has(i);
    f.setAttribute('fill', h ? COL.miss : COL.ink);
    f.classList.toggle('hid', h);
  });
  nums.textContent = '';
  sorted(it.hidden).forEach(i => {
    const s = it.c.strokes[i];
    const g = svgEl('g', {}, nums);
    svgEl('circle', { cx: s.label[0], cy: s.label[1], r: 34 }, g);
    svgEl('text', { x: s.label[0], y: s.label[1] }, g).textContent = i + 1;
  });
  $('tCount').innerHTML = `Hilang <b>${it.hidden.size}</b> / ${it.c.n}`;
  [...$('tStrokes').children].forEach((b, i) => {
    b.setAttribute('aria-pressed', it.hidden.has(i) ? 'true' : 'false');
    b.setAttribute('aria-label', `Goresan ${i + 1}${it.hidden.has(i) ? ' (hilang)' : ''}`);
  });
  renderTTile(T.ci);
}
/* goresan mana yang diketuk guru: yang memuat titik itu, lalu yang garis tengahnya paling dekat */
function segDist(p, a, b) {
  const v = sub(b, a), w = sub(p, a), L2 = v[0] * v[0] + v[1] * v[1];
  const t = L2 ? clamp((w[0] * v[0] + w[1] * v[1]) / L2, 0, 1) : 0;
  return dist(p, [a[0] + t * v[0], a[1] + t * v[1]]);
}
function medDist(p, med) { let m = Infinity; for (let k = 1; k < med.length; k++) m = Math.min(m, segDist(p, med[k - 1], med[k])); return med.length > 1 ? m : dist(p, med[0]); }
function strokeAt(e) {
  if (!tStage) return -1;
  const r = $('tBoard').getBoundingClientRect();
  const p = [(e.clientX - r.left) / r.width * 1024, 900 - (e.clientY - r.top) / r.height * 1024];
  const { it, fills } = tStage;
  let inside = [];
  try { inside = fills.filter(f => f.isPointInFill && f.isPointInFill(new DOMPoint(p[0], p[1]))).map(f => +f.dataset.i); } catch (_) { inside = []; }
  const pool = inside.length ? inside : it.c.strokes.map(s => s.i);
  let best = -1, bd = Infinity;
  for (const i of pool) { const d = medDist(p, it.c.strokes[i].med); if (d < bd) { bd = d; best = i; } }
  return inside.length || bd <= 110 ? best : -1;
}
let hovI = -1;
function setHov(i) {
  if (hovI === i) return;
  if (tStage && tStage.fills[hovI]) tStage.fills[hovI].classList.remove('hov');
  hovI = i;
  if (tStage && tStage.fills[i]) tStage.fills[i].classList.add('hov');
  $('tBoard').style.cursor = i >= 0 ? 'pointer' : '';
}
function tToggle(i) {
  if (!tStage) return;
  const it = tStage.it;
  if (it.hidden.has(i)) it.hidden.delete(i); else it.hidden.add(i);
  it.manual = true;
  tPaint(); saveDraft();
}
function tRollOne(it) {
  if (!it.c) return;
  const old = it.hidden;
  let nw = rollSet(it.c.n, S.jumlah), k = 0;
  while (k++ < 10 && it.c.n > 1 && sameSet(nw, old)) nw = rollSet(it.c.n, S.jumlah);
  it.hidden = nw; it.manual = false;
}
function rollAll(onlyAuto) {
  T.items.forEach((it, k) => { if (it.c && (!onlyAuto || !it.manual)) { tRollOne(it); renderTTile(k); } });
  if (tStage) tPaint();
  saveDraft();
}

/* ---------- draf, tautan, riwayat ---------- */
function saveDraft() {
  if (!T.items.length || !T.items.every(i => i.done)) return;
  writeLS('lgh-draft', {
    t: T.text,
    s: T.items.map(i => ({ h: sorted(i.hidden), m: i.manual })),
    p: T.items.map(i => (i.pyEdit ? i.py : ''))
  });
}
function specOf(it) {
  if (!it.c) return '';
  if (S.cara === 'acak' && S.perSiswa && !it.manual) return 'r' + S.jumlah;
  return sorted(it.hidden).join('.');
}
function optCode(o) {
  return `${o.urut ? 1 : 0}${o.pinyin ? 1 : 0}${o.bayang ? 1 : 0}${o.hint}${o.len}${o.grid[0]}`;
}
function parseOpt(code) {
  const o = { urut: S.urut, pinyin: S.pinyin, bayang: S.bayang, hint: S.hint, len: S.len, grid: S.grid };
  if (!code || code.length < 6) return o;
  o.urut = code[0] === '1'; o.pinyin = code[1] === '1'; o.bayang = code[2] === '1';
  const h = +code[3]; if (HINTS.some(x => x[0] === h)) o.hint = h;
  if (LENS.some(x => x[0] === code[4])) o.len = code[4];
  const g = GRIDS.find(x => x[0][0] === code[5]); if (g) o.grid = g[0];
  return o;
}
function querySet() {
  const q = new URLSearchParams();
  q.set('m', 'siswa');
  q.set('t', T.text);
  q.set('h', T.items.map(specOf).join('_'));
  if (T.items.some(i => i.pyEdit)) q.set('p', T.items.map(i => (i.pyEdit ? i.py : '')).join('_'));
  q.set('o', optCode(S));
  return q;
}
const linkOf = q => location.href.split('#')[0] + '#' + q.toString();
function parseHash() {
  const raw = location.hash.slice(1);
  if (!raw) return null;
  let q;
  try { q = new URLSearchParams(raw); } catch (e) { return null; }
  const t = q.get('t');
  if (!t) {
    let plain = '';
    try { plain = decodeURIComponent(raw); } catch (e) { plain = ''; }
    return [...plain].some(ch => HAN.test(ch)) ? { t: plain } : null;
  }
  return { m: q.get('m'), t, h: q.has('h') ? q.get('h').split('_') : null, p: q.get('p') ? q.get('p').split('_') : null, o: q.get('o') };
}
/* semua hanzi siap dan punya goresan hilang? */
async function readyCheck() {
  if (!T.items.length) { flash('Tulis hanzi dulu.'); return false; }
  await Promise.all(T.items.map(i => i.p));
  if (!T.items.some(i => i.c)) { toast('Data goresan belum tersedia. Periksa internet.'); return false; }
  const k = T.items.findIndex(i => i.c && !i.hidden.size && !(S.cara === 'acak' && S.perSiswa && !i.manual));
  if (k >= 0) {
    tSelect(k);
    toast(`Hanzi 「${T.items[k].ch}」 belum punya goresan yang hilang. Ketuk goresannya dulu.`);
    return false;
  }
  return true;
}
function pushRecent(q) {
  const e = { t: q.get('t'), h: q.get('h') || '', p: q.get('p') || '' };
  let r = readLS('lgh-recent', []).filter(x => !(x.t === e.t && x.h === e.h && x.p === e.p));
  r.unshift(e); r = r.slice(0, 8);
  writeLS('lgh-recent', r);
  renderRecent();
}
function renderRecent() {
  const r = readLS('lgh-recent', []), row = $('recentRow');
  row.querySelectorAll('.chip').forEach(x => x.remove());
  r.forEach(e => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'chip recent';
    b.textContent = e.t.length > 8 ? e.t.slice(0, 8) + '…' : e.t;
    b.title = e.t;
    b.onclick = () => tShow(e.t, e.h.split('_'), e.p ? e.p.split('_') : null);
    row.appendChild(b);
  });
  row.hidden = !r.length;
}
async function copyLink() {
  if (!(await readyCheck())) return;
  const q = querySet(), url = linkOf(q);
  pushRecent(q);
  try { await navigator.clipboard.writeText(url); toast('Tautan siswa disalin. Bagikan ke siswa!'); }
  catch (e) { window.prompt('Salin tautan ini:', url); }
}
async function showQR() {
  if (!(await readyCheck())) return;
  const q = querySet(), url = linkOf(q);
  pushRecent(q);
  let svg = '';
  try { const qr = window.qrcode(0, 'M'); qr.addData(url); qr.make(); svg = qr.createSvgTag({ cellSize: 4, margin: 2, scalable: true }); }
  catch (e) { svg = '<p style="padding:20px;text-align:center">Tautan terlalu panjang untuk QR. Kurangi jumlah hanzi.</p>'; }
  $('qrBox').innerHTML = svg;
  $('qrLink').textContent = url;
  $('qrCopy').onclick = async () => {
    try { await navigator.clipboard.writeText(url); toast('Tautan disalin.'); } catch (e) { window.prompt('Salin tautan ini:', url); }
  };
  openDlg($('qrDlg'));
}
async function goStudent() {
  if (!(await readyCheck())) return;
  const q = querySet();
  pushRecent(q);
  try { history.replaceState(null, '', '#' + q.toString()); } catch (e) { /* abaikan */ }
  U.from = 'guru';
  startStudent(parseHash());
}

/* ---------- lembar kerja cetak ---------- */
async function printSheet() {
  if (!(await readyCheck())) return;
  const q = querySet(); pushRecent(q);
  const P_ = $('print');
  P_.textContent = '';
  const list = T.items.filter(i => i.c && i.hidden.size);
  const gc = '#f2a3aa';
  const page = (title, mode) => {
    const pg = document.createElement('div'); pg.className = 'pg';
    const h = document.createElement('h1'); h.textContent = title; pg.appendChild(h);
    if (mode === 'soal') {
      const who = document.createElement('p'); who.className = 'who';
      who.textContent = 'Nama: ______________________   Kelas: ________   Tanggal: ____________';
      pg.appendChild(who);
      const ins = document.createElement('p'); ins.className = 'ins';
      ins.textContent = 'Lengkapi goresan yang hilang pada setiap hanzi. Tulis dengan urutan goresan yang benar.';
      pg.appendChild(ins);
    } else {
      const ins = document.createElement('p'); ins.className = 'ins';
      ins.textContent = 'Goresan merah = goresan yang hilang. Angka = urutan goresan ke-berapa.';
      pg.appendChild(ins);
    }
    const cells = document.createElement('div'); cells.className = 'cells';
    list.forEach(it => {
      const cell = document.createElement('div'); cell.className = 'cell';
      const pp = document.createElement('div'); pp.className = 'pp'; pp.textContent = S.pinyin || mode !== 'soal' ? (it.py || '') : ''; cell.appendChild(pp);
      cell.appendChild(miniSVG(it.c, it.hidden, mode, { grid: true, gridColor: gc, gridW: 10, nums: mode === 'jawab' }));
      const nn = document.createElement('div'); nn.className = 'nn';
      nn.textContent = mode === 'soal' ? `${it.hidden.size} goresan hilang` : `${it.ch} · ${it.c.n} goresan`;
      cell.appendChild(nn);
      cells.appendChild(cell);
    });
    pg.appendChild(cells);
    P_.appendChild(pg);
  };
  page('Lengkapi Goresan Hanzi · 补笔画', 'soal');
  if (S.kunci) page('Kunci Jawaban · 答案', 'jawab');
  setTimeout(() => window.print(), 60);
}

/* ===================================================================
   MODE SISWA
   =================================================================== */
const U = { items: [], i: 0, O: null, from: 'link', text: '', specs: null, pys: null, busy: false, token: 0, skipped: 0 };
let sStage = null, drawing = null, uidN = 0;

function makeStu(it, hidden, rspec) {
  return { ch: it.ch, py: it.py, c: it.c, hidden, order: sorted(hidden), done: new Set(), miss: 0, missOn: 0, state: 'todo', stars: 0, rspec: rspec || null };
}
async function startStudent(h) {
  setMode('siswa');
  const tok = ++U.token;
  U.O = parseOpt(h.o);
  U.text = h.t; U.specs = h.h; U.pys = h.p;
  U.items = []; U.i = 0; U.busy = false;
  $('sChars').textContent = '';
  sStage = null;
  $('sBoard').textContent = '';
  sEmpty('Memuat soal…');
  sMsg('', '');
  const items = buildSet(h.t, h.h, h.p);
  if (!items) { sEmpty('Soal tidak ditemukan. Minta tautan baru dari guru.'); return; }
  await Promise.all(items.map(i => i.p));
  if (tok !== U.token) return;
  let skipped = 0;
  const list = [];
  items.forEach(it => {
    if (!it.c) { skipped++; return; }
    const sp = it.spec == null ? 'r12' : String(it.spec);
    const r = /^r(1|2|12)$/.exec(sp);
    const hidden = r ? rollSet(it.c.n, r[1]) : new Set(parseIdx(sp, it.c.n));
    if (!hidden.size) { skipped++; return; }
    list.push(makeStu(it, hidden, r ? r[1] : null));
  });
  U.items = list; U.skipped = skipped;
  if (!list.length) { sEmpty('Data goresan belum tersedia untuk soal ini. Periksa internet, lalu muat ulang.'); return; }
  sEmpty('');
  sInfo();
  renderSTiles();
  updateScore();
  sSelect(0);
  if (window.innerHeight < 900) {
    const top = $('sStage').getBoundingClientRect().top + window.scrollY - 8;
    if (top > 0) window.scrollTo({ top, behavior: 'smooth' });
  }
}
function sInfo() {
  const n = U.items.length;
  $('sInfo').innerHTML = '';
  $('sInfo').append(`Lengkapi goresan yang hilang · ${n} hanzi`);
  const sm = document.createElement('small');
  sm.textContent = 'Tulis goresan yang hilang langsung di kotak.' + (U.O.urut ? ' Ikuti urutan goresan yang benar.' : '') +
    (U.skipped ? ` (${U.skipped} hanzi dilewati karena datanya belum ada.)` : '');
  $('sInfo').appendChild(sm);
}
function renderSTiles() {
  const box = $('sChars');
  box.textContent = '';
  U.items.forEach((it, k) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'tile';
    b.onclick = () => sSelect(k);
    box.appendChild(b);
    renderSTile(k);
  });
  markSTiles();
}
function renderSTile(k) {
  const b = $('sChars').children[k], it = U.items[k];
  if (!b || !it) return;
  b.textContent = '';
  const p = document.createElement('span'); p.className = 'p'; p.textContent = U.O.pinyin ? (it.py || '\u00a0') : `${k + 1}`; b.appendChild(p);
  b.appendChild(miniSVG(it.c, it.hidden, it.state === 'done' ? 'isi' : it.state === 'shown' ? 'jawab' : 'soal'));
  if (it.state !== 'todo') {
    const bd = document.createElement('span');
    bd.className = 'bdg ' + (it.state === 'done' ? 'ok' : 'show');
    bd.textContent = it.state === 'done' ? it.stars + '★' : '✓';
    b.appendChild(bd);
  }
  b.setAttribute('aria-label', `Hanzi ${k + 1}${it.state === 'done' ? ', selesai ' + it.stars + ' bintang' : it.state === 'shown' ? ', jawaban dilihat' : ''}`);
}
function markSTiles() {
  [...$('sChars').children].forEach((b, k) => b.setAttribute('aria-current', k === U.i ? 'true' : 'false'));
  const cur = $('sChars').children[U.i];
  if (cur && cur.scrollIntoView) cur.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  $('sPos').textContent = `${U.i + 1}/${U.items.length}`;
  $('sPrev').disabled = U.i <= 0;
  $('sNextNav').disabled = U.i >= U.items.length - 1;
}
function sEmpty(t) { const e = $('sEmpty'); e.textContent = t; e.hidden = !t; }
function sMsg(t, cls) { const m = $('sMsg'); m.textContent = t; m.className = 'qmsg' + (cls ? ' ' + cls : ''); }
function updateScore() {
  const got = U.items.reduce((a, it) => a + it.stars, 0);
  $('sScore').textContent = '★ ' + got;
}
function sSelect(i) {
  if (i < 0 || i >= U.items.length) return;
  U.i = i; U.busy = false; drawing = null;
  const it = U.items[i];
  markSTiles();
  $('sPy').textContent = U.O.pinyin ? (it.py || '') : '';
  $('sPy').hidden = !U.O.pinyin;
  sBuild(it);
  const m = it.order.length;
  if (it.state === 'todo') sMsg(m === 1 ? 'Ada 1 goresan yang hilang. Tulis di bagian yang kosong!' : `Ada ${m} goresan yang hilang. Tulis di bagian yang kosong!`, 'info');
  else if (it.state === 'done') sMsg(doneText(it), 'done');
  else sMsg('Ini jawabannya (merah). Tekan Ulangi untuk mencoba sendiri.', '');
  sButtons();
}
function sButtons() {
  const it = U.items[U.i];
  $('sShow').disabled = !it || it.state !== 'todo';
  const last = U.i >= U.items.length - 1;
  $('sNext').querySelector('span').textContent = last ? 'Selesai' : 'Berikutnya';
  $('sNext').setAttribute('aria-label', last ? 'Selesai' : 'Berikutnya');
  $('sNext').classList.toggle('pulse', !!it && it.state !== 'todo');
}
function sBuild(it) {
  const svg = $('sBoard');
  svg.textContent = '';
  drawGrid(svgEl('g', {}, svg), U.O.grid, COL.grid, 8);
  const g = svgEl('g', { transform: 'matrix(1 0 0 -1 0 900)' }, svg);
  const defs = svgEl('defs', {}, g);
  const ghost = svgEl('g', {}, g), fixed = svgEl('g', {}, g), fg = svgEl('g', {}, g), mg = svgEl('g', {}, g);
  const uid = 'lg' + (++uidN);
  const fills = [], masks = [];
  it.c.strokes.forEach((s, i) => {
    if (!it.hidden.has(i)) { svgEl('path', { d: s.d, fill: COL.ink }, fixed); fills.push(null); masks.push(null); return; }
    if (U.O.bayang) svgEl('path', { d: s.d, fill: COL.ghost }, ghost);
    const id = uid + '-' + i;
    svgEl('path', { d: s.d }, svgEl('clipPath', { id }, defs));
    const f = svgEl('path', { d: s.d, fill: COL.blue }, fg);
    fills.push(f);
    const m = svgEl('path', {
      d: s.mpath, fill: 'none', stroke: COL.blue, 'stroke-width': 200, 'stroke-linecap': 'round', 'stroke-linejoin': 'round',
      'clip-path': `url(#${id})`, 'stroke-dasharray': s.dash + ' ' + s.dash, 'stroke-dashoffset': s.dash
    }, mg);
    m.style.display = 'none';
    masks.push(m);
  });
  const inkG = svgEl('g', {}, svg);
  sStage = { it, fills, masks, inkG };
  sPaint();
}
function sPaint() {
  if (!sStage) return;
  const { it, fills } = sStage;
  fills.forEach((f, i) => {
    if (!f) return;
    const doneBy = it.done.has(i);
    const show = doneBy || it.state === 'shown';
    f.style.display = show ? '' : 'none';
    f.setAttribute('fill', doneBy ? COL.blue : COL.red);
  });
  $('sCount').innerHTML = `Lengkapi <b>${it.done.size}</b> / ${it.order.length}`;
}
const ease = t => 0.55 * t + 0.45 * (0.5 - 0.5 * Math.cos(Math.PI * t));
function animStroke(i, color, ms, hold) {
  const st = sStage;
  return new Promise(res => {
    const m = st.masks[i], s = st.it.c.strokes[i];
    if (!m) { res(); return; }
    m.setAttribute('stroke', color);
    m.style.display = '';
    m.style.opacity = '';
    m.style.transition = '';
    const t0 = performance.now();
    const step = t => {
      if (sStage !== st) { res(); return; }
      const p = Math.min(1, (t - t0) / ms);
      m.setAttribute('stroke-dashoffset', (s.dash * (1 - ease(p))).toFixed(1));
      if (p < 1) { requestAnimationFrame(step); return; }
      const end = () => { m.style.display = 'none'; m.style.opacity = ''; m.style.transition = ''; m.setAttribute('stroke-dashoffset', s.dash); res(); };
      if (hold) {
        setTimeout(() => {
          if (sStage !== st) { res(); return; }
          m.style.transition = 'opacity .4s'; m.style.opacity = '0';
          setTimeout(end, 420);
        }, hold);
      } else end();
    };
    requestAnimationFrame(step);
  });
}
const strokeMs = s => clamp(220 + s.len * 0.45, 260, 650);

/* ---------- menggambar ---------- */
function toView(e) {
  const r = $('sBoard').getBoundingClientRect();
  return [(e.clientX - r.left) / r.width * 1024, (e.clientY - r.top) / r.height * 1024];
}
function onDown(e) {
  if (!sStage || sStage.it.state !== 'todo' || U.busy || drawing) return;
  if (e.pointerType === 'mouse' && e.button !== 0) return;
  e.preventDefault();
  try { $('sBoard').setPointerCapture(e.pointerId); } catch (_) { /* abaikan */ }
  audioUnlock();
  const p = toView(e);
  const el = svgEl('polyline', { class: 'ink', stroke: COL.blue, 'stroke-width': 30, points: P(p) }, sStage.inkG);
  drawing = { id: e.pointerId, pts: [p], el, st: sStage };
}
function onMove(e) {
  if (!drawing || e.pointerId !== drawing.id) return;
  e.preventDefault();
  const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [e];
  for (const ev of (evs.length ? evs : [e])) {
    const p = toView(ev), l = drawing.pts[drawing.pts.length - 1];
    if (dist(p, l) >= 3) drawing.pts.push(p);
  }
  drawing.el.setAttribute('points', drawing.pts.map(P).join(' '));
}
function onUp(e) {
  if (!drawing || e.pointerId !== drawing.id) return;
  const d = drawing; drawing = null;
  if (d.st !== sStage) { d.el.remove(); return; }
  const pts = d.pts.map(p => [p[0], 900 - p[1]]);
  if (e.type === 'pointercancel' || polyLen(pts) < 14) { d.el.remove(); return; }
  const it = sStage.it;
  const res = judge(it, pts, U.O);
  if (!res) { d.el.remove(); return; }
  if (res.ok) {
    d.el.classList.add('gone');
    setTimeout(() => d.el.remove(), 300);
    it.done.add(res.i);
    it.missOn = 0;
    sfx('ok');
    const st = sStage;
    animStroke(res.i, COL.blue, strokeMs(it.c.strokes[res.i])).then(() => { if (sStage === st) sPaint(); });
    $('sCount').innerHTML = `Lengkapi <b>${it.done.size}</b> / ${it.order.length}`;
    const rem = it.order.length - it.done.size;
    if (rem > 0) sMsg(`Benar! Masih ${rem} goresan lagi.`, 'ok');
    else complete(it);
    return;
  }
  d.el.setAttribute('stroke', COL.red);
  requestAnimationFrame(() => d.el.classList.add('bad'));
  setTimeout(() => d.el.remove(), 1100);
  it.miss++; it.missOn++;
  sfx('bad');
  const why = {
    urut: 'Bentuknya benar, tapi belum gilirannya. Tulis dulu goresan hilang yang lebih awal.',
    balik: 'Arah goresannya terbalik. Mulai dari ujung yang lain.',
    ada: 'Goresan itu sudah ada. Isi bagian yang masih kosong.',
    salah: 'Belum tepat. Perhatikan bagian yang kosong, lalu coba lagi.'
  }[res.why] || 'Belum tepat, coba lagi.';
  const hintNow = U.O.hint && it.missOn >= U.O.hint;
  sMsg(why + (hintNow ? ' Lihat petunjuk kuning.' : ''), 'bad');
  if (hintNow) {
    const next = it.order.find(i => !it.done.has(i));
    if (next != null) animStroke(next, COL.yellow, Math.max(500, strokeMs(it.c.strokes[next]) * 1.4), 650);
  }
}
function doneText(it) {
  const head = it.stars === 3 ? 'Hebat' : it.stars === 2 ? 'Bagus' : 'Selesai';
  return `${'★'.repeat(it.stars)}${'☆'.repeat(3 - it.stars)}  ${head}, 「${it.ch}」 sudah lengkap! ${it.miss ? it.miss + '× salah.' : 'Tanpa salah!'}`;
}
function complete(it) {
  it.state = 'done';
  it.stars = it.miss === 0 ? 3 : it.miss <= 2 ? 2 : 1;
  setTimeout(() => sfx('win'), 220);
  sMsg(doneText(it), 'done');
  renderSTile(U.i);
  updateScore();
  sButtons();
  maybeFinish();
}
function maybeFinish() {
  if (U.items.length && U.items.every(x => x.state !== 'todo')) setTimeout(() => { if (U.items.every(x => x.state !== 'todo')) showSummary(); }, 1200);
}
async function showAnswer() {
  const it = U.items[U.i];
  if (!it || it.state !== 'todo' || U.busy) return;
  U.busy = true;
  const st = sStage;
  it.state = 'shown'; it.stars = 0;
  sMsg('Perhatikan goresan yang hilang…', 'info');
  sButtons();
  for (const i of it.order) {
    if (it.done.has(i)) continue;
    await animStroke(i, COL.red, strokeMs(it.c.strokes[i]) + 250);
    if (sStage !== st) return;
    st.fills[i].setAttribute('fill', COL.red); st.fills[i].style.display = '';
    await new Promise(r => setTimeout(r, 250));
  }
  if (sStage !== st) return;
  U.busy = false;
  sPaint();
  sMsg('Ini jawabannya (merah). Tekan Ulangi untuk mencoba sendiri.', '');
  renderSTile(U.i);
  updateScore();
  sButtons();
  maybeFinish();
}
function resetItem(it) { it.done = new Set(); it.miss = 0; it.missOn = 0; it.state = 'todo'; it.stars = 0; }
function again() {
  const it = U.items[U.i];
  if (!it) return;
  resetItem(it);
  renderSTile(U.i); updateScore();
  sSelect(U.i);
}
function sNext() {
  if (U.i < U.items.length - 1) { sSelect(U.i + 1); return; }
  const k = U.items.findIndex(x => x.state === 'todo');
  if (k >= 0) { sSelect(k); toast('Masih ada hanzi yang belum dikerjakan.'); return; }
  showSummary();
}
function showSummary() {
  const dlg = $('sumDlg');
  if (dlg.open) return;
  const total = U.items.length * 3, got = U.items.reduce((a, x) => a + x.stars, 0);
  const pct = total ? got / total : 0;
  $('sumStars').textContent = pct >= 0.85 ? '★★★' : pct >= 0.5 ? '★★☆' : pct > 0 ? '★☆☆' : '☆☆☆';
  $('sumText').textContent = `Kamu mengumpulkan ${got} dari ${total} bintang.` + (pct >= 0.85 ? ' Luar biasa!' : pct >= 0.5 ? ' Bagus, terus berlatih!' : ' Ayo coba lagi!');
  const box = $('sumList');
  box.textContent = '';
  U.items.forEach(it => {
    const d = document.createElement('div');
    d.appendChild(miniSVG(it.c, it.hidden, it.state === 'done' ? 'isi' : 'jawab'));
    const b = document.createElement('b'); b.textContent = it.state === 'done' ? '★'.repeat(it.stars) : '—'; d.appendChild(b);
    box.appendChild(d);
  });
  $('sumNew').hidden = !U.items.some(x => x.rspec);
  openDlg(dlg);
}
function againAll(reroll) {
  U.items.forEach(it => {
    if (reroll && it.rspec) { it.hidden = rollSet(it.c.n, it.rspec); it.order = sorted(it.hidden); }
    resetItem(it);
  });
  closeDlg($('sumDlg'));
  renderSTiles(); updateScore(); sSelect(0);
}

/* ---------- suara kecil (Web Audio) ---------- */
let actx = null;
function audioUnlock() {
  if (!S.sound) return;
  try { actx = actx || new (window.AudioContext || window.webkitAudioContext)(); if (actx.state === 'suspended') actx.resume(); } catch (e) { actx = null; }
}
function tone(freqs, dur, type, gap, vol) {
  if (!S.sound) return;
  audioUnlock();
  if (!actx) return;
  const t0 = actx.currentTime + 0.01;
  freqs.forEach((f, k) => {
    const o = actx.createOscillator(), g = actx.createGain(), t = t0 + k * gap;
    o.type = type; o.frequency.value = f;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + 0.015);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(actx.destination);
    o.start(t); o.stop(t + dur + 0.02);
  });
}
function sfx(k) {
  if (k === 'ok') tone([784, 1175], 0.16, 'sine', 0.08, 0.16);
  else if (k === 'bad') tone([233, 196], 0.18, 'triangle', 0.1, 0.12);
  else if (k === 'win') tone([659, 784, 988, 1319], 0.2, 'sine', 0.09, 0.14);
}

/* ---------- mode, dialog, pesan ---------- */
function setMode(m) {
  if (document.body.classList.contains('big')) toggleBig();
  $('guru').hidden = m !== 'guru';
  $('siswa').hidden = m !== 'siswa';
  $('tagline').textContent = m === 'siswa'
    ? 'Lengkapi goresan yang hilang dengan urutan yang benar.'
    : 'Guru menulis hanzi, beberapa goresan dihilangkan, siswa melengkapinya.';
  window.scrollTo(0, 0);
}
function backToGuru() {
  U.token++;
  closeDlg($('sumDlg'));
  setMode('guru');
  if (!(U.from === 'guru' && T.items.length)) {
    const O = U.O || {};
    ['urut', 'pinyin', 'bayang', 'hint', 'len', 'grid'].forEach(k => { if (O[k] !== undefined) S[k] = O[k]; });
    const r = (U.specs || []).map(x => /^r(1|2|12)$/.exec(x || '')).find(Boolean);
    if (r) { S.cara = 'acak'; S.perSiswa = true; S.jumlah = r[1]; }
    saveSet(); syncSettingsUI();
    tShow(U.text, U.specs, U.pys);
  } else tSelect(T.ci);
  U.from = 'guru';
  try { history.replaceState(null, '', location.pathname + location.search); } catch (e) { /* abaikan */ }
}
function openDlg(d) { if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', ''); }
function closeDlg(d) { if (d.open) { if (d.close) d.close(); else d.removeAttribute('open'); } }
function flash(t) { const m = $('msg'); m.textContent = t; m.hidden = !t; }
let toastT = 0;
function toast(t) {
  let e = document.querySelector('.toast');
  if (!e) { e = document.createElement('div'); e.className = 'toast'; e.setAttribute('role', 'status'); document.body.appendChild(e); }
  e.textContent = t; e.hidden = false;
  clearTimeout(toastT); toastT = setTimeout(() => { e.hidden = true; }, 2800);
}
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

/* ---------- pengaturan UI ---------- */
const SEGS = [['caraSeg', 'cara', CARA], ['jumlahSeg', 'jumlah', JUMLAH], ['hintSeg', 'hint', HINTS], ['lenSeg', 'len', LENS], ['gridSeg', 'grid', GRIDS]];
function initSettings() {
  SEGS.forEach(([id, key, opts]) => {
    const box = $(id);
    opts.forEach(([v, lbl]) => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = lbl; b.dataset.v = String(v);
      if (key === 'grid' && v !== 'kosong') b.className = 'zh';
      b.onclick = () => {
        const old = S[key];
        S[key] = typeof DEF[key] === 'number' ? +v : v;
        saveSet(); syncSettingsUI();
        if (old === S[key]) return;
        if (key === 'jumlah') rollAll(true);
        if (key === 'cara' && S.cara === 'acak') {
          T.items.forEach((it, k) => { if (it.c && !it.hidden.size) { tRollOne(it); renderTTile(k); } });
          if (tStage) tPaint();
          saveDraft();
        }
        if (key === 'cara' && S.cara === 'pilih') toast('Ketuk goresan pada kotak untuk menghilangkan atau memunculkannya.');
        if (key === 'grid' && tStage) tBuild(tStage.it);
      };
      box.appendChild(b);
    });
  });
  const bind = (id, key) => { const el = $(id); el.onchange = () => { S[key] = el.checked; saveSet(); syncSettingsUI(); }; };
  bind('optPerSiswa', 'perSiswa'); bind('optUrut', 'urut'); bind('optPinyin', 'pinyin'); bind('optBayang', 'bayang'); bind('optKunci', 'kunci');
  syncSettingsUI();
}
function syncSettingsUI() {
  SEGS.forEach(([id, key]) => $(id).querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === String(S[key]) ? 'true' : 'false')));
  $('optPerSiswa').checked = S.perSiswa; $('optUrut').checked = S.urut; $('optPinyin').checked = S.pinyin;
  $('optBayang').checked = S.bayang; $('optKunci').checked = S.kunci;
  const acak = S.cara === 'acak';
  $('acakAct').hidden = !acak;
  $('perSiswaCk').hidden = !acak;
  $('soundBtn').setAttribute('aria-pressed', S.sound ? 'true' : 'false');
}

/* ---------- sambungan tombol ---------- */
function startFromHash() {
  const h = parseHash();
  if (h && h.m === 'siswa') { U.from = 'link'; startStudent(h); return; }
  setMode('guru');
  if (h) {
    if (h.o) { const O = parseOpt(h.o); Object.assign(S, O); saveSet(); syncSettingsUI(); }
    tShow(h.t, h.h, h.p);
    return;
  }
  const d = readLS('lgh-draft', null);
  if (d && d.t && tShow(d.t, d.s, d.p)) return;
  tShow('你好');
}
function init() {
  $('ver').textContent = 'v' + VERSION;
  $('verFoot').textContent = 'v' + VERSION;
  const ex = $('examples');
  EXAMPLES.forEach(t => { const b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = t; b.onclick = () => tShow(t); ex.appendChild(b); });
  renderRecent();
  initSettings();
  $('form').onsubmit = e => { e.preventDefault(); $('teks').blur(); tShow($('teks').value); };
  $('tPrev').onclick = () => tSelect(T.ci - 1);
  $('tNext').onclick = () => tSelect(T.ci + 1);
  $('tRoll').onclick = () => { const it = T.items[T.ci]; if (!it || !it.c) return; tRollOne(it); tPaint(); saveDraft(); };
  $('tClear').onclick = () => { const it = T.items[T.ci]; if (!it || !it.c) return; it.hidden = new Set(); it.manual = true; tPaint(); saveDraft(); };
  $('rollAll').onclick = () => rollAll(false);
  $('tPy').onclick = () => {
    const it = T.items[T.ci];
    if (!it) return;
    const v = window.prompt(`Ubah pinyin untuk 「${it.ch}」:`, it.py);
    if (v === null) return;
    it.py = v.trim().replace(/_/g, ' '); it.pyEdit = true;
    $('tPy').textContent = it.py || '—'; renderTTile(T.ci); saveDraft();
  };
  const tb = $('tBoard');
  tb.addEventListener('click', e => { const i = strokeAt(e); if (i >= 0) tToggle(i); });
  tb.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') setHov(strokeAt(e)); });
  tb.addEventListener('pointerleave', () => setHov(-1));
  $('startStu').onclick = goStudent;
  $('copyLink').onclick = copyLink;
  $('qrBtn').onclick = showQR;
  $('printBtn').onclick = printSheet;
  $('qrClose').onclick = () => closeDlg($('qrDlg'));

  const sb = $('sBoard');
  sb.addEventListener('pointerdown', onDown);
  sb.addEventListener('pointermove', onMove);
  sb.addEventListener('pointerup', onUp);
  sb.addEventListener('pointercancel', onUp);
  sb.addEventListener('lostpointercapture', e => { if (drawing && e.pointerId === drawing.id) onUp(e); });
  $('sPrev').onclick = () => sSelect(U.i - 1);
  $('sNextNav').onclick = () => sSelect(U.i + 1);
  $('sNext').onclick = sNext;
  $('sAgain').onclick = again;
  $('sShow').onclick = showAnswer;
  $('bigOn').onclick = toggleBig;
  $('bigOff').onclick = toggleBig;
  $('toGuru').onclick = backToGuru;
  $('soundBtn').onclick = () => { S.sound = !S.sound; saveSet(); syncSettingsUI(); if (S.sound) sfx('ok'); };
  $('sumClose').onclick = () => closeDlg($('sumDlg'));
  $('sumAgain').onclick = () => againAll(false);
  $('sumNew').onclick = () => againAll(true);
  document.addEventListener('keydown', e => {
    if ($('siswa').hidden) return;
    const tg = e.target;
    if (tg.closest && tg.closest('input,textarea,select,[contenteditable],dialog')) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    switch (e.key) {
      case 'ArrowRight': case 'PageDown': e.preventDefault(); sSelect(U.i + 1); break;
      case 'ArrowLeft': case 'PageUp': e.preventDefault(); sSelect(U.i - 1); break;
      case 'r': case 'R': e.preventDefault(); again(); break;
      case 'f': case 'F': e.preventDefault(); toggleBig(); break;
      case 'Escape': if (document.body.classList.contains('big') && !document.fullscreenElement) toggleBig(); break;
    }
  });
  window.addEventListener('hashchange', startFromHash);
  startFromHash();
}
init();
})();
