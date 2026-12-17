/* =========================================================================
   A atau An? — Lapak Kata Kiko
   Logika permainan. Data kata ada di js/data.js.
   ========================================================================= */
(function () {
  'use strict';
  const APP_VERSION = '1.0.0';
  const D = window.AAN_DATA;
  const $ = id => document.getElementById(id);
  const reduced = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const esc = s => String(s).replace(/[&<>"]/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]));

  /* ---------------- Penyimpanan ---------------- */
  const STORE = 'thb-aan-v1';
  const DEF = { kelas: null, stars: {}, sfx: true, tts: true, tips: {} };
  let S = (function () {
    try { return Object.assign({}, DEF, JSON.parse(localStorage.getItem(STORE) || '{}')); }
    catch (e) { return Object.assign({}, DEF); }
  })();
  function save() { try { localStorage.setItem(STORE, JSON.stringify(S)); } catch (e) { /* mode privat */ } }

  /* ---------------- Kartu ---------------- */
  const NOT_NAME = ['I', 'There', 'My', 'We', 'Mrs.', 'Mr.', 'The'];
  function vowelSound(word) {
    const b = D.BUNYI[word];
    return b ? b.v : /^[aeiou]/.test(word);
  }
  function makeItem(arr) {
    const [x, a, e, id] = arr;
    const t = x.includes('___') ? (/[.?!]$/.test(x) ? 's' : 'p') : 'w';
    const after = t === 'w' ? x : x.split('___')[1].trim();
    const key = after.match(/^[A-Za-z]+/)[0].toLowerCase();
    const say = t === 's' ? after.split(/[.,!?]| (?:in|at|on|to|for|every|near)\b/)[0].trim() : after;
    const full = t === 'w' ? a + ' ' + x : x.replace('___', a);
    const item = { x, a, e, id, t, key, say, full, short: a + ' ' + say };
    const calc = vowelSound(key) ? 'an' : 'a';
    if (calc !== a) console.warn('[A atau An] kunci tidak cocok:', x, a, calc);
    return item;
  }
  const POOLS = {};
  Object.keys(D.P).forEach(k => { POOLS[k] = D.P[k].map(makeItem); });

  function shuffle(a) {
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }
  function buildDeck(lv) {
    const used = new Set(), deck = [];
    lv.pick.forEach(([pool, n]) => {
      shuffle(POOLS[pool].slice()).filter(it => !used.has(it.x)).slice(0, n)
        .forEach(it => { used.add(it.x); deck.push(it); });
    });
    return shuffle(deck);
  }

  /* Penjelasan saat salah */
  function why(it) {
    const b = D.BUNYI[it.key], v = vowelSound(it.key), L = [];
    if (it.t !== 'w') L.push(`Lihat kata tepat sesudah ${it.t === 's' ? 'titik-titik' : 'a/an'}: <b>"${esc(it.key)}"</b>.`);
    if (b) L.push(esc(b.ket));
    else L.push(`${it.t === 'w' ? `<b>"${esc(it.key)}"</b>` : 'Kata itu'} diawali bunyi <b>${v ? 'vokal' : 'konsonan'}</b> <span class="hl">${esc(it.key[0])}</span>.`);
    if (it.t === 'p') {
      const noun = it.x.trim().split(/\s+/).pop().toLowerCase();
      if (vowelSound(noun) !== v) L.push(`Kata "${esc(noun)}" tidak menentukan, karena letaknya tidak tepat sesudah a/an.`);
    }
    if (it.t === 's') {
      const first = it.x.split(/\s+/)[0];
      if (!NOT_NAME.includes(first) && /^[A-Z]/.test(first) && vowelSound(first.toLowerCase()) !== v)
        L.push(`Nama "${esc(first)}" di awal kalimat tidak berpengaruh.`);
    }
    L.push(`Jadi pakai <b class="t-${it.a}">${it.a}</b>: ${fullHtml(it)}${it.t === 's' ? '' : '.'}`);
    return L.join(' ');
  }
  /* Kalimat lengkap dengan a/an diberi warna */
  function fullHtml(it) {
    const art = `<span class="t-${it.a}">${it.a}</span>`;
    const parts = it.t === 'w' ? ['', ' ' + it.x] : it.x.split('___');
    return `<b>${esc(parts[0])}${art}${esc(parts[1])}</b>`;
  }

  /* ---------------- Kiko ---------------- */
  const KIKO = `<svg class="kiko" viewBox="0 -6 124 162" aria-hidden="true">
  <path d="M44 34 C28 14 8 16 4 22 C16 22 26 28 38 40 Z" fill="#1d4ed8" stroke="#14213d" stroke-width="3" stroke-linejoin="round"/>
  <path d="M48 28 C38 6 20 2 12 8 C26 10 36 20 42 34 Z" fill="#ffc928" stroke="#14213d" stroke-width="3" stroke-linejoin="round"/>
  <path d="M56 22 C54 4 42 -4 32 0 C44 6 48 16 50 26 Z" fill="#e63946" stroke="#14213d" stroke-width="3" stroke-linejoin="round"/>
  <path d="M46 112 L22 150 L38 152 L58 118 Z" fill="#e63946" stroke="#14213d" stroke-width="3" stroke-linejoin="round"/>
  <path d="M54 116 L40 156 L56 154 L66 118 Z" fill="#ffc928" stroke="#14213d" stroke-width="3" stroke-linejoin="round"/>
  <ellipse cx="62" cy="86" rx="30" ry="36" fill="#1d4ed8" stroke="#14213d" stroke-width="3"/>
  <ellipse cx="68" cy="94" rx="17" ry="25" fill="#ffc928"/>
  <path d="M66 78 q8 6 0 12 M64 96 q8 6 0 12" fill="none" stroke="#e0a800" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M38 70 q-16 26 2 50 q16 -8 16 -30 q-2 -16 -18 -20z" fill="#13307f" stroke="#14213d" stroke-width="3" stroke-linejoin="round"/>
  <path d="M42 90 q6 4 10 2 M42 101 q6 4 10 2" fill="none" stroke="#5b7cff" stroke-width="2.5" stroke-linecap="round"/>
  <rect x="26" y="121" width="82" height="9" rx="4.5" fill="#c98a4b" stroke="#14213d" stroke-width="3"/>
  <path d="M56 116 q-4 6 -1 10 M62 117 q0 6 3 9 M74 116 q-4 6 -1 10 M80 117 q0 6 3 9" fill="none" stroke="#14213d" stroke-width="3.5" stroke-linecap="round"/>
  <circle cx="64" cy="44" r="27" fill="#e63946" stroke="#14213d" stroke-width="3"/>
  <circle cx="58" cy="56" r="5.5" fill="#ff9aa3"/>
  <g class="k-eye"><circle cx="73" cy="39" r="9" fill="#fff" stroke="#14213d" stroke-width="2.5"/><circle cx="75" cy="40" r="4.5" fill="#14213d"/><circle cx="76.6" cy="38.4" r="1.5" fill="#fff"/></g>
  <path d="M87 36 q18 2 16 22 q-1 5 -5 3 q-2 -10 -13 -11 z" fill="#ffc928" stroke="#14213d" stroke-width="3" stroke-linejoin="round"/>
  <path d="M86 52 q7 2 9 8 q-7 2 -11 -3z" fill="#e0a800" stroke="#14213d" stroke-width="2.5" stroke-linejoin="round"/>
</svg>`;
  document.querySelectorAll('[data-kiko]').forEach(el => { el.innerHTML = KIKO; });
  let moodT;
  function mood(m) {
    const k = $('kiko'); k.classList.remove('happy', 'think');
    void k.offsetWidth; if (m) k.classList.add(m);
    clearTimeout(moodT); moodT = setTimeout(() => k.classList.remove('happy', 'think'), 900);
  }

  /* ---------------- Suara ---------------- */
  let AC = null;
  function tone(f, t0, dur, type, g) {
    if (!S.sfx) return;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      if (AC.state === 'suspended') AC.resume();
      const o = AC.createOscillator(), v = AC.createGain(), t = AC.currentTime + t0;
      o.type = type || 'sine'; o.frequency.setValueAtTime(f, t);
      v.gain.setValueAtTime(0.0001, t); v.gain.exponentialRampToValueAtTime(g || 0.12, t + 0.02);
      v.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(v).connect(AC.destination); o.start(t); o.stop(t + dur + 0.05);
    } catch (e) { /* tanpa suara */ }
  }
  const SFX = {
    ok() { tone(660, 0, .14, 'triangle'); tone(990, .1, .22, 'triangle'); },
    no() { tone(260, 0, .18, 'sine', .1); tone(200, .12, .25, 'sine', .08); },
    win() { [523, 659, 784, 1047].forEach((f, i) => tone(f, i * .12, .3, 'triangle', .11)); },
    tap() { tone(520, 0, .06, 'sine', .05); }
  };

  const synth = window.speechSynthesis;
  let voices = [];
  function loadVoices() { try { voices = synth ? synth.getVoices() : []; } catch (e) { voices = []; } }
  if (synth) { loadVoices(); synth.onvoiceschanged = loadVoices; }
  function pickVoice(lang) {
    const pref = lang === 'en' ? ['Google US English', 'Microsoft Aria', 'Microsoft Jenny', 'Microsoft Zira', 'Samantha']
      : ['Google Bahasa Indonesia', 'Microsoft Gadis', 'Damayanti'];
    const list = voices.filter(v => v.lang && v.lang.toLowerCase().startsWith(lang));
    for (const p of pref) { const v = list.find(x => x.name.includes(p)); if (v) return v; }
    return list.find(v => /en-us|id-id/i.test(v.lang)) || list[0] || null;
  }
  function speak(text, lang, force) {
    if (!synth || (!S.tts && !force)) return false;
    try {
      synth.cancel();
      const u = new SpeechSynthesisUtterance(text);
      const v = pickVoice(lang || 'en');
      u.lang = lang === 'id' ? 'id-ID' : 'en-US';
      if (v) u.voice = v;
      u.rate = lang === 'id' ? 1 : 0.85;
      synth.speak(u);
      return true;
    } catch (e) { return false; }
  }

  /* ---------------- Layar & modal ---------------- */
  function show(id) {
    ['s-judul', 's-peta', 's-main'].forEach(s => { $(s).hidden = s !== id; });
    window.scrollTo(0, 0);
  }
  let modalBack = null, modalClose = null;
  function openModal(html, opts) {
    opts = opts || {};
    $('sheet').innerHTML = html;
    $('sheet').setAttribute('aria-label', opts.label || 'Pesan');
    $('modal').hidden = false;
    modalBack = document.activeElement; modalClose = opts.onClose || null;
    const f = $('sheet').querySelector('[data-focus]') || $('sheet').querySelector('button');
    if (f) f.focus();
  }
  function closeModal() {
    if ($('modal').hidden) return;
    $('modal').hidden = true;
    const cb = modalClose; modalClose = null;
    if (cb) cb();
    else if (modalBack && modalBack.focus && document.body.contains(modalBack)) modalBack.focus();
  }
  $('modal').addEventListener('click', e => { if (e.target === $('modal') && !game.modalLock) closeModal(); });
  let toastT;
  function toast(msg) {
    const t = $('toast'); t.textContent = msg; t.hidden = false;
    clearTimeout(toastT); toastT = setTimeout(() => { t.hidden = true; }, 2600);
  }

  /* ---------------- Pengaturan suara ---------------- */
  function syncToggles() {
    document.querySelectorAll('.tg').forEach(b => {
      const k = b.dataset.tg; b.setAttribute('aria-pressed', S[k] ? 'true' : 'false');
      b.title = (k === 'sfx' ? 'Efek suara: ' : 'Suara baca: ') + (S[k] ? 'hidup' : 'mati');
      b.setAttribute('aria-label', b.title);
    });
  }
  document.querySelectorAll('.tg').forEach(b => b.addEventListener('click', () => {
    const k = b.dataset.tg; S[k] = !S[k]; save(); syncToggles();
    if (k === 'tts' && !S.tts && synth) synth.cancel();
    toast(b.title);
  }));

  /* ---------------- Tips & cara bermain ---------------- */
  function tipHtml(key, startBtn) {
    const T = D.TIPS[key];
    return `<div class="head"><div class="kiko-wrap">${KIKO}</div><h2>Tips Kiko: ${esc(T.judul)}</h2></div>
      ${T.isi.map(p => `<p>${p}</p>`).join('')}
      <p><b>Ketuk contoh untuk mendengar:</b></p>
      <div class="ex">${T.contoh.map(([a, w]) => `<button data-say="${esc(a + ' ' + w)}"><span class="t-${a}">${a}</span> ${esc(w)} 🔊</button>`).join('')}</div>
      <div class="row">${startBtn ? `<button class="btn primary" data-focus data-close>Ayo mulai!</button>` : `<button class="btn primary" data-focus data-close>Mengerti</button>`}</div>`;
  }
  function wireSheet() {
    $('sheet').querySelectorAll('[data-say]').forEach(b => b.addEventListener('click', () => {
      if (!speak(b.dataset.say, 'en', true)) toast('Suara baca tidak tersedia di perangkat ini.');
    }));
    $('sheet').querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', closeModal));
  }
  function showTip(key, startBtn, onClose) {
    openModal(tipHtml(key, startBtn), { label: 'Tips Kiko', onClose });
    wireSheet();
  }
  function showRules() {
    const keys = ['dasar', 'sifat', 'bunyi', 'kalimat'];
    openModal(`<div class="head"><div class="kiko-wrap">${KIKO}</div><h2>Aturan a / an</h2></div>
      ${keys.map(k => `<h3 style="margin:14px 0 4px">${esc(D.TIPS[k].judul)}</h3>${D.TIPS[k].isi.map(p => `<p style="margin:4px 0">${p}</p>`).join('')}
      <div class="ex">${D.TIPS[k].contoh.map(([a, w]) => `<button data-say="${esc(a + ' ' + w)}"><span class="t-${a}">${a}</span> ${esc(w)} 🔊</button>`).join('')}</div>`).join('')}
      <div class="row"><button class="btn primary" data-focus data-close>Tutup</button></div>`, { label: 'Aturan a dan an' });
    wireSheet();
  }
  function showHow() {
    openModal(`<div class="head"><div class="kiko-wrap">${KIKO}</div><h2>Cara bermain</h2></div>
      <ol>
        <li>Pembeli datang membawa kartu barang ke lapak Kiko.</li>
        <li>Pilih keranjang <b class="t-a">a</b> atau <b class="t-an">an</b>: ketuk keranjangnya, seret kartunya, atau tekan <b>A</b> / <b>N</b> di papan ketik.</li>
        <li>Ragu? Tekan 🔊 untuk mendengar bunyi awal kata.</li>
        <li>Kalau salah, Kiko menjelaskan alasannya. Kartunya akan muncul lagi supaya kamu bisa mencoba lagi.</li>
        <li>Benar di percobaan pertama memberi bintang. Kumpulkan ⭐ dan lencana!</li>
      </ol>
      <div class="row"><button class="btn primary" data-focus data-close>Siap!</button></div>`, { label: 'Cara bermain' });
    wireSheet();
  }

  /* ---------------- Peta level ---------------- */
  const COLORS = ['var(--blue)', 'var(--red)', 'var(--yellow)'];
  const BADGES = [
    { id: 'vokal', ic: '🅰️', nama: 'Ahli Vokal', syarat: '3 bintang di Level 1 dan 2', ok: s => s[1] === 3 && s[2] === 3 },
    { id: 'sifat', ic: '🔎', nama: 'Jeli Kata Sifat', syarat: '3 bintang di Level 4', ok: s => s[4] === 3 },
    { id: 'bunyi', ic: '👂', nama: 'Detektif Bunyi', syarat: '3 bintang di Level 5', ok: s => s[5] === 3 },
    { id: 'kalimat', ic: '📝', nama: 'Juara Kalimat', syarat: '3 bintang di Level 6', ok: s => s[6] === 3 },
    { id: 'kiko', ic: '🦜', nama: 'Sahabat Kiko', syarat: 'Selesaikan semua level', ok: s => D.LEVELS.every(l => s[l.id] >= 1) }
  ];
  const earned = () => BADGES.filter(b => b.ok(S.stars)).map(b => b.id);
  function unlocked(lv) {
    if (lv.id === 1) return true;
    if (S.stars[lv.id - 1] >= 1) return true;
    return !!S.kelas && lv.kelas <= S.kelas;
  }
  function starStr(n) { return '★'.repeat(n) + `<span class="off">${'★'.repeat(3 - n)}</span>`; }
  function renderMap() {
    $('kelas').innerHTML = 'Kelasku:' + [3, 4, 5, 6].map(k =>
      `<button class="chip" data-k="${k}" aria-pressed="${S.kelas === k}">${k}</button>`).join('') +
      '<span style="font-weight:600;color:var(--ink-2);font-size:14px">Level kelasmu dan di bawahnya langsung terbuka.</span>';
    $('kelas').querySelectorAll('.chip').forEach(b => b.addEventListener('click', () => {
      S.kelas = +b.dataset.k; save(); SFX.tap(); renderMap();
    }));
    $('levels').innerHTML = D.LEVELS.map((lv, i) => {
      const st = S.stars[lv.id] || 0, open = unlocked(lv);
      return `<button class="lv${open ? '' : ' lock'}${i % 3 === 2 ? ' y' : ''}" data-lv="${lv.id}" style="--c:${COLORS[i % 3]}"
        aria-label="Level ${lv.id}, ${esc(lv.nama)}, kelas ${lv.kelas}, ${open ? st + ' dari 3 bintang' : 'terkunci'}">
        ${open ? '' : '<span class="lk" aria-hidden="true">🔒</span>'}
        <span class="n">${lv.id}</span><span class="nm">${esc(lv.nama)}</span>
        <span class="kl">Kelas ${lv.kelas}</span><span class="st" aria-hidden="true">${starStr(st)}</span></button>`;
    }).join('');
    $('levels').querySelectorAll('.lv').forEach(b => b.addEventListener('click', () => {
      const lv = D.LEVELS.find(l => l.id === +b.dataset.lv);
      if (!unlocked(lv)) { toast('Selesaikan level sebelumnya dulu, atau pilih kelasmu di atas.'); return; }
      startLevel(lv.id);
    }));
    const got = earned();
    $('badges').innerHTML = BADGES.map(b => `<div class="badge${got.includes(b.id) ? '' : ' off'}">
      <span class="ic emo" aria-hidden="true">${b.ic}</span><div><b>${esc(b.nama)}</b><small>${got.includes(b.id) ? 'Sudah didapat!' : esc(b.syarat)}</small></div></div>`).join('');
  }
  function goMap() {
    show('s-peta'); renderMap(); syncToggles();
    if (!S.kelas) {
      openModal(`<div class="head"><div class="kiko-wrap">${KIKO}</div><h2>Kamu kelas berapa?</h2></div>
        <p>Kiko akan membuka level yang cocok untukmu. Pilihan ini bisa diubah nanti.</p>
        <div class="ex">${[3, 4, 5, 6].map(k => `<button data-kelas="${k}">Kelas ${k}</button>`).join('')}</div>
        <p style="font-size:14px;color:var(--ink-2)">Kelas 1–2 boleh memilih kelas 3.</p>`, { label: 'Pilih kelas' });
      $('sheet').querySelectorAll('[data-kelas]').forEach(b => b.addEventListener('click', () => {
        S.kelas = +b.dataset.kelas; save(); closeModal(); renderMap();
      }));
    }
  }

  /* ---------------- Permainan ---------------- */
  const game = { lv: null, queue: [], total: 0, done: 0, first: 0, tries: {}, missed: [], cur: null, busy: true, modalLock: false, cnt: { a: 0, an: 0 } };
  const NEW_MSG = ['Pembeli datang! Masuk keranjang mana?', 'Ayo, <b>a</b> atau <b>an</b>?', 'Kalau ragu, tekan 🔊 dan dengar bunyi awalnya.', 'Barang berikutnya! Pilih keranjangnya.'];
  const NEW_MSG_S = ['Isi titik-titiknya: <b>a</b> atau <b>an</b>?', 'Lihat kata tepat sesudah titik-titik.'];
  let bubblePlain = '';

  function bubble(html, cls, actions) {
    $('bubble').className = 'bubble' + (cls ? ' ' + cls : '');
    $('bubble-txt').innerHTML = html;
    const tmp = document.createElement('div'); tmp.innerHTML = html; bubblePlain = tmp.textContent;
    const act = $('bubble-act'); act.innerHTML = '';
    (actions || []).forEach(a => {
      const b = document.createElement('button'); b.className = 'btn sm ' + (a.cls || ''); b.textContent = a.text;
      b.addEventListener('click', a.fn); act.appendChild(b);
    });
    const first = act.querySelector('button'); if (first) first.focus();
  }

  function startLevel(id) {
    const lv = D.LEVELS.find(l => l.id === id);
    Object.assign(game, { lv, queue: buildDeck(lv), done: 0, first: 0, tries: {}, missed: [], cur: null, busy: true, cnt: { a: 0, an: 0 } });
    game.total = game.queue.length;
    $('lv-nama').textContent = `Level ${lv.id}: ${lv.nama}`;
    ['a', 'an'].forEach(k => { $('cnt-' + k).textContent = '0'; $('mini-' + k).innerHTML = ''; });
    $('card').style.visibility = 'hidden';
    progress();
    show('s-main'); syncToggles();
    bubble('Selamat datang di lapak Kiko!');
    if (lv.tip && !S.tips[lv.tip]) {
      S.tips[lv.tip] = 1; save();
      showTip(lv.tip, true, () => nextCard());
    } else nextCard();
  }
  function progress() {
    $('prog-bar').style.width = (game.total ? game.done / game.total * 100 : 0) + '%';
    $('prog').setAttribute('aria-valuemax', game.total); $('prog').setAttribute('aria-valuenow', game.done);
    $('prog-txt').textContent = `${game.done}/${game.total} barang · benar langsung: ${game.first}`;
  }
  function cardHtml(it, hint) {
    const parts = it.t === 'w' ? ['', ' ' + it.x] : it.x.split('___');
    let after = esc(parts[1]);
    if (hint) after = after.replace(/^(\s*)([A-Za-z])([A-Za-z]*)/, '$1<span class="key"><span class="hl">$2</span>$3</span>');
    return `${esc(parts[0])}<span class="slot" id="slot">?</span>${after}`;
  }
  let offX = 0, offY = 0;
  function nextCard() {
    if (!game.queue.length) return finish();
    const it = game.cur = game.queue.shift();
    const card = $('card');
    card.getAnimations().forEach(a => a.cancel());
    card.style.transform = ''; offX = offY = 0;
    card.className = 'card ' + it.t;
    card.dataset.t = it.x;
    $('card-emo').textContent = it.e;
    $('card-txt').innerHTML = cardHtml(it, game.lv.petunjuk);
    card.setAttribute('aria-label', 'Kartu: ' + (it.t === 'w' ? 'titik-titik ' + it.x : it.x.replace('___', 'titik-titik')));
    card.style.visibility = 'visible';
    if (!reduced()) card.animate([{ transform: 'translateX(60px) rotate(4deg)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 320, easing: 'cubic-bezier(.2,.8,.3,1.2)' });
    const again = game.tries[it.x] ? 'Kartu ini muncul lagi. Kamu pasti bisa! ' : '';
    const msgs = it.t === 's' ? NEW_MSG_S : NEW_MSG;
    bubble(again + msgs[Math.floor(Math.random() * msgs.length)]);
    game.busy = false;
  }

  function choose(art) {
    const it = game.cur;
    if (game.busy || !it || !$('modal').hidden) { snapBack(); return; }
    game.busy = true;
    const card = $('card'), slot = $('slot'), bk = $('bk-' + art);
    if (art === it.a) {
      const firstTry = !game.tries[it.x];
      if (firstTry) game.first++;
      game.done++; progress();
      slot.textContent = art; slot.className = 'slot fill t-' + art;
      SFX.ok(); mood('happy');
      const b = D.BUNYI[it.key];
      const baca = b && it.t !== 's' ? ` <small>(${esc(it.key)} dibaca "${esc(b.baca)}")</small>` : '';
      bubble(`<span class="mark ok" aria-hidden="true">✓</span><b>Benar!</b> ${fullHtml(it)}${baca}<br>${esc(it.id)}`, 'ok');
      speak(it.full, 'en');
      game.cnt[art]++; $('cnt-' + art).textContent = game.cnt[art];
      const li = document.createElement('li'); li.textContent = it.short;
      const ul = $('mini-' + art); ul.prepend(li); while (ul.children.length > 3) ul.lastChild.remove();
      const delay = it.t === 's' ? 2300 : it.t === 'p' ? 1600 : 1300;
      setTimeout(() => {
        fly(card, bk);
        if (!reduced()) bk.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.06,.94)' }, { transform: 'scale(1)' }], { duration: 320, delay: 300 });
        setTimeout(nextCard, reduced() ? 150 : 480);
      }, delay);
    } else {
      game.tries[it.x] = (game.tries[it.x] || 0) + 1;
      if (!game.missed.includes(it)) game.missed.push(it);
      slot.textContent = art; slot.className = 'slot wrong';
      SFX.no(); mood('think');
      snapBack();
      if (!reduced()) card.animate([{ transform: 'translateX(0)' }, { transform: 'translateX(-10px)' }, { transform: 'translateX(10px)' }, { transform: 'translateX(-6px)' }, { transform: 'translateX(0)' }], { duration: 380 });
      bubble(`<span class="mark no" aria-hidden="true">✗</span><b>Belum tepat.</b> ${why(it)}`, 'no',
        [{ text: 'Mengerti 👍', cls: 'blue', fn: () => {
          const pos = Math.min(2, game.queue.length);
          game.queue.splice(pos, 0, it);
          if (!reduced()) card.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, fill: 'forwards' });
          setTimeout(nextCard, reduced() ? 0 : 200);
        } }]);
    }
  }
  function fly(card, bk) {
    const c = card.getBoundingClientRect(), b = bk.getBoundingClientRect();
    const baseX = c.left + c.width / 2 - offX, baseY = c.top + c.height / 2 - offY;
    const tx = b.left + b.width / 2 - baseX, ty = b.top + b.height * 0.45 - baseY;
    const from = `translate(${offX}px,${offY}px)`;
    card.style.transform = '';
    if (reduced()) { card.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 120, fill: 'forwards' }); return; }
    card.animate([{ transform: from + ' scale(1)', opacity: 1 }, { transform: `translate(${tx}px,${ty}px) scale(.2) rotate(-8deg)`, opacity: 0 }],
      { duration: 460, easing: 'cubic-bezier(.5,0,.75,0)', fill: 'forwards' });
  }
  function snapBack() {
    const card = $('card');
    if (!offX && !offY) return;
    const from = `translate(${offX}px,${offY}px)`;
    card.style.transform = ''; offX = offY = 0;
    if (!reduced()) card.animate([{ transform: from }, { transform: 'none' }], { duration: 220, easing: 'ease-out' });
  }

  function finish() {
    game.busy = true; game.cur = null;
    $('card').style.visibility = 'hidden';
    const lv = game.lv, ratio = game.first / game.total;
    const stars = ratio >= 0.9 ? 3 : ratio >= 0.7 ? 2 : 1;
    const before = earned();
    const best = Math.max(S.stars[lv.id] || 0, stars);
    S.stars[lv.id] = best; save();
    const fresh = BADGES.filter(b => earned().includes(b.id) && !before.includes(b.id));
    const next = D.LEVELS.find(l => l.id === lv.id + 1);
    SFX.win(); mood('happy');
    bubble('<b>Lapak selesai!</b> Semua barang sudah masuk keranjang.', 'ok');
    const msg = stars === 3 ? 'Hebat sekali! Kamu teliti mendengar bunyi awal kata.' :
      stars === 2 ? 'Bagus! Sedikit lagi menuju 3 bintang.' : 'Kamu berhasil menyelesaikannya. Coba lagi untuk dapat lebih banyak bintang!';
    openModal(`<div class="head"><div class="kiko-wrap">${KIKO}</div><h2>Level ${lv.id} selesai!</h2></div>
      <div class="stars" role="img" aria-label="${stars} dari 3 bintang">${starStr(stars)}</div>
      <p style="text-align:center;margin:0"><b>${game.first} dari ${game.total}</b> benar di percobaan pertama. ${esc(msg)}</p>
      ${fresh.map(b => `<div class="newbadge"><span class="emo" aria-hidden="true">${b.ic}</span>Lencana baru: ${esc(b.nama)}!</div>`).join('')}
      ${game.missed.length ? `<p style="margin-bottom:4px"><b>Ayo ulangi kata-kata ini:</b></p><ul class="review">${game.missed.map((it, i) =>
        `<li><span class="emo" aria-hidden="true">${it.e}</span><span class="tx">${fullHtml(it)}<br><small>${esc(it.id)}</small></span><button data-rv="${i}" aria-label="Dengar ${esc(it.full)}">🔊</button></li>`).join('')}</ul>` : '<p style="text-align:center">Sempurna, tidak ada yang salah! 🎉</p>'}
      <div class="row">
        ${next ? `<button class="btn primary" id="r-next" data-focus>Level berikutnya →</button>` : ''}
        <button class="btn${next ? '' : ' primary'}" id="r-again"${next ? '' : ' data-focus'}>Main lagi</button>
        <button class="btn" id="r-map">Peta level</button>
      </div>`, { label: 'Hasil level' });
    game.modalLock = true;
    $('sheet').querySelectorAll('[data-rv]').forEach(b => b.addEventListener('click', () => {
      if (!speak(game.missed[+b.dataset.rv].full, 'en', true)) toast('Suara baca tidak tersedia di perangkat ini.');
    }));
    const go = fn => () => { game.modalLock = false; $('modal').hidden = true; modalClose = null; fn(); };
    if (next) $('r-next').addEventListener('click', go(() => startLevel(next.id)));
    $('r-again').addEventListener('click', go(() => startLevel(lv.id)));
    $('r-map').addEventListener('click', go(goMap));
  }

  /* ---------------- Seret kartu ---------------- */
  let drag = null;
  const card = $('card');
  function basketAt(x, y) {
    for (const art of ['a', 'an']) {
      const r = $('bk-' + art).getBoundingClientRect();
      if (x >= r.left && x <= r.right && y >= r.top && y <= r.bottom) return art;
    }
    return null;
  }
  card.addEventListener('pointerdown', e => {
    if (game.busy || !game.cur || e.target.closest('.say')) return;
    drag = { x0: e.clientX, y0: e.clientY, moved: false, id: e.pointerId };
    try { card.setPointerCapture(e.pointerId); } catch (_) { }
  });
  card.addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x0, dy = e.clientY - drag.y0;
    if (!drag.moved && Math.hypot(dx, dy) < 8) return;
    drag.moved = true; offX = dx; offY = dy;
    card.style.transform = `translate(${dx}px,${dy}px) rotate(${Math.max(-8, Math.min(8, dx / 25))}deg)`;
    const over = basketAt(e.clientX, e.clientY);
    ['a', 'an'].forEach(k => $('bk-' + k).classList.toggle('over', k === over));
  });
  function endDrag(e) {
    if (!drag || e.pointerId !== drag.id) return;
    const d = drag; drag = null;
    ['a', 'an'].forEach(k => $('bk-' + k).classList.remove('over'));
    if (!d.moved) { if (e.type === 'pointerup') sayCard(); return; }
    const art = e.type === 'pointerup' ? basketAt(e.clientX, e.clientY) : null;
    if (art) choose(art); else snapBack();
  }
  card.addEventListener('pointerup', endDrag);
  card.addEventListener('pointercancel', endDrag);

  function sayCard() {
    if (!game.cur) return;
    if (!speak(game.cur.say, 'en', true)) toast('Suara baca tidak tersedia di perangkat ini.');
  }

  /* ---------------- Tombol & papan ketik ---------------- */
  $('bk-a').addEventListener('click', () => choose('a'));
  $('bk-an').addEventListener('click', () => choose('an'));
  $('btn-dengar').addEventListener('click', e => { e.stopPropagation(); sayCard(); });
  $('bubble-read').addEventListener('click', () => {
    if (!speak(bubblePlain.replace(/[✓✗]/g, ''), 'id', true)) toast('Suara baca tidak tersedia di perangkat ini.');
  });
  $('btn-mulai').addEventListener('click', () => { SFX.tap(); goMap(); });
  $('btn-cara').addEventListener('click', showHow);
  $('btn-cara2').addEventListener('click', showHow);
  $('btn-aturan').addEventListener('click', showRules);
  $('peta-judul').addEventListener('click', () => show('s-judul'));
  $('main-peta').addEventListener('click', () => { game.busy = true; if (synth) synth.cancel(); goMap(); });
  $('main-tip').addEventListener('click', () => showTip(game.lv && game.lv.tip ? game.lv.tip : 'dasar', false));
  document.addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (!$('modal').hidden) { if (e.key === 'Escape' && !game.modalLock) closeModal(); return; }
    if ($('s-main').hidden) return;
    const k = e.key.toLowerCase();
    if (k === 'a' || e.key === 'ArrowLeft') { e.preventDefault(); choose('a'); }
    else if (k === 'n' || e.key === 'ArrowRight') { e.preventDefault(); choose('an'); }
    else if (k === 'd') { e.preventDefault(); sayCard(); }
  });

  $('ver').textContent = 'v' + APP_VERSION;
  syncToggles();
  window.AAN_VERSION = APP_VERSION;
})();
