/* Kelas Juara — inti bersama: sambungan database, tampilan teks soal, suara, avatar Komo. */
'use strict';
const VERSI = '1.3.0';
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const angka = n => Number(n || 0).toLocaleString('id-ID');
const tunda = ms => new Promise(r => setTimeout(r, ms));

/* ---------- penyimpanan lokal (aman bila diblokir) ---------- */
function bacaLokal(k, awal) { try { const v = localStorage.getItem('kj:' + k); return v == null ? awal : JSON.parse(v); } catch (e) { return awal; } }
function tulisLokal(k, v) { try { if (v == null) localStorage.removeItem('kj:' + k); else localStorage.setItem('kj:' + k, JSON.stringify(v)); } catch (e) { } }
/* data sesi (token, draf PR) hanya di tab ini: hilang saat tab/peramban ditutup, aman di komputer bersama */
function bacaSesi(k, awal) { try { const v = sessionStorage.getItem('kj:' + k); return v == null ? awal : JSON.parse(v); } catch (e) { return awal; } }
function tulisSesi(k, v) { try { if (v == null) sessionStorage.removeItem('kj:' + k); else sessionStorage.setItem('kj:' + k, JSON.stringify(v)); } catch (e) { } }
function bersihSesi() { try { Object.keys(sessionStorage).filter(k => k.startsWith('kj:')).forEach(k => sessionStorage.removeItem(k)); } catch (e) { } }

/* ---------- Supabase RPC ---------- */
const KJ = { onSesiHabis: null };
async function rpc(fn, args, opsi = {}) {
  const c = window.KJ_CONFIG || {};
  if (!c.url || !c.key) throw new Error('Database belum diatur (config.js).');
  const h = { apikey: c.key, 'Content-Type': 'application/json' };
  if (/^eyJ/.test(c.key)) h.Authorization = 'Bearer ' + c.key;
  const ctl = new AbortController();
  const tm = setTimeout(() => ctl.abort(), 25000);
  let r;
  try {
    r = await fetch(c.url.replace(/\/$/, '') + '/rest/v1/rpc/' + fn, { method: 'POST', headers: h, body: JSON.stringify(args || {}), signal: ctl.signal, keepalive: !!opsi.keepalive, credentials: 'omit', referrerPolicy: 'no-referrer' });
  } catch (e) { throw new Error('Tidak tersambung ke internet. Periksa koneksi lalu coba lagi.'); }
  finally { clearTimeout(tm); }
  if (!r.ok) {
    const t = await r.text().catch(() => '');
    throw new Error(r.status === 404 || /PGRST202/.test(t) ? 'Database Kelas Juara belum disiapkan.' : 'Server sedang sibuk (' + r.status + '). Coba lagi sebentar.');
  }
  const j = await r.json();
  if (j && j.ok === false && j.sesi === true && KJ.onSesiHabis) { KJ.onSesiHabis(j.pesan); const e = new Error(j.pesan); e.sesi = true; throw e; }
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
  'Pendidikan Pancasila': ['🦅', '#9f1239'], 'Pendidikan Agama Islam': ['🕌', '#15803d'], 'Pendidikan Agama Kristen': ['✝️', '#1d4ed8'],
  'Pendidikan Agama Katolik': ['⛪', '#6d28d9'], 'Pendidikan Agama Hindu': ['🕉️', '#c2410c'], 'Pendidikan Agama Buddha': ['☸️', '#a16207'],
  'Pendidikan Agama Konghucu': ['🔔', '#b91c1c'], 'PJOK': ['⚽', '#ea580c'],
  'Seni dan Budaya': ['🎨', '#db2777'], 'Muatan Lokal / Bahasa Daerah': ['ꦗ', '#92400e']
};
const ikonMapel = m => (MAPEL[m] || ['📘'])[0];
const warnaMapel = m => (MAPEL[m] || [0, '#475569'])[1];
const AGAMA = ['Islam', 'Kristen', 'Katolik', 'Hindu', 'Buddha', 'Khonghucu'];
const MAPEL_AGAMA = { Islam: 'Pendidikan Agama Islam', Kristen: 'Pendidikan Agama Kristen', Katolik: 'Pendidikan Agama Katolik', Hindu: 'Pendidikan Agama Hindu', Buddha: 'Pendidikan Agama Buddha', Khonghucu: 'Pendidikan Agama Konghucu' };
function agamaNorm(s) {
  const k = String(s || '').toLowerCase().replace(/[^a-z]/g, '');
  return { islam: 'Islam', kristen: 'Kristen', protestan: 'Kristen', kristenprotestan: 'Kristen', nasrani: 'Kristen', katolik: 'Katolik', katholik: 'Katolik', kristenkatolik: 'Katolik',
    hindu: 'Hindu', buddha: 'Buddha', budha: 'Buddha', budhis: 'Buddha', khonghucu: 'Khonghucu', konghucu: 'Khonghucu', konghuchu: 'Khonghucu', khonghuchu: 'Khonghucu' }[k] || null;
}
const agamaMapel = m => (Object.entries(MAPEL_AGAMA).find(([, v]) => v === m) || [null])[0];
function durasi(detik) { const m = Math.floor((detik || 0) / 60); if (m < 1) return detik > 0 ? '< 1 menit' : '0 menit'; const j = Math.floor(m / 60); return j ? `${j} jam ${m % 60} menit` : `${m} menit`; }
/* PIN mudah ditebak: sama dengan aturan di database */
function pinLemah(p) {
  return /^(\d)\1+$/.test(p) || '0123456789012345'.includes(p) || '9876543210987654'.includes(p) || /^(\d\d)\1+$/.test(p) || /^(\d\d\d)\1$/.test(p)
    || /^(\d)\1(\d)\2((\d)\4)?$/.test(p) || (p.length === 4 && /^(19[5-9]\d|20[0-3]\d)$/.test(p)) || ['2580', '0852', '1004', '6969', '1313', '1379', '0007'].includes(p);
}
function pinAcak(n = 4) { const a = new Uint32Array(1); let p; do { crypto.getRandomValues(a); p = String(a[0] % 10 ** n).padStart(n, '0'); } while (pinLemah(p)); return p; }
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

function mintaSandi(judul, pesanHTML, tombol = 'Lanjutkan') {
  return new Promise(res => {
    const j = jendela(judul, `${pesanHTML ? `<p>${pesanHTML}</p>` : ''}<form id="f-konf" autocomplete="off"><label for="konf-s">Untuk keamanan, ketik kata sandi Anda</label>
      <input id="konf-s" type="password" required autocomplete="current-password"><div class="baris-tombol"><button type="button" class="tombol abu" id="konf-batal">Batal</button><button class="tombol merah">${esc(tombol)}</button></div></form>`, { saatTutup: () => res(null) });
    $('#konf-batal', j.el).onclick = () => j.tutup();
    $('#f-konf', j.el).onsubmit = e => { e.preventDefault(); const v = $('#konf-s', j.el).value; j.el.remove(); res(v); };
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

/* ---------- membacakan teks dengan suara sesuai bahasanya (Text-to-Speech) ----------
   Mapel bahasa memakai suara bahasanya: Inggris → en-US, Mandarin → zh-CN (hanzi), Jawa → jv-ID bila ada.
   Bagian berbahasa Indonesia tetap dibaca suara Indonesia; aksara Jawa tidak dibaca (transliterasinya dibaca). */
const BAHASA_MAPEL = { 'Bahasa Inggris': 'en', 'Bahasa Mandarin': 'zh', 'Muatan Lokal / Bahasa Daerah': 'jv' };
const LOKAL_SUARA = { id: 'id-ID', en: 'en-US', zh: 'zh-CN', jv: 'jv-ID', ar: 'ar-SA' };
const NAMA_BAHASA = { id: 'Indonesia', en: 'Inggris', zh: 'Mandarin', jv: 'Jawa', ar: 'Arab' };
const Bacakan = {
  ada: 'speechSynthesis' in window, _kata: null, _suara: null, _diberi: {}, _gen: 0,
  async kamus() {
    if (!this._kata) {
      try { const j = await (await fetch('data/kata.json')).json(); this._kata = { en: new Set(j.en), id: new Set(j.id), jv: new Set(j.jv) }; }
      catch (e) { this._kata = { en: new Set(), id: new Set(), jv: new Set() }; }
    }
    return this._kata;
  },
  async daftarSuara() {
    let v = speechSynthesis.getVoices();
    if (!v.length) v = await new Promise(res => { let t; const h = () => { clearTimeout(t); res(speechSynthesis.getVoices()); }; speechSynthesis.addEventListener('voiceschanged', h, { once: true }); t = setTimeout(h, 1500); });
    return (this._suara = v);
  },
  pilihSuara(kode) {
    const target = LOKAL_SUARA[kode].toLowerCase(); let best = null, nilai = -99;
    for (const v of this._suara || []) {
      const l = (v.lang || '').replace('_', '-').toLowerCase().replace(/^in-/, 'id-');
      if (l.split('-')[0] !== kode) continue;
      let n = l === target ? 10 : 5;
      if (kode === 'zh' && /hk|yue|mo|cantonese/.test(l + v.name.toLowerCase())) n -= 12;   // hindari Kanton
      if (kode === 'zh' && /tw/.test(l)) n -= 2;
      if (/natural|online|neural/i.test(v.name)) n += 3;
      if (/google/i.test(v.name)) n += 2;
      if (n > nilai) { nilai = n; best = v; }
    }
    return nilai > 0 ? best : null;
  },
  tebak(f, utama, kata) {
    const w = f.toLowerCase().match(/[a-zà-ɏ]+(?:'[a-z]+)?/g) || [];
    if (utama === 'en') {
      let e = 0, i = 0;
      for (const x of w) {
        if (kata.en.has(x)) e++; else if (kata.id.has(x)) i++;
        else if (/^(me|ber|ter|di|pe|se|ke)[a-z]{3,}(kan|an|nya|lah)$/.test(x) || /nya$/.test(x)) i += .7;
        else if (/(th|sh|ph|wh|ck|tion|ght|oo|ee|ea)/.test(x) || x.includes("'")) e += .6;
      }
      return e > i ? 'en' : i > e ? 'id' : (w.length && w.length <= 3 ? 'en' : 'id');
    }
    if (utama === 'jv') { let j = 0, i = 0; for (const x of w) { if (kata.jv.has(x)) j++; else if (kata.id.has(x)) i++; else if (/dh|th|[éèê]/.test(x)) j += .6; } return j > i ? 'jv' : 'id'; }
    return 'id';
  },
  bagi(teks, mapel, kata) {
    const utama = BAHASA_MAPEL[mapel] || 'id';
    const s = String(teks || '').replace(/\[([^\[\]|\n]+)\|[^\[\]\n]+\]/g, '$1').replace(/(\.{3,}|…|_{2,})/g, ' ⁂ ')
      .replace(/(\d)\s*\/\s*(\d)/g, '$1 ⁄ $2').replace(/\p{Extended_Pictographic}/gu, ' ');
    const jenis = ch => /[\u3400-\u9FFF\uF900-\uFAFF\u3002\uFF0C\uFF01\uFF1F\uFF1A\uFF1B\u3001]/.test(ch) ? 'zh'
      : /[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/.test(ch) ? 'ar'
      : /[\uA980-\uA9DF]/.test(ch) ? 'jv' : /[\u0900-\u097F]/.test(ch) ? 'hi' : /[A-Za-zÀ-ɏ]/.test(ch) ? 'lat' : '';
    const runs = [];
    for (const ch of s) {
      const j = jenis(ch), akhir = runs[runs.length - 1];
      if (!j) { if (akhir) akhir.t += ch; else runs.push({ k: '', t: ch }); continue; }
      if (akhir && (akhir.k === j || akhir.k === '')) { akhir.k = j; akhir.t += ch; } else runs.push({ k: j, t: ch });
    }
    const bagian = [];
    const tambah = (lang, t) => { t = t.replace(/\s+/g, ' ').trim(); if (!/[\p{L}\p{N}]/u.test(t)) return; const a = bagian[bagian.length - 1]; if (a && a.lang === lang) a.t += ' ' + t; else bagian.push({ lang, t }); };
    for (const r of runs) {
      if (r.k === 'zh' || r.k === 'ar') { tambah(r.k, r.t); continue; }
      if (r.k === 'jv' || r.k === 'hi') continue;          // aksara Jawa / Dewanagari tidak dibacakan
      if (utama === 'zh') r.t = r.t.replace(/\S*[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]\S*/gi, ' ');   // pinyin dilewati; hanzinya sudah dibaca
      const fr = r.t.split(/([.,!?;:()→—–\n"“”]+|\s\/\s)/);
      for (let i = 0; i < fr.length; i += 2) {
        const f = fr[i], tanda = fr[i + 1] || '';
        if (f && f.trim()) tambah(this.tebak(f, utama, kata), f + (/[.!?\n]/.test(tanda) ? '.' : /[,;:]/.test(tanda) ? ',' : ''));
      }
    }
    return bagian;
  },
  rapikan(t, lang) {
    const en = lang === 'en';
    return t.replace(/⁂/g, en ? ' blank ' : lang === 'zh' ? '，' : ' titik-titik ').replace(/⁄/g, en ? ' over ' : ' per ')
      .replace(/×/g, en ? ' times ' : ' kali ').replace(/÷|:(?=\s*\d)/g, en ? ' divided by ' : ' bagi ').replace(/\s=\s/g, en ? ' equals ' : ' sama dengan ')
      .replace(/(\d)\s*\+\s*(\d)/g, en ? '$1 plus $2' : '$1 tambah $2').replace(/(\d)\s*[−-]\s*(\d)/g, en ? '$1 minus $2' : '$1 kurang $2')
      .replace(/(\d)\s*%/g, en ? '$1 percent' : '$1 persen').replace(/\s+/g, ' ').trim();
  },
  async bicara(teks, mapel) {
    if (!this.ada) return;
    this.diam(); const gen = ++this._gen;
    const utama = BAHASA_MAPEL[mapel] || 'id';
    const [kata] = await Promise.all([utama === 'en' || utama === 'jv' ? this.kamus() : null, this.daftarSuara()]);
    if (gen !== this._gen) return;
    const hilang = new Set(); let n = 0;
    for (const b of this.bagi(teks, mapel, kata || { en: new Set(), id: new Set(), jv: new Set() })) {
      if (b.lang === 'x') continue;
      let lang = b.lang, v = this.pilihSuara(lang);
      if (!v && lang === 'jv') { lang = 'id'; v = this.pilihSuara('id'); }
      if (!v && lang !== 'id') { hilang.add(lang); continue; }        // bahasa asing tidak dibaca dengan suara Indonesia
      for (const potong of this.rapikan(b.t, lang).match(/.{1,170}(\s|$)|\S+/gs) || []) {   // potongan pendek agar tidak terpotong di Chrome
        const u = new SpeechSynthesisUtterance(potong.trim());
        u.lang = v ? v.lang : LOKAL_SUARA[lang]; if (v) u.voice = v;
        u.rate = { en: .9, zh: .8, ar: .85 }[lang] || .95;
        speechSynthesis.speak(u); n++;
      }
    }
    hilang.forEach(l => { if (!this._diberi[l]) { this._diberi[l] = 1; toast(`Suara bahasa ${NAMA_BAHASA[l]} belum ada di perangkat ini, jadi bagian itu dilewati. Coba Chrome atau Edge terbaru.`); } });
    return n;
  },
  berbicara() { try { return this.ada && (speechSynthesis.speaking || speechSynthesis.pending); } catch (e) { return false; } },
  diam() { this._gen++; try { this.ada && speechSynthesis.cancel(); } catch (e) { } }
};
/* materi (format Markdown sederhana) → teks yang enak dibacakan */
function teksBacaan(isi) {
  return String(isi || '').split('\n').map(b => {
    b = b.trim(); if (!b || /^\|[\s:|-]+\|?$/.test(b)) return '';
    if (/^\|/.test(b)) b = b.replace(/^\||\|\s*$/g, '').split(/\|(?![^\[]*\])/).map(x => x.trim()).filter(Boolean).join(', ');
    b = polos(b.replace(/^#{1,3}\s+/, '').replace(/^>\s?/, '').replace(/^\s*[-*•]\s+/, '').replace(/^\s*\d+[.)]\s+/, '').replace(/\*\*|==/g, '')).replace(/→/g, '. ');
    return /[.!?。！？:]$/.test(b) ? b : b + '.';
  }).filter(Boolean).join('\n');
}
function tombolBaca(btn, ambilTeks, mapel) {
  const label = btn.innerHTML;
  btn.onclick = async () => {
    if (Bacakan.berbicara()) { Bacakan.diam(); btn.innerHTML = label; return; }
    btn.innerHTML = '⏹ Berhenti';
    const n = await Bacakan.bicara(ambilTeks(), mapel);
    if (!n) { btn.innerHTML = label; return; }
    const t = setInterval(() => { if (!btn.isConnected || !Bacakan.berbicara()) { clearInterval(t); btn.innerHTML = label; } }, 500);
  };
}

/* ---------- penjaga keaktifan: waktu belajar dan keluar otomatis ---------- */
const Penjaga = {
  aktif: Date.now(), cfg: null, berjalan: false, _t: null, _n: 0, _dipasang: false, _jendela: null,
  pasang() {
    if (this._dipasang) return; this._dipasang = true;
    const t = () => { this.aktif = Date.now(); }; let akhir = 0;
    ['pointerdown', 'keydown', 'wheel', 'touchstart', 'input', 'scroll'].forEach(ev => addEventListener(ev, t, { passive: true, capture: true }));
    addEventListener('pointermove', () => { const n = Date.now(); if (n - akhir > 4000) { akhir = n; t(); } }, { passive: true });
    document.addEventListener('visibilitychange', () => { if (!this.cfg) return; if (document.hidden) this.jeda(); else { t(); this.periksa(true); } });
    addEventListener('pagehide', () => this.jeda(true));
  },
  diam() {   // ms tanpa aktivitas; menonton video / mendengarkan bacaan dihitung aktif
    const a = document.activeElement;
    if ((a && a.tagName === 'IFRAME') || Bacakan.berbicara()) this.aktif = Date.now();
    return Date.now() - this.aktif;
  },
  mulai(cfg) {   // cfg: { menit, detak?: async fn, jeda?: fn(keepalive), keluar: fn }
    this.henti(); this.pasang(); this.cfg = cfg; this.aktif = Date.now(); this._n = 0;
    this._t = setInterval(() => this.periksa(false), 15000);
    if (cfg.detak) this.periksa(true);
  },
  async periksa(segera) {
    const c = this.cfg; if (!c) return;
    const d = this.diam(), batas = c.menit * 60000;
    if (d >= batas) { this.tutupPeringatan(); const k = c.keluar; this.henti(); k(); return; }
    if (d >= batas - 60000) this.peringatan(Math.ceil((batas - d) / 1000)); else this.tutupPeringatan();
    if (!c.detak || (!segera && ++this._n % 2)) return;          // detak tiap 30 detik
    if (!document.hidden && d < 180000) { this.berjalan = true; try { await c.detak(); } catch (e) { } }
    else this.jeda();
  },
  jeda(keepalive) { if (this.berjalan && this.cfg && this.cfg.jeda) { this.berjalan = false; try { this.cfg.jeda(!!keepalive); } catch (e) { } } },
  henti() { clearInterval(this._t); this._t = null; this.tutupPeringatan(); this.cfg = null; this.berjalan = false; },
  peringatan(detik) {
    if (this._jendela && this._jendela.el.isConnected) { const x = $('#idle-dtk', this._jendela.el); if (x) x.textContent = detik; return; }
    this._jendela = jendela('Masih di sini?', `<p>Tidak ada kegiatan beberapa saat. Demi keamanan, akun akan <b>keluar otomatis</b> dalam <b id="idle-dtk">${detik}</b> detik.</p>
      <div class="baris-tombol"><button class="tombol" id="idle-ok">Ya, saya masih di sini</button></div>`, { tetap: true });
    $('#idle-ok', this._jendela.el).onclick = () => { this.aktif = Date.now(); this.tutupPeringatan(); };
  },
  tutupPeringatan() { if (this._jendela) { const j = this._jendela; this._jendela = null; if (j.el.isConnected) j.tutup(); } }
};

/* ---------- tombol tanpa skrip sebaris (sesuai Content-Security-Policy) ---------- */
const AKSI = {
  'layar-masuk': () => Aplikasi.layarMasuk(), 'siswa-ulang': () => Siswa.mulai(Siswa.t), 'guru-ulang': () => Guru.mulai(Guru.t),
  cetak: () => window.print(), 'rute-ulang': (el, e) => { setTimeout(() => Siswa.rute(), 0); }
};
document.addEventListener('click', e => {
  const el = e.target.closest('[data-ke],[data-aksi]'); if (!el) return;
  if (el.dataset.aksi) { const f = AKSI[el.dataset.aksi]; if (f) f(el, e); return; }
  e.preventDefault();
  if (el.dataset.filterKelas != null) Guru.filter.kelas = el.dataset.filterKelas;
  if (el.dataset.filterStatus != null) Guru.filter.status = el.dataset.filterStatus;
  if (el.dataset.filterAgama != null) Guru.filter.agama = el.dataset.filterAgama;
  ke(...el.dataset.ke.split('|'));
});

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
