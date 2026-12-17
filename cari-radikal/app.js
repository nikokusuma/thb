/* Cari Hanzi per Radikal v1.0.0 — Ruang Aplikasi THB
   Pilih/ketik radikal (部首) → semua hanzi yang memakainya, lengkap dengan pinyin dan arti.
   Data: data-umum.js (3.545 hanzi umum, arti Indonesia), data-jarang.js (dimuat bila diminta),
   data-bagian.js (nomor goresan tiap komponen, untuk menyorot bagian hanzi),
   goresan dari ../urutan-goresan/data/ dengan cadangan CDN jsDelivr. */
(() => {
'use strict';

const VERSION = '1.0.0';
const STROKES_LOCAL = '../urutan-goresan/data/';
const CDN = 'https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0.1/';
const NS = 'http://www.w3.org/2000/svg';
const COL = { ink: '#14213d', red: '#e63946', blue: '#1d4ed8', ghost: '#e7e1d3', grid: '#ef8f97' };
const POP = ['氵', '亻', '扌', '口', '木', '艹', '讠', '女', '忄', '纟', '钅', '土', '日', '月', '辶', '宀', '火', '目', '犭', '足',
  '⺮', '疒', '雨', '车', '马', '鸟', '鱼', '门', '刂', '贝', '王', '石', '禾', '米', '虫', '衤', '礻', '饣', '山', '页', '冫', '力'];
const HINT_N = 16;           // jumlah chip populer di kotak pencarian
const PAGE = 240;            // kartu per bagian sebelum tombol "tampilkan semua"
const HAN = /\p{Script=Han}/u;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));

function readLS(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
function writeLS(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* mode privat */ } }
const SET = Object.assign({ sort: 'f', hsk: 0, showP: true, showA: true, showR: false }, readLS('cr-set', {}));
const saveSet = () => writeLS('cr-set', SET);

/* ================= data ================= */
const RADS = (window.CR_RADIKAL || []).map(([k, v, s, p, a, n]) => ({ k, v: v.split(' '), s, p, a, n }));
const RK = new Map(), V2K = new Map();
RADS.forEach(r => { RK.set(r.k, r); r.v.forEach(x => V2K.set(x, r.k)); });

const ITEMS = [], BYC = new Map(), BYR = new Map(), BYK = new Map();
let commonN = 0;
const toneless = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ü/g, 'u').toLowerCase();
function pushTo(map, key, v) { let a = map.get(key); if (!a) map.set(key, a = []); a.push(v); }
function addRows(text, rare) {
  for (const ln of text.split('\n')) {
    if (!ln) continue;
    const f = ln.split('|');
    if (BYC.has(f[0])) continue;
    const it = { c: f[0], p: f[1], a: f[2], r: f[3], s: +f[4] || 0, h: +f[5] || 0, k: Array.from(f[6] || ''), rare, i: ITEMS.length };
    it.pt = toneless(it.p);
    ITEMS.push(it); BYC.set(it.c, it);
    pushTo(BYR, it.r, it);
    for (const x of it.k) pushTo(BYK, x, it);
  }
}
addRows(window.CR_UMUM || '', false);
commonN = ITEMS.length;

function groupCount(r) { let n = 0; for (const v of r.v) n += (BYR.get(v) || []).filter(it => !it.rare).length; return n; }
RADS.forEach(r => { r.count = groupCount(r); });

let rareP = null;
function loadRare() {
  if (!rareP) rareP = loadScript('data-jarang.js').then(() => { addRows(window.CR_JARANG || '', true); }).catch(e => { rareP = null; throw e; });
  return rareP;
}
let bagP = null; const BAG = new Map();
function loadBag() {
  if (!bagP) bagP = loadScript('data-bagian.js').then(() => {
    for (const ln of (window.CR_BAGIAN || '').split('\n')) {
      const j = ln.indexOf(':'); if (j < 0) continue;
      const c = ln.slice(0, j), o = {};
      for (const part of ln.slice(j + 1).split(',')) {
        const m = part.match(/^(\D+?)([\d.\-]+)$/u); if (!m) continue;
        const idx = [];
        for (const rg of m[2].split('.')) {
          const [a, b] = rg.split('-').map(Number);
          for (let x = a; x <= (isNaN(b) ? a : b); x++) idx.push(x);
        }
        o[m[1]] = idx;
      }
      BAG.set(c, o);
    }
  }).catch(() => { bagP = null; });
  return bagP;
}
function loadScript(src) {
  return new Promise((res, rej) => {
    const s = document.createElement('script');
    s.src = src; s.onload = res; s.onerror = () => rej(new Error('gagal memuat ' + src));
    document.head.appendChild(s);
  });
}

/* ---------- data goresan (sama dengan aplikasi Urutan Goresan) ---------- */
const shardP = new Map(), charP = new Map();
const shardName = ch => (ch.codePointAt(0) % 256).toString(16).padStart(2, '0');
function loadShard(h) {
  if (!shardP.has(h)) {
    shardP.set(h, fetch(STROKES_LOCAL + h + '.json')
      .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .catch(() => { shardP.delete(h); return {}; }));
  }
  return shardP.get(h);
}
function loadStrokes(ch) {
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

/* ================= keadaan ================= */
const st = { key: null, q: null, variant: null, s1: [], s2: [], list: [], full: { 1: false, 2: false }, idx: -1 };

function forms() {
  if (!st.q) return [];
  if (st.key) return st.variant ? [st.variant] : RK.get(st.key).v;
  return [st.q];
}
function passes(it) {
  if (it.rare && !SET.showR) return false;
  if (SET.hsk > 0 && !(it.h > 0 && it.h <= SET.hsk)) return false;
  return true;
}
const SORTS = {
  f: (a, b) => a.i - b.i,
  s: (a, b) => a.s - b.s || a.i - b.i,
  p: (a, b) => a.pt.localeCompare(b.pt) || a.i - b.i
};
function compute() {
  const fs = forms(), seen = new Set(), s1 = [], s2 = [];
  if (st.key) for (const f of fs) for (const it of BYR.get(f) || []) if (!seen.has(it)) { seen.add(it); if (passes(it)) s1.push(it); }
  for (const f of fs) for (const it of BYK.get(f) || []) if (!seen.has(it)) { seen.add(it); if (passes(it)) s2.push(it); }
  const cmp = SORTS[SET.sort] || SORTS.f;
  s1.sort(cmp); s2.sort(cmp);
  st.s1 = s1; st.s2 = s2; st.list = s1.concat(s2);
}

/* ================= tampilan: pemilih radikal ================= */
function tile(r, cls) {
  const z = r.k;
  return `<button class="rt${r.count ? '' : ' none'}${cls ? ' ' + cls : ''}" type="button" data-k="${esc(r.k)}" title="${esc(r.v.join(' · ') + ' — ' + r.p + ' · ' + r.a)}"${st.key === r.k ? ' aria-current="true"' : ''}>
    <span class="z">${esc(z)}</span><span class="m">${esc(r.a.split(/[;,]/)[0])}</span><span class="c">${r.count}</span></button>`;
}
function renderPicker() {
  const pop = POP.map(k => RK.get(k)).filter(Boolean);
  let h = `<div class="grp pop"><h3>Paling sering dipakai</h3><div class="rgrid">${pop.map(r => tile(r)).join('')}</div></div>`;
  const by = new Map();
  RADS.forEach(r => pushTo(by, r.s, r));
  [...by.keys()].sort((a, b) => a - b).forEach(s => {
    h += `<div class="grp"><h3>${s} goresan</h3><div class="rgrid">${by.get(s).map(r => tile(r)).join('')}</div></div>`;
  });
  $('pickerBody').innerHTML = h;
  $('pop').innerHTML = '<b>Populer:</b>' + pop.slice(0, HINT_N).map(r =>
    `<button class="chip" type="button" data-k="${esc(r.k)}" title="${esc(r.p + ' · ' + r.a)}">${esc(r.k)}</button>`).join('');
}
function markPicker() {
  document.querySelectorAll('.rt').forEach(b => {
    if (b.dataset.k === st.key) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
  });
}

/* ================= tampilan: hasil ================= */
function card(it, n) {
  const lv = it.h ? `<span class="lv">HSK ${it.h}</span>` : '';
  return `<button class="hz${it.rare ? ' rare' : ''}" type="button" data-n="${n}" title="${esc(it.c + ' · ' + it.p + ' · ' + it.a)}">${lv}<span class="st">${it.s}画</span>
    <span class="z">${esc(it.c)}</span><span class="p">${esc(it.p)}</span><span class="a${it.rare ? ' en' : ''}">${esc(it.a || '—')}</span></button>`;
}
function gridCls() { return 'grid' + (SET.showP ? '' : ' no-p') + (SET.showA ? '' : ' no-a'); }
function section(no, arr, offset, title, sub) {
  if (!arr.length) return '';
  const lim = st.full[no] ? arr.length : Math.min(arr.length, PAGE);
  let h = `<h2 class="sec${no === 2 ? ' b' : ''}"><span class="dot"></span>${title}<span class="n">${arr.length}</span>${sub ? `<small>${sub}</small>` : ''}</h2>`;
  h += `<div class="${gridCls()}">${arr.slice(0, lim).map((it, j) => card(it, offset + j)).join('')}</div>`;
  if (lim < arr.length) h += `<div class="more"><button class="btn sm" type="button" data-more="${no}">Tampilkan semua (${arr.length})</button></div>`;
  return h;
}
function formsLabel() {
  return forms().map(f => `<span class="zh">${esc(f)}</span>`).join(' / ');
}
function renderInfo() {
  const box = $('radinfo');
  const n1 = st.s1.length, n2 = st.s2.length;
  const filt = [];
  if (SET.hsk > 0) filt.push(SET.hsk === 1 ? 'HSK 1' : 'HSK 1–' + SET.hsk);
  if (SET.showR) filt.push('termasuk hanzi jarang');
  const filtTxt = filt.length ? ` <span style="color:var(--ink-2)">(${filt.join(', ')})</span>` : '';
  if (st.key) {
    const r = RK.get(st.key);
    const big = st.variant || r.k;
    let vch = '';
    if (r.v.length > 1) {
      vch = `<div class="vchips no-print">Bentuk:<button class="chip all" type="button" data-v="" aria-pressed="${!st.variant}">Semua</button>` +
        r.v.map(v => `<button class="chip" type="button" data-v="${esc(v)}" aria-pressed="${st.variant === v}">${esc(v)}<small>${(BYR.get(v) || []).filter(it => !it.rare).length}</small></button>`).join('') + '</div>';
    }
    box.innerHTML = `<div class="rad-big">${esc(big)}</div>
      <div class="rad-txt">
        <h2>Radikal <span class="zh">${esc(r.v.join(' '))}</span><span class="py">${esc(r.p)}</span></h2>
        <div class="rad-name">Arti: <b>${esc(r.a)}</b> · ${r.s} goresan${r.n ? ` · <span class="zh">${esc(r.n)}</span>` : ''}</div>
        ${vch}
        <p class="stat"><b>${n1}</b> hanzi memakai ${formsLabel()} sebagai radikal utama${n2 ? `, dan <b>${n2}</b> hanzi lain mengandung bagian ini` : ''}.${filtTxt}</p>
      </div>`;
  } else {
    const own = BYC.get(st.q);
    let ownTxt = '';
    if (own) {
      const rk = V2K.get(own.r);
      ownTxt = ` Radikal utama <span class="zh">${esc(st.q)}</span> sendiri: <button class="chip" type="button" data-k="${esc(rk || own.r)}" data-v="${rk && rk !== own.r ? esc(own.r) : ''}">${esc(own.r)}</button>`;
    }
    box.innerHTML = `<div class="rad-big">${esc(st.q)}</div>
      <div class="rad-txt">
        <h2><span class="zh">${esc(st.q)}</span>${own ? `<span class="py">${esc(own.p)}</span>` : ''}</h2>
        <div class="rad-name">${own ? 'Arti: <b>' + esc(own.a) + '</b> · ' : ''}bukan radikal utama (部首), tetapi bisa menjadi bagian hanzi lain.</div>
        <p class="stat">${n2 ? `Ada <b>${n2}</b> hanzi yang mengandung bagian <span class="zh">${esc(st.q)}</span>.` : `Tidak ada hanzi dalam daftar yang mengandung bagian <span class="zh">${esc(st.q)}</span>.`}${filtTxt}${ownTxt}</p>
      </div>`;
  }
  const r = st.key && RK.get(st.key);
  $('printHead').textContent = (r ? `Radikal ${r.v.join(' ')} (${r.p}) · ${r.a}` : `Bagian ${st.q}`) + ` — dicetak dari Cari Hanzi per Radikal v${VERSION}`;
}
function renderResults() {
  compute();
  renderInfo();
  let h = '';
  if (st.key) {
    h += section(1, st.s1, 0, 'Radikal utama (部首)', '');
    h += section(2, st.s2, st.s1.length, 'Juga mengandung bagian ini', 'radikal utamanya lain');
  } else {
    h += section(2, st.s2, 0, `Mengandung <span class="zh" style="margin:0 2px">${esc(st.q)}</span>`, '');
  }
  if (!st.s1.length && !st.s2.length) {
    h = `<div class="empty">Tidak ada hanzi yang cocok${SET.hsk > 0 ? ' pada tingkat HSK ini — coba pilih “Semua” di Tingkat' : ''}${!SET.showR ? '. Centang “Hanzi jarang” untuk mencari di daftar yang lebih lengkap' : ''}.</div>`;
  }
  $('secs').innerHTML = h;
  $('result').hidden = false;
}

/* ================= pencarian ================= */
function setMsg(t) { const m = $('msg'); m.textContent = t || ''; m.hidden = !t; }
function select(ch, variant, opts = {}) {
  if (!ch) return;
  setMsg(''); $('sugg').hidden = true;
  const key = V2K.get(ch) || null;
  st.key = key; st.q = ch;
  st.variant = key && variant && RK.get(key).v.includes(variant) ? variant : null;
  st.full = { 1: false, 2: false };
  renderResults();
  markPicker();
  $('picker').hidden = true;
  $('btnPicker').setAttribute('aria-expanded', 'false');
  const hash = '#' + encodeURIComponent(st.key || st.q) + (st.variant ? '/' + encodeURIComponent(st.variant) : '');
  if (location.hash !== hash) { lastHash = hash; history.replaceState(null, '', hash); }
  if (!opts.noScroll) $('result').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function searchLatin(raw) {
  const q = toneless(raw).replace(/v/g, 'u').trim();
  if (!q) return;
  const scored = [];
  for (const r of RADS) {
    let sc = 0;
    const pys = toneless(r.p).split(/[\s/]+/).filter(Boolean);
    if (pys.includes(q)) sc = Math.max(sc, 5);
    const words = toneless(r.a).split(/[^a-z0-9-]+/).filter(Boolean);
    const arti = toneless(r.a);
    if (words.includes(q)) sc = Math.max(sc, 4);
    else if (q.length >= 3 && (' ' + arti).includes(' ' + q)) sc = Math.max(sc, 2);
    const nm = toneless(r.n).replace(/[^a-z]/g, '');
    if (q.length >= 4 && nm.includes(q.replace(/\s+/g, ''))) sc = Math.max(sc, 3);
    if (sc) scored.push([sc, r]);
  }
  scored.sort((a, b) => b[0] - a[0] || b[1].count - a[1].count);
  const box = $('sugg');
  if (!scored.length) {
    box.hidden = true;
    setMsg(`Tidak ada radikal yang cocok dengan “${raw}”. Coba ketik hanzi radikalnya, pinyin (mis. shui), atau pilih dari Daftar radikal.`);
    return;
  }
  setMsg('');
  if (scored.length === 1) { select(scored[0][1].k); return; }
  box.innerHTML = `<p>Radikal yang cocok dengan “${esc(raw)}”:</p><div class="rgrid">${scored.slice(0, 18).map(([, r]) => tile(r)).join('')}</div>`;
  box.hidden = false;
}

function runInput() {
  const s = $('q').value.trim();
  if (!s) { setMsg('Ketik radikal atau pilih dari daftar.'); return; }
  const han = Array.from(s).find(ch => HAN.test(ch) || V2K.has(ch));
  if (han) { select(han); return; }
  searchLatin(s);
}

/* ================= rincian hanzi ================= */
let playTok = 0;
const dlg = $('dlg');
function openDetail(n) {
  if (n < 0 || n >= st.list.length) return;
  st.idx = n;
  const it = st.list[n];
  playTok++;
  $('dPy').innerHTML = `<span class="zh" style="color:var(--ink)">${esc(it.c)}</span> ${esc(it.p)}`;
  $('dAr').className = 'ar' + (it.rare ? ' en' : '');
  $('dAr').innerHTML = esc(it.a) + (it.rare ? '<small>arti dalam bahasa Inggris (hanzi jarang)</small>' : '');
  const rk = V2K.get(it.r), rr = rk && RK.get(rk);
  const comps = it.k.filter(x => x !== it.r).slice(0, 10);
  let f = `<dt>Radikal</dt><dd><button class="chip" type="button" data-k="${esc(rk || it.r)}" data-v="${rk && rk !== it.r ? esc(it.r) : ''}">${esc(it.r)}</button>${rr ? `<span>${esc(rr.p)} · ${esc(rr.a)}</span>` : ''}</dd>`;
  if (comps.length) f += `<dt>Bagian</dt><dd>${comps.map(x => {
    const o = BYC.get(x);
    return `<button class="chip" type="button" data-c="${esc(x)}" title="${o ? esc(o.p + ' · ' + o.a) : 'cari hanzi yang mengandung ' + esc(x)}">${esc(x)}${o ? `<small>${esc(o.p.split(',')[0])}</small>` : ''}</button>`;
  }).join('')}</dd>`;
  f += `<dt>Goresan</dt><dd>${it.s} goresan</dd>`;
  f += `<dt>HSK</dt><dd>${it.h ? 'HSK ' + it.h : '—'}</dd>`;
  if (!it.rare) f += `<dt>Frekuensi</dt><dd>urutan ke-${it.i + 1} dari ${commonN} hanzi umum</dd>`;
  $('dFacts').innerHTML = f;
  $('dOrder').href = '../urutan-goresan/#' + encodeURIComponent(it.c);
  $('dPos').textContent = `${n + 1} / ${st.list.length}`;
  $('dPrev').disabled = n === 0;
  $('dNext').disabled = n === st.list.length - 1;
  drawDetail(it);
  if (!dlg.open) { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); }
}
function closeDetail() { playTok++; if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }

function svgEl(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
async function drawDetail(it) {
  const tok = playTok, box = $('dBox'), leg = $('dLegend');
  box.innerHTML = `<div class="txt">${esc(it.c)}</div>`;
  leg.innerHTML = '';
  const [data] = await Promise.all([loadStrokes(it.c), loadBag()]);
  if (tok !== playTok) return;
  const parts = BAG.get(it.c) || {};
  const fs = forms();
  const red = new Set(), blue = new Set();
  for (const f of fs) (parts[f] || []).forEach(i => red.add(i));
  const isMainRad = fs.includes(it.r);
  if (isMainRad && !red.size && data && data.radStrokes) data.radStrokes.forEach(i => red.add(i));
  if (!isMainRad) {
    (parts[it.r] || (data && data.radStrokes) || []).forEach(i => { if (!red.has(i)) blue.add(i); });
  }
  const lg = [];
  if (red.size) lg.push(`<span><i style="background:${COL.red}"></i>${isMainRad ? 'Radikal' : 'Bagian'} ${fs.map(esc).join(' / ')}</span>`);
  if (blue.size) lg.push(`<span><i style="background:${COL.blue}"></i>Radikal utama ${esc(it.r)}</span>`);
  if (!data) {
    lg.push('<span>Gambar goresan tidak tersedia (periksa internet).</span>');
    leg.innerHTML = lg.join('');
    return;
  }
  const svg = svgEl('svg', { viewBox: '0 0 1024 1024', role: 'img', 'aria-label': it.c });
  svgEl('rect', { x: 6, y: 6, width: 1012, height: 1012, fill: '#fff', stroke: COL.grid, 'stroke-width': 8 }, svg);
  svgEl('path', { d: 'M512 6V1018M6 512H1018', stroke: COL.grid, 'stroke-width': 4, 'stroke-dasharray': '22 18', fill: 'none', opacity: .7 }, svg);
  svgEl('path', { d: 'M6 6L1018 1018M1018 6L6 1018', stroke: COL.grid, 'stroke-width': 3, 'stroke-dasharray': '14 22', fill: 'none', opacity: .35 }, svg);
  const g = svgEl('g', { transform: 'matrix(1 0 0 -1 0 900)' }, svg);
  data.strokes.forEach((d, i) => {
    const c = red.has(i) ? COL.red : blue.has(i) ? COL.blue : COL.ink;
    svgEl('path', { d, fill: c, 'data-col': c }, g);
  });
  box.innerHTML = '';
  box.appendChild(svg);
  leg.innerHTML = lg.join('');
}
function playStrokes() {
  const paths = [...$('dBox').querySelectorAll('g path')];
  if (!paths.length) return;
  const tok = ++playTok;
  paths.forEach(p => { p.style.transition = 'fill .25s'; p.setAttribute('fill', COL.ghost); });
  let i = 0;
  const step = () => {
    if (tok !== playTok || i >= paths.length) return;
    paths[i].setAttribute('fill', paths[i].dataset.col);
    i++;
    setTimeout(step, 480);
  };
  setTimeout(step, 350);
}

/* ---------- suara ---------- */
let zhVoice = null;
function pickVoice() {
  if (!('speechSynthesis' in window)) return;
  const vs = speechSynthesis.getVoices();
  zhVoice = vs.find(v => /zh[-_]CN/i.test(v.lang)) || vs.find(v => /^zh/i.test(v.lang) && !/HK|yue/i.test(v.lang)) || null;
}
function speak(t) {
  if (!('speechSynthesis' in window)) { alert('Perangkat ini tidak mendukung suara.'); return; }
  try {
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(t);
    u.lang = 'zh-CN'; u.rate = 0.8;
    if (zhVoice) u.voice = zhVoice;
    speechSynthesis.speak(u);
  } catch (e) { /* abaikan */ }
}

/* ================= peristiwa ================= */
let lastHash = '';
function fromHash() {
  let h = '';
  try { h = decodeURIComponent(location.hash.slice(1)); } catch (e) { h = ''; }
  lastHash = location.hash;
  if (!h) return false;
  const [q, v] = h.split('/');
  const ch = Array.from(q || '')[0];
  if (!ch) return false;
  select(ch, v || null, { noScroll: true });
  return true;
}

function applyToggles() {
  $('sort').value = SET.sort; $('hsk').value = String(SET.hsk);
  $('showP').checked = SET.showP; $('showA').checked = SET.showA; $('showR').checked = SET.showR;
}

function init() {
  $('ver').textContent = 'v' + VERSION; $('verF').textContent = 'v' + VERSION;
  renderPicker();
  applyToggles();

  $('form').addEventListener('submit', e => { e.preventDefault(); runInput(); });
  $('btnPicker').addEventListener('click', () => {
    const p = $('picker'); p.hidden = !p.hidden;
    $('btnPicker').setAttribute('aria-expanded', String(!p.hidden));
    if (!p.hidden) p.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  document.addEventListener('click', e => {
    const k = e.target.closest('[data-k]');
    if (k) {
      if (dlg.open && dlg.contains(k)) closeDetail();
      select(k.dataset.k, k.dataset.v || null); return;
    }
    const c = e.target.closest('[data-c]');
    if (c) { closeDetail(); select(c.dataset.c); return; }
    const v = e.target.closest('[data-v]');
    if (v && st.key) { select(st.key, v.dataset.v || null, { noScroll: true }); return; }
    const card = e.target.closest('.hz');
    if (card) { openDetail(+card.dataset.n); return; }
    const more = e.target.closest('[data-more]');
    if (more) { st.full[more.dataset.more] = true; renderResults(); }
  });

  $('sort').addEventListener('change', e => { SET.sort = e.target.value; saveSet(); if (st.q) renderResults(); });
  $('hsk').addEventListener('change', e => { SET.hsk = +e.target.value; saveSet(); if (st.q) renderResults(); });
  $('showP').addEventListener('change', e => { SET.showP = e.target.checked; saveSet(); document.querySelectorAll('#secs .grid').forEach(g => g.className = gridCls()); });
  $('showA').addEventListener('change', e => { SET.showA = e.target.checked; saveSet(); document.querySelectorAll('#secs .grid').forEach(g => g.className = gridCls()); });
  $('showR').addEventListener('change', async e => {
    SET.showR = e.target.checked; saveSet();
    if (SET.showR) {
      e.target.disabled = true;
      try { await loadRare(); } catch (err) { SET.showR = false; e.target.checked = false; setMsg('Daftar hanzi jarang gagal dimuat. Periksa koneksi lalu coba lagi.'); }
      e.target.disabled = false;
    }
    if (st.q) renderResults();
  });
  $('btnPrint').addEventListener('click', () => { st.full = { 1: true, 2: true }; renderResults(); setTimeout(() => window.print(), 60); });
  window.addEventListener('beforeprint', () => { if (st.q && (!st.full[1] || !st.full[2])) { st.full = { 1: true, 2: true }; renderResults(); } });

  $('dClose').addEventListener('click', closeDetail);
  dlg.addEventListener('click', e => { if (e.target === dlg) closeDetail(); });
  dlg.addEventListener('close', () => { playTok++; });
  $('dPrev').addEventListener('click', () => openDetail(st.idx - 1));
  $('dNext').addEventListener('click', () => openDetail(st.idx + 1));
  $('dSpeak').addEventListener('click', () => { const it = st.list[st.idx]; if (it) speak(it.c); });
  $('dPlay').addEventListener('click', playStrokes);
  document.addEventListener('keydown', e => {
    if (!dlg.open) return;
    if (e.key === 'ArrowLeft') { e.preventDefault(); openDetail(st.idx - 1); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); openDetail(st.idx + 1); }
  });

  if ('speechSynthesis' in window) { pickVoice(); speechSynthesis.onvoiceschanged = pickVoice; }
  window.addEventListener('hashchange', () => { if (location.hash !== lastHash) fromHash(); });

  const start = SET.showR ? loadRare().catch(() => { SET.showR = false; applyToggles(); }) : Promise.resolve();
  start.then(() => {
    if (!fromHash() && window.matchMedia && matchMedia('(hover:hover)').matches) $('q').focus({ preventScroll: true });
  });
}
init();
})();
