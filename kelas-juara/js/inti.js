/* Kelas Juara — inti bersama: sambungan database, tampilan teks soal, suara, avatar Komo. */
'use strict';
const VERSI = '1.2.0';
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const angka = n => Number(n || 0).toLocaleString('id-ID');
const tunda = ms => new Promise(r => setTimeout(r, ms));

/* ---------- penyimpanan lokal (aman bila diblokir) ---------- */
function bacaLokal(k, awal) { try { const v = localStorage.getItem('kj:' + k); return v == null ? awal : JSON.parse(v); } catch (e) { return awal; } }
function tulisLokal(k, v) { try { if (v == null) localStorage.removeItem('kj:' + k); else localStorage.setItem('kj:' + k, JSON.stringify(v)); } catch (e) { } }

/* ---------- Supabase RPC ---------- */
const KJ = { onSesiHabis: null };
async function rpc(fn, args) {
  const c = window.KJ_CONFIG || {};
  if (!c.url || !c.key) throw new Error('Database belum diatur (config.js).');
  const h = { apikey: c.key, 'Content-Type': 'application/json' };
  if (/^eyJ/.test(c.key)) h.Authorization = 'Bearer ' + c.key;
  const ctl = new AbortController();
  const tm = setTimeout(() => ctl.abort(), 25000);
  let r;
  try {
    r = await fetch(c.url.replace(/\/$/, '') + '/rest/v1/rpc/' + fn, { method: 'POST', headers: h, body: JSON.stringify(args || {}), signal: ctl.signal });
  } catch (e) { throw new Error('Tidak tersambung ke internet. Periksa koneksi lalu coba lagi.'); }
  finally { clearTimeout(tm); }
  if (!r.ok) {
    const t = await r.text().catch(() => '');
    throw new Error(r.status === 404 || /PGRST202/.test(t) ? 'Database Kelas Juara belum disiapkan.' : 'Server sedang sibuk (' + r.status + '). Coba lagi sebentar.');
  }
  const j = await r.json();
  if (j && j.sesi && KJ.onSesiHabis) { KJ.onSesiHabis(j.pesan); const e = new Error(j.pesan); e.sesi = true; throw e; }
  return j;
}

/* ---------- teks kaya: pecahan {3/4}, 2{1/4}, pangkat x^2, akar √{16}, hanzi [汉字|hàn zì], aksara Jawa ---------- */
const ESC_CH = '{}^_[]|\\√';
function cocokKurung(s, i) {
  let d = 0;
  for (let k = i; k < s.length; k++) {
    const c = s[k];
    if (c === '\\') { k++; continue; }
    if (c === '\n') return -1;
    if (c === '{') d++; else if (c === '}') { d--; if (d === 0) return k; }
  }
  return -1;
}
function garisAtas(s) {
  let d = 0;
  for (let k = 0; k < s.length; k++) {
    const c = s[k];
    if (c === '\\') { k++; continue; }
    if (c === '{') d++; else if (c === '}') d--; else if (c === '/' && d === 0) return k;
  }
  return -1;
}
function urai(text) {
  const s = String(text == null ? '' : text), out = []; let buf = '', i = 0, e, m;
  const flush = () => { if (buf) { out.push({ t: 'text', s: buf }); buf = ''; } };
  while (i < s.length) {
    const c = s[i];
    if (c === '\\' && i + 1 < s.length && ESC_CH.includes(s[i + 1])) { buf += s[i + 1]; i += 2; continue; }
    if (c === '{') {
      e = cocokKurung(s, i);
      if (e > 0) {
        const inner = s.slice(i + 1, e), sl = garisAtas(inner);
        if (sl > 0 && inner.slice(0, sl).trim() && inner.slice(sl + 1).trim()) {
          flush(); out.push({ t: 'frac', n: urai(inner.slice(0, sl).trim()), d: urai(inner.slice(sl + 1).trim()) }); i = e + 1; continue;
        }
      }
    } else if (c === '√' && s[i + 1] === '{') {
      e = cocokKurung(s, i + 1);
      if (e > 0) { flush(); out.push({ t: 'rad', c: urai(s.slice(i + 2, e)) }); i = e + 1; continue; }
    } else if (c === '^') {
      if (s[i + 1] === '{') { e = cocokKurung(s, i + 1); if (e > 0) { flush(); out.push({ t: 'sup', c: urai(s.slice(i + 2, e)) }); i = e + 1; continue; } }
      else { m = /^[+\-\u2212]?(?:\d+|[A-Za-z])/.exec(s.slice(i + 1)); if (m) { flush(); out.push({ t: 'sup', c: [{ t: 'text', s: m[0].replace('-', '\u2212') }] }); i += 1 + m[0].length; continue; } }
    } else if (c === '_' && s[i - 1] !== '_' && s[i + 1] !== '_') {
      if (s[i + 1] === '{') { e = cocokKurung(s, i + 1); if (e > 0) { flush(); out.push({ t: 'sub', c: urai(s.slice(i + 2, e)) }); i = e + 1; continue; } }
      else { m = /^\d+/.exec(s.slice(i + 1)); if (m) { flush(); out.push({ t: 'sub', c: [{ t: 'text', s: m[0] }] }); i += 1 + m[0].length; continue; } }
    } else if (c === '[') {
      m = /^\[([^\[\]|\n]+)\|([^\[\]|\n]+)\]/.exec(s.slice(i));
      if (m) { flush(); out.push({ t: 'ruby', base: m[1], rt: m[2].trim() }); i += m[0].length; continue; }
    }
    buf += c; i++;
  }
  flush();
  return out;
}
const SEG = /([\u2E80-\u2FDF\u3000-\u30FF\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]+)|([\uA980-\uA9DF]+(?:[ \u00A0]+[\uA980-\uA9DF]+)*)/g;
function bungkusAksara(s) {
  let o = '', last = 0, m; SEG.lastIndex = 0;
  while ((m = SEG.exec(s))) {
    o += esc(s.slice(last, m.index));
    o += m[1] ? '<span class="zh" lang="zh-CN">' + esc(m[0]) + '</span>' : '<span class="jv" lang="jv">' + esc(m[0]) + '</span>';
    last = m.index + m[0].length;
  }
  return o + esc(s.slice(last));
}
function pasangRuby(n) {
  const syl = n.rt.split(/\s+/).filter(Boolean), ch = Array.from(n.base.replace(/\s+/g, ''));
  if (ch.length > 1 && syl.length === ch.length) return ch.map((c, i) => [c, syl[i]]);
  return [[n.base, n.rt]];
}
function nodesHTML(nodes) {
  return nodes.map(n => {
    switch (n.t) {
      case 'text': return bungkusAksara(n.s).replace(/\n/g, '<br>');
      case 'sup': return '<sup>' + nodesHTML(n.c) + '</sup>';
      case 'sub': return '<sub>' + nodesHTML(n.c) + '</sub>';
      case 'frac': return '<span class="fr" role="math" aria-label="' + esc(polosNodes(n.n) + ' per ' + polosNodes(n.d)) + '"><span class="fn">' + nodesHTML(n.n) + '</span><span class="fd">' + nodesHTML(n.d) + '</span></span>';
      case 'rad': return '<span class="rad"><span class="rs">√</span><span class="ri">' + nodesHTML(n.c) + '</span></span>';
      case 'ruby': return '<ruby class="zh" lang="zh-CN">' + pasangRuby(n).map(p => esc(p[0]) + '<rt>' + esc(p[1]) + '</rt>').join('') + '</ruby>';
    }
    return '';
  }).join('');
}
function polosNodes(nodes) {
  return nodes.map(n => n.t === 'text' ? n.s : n.t === 'frac' ? polosNodes(n.n) + '/' + polosNodes(n.d) : n.t === 'rad' ? 'akar ' + polosNodes(n.c) : n.t === 'ruby' ? n.base : polosNodes(n.c)).join('');
}
const kaya = t => nodesHTML(urai(t));
const polos = t => polosNodes(urai(t));

/* ---------- materi: format sederhana ala Markdown ---------- */
function mdBaris(t) { // **tebal**, ==sorot==, lalu teks kaya
  return String(t).split(/(\*\*[^*]+\*\*|==[^=]+==)/g).map(p => {
    if (/^\*\*[^*]+\*\*$/.test(p)) return '<b>' + kaya(p.slice(2, -2)) + '</b>';
    if (/^==[^=]+==$/.test(p)) return '<mark>' + kaya(p.slice(2, -2)) + '</mark>';
    return kaya(p);
  }).join('');
}
function md(teks) {
  const L = String(teks || '').replace(/\r/g, '').split('\n'); let h = '', i = 0;
  while (i < L.length) {
    const b = L[i];
    if (!b.trim()) { i++; continue; }
    let m;
    if ((m = /^(#{1,3})\s+(.*)$/.exec(b))) { const lv = m[1].length + 1; h += `<h${lv}>${mdBaris(m[2])}</h${lv}>`; i++; continue; }
    if (/^\s*[-*•]\s+/.test(b)) { h += '<ul>'; while (i < L.length && /^\s*[-*•]\s+/.test(L[i])) { h += '<li>' + mdBaris(L[i].replace(/^\s*[-*•]\s+/, '')) + '</li>'; i++; } h += '</ul>'; continue; }
    if (/^\s*\d+[.)]\s+/.test(b)) { h += '<ol>'; while (i < L.length && /^\s*\d+[.)]\s+/.test(L[i])) { h += '<li>' + mdBaris(L[i].replace(/^\s*\d+[.)]\s+/, '')) + '</li>'; i++; } h += '</ol>'; continue; }
    if (/^>\s?/.test(b)) { let q = []; while (i < L.length && /^>\s?/.test(L[i])) { q.push(L[i].replace(/^>\s?/, '')); i++; } h += '<div class="ingat">' + q.map(mdBaris).join('<br>') + '</div>'; continue; }
    if (/^\|/.test(b)) {
      const rows = []; while (i < L.length && /^\|/.test(L[i])) { rows.push(L[i]); i++; }
      const sel = r => r.replace(/^\||\|\s*$/g, '').split(/\|(?![^\[]*\])/).map(x => x.trim());   // | di dalam [汉字|pinyin] bukan pemisah kolom
      const isi = rows.filter(r => !/^\|[\s:|-]+\|?\s*$/.test(r));
      h += '<div class="tabel-geser"><table class="tabel-materi">' + isi.map((r, k) => '<tr>' + sel(r).map(c => k === 0 ? `<th>${mdBaris(c)}</th>` : `<td>${mdBaris(c)}</td>`).join('') + '</tr>').join('') + '</table></div>';
      continue;
    }
    let p = []; while (i < L.length && L[i].trim() && !/^(#{1,3}\s|\s*[-*•]\s|\s*\d+[.)]\s|>|\|)/.test(L[i])) { p.push(L[i]); i++; }
    h += '<p>' + p.map(mdBaris).join('<br>') + '</p>';
  }
  return h;
}

/* ---------- materi bawaan (12 mapel, kelas 1–6, 363 topik); dipakai bila guru belum menulis sendiri ---------- */
let _materiBawaan = null;
async function materiBawaan(kelas, mapel, materi) {
  if (!_materiBawaan) { try { const r = await fetch('data/materi.json', { cache: 'no-cache' }); _materiBawaan = r.ok ? await r.json() : {}; } catch (e) { _materiBawaan = {}; } }
  return _materiBawaan[kelas + '|' + mapel + '|' + materi] || '';
}

/* ---------- waktu ---------- */
function tglPendek(d) { try { return new Date(d).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' }); } catch (e) { return ''; } }
function tglJam(d) { try { return new Date(d).toLocaleString('id-ID', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }); } catch (e) { return ''; } }
function relatif(d) {
  const ms = new Date(d) - new Date(), m = Math.round(ms / 60000), j = Math.round(ms / 3600000), h = Math.round(ms / 86400000);
  if (ms < 0) { const a = -m; return a < 60 ? a + ' menit lalu' : a < 1440 ? Math.round(a / 60) + ' jam lalu' : Math.round(a / 1440) + ' hari lalu'; }
  return m < 60 ? m + ' menit lagi' : j < 24 ? j + ' jam lagi' : h + ' hari lagi';
}
function sejak(d) { if (!d) return 'belum pernah'; const m = Math.round((new Date() - new Date(d)) / 60000); return m < 2 ? 'baru saja' : m < 60 ? m + ' menit lalu' : m < 1440 ? Math.round(m / 60) + ' jam lalu' : Math.round(m / 1440) + ' hari lalu'; }

/* ---------- level dari XP: naik ke level L+1 butuh 100·L XP ---------- */
function level(xp) {
  const L = Math.max(1, Math.floor((1 + Math.sqrt(1 + 4 * (xp || 0) / 50)) / 2));
  const awal = 50 * L * (L - 1), akhir = 50 * L * (L + 1);
  const gelar = L >= 20 ? 'Legenda' : L >= 16 ? 'Bintang Sekolah' : L >= 12 ? 'Juara Muda' : L >= 8 ? 'Cendekia Cilik' : L >= 5 ? 'Pelajar Tekun' : L >= 3 ? 'Penjelajah' : 'Pemula';
  return { L, awal, akhir, persen: Math.min(100, Math.round(100 * ((xp || 0) - awal) / (akhir - awal))), gelar };
}

/* ---------- mata pelajaran ---------- */
const MAPEL = {
  'Matematika': ['🔢', '#2563eb'], 'Bahasa Indonesia': ['📖', '#dc2626'], 'Bahasa Inggris': ['🔤', '#7c3aed'],
  'Bahasa Mandarin': ['中', '#b91c1c'], 'IPAS': ['🌏', '#0d9488'], 'IPA': ['🔬', '#059669'], 'IPS': ['🗺️', '#b45309'],
  'Pendidikan Pancasila': ['🦅', '#9f1239'], 'Pendidikan Agama Islam': ['🕌', '#15803d'], 'PJOK': ['⚽', '#ea580c'],
  'Seni dan Budaya': ['🎨', '#db2777'], 'Muatan Lokal / Bahasa Daerah': ['ꦗ', '#92400e']
};
const ikonMapel = m => (MAPEL[m] || ['📘'])[0];
const warnaMapel = m => (MAPEL[m] || [0, '#475569'])[1];
const MEDALI = { emas: ['🥇', 'Emas'], perak: ['🥈', 'Perak'], perunggu: ['🥉', 'Perunggu'], mulai: ['🌱', 'Mulai'], '': ['○', 'Belum'] };

/* ---------- notifikasi & jendela ---------- */
function toast(pesan, jenis) {
  let w = $('#toast-wadah'); if (!w) { w = document.createElement('div'); w.id = 'toast-wadah'; w.setAttribute('role', 'status'); w.setAttribute('aria-live', 'polite'); document.body.appendChild(w); }
  const t = document.createElement('div'); t.className = 'toast ' + (jenis || ''); t.textContent = pesan; w.appendChild(t);
  setTimeout(() => { t.classList.add('pergi'); setTimeout(() => t.remove(), 400); }, 3200);
}
function jendela(judul, isiHTML, opsi = {}) {
  const lama = document.activeElement;
  const m = document.createElement('div'); m.className = 'jendela-latar';
  m.innerHTML = `<div class="jendela ${opsi.lebar ? 'lebar' : ''}" role="dialog" aria-modal="true" aria-label="${esc(judul)}">
    <div class="jendela-kepala"><h2>${esc(judul)}</h2><button class="tutup" aria-label="Tutup">✕</button></div>
    <div class="jendela-isi">${isiHTML}</div></div>`;
  document.body.appendChild(m);
  const tutup = () => { m.remove(); document.removeEventListener('keydown', esct); if (lama && lama.focus) lama.focus(); opsi.saatTutup && opsi.saatTutup(); };
  const esct = e => { if (e.key === 'Escape') tutup(); };
  document.addEventListener('keydown', esct);
  $('.tutup', m).onclick = tutup;
  m.addEventListener('mousedown', e => { if (e.target === m && !opsi.tetap) tutup(); });
  setTimeout(() => { const f = $('input,select,textarea,button:not(.tutup)', m) || $('.tutup', m); f && f.focus(); }, 30);
  return { el: m, isi: $('.jendela-isi', m), tutup };
}
function tanya(judul, pesan, tombol = 'Ya', bahaya) {
  return new Promise(res => {
    const j = jendela(judul, `<p>${pesan}</p><div class="baris-tombol"><button class="tombol abu" data-x="0">Batal</button><button class="tombol ${bahaya ? 'merah' : 'biru'}" data-x="1">${esc(tombol)}</button></div>`, { saatTutup: () => res(false) });
    $$('[data-x]', j.el).forEach(b => b.onclick = () => { const v = b.dataset.x === '1'; j.el.remove(); res(v); });
  });
}

/* ---------- suara (Web Audio, tanpa berkas) ---------- */
const Suara = {
  ctx: null, hidup: bacaLokal('suara', true),
  nada(f, mulai, lama, tipe = 'sine', vol = 0.18) {
    if (!this.hidup) return;
    try {
      this.ctx = this.ctx || new (window.AudioContext || window.webkitAudioContext)();
      const c = this.ctx, o = c.createOscillator(), g = c.createGain(), t = c.currentTime + mulai;
      o.type = tipe; o.frequency.value = f; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, t + lama); o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + lama + 0.05);
    } catch (e) { }
  },
  benar() { this.nada(660, 0, 0.15); this.nada(880, 0.1, 0.25); },
  salah() { this.nada(300, 0, 0.18, 'triangle', 0.12); this.nada(240, 0.12, 0.25, 'triangle', 0.1); },
  koin() { this.nada(1320, 0, 0.08, 'square', 0.06); this.nada(1760, 0.07, 0.15, 'square', 0.06); },
  hore() { [523, 659, 784, 1047].forEach((f, i) => this.nada(f, i * 0.11, 0.3)); },
  klik() { this.nada(500, 0, 0.05, 'sine', 0.05); }
};

/* ---------- membacakan soal (Text-to-Speech) ---------- */
const Bacakan = {
  ada: 'speechSynthesis' in window,
  bicara(teks, mapel) {
    if (!this.ada) return;
    try {
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(String(teks).replace(/\.{3,}|…/g, ' titik-titik ').replace(/_{2,}/g, ' titik-titik '));
      u.lang = mapel === 'Bahasa Inggris' ? 'en-US' : 'id-ID'; u.rate = 0.92;
      const v = speechSynthesis.getVoices().find(x => x.lang && x.lang.replace('_', '-').toLowerCase().startsWith(u.lang.toLowerCase()));
      if (v) u.voice = v;
      speechSynthesis.speak(u);
    } catch (e) { }
  },
  diam() { try { this.ada && speechSynthesis.cancel(); } catch (e) { } }
};

/* ---------- konfeti (dimatikan bila pengguna memilih gerak dikurangi) ---------- */
function konfeti() {
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const w = document.createElement('div'); w.className = 'konfeti'; w.setAttribute('aria-hidden', 'true');
  const warna = ['#2563eb', '#fbbf24', '#ef4444', '#16a34a', '#a855f7'];
  for (let i = 0; i < 60; i++) {
    const p = document.createElement('i');
    p.style.left = Math.random() * 100 + '%'; p.style.background = warna[i % 5];
    p.style.animationDelay = Math.random() * 0.6 + 's'; p.style.animationDuration = 1.8 + Math.random() * 1.4 + 's';
    p.style.transform = 'rotate(' + Math.random() * 360 + 'deg)';
    w.appendChild(p);
  }
  document.body.appendChild(w); setTimeout(() => w.remove(), 3600);
}

/* ---------- avatar Komo si komodo (SVG, gambar sendiri) ---------- */
const WARNA_KOMO = {
  'w-hijau': ['#4caf50', '#2e7d32', '#dcedc8'], 'w-biru': ['#42a5f5', '#1565c0', '#d6ecff'], 'w-ungu': ['#ab47bc', '#6a1b9a', '#f1dcf5'],
  'w-oranye': ['#ffa726', '#d84315', '#ffe9c7'], 'w-merah': ['#ef5350', '#b71c1c', '#ffdede'], 'w-pink': ['#f48fb1', '#ad1457', '#fde7ef'],
  'w-emas': ['#fbc02d', '#a66d00', '#fff6c4']
};
function latarKomo(id) {
  switch (id) {
    case 'l-kelas': return '<rect width="120" height="120" fill="#fff8e1"/><rect x="14" y="12" width="92" height="44" rx="3" fill="#2e5e3a" stroke="#8d6e63" stroke-width="4"/><text x="24" y="40" font-size="13" fill="#fff" font-family="sans-serif">1+2=3</text><rect y="100" width="120" height="20" fill="#bcaaa4"/>';
    case 'l-taman': return '<rect width="120" height="120" fill="#c8f0ff"/><circle cx="98" cy="20" r="10" fill="#ffd54f"/><rect y="88" width="120" height="32" fill="#8bc34a"/>' + [12, 30, 92, 108].map((x, i) => `<circle cx="${x}" cy="${96 + (i % 2) * 6}" r="4" fill="${['#e91e63', '#ffeb3b', '#ff5722', '#9c27b0'][i]}"/>`).join('');
    case 'l-pantai': return '<rect width="120" height="120" fill="#b3e5fc"/><circle cx="20" cy="20" r="9" fill="#ffee58"/><rect y="74" width="120" height="22" fill="#29b6f6"/><path d="M0 80 q10 -5 20 0 t20 0 t20 0 t20 0 t20 0 t20 0" stroke="#e1f5fe" stroke-width="2" fill="none"/><rect y="96" width="120" height="24" fill="#ffe0a3"/>';
    case 'l-gunung': return '<rect width="120" height="120" fill="#dff3ff"/><path d="M-5 100 L35 40 L60 75 L85 30 L130 100 Z" fill="#78909c"/><path d="M85 30 L94 44 L78 44 Z M35 40 L42 51 L28 51 Z" fill="#fff"/><rect y="96" width="120" height="24" fill="#66bb6a"/>';
    case 'l-angkasa': return '<rect width="120" height="120" fill="#1a1f4b"/>' + [[12, 14], [100, 18], [30, 40], [88, 52], [16, 80], [108, 90], [60, 10]].map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="1.6" fill="#fff"/>`).join('') + '<circle cx="98" cy="30" r="10" fill="#ff8a65"/><ellipse cx="98" cy="30" rx="16" ry="4" fill="none" stroke="#ffccbc" stroke-width="2"/>';
    default: return '<rect width="120" height="120" fill="#e7f0ff"/>';
  }
}
function topiKomo(id) {
  switch (id) {
    case 't-pet': return '<path d="M34 34 Q60 6 86 34 Z" fill="#e53935"/><path d="M60 34 Q88 30 98 38 Q80 40 60 37 Z" fill="#b71c1c"/><circle cx="60" cy="15" r="3" fill="#b71c1c"/>';
    case 't-caping': return '<path d="M22 36 L60 8 L98 36 Q60 42 22 36 Z" fill="#e0b867" stroke="#a1782f" stroke-width="1.5"/><path d="M41 22 L79 22 M32 30 L88 30" stroke="#a1782f" stroke-width="1.2"/>';
    case 't-peci': return '<path d="M40 31 L42 18 Q60 13 78 18 L80 31 Q60 35 40 31 Z" fill="#212121"/><path d="M42 19 Q60 15 78 19" stroke="#555" stroke-width="1.2" fill="none"/>';
    case 't-blangkon': return '<path d="M34 34 Q36 14 60 13 Q84 14 86 34 Q60 30 34 34 Z" fill="#6d4c41"/><path d="M40 22 h40 M37 28 h46" stroke="#d7a86e" stroke-width="2" stroke-dasharray="3 3"/><circle cx="86" cy="30" r="6" fill="#5d4037"/>';
    case 't-toga': return '<path d="M30 20 L60 8 L90 20 L60 32 Z" fill="#212121"/><path d="M44 26 L44 34 Q60 40 76 34 L76 26" fill="#333"/><path d="M88 20 L90 36" stroke="#fbc02d" stroke-width="2"/><circle cx="90" cy="38" r="3" fill="#fbc02d"/>';
    case 't-mahkota': return '<path d="M38 32 L36 12 L48 22 L60 8 L72 22 L84 12 L82 32 Z" fill="#fbc02d" stroke="#e09d00" stroke-width="1.5"/><circle cx="60" cy="24" r="3" fill="#e53935"/><circle cx="46" cy="27" r="2.2" fill="#1e88e5"/><circle cx="74" cy="27" r="2.2" fill="#43a047"/>';
    default: return '';
  }
}
function aksesoriKomo(id, gelap) {
  switch (id) {
    case 'a-kacamata': return `<circle cx="48" cy="46" r="10" fill="none" stroke="#333" stroke-width="2.4"/><circle cx="72" cy="46" r="10" fill="none" stroke="#333" stroke-width="2.4"/><path d="M58 46 h4" stroke="#333" stroke-width="2.4"/>`;
    case 'a-dasi': return '<path d="M60 74 L48 68 L48 80 Z M60 74 L72 68 L72 80 Z" fill="#e53935"/><circle cx="60" cy="74" r="3.5" fill="#b71c1c"/>';
    case 'a-syal': return '<path d="M36 70 Q60 82 84 70 L86 78 Q60 90 34 78 Z" fill="#c62828"/><path d="M76 76 L80 98 L70 96 Z" fill="#c62828"/>' + [42, 52, 62, 72].map(x => `<circle cx="${x}" cy="${76 + (x === 52 || x === 62 ? 3 : 0)}" r="1.8" fill="#ffd54f"/>`).join('');
    case 'a-buku': return '<g transform="rotate(-12 92 92)"><rect x="80" y="80" width="22" height="26" rx="2" fill="#1e88e5"/><rect x="83" y="84" width="16" height="3" fill="#bbdefb"/><path d="M84 92 h14 M84 96 h10" stroke="#bbdefb" stroke-width="1.5"/></g>';
    case 'a-ransel': return '<path d="M44 72 Q46 96 40 104 M76 72 Q74 96 80 104" stroke="#ff7043" stroke-width="4" fill="none"/><rect x="18" y="74" width="16" height="26" rx="5" fill="#ff7043"/><rect x="21" y="86" width="10" height="7" rx="2" fill="#ffab91"/>';
    case 'a-medali': return '<path d="M52 70 L60 86 L68 70" stroke="#1e88e5" stroke-width="4" fill="none"/><circle cx="60" cy="90" r="7" fill="#fbc02d" stroke="#e09d00" stroke-width="1.5"/><text x="60" y="93.5" font-size="8" text-anchor="middle" fill="#a66d00" font-family="sans-serif" font-weight="bold">1</text>';
    default: return '';
  }
}
function komo(av, ukuran = 96, opsi = {}) {
  av = av || {};
  const [u, g, p] = WARNA_KOMO[av.warna] || WARNA_KOMO['w-hijau'];
  const helm = av.topi === 't-astronot';
  return `<svg class="komo" viewBox="0 0 120 120" width="${ukuran}" height="${ukuran}" role="img" aria-label="${esc(opsi.label || 'Avatar Komo')}">
  <defs><clipPath id="kp${ukuran}"><circle cx="60" cy="60" r="60"/></clipPath></defs>
  <g clip-path="url(#kp${ukuran})">${latarKomo(av.latar)}</g>
  ${av.aksesori === 'a-ransel' ? aksesoriKomo('a-ransel') : ''}
  <path d="M80 96 Q108 100 106 80 Q105 70 96 72" stroke="${u}" stroke-width="9" fill="none" stroke-linecap="round"/>
  <ellipse cx="60" cy="90" rx="27" ry="22" fill="${u}"/><ellipse cx="60" cy="94" rx="16" ry="14" fill="${p}"/>
  <ellipse cx="44" cy="110" rx="10" ry="5" fill="${g}"/><ellipse cx="76" cy="110" rx="10" ry="5" fill="${g}"/>
  <ellipse cx="35" cy="88" rx="6" ry="9" fill="${u}" transform="rotate(25 35 88)"/><ellipse cx="85" cy="88" rx="6" ry="9" fill="${u}" transform="rotate(-25 85 88)"/>
  <circle cx="70" cy="84" r="2.2" fill="${g}" opacity=".35"/><circle cx="50" cy="100" r="2" fill="${g}" opacity=".35"/>
  <ellipse cx="60" cy="52" rx="31" ry="26" fill="${u}"/>
  <circle cx="51" cy="31" r="2.6" fill="${g}" opacity=".35"/><circle cx="63" cy="29" r="2.2" fill="${g}" opacity=".35"/><circle cx="71" cy="34" r="2" fill="${g}" opacity=".35"/>
  <ellipse cx="60" cy="63" rx="21" ry="11" fill="${p}"/>
  <circle cx="54" cy="59" r="1.6" fill="${g}"/><circle cx="66" cy="59" r="1.6" fill="${g}"/>
  <circle cx="48" cy="46" r="8.5" fill="#fff"/><circle cx="72" cy="46" r="8.5" fill="#fff"/>
  <circle cx="49.5" cy="47" r="4.6" fill="#1f2937"/><circle cx="73.5" cy="47" r="4.6" fill="#1f2937"/>
  <circle cx="51" cy="45.3" r="1.6" fill="#fff"/><circle cx="75" cy="45.3" r="1.6" fill="#fff"/>
  <path d="M51 66 Q60 73 69 66" stroke="${g}" stroke-width="2.4" fill="none" stroke-linecap="round"/>
  <circle cx="38" cy="58" r="4" fill="#ff8a80" opacity=".45"/><circle cx="82" cy="58" r="4" fill="#ff8a80" opacity=".45"/>
  ${av.aksesori && av.aksesori !== 'a-ransel' ? aksesoriKomo(av.aksesori, g) : ''}
  ${helm ? '<circle cx="60" cy="52" r="36" fill="rgba(200,230,255,.28)" stroke="#cfd8dc" stroke-width="5"/><path d="M38 34 Q46 24 58 22" stroke="#fff" stroke-width="3" fill="none" opacity=".8"/>' : topiKomo(av.topi)}
  </svg>`;
}
