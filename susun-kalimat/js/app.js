/* Susun Kalimat Mandarin v1.0.1 — Ruang Aplikasi THB
   Guru: tulis kalimat → potongan & pinyin otomatis → simpan (kode 5 huruf + PIN guru).
   Murid: ketik kode → susun potongan yang diacak → bila benar muncul pinyin dan arti. */
(function () {
  'use strict';
  const VERSI = '1.0.1';
  const O = window.SKOlah;
  const CFG = window.SK_CONFIG || {};
  const $ = s => document.querySelector(s);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));

  /* ================= penyimpanan ================= */
  const simpan = (store) => ({
    get(k, d) { try { const v = store().getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { store().setItem(k, JSON.stringify(v)); } catch (e) {} },
    del(k) { try { store().removeItem(k); } catch (e) {} }
  });
  const LS = simpan(() => localStorage), SS = simpan(() => sessionStorage);
  const K_DRAF = 'sk-draf-v1', K_SAYA = 'sk-paket-saya', K_SUARA = 'sk-suara';
  const pinSesi = kode => (SS.get('sk-pin', {}) || {})[kode];
  const ingatPin = (kode, pin) => { const m = SS.get('sk-pin', {}) || {}; if (pin) m[kode] = pin; else delete m[kode]; SS.set('sk-pin', m); };

  /* ================= database (Supabase RPC) ================= */
  async function rpc(fn, args) {
    if (!CFG.url || !CFG.key) throw Object.assign(new Error('Pengaturan database belum diisi.'), { jenis: 'config' });
    const h = { apikey: CFG.key, 'Content-Type': 'application/json' };
    if (/^eyJ/.test(CFG.key)) h.Authorization = 'Bearer ' + CFG.key;
    const ctl = typeof AbortController === 'function' ? new AbortController() : null;
    const tm = ctl ? setTimeout(() => ctl.abort(), 20000) : 0;
    let r;
    try {
      r = await fetch(CFG.url.replace(/\/$/, '') + '/rest/v1/rpc/' + fn, { method: 'POST', headers: h, body: JSON.stringify(args), signal: ctl ? ctl.signal : undefined });
    } catch (e) {
      throw Object.assign(new Error('Tidak tersambung ke internet / database.'), { jenis: 'jaringan' });
    } finally { clearTimeout(tm); }
    let j = null;
    try { j = await r.json(); } catch (e) {}
    if (!r.ok) {
      const pesan = r.status === 404 ? 'Database aplikasi ini belum disiapkan.' : ((j && (j.message || j.hint)) || ('Galat database ' + r.status));
      throw Object.assign(new Error(pesan), { jenis: r.status === 404 ? 'belum-siap' : 'db', status: r.status });
    }
    return j;
  }

  /* ================= tampilan umum ================= */
  const VIEWS = ['v-beranda', 'v-guru', 'v-main', 'v-selesai'];
  function tampil(id) {
    VIEWS.forEach(v => { $('#' + v).hidden = v !== id; });
    document.body.dataset.view = id;
    window.scrollTo(0, 0);
  }
  let toastT = 0;
  function toast(t, ms) {
    let el = $('.toast');
    if (!el) { el = document.createElement('div'); el.className = 'toast'; el.setAttribute('role', 'status'); document.body.appendChild(el); }
    el.textContent = t; el.hidden = false;
    clearTimeout(toastT); toastT = setTimeout(() => { el.hidden = true; }, ms || 2600);
  }
  function setUrl(q) {
    try { history.replaceState(null, '', location.pathname + (q || '')); } catch (e) {}
  }
  async function salin(teks) {
    try { await navigator.clipboard.writeText(teks); toast('Tersalin.'); }
    catch (e) { const t = document.createElement('textarea'); t.value = teks; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); toast('Tersalin.'); } catch (_) { toast('Salin manual: tekan Ctrl+C'); } t.remove(); }
  }
  function qrSvg(teks) {
    try { const q = window.qrcode(0, 'M'); q.addData(teks); q.make(); return q.createSvgTag({ cellSize: 4, margin: 2, scalable: true }); }
    catch (e) { return ''; }
  }
  $('#ver').textContent = 'v' + VERSI;

  /* ================= suara ================= */
  let ac = null, suaraNyala = LS.get(K_SUARA, true);
  function nada(frek, dur, tipe, vol, tunda) {
    if (!suaraNyala) return;
    try {
      ac = ac || new (window.AudioContext || window.webkitAudioContext)();
      const t0 = ac.currentTime + (tunda || 0), o = ac.createOscillator(), g = ac.createGain();
      o.type = tipe || 'sine'; o.frequency.setValueAtTime(frek, t0);
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(vol || 0.15, t0 + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      o.connect(g); g.connect(ac.destination); o.start(t0); o.stop(t0 + dur + 0.02);
    } catch (e) {}
  }
  const bunyi = {
    tik() { nada(660, 0.07, 'triangle', 0.08); },
    benar() { nada(523, 0.16, 'triangle', 0.16); nada(659, 0.16, 'triangle', 0.16, 0.11); nada(784, 0.3, 'triangle', 0.18, 0.22); },
    salah() { nada(196, 0.22, 'sawtooth', 0.06); nada(165, 0.28, 'sawtooth', 0.05, 0.12); }
  };
  function suaraIkon() { $('#b-suara').style.opacity = suaraNyala ? 1 : 0.4; $('#b-suara').setAttribute('aria-pressed', suaraNyala); }
  $('#b-suara').onclick = () => { suaraNyala = !suaraNyala; LS.set(K_SUARA, suaraNyala); suaraIkon(); toast(suaraNyala ? 'Efek suara nyala' : 'Efek suara mati'); };
  suaraIkon();

  // membaca kalimat (suara Mandarin bawaan peramban)
  let suaraZh = null;
  function pilihSuara() {
    if (!('speechSynthesis' in window)) return null;
    const vs = speechSynthesis.getVoices().filter(v => /^zh[-_](CN|Hans)/i.test(v.lang) || /^cmn/i.test(v.lang));
    if (!vs.length) return null;
    const skor = v => (/xiaoxiao|xiaoyi|yunxi|natural|online/i.test(v.name) ? 3 : 0) + (/google/i.test(v.name) ? 2 : 0) + (/microsoft/i.test(v.name) ? 1 : 0);
    return vs.sort((a, b) => skor(b) - skor(a))[0];
  }
  if ('speechSynthesis' in window) { speechSynthesis.onvoiceschanged = () => { suaraZh = pilihSuara(); }; suaraZh = pilihSuara(); }
  function bacakan(teks) {
    if (!('speechSynthesis' in window)) { toast('Peramban ini belum bisa membacakan.'); return; }
    suaraZh = suaraZh || pilihSuara();
    const u = new SpeechSynthesisUtterance(teks);
    u.lang = 'zh-CN'; u.rate = 0.82;
    if (suaraZh) u.voice = suaraZh;
    else toast('Suara Mandarin belum terpasang. Coba pakai Chrome atau Edge.', 3600);
    speechSynthesis.cancel(); speechSynthesis.speak(u);
  }

  /* ================= terjemahan otomatis ================= */
  async function terjemahkan(teks) {
    teks = String(teks || '').trim();
    if (!teks) return '';
    try {
      const r = await fetch('https://translate.googleapis.com/translate_a/single?client=gtx&sl=zh-CN&tl=id&dt=t&q=' + encodeURIComponent(teks));
      if (r.ok) {
        const j = await r.json();
        const out = (j[0] || []).map(x => x && x[0] || '').join('').trim();
        if (out) return out;
      }
    } catch (e) {}
    try {
      const r = await fetch('https://api.mymemory.translated.net/get?langpair=zh-CN|id&q=' + encodeURIComponent(teks));
      if (r.ok) {
        const j = await r.json();
        const out = j && j.responseData && j.responseData.translatedText;
        if (out && j.responseStatus == 200 && !/MYMEMORY WARNING/i.test(out)) return out.trim();
      }
    } catch (e) {}
    throw new Error('Terjemahan otomatis tidak tersedia sekarang.');
  }

  /* ================= data paket ================= */
  const SET_AWAL = { acak: true, py: false, arti: false };
  // lengkapi satu kalimat (data lama / tautan) supaya selalu punya potongan, pinyin, tanda akhir
  function rapikanKalimat(k) {
    const hz = String(k.hz || '');
    const { isi, akhir } = O.pisahAkhir(hz);
    let t = Array.isArray(k.t) && k.t.length ? k.t.map(String) : O.potong(isi, 'kata');
    if (O.inti(t.join('')) !== O.inti(isi)) t = O.potong(isi, 'kata');
    let p = Array.isArray(k.p) && k.p.length === t.length ? k.p.map(String) : O.pinyinPotongan(t);
    return { hz, t, p, a: String(k.a || ''), e: k.e != null ? String(k.e) : akhir, alt: Array.isArray(k.alt) ? k.alt.map(String).filter(Boolean) : [] };
  }
  function rapikanPaket(judul, data, kode) {
    data = data || {};
    const kal = (data.kalimat || []).map(rapikanKalimat).filter(k => k.t.length >= 1);
    return { judul: judul || data.judul || 'Paket kalimat', kode: kode || null, set: Object.assign({}, SET_AWAL, data.set || {}), kalimat: kal };
  }

  const CONTOH = {
    judul: 'Contoh · Perkenalan Diri',
    set: { acak: false, py: false, arti: false },
    kalimat: [
      { hz: '我叫小明。', t: ['我', '叫', '小明'], p: ['wǒ', 'jiào', 'Xiǎo Míng'], a: 'Nama saya Xiao Ming.' },
      { hz: '我今年十岁。', a: 'Tahun ini saya berumur sepuluh tahun.' },
      { hz: '我是印度尼西亚人。', a: 'Saya orang Indonesia.' },
      { hz: '我家有四口人。', a: 'Keluarga saya ada empat orang.' },
      { hz: '我喜欢吃苹果。', a: 'Saya suka makan apel.' },
      { hz: '我每天早上七点起床。', a: 'Setiap pagi saya bangun pukul tujuh.', alt: ['每天早上我七点起床'] },
      { hz: '你会不会说汉语？', a: 'Apakah kamu bisa berbahasa Mandarin?' },
      { hz: '我们一起去学校吧。', a: 'Ayo kita pergi ke sekolah bersama-sama.' }
    ]
  };

  // tautan berisi kalimat (cadangan bila database tidak tersambung)
  const b64u = bytes => { let s = ''; bytes.forEach(b => { s += String.fromCharCode(b); }); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
  const unb64u = s => { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; const bin = atob(s); return Uint8Array.from(bin, c => c.charCodeAt(0)); };
  async function aliranKe(bytes, Stream) {
    const st = new Blob([bytes]).stream().pipeThrough(new Stream('deflate-raw'));
    return new Uint8Array(await new Response(st).arrayBuffer());
  }
  async function kodekanData(obj) {
    const raw = new TextEncoder().encode(JSON.stringify(obj));
    if (typeof CompressionStream === 'function') { try { return 'z' + b64u(await aliranKe(raw, CompressionStream)); } catch (e) {} }
    return 'j' + b64u(raw);
  }
  async function bacaData(s) {
    const bytes = unb64u(s.slice(1));
    const raw = s[0] === 'z' ? await aliranKe(bytes, DecompressionStream) : bytes;
    return JSON.parse(new TextDecoder().decode(raw));
  }
  const alamatDasar = () => location.origin + location.pathname;

  /* ================= PAKET SAYA (daftar di perangkat ini) ================= */
  function daftarSaya() { return LS.get(K_SAYA, []) || []; }
  function catatSaya(kode, judul, n) {
    const d = daftarSaya().filter(x => x.kode !== kode);
    d.unshift({ kode, judul, n, t: Date.now() });
    LS.set(K_SAYA, d.slice(0, 40));
  }
  function hapusSaya(kode) { LS.set(K_SAYA, daftarSaya().filter(x => x.kode !== kode)); }
  function renderSaya() {
    const d = daftarSaya(), el = $('#paket-saya');
    if (!d.length) { el.innerHTML = '<div class="kosong-list">Belum ada paket di perangkat ini.</div>'; return; }
    el.innerHTML = d.map(x => `<div class="item" data-kode="${esc(x.kode)}">
      <span class="kd">${esc(x.kode)}</span>
      <span class="nm">${esc(x.judul)}<small>${x.n || 0} kalimat · ${new Date(x.t).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' })}</small></span>
      <button class="btn sm" data-aksi="bagi" type="button">Kode</button>
      <button class="btn sm" data-aksi="ubah" type="button">Ubah</button>
      <button class="btn sm yellow" data-aksi="main" type="button">Main</button>
    </div>`).join('');
  }
  $('#paket-saya').addEventListener('click', async e => {
    const b = e.target.closest('button[data-aksi]'); if (!b) return;
    const kode = b.closest('.item').dataset.kode, x = daftarSaya().find(i => i.kode === kode) || {};
    if (b.dataset.aksi === 'bagi') bukaBagikan(kode, x.judul);
    if (b.dataset.aksi === 'main') mulaiDariKode(kode);
    if (b.dataset.aksi === 'ubah') bukaUntukUbah(kode);
  });

  /* ================= DIALOG PIN ================= */
  function tanyaPin(judul, ket) {
    return new Promise(res => {
      const d = $('#d-pin');
      $('#d-pin-j').textContent = judul || 'PIN guru';
      $('#d-pin-ket').textContent = ket || 'PIN dipakai untuk mengubah atau menghapus paket ini nanti.';
      $('#in-pin').value = ''; $('#m-pin').textContent = '';
      d.onclose = () => {
        const v = $('#in-pin').value.trim();
        res(d.returnValue === 'ok' && /^\d{4,8}$/.test(v) ? v : null);
      };
      d.returnValue = '';
      d.showModal();
      setTimeout(() => $('#in-pin').focus(), 30);
    });
  }
  $('#f-pin').addEventListener('submit', e => {
    if (e.submitter && e.submitter.value === 'ok' && !/^\d{4,8}$/.test($('#in-pin').value.trim())) {
      e.preventDefault(); $('#m-pin').textContent = 'PIN harus 4–8 angka.';
    }
  });

  /* =========================================================
     EDITOR GURU
     ========================================================= */
  let ED = null, idSeq = 1;
  const kalBaru = (hz) => ({ id: idSeq++, hz: hz || '', mode: 'kata', t: [], p: [], e: '', a: '', alt: '', aMesin: false, tManual: false, pManual: false });

  function edDariPaket(pk) {
    return {
      kode: pk.kode || null, judul: pk.judul || '', set: Object.assign({}, SET_AWAL, pk.set || {}),
      kalimat: pk.kalimat.map(k => Object.assign(kalBaru(k.hz), { t: k.t.slice(), p: k.p.slice(), e: k.e, a: k.a || '', alt: (k.alt || []).join('\n'), tManual: true, pManual: true }))
    };
  }
  let drafT = 0;
  function simpanDraf() {
    clearTimeout(drafT);
    drafT = setTimeout(() => {
      if (!ED) return;
      LS.set(K_DRAF, { kode: ED.kode, judul: ED.judul, set: ED.set, kalimat: ED.kalimat.map(k => ({ hz: k.hz, mode: k.mode, t: k.t, p: k.p, e: k.e, a: k.a, alt: k.alt, aMesin: k.aMesin, tManual: k.tManual, pManual: k.pManual })) });
      infoBar();
    }, 350);
  }
  function drafAda() { const d = LS.get(K_DRAF, null); return d && (d.kalimat || []).some(k => k.hz && k.hz.trim()); }

  function bukaEditor(ed) {
    ED = ed;
    if (!ED.kalimat.length) ED.kalimat.push(kalBaru());
    $('#in-judul').value = ED.judul || '';
    $('#o-acak').checked = !!ED.set.acak; $('#o-py').checked = !!ED.set.py; $('#o-arti').checked = !!ED.set.arti;
    $('#ed-judul-h').textContent = ED.kode ? 'Ubah paket' : 'Paket baru';
    $('#ed-kode').hidden = !ED.kode; $('#ed-kode').innerHTML = ED.kode ? 'Kode <b>' + esc(ED.kode) + '</b>' : '';
    $('#b-ed-hapus').hidden = !ED.kode;
    renderKals();
    tampil('v-guru');
    setUrl('');
    infoBar();
  }
  $('#in-judul').addEventListener('input', () => { ED.judul = $('#in-judul').value; simpanDraf(); });
  ['acak', 'py', 'arti'].forEach(n => $('#o-' + n).addEventListener('change', () => { ED.set[n] = $('#o-' + n).checked; simpanDraf(); }));

  const IK = {
    atas: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 15l6-6 6 6"/></svg>',
    bawah: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>',
    hapus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/></svg>',
    globe: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/></svg>',
    suara: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16 9a4 4 0 010 6"/></svg>'
  };

  function renderKals() {
    const wrap = $('#kals');
    wrap.innerHTML = '';
    ED.kalimat.forEach((k, i) => wrap.appendChild(kartu(k, i)));
  }
  function kartu(k, i) {
    const el = document.createElement('div');
    el.className = 'card kal'; el.dataset.id = k.id;
    el.innerHTML = `
      <div class="kal-h"><span class="no">${i + 1}</span><span class="grow" data-r="ringkas"></span>
        <button class="ibtn" data-a="atas" type="button" title="Naikkan" aria-label="Naikkan kalimat">${IK.atas}</button>
        <button class="ibtn" data-a="bawah" type="button" title="Turunkan" aria-label="Turunkan kalimat">${IK.bawah}</button>
        <button class="ibtn" data-a="hapus" type="button" title="Hapus kalimat" aria-label="Hapus kalimat">${IK.hapus}</button></div>
      <label class="field"><span>Kalimat (hanzi)</span><input class="inp zh" data-f="hz" placeholder="例如：我喜欢吃苹果。" autocomplete="off"></label>
      <div class="pratinjau" data-r="pratinjau"></div>
      <details class="atur"><summary>Atur potongan &amp; pinyin</summary>
        <div class="row" style="margin:6px 0 8px"><span style="font-weight:700;font-size:14px">Potong</span>
          <span class="mode-pot"><button type="button" data-m="kata">Per kata</button><button type="button" data-m="huruf">Per huruf</button></span></div>
        <label class="field"><span>Potongan</span><input class="inp zh" style="font-size:18px" data-f="t" autocomplete="off"><small>Pisahkan dengan spasi. Hapus spasi untuk menggabung, tambah spasi untuk memecah.</small></label>
        <label class="field" style="margin:0"><span>Pinyin tiap potongan</span><input class="inp" data-f="p" autocomplete="off"><small>Pisahkan dengan tanda / . Boleh ketik angka nada, mis. <i>ni3 hao3</i> → <i>nǐ hǎo</i>.</small></label>
      </details>
      <label class="field"><span>Arti (bahasa Indonesia) <span class="mesin" data-r="mesin"></span></span>
        <span class="row"><input class="inp grow" data-f="a" placeholder="mis. Saya suka makan apel." autocomplete="off" style="flex:1 1 200px">
        <button class="btn sm" data-a="terjemah" type="button">${IK.globe}Terjemahkan</button></span></label>
      <details class="atur" data-r="altbox"><summary>Urutan lain yang juga benar (opsional)</summary>
        <textarea class="inp zh" style="font-size:18px" rows="2" data-f="alt" placeholder="每天早上我七点起床"></textarea>
        <small class="muted" style="font-size:12.5px">Satu kalimat per baris, memakai potongan yang sama. Contoh: keterangan waktu boleh di depan atau sesudah subjek.</small>
      </details>
      <p class="peringatan" data-r="warn"></p>`;
    const q = s => el.querySelector(s);
    q('[data-f=hz]').value = k.hz;
    q('[data-f=a]').value = k.a;
    q('[data-f=alt]').value = k.alt;
    if (k.alt) q('[data-r=altbox]').open = true;
    perbaruiKartu(k, el, true);

    let tHz = 0;
    q('[data-f=hz]').addEventListener('input', e => {
      k.hz = e.target.value;
      clearTimeout(tHz); tHz = setTimeout(() => { hitungUlang(k, false); perbaruiKartu(k, el, true); simpanDraf(); }, 250);
    });
    q('[data-f=hz]').addEventListener('change', () => {
      clearTimeout(tHz); hitungUlang(k, false); perbaruiKartu(k, el, true); simpanDraf();
      if (k.hz.trim() && !k.a.trim()) isiTerjemahan(k, el, true);
    });
    q('[data-f=t]').addEventListener('input', e => {
      k.t = e.target.value.split(/[\s/|]+/).filter(Boolean); k.tManual = true;
      if (!k.pManual || k.p.length !== k.t.length) { k.p = O.pinyinPotongan(k.t); k.pManual = false; }
      perbaruiKartu(k, el, false, 't'); simpanDraf();
    });
    q('[data-f=p]').addEventListener('input', e => { k.p = pisahPinyin(e.target.value); k.pManual = true; perbaruiKartu(k, el, false, 'p'); simpanDraf(); });
    q('[data-f=p]').addEventListener('change', e => { k.p = pisahPinyin(O.angkaKeNada(e.target.value)); perbaruiKartu(k, el, true); simpanDraf(); });
    q('[data-f=a]').addEventListener('input', e => { k.a = e.target.value; k.aMesin = false; q('[data-r=mesin]').textContent = ''; perbaruiKartu(k, el, false, 'a'); simpanDraf(); });
    q('[data-f=alt]').addEventListener('input', e => { k.alt = e.target.value; perbaruiKartu(k, el, false, 'alt'); simpanDraf(); });
    el.querySelectorAll('.mode-pot button').forEach(b => b.addEventListener('click', () => {
      k.mode = b.dataset.m; hitungUlang(k, true); perbaruiKartu(k, el, true); simpanDraf();
    }));
    el.addEventListener('click', e => {
      const b = e.target.closest('button[data-a]'); if (!b) return;
      const idx = ED.kalimat.indexOf(k);
      if (b.dataset.a === 'terjemah') { isiTerjemahan(k, el, false); return; }
      if (b.dataset.a === 'hapus') {
        if (k.hz.trim() && !confirm('Hapus kalimat ' + (idx + 1) + '?')) return;
        ED.kalimat.splice(idx, 1); if (!ED.kalimat.length) ED.kalimat.push(kalBaru());
      }
      if (b.dataset.a === 'atas' && idx > 0) { ED.kalimat.splice(idx, 1); ED.kalimat.splice(idx - 1, 0, k); }
      if (b.dataset.a === 'bawah' && idx < ED.kalimat.length - 1) { ED.kalimat.splice(idx, 1); ED.kalimat.splice(idx + 1, 0, k); }
      renderKals(); simpanDraf();
    });
    return el;
  }
  const pisahPinyin = s => String(s || '').split('/').map(x => x.trim().replace(/\s+/g, ' ')).filter(Boolean);
  // hitung ulang potongan & pinyin dari hanzi
  function hitungUlang(k, paksa) {
    const { isi, akhir } = O.pisahAkhir(k.hz);
    k.e = akhir;
    if (paksa || !k.tManual || O.inti(k.t.join('')) !== O.inti(isi)) {
      k.t = O.potong(isi, k.mode); k.tManual = false;
      k.p = O.pinyinPotongan(k.t); k.pManual = false;
    } else if (!k.pManual || k.p.length !== k.t.length) {
      k.p = O.pinyinPotongan(k.t); k.pManual = false;
    }
  }
  function masalah(k) {
    const w = [], { isi } = O.pisahAkhir(k.hz);
    if (!k.hz.trim()) return { berat: ['Tulis kalimatnya dalam hanzi.'], ringan: [] };
    const berat = [];
    if (k.t.length < 2) berat.push('Kalimat perlu minimal 2 potongan.');
    if (O.inti(k.t.join('')) !== O.inti(isi)) berat.push('Potongan tidak sama dengan kalimat. Tekan "Per kata" untuk memotong ulang.');
    if (k.p.length !== k.t.length) berat.push(`Jumlah pinyin (${k.p.length}) tidak sama dengan jumlah potongan (${k.t.length}).`);
    String(k.alt || '').split('\n').map(s => s.trim()).forEach((s, i) => {
      if (s && !O.susunDari(s, k.t)) berat.push(`Urutan lain baris ${i + 1} tidak bisa disusun dari potongan yang ada.`);
    });
    if (!k.a.trim()) w.push('Arti belum diisi.');
    if (new Set(k.t.map(O.inti)).size === 1 && k.t.length > 1) w.push('Semua potongan sama, tidak ada yang perlu disusun.');
    return { berat, ringan: w };
  }
  function perbaruiKartu(k, el, isiInput, kecuali) {
    const q = s => el.querySelector(s);
    if (isiInput || kecuali !== 't') { if (kecuali !== 't') q('[data-f=t]').value = k.t.join(' '); }
    if (kecuali !== 'p') q('[data-f=p]').value = k.p.join(' / ');
    el.querySelectorAll('.mode-pot button').forEach(b => b.setAttribute('aria-pressed', b.dataset.m === k.mode));
    const pr = q('[data-r=pratinjau]');
    pr.innerHTML = k.t.length
      ? k.t.map((t, i) => `<span class="u"><i>${esc(k.p[i] || '')}</i><b>${esc(t)}</b></span>`).join('') + (k.e ? `<span class="akh">${esc(k.e)}</span>` : '')
      : '<span class="ph">Potongan kata muncul di sini setelah kalimat ditulis.</span>';
    q('[data-r=ringkas]').textContent = k.t.length ? k.t.length + ' potongan' : '';
    q('[data-r=mesin]').textContent = k.aMesin ? '· terjemahan mesin, periksa lagi' : '';
    const m = masalah(k);
    q('[data-r=warn]').textContent = k.hz.trim() ? m.berat.concat(m.ringan).join(' ') : '';
  }
  async function isiTerjemahan(k, el, diam) {
    const b = el.querySelector('[data-a=terjemah]');
    if (!k.hz.trim()) { if (!diam) toast('Tulis kalimatnya dulu.'); return; }
    b.disabled = true;
    try {
      const a = await terjemahkan(k.hz);
      if (diam && k.a.trim()) return;
      k.a = a; k.aMesin = true;
      el.querySelector('[data-f=a]').value = a;
      perbaruiKartu(k, el, false, 'a'); simpanDraf();
    } catch (e) { if (!diam) toast(e.message + ' Silakan ketik artinya.', 3500); }
    finally { b.disabled = false; }
  }
  function infoBar() {
    if (!ED) return;
    const isi = ED.kalimat.filter(k => k.hz.trim());
    const perlu = isi.filter(k => masalah(k).berat.length).length;
    $('#ed-info').textContent = `${isi.length} kalimat` + (perlu ? ` · ${perlu} perlu diperiksa` : '') + ' · draf tersimpan di perangkat ini';
  }

  $('#b-tambah').onclick = () => {
    ED.kalimat.push(kalBaru()); renderKals(); simpanDraf();
    const last = $('#kals').lastElementChild; last.scrollIntoView({ behavior: 'smooth', block: 'center' });
    setTimeout(() => last.querySelector('[data-f=hz]').focus(), 300);
  };
  $('#b-tempel').onclick = () => { $('#in-tempel').value = ''; $('#d-tempel').returnValue = ''; $('#d-tempel').showModal(); };
  $('#d-tempel').addEventListener('close', async () => {
    if ($('#d-tempel').returnValue !== 'ok') return;
    const baris = $('#in-tempel').value.split(/\r?\n/).map(s => s.trim()).filter(Boolean);
    if (!baris.length) return;
    // buang kartu kosong
    ED.kalimat = ED.kalimat.filter(k => k.hz.trim());
    const baru = [];
    for (const b of baris) {
      const m = b.split(/\t|\s*[|｜]\s*/);
      const k = kalBaru(m[0].trim());
      k.a = (m.slice(1).join(' ') || '').trim();
      hitungUlang(k, true);
      if (k.hz) { ED.kalimat.push(k); baru.push(k); }
    }
    renderKals(); simpanDraf();
    toast(baru.length + ' kalimat ditambahkan.');
    if ($('#o-terjemah').checked) {
      const kosong = baru.filter(k => !k.a);
      for (let i = 0; i < kosong.length; i++) {
        const k = kosong[i], el = document.querySelector(`.kal[data-id="${k.id}"]`);
        if (el) await isiTerjemahan(k, el, true);
        await new Promise(r => setTimeout(r, 250));
      }
    }
  });
  $('#b-ed-tutup').onclick = () => { renderBeranda(); tampil('v-beranda'); };
  $('#b-ed-hapus').onclick = async () => {
    const kode = ED && ED.kode; if (!kode) return;
    if (!confirm('Hapus paket ' + kode + ' dari database? Murid tidak bisa membukanya lagi. Tindakan ini tidak bisa dibatalkan.')) return;
    let pin = pinSesi(kode) || await tanyaPin('PIN guru', 'Masukkan PIN paket ' + kode + ' untuk menghapusnya.');
    if (!pin) return;
    try {
      const r = await rpc('sk_hapus', { p_kode: kode, p_pin: pin });
      if (!r || !r.ok) { toast((r && r.pesan) || 'Gagal menghapus.', 3200); if (r && /PIN/.test(r.pesan || '')) ingatPin(kode, null); return; }
      hapusSaya(kode); ingatPin(kode, null); LS.set(K_DRAF, null); ED = null;
      toast('Paket ' + kode + ' dihapus.');
      renderBeranda(); tampil('v-beranda');
    } catch (e) { toast(e.message, 3500); }
  };

  // kalimat siap pakai dari editor
  function kalimatSiap() {
    const ok = [], gagal = [];
    ED.kalimat.forEach((k, i) => {
      if (!k.hz.trim()) return;
      const m = masalah(k);
      if (m.berat.length) { gagal.push(i + 1); return; }
      const alt = String(k.alt || '').split('\n').map(s => s.trim()).filter(Boolean);
      ok.push({ hz: O.pisahAkhir(k.hz).isi.replace(/([\u3400-\u9fff])\s+(?=[\u3400-\u9fff])/g, '$1') + k.e, t: k.t.slice(), p: k.p.slice(), a: k.a.trim(), e: k.e, alt });
    });
    return { ok, gagal };
  }
  $('#b-coba').onclick = () => {
    const { ok, gagal } = kalimatSiap();
    if (!ok.length) { toast('Belum ada kalimat yang siap.'); return; }
    if (gagal.length) toast('Kalimat no. ' + gagal.join(', ') + ' dilewati karena perlu diperiksa.', 3500);
    mulaiMain({ judul: ED.judul || 'Coba paket', kode: null, set: Object.assign({}, ED.set), kalimat: ok }, { dariGuru: true });
  };
  $('#b-simpan').onclick = async () => {
    const judul = (ED.judul || '').trim();
    if (!judul) { toast('Isi judul paket dulu.'); $('#in-judul').focus(); return; }
    const { ok, gagal } = kalimatSiap();
    if (gagal.length) {
      toast('Periksa dulu kalimat no. ' + gagal.join(', ') + '.', 3500);
      const el = $('#kals').children[gagal[0] - 1]; if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    if (!ok.length) { toast('Tambahkan minimal satu kalimat.'); return; }
    const tanpaArti = ok.filter(k => !k.a).length;
    if (tanpaArti && !confirm(tanpaArti + ' kalimat belum ada artinya. Tetap simpan?')) return;
    const data = { v: 1, set: Object.assign({}, ED.set), kalimat: ok };
    const btn = $('#b-simpan'); btn.disabled = true;
    try {
      let kode = ED.kode, pin = kode ? pinSesi(kode) : null;
      if (!kode) {
        pin = await tanyaPin('Buat PIN guru', 'Pilih PIN 4–8 angka dan catat baik-baik. PIN dipakai untuk mengubah atau menghapus paket ini nanti.');
        if (!pin) return;
        const r = await rpc('sk_buat', { p_judul: judul, p_pin: pin, p_data: data });
        if (!r || !r.ok) { toast((r && r.pesan) || 'Gagal menyimpan.', 3500); return; }
        kode = r.kode; ED.kode = kode; ingatPin(kode, pin);
      } else {
        let berhasil = false;
        for (let coba = 0; coba < 3 && !berhasil; coba++) {
          if (!pin) { pin = await tanyaPin('PIN guru', 'Masukkan PIN paket ' + kode + ' untuk menyimpan perubahan.'); if (!pin) return; }
          const r = await rpc('sk_ubah', { p_kode: kode, p_pin: pin, p_judul: judul, p_data: data });
          if (r && r.ok) { ingatPin(kode, pin); berhasil = true; break; }
          if (r && /PIN/.test(r.pesan || '')) { toast(r.pesan); ingatPin(kode, null); pin = null; continue; }
          toast((r && r.pesan) || 'Gagal menyimpan.', 3500); return;
        }
        if (!berhasil) return;
      }
      catatSaya(kode, judul, ok.length);
      LS.set(K_DRAF, null);
      $('#ed-judul-h').textContent = 'Ubah paket';
      $('#ed-kode').hidden = false; $('#ed-kode').innerHTML = 'Kode <b>' + esc(kode) + '</b>';
      $('#b-ed-hapus').hidden = false;
      bukaBagikan(kode, judul);
    } catch (e) {
      // database tidak terjangkau: beri tautan berisi kalimat
      const s = await kodekanData({ judul, v: 1, set: data.set, kalimat: ok.map(k => ({ hz: k.hz, t: k.t, p: k.p, a: k.a, e: k.e, alt: k.alt })) });
      $('#gagal-ket').textContent = e.message;
      $('#gagal-link').value = alamatDasar() + '#d=' + s;
      $('#d-gagal').showModal();
    } finally { btn.disabled = false; }
  };
  $('#b-salin2').onclick = () => salin($('#gagal-link').value);
  $('#b-gagal-tutup').onclick = () => $('#d-gagal').close();

  async function bukaUntukUbah(kode, pin) {
    pin = pin || pinSesi(kode);
    for (let coba = 0; coba < 3; coba++) {
      if (!pin) { pin = await tanyaPin('PIN guru', 'Masukkan PIN paket ' + kode + ' untuk mengubahnya.'); if (!pin) return; }
      try {
        const r = await rpc('sk_buka_guru', { p_kode: kode, p_pin: pin });
        if (r && r.ok) {
          ingatPin(r.kode, pin);
          catatSaya(r.kode, r.judul, (r.data && r.data.kalimat || []).length);
          bukaEditor(edDariPaket(rapikanPaket(r.judul, r.data, r.kode)));
          return;
        }
        toast((r && r.pesan) || 'Gagal membuka paket.', 3200);
        if (!r || !/PIN/.test(r.pesan || '')) return;
        ingatPin(kode, null); pin = null;
      } catch (e) { toast(e.message, 3500); return; }
    }
  }
  $('#b-buka-lain').onclick = () => { $('#in-buka-kode').value = ''; $('#in-buka-pin').value = ''; $('#m-buka').textContent = ''; $('#d-buka').returnValue = ''; $('#d-buka').showModal(); };
  $('#d-buka').addEventListener('close', () => {
    if ($('#d-buka').returnValue !== 'ok') return;
    const kode = $('#in-buka-kode').value.toUpperCase().replace(/[^A-Z0-9]/g, ''), pin = $('#in-buka-pin').value.trim();
    if (kode.length !== 5 || !/^\d{4,8}$/.test(pin)) { toast('Kode 5 huruf dan PIN 4–8 angka.'); return; }
    bukaUntukUbah(kode, pin);
  });

  /* ---------- bagikan ---------- */
  let bagiKini = null;
  function bukaBagikan(kode, judul) {
    bagiKini = { kode, judul };
    const link = alamatDasar() + '?k=' + kode;
    $('#bagi-kode').textContent = kode;
    $('#bagi-link').value = link;
    $('#bagi-qr').innerHTML = qrSvg(link);
    if (!$('#d-bagi').open) $('#d-bagi').showModal();
  }
  $('#b-salin').onclick = () => salin($('#bagi-link').value);
  $('#b-bagi-tutup').onclick = () => $('#d-bagi').close();
  $('#b-bagi-main').onclick = () => { $('#d-bagi').close(); mulaiDariKode(bagiKini.kode, { dariGuru: $('#v-guru').hidden === false }); };
  $('#b-layar').onclick = () => {
    $('#d-bagi').close();
    const link = alamatDasar() + '?k=' + bagiKini.kode;
    $('#lk-judul').textContent = bagiKini.judul || 'Paket kalimat';
    $('#lk-kode').textContent = bagiKini.kode;
    $('#lk-alamat').textContent = alamatDasar().replace(/^https?:\/\//, '').replace(/\/$/, '');
    $('#lk-qr').innerHTML = qrSvg(link);
    $('#layar-kode').hidden = false;
  };
  $('#b-lk-tutup').onclick = () => { $('#layar-kode').hidden = true; };

  /* =========================================================
     MAIN (MURID)
     ========================================================= */
  let P = null;
  const acakArr = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

  function mulaiMain(paket, opsi) {
    opsi = opsi || {};
    const n = paket.kalimat.length;
    const urut = [...Array(n).keys()];
    P = { paket, dariGuru: !!opsi.dariGuru, urutan: paket.set.acak ? acakArr(urut) : urut, i: 0, hasil: [] };
    $('#p-judul').innerHTML = esc(paket.judul) + (paket.kode ? `<small>Kode ${esc(paket.kode)}</small>` : (P.dariGuru ? '<small>Mode coba guru</small>' : ''));
    siapkanSoal();
    tampil('v-main');
  }
  function siapkanSoal() {
    const k = P.paket.kalimat[P.urutan[P.i]];
    const ubin = k.t.map((t, id) => ({ id, t, p: k.p[id] || '' }));
    P.cur = { k, ubin, bank: O.acak(k), jawab: [], coba: 0, bantu: 0, kunci: new Set(), selesai: false, tanda: null };
    $('#umpan').className = 'umpan';
    $('#umpan').textContent = 'Ketuk potongan kata sesuai urutan. Bisa juga diseret.';
    renderMain();
  }
  function ubinHtml(u, zona, opsi) {
    const C = P.cur, tampilPy = P.paket.set.py || C.selesai;
    let cls = 'ubin';
    if (opsi && opsi.hantu) cls += ' hantu';
    if (zona === 'jawab' && C.tanda && !C.selesai) cls += C.tanda[opsi.pos] ? ' tepat' : ' keliru';
    if (zona === 'jawab' && C.kunci.has(u.id) && !C.selesai) cls += ' kunci';
    const label = opsi && opsi.hantu ? '' : ` aria-label="${esc(u.t)}${zona === 'jawab' ? ', di kalimat' : ''}"`;
    return `<button type="button" class="${cls}" data-id="${u.id}" data-z="${zona}"${opsi && opsi.hantu ? ' tabindex="-1" aria-hidden="true"' : label}>${tampilPy ? `<span class="py">${esc(u.p)}</span>` : ''}<span class="hz">${esc(u.t)}</span></button>`;
  }
  function renderMain() {
    const C = P.cur, n = P.paket.kalimat.length, k = C.k;
    $('#p-no').innerHTML = `<b>${P.i + 1}</b> / ${n}`;
    const bintang = P.hasil.filter(h => h && h.bintang).length;
    $('#p-bintang').innerHTML = `⭐ <b>${bintang}</b>`;
    $('#p-titik').innerHTML = P.urutan.map((_, i) => `<i class="${i < P.i || (i === P.i && C.selesai) ? (P.hasil[i] && P.hasil[i].bintang ? 'ok' : 'ok2') : i === P.i ? 'now' : ''}"></i>`).join('');
    const ar = $('#p-arti');
    ar.hidden = !(P.paket.set.arti && k.a);
    if (!ar.hidden) ar.innerHTML = `<small>Arti</small>${esc(k.a)}`;
    const jw = $('#jawab');
    jw.className = 'jawab' + (C.selesai ? ' benar' : '');
    jw.innerHTML = C.jawab.map((id, pos) => ubinHtml(C.ubin[id], 'jawab', { pos })).join('') +
      (k.e ? `<span class="akhir" aria-hidden="true">${esc(k.e)}</span>` : '') +
      (C.jawab.length ? '' : '<span class="ph">Ketuk potongan di bawah untuk menyusun kalimat</span>');
    $('#bank').innerHTML = C.bank.map(id => ubinHtml(C.ubin[id], 'bank', { hantu: C.jawab.includes(id) })).join('');
    $('#b-periksa').disabled = C.selesai || C.jawab.length !== C.ubin.length;
    $('#b-ulang').disabled = C.selesai || C.jawab.length === C.kunci.size;
    $('#b-bantu').disabled = C.selesai;
    $('#b-bantu').classList.toggle('yellow', C.coba >= 2 && !C.selesai);
    $('#kontrol').hidden = C.selesai;
    $('#umpan').hidden = C.selesai;
    const hs = $('#hasil');
    hs.hidden = !C.selesai;
    if (C.selesai) {
      const urut = C.jawab.map(id => C.ubin[id]);
      const zh = urut.map(u => u.t).join('') + (k.e || '');
      const terakhir = P.i === n - 1;
      hs.innerHTML = `<div class="ya">${C.coba === 1 && !C.bantu ? 'Benar! Sempurna!' : 'Benar!'}<span>${C.coba === 1 && !C.bantu ? '太棒了！' : '对了！'}</span></div>
        <div class="kal-zh">${esc(zh)}</div>
        <div class="kal-py">${esc(O.pinyinKalimat(urut.map(u => u.p), k.e))}</div>
        ${k.a ? `<div class="kal-arti"><b>Arti</b>${esc(k.a)}</div>` : ''}
        <div class="row"><button class="btn sm" id="b-dengar" type="button">${IK.suara}Dengarkan</button><span class="grow"></span>
        <button class="btn green big" id="b-lanjut" type="button">${terakhir ? 'Lihat hasil' : 'Lanjut'} ➜</button></div>`;
      $('#b-dengar').onclick = () => bacakan(zh);
      $('#b-lanjut').onclick = lanjut;
      setTimeout(() => { const b = $('#b-lanjut'); if (b) b.focus({ preventScroll: true }); }, 60);
    }
  }

  // animasi perpindahan ubin (FLIP)
  function denganAnimasi(ubah) {
    const lama = new Map();
    document.querySelectorAll('#jawab .ubin, #bank .ubin:not(.hantu)').forEach(el => lama.set(el.dataset.id, el.getBoundingClientRect()));
    ubah();
    if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    document.querySelectorAll('#jawab .ubin, #bank .ubin:not(.hantu)').forEach(el => {
      const a = lama.get(el.dataset.id); if (!a) return;
      const b = el.getBoundingClientRect(), dx = a.left - b.left, dy = a.top - b.top;
      if (!dx && !dy) return;
      el.animate([{ transform: `translate(${dx}px,${dy}px)` }, { transform: 'none' }], { duration: 220, easing: 'cubic-bezier(.2,.8,.2,1)' });
    });
  }
  function ubahJawaban(fn) {
    const C = P.cur;
    denganAnimasi(() => { fn(C); C.tanda = null; renderMain(); });
    if (!C.selesai) {
      const u = $('#umpan');
      u.className = 'umpan';
      u.textContent = C.jawab.length === C.ubin.length ? 'Semua potongan sudah dipakai. Tekan Periksa!' : 'Ketuk potongan kata sesuai urutan. Bisa juga diseret.';
    }
  }
  function ketukUbin(id, zona) {
    const C = P.cur;
    if (C.selesai) { bacakan(C.ubin[id].t); return; }
    if (zona === 'bank') { if (C.jawab.includes(id)) return; bunyi.tik(); ubahJawaban(C => C.jawab.push(id)); }
    else {
      if (C.kunci.has(id)) { toast('Potongan petunjuk sudah dikunci.'); return; }
      bunyi.tik(); ubahJawaban(C => { C.jawab = C.jawab.filter(x => x !== id); });
    }
  }

  // ---- seret & lepas (mouse dan sentuh) ----
  let seret = null, abaikanKlik = false;
  function indeksSisip(x, y) {
    const C = P.cur;
    const els = [...document.querySelectorAll('#jawab .ubin')].filter(el => +el.dataset.id !== seret.id);
    let idx = els.length;
    for (let i = 0; i < els.length; i++) {
      const r = els[i].getBoundingClientRect();
      if (y < r.top - 6) { idx = i; break; }
      if (y <= r.bottom + 6 && x < r.left + r.width / 2) { idx = i; break; }
    }
    const kunciDepan = C.jawab.filter(id => C.kunci.has(id) && id !== seret.id).length;
    return Math.max(idx, kunciDepan);
  }
  function diAtas(el, x, y) { const r = el.getBoundingClientRect(); return x >= r.left - 10 && x <= r.right + 10 && y >= r.top - 10 && y <= r.bottom + 10; }
  function tandaiSisip(idx) {
    const jw = $('#jawab');
    let s = jw.querySelector('.sisip');
    if (idx == null) { if (s) s.remove(); jw.classList.remove('aktif'); return; }
    jw.classList.add('aktif');
    if (!s) { s = document.createElement('span'); s.className = 'sisip'; }
    const els = [...jw.querySelectorAll('.ubin')].filter(el => +el.dataset.id !== seret.id);
    const ref = els[idx] || jw.querySelector('.akhir') || null;
    jw.insertBefore(s, ref);
  }
  function mulaiSeret(e) {
    const el = e.target.closest('.ubin');
    if (!el || el.classList.contains('hantu') || !P || P.cur.selesai) return;
    if (e.button !== undefined && e.button !== 0) return;
    const id = +el.dataset.id, zona = el.dataset.z;
    if (zona === 'jawab' && P.cur.kunci.has(id)) return;
    seret = { id, zona, el, x0: e.clientX, y0: e.clientY, aktif: false, klon: null, pid: e.pointerId };
    document.addEventListener('pointermove', geserSeret);
    document.addEventListener('pointerup', akhirSeret);
    document.addEventListener('pointercancel', batalSeret);
  }
  function geserSeret(e) {
    if (!seret || e.pointerId !== seret.pid) return;
    const dx = e.clientX - seret.x0, dy = e.clientY - seret.y0;
    if (!seret.aktif) {
      if (Math.hypot(dx, dy) < 8) return;
      seret.aktif = true;
      const r = seret.el.getBoundingClientRect();
      seret.off = { x: seret.x0 - r.left, y: seret.y0 - r.top };
      const k = seret.el.cloneNode(true);
      k.classList.add('melayang'); k.classList.remove('tepat', 'keliru');
      k.style.width = r.width + 'px'; k.style.height = r.height + 'px';
      document.body.appendChild(k);
      seret.klon = k;
      seret.el.classList.add('angkat');
    }
    e.preventDefault();
    seret.klon.style.left = (e.clientX - seret.off.x) + 'px';
    seret.klon.style.top = (e.clientY - seret.off.y) + 'px';
    if (diAtas($('#jawab'), e.clientX, e.clientY)) tandaiSisip(indeksSisip(e.clientX, e.clientY));
    else tandaiSisip(null);
  }
  function bersihSeret() {
    document.removeEventListener('pointermove', geserSeret);
    document.removeEventListener('pointerup', akhirSeret);
    document.removeEventListener('pointercancel', batalSeret);
    if (seret) { if (seret.klon) seret.klon.remove(); if (seret.el) seret.el.classList.remove('angkat'); }
    tandaiSisip(null);
  }
  function batalSeret() { bersihSeret(); seret = null; }
  function akhirSeret(e) {
    if (!seret || e.pointerId !== seret.pid) return;
    const s = seret;
    if (!s.aktif) { bersihSeret(); seret = null; return; } // ketukan biasa → ditangani "click"
    abaikanKlik = true; setTimeout(() => { abaikanKlik = false; }, 50);
    const keJawab = diAtas($('#jawab'), e.clientX, e.clientY);
    const idx = keJawab ? indeksSisip(e.clientX, e.clientY) : null;
    bersihSeret(); seret = null;
    if (keJawab) {
      bunyi.tik();
      ubahJawaban(C => { C.jawab = C.jawab.filter(x => x !== s.id); C.jawab.splice(idx, 0, s.id); });
    } else if (s.zona === 'jawab') {
      bunyi.tik();
      ubahJawaban(C => { C.jawab = C.jawab.filter(x => x !== s.id); });
    }
  }
  ['#jawab', '#bank'].forEach(sel => {
    const box = $(sel);
    box.addEventListener('pointerdown', mulaiSeret);
    box.addEventListener('click', e => {
      if (abaikanKlik) return;
      const el = e.target.closest('.ubin'); if (!el || el.classList.contains('hantu')) return;
      ketukUbin(+el.dataset.id, el.dataset.z);
    });
  });

  // ---- tombol ----
  $('#b-ulang').onclick = () => { bunyi.tik(); ubahJawaban(C => { C.jawab = C.jawab.filter(id => C.kunci.has(id)); }); };
  $('#b-bantu').onclick = () => {
    const C = P.cur, k = C.k;
    // bagian depan yang sudah benar (mengikuti kunci jawaban utama)
    let depan = 0;
    while (depan < C.jawab.length && depan < k.t.length && O.inti(C.ubin[C.jawab[depan]].t) === O.inti(k.t[depan])) depan++;
    if (depan >= k.t.length) { toast('Susunanmu sudah benar. Tekan Periksa!'); return; }
    const pakai = new Set(C.jawab.slice(0, depan));
    const cari = C.bank.find(id => !pakai.has(id) && O.inti(C.ubin[id].t) === O.inti(k.t[depan]));
    if (cari == null) return;
    C.bantu++;
    bunyi.tik();
    ubahJawaban(C => {
      C.jawab = C.jawab.slice(0, depan).concat([cari]);
      C.jawab.forEach(id => C.kunci.add(id));
    });
    const u = $('#umpan'); u.className = 'umpan'; u.textContent = `Petunjuk: potongan ke-${depan + 1} adalah “${k.t[depan]}”. Lanjutkan!`;
  };
  $('#b-periksa').onclick = () => {
    const C = P.cur, k = C.k;
    if (C.selesai || C.jawab.length !== C.ubin.length) return;
    C.coba++;
    const teks = C.jawab.map(id => C.ubin[id].t);
    if (O.benar(teks, k)) {
      C.selesai = true;
      P.hasil[P.i] = { bintang: C.coba === 1 && C.bantu === 0, coba: C.coba, bantu: C.bantu, urut: teks, urutP: C.jawab.map(id => C.ubin[id].p) };
      bunyi.benar(); konfeti();
      renderMain();
      $('#hasil').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } else {
      const r = O.posisiBenar(teks, k);
      C.tanda = r.tanda;
      bunyi.salah();
      renderMain();
      const jw = $('#jawab'); jw.classList.remove('salah'); void jw.offsetWidth; jw.classList.add('salah');
      const u = $('#umpan'); u.className = 'umpan salah';
      u.textContent = r.n > 0
        ? `Belum tepat. ${r.n} dari ${teks.length} potongan sudah di tempat yang benar (hijau). Pindahkan yang oranye.`
        : 'Belum tepat. Coba susun lagi, ya!' + (C.coba >= 2 ? ' Tekan Petunjuk bila perlu.' : '');
    }
  };
  function lanjut() {
    if (P.i < P.paket.kalimat.length - 1) { P.i++; siapkanSoal(); window.scrollTo({ top: 0, behavior: 'smooth' }); }
    else tampilSelesai();
  }
  $('#b-keluar').onclick = () => {
    if (P.i > 0 && !confirm('Keluar dari latihan?')) return;
    keluarPenuh();
    if (P.dariGuru && ED) { tampil('v-guru'); return; }
    setUrl(''); renderBeranda(); tampil('v-beranda');
  };
  function keluarPenuh() { document.body.classList.remove('penuh'); if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {}); }
  $('#b-penuh').onclick = () => {
    const on = !document.body.classList.contains('penuh');
    document.body.classList.toggle('penuh', on);
    if (on && document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(() => {});
    if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => {});
  };
  document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) document.body.classList.remove('penuh'); });
  document.addEventListener('keydown', e => {
    if ($('#v-main').hidden || document.querySelector('dialog[open]')) return;
    const fokus = document.activeElement;
    if (e.key !== 'Enter' || !P || !P.cur || (fokus && /^(BUTTON|INPUT|TEXTAREA|A|SELECT)$/.test(fokus.tagName))) return;
    e.preventDefault();
    if (P.cur.selesai) lanjut();
    else if (!$('#b-periksa').disabled) $('#b-periksa').click();
  });

  function konfeti() {
    if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const warna = ['#e63946', '#1d4ed8', '#ffc928', '#2f9e44'];
    for (let i = 0; i < 36; i++) {
      const d = document.createElement('i');
      d.className = 'kertas';
      d.style.left = (Math.random() * 100) + 'vw';
      d.style.background = warna[i % 4];
      d.style.animationDelay = (Math.random() * 0.35) + 's';
      d.style.animationDuration = (1.2 + Math.random() * 0.9) + 's';
      document.body.appendChild(d);
      setTimeout(() => d.remove(), 2600);
    }
  }

  function tampilSelesai() {
    keluarPenuh();
    const n = P.paket.kalimat.length, b = P.hasil.filter(h => h && h.bintang).length, rasio = b / n;
    const bintang = rasio >= 0.9 ? 3 : rasio >= 0.6 ? 2 : 1;
    $('#s-bintang').innerHTML = [1, 2, 3].map(i => `<span class="${i <= bintang ? '' : 'mati'}">⭐</span>`).join('');
    $('#s-judul').textContent = bintang === 3 ? 'Luar biasa! 太棒了！' : bintang === 2 ? 'Hebat! 很好！' : 'Bagus, terus berlatih! 加油！';
    $('#s-ket').textContent = `${b} dari ${n} kalimat benar di percobaan pertama tanpa petunjuk.`;
    $('#s-ulas').innerHTML = P.urutan.map((ki, i) => {
      const k = P.paket.kalimat[ki], h = P.hasil[i] || {};
      const urut = h.urut || k.t, pys = h.urutP || k.p;
      const zh = urut.join('') + (k.e || '');
      return `<div class="it"><span class="st">${h.bintang ? '⭐' : '✔️'}</span><div class="grow"><div class="zh">${esc(zh)}</div><div class="py">${esc(O.pinyinKalimat(pys, k.e))}</div>${k.a ? `<div class="ar">${esc(k.a)}</div>` : ''}</div>
        <button class="ibtn" type="button" data-baca="${esc(zh)}" aria-label="Dengarkan">${IK.suara}</button></div>`;
    }).join('');
    tampil('v-selesai');
  }
  $('#s-ulas').addEventListener('click', e => { const b = e.target.closest('[data-baca]'); if (b) bacakan(b.dataset.baca); });
  $('#b-main-lagi').onclick = () => mulaiMain(P.paket, { dariGuru: P.dariGuru });
  $('#b-ke-beranda').onclick = () => {
    if (P.dariGuru && ED) { tampil('v-guru'); return; }
    setUrl(''); renderBeranda(); tampil('v-beranda');
  };

  /* ================= membuka paket ================= */
  async function mulaiDariKode(kode, opsi) {
    kode = String(kode || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
    const m = $('#m-kode');
    if (kode.length !== 5) { m.className = 'pesan'; m.textContent = 'Kode terdiri dari 5 huruf/angka.'; return false; }
    m.className = 'pesan ok'; m.textContent = 'Membuka paket…';
    try {
      const r = await rpc('sk_ambil', { p_kode: kode });
      if (!r || !r.ok) { m.className = 'pesan'; m.textContent = (r && r.pesan) || 'Kode tidak ditemukan.'; return false; }
      const pk = rapikanPaket(r.judul, r.data, r.kode);
      if (!pk.kalimat.length) { m.className = 'pesan'; m.textContent = 'Paket ini belum berisi kalimat.'; return false; }
      m.textContent = '';
      setUrl('?k=' + r.kode);
      mulaiMain(pk, opsi);
      return true;
    } catch (e) { m.className = 'pesan'; m.textContent = e.message; return false; }
  }
  $('#f-kode').addEventListener('submit', e => { e.preventDefault(); mulaiDariKode($('#in-kode').value); });
  $('#in-kode').addEventListener('input', e => { const v = e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 5); if (v !== e.target.value) e.target.value = v; });
  $('#b-contoh').onclick = () => mulaiMain(rapikanPaket(CONTOH.judul, CONTOH));

  /* ================= beranda ================= */
  function renderBeranda() {
    renderSaya();
    $('#b-lanjut-draf').hidden = !drafAda();
  }
  $('#b-baru').onclick = () => {
    if (drafAda() && !confirm('Mulai paket baru? Draf yang belum disimpan akan diganti.')) return;
    LS.set(K_DRAF, null);
    bukaEditor({ kode: null, judul: '', set: Object.assign({}, SET_AWAL), kalimat: [kalBaru()] });
    setTimeout(() => $('#in-judul').focus(), 50);
  };
  $('#b-lanjut-draf').onclick = () => {
    const d = LS.get(K_DRAF, null); if (!d) return;
    bukaEditor({ kode: d.kode || null, judul: d.judul || '', set: Object.assign({}, SET_AWAL, d.set || {}), kalimat: (d.kalimat || []).map(k => Object.assign(kalBaru(), k)) });
  };

  /* ================= mulai ================= */
  (async function awal() {
    renderBeranda();
    tampil('v-beranda');
    const qs = new URLSearchParams(location.search);
    const k = qs.get('k') || qs.get('kode');
    if (k) { $('#in-kode').value = k.toUpperCase().slice(0, 5); mulaiDariKode(k); return; }
    const h = location.hash.match(/^#d=(.+)$/);
    if (h) {
      try {
        const d = await bacaData(h[1]);
        const pk = rapikanPaket(d.judul, d);
        if (pk.kalimat.length) mulaiMain(pk);
      } catch (e) { toast('Tautan paket tidak bisa dibaca.', 3500); }
    }
  })();
})();
