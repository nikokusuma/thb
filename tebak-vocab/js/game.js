/* Tebak Vocab · logika game. Data kata ada di js/data.js */
(() => {
  'use strict';
  const VERSI = '1.0.0';
  const STORE = 'tebakvocab.v1';
  const N = 4, NT = N * N, PER_RONDE = 8, ISI = 0.03;
  const TINGKAT = { 1: 'Mudah', 2: 'Sedang', 3: 'Menantang' };
  const MODE_KELAS = k => (k <= 2 ? 'pilih' : k <= 4 ? 'susun' : 'ketik');
  const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- simpanan ---------- */
  const DEF = { kelas: null, mode: 'pilih', sfx: true, tts: true, best: {}, kamus: {} };
  let S = load();
  function load() {
    try {
      const o = JSON.parse(localStorage.getItem(STORE) || '{}');
      return Object.assign({}, DEF, o, { best: Object.assign({}, o.best), kamus: Object.assign({}, o.kamus) });
    } catch (e) { return { kelas: null, mode: 'pilih', sfx: true, tts: true, best: {}, kamus: {} }; }
  }
  function save() { try { localStorage.setItem(STORE, JSON.stringify(S)); } catch (e) { /* mode privat */ } }

  /* ---------- data ---------- */
  const slug = w => w.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const compact = w => String(w).toLowerCase().replace(/[^a-z]/g, '');
  const TEMA = (window.TEMA || []).map(t => Object.assign({}, t, {
    ikon: 'img/' + t.ikon,
    kata: t.kata.map(r => ({ en: r[0], arti: r[1], alt: r[2] || [], img: 'img/' + (r[3] || slug(r[0]) + '.svg'), tema: t.id }))
  }));
  TEMA.forEach(t => t.kata.forEach(k => { k.ok = new Set([k.en].concat(k.alt).map(compact)); }));
  const BY_ID = Object.fromEntries(TEMA.map(t => [t.id, t]));
  const ALL = TEMA.flatMap(t => t.kata);
  const LOOKUP = new Map();
  ALL.forEach(k => [k.en].concat(k.alt).forEach(w => { const c = compact(w); if (c && !LOOKUP.has(c)) LOOKUP.set(c, k); }));
  const MIX = { id: 'mix', nama: 'Mixed Themes', arti: 'Campuran Semua Tema', kata: ALL };

  /* ---------- alat bantu ---------- */
  const $ = s => document.querySelector(s);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const starsTxt = n => '<span>' + '★'.repeat(n) + '</span><span class="e">' + '★'.repeat(3 - n) + '</span>';
  const has = k => (S.kamus[k.tema] || []).includes(k.en);
  function lev(a, b) {
    const m = a.length, n = b.length, d = Array.from({ length: m + 1 }, (_, i) => [i]);
    for (let j = 1; j <= n; j++) d[0][j] = j;
    for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++)
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[m][n];
  }
  let toastT = 0;
  function toast(msg) {
    const el = $('#toast'); el.textContent = msg; el.hidden = false;
    clearTimeout(toastT); toastT = setTimeout(() => { el.hidden = true; }, 2200);
  }
  function show(id) {
    document.querySelectorAll('.screen').forEach(s => { s.hidden = s.id !== id; });
    window.scrollTo(0, 0);
    const h = document.querySelector('#' + id + ' [tabindex="-1"]');
    if (h) h.focus({ preventScroll: true });
    if (id === 's-judul') demo.start(); else demo.stop();
  }

  /* ---------- suara ---------- */
  let AC = null;
  function tone(f, t0, dur, type, vol) {
    if (!S.sfx) return;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      if (AC.state === 'suspended') AC.resume();
      const t = AC.currentTime + t0, o = AC.createOscillator(), g = AC.createGain();
      o.type = type || 'sine'; o.frequency.setValueAtTime(f, t);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol || 0.12, t + 0.015);
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g).connect(AC.destination); o.start(t); o.stop(t + dur + 0.02);
    } catch (e) { /* tanpa suara */ }
  }
  const SFX = {
    pop() { tone(620, 0, 0.09, 'triangle', 0.12); tone(930, 0.045, 0.1, 'triangle', 0.08); },
    tap() { tone(880, 0, 0.05, 'triangle', 0.06); },
    ok() { [523, 659, 784, 1047].forEach((f, i) => tone(f, i * 0.085, 0.2, 'triangle', 0.13)); },
    no() { tone(240, 0, 0.16, 'sine', 0.14); tone(190, 0.12, 0.22, 'sine', 0.12); },
    done() { [523, 659, 784, 659, 784, 1047].forEach((f, i) => tone(f, i * 0.11, 0.24, 'triangle', 0.12)); },
    point() { tone(784, 0, 0.12, 'square', 0.05); tone(1175, 0.1, 0.2, 'square', 0.05); }
  };
  const synth = window.speechSynthesis;
  let voices = [];
  function loadVoices() { try { voices = synth ? synth.getVoices() : []; } catch (e) { voices = []; } }
  if (synth) { loadVoices(); try { synth.addEventListener('voiceschanged', loadVoices); } catch (e) { synth.onvoiceschanged = loadVoices; } }
  function voiceFor(lang) {
    const pref = lang === 'en'
      ? [/Google US English/i, /Aria/i, /Jenny/i, /Samantha/i, /Zira/i, /Google UK English Female/i]
      : [/Google Bahasa Indonesia/i, /Gadis/i, /Damayanti/i, /Andika/i];
    const c = voices.filter(v => v.lang && v.lang.toLowerCase().replace('_', '-').startsWith(lang));
    for (const r of pref) { const v = c.find(x => r.test(x.name)); if (v) return v; }
    return c.find(v => /en-us|id-id/i.test(v.lang.replace('_', '-'))) || c[0] || null;
  }
  function say(text, lang) {
    lang = lang || 'en';
    if (!synth) { toast('Browser ini belum punya suara baca.'); return; }
    try {
      synth.cancel();
      const u = new SpeechSynthesisUtterance(text), v = voiceFor(lang);
      if (v) u.voice = v;
      u.lang = lang === 'en' ? 'en-US' : 'id-ID'; u.rate = lang === 'en' ? 0.82 : 0.95;
      synth.speak(u);
    } catch (e) { /* abaikan */ }
  }

  /* ---------- papan gambar ---------- */
  const covCache = new Map();
  function loadImg(src) {
    return new Promise(res => {
      const im = new Image();
      im.onload = () => res(im); im.onerror = () => res(null);
      im.src = src;
    });
  }
  function coverage(im, src) {
    if (covCache.has(src)) return covCache.get(src);
    let cov = new Array(NT).fill(1);
    if (im) {
      try {
        const R = 96, c = document.createElement('canvas'); c.width = c.height = R;
        const g = c.getContext('2d'), pad = R * 0.06;
        g.drawImage(im, pad, pad, R - 2 * pad, R - 2 * pad);
        const d = g.getImageData(0, 0, R, R).data, cell = R / N, cnt = new Array(NT).fill(0);
        for (let y = 0; y < R; y++) for (let x = 0; x < R; x++)
          if (d[(y * R + x) * 4 + 3] > 40) cnt[Math.floor(y / cell) * N + Math.floor(x / cell)]++;
        const tot = cnt.reduce((a, b) => a + b, 0);
        if (tot > 0) cov = cnt.map(v => v / (cell * cell));
      } catch (e) { /* dibuka dari file:// → semua kotak dianggap berisi */ }
    }
    covCache.set(src, cov);
    return cov;
  }

  class Board {
    constructor(el, onTile) {
      this.el = el; this.onTile = onTile;
      el.innerHTML = '<img class="pic" alt="" draggable="false"><div class="tiles"></div>';
      this.img = el.querySelector('.pic'); this.tilesEl = el.querySelector('.tiles');
      this.tiles = [];
      for (let i = 0; i < NT; i++) {
        const r = Math.floor(i / N), c = i % N, b = document.createElement('button');
        b.type = 'button'; b.className = 'tile c' + ((r * 2 + c) % 3); b.textContent = '?';
        b.setAttribute('aria-label', 'Kotak ' + (i + 1) + ' tertutup, tekan untuk mengintip');
        if (onTile) b.addEventListener('click', () => onTile(i)); else b.tabIndex = -1;
        this.tilesEl.appendChild(b); this.tiles.push(b);
      }
      this.open = new Array(NT).fill(false); this.cov = new Array(NT).fill(1);
    }
    async load(src) {
      this.token = (this.token || 0) + 1; const tk = this.token;
      this.el.classList.add('instant', 'locked'); this.el.classList.remove('ok');
      this.open.fill(false);
      this.tiles.forEach((t, i) => { t.classList.remove('open'); t.disabled = false; t.tabIndex = this.onTile ? 0 : -1; t.setAttribute('aria-label', 'Kotak ' + (i + 1) + ' tertutup, tekan untuk mengintip'); });
      this.img.alt = ''; this.img.style.visibility = 'hidden';
      const im = await loadImg(src);
      if (tk !== this.token) return false;
      this.img.src = src;
      this.cov = coverage(im, src);
      void this.el.offsetWidth;
      this.img.style.visibility = '';
      this.el.classList.remove('instant', 'locked');
      return true;
    }
    isContent(i) { return this.cov[i] > ISI; }
    closed() { return this.open.map((o, i) => o ? -1 : i).filter(i => i >= 0); }
    closedContent() { return this.closed().filter(i => this.isContent(i)); }
    openTile(i) {
      if (this.open[i]) return false;
      this.open[i] = true; const t = this.tiles[i];
      const hadFocus = document.activeElement === t;
      t.classList.add('open'); t.disabled = true; t.tabIndex = -1;
      if (hadFocus) { const nx = this.closed()[0]; if (nx !== undefined) this.tiles[nx].focus(); }
      return true;
    }
    randomOpen() {
      const c = this.closedContent(), all = this.closed();
      const i = c.length ? pick(c) : all.length ? pick(all) : -1;
      if (i >= 0) this.openTile(i);
      return i;
    }
    revealAll(alt) {
      this.el.classList.add('locked');
      const rest = shuffle(this.closed()), tk = this.token;
      if (reduce) rest.forEach(i => this.openTile(i));
      else rest.forEach((i, n) => setTimeout(() => { if (tk === this.token) this.openTile(i); }, n * 45));
      this.img.alt = alt || '';
      this.tiles.forEach(t => { t.tabIndex = -1; });
    }
  }

  /* ---------- layar judul: demo ---------- */
  const demo = (() => {
    const b = new Board($('#demo-board'), null), word = $('#demo-word');
    const list = ['giraffe', 'rocket', 'guitar', 'pineapple', 'octopus', 'bicycle', 'sunflower', 'astronaut', 'rainbow', 'elephant'];
    let timer = 0, running = false, last = '';
    async function cycle() {
      if (!running) return;
      let en; do { en = pick(list); } while (en === last); last = en;
      const k = ALL.find(x => x.en === en); if (!k) return;
      word.classList.remove('on');
      await b.load(k.img);
      if (!running) return;
      if (reduce) { b.closedContent().slice(0, 6).forEach(i => b.openTile(i)); word.textContent = k.en; word.classList.add('on'); return; }
      let n = 0;
      const step = () => {
        if (!running) return;
        if (n < 7 && b.closedContent().length) { b.randomOpen(); n++; timer = setTimeout(step, 650); }
        else { b.revealAll(k.en); word.textContent = k.en; word.classList.add('on'); timer = setTimeout(cycle, 2600); }
      };
      timer = setTimeout(step, 500);
    }
    return {
      start() { if (running) return; running = true; cycle(); },
      stop() { running = false; clearTimeout(timer); }
    };
  })();
  document.addEventListener('visibilitychange', () => { if (document.hidden) demo.stop(); else if (!$('#s-judul').hidden) demo.start(); });

  /* ---------- pilih kelas ---------- */
  let kelasNext = 's-tema';
  function renderKelas() {
    const g = $('#kelas-grid'); g.innerHTML = '';
    for (let k = 1; k <= 6; k++) {
      const m = MODE_KELAS(k), b = document.createElement('button');
      b.className = 'kbtn m-' + m;
      b.innerHTML = '<b>' + k + '</b><span>' + ({ pilih: 'Pilih Kata', susun: 'Susun Huruf', ketik: 'Ketik Kata' })[m] + '</span>';
      b.setAttribute('aria-label', 'Kelas ' + k);
      b.addEventListener('click', () => { S.kelas = k; S.mode = m; save(); SFX.tap(); renderTema(); show(kelasNext); });
      g.appendChild(b);
    }
  }

  /* ---------- pilih tema ---------- */
  function totalKamus() { return Object.values(S.kamus).reduce((a, l) => a + l.length, 0); }
  function temaCard(t, ci) {
    const b = document.createElement('button');
    b.className = 'tcard c' + (ci % 3) + (t.id === 'mix' ? ' mix' : '');
    if (t.id === 'mix') {
      const ics = ['lion', 'banana', 'bus', 'guitar', 'happy'].map(e => ALL.find(k => k.en === e)).filter(Boolean);
      b.innerHTML = '<div class="top"><div class="mixicons">' + ics.map(k => '<img src="' + esc(k.img) + '" alt="">').join('') + '</div><div><div class="nm">' + esc(t.nama) + '</div><div class="ar">' + esc(t.arti) + '</div></div></div>'
        + '<div class="meta"><div class="l"><span>' + PER_RONDE + ' gambar acak dari ' + TEMA.length + ' tema</span></div></div>';
    } else {
      const got = (S.kamus[t.id] || []).length, n = t.kata.length, best = S.best[t.id];
      b.innerHTML = (got >= n ? '<span class="badge">✓ Lengkap</span>' : '')
        + '<div class="top"><img src="' + esc(t.ikon) + '" alt=""><div><div class="nm">' + esc(t.nama) + '</div><div class="ar">' + esc(t.arti) + '</div></div></div>'
        + '<div class="meta"><div class="l"><span>📖 ' + got + '/' + n + ' kata</span><span>' + (best !== undefined ? '★ ' + best + '/24' : 'belum main') + '</span></div>'
        + '<div class="mini"><i style="width:' + Math.round(got / n * 100) + '%"></i></div></div>';
    }
    b.setAttribute('aria-label', t.nama + ', ' + t.arti);
    b.addEventListener('click', () => startRound(t.id));
    return b;
  }
  function renderTema() {
    $('#kelas-lbl').textContent = S.kelas ? 'Kelas ' + S.kelas : 'Semua kelas';
    document.querySelectorAll('#mode-seg button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode === S.mode)));
    $('#kamus-total').textContent = totalKamus();
    const box = $('#tema-list'); box.innerHTML = '';
    let ci = 0;
    [1, 2, 3].forEach(lv => {
      const h = document.createElement('h3'); h.className = 'sec-h';
      h.innerHTML = '<span class="dots" aria-hidden="true">' + [1, 2, 3].map(i => '<i class="' + (i <= lv ? 'on' : '') + '"></i>').join('') + '</span>' + TINGKAT[lv];
      box.appendChild(h);
      const g = document.createElement('div'); g.className = 'tgrid';
      TEMA.filter(t => t.tingkat === lv).forEach(t => g.appendChild(temaCard(t, ci++)));
      if (lv === 3) g.appendChild(temaCard(MIX, ci++));
      box.appendChild(g);
    });
  }
  $('#mode-seg').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    S.mode = b.dataset.mode; save(); SFX.tap(); renderTema();
  });

  /* ---------- ronde ---------- */
  let R = null, W = null;
  const board = new Board($('#play-board'), i => tapTile(i));

  function startRound(temaId, list, latihan) {
    const t = temaId === 'mix' ? MIX : BY_ID[temaId];
    let words;
    if (list) words = shuffle(list);
    else {
      const fresh = shuffle(t.kata.filter(k => !has(k))), old = shuffle(t.kata.filter(k => has(k)));
      words = shuffle(fresh.concat(old).slice(0, PER_RONDE));
    }
    R = { temaId, t, words, i: 0, res: [], mode: S.mode, latihan: !!latihan, baru: 0 };
    $('#b-intip kbd').hidden = R.mode === 'susun';
    $('#main-h').textContent = t.nama + (latihan ? ' · Latihan' : '');
    show('s-main');
    loadWord();
  }

  function stars() { return Math.max(1, 3 - W.wrong - (W.peeks >= 3 ? 1 : 0) - (W.peeks >= 6 ? 1 : 0)); }
  function updateTop() {
    const n = R.words.length;
    $('#main-prog-t').textContent = 'Gambar ' + Math.min(R.i + 1, n) + ' dari ' + n;
    $('#main-prog').style.width = (R.i / n * 100) + '%';
    $('#main-stars').textContent = R.res.reduce((a, r) => a + r.stars, 0);
  }
  let lastStars = 3;
  function updateReward() {
    const st = W.done ? null : stars(), el = $('#reward');
    if (st === null) return;
    $('#reward-st').innerHTML = starsTxt(st);
    const nxt = W.peeks < 3 ? 3 : W.peeks < 6 ? 6 : 0, aman = nxt - W.peeks - 1;
    let t = 'Hadiah bila benar · ';
    if (st === 1 || !nxt) t += 'Ayo tebak!';
    else if (aman > 0) t += 'aman buka ' + aman + ' kotak lagi';
    else t += 'kotak berikutnya mengurangi ★';
    $('#reward-t').textContent = t;
    if (st < lastStars) { el.classList.remove('drop'); void el.offsetWidth; el.classList.add('drop'); }
    lastStars = st;
  }

  async function loadWord() {
    const k = R.words[R.i];
    W = { k, peeks: 0, wrong: 0, done: false, hint: 0, ready: false };
    lastStars = 3; updateTop();
    $('#b-intip').disabled = true;
    renderPanel();
    const ok = await board.load(k.img);
    if (!ok || W.k !== k) return;
    const init = R.mode === 'pilih' ? 3 : 2;
    const cands = shuffle(board.closedContent().filter(i => board.cov[i] < 0.75));
    const pool = cands.length >= init ? cands : shuffle(board.closedContent());
    pool.slice(0, init).forEach(i => board.openTile(i));
    W.ready = true; $('#b-intip').disabled = false;
    updateReward(); setPanelEnabled(true);
    const nx = R.words[R.i + 1]; if (nx) loadImg(nx.img);
  }

  function tapTile(i) {
    if (!W || !W.ready || W.done || board.open[i]) return;
    const isi = board.isContent(i);
    board.openTile(i);
    if (isi) { W.peeks++; SFX.pop(); } else { SFX.tap(); toast('Kotak kosong, tidak dihitung.'); }
    updateReward(); afterOpen();
  }
  function intip() {
    if (!W || !W.ready || W.done) return;
    const i = board.randomOpen(); if (i < 0) return;
    if (board.isContent(i)) W.peeks++;
    SFX.pop(); updateReward(); afterOpen();
  }
  function afterOpen() { if (!board.closed().length) $('#b-intip').disabled = true; }
  function bantu() { const c = board.closedContent(); if (c.length) board.openTile(pick(c)); afterOpen(); }

  /* ---------- panel jawaban ---------- */
  const P = () => $('#panel');
  function fb(html, cls) { const f = P().querySelector('.fb'); if (!f) return; f.className = 'fb ' + (cls || ''); f.innerHTML = html; }
  function setPanelEnabled(on) { P().querySelectorAll('[data-lock]').forEach(el => { el.disabled = !on; }); if (on) { const f = P().querySelector('[data-first]'); if (f && !matchMedia('(pointer:coarse)').matches) f.focus({ preventScroll: true }); } }

  function renderPanel() {
    const k = W.k, p = P();
    if (R.mode === 'pilih') {
      const others = shuffle((BY_ID[k.tema] || MIX).kata.filter(x => x !== k && !k.ok.has(compact(x.en)) && !x.ok.has(compact(k.en))));
      W.opts = shuffle([k].concat(others.slice(0, 2)));
      p.innerHTML = '<p class="ask"><span>Apa nama gambar ini dalam bahasa Inggris? Pilih kata yang benar.</span>'
        + '<button class="btn sm" id="say-ask" title="Dengarkan petunjuk">🔊<span class="sr">Dengarkan petunjuk</span></button></p>'
        + '<div class="opts">' + W.opts.map((o, n) => '<div class="opt"><button class="btn optb" data-lock data-o="' + n + '"' + ' disabled><kbd>' + (n + 1) + '</kbd> ' + esc(o.en) + '</button>'
          + '<button class="btn sayb" data-say="' + n + '" aria-label="Dengar kata ' + esc(o.en) + '">🔊</button></div>').join('') + '</div>'
        + '<div class="fb" role="status" aria-live="polite"></div>';
      p.querySelector('#say-ask').addEventListener('click', () => say('Tebak gambarnya. Pilih kata bahasa Inggris yang benar.', 'id'));
      p.querySelectorAll('[data-say]').forEach(b => b.addEventListener('click', () => say(W.opts[+b.dataset.say].en)));
      p.querySelectorAll('[data-o]').forEach(b => b.addEventListener('click', () => pilih(+b.dataset.o)));
    } else if (R.mode === 'susun') {
      const letters = [...k.en.toLowerCase()].filter(c => /[a-z]/.test(c));
      let order = shuffle(letters.map((c, i) => i));
      for (let t = 0; t < 8 && letters.length > 1 && order.map(i => letters[i]).join('') === letters.join(''); t++) order = shuffle(order);
      W.pool = order.map(i => ({ ch: letters[i], used: false }));
      W.slots = letters.map(() => -1); W.lock = letters.map(() => false);
      let si = 0, html = '<div class="wordgrp">';
      for (const ch of k.en) {
        if (ch === ' ') html += '</div><div class="wordgrp">';
        else if (/[a-z]/i.test(ch)) html += '<button class="slot empty" data-s="' + (si++) + '" data-lock disabled aria-label="Kotak huruf ' + si + ', kosong"></button>';
        else html += '<span class="dash" aria-hidden="true">' + esc(ch) + '</span>';
      }
      html += '</div>';
      p.innerHTML = '<p class="ask"><span>Susun hurufnya menjadi nama gambar ini. <small style="font-family:var(--font);font-size:15px;color:var(--ink-2)">(' + letters.length + ' huruf)</small></span></p>'
        + '<div class="slots">' + html + '</div>'
        + '<div class="pool" role="group" aria-label="Huruf acak">' + W.pool.map((o, n) => '<button class="lt" data-p="' + n + '" data-lock disabled aria-label="Huruf ' + esc(o.ch) + '">' + esc(o.ch) + '</button>').join('') + '</div>'
        + '<div class="row"><button class="btn sm" id="b-hapus" data-lock disabled>↺ Hapus</button><button class="linkbtn" id="b-nyerah" data-lock disabled>Menyerah, lihat jawaban</button></div>'
        + '<div class="fb" role="status" aria-live="polite"></div>';
      p.querySelectorAll('[data-p]').forEach(b => b.addEventListener('click', () => taruh(+b.dataset.p)));
      p.querySelectorAll('[data-s]').forEach(b => b.addEventListener('click', () => ambil(+b.dataset.s)));
      p.querySelector('#b-hapus').addEventListener('click', hapusSemua);
      p.querySelector('#b-nyerah').addEventListener('click', menyerah);
    } else {
      p.innerHTML = '<p class="ask"><span>Ketik nama gambar ini dalam bahasa Inggris.</span></p>'
        + '<div class="pattern" id="pattern" aria-hidden="true"></div>'
        + '<form class="typeform" id="typeform" autocomplete="off"><input id="ans" data-lock data-first disabled autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" aria-label="Jawaban dalam bahasa Inggris" maxlength="40">'
        + '<button class="btn primary" data-lock disabled>Cek</button></form>'
        + '<div class="fb" role="status" aria-live="polite"></div>'
        + '<button class="linkbtn" id="b-nyerah" data-lock disabled>Menyerah, lihat jawaban</button>';
      renderPattern();
      p.querySelector('#typeform').addEventListener('submit', e => { e.preventDefault(); ketik(); });
      p.querySelector('#b-nyerah').addEventListener('click', menyerah);
    }
  }

  /* pilih kata */
  function pilih(n) {
    if (!W.ready || W.done) return;
    const o = W.opts[n], b = P().querySelector('[data-o="' + n + '"]');
    if (o === W.k) return benar();
    if (b.classList.contains('no')) return;
    b.classList.add('no'); b.disabled = true;
    salah('✗ Bukan <b>' + esc(o.en) + '</b>. Kata <b>' + esc(o.en) + '</b> artinya <i>' + esc(o.arti) + '</i>. Lihat lagi gambarnya!');
  }

  /* susun huruf */
  function renderSlots() {
    P().querySelectorAll('[data-s]').forEach(el => {
      const s = +el.dataset.s, pi = W.slots[s];
      el.classList.toggle('empty', pi < 0); el.classList.toggle('lock', W.lock[s]); el.classList.remove('no');
      el.innerHTML = pi < 0 ? '' : esc(W.pool[pi].ch) + (W.lock[s] ? '<span class="mk" aria-hidden="true">✓</span>' : '');
      el.setAttribute('aria-label', 'Kotak huruf ' + (s + 1) + (pi < 0 ? ', kosong' : ', ' + W.pool[pi].ch + (W.lock[s] ? ', sudah benar' : '')));
    });
    P().querySelectorAll('[data-p]').forEach(el => { el.classList.toggle('used', W.pool[+el.dataset.p].used); });
  }
  function taruh(pi) {
    if (!W.ready || W.done || W.checking || W.pool[pi].used) return;
    const s = W.slots.indexOf(-1); if (s < 0) return;
    W.slots[s] = pi; W.pool[pi].used = true; SFX.tap(); renderSlots();
    if (W.slots.indexOf(-1) < 0) cekSusun();
  }
  function ambil(s) {
    if (!W.ready || W.done || W.checking || W.lock[s] || W.slots[s] < 0) return;
    W.pool[W.slots[s]].used = false; W.slots[s] = -1; SFX.tap(); renderSlots();
  }
  function hapusSemua() {
    if (!W.ready || W.done || W.checking) return;
    W.slots.forEach((pi, s) => { if (pi >= 0 && !W.lock[s]) { W.pool[pi].used = false; W.slots[s] = -1; } });
    renderSlots();
  }
  function cekSusun() {
    const target = compact(W.k.en), got = W.slots.map(pi => W.pool[pi].ch).join('');
    if (got === target || W.k.ok.has(got)) return benar();
    W.checking = true;
    let nOk = 0;
    P().querySelectorAll('[data-s]').forEach(el => {
      const s = +el.dataset.s, right = W.pool[W.slots[s]].ch === target[s];
      if (right) { W.lock[s] = true; nOk++; }
      else { el.classList.add('no'); el.innerHTML = esc(W.pool[W.slots[s]].ch) + '<span class="mk" aria-hidden="true">✗</span>'; }
    });
    P().querySelectorAll('[data-s]').forEach(el => { const s = +el.dataset.s; if (W.lock[s]) { el.classList.add('lock'); el.innerHTML = esc(W.pool[W.slots[s]].ch) + '<span class="mk" aria-hidden="true">✓</span>'; } });
    const lain = LOOKUP.get(got);
    salah((lain && lain !== W.k ? '✗ <b>' + esc(lain.en) + '</b> artinya <i>' + esc(lain.arti) + '</i>, bukan gambar ini. ' : '✗ Belum tepat. ')
      + (nOk ? nOk + ' huruf sudah di tempat yang benar (✓) dan dikunci. ' : '') + 'Huruf bertanda ✗ dikembalikan, coba lagi!');
    setTimeout(() => {
      if (!W || W.done) return;
      W.slots.forEach((pi, s) => { if (pi >= 0 && !W.lock[s]) { W.pool[pi].used = false; W.slots[s] = -1; } });
      W.checking = false; renderSlots();
    }, reduce ? 300 : 1300);
  }

  /* ketik kata */
  function hintIdx() {
    const idx = [...W.k.en].map((c, i) => /[a-z]/i.test(c) ? i : -1).filter(i => i >= 0);
    const order = [idx[0]];
    const rest = idx.slice(1);
    for (let n = 0; rest.length; n++) order.push(n % 2 ? rest.shift() : rest.pop());
    return new Set(order.slice(0, W.hint));
  }
  function renderPattern() {
    const el = $('#pattern'); if (!el) return;
    const vis = W.done ? null : hintIdx();
    el.innerHTML = [...W.k.en].map((c, i) => c === ' ' ? '<span class="sp"></span>' : !/[a-z]/i.test(c) ? '<span class="hy">' + esc(c) + '</span>'
      : (W.done || vis.has(i)) ? '<span class="h">' + esc(c) + '</span>' : '<span></span>').join('');
  }
  function ketik() {
    if (!W.ready || W.done) return;
    const inp = $('#ans'), raw = inp.value.trim(), c = compact(raw);
    if (!c) { inp.classList.remove('shake'); void inp.offsetWidth; inp.classList.add('shake'); fb('Ketik dulu jawabanmu, lalu tekan Cek.', 'info'); return; }
    if (W.k.ok.has(c)) return benar();
    const lain = LOOKUP.get(c), target = compact(W.k.en);
    W.hint = Math.min(W.hint + 1, target.length - 1);
    let msg;
    if (lain && lain !== W.k) msg = '✗ <b>' + esc(raw) + '</b> artinya <i>' + esc(lain.arti) + '</i>. Bukan itu, lihat lagi gambarnya.';
    else if (c.length >= 3 && lev(c, target) <= 2) msg = '✗ Hampir benar! Periksa lagi ejaannya.';
    else msg = '✗ Belum tepat.';
    msg += ' Petunjuk huruf sudah muncul di atas.';
    salah(msg);
    renderPattern();
    inp.select();
  }

  /* hasil per kata */
  function salah(html) {
    W.wrong++; SFX.no(); fb(html, 'no');
    const pn = P(); pn.classList.remove('shake'); void pn.offsetWidth; if (!reduce) pn.classList.add('shake');
    bantu(); updateReward();
  }
  function benar() {
    if (W.done) return;
    const st = stars(); W.done = true;
    R.res.push({ k: W.k, stars: st });
    if (!has(W.k)) { (S.kamus[W.k.tema] = S.kamus[W.k.tema] || []).push(W.k.en); R.baru++; W.baru = true; save(); }
    board.revealAll(W.k.en); board.el.classList.add('ok');
    SFX.ok(); $('#b-intip').disabled = true;
    hasilKata(true, st);
    if (S.tts) setTimeout(() => say(W.k.en), 350);
    updateTop();
  }
  function menyerah() {
    if (!W.ready || W.done) return;
    W.done = true; R.res.push({ k: W.k, stars: 0 });
    board.revealAll(W.k.en); $('#b-intip').disabled = true;
    hasilKata(false, 0);
    if (S.tts) setTimeout(() => say(W.k.en), 350);
    updateTop();
  }
  function hasilKata(ok, st) {
    const k = W.k;
    $('#reward-st').innerHTML = starsTxt(st);
    $('#reward-t').textContent = ok ? 'Bintang yang kamu dapat' : 'Tidak dapat bintang, kata ini muncul di Latihan';
    P().innerHTML = '<div class="result">'
      + '<div class="verdict' + (ok ? '' : ' giveup') + '">' + (ok ? '✓ Benar! Hebat!' : 'Jawabannya:') + '</div>'
      + '<div class="bigword">' + esc(k.en) + ' <button class="btn sm" id="say-w" aria-label="Dengar kata ' + esc(k.en) + '">🔊</button></div>'
      + '<div class="arti">artinya: <b>' + esc(k.arti) + '</b></div>'
      + (ok ? '<div class="earned" aria-label="' + st + ' bintang">' + '<i>★</i>'.repeat(st) + '<i class="e">★</i>'.repeat(3 - st) + '</div><div class="earned-t">' + st + ' bintang' + (W.baru ? ' · 📖 masuk Kamus Saya' : '') + '</div>' : '')
      + '<button class="btn primary lg" id="b-lanjut">' + (R.i + 1 >= R.words.length ? 'Lihat Hasil' : 'Lanjut') + ' →</button>'
      + '</div>';
    P().querySelector('#say-w').addEventListener('click', () => say(k.en));
    const nb = P().querySelector('#b-lanjut'); nb.addEventListener('click', lanjut); nb.focus({ preventScroll: true });
  }
  function lanjut() {
    if (!W || !W.done) return;
    R.i++;
    if (R.i >= R.words.length) selesai(); else { loadWord(); $('#main-h').focus({ preventScroll: true }); }
  }

  /* ---------- hasil ronde ---------- */
  function selesai() {
    const n = R.res.length, tot = R.res.reduce((a, r) => a + r.stars, 0), max = n * 3;
    if (!R.latihan && R.temaId !== 'mix' && n === PER_RONDE) {
      S.best[R.temaId] = Math.max(S.best[R.temaId] || 0, tot); save();
    }
    SFX.done();
    $('#h-total').innerHTML = tot + '<small>/' + max + ' ★</small>';
    const pct = max ? tot / max : 0;
    $('#h-pesan').textContent = pct >= 0.85 ? 'Luar biasa! Matamu tajam!' : pct >= 0.6 ? 'Bagus sekali!' : pct >= 0.35 ? 'Kerja bagus, terus berlatih!' : 'Ayo coba lagi, pasti bisa!';
    const sulit = R.res.filter(r => r.stars <= 1).map(r => r.k);
    $('#h-note').innerHTML = (R.baru ? '📖 <b>' + R.baru + ' kata baru</b> masuk Kamus Saya. ' : '') + (sulit.length ? sulit.length + ' kata masih sulit, latih lagi yuk.' : 'Semua kata dijawab dengan baik.');
    $('#h-latih').hidden = !sulit.length;
    $('#h-latih').onclick = () => startRound(R.temaId, sulit, true);
    $('#h-lagi').onclick = () => startRound(R.temaId);
    $('#hasil-h').textContent = 'Hasil · ' + R.t.nama;
    $('#h-list').innerHTML = R.res.map((r, i) => '<div class="ritem' + (r.stars ? '' : ' zero') + '"><img src="' + esc(r.k.img) + '" alt="">'
      + '<div class="info"><div class="w">' + esc(r.k.en) + '</div><div class="a">' + esc(r.k.arti) + '</div></div>'
      + '<button class="btn sm" data-sh="' + i + '" aria-label="Dengar kata ' + esc(r.k.en) + '">🔊</button>'
      + '<div class="s" aria-label="' + r.stars + ' bintang">' + starsTxt(r.stars) + '</div></div>').join('');
    $('#h-list').querySelectorAll('[data-sh]').forEach(b => b.addEventListener('click', () => say(R.res[+b.dataset.sh].k.en)));
    show('s-hasil');
  }

  /* ---------- kamus ---------- */
  let kamusTema = TEMA[0] && TEMA[0].id, kamusBack = 's-judul';
  function renderKamus() {
    const tot = totalKamus();
    $('#kamus-sub').textContent = tot + ' dari ' + ALL.length + ' kata sudah dikumpulkan';
    const ch = $('#kamus-chips'); ch.innerHTML = '';
    TEMA.forEach(t => {
      const b = document.createElement('button'); b.className = 'chip';
      b.setAttribute('aria-pressed', String(t.id === kamusTema));
      b.innerHTML = '<img src="' + esc(t.ikon) + '" alt="">' + esc(t.nama) + ' <small>' + (S.kamus[t.id] || []).length + '/' + t.kata.length + '</small>';
      b.addEventListener('click', () => { kamusTema = t.id; renderKamus(); });
      ch.appendChild(b);
    });
    const t = BY_ID[kamusTema], got = new Set(S.kamus[t.id] || []);
    const g = $('#kamus-grid'); g.innerHTML = '';
    t.kata.forEach(k => {
      const ok = got.has(k.en), d = document.createElement(ok ? 'button' : 'div');
      d.className = 'kc' + (ok ? '' : ' lockd');
      d.innerHTML = '<img src="' + esc(k.img) + '" alt="">' + (ok ? '<div class="w">' + esc(k.en) + ' 🔊</div><div class="a">' + esc(k.arti) + '</div>' : '<div class="w">???</div><div class="a">belum ditebak</div>');
      if (ok) { d.setAttribute('aria-label', k.en + ', artinya ' + k.arti + '. Tekan untuk mendengar.'); d.addEventListener('click', () => say(k.en)); }
      g.appendChild(d);
    });
    const sel = ch.querySelector('[aria-pressed="true"]'); if (sel) sel.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }
  $('#kamus-back').addEventListener('click', () => { if (kamusBack === 's-tema') renderTema(); show(kamusBack); });

  /* ---------- mode kelas ---------- */
  const KB = new Board($('#kelas-board'), i => kTile(i));
  const TEAM = ['Tim Merah', 'Tim Biru', 'Tim Kuning'];
  let K = null;
  function renderKelasAtur() {
    const sel = $('#ka-tema'); if (sel.options.length) return;
    [1, 2, 3].forEach(lv => {
      const og = document.createElement('optgroup'); og.label = TINGKAT[lv];
      TEMA.filter(t => t.tingkat === lv).forEach(t => { const o = document.createElement('option'); o.value = t.id; o.textContent = t.nama + ' · ' + t.arti + ' (' + t.kata.length + ')'; og.appendChild(o); });
      sel.appendChild(og);
    });
    const o = document.createElement('option'); o.value = 'mix'; o.textContent = 'Mixed Themes · Campuran Semua Tema'; sel.appendChild(o);
  }
  $('#ka-tim').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; $('#ka-tim').querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); });
  function kStart() {
    const id = $('#ka-tema').value, t = id === 'mix' ? MIX : BY_ID[id];
    const nTim = +($('#ka-tim [aria-pressed="true"]') || { dataset: { n: 2 } }).dataset.n;
    const jml = Math.min(+$('#ka-jml').value, t.kata.length);
    K = { t, words: shuffle(t.kata).slice(0, jml), i: 0, skor: new Array(nTim).fill(0), done: false };
    $('#km-h').textContent = t.nama;
    show('s-kelasmain'); kRenderTeams(); kLoad();
  }
  function kPoin() { return Math.max(1, KB.closed().length); }
  function kRenderTeams() {
    $('#km-teams').innerHTML = K.skor.map((s, i) => '<div class="team t' + i + '"><span class="nm">' + TEAM[i] + '</span><span class="sc">' + s + '</span>'
      + '<button class="btn sm" data-tim="' + i + '"' + (K.done ? ' disabled' : '') + '>✓ Benar <kbd>' + (i + 1) + '</kbd></button></div>').join('');
    $('#km-teams').querySelectorAll('[data-tim]').forEach(b => b.addEventListener('click', () => kBenar(+b.dataset.tim)));
  }
  async function kLoad() {
    K.done = false; $('#km-ans').hidden = true; $('#km-next').disabled = true; $('#km-jawab').disabled = false; $('#km-buka').disabled = false;
    $('#km-prog').textContent = 'Gambar ' + (K.i + 1) + '/' + K.words.length;
    $('#km-info').innerHTML = 'Poin bila ditebak sekarang: <b id="km-poin">' + NT + '</b>';
    kRenderTeams();
    await KB.load(K.words[K.i].img);
    kUpd();
    const nx = K.words[K.i + 1]; if (nx) loadImg(nx.img);
  }
  function kUpd() { const el = $('#km-poin'); if (el) el.textContent = kPoin(); if (!KB.closed().length) $('#km-buka').disabled = true; }
  function kTile(i) { if (K.done || KB.open[i]) return; KB.openTile(i); SFX.pop(); kUpd(); }
  function kBuka() { if (!K || K.done) return; if (KB.randomOpen() >= 0) SFX.pop(); kUpd(); }
  function kReveal(tim) {
    if (K.done) return;
    const k = K.words[K.i], p = kPoin();
    K.done = true;
    if (tim !== undefined) { K.skor[tim] += p; SFX.point(); }
    KB.revealAll(k.en); KB.el.classList.add('ok');
    $('#km-info').innerHTML = tim !== undefined ? '<b>+' + p + '</b> poin untuk ' + TEAM[tim] + '!' : 'Jawaban ditampilkan (tanpa poin).';
    const a = $('#km-ans'); a.hidden = false;
    a.innerHTML = '<div class="bigword">' + esc(k.en) + ' <button class="btn sm" id="km-say" aria-label="Dengar kata ' + esc(k.en) + '">🔊</button></div><div class="arti">artinya: <b>' + esc(k.arti) + '</b></div>';
    a.querySelector('#km-say').addEventListener('click', () => say(k.en));
    say(k.en);
    $('#km-buka').disabled = true; $('#km-jawab').disabled = true; $('#km-next').disabled = false;
    $('#km-next').textContent = K.i + 1 >= K.words.length ? 'Lihat pemenang →' : 'Gambar berikutnya →';
    kRenderTeams(); $('#km-next').focus({ preventScroll: true });
  }
  function kBenar(tim) { if (!K || K.done) return; kReveal(tim); }
  function kNext() {
    if (!K || !K.done) return;
    K.i++;
    if (K.i >= K.words.length) return kAkhir();
    kLoad(); $('#km-h').focus({ preventScroll: true });
  }
  function kAkhir() {
    const max = Math.max.apply(null, K.skor), win = K.skor.map((s, i) => s === max ? i : -1).filter(i => i >= 0);
    $('#kz-h').textContent = win.length > 1 ? 'Seri! ' + win.map(i => TEAM[i]).join(' & ') : 'Pemenang: ' + TEAM[win[0]] + '!';
    $('#kz-teams').innerHTML = K.skor.map((s, i) => '<div class="team t' + i + (win.includes(i) ? ' win' : '') + '"><span class="nm">' + (win.includes(i) ? '🏆 ' : '') + TEAM[i] + '</span><span class="sc">' + s + '</span></div>').join('');
    SFX.done(); show('s-kelasakhir');
  }
  $('#ka-mulai').addEventListener('click', kStart);
  $('#km-buka').addEventListener('click', kBuka);
  $('#km-jawab').addEventListener('click', () => kReveal());
  $('#km-next').addEventListener('click', kNext);
  $('#km-keluar').addEventListener('click', () => show('s-kelasatur'));
  $('#kz-lagi').addEventListener('click', kStart);

  /* ---------- tombol umum ---------- */
  document.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => {
    const id = b.dataset.go;
    if (id === 's-tema') renderTema();
    if (id === 's-kamus') { kamusBack = 's-tema'; renderKamus(); }
    if (id === 's-kelas') { kelasNext = 's-tema'; renderKelas(); }
    show(id);
  }));
  $('#b-mulai').addEventListener('click', () => {
    if (!S.kelas) { kelasNext = 's-tema'; renderKelas(); show('s-kelas'); }
    else { renderTema(); show('s-tema'); }
  });
  $('#b-kamus').addEventListener('click', () => { kamusBack = 's-judul'; renderKamus(); show('s-kamus'); });
  $('#b-kelas').addEventListener('click', () => { renderKelasAtur(); show('s-kelasatur'); });
  $('#b-keluar').addEventListener('click', () => { if (synth) synth.cancel(); renderTema(); show('s-tema'); });
  $('#b-intip').addEventListener('click', intip);
  function setTg() {
    $('#tg-sfx').setAttribute('aria-pressed', String(S.sfx));
    $('#tg-tts').setAttribute('aria-pressed', String(S.tts));
  }
  $('#tg-sfx').addEventListener('click', () => { S.sfx = !S.sfx; save(); setTg(); SFX.tap(); });
  $('#tg-tts').addEventListener('click', () => { S.tts = !S.tts; save(); setTg(); toast(S.tts ? 'Kata dibacakan otomatis setelah ditebak.' : 'Kata tidak dibacakan otomatis (tombol 🔊 tetap bisa dipakai).'); });

  /* ---------- papan ketik ---------- */
  document.addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const tag = (e.target && e.target.tagName) || '';
    const typing = tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA';
    if (!$('#s-main').hidden && W) {
      if (W.done) { if (e.key === 'Enter' && tag !== 'BUTTON') { e.preventDefault(); lanjut(); } return; }
      if (typing) return;
      const key = e.key.toLowerCase();
      if (R.mode === 'pilih') {
        if (['1', '2', '3'].includes(key)) { e.preventDefault(); pilih(+key - 1); return; }
        if (key === 'i') { e.preventDefault(); intip(); }
      } else if (R.mode === 'susun') {
        if (/^[a-z]$/.test(key)) {
          const pi = W.pool.findIndex(o => !o.used && o.ch === key);
          if (pi >= 0) { e.preventDefault(); taruh(pi); }
          else if (key === 'i') { e.preventDefault(); intip(); }
        } else if (e.key === 'Backspace') {
          e.preventDefault();
          for (let s = W.slots.length - 1; s >= 0; s--) if (W.slots[s] >= 0 && !W.lock[s]) { ambil(s); break; }
        }
      } else if (key === 'i') { e.preventDefault(); intip(); }
      return;
    }
    if (!$('#s-kelasmain').hidden && K && !typing) {
      if (e.key === ' ' || e.key === 'Spacebar') { if (tag === 'BUTTON' && e.target.id !== 'km-buka') return; e.preventDefault(); kBuka(); }
      else if (['1', '2', '3'].includes(e.key) && +e.key <= K.skor.length) { e.preventDefault(); kBenar(+e.key - 1); }
      else if (e.key === 'Enter') { if (tag === 'BUTTON') return; e.preventDefault(); if (!K.done) kReveal(); else kNext(); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); kNext(); }
    }
  });

  /* ---------- mulai ---------- */
  document.querySelectorAll('.versi').forEach(el => { el.textContent = 'v' + VERSI; });
  setTg();
  show('s-judul');
  window.TebakVocab = { versi: VERSI, jumlahKata: ALL.length, jumlahTema: TEMA.length };
})();
