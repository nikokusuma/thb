/* Lab Blok — aplikasi utama: akun, peta belajar, ruang kerja, pemeriksa misi, catatan progres, panel guru. */
(function () {
'use strict';
const VERSI = '1.0.0';
const $ = s => document.querySelector(s);
const $$ = s => Array.from(document.querySelectorAll(s));
const esc = s => String(s === undefined || s === null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const MEDIA = 'lib/blockly/media/';
const ITEMS = LB.semuaItem();
const ITEM = {}; ITEMS.forEach(i => { ITEM[i.id] = i; });
const PAKET = {}; LB.KURIKULUM.forEach(p => { PAKET[p.id] = p; });

/* ---------- penyimpanan lokal ---------- */
const simpanLokal = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { } };
const bacaLokal = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } };

/* ---------- status aplikasi ---------- */
const S = {
  sesi: null,          // {mode:'akun'|'coba', username, pin, nama, kelas}
  progres: {},         // {item: {b, p, t}}
  atur: { pendaftaran: 'buka', buka_semua: 'tidak' },
  item: null, paket: null,
  guru: null
};
function kunciU() { return S.sesi ? (S.sesi.mode === 'coba' ? 'coba' : 'u:' + S.sesi.username) : 'anon'; }

/* ---------- Supabase ---------- */
async function rpc(fn, args) {
  const c = window.LB_CONFIG || {};
  if (!c.url || !c.key) { const e = new Error('Database belum diatur.'); e.kode = 'tanpa-db'; throw e; }
  const h = { apikey: c.key, 'Content-Type': 'application/json' };
  if (/^eyJ/.test(c.key)) h.Authorization = 'Bearer ' + c.key;
  const ctl = window.AbortController ? new AbortController() : null;
  const tm = setTimeout(() => ctl && ctl.abort(), 20000);
  let r;
  try {
    r = await fetch(c.url.replace(/\/$/, '') + '/rest/v1/rpc/' + fn, { method: 'POST', headers: h, body: JSON.stringify(args || {}), signal: ctl ? ctl.signal : undefined });
  } catch (e) { const x = new Error('Tidak tersambung ke internet / server.'); x.kode = 'jaringan'; throw x; }
  finally { clearTimeout(tm); }
  if (!r.ok) {
    const t = await r.text().catch(() => '');
    const x = new Error(r.status === 404 || /PGRST202|Could not find the function/.test(t) ? 'Database Lab Blok belum disiapkan. Pakai Mode Coba dulu, atau minta guru menjalankan supabase.sql.' : 'Server menolak permintaan (' + r.status + ').');
    x.kode = r.status === 404 ? 'db-belum' : 'http'; throw x;
  }
  return r.json();
}

/* antrean simpan (bila koneksi putus) */
function antrean() { return bacaLokal('lb:antrean:' + kunciU(), []); }
async function kirimAntrean() {
  if (!S.sesi || S.sesi.mode !== 'akun') return;
  let q = antrean();
  while (q.length) {
    const a = q[0];
    try {
      const r = await rpc('lb_simpan', { p_username: S.sesi.username, p_pin: S.sesi.pin, p_item: a.item, p_bintang: a.bintang, p_coba: a.coba, p_kode: a.kode });
      if (!r.ok && /PIN|Username/.test(r.pesan || '')) break;
      q.shift(); simpanLokal('lb:antrean:' + kunciU(), q);
    } catch (e) { break; }
  }
  tandaSinkron();
}
function tandaSinkron() {
  const n = S.sesi && S.sesi.mode === 'akun' ? antrean().length : 0;
  const t = $('#tanda-sinkron');
  if (!t) return;
  t.hidden = !n;
  t.textContent = n ? `⏳ ${n} belum tersimpan ke server` : '';
}
async function simpanServer(item, bintang, coba, kode) {
  if (!S.sesi) return;
  if (S.sesi.mode !== 'akun') return;
  const q = antrean();
  // gabungkan dengan antrean draf untuk item yang sama
  const terakhir = q[q.length - 1];
  if (terakhir && terakhir.item === item && !coba && !bintang && !terakhir.bintang && !terakhir.coba) q[q.length - 1] = { item, bintang, coba, kode };
  else q.push({ item, bintang, coba, kode });
  simpanLokal('lb:antrean:' + kunciU(), q);
  await kirimAntrean();
}

/* ---------- progres ---------- */
function muatProgresServer(list) {
  const p = {};
  (list || []).forEach(x => { p[x.item] = { b: x.b, p: x.p, t: x.t }; });
  // gabungkan hasil lokal yang belum terkirim
  const lokal = bacaLokal('lb:progres:' + kunciU(), {});
  for (const k in lokal) {
    if (!p[k]) p[k] = lokal[k];
    else { p[k].b = Math.max(p[k].b || 0, lokal[k].b || 0); p[k].p = Math.max(p[k].p || 0, lokal[k].p || 0); p[k].t = p[k].t || lokal[k].t; }
  }
  S.progres = p;
  simpanLokal('lb:progres:' + kunciU(), p);
}
function simpanProgres() { simpanLokal('lb:progres:' + kunciU(), S.progres); }
const lulus = id => !!(S.progres[id] && S.progres[id].b > 0);
const bintangItem = id => (S.progres[id] && S.progres[id].b) || 0;
const bukaSemua = () => (S.sesi && S.sesi.mode === 'coba') || S.atur.buka_semua === 'ya';
function paketDikuasai(pid) { return PAKET[pid].item.filter(i => i.jenis === 'uji').every(i => lulus(i.id)); }
function paketTerbuka(pk) { return bukaSemua() || !pk.syarat || paketDikuasai(pk.syarat); }
function itemTerbuka(it) {
  if (bukaSemua()) return true;
  const pk = PAKET[it.paket];
  if (!paketTerbuka(pk)) return false;
  if (it.syarat && !paketDikuasai(it.syarat)) return false;
  const pel = pk.item.filter(i => i.jenis === 'pelajaran');
  if (it.jenis === 'pelajaran') { const i = pel.indexOf(it); return i <= 0 || lulus(pel[i - 1].id); }
  return pel.filter(p => !p.syarat || p.syarat === it.syarat).every(p => lulus(p.id));
}
function alasanTerkunci(it) {
  const pk = PAKET[it.paket];
  if (!paketTerbuka(pk)) return `Kuasai dulu ${PAKET[pk.syarat].nama} (selesaikan semua Misi Ujinya).`;
  if (it.syarat && !paketDikuasai(it.syarat)) return `Pelajaran ini butuh ${PAKET[it.syarat].nama}.`;
  if (it.jenis === 'pelajaran') return 'Selesaikan pelajaran sebelumnya dulu.';
  return 'Selesaikan semua pelajaran di paket ini dulu.';
}
function ringkasPaket(pk) {
  const pel = pk.item.filter(i => i.jenis === 'pelajaran'), uji = pk.item.filter(i => i.jenis === 'uji');
  return { pel: pel.length, pelLulus: pel.filter(i => lulus(i.id)).length, uji: uji.length, ujiLulus: uji.filter(i => lulus(i.id)).length,
    bintang: pk.item.reduce((s, i) => s + bintangItem(i.id), 0), maks: pk.item.length * 3 };
}
function totalBintang() { return ITEMS.reduce((s, i) => s + bintangItem(i.id), 0); }

/* ---------- antarmuka umum ---------- */
function toast(t, jenis) {
  const el = $('#toast');
  el.textContent = t; el.className = 'tampil ' + (jenis || '');
  clearTimeout(toast.tm); toast.tm = setTimeout(() => { el.className = ''; }, 3200);
}
const modalStack = [];
function modal(html, opsi) {
  opsi = opsi || {};
  const latar = document.createElement('div');
  latar.className = 'modal-latar';
  latar.innerHTML = `<div class="modal ${opsi.kelas || ''}" role="dialog" aria-modal="true">${opsi.tutup === false ? '' : '<button class="modal-x" aria-label="Tutup">✕</button>'}${html}</div>`;
  document.body.appendChild(latar);
  const m = latar.firstChild;
  const tutup = () => {
    if (!latar.parentNode) return;
    (m._ws || []).forEach(w => { try { w.dispose(); } catch (e) { } });
    latar.remove();
    const i = modalStack.indexOf(tutup); if (i >= 0) modalStack.splice(i, 1);
    if (opsi.saatTutup) opsi.saatTutup();
  };
  modalStack.push(tutup);
  const x = m.querySelector('.modal-x'); if (x) x.onclick = tutup;
  if (opsi.tutup !== false) latar.addEventListener('mousedown', e => { if (e.target === latar) tutup(); });
  m.tutup = tutup;
  return m;
}
document.addEventListener('keydown', e => { if (e.key === 'Escape' && modalStack.length) modalStack[modalStack.length - 1](); });
function konfirmasi(pesan, ya, tidak) {
  return new Promise(res => {
    const m = modal(`<h3>${pesan}</h3><div class="tombol-baris"><button class="tb abu" data-v="0">${tidak || 'Batal'}</button><button class="tb biru" data-v="1">${ya || 'Ya'}</button></div>`, { saatTutup: () => res(false) });
    m.querySelectorAll('[data-v]').forEach(b => b.onclick = () => { const v = b.dataset.v === '1'; m.tutup(); res(v); });
  });
}
function tanyaTeks(judul, awal, ket) {
  return new Promise(res => {
    let selesai = false;
    const m = modal(`<h3>${esc(judul)}</h3>${ket ? `<p class="kecil">${ket}</p>` : ''}<form><input class="isian" maxlength="40" value="${esc(awal || '')}"><div class="tombol-baris"><button type="button" class="tb abu" data-batal>Batal</button><button class="tb biru">OK</button></div></form>`, { saatTutup: () => { if (!selesai) res(null); } });
    const inp = m.querySelector('input'); setTimeout(() => { inp.focus(); inp.select(); }, 30);
    m.querySelector('[data-batal]').onclick = () => m.tutup();
    m.querySelector('form').onsubmit = e => { e.preventDefault(); selesai = true; m.tutup(); res(inp.value); };
  });
}
function tampilLayar(id) {
  $$('.layar').forEach(l => l.classList.toggle('aktif', l.id === id));
  document.body.dataset.layar = id;
  window.scrollTo(0, 0);
  perbaruiAtas();
  if (id === 'l-kerja') setTimeout(ukurKerja, 30);
}
function perbaruiAtas() {
  const s = S.sesi;
  $('#atas-user').hidden = !s;
  if (s) {
    $('#atas-nama').textContent = s.mode === 'coba' ? 'Mode Coba' : s.nama;
    $('#atas-kelas').textContent = s.mode === 'coba' ? 'progres di perangkat ini' : 'Kelas ' + s.kelas;
    $('#atas-bintang').textContent = '⭐ ' + totalBintang();
  }
  tandaSinkron();
}

/* ---------- MASUK / DAFTAR ---------- */
function gambarMaskot() {
  $$('canvas.maskot').forEach(c => {
    const ctx = c.getContext('2d'); const s = c.width / 80;
    ctx.clearRect(0, 0, c.width, c.height);
    ctx.save(); ctx.translate(c.width / 2, c.height / 2 + 4 * s);
    LB.gambarBito(ctx, Number(c.dataset.kostum || 3), s * 1.4); ctx.restore();
  });
}
function siapMasuk() {
  $$('.tab-masuk button').forEach(b => b.onclick = () => {
    $$('.tab-masuk button').forEach(x => x.classList.toggle('aktif', x === b));
    $('#f-masuk').hidden = b.dataset.tab !== 'masuk'; $('#f-daftar').hidden = b.dataset.tab !== 'daftar';
    $('#pesan-masuk').textContent = '';
  });
  $('#f-masuk').onsubmit = async e => {
    e.preventDefault();
    const u = $('#m-user').value.trim().toLowerCase(), p = $('#m-pin').value.trim();
    if (!u || !/^\d{4}$/.test(p)) return pesanMasuk('Isi username dan PIN 4 angka.');
    pesanMasuk('Memeriksa…', 'info');
    try {
      const r = await rpc('lb_masuk', { p_username: u, p_pin: p });
      if (!r.ok) return pesanMasuk(r.pesan);
      masukBerhasil(r, p);
    } catch (err) { pesanMasuk(err.message); }
  };
  $('#f-daftar').onsubmit = async e => {
    e.preventDefault();
    const n = $('#d-nama').value.trim(), k = $('#d-kelas').value.trim(), u = $('#d-user').value.trim().toLowerCase(), p = $('#d-pin').value.trim(), p2 = $('#d-pin2').value.trim();
    if (!n || !k) return pesanMasuk('Isi nama dan kelas.');
    if (!/^[a-z0-9_.]{3,20}$/.test(u)) return pesanMasuk('Username 3–20 karakter: huruf kecil, angka, titik, atau garis bawah (tanpa spasi).');
    if (!/^\d{4}$/.test(p)) return pesanMasuk('PIN harus 4 angka.');
    if (p !== p2) return pesanMasuk('Kedua PIN tidak sama.');
    pesanMasuk('Mendaftarkan…', 'info');
    try {
      const r = await rpc('lb_daftar', { p_username: u, p_pin: p, p_nama: n, p_kelas: k });
      if (!r.ok) return pesanMasuk(r.pesan);
      masukBerhasil(r, p);
      toast('Akun dibuat. Ingat username dan PIN-mu!', 'ok');
    } catch (err) { pesanMasuk(err.message); }
  };
  $('#b-coba').onclick = () => {
    S.sesi = { mode: 'coba', nama: 'Mode Coba' };
    try { sessionStorage.setItem('lb:sesi', JSON.stringify(S.sesi)); } catch (e) { }
    S.progres = bacaLokal('lb:progres:coba', {});
    bukaPeta();
  };
  $('#b-guru').onclick = () => bukaGuruMasuk();
  $$('.pin-only').forEach(i => i.addEventListener('input', () => { i.value = i.value.replace(/\D/g, '').slice(0, 4); }));
  $('#d-user').addEventListener('input', e => { e.target.value = e.target.value.toLowerCase().replace(/\s/g, ''); });
}
function pesanMasuk(t, jenis) { const el = $('#pesan-masuk'); el.textContent = t; el.className = 'pesan ' + (jenis || 'galat'); }
function masukBerhasil(r, pin) {
  S.sesi = { mode: 'akun', username: r.siswa.username, nama: r.siswa.nama, kelas: r.siswa.kelas, pin };
  try { sessionStorage.setItem('lb:sesi', JSON.stringify(S.sesi)); } catch (e) { }
  S.atur = r.atur || S.atur;
  muatProgresServer(r.progres);
  $('#m-pin').value = ''; $('#d-pin').value = ''; $('#d-pin2').value = '';
  pesanMasuk('', 'info');
  kirimAntrean();
  bukaPeta();
}
function keluar() {
  simpanDrafSekarang();
  hentikanJalan();
  S.sesi = null; S.progres = {};
  try { sessionStorage.removeItem('lb:sesi'); } catch (e) { }
  const tm = document.querySelector('.tab-masuk button[data-tab=masuk]'); if (tm) tm.click();
  tampilLayar('l-masuk');
}

/* ---------- PETA BELAJAR ---------- */
function bukaPeta() {
  hentikanJalan();
  const el = $('#peta-paket');
  el.innerHTML = LB.KURIKULUM.map(pk => {
    const r = ringkasPaket(pk), buka = paketTerbuka(pk), kuasai = paketDikuasai(pk.id);
    const persen = Math.round(100 * (r.pelLulus + r.ujiLulus) / (r.pel + r.uji));
    return `<button class="kartu-paket warna-${pk.warna} ${buka ? '' : 'terkunci'}" data-paket="${pk.id}">
      <div class="kp-ikon">${buka ? pk.ikon : '🔒'}</div>
      <div class="kp-isi">
        <div class="kp-nama">${esc(pk.nama)} ${kuasai ? '<span class="lencana">🏆 Dikuasai</span>' : ''}</div>
        <div class="kp-desk">${esc(pk.deskripsi)}</div>
        <div class="batang"><span style="width:${persen}%"></span></div>
        <div class="kp-info">📘 ${r.pelLulus}/${r.pel} pelajaran · 🎯 Misi Uji ${r.ujiLulus}/${r.uji} · ⭐ ${r.bintang}/${r.maks}</div>
        ${buka ? '' : `<div class="kp-kunci">Terbuka setelah ${esc(PAKET[pk.syarat].nama)} dikuasai</div>`}
      </div></button>`;
  }).join('');
  el.querySelectorAll('[data-paket]').forEach(b => b.onclick = () => {
    const pk = PAKET[b.dataset.paket];
    if (!paketTerbuka(pk)) return toast(`Kuasai dulu ${PAKET[pk.syarat].nama}: selesaikan semua Misi Ujinya.`);
    bukaPaket(pk.id);
  });
  const nama = S.sesi.mode === 'coba' ? 'Penjelajah' : S.sesi.nama.split(' ')[0];
  $('#peta-sapa').textContent = `Halo, ${nama}!`;
  const lanjut = ITEMS.find(i => itemTerbuka(i) && !lulus(i.id) && i.paket !== 'debug') || ITEMS.find(i => itemTerbuka(i) && !lulus(i.id));
  $('#peta-lanjut').innerHTML = lanjut ? `<button class="tb besar kuning" id="b-lanjut">▶ Lanjutkan: ${esc(lanjut.judul)}</button>` : '<p>🎉 Semua misi yang terbuka sudah selesai. Hebat!</p>';
  if (lanjut) $('#b-lanjut').onclick = () => bukaItem(lanjut.id);
  $('#peta-coba').hidden = !(S.sesi.mode === 'coba');
  tampilLayar('l-peta');
}
function bukaPaket(pid) {
  hentikanJalan();
  const pk = PAKET[pid]; S.paket = pk;
  const r = ringkasPaket(pk);
  $('#paket-kepala').className = 'paket-kepala warna-' + pk.warna;
  $('#paket-kepala').innerHTML = `<div class="pk-ikon">${pk.ikon}</div><div><h2>${esc(pk.nama)}</h2><p>${esc(pk.deskripsi)}</p>
    <div class="kp-info">📘 ${r.pelLulus}/${r.pel} pelajaran · 🎯 Misi Uji ${r.ujiLulus}/${r.uji} · ⭐ ${r.bintang}/${r.maks} ${paketDikuasai(pid) ? ' · <b>🏆 Dikuasai</b>' : ''}</div></div>`;
  const pel = pk.item.filter(i => i.jenis === 'pelajaran'), uji = pk.item.filter(i => i.jenis === 'uji');
  const kartu = (it, n) => {
    const buka = itemTerbuka(it), b = bintangItem(it.id), pr = S.progres[it.id];
    const status = b ? 'selesai' : (buka ? 'terbuka' : 'terkunci');
    return `<button class="kartu-item ${status} ${it.jenis}" data-item="${it.id}">
      <div class="ki-no">${!buka ? '🔒' : it.jenis === 'uji' ? '🎯' : n}</div>
      <div class="ki-isi"><div class="ki-judul">${esc(it.judul.replace(/^Misi Uji( Detektif)?: /, ''))}</div>
      <div class="ki-ringkas">${it.jenis === 'uji' ? 'Misi Uji · tanpa petunjuk' : esc(it.ringkas || '')}${it.syarat ? ` · butuh ${esc(PAKET[it.syarat].nama)}` : ''}</div></div>
      <div class="ki-bintang">${[1, 2, 3].map(i => `<span class="${i <= b ? 'isi' : ''}">★</span>`).join('')}${pr && pr.p && !b ? `<small>${pr.p}× coba</small>` : ''}</div>
    </button>`;
  };
  $('#paket-pelajaran').innerHTML = pel.map((it, i) => kartu(it, i + 1)).join('');
  $('#paket-uji').innerHTML = uji.map(it => kartu(it)).join('');
  $('#paket-uji-ket').textContent = pid === 'debug' ? 'Perbaiki program rusak tanpa petunjuk. Lulus semua = paket dikuasai.' : 'Kerjakan tanpa petunjuk. Lulus semua Misi Uji = paket dikuasai dan paket berikutnya terbuka.';
  $$('#l-paket [data-item]').forEach(b => b.onclick = () => {
    const it = ITEM[b.dataset.item];
    if (!itemTerbuka(it)) return toast(alasanTerkunci(it));
    bukaItem(it.id);
  });
  tampilLayar('l-paket');
}

/* ---------- RUANG KERJA ---------- */
let ws = null, panggung = null, P = null;
let modeKerja = 'misi';      // 'misi' | 'bebas'
let duniaBebas = 'kosong';
let percobaanSesi = 0, petunjukDibuka = 0;

function siapRuangKerja() {
  ws = Blockly.inject('blockly', {
    toolbox: LB.toolbox('awal'), renderer: 'zelos', theme: LB.TEMA, media: MEDIA,
    zoom: { controls: true, wheel: false, startScale: 0.8, maxScale: 2, minScale: 0.4, scaleSpeed: 1.15, pinch: true },
    move: { scrollbars: true, drag: true, wheel: true },
    trashcan: true, sounds: true,
    grid: { spacing: 40, length: 2, colour: '#E1E6F0', snap: false }
  });
  ws.registerToolboxCategoryCallback('LB_VARIABEL', LB.flyoutVariabel);
  ws.registerToolboxCategoryCallback('LB_DAFTAR', LB.flyoutDaftar);
  ws.registerToolboxCategoryCallback('LB_BLOKSAYA', LB.flyoutBlokSaya);
  ws.registerButtonCallback('LB_BUAT_VAR', b => buatVariabel(''));
  ws.registerButtonCallback('LB_BUAT_DAFTAR', b => buatVariabel('daftar'));
  ws.registerButtonCallback('LB_BUAT_BLOK', () => buatBlokSaya());
  ws.addChangeListener(e => {
    if (e.isUiEvent) return;
    if (ws.isDragging && ws.isDragging()) return;
    jadwalDraf();
    perbaruiJumlah();
  });
  panggung = new LB.Panggung($('#kanvas'));
  P = new Pengendali();
  window.addEventListener('resize', ukurKerja);
  $('#kanvas').addEventListener('mousemove', e => { const p = panggung.dariLayar(e.clientX, e.clientY); $('#info-tetikus').textContent = `🖱 x: ${p.x}  y: ${p.y}`; });
  $('#kanvas').addEventListener('mouseleave', () => { $('#info-tetikus').textContent = '🖱 x: –  y: –'; });
  $('#kanvas').addEventListener('click', e => {
    $('#kanvas').focus();
    const p = panggung.dariLayar(e.clientX, e.clientY);
    const j = P.jalan; const r = j ? j.r : null;
    const rx = r ? r.x : (P.duniaAwal().robot || {}).x || 0, ry = r ? r.y : (P.duniaAwal().robot || {}).y || 0;
    if (Math.hypot(p.x - rx, p.y - ry) < 26) P.klikRobot();
  });
  $('#b-jalan').onclick = () => { LB.audio(); P.jalankan(); };
  $('#b-henti').onclick = () => P.hentikan();
  $('#b-langkah').onclick = () => P.langkah();
  $('#sel-cepat').onchange = e => { P.kecepatan = e.target.value; if (P.jalan) P.jalan.kecepatan = P.kecepatan; perbaruiKontrol(); };
  $('#b-reset-panggung').onclick = () => { P.hentikan(); P.jalan = null; P.render(); };
  $('#f-tanya').onsubmit = e => { e.preventDefault(); if (P.jalan) P.jalan.jawab($('#i-tanya').value); $('#i-tanya').value = ''; };
  $('#k-kembali').onclick = () => { simpanDrafSekarang(); if (modeKerja === 'bebas') bukaPeta(); else bukaPaket(S.item.paket); };
  $('#k-materi').onclick = () => bukaMateri(S.item);
  $('#k-petunjuk').onclick = () => bukaPetunjuk();
  $('#k-ulang').onclick = async () => {
    if (!(await konfirmasi('Kembalikan kode ke awal? Susunan blokmu sekarang akan hilang.', 'Ya, kembalikan'))) return;
    muatKode(modeKerja === 'bebas' ? null : (S.item.awal ? S.item.awal() : null));
    P.reset(); jadwalDraf();
  };
  $('#sel-dunia').onchange = e => { duniaBebas = e.target.value; P.hentikan(); P.jalan = null; P.render(); jadwalDraf(); };
  $('#b-periksa').onclick = () => periksaMisi();
  document.addEventListener('keydown', e => {
    if (document.body.dataset.layar !== 'l-kerja' || modalStack.length) return;
    const t = e.target, tag = (t.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select' || t.isContentEditable) return;
    if (t.closest && t.closest('.blocklyWidgetDiv, .blocklyDropDownDiv')) return;
    const k = kunciDari(e); if (!k) return;
    const adaPendengar = P.punyaPemicuTombol(k);
    if (adaPendengar && (k === 'spasi' || ['atas', 'bawah', 'kiri', 'kanan'].includes(k))) e.preventDefault();
    if (!e.repeat) P.tekan(k);
  });
  document.addEventListener('keyup', e => { const k = kunciDari(e); if (k && P.jalan) P.jalan.lepas(k); });
  Blockly.dialog.setPrompt((pesan, awal, cb) => { tanyaTeks(pesan, awal).then(v => cb(v)); });
  Blockly.dialog.setAlert((pesan, cb) => { const m = modal(`<h3>${esc(pesan)}</h3><div class="tombol-baris"><button class="tb biru">OK</button></div>`, { saatTutup: () => cb && cb() }); m.querySelector('.tb').onclick = () => m.tutup(); });
  Blockly.dialog.setConfirm((pesan, cb) => { konfirmasi(esc(pesan), 'Ya').then(v => cb(v)); });
}
function kunciDari(e) {
  const m = { ' ': 'spasi', Spacebar: 'spasi', ArrowUp: 'atas', ArrowDown: 'bawah', ArrowLeft: 'kiri', ArrowRight: 'kanan' };
  if (m[e.key]) return m[e.key];
  if (e.ctrlKey || e.metaKey || e.altKey) return null;
  if (/^[a-z0-9]$/i.test(e.key)) return e.key.toLowerCase();
  return null;
}
function ukurKerja() {
  if (!ws) return;
  Blockly.svgResize(ws);
  panggung.ukur(); P.render();
}
async function buatVariabel(tipe) {
  const nama = await tanyaTeks(tipe === 'daftar' ? 'Nama daftar baru:' : 'Nama variabel baru:', '', tipe === 'daftar' ? 'Contoh: belanja, nilai' : 'Contoh: skor, langkah, nyawa');
  if (!nama || !nama.trim()) return;
  const n = nama.trim();
  const ada = LB.varsOfType(ws, tipe).some(v => v.getName().toLowerCase() === n.toLowerCase());
  if (ada) return toast(`“${n}” sudah ada.`);
  if (ws.getVariableMap) ws.getVariableMap().createVariable(n, tipe); else ws.createVariable(n, tipe);
  ws.refreshToolboxSelection();
}
function buatBlokSaya() {
  const m = modal(`<h3>🧩 Buat Blok Baru</h3>
    <form class="form-kolom"><label>Nama blok<input class="isian" name="nama" maxlength="30" placeholder="misalnya: persegi" required></label>
    <label>Nama masukan <small>(boleh kosong; pisahkan dengan koma jika lebih dari satu)</small><input class="isian" name="masukan" maxlength="60" placeholder="misalnya: ukuran"></label>
    <div class="tombol-baris"><button type="button" class="tb abu" data-batal>Batal</button><button class="tb biru">Buat</button></div></form>`);
  const f = m.querySelector('form');
  setTimeout(() => f.nama.focus(), 30);
  m.querySelector('[data-batal]').onclick = () => m.tutup();
  f.onsubmit = e => {
    e.preventDefault();
    const nama = f.nama.value.trim().replace(/\s+/g, ' ');
    if (!nama) return;
    if (ws.getTopBlocks(false).some(b => b.type === 'procedures_defnoreturn' && b.getFieldValue('NAME').toLowerCase() === nama.toLowerCase())) return toast('Nama blok sudah dipakai.');
    const params = f.masukan.value.split(',').map(s => s.trim()).filter(Boolean).filter((v, i, a) => a.indexOf(v) === i).slice(0, 5);
    const vm = ws.getMetricsManager ? ws.getMetricsManager().getViewMetrics(true) : { left: 0, top: 0 };
    const extra = { params: params.map(p => {
      const ada = LB.varsOfType(ws, '').find(v => v.getName() === p);
      const v = ada || (ws.getVariableMap ? ws.getVariableMap().createVariable(p, '') : ws.createVariable(p, ''));
      return { name: p, id: v.getId() };
    }) };
    Blockly.serialization.blocks.append({ type: 'procedures_defnoreturn', x: vm.left + 40, y: vm.top + 40, fields: { NAME: nama }, extraState: extra }, ws);
    m.tutup();
    ws.refreshToolboxSelection();
    toast('Blok dibuat. Susun perintahnya di bawah “definisikan”.', 'ok');
  };
}

function muatKode(json) {
  Blockly.Events.disable();
  try {
    ws.clear();
    if (json) Blockly.serialization.workspaces.load(json, ws);
  } catch (e) { console.warn(e); ws.clear(); }
  finally { Blockly.Events.enable(); }
  if (ws.clearUndo) ws.clearUndo();
  setTimeout(() => { ws.scrollCenter && ws.getTopBlocks(false).length ? ws.scroll(20, 20) : null; perbaruiJumlah(); }, 20);
}
function kodeSekarang() { return Blockly.serialization.workspaces.save(ws); }
const kunciDraf = id => 'lb:kode:' + kunciU() + ':' + id;
let tmDraf = null, drafKotor = false, tmServer = null;
function jadwalDraf() {
  drafKotor = true;
  clearTimeout(tmDraf);
  tmDraf = setTimeout(() => {
    const id = modeKerja === 'bebas' ? 'bebas' : S.item && S.item.id;
    if (!id) return;
    simpanLokal(kunciDraf(id), { kode: kodeSekarang(), dunia: modeKerja === 'bebas' ? duniaBebas : undefined, w: Date.now() });
  }, 700);
  clearTimeout(tmServer);
  tmServer = setTimeout(() => simpanDrafSekarang(), 60000);
}
function simpanDrafSekarang() {
  if (!drafKotor || !ws) return;
  const id = modeKerja === 'bebas' ? 'bebas' : S.item && S.item.id;
  if (!id || document.body.dataset.layar !== 'l-kerja') return;
  drafKotor = false;
  clearTimeout(tmServer);
  const kode = kodeSekarang();
  if (modeKerja === 'bebas') kode.dunia = duniaBebas;
  simpanLokal(kunciDraf(id), { kode, dunia: modeKerja === 'bebas' ? duniaBebas : undefined, w: Date.now() });
  simpanServer(id, 0, 0, kode);
}
window.addEventListener('beforeunload', () => { try { simpanDrafSekarang(); } catch (e) { } });
document.addEventListener('visibilitychange', () => { if (document.hidden) simpanDrafSekarang(); });

async function ambilKodeTersimpan(id) {
  const lokal = bacaLokal(kunciDraf(id), null);
  if (lokal && lokal.kode) return lokal;
  if (S.sesi && S.sesi.mode === 'akun') {
    try {
      const r = await rpc('lb_kode', { p_username: S.sesi.username, p_pin: S.sesi.pin, p_item: id });
      if (r.ok && r.kode) return { kode: r.kode, dunia: r.kode.dunia };
    } catch (e) { }
  }
  return null;
}

async function bukaItem(id) {
  const it = ITEM[id]; if (!it) return;
  simpanDrafSekarang();
  modeKerja = 'misi'; S.item = it; percobaanSesi = 0; petunjukDibuka = 0;
  document.body.classList.remove('mode-bebas');
  const pk = PAKET[it.paket];
  $('#k-badge').textContent = it.jenis === 'uji' ? '🎯 Misi Uji' : (it.debug ? '🔍 Detektif' : '📘 Pelajaran');
  $('#k-badge').className = 'badge warna-' + pk.warna;
  $('#k-nama').textContent = it.judul.replace(/^Misi Uji( Detektif)?: /, '');
  $('#k-materi').hidden = !it.materi;
  $('#k-petunjuk').hidden = it.jenis === 'uji' || !it.petunjuk;
  $('#k-ulang').textContent = it.awal ? '↺ Program awal' : '↺ Kosongkan';
  ws.updateToolbox(LB.toolbox(it.tingkat || 'akhir'));
  tampilLayar('l-kerja');
  const tersimpan = await ambilKodeTersimpan(id);
  muatKode(tersimpan ? tersimpan.kode : (it.awal ? it.awal() : null));
  drafKotor = false;
  P.siapkan();
  renderTugas();
  setTimeout(ukurKerja, 50);
  if (it.materi && !lulus(id) && !(S.progres[id] && S.progres[id].p)) bukaMateri(it);
}
async function bukaBebas() {
  simpanDrafSekarang();
  modeKerja = 'bebas';
  S.item = { id: 'bebas', judul: 'Proyek Bebas', tingkat: 'akhir' };
  document.body.classList.add('mode-bebas');
  $('#k-badge').textContent = '🎨 Proyek Bebas'; $('#k-badge').className = 'badge warna-ungu';
  $('#k-nama').textContent = 'Berkreasi sesukamu';
  $('#k-materi').hidden = true; $('#k-petunjuk').hidden = true;
  $('#k-ulang').textContent = '↺ Kosongkan';
  ws.updateToolbox(LB.toolbox('akhir'));
  tampilLayar('l-kerja');
  const t = await ambilKodeTersimpan('bebas');
  duniaBebas = (t && t.dunia) || 'kosong';
  $('#sel-dunia').value = duniaBebas;
  muatKode(t ? t.kode : null);
  drafKotor = false;
  P.siapkan();
  renderTugas();
  setTimeout(ukurKerja, 50);
}

function perbaruiJumlah() {
  if (!ws) return;
  const n = ws.getAllBlocks(false).filter(b => !b.isShadow()).length;
  const it = S.item;
  $('#jumlah-blok').innerHTML = `🧱 ${n} blok${modeKerja === 'misi' && it && it.maksBlok ? ` <span class="${n <= it.maksBlok ? 'hemat' : ''}">(⭐ hemat ≤ ${it.maksBlok})</span>` : ''}`;
}

function renderTugas() {
  const el = $('#k-tugas');
  if (modeKerja === 'bebas') {
    el.innerHTML = `<h3>🎨 Proyek Bebas</h3><p>Semua blok terbuka. Buat animasi, gambar, game kecil, atau cerita bersama Bito. Programmu tersimpan otomatis.</p>
      <p class="kecil">Ide: gambar pola bintang dengan perulangan bersarang · game kejar bintang dengan tombol panah · kuis tanya-jawab · musik dengan blok nada.</p>
      <div id="peringatan"></div>`;
    return;
  }
  const it = S.item, pr = S.progres[it.id], b = bintangItem(it.id);
  el.innerHTML = `
    <div class="tugas-kepala"><h3>${it.jenis === 'uji' ? '🎯 Misi' : '✏️ Tugas'}</h3><div class="ki-bintang besar">${[1, 2, 3].map(i => `<span class="${i <= b ? 'isi' : ''}">★</span>`).join('')}</div></div>
    <p class="tugas-teks">${it.tugas}</p>
    <ul class="target">${(it.target || []).map(t => `<li>${esc(t)}</li>`).join('')}</ul>
    ${it.uji && it.uji.length > 1 ? `<p class="kecil">🔎 Saat diperiksa, programmu diuji dengan ${it.uji.length} kasus berbeda${it.uji.some(u => u.masukan) ? ' (jawaban berbeda-beda)' : ''}.</p>` : ''}
    <div id="peringatan"></div>
    <button class="tb besar hijau lebar" id="b-periksa2">✔ Periksa Misi</button>
    <div id="hasil-periksa"></div>
    <p class="kecil abu-teks">${pr && pr.p ? `Percobaan: ${pr.p}× ` : ''}${b ? '· sudah lulus ✓' : ''}</p>`;
  $('#b-periksa2').onclick = () => periksaMisi();
  perbaruiJumlah();
}

/* ----- pengendali panggung (jalankan program terlihat) ----- */
class Pengendali {
  constructor() {
    this.jalan = null; this.kecepatan = 'normal'; this.V = {}; this.D = {};
    this.terakhirSorot = ''; this.loopAktif = false; this.akumulasi = 0; this.waktuLalu = 0;
  }
  duniaAwal() {
    if (modeKerja === 'bebas') return LB.DUNIA_BEBAS[duniaBebas] || LB.DUNIA_BEBAS.kosong;
    const it = S.item; return Object.assign({}, it.dunia || {}, (it.uji && it.uji[0] && it.uji[0].dunia) || {});
  }
  siapkan() { this.hentikan(); this.jalan = null; this.V = {}; this.D = {}; this.render(); perbaruiKontrol(); $('#peringatan') && ($('#peringatan').innerHTML = ''); }
  reset() { this.hentikan(); this.jalan = null; this.render(); }
  sinkronVar() {
    const namaV = LB.varsOfType(ws, '').map(v => v.getName()), namaD = LB.varsOfType(ws, 'daftar').map(v => v.getName());
    for (const k in this.V) if (namaV.indexOf(k) < 0) delete this.V[k];
    namaV.forEach(n => { if (!(n in this.V)) this.V[n] = 0; });
    for (const k in this.D) if (namaD.indexOf(k) < 0) delete this.D[k];
    namaD.forEach(n => { if (!Array.isArray(this.D[n])) this.D[n] = []; });
  }
  kompilasi() {
    const k = LB.kompilasi(ws);
    const pr = $('#peringatan');
    if (pr) pr.innerHTML = k.error ? `<div class="peringatan merah">⚠️ ${esc(k.error)}</div>` :
      (k.lepas ? `<div class="peringatan">⚠️ Ada ${k.lepas} tumpukan blok yang tidak tersambung ke blok pemicu (kuning). Blok itu tidak akan dijalankan.</div>` : '');
    return k;
  }
  mulai(opsi) {
    const k = this.kompilasi();
    if (k.error) return null;
    this.sinkronVar();
    const lanjut = opsi.lanjut;
    this.jalan = new LB.Jalan(Object.assign({ kompil: k, dunia: this.duniaAwal(), mode: 'tampil', V: this.V, D: this.D, kecepatan: this.kecepatan }, opsi));
    if (lanjut && modeKerja === 'bebas') {
      this.jalan.dunia = lanjut.dunia; this.jalan.r = lanjut.dunia.robot; this.jalan.api.r = this.jalan.r;
      this.jalan.segmen = lanjut.segmen; this.jalan.r.bicara = null;
    }
    this.mulaiLoop();
    return this.jalan;
  }
  jalankan() {
    const lama = this.jalan;
    if (lama) lama.hentikan();
    const j = this.mulai({ lanjut: modeKerja === 'bebas' ? lama : null });
    if (j && !j.threads.length && !j.adaPendengar) toast('Tidak ada blok “ketika 🏁 diklik”, jadi tidak ada yang dijalankan.');
  }
  tontonTes(tes) {
    if (this.jalan) this.jalan.hentikan();
    const dunia = Object.assign({}, S.item.dunia || {}, tes.dunia || {});
    const sv = {};
    this.mulai({ dunia, masukan: tes.masukan ? tes.masukan.slice() : undefined, tombol: tes.tombol });
    if (this.jalan && tes.masukan) this.jalan.masukanOtomatis = true;
    if (this.jalan && tes.durasi) this.jalan.durasi = tes.durasi + 0.5;
  }
  tekan(k) {
    if (!this.punyaPemicuTombol(k)) { if (this.jalan) this.jalan.keys.add(k); return; }
    if (!this.jalan || this.jalan.selesai) {
      const lama = this.jalan;
      const j = this.mulai({ bendera: false });
      if (j && lama) { j.dunia = lama.dunia; j.r = lama.dunia.robot; j.api.r = j.r; j.segmen = lama.segmen; }
    }
    if (this.jalan) this.jalan.tekan(k);
  }
  klikRobot() {
    const k = LB.kompilasi(ws);
    if (!k.skrip || !k.skrip.some(s => s.jenis === 'klik')) return;
    if (!this.jalan || this.jalan.selesai) {
      const lama = this.jalan;
      const j = this.mulai({ bendera: false });
      if (j && lama) { j.dunia = lama.dunia; j.r = lama.dunia.robot; j.api.r = j.r; j.segmen = lama.segmen; }
    }
    if (this.jalan) this.jalan.klikRobot();
  }
  punyaPemicuTombol(k) {
    return ws.getTopBlocks(false).some(b => b.type === 'lb_tombol' && b.getFieldValue('KUNCI') === k && b.isEnabled());
  }
  langkah() { if (this.jalan) this.jalan.langkahBerikut(); }
  hentikan() { if (this.jalan) this.jalan.hentikan(); this.bersihSorot(); perbaruiKontrol(); }
  bersihSorot() { if (ws && this.terakhirSorot) { ws.highlightBlock(null); this.terakhirSorot = ''; } }
  mulaiLoop() {
    if (this.loopAktif) return;
    this.loopAktif = true; this.waktuLalu = performance.now(); this.akumulasi = 0;
    const tick = now => {
      const j = this.jalan;
      if (!j || (j.selesai && !j.berubah)) { this.loopAktif = false; this.render(); this.bersihSorot(); perbaruiKontrol(); return; }
      this.akumulasi += Math.min(250, now - this.waktuLalu); this.waktuLalu = now;
      let n = 0;
      while (this.akumulasi >= 1000 / LB.FPS && n < 4) { j.frame(); this.akumulasi -= 1000 / LB.FPS; n++; }
      if (n === 4) this.akumulasi = 0;
      if (j.berubah) { this.render(); j.berubah = false; }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
  render() {
    if (!panggung) return;
    const j = this.jalan;
    panggung.render(j, j ? null : LB.salinDunia(this.duniaAwal()));
    const r = j ? j.r : LB.salinDunia(this.duniaAwal()).robot;
    $('#info-robot').textContent = `x: ${Math.round(r.x)}  y: ${Math.round(r.y)}  arah: ${Math.round(r.arah)}`;
    // pengamat variabel
    const V = j ? j.V : this.V, D = j ? j.D : this.D;
    const namaV = ws ? LB.varsOfType(ws, '').map(v => v.getName()) : [];
    const namaD = ws ? LB.varsOfType(ws, 'daftar').map(v => v.getName()) : [];
    let h = namaV.map(n => `<div class="pengamat-var"><span>${esc(n)}</span><b>${esc(LB.teks(V[n] === undefined ? 0 : V[n]))}</b></div>`).join('');
    h += namaD.map(n => `<div class="pengamat-daftar"><span>${esc(n)}</span><ol>${(D[n] || []).slice(0, 12).map(x => `<li>${esc(LB.teks(x))}</li>`).join('')}${(D[n] || []).length > 12 ? '<li>…</li>' : ''}</ol><small>panjang: ${(D[n] || []).length}</small></div>`).join('');
    const peng = $('#pengamat'); if (peng.innerHTML !== h) peng.innerHTML = h;
    // kotak tanya
    const tanya = j && j.menungguJawab && !j.masukanOtomatis;
    const f = $('#f-tanya');
    if (tanya && f.hidden) { f.hidden = false; setTimeout(() => $('#i-tanya').focus(), 20); }
    if (!tanya && !f.hidden) f.hidden = true;
    // sorot blok
    if (j && ws) {
      let sorot = '';
      if (!j.selesai) {
        if (j.kecepatan !== 'normal' && j.sorotId) sorot = j.sorotId;
        else sorot = j.threads.map(t => t.spek.id).join(',');
      }
      if (sorot !== this.terakhirSorot) {
        ws.highlightBlock(null);
        sorot.split(',').filter(Boolean).forEach(id => { try { ws.highlightBlock(id, true); } catch (e) { } });
        this.terakhirSorot = sorot;
      }
    }
    perbaruiKontrol();
  }
}
function perbaruiKontrol() {
  const j = P && P.jalan;
  const jalan = !!(j && !j.selesai && j.threads.length);
  $('#b-henti').disabled = !(j && !j.selesai);
  $('#b-langkah').hidden = !(P && P.kecepatan === 'langkah');
  $('#b-langkah').disabled = !(j && j.jeda);
  const st = $('#status-jalan');
  if (j && j.error) { st.textContent = '⚠️ ' + j.error; st.className = 'status merah'; }
  else if (jalan) { st.textContent = j.jeda ? '⏸ Menunggu tombol Langkah' : (j.menungguJawab ? '⌨️ Menunggu jawaban' : '▶ Berjalan…'); st.className = 'status hijau'; }
  else if (j && !j.selesai && j.adaPendengar) { st.textContent = '👂 Menunggu tombol/klik'; st.className = 'status'; }
  else if (j && j.selesai) { st.textContent = '■ Selesai'; st.className = 'status'; }
  else { st.textContent = ''; st.className = 'status'; }
}
function hentikanJalan() { if (P) P.hentikan(); }

/* ---------- materi ---------- */
function renderBlokMini(div, json, m) {
  const w = Blockly.inject(div, { readOnly: true, renderer: 'zelos', theme: LB.TEMA, media: MEDIA, move: { scrollbars: false, drag: false, wheel: false }, zoom: { controls: false, wheel: false, startScale: 0.75 } });
  Blockly.serialization.workspaces.load(json, w);
  const bb = w.getBlocksBoundingBox();
  const lebar = div.clientWidth || 500;
  const skala = Math.min(0.8, (lebar - 24) / Math.max(1, bb.right - bb.left));
  div.style.height = Math.ceil((bb.bottom - bb.top) * skala + 28) + 'px';
  Blockly.svgResize(w);
  w.setScale(skala);
  w.scroll(-bb.left * skala + 12, -bb.top * skala + 14);
  (m._ws = m._ws || []).push(w);
}
function bukaMateri(it) {
  if (!it || !it.materi) return;
  const pk = PAKET[it.paket];
  let html = `<div class="materi-kepala warna-${pk.warna}"><span>${pk.ikon} ${esc(pk.nama)}</span><h2>${esc(it.judul)}</h2></div><div class="materi-isi">`;
  const contoh = [];
  it.materi.forEach((s, i) => {
    if (s.h) html += `<h3>${s.h}</h3>`;
    if (s.p) html += `<p>${s.p}</p>`;
    if (s.daftar) html += `<ul>${s.daftar.map(x => `<li>${x}</li>`).join('')}</ul>`;
    if (s.tips) html += `<div class="tips">💡 ${s.tips}</div>`;
    if (s.contoh) { html += `<figure class="contoh"><div class="contoh-blok" data-c="${contoh.length}"></div>${s.ket ? `<figcaption>${s.ket}</figcaption>` : ''}</figure>`; contoh.push(s.contoh); }
    if (s.kuis) {
      html += `<div class="kuis" data-benar="${s.kuis.benar}"><div class="kuis-t">🤔 Cek pemahaman: ${s.kuis.tanya}</div>
        <div class="kuis-p">${s.kuis.pilihan.map((p, j) => `<button data-j="${j}">${p}</button>`).join('')}</div><div class="kuis-j" hidden>${s.kuis.jelas}</div></div>`;
    }
  });
  html += `</div><div class="tombol-baris"><button class="tb besar hijau" data-mulai>✏️ Mulai Latihan</button></div>`;
  const m = modal(html, { kelas: 'lebar materi' });
  m.querySelectorAll('.contoh-blok').forEach(div => { try { renderBlokMini(div, contoh[+div.dataset.c](), m); } catch (e) { console.warn(e); } });
  m.querySelectorAll('.kuis').forEach(k => k.querySelectorAll('button').forEach(b => b.onclick = () => {
    const ok = +b.dataset.j === +k.dataset.benar;
    k.querySelectorAll('button').forEach(x => { x.disabled = true; if (+x.dataset.j === +k.dataset.benar) x.classList.add('benar'); });
    if (!ok) b.classList.add('salah');
    k.querySelector('.kuis-j').hidden = false;
    k.querySelector('.kuis-j').insertAdjacentHTML('afterbegin', ok ? '<b>✅ Tepat! </b>' : '<b>Belum tepat. </b>');
    LB.bunyi(ok ? 'ding' : 'ups');
  }));
  m.querySelector('[data-mulai]').onclick = () => m.tutup();
}
function bukaPetunjuk() {
  const it = S.item; if (!it.petunjuk) return;
  const m = modal(`<h3>💡 Petunjuk</h3><div class="daftar-petunjuk"></div><div class="tombol-baris"><button class="tb kuning" data-lagi>Buka petunjuk berikutnya</button><button class="tb abu" data-ok>Tutup</button></div>`);
  const isi = m.querySelector('.daftar-petunjuk');
  const gambar = () => {
    isi.innerHTML = it.petunjuk.slice(0, Math.max(1, petunjukDibuka)).map((p, i) => `<div class="petunjuk"><b>${i + 1}.</b> ${p}</div>`).join('');
    m.querySelector('[data-lagi]').hidden = petunjukDibuka >= it.petunjuk.length;
  };
  if (!petunjukDibuka) petunjukDibuka = 1;
  gambar();
  m.querySelector('[data-lagi]').onclick = () => { petunjukDibuka++; gambar(); };
  m.querySelector('[data-ok]').onclick = () => m.tutup();
}

/* ---------- periksa misi ---------- */
function periksaMisi() {
  if (modeKerja !== 'misi') return;
  const it = S.item;
  P.hentikan();
  const k = P.kompilasi();
  const tombol = $('#b-periksa2'); if (tombol) { tombol.disabled = true; tombol.textContent = '⏳ Memeriksa…'; }
  setTimeout(() => {
    let h;
    try { h = LB.periksa(it, k, ws); } catch (e) { h = { lulus: false, tes: [], syarat: ['Pemeriksa error: ' + e.message] }; }
    const pr = S.progres[it.id] || { b: 0, p: 0 };
    pr.p = (pr.p || 0) + 1; percobaanSesi++;
    let bintang = 0;
    if (h.lulus) {
      bintang = 1 + (!it.maksBlok || h.jumlahBlok <= it.maksBlok ? 1 : 0) + (pr.p <= 3 ? 1 : 0);
      const sebelum = pr.b || 0;
      const kuasaiSebelum = paketDikuasai(it.paket);
      pr.b = Math.max(sebelum, bintang); pr.t = pr.t || new Date().toISOString();
      S.progres[it.id] = pr; simpanProgres();
      tampilHasil(h, bintang, it, kuasaiSebelum, pr.p);
    } else {
      S.progres[it.id] = pr; simpanProgres();
      LB.bunyi('ups');
    }
    drafKotor = false;
    simpanServer(it.id, bintang, 1, kodeSekarang());
    renderHasilPeriksa(h);
    perbaruiAtas();
  }, 30);
}
function renderHasilPeriksa(h) {
  const el = $('#hasil-periksa'); if (!el) return;
  const tombol = $('#b-periksa2'); if (tombol) { tombol.disabled = false; tombol.textContent = '✔ Periksa Misi'; }
  let html = `<div class="hasil ${h.lulus ? 'lulus' : 'gagal'}"><div class="hasil-judul">${h.lulus ? '✅ Misi berhasil!' : '❌ Belum berhasil — ayo jadi detektif!'}</div>`;
  (h.syarat || []).forEach(s => { html += `<div class="baris-tes gagal">✗ ${esc(s)}</div>`; });
  if (h.pesan) html += `<div class="baris-tes gagal">✗ ${esc(h.pesan)}</div>`;
  (h.tes || []).forEach((t, i) => {
    html += `<div class="baris-tes ${t.ok ? 'ok' : 'gagal'}">${t.ok ? '✓' : '✗'} <b>${esc(t.nama)}</b>${t.ket ? ` <small>(${esc(t.ket)})</small>` : ''}${t.ok ? '' : `<div class="pesan-tes">${esc(t.pesan)}</div><button class="tb kecil biru" data-tonton="${i}">▶ Tonton tes ini</button>`}</div>`;
  });
  html += '</div>';
  el.innerHTML = html;
  el.querySelectorAll('[data-tonton]').forEach(b => b.onclick = () => {
    const tes = (S.item.uji || [])[+b.dataset.tonton];
    if (tes) { LB.audio(); P.tontonTes(tes); if (window.innerWidth < 900) $('.k-panggung').scrollIntoView({ behavior: 'smooth' }); }
  });
}
function berikutnya(it) {
  const pk = PAKET[it.paket];
  const i = pk.item.indexOf(it);
  for (let j = i + 1; j < pk.item.length; j++) if (itemTerbuka(pk.item[j]) && !lulus(pk.item[j].id)) return pk.item[j];
  return pk.item.find(x => itemTerbuka(x) && !lulus(x.id)) || null;
}
function tampilHasil(h, bintang, it, kuasaiSebelum, coba) {
  LB.bunyi('hore');
  const kuasaiSekarang = paketDikuasai(it.paket);
  const pk = PAKET[it.paket];
  const baru = !kuasaiSebelum && kuasaiSekarang;
  const lanjut = berikutnya(it);
  const ket = [
    ['⭐', 'Misi selesai', true],
    ['⭐', it.maksBlok ? `Hemat blok (≤ ${it.maksBlok}, kamu memakai ${h.jumlahBlok})` : 'Program rapi', !it.maksBlok || h.jumlahBlok <= it.maksBlok],
    ['⭐', coba <= 3 ? `Berhasil dalam ${coba} percobaan` : `Berhasil dalam 3 percobaan pertama (kamu ${coba}×)`, coba <= 3]
  ];
  const m = modal(`<div class="hasil-besar">
    <canvas class="maskot" width="120" height="120" data-kostum="3"></canvas>
    <h2>${baru ? '🏆 ' + esc(pk.nama) + ' dikuasai!' : (it.jenis === 'uji' ? 'Misi Uji lulus!' : 'Hebat, misi selesai!')}</h2>
    <div class="bintang-besar">${[1, 2, 3].map(i => `<span class="${i <= bintang ? 'isi' : ''}" style="animation-delay:${i * 0.18}s">★</span>`).join('')}</div>
    <ul class="ket-bintang">${ket.map(k => `<li class="${k[2] ? 'ya' : ''}">${k[2] ? '★' : '☆'} ${esc(k[1])}</li>`).join('')}</ul>
    ${baru ? `<p>Kamu sudah menguasai semua Misi Uji di ${esc(pk.nama)}. ${LB.KURIKULUM.filter(p => p.syarat === pk.id).map(p => '<b>' + esc(p.nama) + '</b>').join(' dan ')} ${LB.KURIKULUM.some(p => p.syarat === pk.id) ? 'sekarang terbuka!' : ''}</p>` : ''}
    <div class="tombol-baris">${lanjut ? `<button class="tb besar biru" data-lanjut>Lanjut: ${esc(lanjut.judul.replace(/^Misi Uji( Detektif)?: /, ''))} ▶</button>` : `<button class="tb besar biru" data-peta>Kembali ke peta</button>`}<button class="tb abu" data-tetap>Tetap di sini</button></div>
  </div>`, { kelas: 'rayakan' });
  gambarMaskot();
  konfeti();
  const bl = m.querySelector('[data-lanjut]'); if (bl) bl.onclick = () => { m.tutup(); bukaItem(lanjut.id); };
  const bp = m.querySelector('[data-peta]'); if (bp) bp.onclick = () => { m.tutup(); bukaPeta(); };
  m.querySelector('[data-tetap]').onclick = () => m.tutup();
  renderTugasBintang();
}
function renderTugasBintang() { const b = bintangItem(S.item.id); $$('#k-tugas .tugas-kepala .ki-bintang span').forEach((s, i) => s.classList.toggle('isi', i < b)); }
function konfeti() {
  const c = document.createElement('canvas'); c.className = 'konfeti'; document.body.appendChild(c);
  c.width = innerWidth; c.height = innerHeight;
  const ctx = c.getContext('2d'); const warna = ['#E63946', '#1E63D6', '#FFC83D', '#16A34A', '#9966FF'];
  const p = Array.from({ length: 120 }, () => ({ x: innerWidth / 2, y: innerHeight / 3, vx: (Math.random() - 0.5) * 14, vy: -Math.random() * 12 - 4, r: Math.random() * 6 + 3, w: warna[Math.floor(Math.random() * 5)], a: Math.random() * 6 }));
  let t = 0;
  (function f() {
    ctx.clearRect(0, 0, c.width, c.height);
    p.forEach(q => { q.x += q.vx; q.y += q.vy; q.vy += 0.35; q.a += 0.2; ctx.save(); ctx.translate(q.x, q.y); ctx.rotate(q.a); ctx.fillStyle = q.w; ctx.fillRect(-q.r, -q.r / 2, q.r * 2, q.r); ctx.restore(); });
    if (++t < 110) requestAnimationFrame(f); else c.remove();
  })();
}

/* ---------- catatan progres ---------- */
function bukaProgres() {
  hentikanJalan();
  const tgl = t => t ? new Date(t).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' }) : '–';
  let html = '';
  const total = ITEMS.length, selesai = ITEMS.filter(i => lulus(i.id)).length;
  html += `<div class="ringkas-progres">
    <div class="kotak-angka"><b>${selesai}/${total}</b><span>misi selesai</span></div>
    <div class="kotak-angka"><b>⭐ ${totalBintang()}</b><span>dari ${total * 3} bintang</span></div>
    <div class="kotak-angka"><b>${LB.KURIKULUM.filter(p => paketDikuasai(p.id)).length}/${LB.KURIKULUM.length}</b><span>paket dikuasai</span></div>
    <div class="kotak-angka"><b>${ITEMS.reduce((s, i) => s + ((S.progres[i.id] && S.progres[i.id].p) || 0), 0)}</b><span>kali memeriksa</span></div></div>`;
  html += `<div class="lencana-baris">${LB.KURIKULUM.map(p => `<div class="lencana-besar warna-${p.warna} ${paketDikuasai(p.id) ? '' : 'redup'}"><span>${p.ikon}</span><b>${esc(p.nama)}</b><small>${paketDikuasai(p.id) ? 'Dikuasai 🏆' : 'Belum dikuasai'}</small></div>`).join('')}</div>`;
  LB.KURIKULUM.forEach(pk => {
    const r = ringkasPaket(pk);
    html += `<h3 class="judul-paket warna-${pk.warna}">${pk.ikon} ${esc(pk.nama)} <small>${r.pelLulus + r.ujiLulus}/${r.pel + r.uji} · ⭐ ${r.bintang}/${r.maks}</small></h3>
      <table class="tabel-progres"><thead><tr><th>Misi</th><th>Status</th><th>Bintang</th><th>Percobaan</th><th>Lulus pada</th></tr></thead><tbody>
      ${pk.item.map(it => { const p = S.progres[it.id] || {}; const b = p.b || 0; const buka = itemTerbuka(it);
        return `<tr class="${b ? 'ok' : ''}"><td>${it.jenis === 'uji' ? '🎯 ' : ''}${esc(it.judul)}</td><td>${b ? '✅ Lulus' : (p.p ? '✏️ Sedang dicoba' : (buka ? 'Belum dicoba' : '🔒 Terkunci'))}</td>
        <td class="bintang-sel">${'★'.repeat(b)}<span class="redup">${'★'.repeat(3 - b)}</span></td><td>${p.p || 0}</td><td>${tgl(p.t)}</td></tr>`; }).join('')}
      </tbody></table>`;
  });
  $('#progres-isi').innerHTML = html;
  $('#progres-nama').textContent = S.sesi.mode === 'coba' ? 'Mode Coba (progres di perangkat ini)' : `${S.sesi.nama} · Kelas ${S.sesi.kelas} · @${S.sesi.username}`;
  $('#b-ganti-pin').hidden = S.sesi.mode !== 'akun';
  tampilLayar('l-progres');
}
function gantiPin() {
  const m = modal(`<h3>🔑 Ganti PIN</h3><form class="form-kolom"><label>PIN lama<input class="isian pin-only" name="lama" inputmode="numeric" maxlength="4" type="password" required></label>
    <label>PIN baru (4 angka)<input class="isian pin-only" name="baru" inputmode="numeric" maxlength="4" type="password" required></label>
    <div class="pesan galat" data-p></div><div class="tombol-baris"><button class="tb biru">Simpan</button></div></form>`);
  const f = m.querySelector('form');
  f.onsubmit = async e => {
    e.preventDefault();
    if (!/^\d{4}$/.test(f.baru.value)) { m.querySelector('[data-p]').textContent = 'PIN baru harus 4 angka.'; return; }
    try {
      const r = await rpc('lb_ganti_pin', { p_username: S.sesi.username, p_pin: f.lama.value, p_pin_baru: f.baru.value });
      if (!r.ok) { m.querySelector('[data-p]').textContent = r.pesan; return; }
      S.sesi.pin = f.baru.value; try { sessionStorage.setItem('lb:sesi', JSON.stringify(S.sesi)); } catch (x) { }
      m.tutup(); toast('PIN berhasil diganti.', 'ok');
    } catch (err) { m.querySelector('[data-p]').textContent = err.message; }
  };
}

/* ---------- panel guru ---------- */
function bukaGuruMasuk() {
  const m = modal(`<h3>👩‍🏫 Masuk Panel Guru</h3><form class="form-kolom"><label>Kode guru<input class="isian" name="kode" type="password" autocomplete="off" required></label>
    <div class="pesan galat" data-p></div><div class="tombol-baris"><button class="tb biru">Masuk</button></div></form>`);
  const f = m.querySelector('form'); setTimeout(() => f.kode.focus(), 30);
  f.onsubmit = async e => {
    e.preventDefault();
    m.querySelector('[data-p]').textContent = 'Memeriksa…';
    try {
      const r = await rpc('lb_guru_data', { p_kode: f.kode.value });
      if (!r.ok) { m.querySelector('[data-p]').textContent = r.pesan; return; }
      S.guru = { kode: f.kode.value, data: r };
      m.tutup(); renderGuru();
    } catch (err) { m.querySelector('[data-p]').textContent = err.message; }
  };
}
async function muatGuru() {
  const r = await rpc('lb_guru_data', { p_kode: S.guru.kode });
  if (!r.ok) throw new Error(r.pesan);
  S.guru.data = r; renderGuru();
}
function progMap(s) { const m = {}; (s.progres || []).forEach(x => { m[x.item] = x; }); return m; }
function renderGuru() {
  const d = S.guru.data, siswa = d.siswa || [];
  const kelasList = Array.from(new Set(siswa.map(s => s.kelas))).sort();
  const fk = $('#g-kelas').value || '', cari = ($('#g-cari').value || '').toLowerCase();
  $('#g-kelas').innerHTML = '<option value="">Semua kelas</option>' + kelasList.map(k => `<option ${k === fk ? 'selected' : ''}>${esc(k)}</option>`).join('');
  $('#g-pendaftaran').checked = d.atur.pendaftaran === 'buka';
  $('#g-buka').checked = d.atur.buka_semua === 'ya';
  const list = siswa.filter(s => (!fk || s.kelas === fk) && (!cari || (s.nama + ' ' + s.username).toLowerCase().includes(cari)));
  const sel = pk => s => {
    const m = progMap(s);
    const pel = pk.item.filter(i => i.jenis === 'pelajaran'), uji = pk.item.filter(i => i.jenis === 'uji');
    const pl = pel.filter(i => m[i.id] && m[i.id].b > 0).length, ul = uji.filter(i => m[i.id] && m[i.id].b > 0).length;
    const k = ul === uji.length;
    return `<td class="${k ? 'kuasai' : (pl ? 'jalan' : '')}" title="Pelajaran ${pl}/${pel.length}, Misi Uji ${ul}/${uji.length}">${k ? '🏆' : ''} ${pl}/${pel.length} <small>uji ${ul}/${uji.length}</small></td>`;
  };
  const tgl = t => t ? new Date(t).toLocaleString('id-ID', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : '–';
  $('#g-ringkas').innerHTML = `<b>${list.length}</b> siswa ditampilkan · ${siswa.length} terdaftar · rata-rata ⭐ ${list.length ? Math.round(list.reduce((s, x) => s + (x.progres || []).reduce((a, b) => a + b.b, 0), 0) / list.length) : 0}`;
  $('#g-tabel').innerHTML = `<thead><tr><th>Nama</th><th>Kelas</th>${LB.KURIKULUM.map(p => `<th>${p.ikon} ${esc(p.nama.replace('Paket ', ''))}</th>`).join('')}<th>⭐</th><th>Terakhir aktif</th></tr></thead><tbody>
    ${list.map(s => `<tr data-u="${esc(s.username)}"><td><b>${esc(s.nama)}</b><br><small>@${esc(s.username)}</small></td><td>${esc(s.kelas)}</td>${LB.KURIKULUM.map(p => sel(p)(s)).join('')}<td>${(s.progres || []).reduce((a, b) => a + b.b, 0)}</td><td><small>${tgl(s.terakhir)}</small></td></tr>`).join('') || `<tr><td colspan="8" class="kosong">Belum ada siswa.</td></tr>`}</tbody>`;
  $$('#g-tabel tr[data-u]').forEach(tr => tr.onclick = () => detailSiswa(siswa.find(s => s.username === tr.dataset.u)));
  tampilLayar('l-guru');
}
function detailSiswa(s) {
  const m0 = progMap(s);
  const tgl = t => t ? new Date(t).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' }) : '';
  let html = `<h3>${esc(s.nama)} <small>· Kelas ${esc(s.kelas)} · @${esc(s.username)}</small></h3><div class="detail-siswa">`;
  LB.KURIKULUM.forEach(pk => {
    html += `<h4 class="warna-teks-${pk.warna}">${pk.ikon} ${esc(pk.nama)}</h4><table class="tabel-progres kecil"><tbody>`;
    pk.item.forEach(it => {
      const p = m0[it.id];
      html += `<tr class="${p && p.b ? 'ok' : ''}"><td>${it.jenis === 'uji' ? '🎯 ' : ''}${esc(it.judul)}</td><td class="bintang-sel">${p ? '★'.repeat(p.b) + `<span class="redup">${'★'.repeat(3 - p.b)}</span>` : '<span class="redup">★★★</span>'}</td>
        <td>${p ? p.p + '× coba' : '–'}</td><td>${p && p.t ? tgl(p.t) : ''}</td><td>${p ? `<button class="tb kecil biru" data-kode="${it.id}">Lihat kode</button>` : ''}</td></tr>`;
    });
    html += '</tbody></table>';
  });
  if (m0.bebas) html += `<h4>🎨 Proyek Bebas</h4><button class="tb kecil biru" data-kode="bebas">Lihat proyek</button>`;
  html += `</div><div class="tombol-baris"><button class="tb kuning" data-reset>🔑 Atur ulang PIN</button><button class="tb merah" data-hapus>🗑 Hapus akun</button></div>`;
  const m = modal(html, { kelas: 'lebar' });
  m.querySelectorAll('[data-kode]').forEach(b => b.onclick = () => lihatKodeSiswa(s, b.dataset.kode));
  m.querySelector('[data-reset]').onclick = async () => {
    const pin = await tanyaTeks(`PIN baru untuk ${s.nama} (4 angka):`, String(1000 + Math.floor(Math.random() * 9000)));
    if (!pin) return;
    try { const r = await rpc('lb_guru_reset_pin', { p_kode: S.guru.kode, p_username: s.username, p_pin_baru: pin.trim() }); toast(r.ok ? `PIN ${s.nama} sekarang ${pin.trim()}` : r.pesan, r.ok ? 'ok' : ''); } catch (e) { toast(e.message); }
  };
  m.querySelector('[data-hapus]').onclick = async () => {
    if (!(await konfirmasi(`Hapus akun ${esc(s.nama)} beserta seluruh progresnya? Tidak bisa dibatalkan.`, 'Hapus'))) return;
    try { const r = await rpc('lb_guru_hapus', { p_kode: S.guru.kode, p_username: s.username }); if (r.ok) { m.tutup(); await muatGuru(); toast('Akun dihapus.'); } else toast(r.pesan); } catch (e) { toast(e.message); }
  };
}
async function lihatKodeSiswa(s, item) {
  try {
    const r = await rpc('lb_guru_kode', { p_kode: S.guru.kode, p_username: s.username, p_item: item });
    if (!r.ok) return toast(r.pesan);
    if (!r.kode) return toast('Belum ada kode tersimpan.');
    const it = ITEM[item];
    const m = modal(`<h3>${esc(s.nama)} — ${esc(it ? it.judul : 'Proyek Bebas')}</h3><div class="kode-siswa"></div><p class="kecil">Hanya-baca. Seret untuk menggeser.</p>`, { kelas: 'lebar' });
    const div = m.querySelector('.kode-siswa');
    const w = Blockly.inject(div, { readOnly: true, renderer: 'zelos', theme: LB.TEMA, media: MEDIA, move: { scrollbars: true, drag: true, wheel: true }, zoom: { controls: true, startScale: 0.75 } });
    Blockly.serialization.workspaces.load(r.kode, w);
    (m._ws = m._ws || []).push(w);
    setTimeout(() => { Blockly.svgResize(w); w.scrollCenter(); }, 50);
  } catch (e) { toast(e.message); }
}
function siapGuru() {
  $('#g-kelas').onchange = renderGuru; $('#g-cari').oninput = renderGuru;
  $('#g-muat').onclick = () => muatGuru().then(() => toast('Data diperbarui.', 'ok')).catch(e => toast(e.message));
  $('#g-keluar').onclick = () => { S.guru = null; tampilLayar(S.sesi ? 'l-peta' : 'l-masuk'); if (S.sesi) bukaPeta(); };
  const atur = async (kunci, nilai) => {
    try { const r = await rpc('lb_guru_atur', { p_kode: S.guru.kode, p_kunci: kunci, p_nilai: nilai }); if (r.ok) { S.guru.data.atur = r.atur; toast('Pengaturan disimpan.', 'ok'); } else toast(r.pesan); } catch (e) { toast(e.message); }
    renderGuru();
  };
  $('#g-pendaftaran').onchange = e => atur('pendaftaran', e.target.checked ? 'buka' : 'tutup');
  $('#g-buka').onchange = e => atur('buka_semua', e.target.checked ? 'ya' : 'tidak');
  $('#g-ganti-kode').onclick = async () => {
    const baru = await tanyaTeks('Kode guru baru (minimal 8 karakter):', '', 'Catat kode baru ini di tempat aman.');
    if (!baru) return;
    try { const r = await rpc('lb_guru_ganti_kode', { p_kode: S.guru.kode, p_kode_baru: baru }); if (r.ok) { S.guru.kode = baru; toast('Kode guru diganti.', 'ok'); } else toast(r.pesan); } catch (e) { toast(e.message); }
  };
  $('#g-csv').onclick = () => {
    const d = S.guru.data;
    const kol = ['username', 'nama', 'kelas'].concat(ITEMS.map(i => i.id)).concat(['total_bintang']).concat(LB.KURIKULUM.map(p => 'dikuasai_' + p.id));
    const baris = [kol.join(',')];
    d.siswa.forEach(s => {
      const m = progMap(s);
      const row = [s.username, s.nama, s.kelas].concat(ITEMS.map(i => m[i.id] ? m[i.id].b : '')).concat([(s.progres || []).reduce((a, b) => a + b.b, 0)])
        .concat(LB.KURIKULUM.map(p => p.item.filter(i => i.jenis === 'uji').every(i => m[i.id] && m[i.id].b > 0) ? 'ya' : 'tidak'));
      baris.push(row.map(v => '"' + String(v).replace(/"/g, '""') + '"').join(','));
    });
    const blob = new Blob(['\ufeff' + baris.join('\n')], { type: 'text/csv;charset=utf-8' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'progres-lab-blok.csv'; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
}

/* ---------- panduan ---------- */
function bukaPanduan() {
  modal(`<h2>❓ Cara memakai Lab Blok</h2><div class="materi-isi">
    <h3>1. Pilih paket</h3><p>Mulai dari <b>Paket Dasar</b>. Setiap paket berisi pelajaran (materi + latihan) dan <b>Misi Uji</b>. Lulus semua Misi Uji = paket <b>dikuasai</b> 🏆 dan paket berikutnya terbuka. <b>Detektif Bug</b> terbuka setelah Paket Dasar dikuasai.</p>
    <h3>2. Susun blok</h3><p>Seret blok dari kategori di kiri ke area kode. Tempelkan di bawah blok kuning pemicu (misalnya “ketika 🏁 diklik”).</p>
    <h3>3. Jalankan &amp; amati</h3><p>Tekan <b>🏁 Jalankan</b>. Pilih kecepatan <b>Lambat</b> atau <b>Langkah demi langkah</b> untuk melihat blok mana yang sedang bekerja. Tekan <b>⏹</b> untuk berhenti.</p>
    <h3>4. Periksa misi</h3><p>Tekan <b>✔ Periksa Misi</b>. Programmu diuji dengan beberapa kasus. Kalau ada yang gagal, baca pesannya dan tekan <b>▶ Tonton tes ini</b> untuk melihat apa yang terjadi.</p>
    <h3>5. Kumpulkan bintang</h3><ul><li>⭐ Misi selesai</li><li>⭐ Hemat blok (jumlah blok tidak melebihi batas)</li><li>⭐ Berhasil dalam 3 percobaan pertama</li></ul>
    <h3>Tips</h3><ul><li>Programmu tersimpan otomatis.</li><li>Klik kanan blok untuk menggandakan atau menghapus.</li><li>Tombol + dan − di pojok area kode untuk memperbesar/memperkecil.</li></ul>
    <p class="kecil">Lab Blok v${VERSI} · dibuat dengan Google Blockly (Apache 2.0).</p></div>`, { kelas: 'lebar materi' });
}

/* ---------- mulai ---------- */
async function mulai() {
  siapMasuk(); siapRuangKerja(); siapGuru();
  gambarMaskot();
  $('#atas-peta').onclick = () => { if (S.sesi) { simpanDrafSekarang(); bukaPeta(); } };
  $('#atas-progres').onclick = () => { simpanDrafSekarang(); bukaProgres(); };
  $('#atas-bebas').onclick = () => bukaBebas();
  $('#atas-panduan').onclick = bukaPanduan;
  $('#atas-keluar').onclick = keluar;
  $('#b-progres-kembali').onclick = () => bukaPeta();
  $('#b-paket-kembali').onclick = () => bukaPeta();
  $('#b-ganti-pin').onclick = gantiPin;
  $('#versi').textContent = 'v' + VERSI;
  window.addEventListener('online', kirimAntrean);
  setInterval(kirimAntrean, 60000);
  let sesi = null;
  try { sesi = JSON.parse(sessionStorage.getItem('lb:sesi') || 'null'); } catch (e) { }
  if (sesi && sesi.mode === 'coba') { S.sesi = sesi; S.progres = bacaLokal('lb:progres:coba', {}); bukaPeta(); }
  else if (sesi && sesi.mode === 'akun') {
    S.sesi = sesi; S.progres = bacaLokal('lb:progres:' + kunciU(), {});
    bukaPeta();
    try { const r = await rpc('lb_masuk', { p_username: sesi.username, p_pin: sesi.pin }); if (r.ok) { S.atur = r.atur || S.atur; muatProgresServer(r.progres); if (document.body.dataset.layar === 'l-peta') bukaPeta(); kirimAntrean(); } else keluar(); } catch (e) { }
  } else {
    tampilLayar('l-masuk');
    try { const info = await rpc('lb_info', {}); S.atur = info || S.atur; $('#tab-daftar').hidden = S.atur.pendaftaran !== 'buka'; } catch (e) { if (e.kode === 'db-belum' || e.kode === 'tanpa-db') $('#info-db').hidden = false; }
  }
}
window.LBAPP = { S, bukaItem, bukaPeta, periksaMisi, P: () => P, ws: () => ws, ITEM };
document.addEventListener('DOMContentLoaded', mulai);
})();
