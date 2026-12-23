/* Kelas Juara — panel guru. */
'use strict';

function bersihNama(s) { return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z\s]/g, '').trim(); }
function buatUsername(nama, terpakai) {
  const k = bersihNama(nama).split(/\s+/).filter(Boolean);
  let dasar = (k[0] || 'siswa').slice(0, 12) + (k[1] ? '.' + k[1][0] : '');
  if (dasar.length < 3) dasar = (dasar + 'xyz').slice(0, 3);
  for (let i = 0; i < 200; i++) { const a = new Uint32Array(1); crypto.getRandomValues(a); const u = dasar + String(10 + a[0] % 90); if (!terpakai.has(u)) { terpakai.add(u); return u; } }
  return dasar + Date.now() % 1000;
}
function unduhCSV(nama, baris) {
  const isi = '\uFEFF' + baris.map(r => r.map(v => { const s = String(v == null ? '' : v); return /[",;\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }).join(';')).join('\r\n');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([isi], { type: 'text/csv;charset=utf-8' })); a.download = nama; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
}
function cetakHTML(judul, badan) {
  const f = document.createElement('iframe'); f.style.cssText = 'position:fixed;width:0;height:0;border:0;right:0;bottom:0'; document.body.appendChild(f);
  const d = f.contentDocument; d.open();
  d.write(`<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><title>${esc(judul)}</title><style>
    body{font-family:"Segoe UI",Arial,sans-serif;margin:12mm;color:#111}.kartu-masuk{display:inline-block;width:31%;margin:0 1% 4mm;border:2px dashed #2563eb;border-radius:10px;padding:8px 10px;box-sizing:border-box;vertical-align:top;page-break-inside:avoid;font-size:12px}
    .kartu-masuk h3{margin:0 0 4px;font-size:14px;color:#1e3a8a}.kartu-masuk b.u{font-size:15px;font-family:Consolas,monospace}.kartu-masuk .k{color:#555;font-size:10.5px}
    table{border-collapse:collapse;width:100%;font-size:12px}td,th{border:1px solid #999;padding:4px 6px;text-align:left}h1{font-size:18px}</style></head><body>${badan}</body></html>`);
  d.close();
  setTimeout(() => { f.contentWindow.focus(); f.contentWindow.print(); setTimeout(() => f.remove(), 2000); }, 300);
}
function kartuMasukHTML(daftar, sekolah) {
  const url = location.origin + location.pathname;
  return daftar.map(s => `<div class="kartu-masuk"><h3>🏆 Kelas Juara</h3><div class="k">${esc(sekolah || '')}</div>
    <div style="margin:4px 0"><b>${esc(s.nama)}</b> · Kelas ${esc(s.kelas)}${esc(s.rombel || '')}</div>
    <div>Username: <b class="u">${esc(s.username)}</b></div><div>PIN: <b class="u">${esc(s.pin)}</b></div>
    <div class="k" style="margin-top:4px">Masuk di: ${esc(url)}</div></div>`).join('');
}
function keLokal(d) { const x = new Date(d); x.setMinutes(x.getMinutes() - x.getTimezoneOffset()); return x.toISOString().slice(0, 16); }

const Guru = {
  t: null, d: null, filter: { kelas: '', status: 'aktif', cari: '', agama: '' }, pilih: new Set(),
  get admin() { return this.d && this.d.guru.peran === 'admin'; },
  pinN() { return +((this.d && this.d.atur && this.d.atur.pin_panjang) || 4); },
  ATURAN_SANDI: 'Minimal 8 karakter, campuran huruf dan angka, bukan nama/username, misalnya <b>Mangga7Hijau29</b>.',

  formMasuk(w, info) {
    if (!info.guru_ada) {
      w.innerHTML = `<form id="f-siapkan" autocomplete="off"><div class="info">Belum ada akun guru. Buat <b>akun admin pertama</b> dengan <b>kode penyiapan</b> dari pengelola sistem.</div>
        <label for="g-k">Kode penyiapan</label><input id="g-k" required autocapitalize="characters" spellcheck="false" placeholder="XXXX-XXXX-XXXX">
        <label for="g-n">Nama guru</label><input id="g-n" required maxlength="60">
        <label for="g-u">Username</label><input id="g-u" required autocapitalize="none" spellcheck="false" placeholder="huruf kecil/angka">
        <label for="g-s">Kata sandi</label><input id="g-s" type="password" required minlength="8" autocomplete="new-password">
        <p class="kecil abu-teks">${Guru.ATURAN_SANDI}</p>
        <label for="g-s2">Ulangi kata sandi</label><input id="g-s2" type="password" required minlength="8" autocomplete="new-password">
        <div id="g-galat"></div><button class="tombol besar penuh" style="margin-top:1rem">Buat Akun Admin</button></form>`;
      $('#f-siapkan').onsubmit = async e => {
        e.preventDefault();
        if ($('#g-s').value !== $('#g-s2').value) { $('#g-galat').innerHTML = '<div class="galat">Kata sandi tidak sama.</div>'; return; }
        try {
          const r = await rpc('kj_guru_siapkan', { p_username: $('#g-u').value, p_nama: $('#g-n').value, p_sandi: $('#g-s').value, p_kode: $('#g-k').value });
          if (!r.ok) { $('#g-galat').innerHTML = `<div class="galat">${esc(r.pesan)}</div>`; return; }
          tulisSesi('sesi', { peran: 'guru', token: r.token }); location.hash = '#/ringkas'; Guru.mulai(r.token);
        } catch (er) { $('#g-galat').innerHTML = `<div class="galat">${esc(er.message)}</div>`; }
      };
      return;
    }
    const ingat = bacaLokal('ingat_guru', '');
    w.innerHTML = `<form id="f-guru"><label for="g-u">Username guru</label><input id="g-u" required autocapitalize="none" spellcheck="false" autocomplete="username" value="${esc(ingat)}">
      <label for="g-s">Kata sandi</label><input id="g-s" type="password" required autocomplete="current-password">
      <label class="cek kecil"><input type="checkbox" id="g-ingat" ${ingat ? 'checked' : ''}> Ingat username di perangkat ini</label>
      <div id="g-galat"></div><button class="tombol besar penuh" style="margin-top:1rem">Masuk Panel Guru ➜</button></form>
      <p class="kecil abu-teks" style="text-align:center">Lupa kata sandi? Minta admin sekolah mengaturnya ulang.</p>`;
    $('#f-guru').onsubmit = async e => {
      e.preventDefault();
      const b = $('button', e.target); b.disabled = true;
      try {
        const u = $('#g-u').value.trim().toLowerCase();
        const r = await rpc('kj_guru_masuk', { p_username: u, p_sandi: $('#g-s').value });
        if (!r.ok) { $('#g-galat').innerHTML = `<div class="galat">${esc(r.pesan)}</div>`; $('#g-s').value = ''; b.disabled = false; return; }
        tulisLokal('ingat_guru', $('#g-ingat').checked ? u : null);
        tulisSesi('sesi', { peran: 'guru', token: r.token }); Guru.baruMasuk = true; location.hash = '#/ringkas'; Guru.mulai(r.token);
      } catch (er) { $('#g-galat').innerHTML = `<div class="galat">${esc(er.message)}</div>`; b.disabled = false; }
    };
  },
  async mulai(t) {
    this.t = t;
    $('#app').innerHTML = '<div class="memuat">Memuat panel guru…</div>';
    try { const r = await rpc('kj_g_saya', { p_t: t }); if (!r.ok) return; this.d = r; } catch (e) { if (!e.sesi) $('#app').innerHTML = `<div class="kartu" style="margin:2rem auto;max-width:480px"><div class="galat">${esc(e.message)}</div><button class="tombol" data-aksi="guru-ulang">Coba lagi</button></div>`; return; }
    Penjaga.mulai({ menit: 20, keluar: () => this.keluar('Anda keluar otomatis karena tidak ada kegiatan selama 20 menit.') });
    if (this.d.wajib_ganti) return this.gantiWajib();
    if (!location.hash || location.hash === '#/' || location.hash === '#/beranda') location.hash = '#/ringkas'; else this.rute();
  },
  async keluar(pesan, semua) {
    Penjaga.henti();
    const t = this.t; this.t = null; this.d = null;
    try { await rpc('kj_g_keluar', { p_t: t, p_semua: !!semua }); } catch (e) { }
    bersihSesi(); Aplikasi.layarMasuk('guru'); if (pesan) toast(pesan);
  },
  gantiWajib() {
    document.body.classList.add('fokus');
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);
    $('#app').innerHTML = `<main class="utama" style="margin:0 auto;max-width:520px"><form class="kartu" id="f-wajib" style="margin-top:2rem"><h1>🔐 Buat kata sandi baru</h1>
      <p>Halo, ${esc(this.d.guru.nama)}. Kata sandi akun ini sementara atau belum memenuhi aturan keamanan terbaru. Buat kata sandi baru dulu sebelum melanjutkan.</p>
      <label for="wj-l">Kata sandi sekarang</label><input id="wj-l" type="password" required autocomplete="current-password">
      <label for="wj-b">Kata sandi baru</label><input id="wj-b" type="password" required minlength="8" autocomplete="new-password"><p class="kecil abu-teks">${this.ATURAN_SANDI}</p>
      <label for="wj-b2">Ulangi kata sandi baru</label><input id="wj-b2" type="password" required minlength="8" autocomplete="new-password">
      <div id="wj-galat"></div><div class="baris-tombol" style="justify-content:space-between"><button type="button" class="tombol abu" id="wj-keluar">Keluar</button><button class="tombol">Simpan & lanjutkan</button></div></form></main>`;
    $('#wj-keluar').onclick = () => this.keluar();
    $('#f-wajib').onsubmit = async e => {
      e.preventDefault();
      if ($('#wj-b').value !== $('#wj-b2').value) { $('#wj-galat').innerHTML = '<div class="galat">Kata sandi baru tidak sama.</div>'; return; }
      try {
        const r = await rpc('kj_g_ganti_sandi', { p_t: this.t, p_lama: $('#wj-l').value, p_baru: $('#wj-b').value });
        if (!r.ok) { $('#wj-galat').innerHTML = `<div class="galat">${esc(r.pesan)}</div>`; return; }
        toast('Kata sandi baru tersimpan.', 'ok'); document.body.classList.remove('fokus'); location.hash = '#/ringkas'; this.mulai(this.t);
      } catch (er) { if (!er.sesi) $('#wj-galat').innerHTML = `<div class="galat">${esc(er.message)}</div>`; }
    };
  },
  async segarkan() { const r = await rpc('kj_g_saya', { p_t: this.t }); if (r.ok) this.d = r; },
  rute() {
    if (!this.t || !this.d) return;
    if (this.d.wajib_ganti) return this.gantiWajib();
    const [h, a, b, c] = bagianRute();
    const peta = {
      ringkas: () => this.halRingkas(), siswa: () => this.halSiswa(), detail: () => this.halDetail(a), pr: () => this.halPR(),
      'pr-buat': () => this.formPR(null, { kelas: a, mapel: b, materi: c }), 'pr-ubah': () => this.formPR(+a), 'pr-hasil': () => this.halHasilPR(+a),
      analisis: () => this.halAnalisis(a, b), materi: () => this.halMateri(a), 'materi-edit': () => this.editMateri(+a, b, c),
      pengumuman: () => this.halPengumuman(), laporan: () => this.halLaporan(a === 'semua'), atur: () => this.halAtur(), akun: () => this.halAkun(),
      keamanan: () => this.halKeamanan(a)
    };
    (peta[h] || peta.ringkas)();
    window.scrollTo(0, 0);
  },
  shell(aktif, judul, isi, tombol = '') {
    const nav = [['ringkas', '📊', 'Ringkasan'], ['siswa', '👥', 'Siswa'], ['pr', '📝', 'PR'], ['analisis', '🔍', 'Analisis'], ['materi', '📖', 'Materi'],
      ['pengumuman', '📢', 'Pengumuman'], ['laporan', '🚩', 'Laporan Soal'], ['keamanan', '🛡️', 'Keamanan'], ['atur', '⚙️', 'Pengaturan'], ['akun', '👤', 'Akun']];
    $('#app').innerHTML = `<div class="kerangka"><nav class="samping" aria-label="Menu guru"><div class="merek"><span class="logo" aria-hidden="true">${ikonLumba(26)}</span>Panel Guru</div>
      <div class="navi guru">${nav.map(n => `<a href="#/${n[0]}" class="${aktif === n[0] ? 'aktif' : ''}" title="${n[2]}" ${aktif === n[0] ? 'aria-current="page"' : ''}><span class="ik" aria-hidden="true">${n[1]}</span><span class="lbl">${n[2]}</span></a>`).join('')}</div>
      <div class="bawah-samping kecil abu-teks" style="margin-top:auto;padding:.5rem">${esc(this.d.guru.nama)}<br>${this.admin ? 'Admin' : 'Guru'} · v${VERSI}</div></nav>
      <main class="utama" id="utama"><div class="atas"><h1>${judul}</h1><div class="baris-tombol" style="margin:0">${tombol}</div></div><div id="isi">${isi}</div></main></div>`;
    return $('#isi');
  },
  async panggil(fn, args, pesanOk) {
    try { const r = await rpc(fn, { p_t: this.t, ...args }); if (!r.ok && r.pesan) toast(r.pesan, 'galat'); else if (r.ok && pesanOk) toast(pesanOk, 'ok'); return r; }
    catch (e) { if (!e.sesi) toast(e.message, 'galat'); return { ok: false }; }
  },
  async ambil(fn, args) { const w = $('#isi'); const r = await this.panggil(fn, args); return w && w.isConnected && r.ok ? r : null; },
  /* tindakan berbahaya: minta kata sandi dulu */
  async panggilSandi(fn, args, judul, pesan, tombol, pesanOk, kunciSandi = 'p_sandi') {
    const sandi = await mintaSandi(judul, pesan, tombol); if (sandi == null) return { ok: false, batal: true };
    return this.panggil(fn, { ...args, [kunciSandi]: sandi }, pesanOk);
  },
  bolehKelas(k) { const kl = this.d.guru.kelas; return !kl || kl.includes(+k); },
  pilihanKelas(nilai, semua = true) { return (semua ? `<option value="">${this.d.guru.kelas ? 'Semua kelas saya' : 'Semua kelas'}</option>` : '') + [1, 2, 3, 4, 5, 6].filter(k => this.bolehKelas(k)).map(k => `<option value="${k}" ${String(nilai) === String(k) ? 'selected' : ''}>Kelas ${k}</option>`).join(''); },
  pilihanAgama(nilai) { return `<option value="">— belum diisi —</option>` + AGAMA.map(a => `<option ${a === nilai ? 'selected' : ''}>${a}</option>`).join(''); },
  rombelDari(kelas) { return [...new Set(this.d.rombel.filter(r => String(r.kelas) === String(kelas)).map(r => r.rombel).filter(Boolean))].sort(); },

  /* ---------------- RINGKASAN ---------------- */
  async halRingkas() {
    this.shell('ringkas', 'Ringkasan', '<div class="memuat">Memuat…</div>');
    const r = await this.ambil('kj_g_ringkas', {}); if (!r) return;
    const tot = r.kelas.reduce((a, k) => ({ siswa: a.siswa + k.siswa, aktif: a.aktif + k.aktif, misi: a.misi + k.misi }), { siswa: 0, aktif: 0, misi: 0 });
    const maxA = Math.max(1, ...r.aktivitas.map(a => a.jawab));
    const hari = ['Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab'];
    const ms = this.d.masuk_sebelum, peringatan = this.baruMasuk && (ms || this.d.gagal_sejak); this.baruMasuk = false;
    $('#isi').innerHTML = `
      ${peringatan ? `<div class="kartu ${this.d.gagal_sejak ? 'galat' : 'info'}">🛡️ ${ms ? `Masuk terakhir sebelum ini: <b>${tglJam(ms.waktu)}</b> dari <b>${esc(ms.perangkat || 'perangkat tidak dikenal')}</b>.` : ''}
        ${this.d.gagal_sejak ? ` Ada <b>${this.d.gagal_sejak} percobaan masuk/konfirmasi yang gagal</b> sejak itu. Bila bukan Anda, segera ganti kata sandi di menu <a href="#/akun">Akun</a>.` : ''}</div>` : ''}
      ${r.menunggu ? `<div class="kartu pisah" style="background:var(--kuning-muda)"><span>⏳ <b>${r.menunggu} siswa</b> mendaftar dan menunggu persetujuan.</span><button class="tombol kuning" data-ke="siswa" data-filter-status="menunggu">Periksa</button></div>` : ''}
      ${r.tanpa_agama ? `<div class="kartu pisah" style="background:var(--biru-muda)"><span>🙏 <b>${r.tanpa_agama} siswa</b> belum diisi agamanya, jadi soal & materi Pendidikan Agama belum muncul untuk mereka.</span><button class="tombol" data-ke="siswa" data-filter-status="aktif" data-filter-agama="-">Isi agama</button></div>` : ''}
      ${r.terkunci ? `<div class="kartu pisah" style="background:var(--merah-muda)"><span>🔒 <b>${r.terkunci} akun siswa</b> sedang terkunci karena PIN salah berkali-kali.</span><a class="tombol merah" href="#/keamanan">Lihat</a></div>` : ''}
      ${!tot.siswa ? `<div class="kartu"><h2>👋 Mulai di sini</h2><ol><li><b>Tambah siswa</b>: salin daftar nama dari Excel ke menu <a href="#/siswa">Siswa</a> → Impor. Username dan PIN dibuat otomatis.</li>
        <li><b>Cetak kartu masuk</b> dan bagikan ke siswa.</li><li>${this.admin ? '<b>Atur mapel</b> yang dipakai di <a href="#/atur">Pengaturan</a>.' : 'Minta admin mengatur mapel yang dipakai.'}</li>
        <li><b>Buat PR pertama</b> di menu <a href="#/pr">PR</a>. Soal diambil dari Bank Soal sekolah.</li></ol></div>` : ''}
      <div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(150px,1fr))">
        <div class="stat"><b>${angka(tot.siswa)}</b><span>siswa aktif</span></div><div class="stat"><b>${angka(tot.aktif)}</b><span>masuk hari ini</span></div>
        <div class="stat"><b>${angka(tot.misi)}</b><span>misi selesai hari ini</span></div><div class="stat"><b>${angka(r.pr_aktif)}</b><span>PR aktif</span></div>
        <a class="stat" href="#/pr" style="text-decoration:none"><b>${angka(r.perlu_dinilai)}</b><span>jawaban uraian perlu dinilai</span></a>
        <a class="stat" href="#/laporan" style="text-decoration:none"><b>${angka(r.laporan)}</b><span>laporan soal</span></a></div>
      <div class="grid dua" style="margin-top:1rem">
        <section class="kartu"><h2>Per kelas hari ini</h2>${r.kelas.length ? `<div class="tabel-geser"><table class="tabel"><thead><tr><th>Kelas</th><th class="angka">Siswa</th><th class="angka">Masuk</th><th>Misi selesai</th><th class="angka">Belajar hari ini</th><th class="angka">Ketepatan 7 hari</th></tr></thead><tbody>
          ${r.kelas.map(k => `<tr class="klik" data-ke="siswa" data-filter-kelas="${k.kelas}"><td><b>${k.kelas}${esc(k.rombel)}</b></td><td class="angka">${k.siswa}</td><td class="angka">${k.aktif}</td>
            <td><div class="baris" style="flex-wrap:nowrap"><div class="bar hijau" style="flex:1"><i style="width:${Math.round(100 * k.misi / k.siswa)}%"></i></div><span class="kecil tebal">${k.misi}/${k.siswa}</span></div></td>
            <td class="angka" title="Total menit aktif semua siswa; rata-rata per siswa yang masuk">${k.detik ? Math.round(k.detik / 60) + ' mnt' + (k.aktif ? `<br><span class="kecil abu-teks">± ${Math.round(k.detik / 60 / k.aktif)}/siswa</span>` : '') : '–'}</td>
            <td class="angka">${k.total7 ? Math.round(100 * k.benar7 / k.total7) + '%' : '–'}</td></tr>`).join('')}</tbody></table></div>` : '<p class="kosong">Belum ada siswa.</p>'}</section>
        <section class="kartu"><h2>Soal dijawab 7 hari terakhir</h2><div class="grafik" role="img" aria-label="Grafik jumlah soal dijawab per hari">${r.aktivitas.map(a => `<div class="kolom" title="${tglPendek(a.tgl)}: ${a.jawab} soal oleh ${a.siswa} siswa"><span class="nilai">${a.jawab || ''}</span><div class="batang" style="height:${Math.round(100 * a.jawab / maxA)}%"></div><span class="lbl">${hari[new Date(a.tgl).getDay()]}</span></div>`).join('')}</div>
          <p class="kecil abu-teks">Bank Soal: ${Object.values(r.soal || {}).reduce((a, b) => a + b, 0).toLocaleString('id-ID')} soal otomatis · materi ditulis guru ${r.materi} dari ${r.topik} topik (semua topik Bank Soal sudah punya materi bawaan).</p></section></div>`;
  },

  /* ---------------- SISWA ---------------- */
  async halSiswa() {
    const f = this.filter;
    this.shell('siswa', 'Siswa', '<div class="memuat">Memuat…</div>',
      `<button class="tombol kecil" id="b-tambah">➕ Tambah</button><button class="tombol kecil kuning" id="b-impor">📥 Impor dari Excel</button><button class="tombol kecil garis" id="b-csv">⬇️ CSV</button>`);
    const r = await this.ambil('kj_g_siswa', { p_kelas: f.kelas ? +f.kelas : null, p_status: f.status || null }); if (!r) return;
    this.data = r.siswa; this.pilih.clear();
    const gambar = () => {
      const q = f.cari.toLowerCase(), daftar = this.data.filter(s => (!q || s.nama.toLowerCase().includes(q) || s.username.includes(q)) && (!f.agama || (f.agama === '-' ? !s.agama : s.agama === f.agama)));
      $('#tbl-siswa').innerHTML = daftar.length ? `<table class="tabel"><thead><tr><th><input type="checkbox" id="pilih-semua" aria-label="Pilih semua"></th><th>Nama</th><th>Kelas</th><th>Agama</th><th>Username</th><th class="angka">Level</th><th class="angka">🔥</th><th class="angka">Misi 7h</th><th class="angka">Belajar 7h</th><th class="angka">Ketepatan 30h</th><th>Terakhir</th><th></th></tr></thead><tbody>
        ${daftar.map(s => `<tr><td><input type="checkbox" class="pil" value="${esc(s.username)}" aria-label="Pilih ${esc(s.nama)}"></td>
          <td><a href="#/detail/${encodeURIComponent(s.username)}" class="baris tebal" style="flex-wrap:nowrap;text-decoration:none">${komo(s.avatar, 30)}<span>${esc(s.nama)}</span></a>${s.terkunci ? ` <span class="pita merah" title="PIN salah berkali-kali">🔒 ${s.terkunci} mnt</span>` : ''}</td>
          <td>${s.kelas}${esc(s.rombel)}</td><td>${s.agama ? esc(s.agama) : '<span class="pita kuning">belum</span>'}</td><td><code>${esc(s.username)}</code></td><td class="angka">${level(s.xp).L}</td><td class="angka">${s.runtun}</td><td class="angka">${s.misi7}</td>
          <td class="angka kecil">${s.detik7 ? durasi(s.detik7) : '–'}</td><td class="angka">${s.total30 ? Math.round(100 * s.benar30 / s.total30) + '%' : '–'}</td><td class="kecil">${sejak(s.terakhir)}</td>
          <td style="white-space:nowrap">${s.terkunci ? `<button class="tombol kecil merah" data-buka="${esc(s.username)}" title="Buka kunci akun">🔓</button> ` : ''}${s.status === 'menunggu' ? `<button class="tombol kecil hijau" data-setuju="${esc(s.username)}">Setujui</button>` : ''}<button class="tombol kecil abu" data-ubah="${esc(s.username)}" aria-label="Ubah ${esc(s.nama)}">✏️</button></td></tr>`).join('')}</tbody></table>`
        : '<p class="kosong">Tidak ada siswa. Tambahkan dengan tombol ➕ Tambah atau 📥 Impor.</p>';
      const ps = $('#pilih-semua'); if (ps) ps.onchange = () => $$('.pil').forEach(c => { c.checked = ps.checked; c.onchange(); });
      $$('.pil').forEach(c => c.onchange = () => { c.checked ? this.pilih.add(c.value) : this.pilih.delete(c.value); $('#n-pilih').textContent = this.pilih.size; $('#aksi-pilih').hidden = !this.pilih.size; });
      $$('[data-ubah]').forEach(b => b.onclick = () => this.ubahSiswa(this.data.find(s => s.username === b.dataset.ubah)));
      $$('[data-setuju]').forEach(b => b.onclick = async () => { const x = await this.panggil('kj_g_siswa_ubah', { p_username: b.dataset.setuju, p_data: { status: 'aktif' } }, 'Akun disetujui.'); if (x.ok) this.halSiswa(); });
      $$('[data-buka]').forEach(b => b.onclick = async () => { const x = await this.panggil('kj_g_buka_kunci', { p_kunci: 's:' + b.dataset.buka }, 'Kunci akun dibuka. Siswa bisa mencoba masuk lagi.'); if (x.ok) this.halSiswa(); });
    };
    $('#isi').innerHTML = `<div class="kartu"><div class="baris"><select id="f-kelas" aria-label="Filter kelas">${this.pilihanKelas(f.kelas)}</select>
      <select id="f-status" aria-label="Filter status"><option value="aktif" ${f.status === 'aktif' ? 'selected' : ''}>Aktif</option><option value="menunggu" ${f.status === 'menunggu' ? 'selected' : ''}>Menunggu persetujuan</option><option value="lulus" ${f.status === 'lulus' ? 'selected' : ''}>Lulus / arsip</option></select>
      <select id="f-agama" aria-label="Filter agama"><option value="">Semua agama</option>${AGAMA.map(a => `<option ${f.agama === a ? 'selected' : ''}>${a}</option>`).join('')}<option value="-" ${f.agama === '-' ? 'selected' : ''}>Agama belum diisi</option></select>
      <input id="f-cari" placeholder="Cari nama atau username…" value="${esc(f.cari)}" aria-label="Cari siswa"></div>
      <div class="pisah" style="margin-top:.6rem"><span class="kecil abu-teks">${this.data.length} siswa</span>${this.admin ? '<button class="tombol kecil abu" id="b-naik">⬆️ Naik kelas (akhir tahun)</button>' : ''}</div>
      <div id="aksi-pilih" class="info pisah" hidden><span><b id="n-pilih">0</b> siswa dipilih</span><span class="baris" style="flex:0 0 auto"><button class="tombol kecil" id="b-kartu">🖨️ Buat PIN baru & cetak kartu</button><button class="tombol kecil merah" id="b-hapus-pilih">🗑️ Hapus</button></span></div>
      <div class="tabel-geser" id="tbl-siswa" style="margin-top:.6rem"></div></div>`;
    gambar();
    $('#f-kelas').onchange = e => { f.kelas = e.target.value; this.halSiswa(); };
    $('#f-status').onchange = e => { f.status = e.target.value; this.halSiswa(); };
    $('#f-cari').oninput = e => { f.cari = e.target.value; gambar(); };
    $('#f-agama').onchange = e => { f.agama = e.target.value; gambar(); };
    $('#b-tambah').onclick = () => this.tambahSiswa();
    $('#b-impor').onclick = () => this.imporSiswa();
    $('#b-csv').onclick = () => unduhCSV('siswa-kelas-juara.csv', [['Nama', 'Kelas', 'Rombel', 'Agama', 'Username', 'Status', 'Level', 'XP', 'Koin', 'Runtun', 'Misi total', 'Misi 7 hari', 'PR', 'Menit belajar hari ini', 'Menit belajar 7 hari', 'Benar 30 hari', 'Dijawab 30 hari', 'Ketepatan %', 'Topik emas', 'Terakhir aktif'],
      ...this.data.map(s => [s.nama, s.kelas, s.rombel, s.agama || '', s.username, s.status, level(s.xp).L, s.xp, s.koin, s.runtun, s.misi, s.misi7, s.pr, Math.round((s.detik_hari || 0) / 60), Math.round((s.detik7 || 0) / 60), s.benar30, s.total30, s.total30 ? Math.round(100 * s.benar30 / s.total30) : '', s.emas, s.terakhir ? new Date(s.terakhir).toLocaleString('id-ID') : ''])]);
    const bn = $('#b-naik'); if (bn) bn.onclick = () => this.naikKelas();
    $('#b-kartu').onclick = () => this.resetPinMassal([...this.pilih]);
    $('#b-hapus-pilih').onclick = async () => {
      const sandi = await mintaSandi('Hapus siswa?', `<b>${this.pilih.size} akun</b> beserta semua kemajuannya akan dihapus permanen dan tidak bisa dikembalikan.`, 'Hapus permanen'); if (sandi == null) return;
      let n = 0;
      for (const u of this.pilih) { const x = await this.panggil('kj_g_siswa_hapus', { p_username: u, p_sandi: sandi }); if (x.ok) n++; else if (x.sandi) break; }
      if (n) toast(n + ' akun dihapus.', 'ok'); this.halSiswa();
    };
  },
  tambahSiswa() {
    const j = jendela('Tambah siswa', `<form id="f-ts"><label for="ts-n">Nama lengkap</label><input id="ts-n" required maxlength="60">
      <div class="baris"><div><label for="ts-k">Kelas</label><select id="ts-k">${this.pilihanKelas(this.filter.kelas || 1, false)}</select></div><div><label for="ts-r">Rombel</label><input id="ts-r" maxlength="10" placeholder="A"></div></div>
      <div class="baris"><div><label for="ts-a">Agama</label><select id="ts-a">${this.pilihanAgama('')}</select></div></div>
      <div class="baris"><div><label for="ts-u">Username</label><input id="ts-u" required autocapitalize="none" spellcheck="false"></div><div><label for="ts-p">PIN</label><input id="ts-p" required maxlength="6" inputmode="numeric" value="${pinAcak(this.pinN())}"></div></div>
      <div class="baris-tombol"><button class="tombol">Simpan</button></div></form>`);
    const terpakai = new Set(this.data.map(s => s.username));
    $('#ts-n', j.el).oninput = e => { if (!$('#ts-u', j.el).dataset.ubah) $('#ts-u', j.el).value = e.target.value.trim() ? buatUsername(e.target.value, new Set(terpakai)) : ''; };
    $('#ts-u', j.el).oninput = e => e.target.dataset.ubah = 1;
    $('#f-ts', j.el).onsubmit = async e => {
      e.preventDefault();
      const s = { nama: $('#ts-n', j.el).value.trim(), kelas: +$('#ts-k', j.el).value, rombel: $('#ts-r', j.el).value.trim().toUpperCase(), username: $('#ts-u', j.el).value.trim().toLowerCase(), pin: $('#ts-p', j.el).value.trim(), agama: $('#ts-a', j.el).value };
      if (pinLemah(s.pin)) return toast('PIN terlalu mudah ditebak. Klik Acak atau pilih angka lain.', 'galat');
      const r = await this.panggil('kj_g_siswa_tambah', { p_daftar: [s] });
      if (r.ok && r.dibuat) { j.tutup(); this.tampilAkunBaru([s]); this.segarkan(); this.halSiswa(); }
      else if (r.ok) toast('Gagal: ' + r.gagal.map(g => g.alasan).join(', '), 'galat');
    };
  },
  tampilAkunBaru(daftar) {
    const j = jendela('Akun siswa siap', `<p>Simpan atau cetak sekarang. <b>PIN tidak bisa dilihat lagi</b> setelah jendela ini ditutup (tapi bisa dibuat ulang).</p>
      <div class="tabel-geser"><table class="tabel"><thead><tr><th>Nama</th><th>Kelas</th><th>Username</th><th>PIN</th></tr></thead><tbody>${daftar.map(s => `<tr><td>${esc(s.nama)}</td><td>${s.kelas}${esc(s.rombel || '')}</td><td><code>${esc(s.username)}</code></td><td><code>${esc(s.pin)}</code></td></tr>`).join('')}</tbody></table></div>
      <div class="baris-tombol"><button class="tombol garis" id="ak-csv">⬇️ Unduh CSV</button><button class="tombol" id="ak-cetak">🖨️ Cetak kartu masuk</button></div>`, { lebar: true, tetap: true });
    $('#ak-csv', j.el).onclick = () => unduhCSV('akun-siswa-baru.csv', [['Nama', 'Kelas', 'Rombel', 'Username', 'PIN'], ...daftar.map(s => [s.nama, s.kelas, s.rombel, s.username, s.pin])]);
    $('#ak-cetak', j.el).onclick = () => cetakHTML('Kartu masuk Kelas Juara', kartuMasukHTML(daftar, this.d.atur.sekolah));
  },
  imporSiswa() {
    const j = jendela('Impor siswa dari Excel', `<ol class="kecil" style="margin-top:0"><li>Di Excel, susun kolom: <b>Nama | Kelas | Rombel | Agama</b>. Kolom Username dan PIN boleh ditambahkan sesudahnya; kalau kosong dibuat otomatis. Agama: Islam, Kristen, Katolik, Hindu, Buddha, atau Khonghucu.</li>
      <li>Blok semua baris, salin (Ctrl+C), lalu tempel (Ctrl+V) di kotak ini.</li></ol>
      <textarea id="im-t" placeholder="Budi Santoso&#9;3&#9;A&#9;Islam&#10;Siti Aminah&#9;3&#9;A&#9;Kristen" style="min-height:160px"></textarea>
      <div class="baris"><div><label for="im-k">Kelas bila kolom kelas kosong</label><select id="im-k">${this.pilihanKelas(this.filter.kelas || 1, false)}</select></div></div>
      <div id="im-pra"></div><div class="baris-tombol"><button class="tombol garis" id="im-cek">Periksa</button><button class="tombol" id="im-simpan" disabled>Simpan semua</button></div>`, { lebar: true });
    let baris = [];
    const terpakai = new Set(this.data.map(s => s.username));
    $('#im-cek', j.el).onclick = () => {
      const dipakai = new Set(terpakai);
      baris = $('#im-t', j.el).value.split(/\r?\n/).map(l => l.split(/\t|;/).map(x => x.trim())).filter(c => c[0] && !/^nama$/i.test(c[0]))
        .map(c => {
          const k = +String(c[1] || '').replace(/\D/g, '') || +$('#im-k', j.el).value, sisa = c.slice(3);
          const ag = sisa.map(agamaNorm).find(Boolean) || '', pinK = sisa.find(x => /^\d{4,6}$/.test(x) && !pinLemah(x) && x.length >= this.pinN());
          const u = (sisa.find(x => /^[a-z0-9_.]{3,20}$/i.test(x) && !agamaNorm(x) && !/^\d+$/.test(x)) || '').toLowerCase();
          return { nama: c[0], kelas: k, rombel: (c[2] || '').toUpperCase(), agama: ag, username: u && !dipakai.has(u) ? (dipakai.add(u), u) : buatUsername(c[0], dipakai), pin: pinK || pinAcak(this.pinN()) };
        });
      const tanpa = baris.filter(s => !s.agama).length;
      $('#im-pra', j.el).innerHTML = baris.length ? `<p class="info">${baris.length} siswa siap disimpan.${tanpa ? ` <b>${tanpa}</b> belum ada agamanya (bisa diisi nanti).` : ''}</p><div class="tabel-geser" style="max-height:260px"><table class="tabel"><thead><tr><th>Nama</th><th>Kelas</th><th>Agama</th><th>Username</th><th>PIN</th></tr></thead><tbody>${baris.map(s => `<tr><td>${esc(s.nama)}</td><td>${s.kelas}${esc(s.rombel)}</td><td>${esc(s.agama || '–')}</td><td>${esc(s.username)}</td><td>${s.pin}</td></tr>`).join('')}</tbody></table></div>` : '<div class="galat">Tidak ada baris yang terbaca.</div>';
      $('#im-simpan', j.el).disabled = !baris.length;
    };
    $('#im-simpan', j.el).onclick = async () => {
      const btn = $('#im-simpan', j.el); btn.disabled = true;
      const jadi = [], gagal = [];
      for (let i = 0; i < baris.length; i += 25) {
        btn.textContent = `Menyimpan ${Math.min(i + 25, baris.length)}/${baris.length}…`;
        let pak = baris.slice(i, i + 25);
        for (let ulang = 0; ulang < 2 && pak.length; ulang++) {
          const r = await this.panggil('kj_g_siswa_tambah', { p_daftar: pak }); if (!r.ok) { gagal.push(...pak.map(s => ({ ...s, alasan: 'gagal tersambung' }))); break; }
          const gg = new Map(r.gagal.map(g => [g.username, g.alasan]));
          jadi.push(...pak.filter(s => !gg.has(s.username)));
          const dobel = pak.filter(s => gg.get(s.username) === 'username sudah dipakai');
          gagal.push(...pak.filter(s => gg.has(s.username) && gg.get(s.username) !== 'username sudah dipakai').map(s => ({ ...s, alasan: gg.get(s.username) })));
          const dipakai = new Set([...terpakai, ...jadi.map(s => s.username)]);
          pak = dobel.map(s => ({ ...s, username: buatUsername(s.nama, dipakai) }));
          if (ulang === 1) gagal.push(...pak.map(s => ({ ...s, alasan: 'username bentrok' })));
        }
      }
      j.tutup();
      if (gagal.length) toast(`${gagal.length} baris gagal: ${gagal.slice(0, 3).map(g => g.nama + ' (' + g.alasan + ')').join(', ')}`, 'galat');
      if (jadi.length) { toast(`${jadi.length} akun dibuat.`, 'ok'); this.tampilAkunBaru(jadi); }
      await this.segarkan(); this.halSiswa();
    };
  },
  ubahSiswa(s) {
    const j = jendela('Ubah ' + s.nama, `<form id="f-us"><label for="us-n">Nama</label><input id="us-n" value="${esc(s.nama)}" required maxlength="60">
      <div class="baris"><div><label for="us-k">Kelas</label><select id="us-k">${this.pilihanKelas(s.kelas, false)}</select></div><div><label for="us-r">Rombel</label><input id="us-r" value="${esc(s.rombel)}" maxlength="10"></div></div>
      <div class="baris"><div><label for="us-a">Agama</label><select id="us-a">${this.pilihanAgama(s.agama)}</select></div>
      <div><label for="us-s">Status</label><select id="us-s"><option value="aktif">Aktif</option><option value="menunggu">Menunggu persetujuan</option><option value="lulus">Lulus / arsip</option></select></div></div>
      <label for="us-p">PIN baru (kosongkan bila tidak diganti)</label><div class="baris"><input id="us-p" maxlength="6" inputmode="numeric" autocomplete="off"><button type="button" class="tombol abu kecil" style="flex:0 0 auto" id="us-acak">Acak</button></div>
      <p class="kecil abu-teks">Mengganti PIN akan mengeluarkan siswa dari semua perangkat dan membuka kunci akunnya.</p>
      <div class="baris-tombol" style="justify-content:space-between"><button type="button" class="tombol merah kecil" id="us-hapus">🗑️ Hapus akun</button><button class="tombol">Simpan</button></div></form>`);
    $('#us-s', j.el).value = s.status;
    $('#us-acak', j.el).onclick = () => $('#us-p', j.el).value = pinAcak(this.pinN());
    $('#f-us', j.el).onsubmit = async e => {
      e.preventDefault();
      const pin = $('#us-p', j.el).value.trim();
      if (pin && pinLemah(pin)) return toast('PIN terlalu mudah ditebak. Klik Acak atau pilih angka lain.', 'galat');
      const r = await this.panggil('kj_g_siswa_ubah', { p_username: s.username, p_data: { nama: $('#us-n', j.el).value, kelas: +$('#us-k', j.el).value, rombel: $('#us-r', j.el).value, status: $('#us-s', j.el).value, agama: $('#us-a', j.el).value, ...(pin ? { pin } : {}) } }, 'Tersimpan.');
      if (r.ok) { j.tutup(); if (pin) this.tampilAkunBaru([{ ...s, nama: $('#us-n', j.el).value, kelas: +$('#us-k', j.el).value, rombel: $('#us-r', j.el).value.toUpperCase(), pin }]); this.segarkan(); this.halSiswa(); }
    };
    $('#us-hapus', j.el).onclick = async () => {
      const r = await this.panggilSandi('kj_g_siswa_hapus', { p_username: s.username }, 'Hapus akun?', `Akun <b>${esc(s.nama)}</b> dan semua kemajuannya akan dihapus permanen.`, 'Hapus permanen', 'Akun dihapus.');
      if (r.ok) { j.tutup(); this.halSiswa(); }
    };
  },
  async resetPinMassal(nama) {
    if (!await tanya('Buat PIN baru?', `<b>${nama.length} siswa</b> akan mendapat PIN baru, lalu kartu masuk dicetak. PIN lama tidak berlaku lagi.`, 'Buat PIN baru')) return;
    const hasil = [];
    for (const u of nama) {
      const s = this.data.find(x => x.username === u), pin = pinAcak(this.pinN());
      toast(`Membuat PIN ${hasil.length + 1}/${nama.length}…`);
      const r = await this.panggil('kj_g_siswa_ubah', { p_username: u, p_data: { pin } });
      if (r.ok) hasil.push({ ...s, pin });
    }
    this.tampilAkunBaru(hasil);
  },
  naikKelas() {
    const j = jendela('Naik kelas (akhir tahun ajaran)', `<p>Semua siswa <b>kelas 1–5 naik satu kelas</b>. Siswa <b>kelas 6 menjadi "lulus"</b> (diarsipkan dan tidak bisa masuk lagi). Rombel tetap; ubah bila perlu.</p>
      <p>Kemajuan, koin, dan barang siswa tetap tersimpan.</p><label for="nk-k">Ketik <b>NAIK KELAS</b> untuk melanjutkan</label><input id="nk-k" autocomplete="off">
      <label for="nk-s">Kata sandi Anda</label><input id="nk-s" type="password" autocomplete="current-password">
      <div class="baris-tombol"><button class="tombol merah" id="nk-ok">Naikkan semua kelas</button></div>`);
    $('#nk-ok', j.el).onclick = async () => {
      const r = await this.panggil('kj_g_naik_kelas', { p_konfirmasi: $('#nk-k', j.el).value.trim(), p_sandi: $('#nk-s', j.el).value });
      if (r.ok) { toast(`${r.naik} siswa naik kelas, ${r.lulus} siswa lulus.`, 'ok'); j.tutup(); await this.segarkan(); this.halSiswa(); }
    };
  },
  async halDetail(u) {
    this.shell('siswa', 'Detail Siswa', '<div class="memuat">Memuat…</div>', `<a class="tombol kecil abu" href="#/siswa">← Daftar siswa</a><button class="tombol kecil garis" data-aksi="cetak">🖨️ Cetak laporan</button>`);
    const r = await this.ambil('kj_g_siswa_detail', { p_username: u }); if (!r) return;
    const s = r.siswa, lv = level(s.xp);
    $('#isi').innerHTML = `<div class="kartu baris" style="flex-wrap:nowrap">${komo(s.avatar, 90)}<div><h2 style="margin:0">${esc(s.nama)}</h2>
      <div>Kelas ${s.kelas}${esc(s.rombel)} · <code>${esc(s.username)}</code> · ${s.status} · agama ${s.agama ? esc(s.agama) : '<span class="pita kuning">belum diisi</span>'}</div><div class="kecil abu-teks">Level ${lv.L} (${lv.gelar}) · ${angka(s.xp)} XP · ${angka(s.koin)} koin · runtun ${s.runtun} (terbaik ${s.runtun_maks}) · terakhir aktif ${sejak(s.terakhir)} · ${s.sesi ? s.sesi + ' perangkat sedang masuk' : 'tidak sedang masuk'}</div>
      ${s.terkunci ? `<div class="galat" style="margin-top:.4rem">🔒 Akun terkunci ${s.terkunci} menit lagi karena PIN salah berkali-kali. <button class="tombol kecil" id="d-buka">Buka kunci</button></div>` : ''}</div></div>
      ${raporHTML(r, s)}`;
    const db = $('#d-buka'); if (db) db.onclick = async () => { const x = await this.panggil('kj_g_buka_kunci', { p_kunci: 's:' + s.username }, 'Kunci akun dibuka.'); if (x.ok) this.halDetail(u); };
  },

  /* ---------------- PR ---------------- */
  async halPR() {
    this.shell('pr', 'Pekerjaan Rumah', '<div class="memuat">Memuat…</div>', `<a class="tombol kecil" href="#/pr-buat">➕ Buat PR</a>`);
    const r = await this.ambil('kj_g_pr_daftar', {}); if (!r) return;
    this.daftarPR = r.pr;
    const now = new Date();
    $('#isi').innerHTML = `<div class="kartu">${r.pr.length ? `<div class="tabel-geser"><table class="tabel"><thead><tr><th>Judul</th><th>Kelas</th><th>Mapel</th><th>Tenggat</th><th>Terkumpul</th><th class="angka">Rata-rata</th><th></th></tr></thead><tbody>
      ${r.pr.map(p => { const st = new Date(p.mulai) > now ? '<span class="pita biru">Belum mulai</span>' : new Date(p.tenggat) < now ? '<span class="pita">Selesai</span>' : '<span class="pita hijau">Aktif</span>';
        return `<tr class="klik" data-ke="pr-hasil|${p.id}"><td><b>${esc(p.judul)}</b><br><span class="kecil abu-teks">${p.jumlah} soal · oleh ${esc(p.guru)}</span></td><td>${p.kelas}${esc(p.rombel)}</td><td>${ikonMapel(p.mapel)} ${esc(p.mapel || 'Campuran')}</td>
          <td class="kecil">${tglJam(p.tenggat)}<br>${st}</td><td><div class="baris" style="flex-wrap:nowrap"><div class="bar biru" style="flex:1;min-width:60px"><i style="width:${p.target ? Math.round(100 * p.kumpul / p.target) : 0}%"></i></div><span class="kecil tebal">${p.kumpul}/${p.target}</span></div></td>
          <td class="angka">${p.rata ?? '–'}</td><td>${p.perlu ? `<span class="pita kuning">${p.perlu} perlu dinilai</span>` : ''}</td></tr>`; }).join('')}</tbody></table></div>`
      : '<p class="kosong">Belum ada PR. Klik ➕ Buat PR untuk memberi tugas dari Bank Soal.</p>'}</div>`;
  },
  async formPR(id, isi = {}) {
    this.shell('pr', id ? 'Ubah PR' : 'Buat PR', '<div class="memuat">Memuat…</div>', `<a class="tombol kecil abu" href="#/pr">← Daftar PR</a>`);
    let lama = null;
    if (id) { if (!this.daftarPR) { const r = await this.panggil('kj_g_pr_daftar', {}); this.daftarPR = r.pr || []; } lama = this.daftarPR.find(p => p.id === id); if (!lama) { $('#isi').innerHTML = '<div class="galat">PR tidak ditemukan.</div>'; return; } }
    const F = { kelas: lama ? lama.kelas : (+isi.kelas || 1), mapel: lama ? lama.mapel : (isi.mapel || ''), materi: new Set(isi.materi ? [isi.materi] : []), terpilih: new Set(lama ? lama.soal : []), mode: lama ? 'pilih' : 'acak', topik: [], soal: [] };
    const besok = new Date(); besok.setDate(besok.getDate() + 3); besok.setHours(20, 0, 0, 0);
    $('#isi').innerHTML = `<form id="f-pr" class="kartu">
      <label for="pr-j">Judul PR</label><input id="pr-j" required maxlength="120" value="${esc(lama ? lama.judul : isi.materi ? 'Latihan ' + isi.materi : '')}" placeholder="contoh: Latihan Pecahan Minggu 2">
      <div class="baris"><div><label for="pr-k">Kelas</label><select id="pr-k">${this.pilihanKelas(F.kelas, false)}</select></div>
        <div><label for="pr-r">Rombel</label><select id="pr-r"></select></div><div><label for="pr-m">Mata pelajaran</label><select id="pr-m"></select></div></div>
      <div id="pr-info-agama"></div>
      <label>Topik (materi)</label><div id="pr-topik" class="grid" style="grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:.2rem .8rem"></div>
      <label>Cara memilih soal</label><div class="baris"><label class="cek"><input type="radio" name="mode" value="acak" ${F.mode === 'acak' ? 'checked' : ''}> Acak otomatis dari topik terpilih</label><label class="cek"><input type="radio" name="mode" value="pilih" ${F.mode === 'pilih' ? 'checked' : ''}> Pilih soal sendiri</label></div>
      <div id="mode-acak" class="baris"><div><label for="pr-n">Jumlah soal</label><input id="pr-n" type="number" min="1" max="50" value="10"></div><div><label class="cek" style="margin-top:2.2rem"><input type="checkbox" id="pr-u"> Sertakan soal uraian (dinilai guru)</label></div></div>
      <div id="mode-pilih" hidden><div class="pisah"><span class="info" style="margin:0"><b id="n-terpilih">0</b> soal dipilih</span><select id="pr-fj" style="max-width:200px" aria-label="Saring jenis soal"><option value="">Semua jenis</option><option value="pg">Pilihan ganda</option><option value="bs">Benar/Salah</option><option value="isian">Isian</option><option value="uraian">Uraian</option></select></div><div id="daftar-soal" style="max-height:480px;overflow:auto;margin-top:.5rem"></div></div>
      <div class="baris"><div><label for="pr-mulai">Mulai</label><input id="pr-mulai" type="datetime-local" value="${keLokal(lama ? lama.mulai : new Date())}"></div>
        <div><label for="pr-t">Tenggat</label><input id="pr-t" type="datetime-local" value="${keLokal(lama ? lama.tenggat : besok)}" required></div>
        <div><label for="pr-c">Kesempatan mengerjakan</label><select id="pr-c">${[1, 2, 3].map(n => `<option ${lama && lama.maks_coba === n ? 'selected' : ''}>${n}</option>`).join('')}</select></div>
        <div><label for="pr-kk">Kunci jawaban tampil</label><select id="pr-kk"><option value="selesai">Setelah kesempatan habis</option><option value="tenggat">Setelah tenggat</option><option value="tidak">Tidak ditampilkan</option></select></div></div>
      <label class="cek"><input type="checkbox" id="pr-a" ${!lama || lama.acak ? 'checked' : ''}> Acak urutan soal untuk tiap siswa</label>
      <label for="pr-cat">Catatan untuk siswa (boleh kosong)</label><textarea id="pr-cat" maxlength="1000" style="min-height:70px">${esc(lama ? lama.catatan : '')}</textarea>
      <div class="baris-tombol"><button class="tombol besar">💾 Simpan PR</button></div></form>`;
    if (lama) $('#pr-kk').value = lama.tampil_kunci;
    const isiRombel = () => { $('#pr-r').innerHTML = `<option value="">Semua rombel</option>` + this.rombelDari(F.kelas).map(r => `<option ${lama && lama.rombel === r ? 'selected' : ''}>${esc(r)}</option>`).join(''); };
    const muatTopik = async () => {
      const r = await this.panggil('kj_g_topik', { p_kelas: F.kelas }); if (!$('#pr-m')) return; F.topik = r.topik || [];
      const mp = [...new Set(F.topik.map(t => t.mapel))];
      if (!mp.includes(F.mapel)) F.mapel = mp[0] || '';
      $('#pr-m').innerHTML = mp.map(m => `<option ${m === F.mapel ? 'selected' : ''}>${esc(m)}</option>`).join('');
      gambarTopik();
    };
    const gambarTopik = () => {
      const ag = agamaMapel(F.mapel);
      $('#pr-info-agama').innerHTML = ag ? `<div class="info kecil">🙏 PR ${esc(F.mapel)} hanya dikirim ke siswa beragama <b>${esc(ag)}</b> di kelas ini.</div>` : '';
      $('#pr-topik').innerHTML = F.topik.filter(t => t.mapel === F.mapel).map(t => `<label class="cek kecil"><input type="checkbox" class="cek-topik" value="${esc(t.materi)}" ${F.materi.has(t.materi) ? 'checked' : ''}> ${esc(t.materi)} <span class="abu-teks">(${t.pg + (t.bs || 0) + t.isian} otomatis${t.uraian ? ', ' + t.uraian + ' uraian' : ''})</span></label>`).join('') || '<p class="kosong">Tidak ada topik.</p>';
      $$('.cek-topik').forEach(c => c.onchange = () => { c.checked ? F.materi.add(c.value) : F.materi.delete(c.value); if (F.mode === 'pilih') muatSoal(); });
      if (F.mode === 'pilih') muatSoal();
    };
    const muatSoal = async () => {
      $('#daftar-soal').innerHTML = '<div class="memuat">Memuat soal…</div>';
      const r = await this.panggil('kj_g_soal', { p_kelas: F.kelas, p_mapel: F.mapel, p_materi: null }); if (!$('#daftar-soal')) return;
      F.soal = (r.soal || []); F.bacaan = r.bacaan || {}; gambarSoal();
    };
    const gambarSoal = () => {
      const fj = $('#pr-fj').value, daftar = F.soal.filter(q => (!F.materi.size || F.materi.has(q.materi) || F.terpilih.has(q.id)) && (!fj || q.jenis === fj));
      $('#daftar-soal').innerHTML = daftar.map(q => `<label class="kartu-soal ${F.terpilih.has(q.id) ? 'pilih' : ''}" style="display:flex;gap:.7rem;cursor:pointer"><input type="checkbox" class="cek-soal" value="${q.id}" ${F.terpilih.has(q.id) ? 'checked' : ''}>
        <div style="flex:1"><div class="pisah"><span class="pita ${q.jenis === 'uraian' ? 'kuning' : 'biru'}">${NAMA_JENIS[q.jenis] || esc(q.jenis)}</span><span class="kecil abu-teks">${esc(q.materi)}</span></div>
        ${q.bacaan && F.bacaan[q.bacaan] ? `<div class="kecil abu-teks">📄 Bacaan: ${esc(F.bacaan[q.bacaan].judul || '')}</div>` : ''}<div>${kaya(q.soal)}</div>${gbrSoal(q)}
        ${q.jenis === 'pg' ? `<div class="kecil">${q.opsi.map((o, i) => `${'ABCD'[i]}. ${kaya(o)}`).join(' &nbsp; ')}</div>` : ''}<div class="kecil" style="color:var(--hijau)">Kunci: <b>${kaya(q.kunci_teks)}</b></div></div></label>`).join('') || '<p class="kosong">Pilih topik dulu.</p>';
      $('#n-terpilih').textContent = F.terpilih.size;
      $$('.cek-soal').forEach(c => c.onchange = () => { c.checked ? F.terpilih.add(c.value) : F.terpilih.delete(c.value); c.closest('.kartu-soal').classList.toggle('pilih', c.checked); $('#n-terpilih').textContent = F.terpilih.size; });
    };
    const aturMode = () => { if (!$('#mode-acak')) return; $('#mode-acak').hidden = F.mode !== 'acak'; $('#mode-pilih').hidden = F.mode !== 'pilih'; if (F.mode === 'pilih' && !F.soal.length) muatSoal(); };
    $('#pr-k').onchange = e => { F.kelas = +e.target.value; F.materi.clear(); F.terpilih.clear(); F.soal = []; isiRombel(); muatTopik(); };
    $('#pr-m').onchange = e => { F.mapel = e.target.value; F.materi.clear(); F.soal = []; gambarTopik(); };
    $('#pr-fj').onchange = gambarSoal;
    $$('input[name=mode]').forEach(r => r.onchange = () => { F.mode = r.value; aturMode(); });
    isiRombel(); await muatTopik(); aturMode();
    $('#f-pr').onsubmit = async e => {
      e.preventDefault();
      const data = { judul: $('#pr-j').value, kelas: F.kelas, rombel: $('#pr-r').value, mapel: F.mapel, mulai: new Date($('#pr-mulai').value).toISOString(), tenggat: new Date($('#pr-t').value).toISOString(),
        maks_coba: +$('#pr-c').value, tampil_kunci: $('#pr-kk').value, acak: $('#pr-a').checked, catatan: $('#pr-cat').value, ...(id ? { id } : {}) };
      if (F.mode === 'pilih') { if (!F.terpilih.size) return toast('Centang minimal 1 soal.', 'galat'); data.soal = [...F.terpilih]; }
      else { if (!F.materi.size) return toast('Centang minimal 1 topik.', 'galat'); data.materi = [...F.materi]; data.jumlah = +$('#pr-n').value; data.uraian = $('#pr-u').checked; }
      const r = await this.panggil('kj_g_pr_simpan', { p_data: data }, id ? 'PR diperbarui.' : 'PR dibuat dan sudah tampil untuk siswa.');
      if (r.ok) { this.daftarPR = null; ke('pr-hasil', r.id); }
    };
  },
  async halHasilPR(id) {
    this.shell('pr', 'Hasil PR', '<div class="memuat">Memuat…</div>', `<a class="tombol kecil abu" href="#/pr">← Daftar PR</a><a class="tombol kecil garis" href="#/pr-ubah/${id}">✏️ Ubah</a><button class="tombol kecil garis" id="pr-csv">⬇️ CSV</button><button class="tombol kecil merah" id="pr-hapus">🗑️</button>`);
    const r = await this.ambil('kj_g_pr_hasil', { p_id: id }); if (!r) return;
    this.hasilPR = r;
    const p = r.pr, kumpul = r.siswa.filter(s => s.coba > 0), nilai = kumpul.map(s => +s.nilai_terbaik), tenggat = new Date(p.tenggat);
    const butir = r.soal.map(q => { const dj = kumpul.filter(s => s.hasil && q.id in s.hasil); return { q, n: dj.length, b: dj.filter(s => s.hasil[q.id] === true).length, u: dj.filter(s => s.nilai_uraian && q.id in s.nilai_uraian).reduce((a, s) => a + +s.nilai_uraian[q.id], 0) }; });
    const status = s => !s.coba ? '<span class="pita merah">Belum</span>' : s.perlu_dinilai ? '<span class="pita kuning">Perlu dinilai</span>' : new Date(s.selesai) > tenggat ? '<span class="pita">Terlambat</span>' : '<span class="pita hijau">Selesai</span>';
    $('#isi').innerHTML = `<div class="kartu"><h2 style="margin:0">${esc(p.judul)}</h2><div class="abu-teks">Kelas ${p.kelas}${esc(p.rombel) || ' (semua rombel)'} · ${esc(p.mapel || 'Campuran')} · ${r.soal.length} soal · tenggat ${tglJam(p.tenggat)}</div>${p.catatan ? `<div class="kecil">📌 ${esc(p.catatan)}</div>` : ''}</div>
      <div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(140px,1fr))"><div class="stat"><b>${kumpul.length}/${r.siswa.length}</b><span>terkumpul</span></div>
        <div class="stat"><b>${nilai.length ? Math.round(nilai.reduce((a, b) => a + b, 0) / nilai.length) : '–'}</b><span>rata-rata</span></div><div class="stat"><b>${nilai.length ? Math.max(...nilai) : '–'}</b><span>tertinggi</span></div>
        <div class="stat"><b>${nilai.length ? Math.min(...nilai) : '–'}</b><span>terendah</span></div><div class="stat"><b>${kumpul.filter(s => s.perlu_dinilai).length}</b><span>perlu dinilai</span></div></div>
      <div class="kartu"><h2>Siswa</h2><div class="tabel-geser"><table class="tabel"><thead><tr><th>Nama</th><th>Status</th><th class="angka">Nilai</th><th class="angka">Benar</th><th>Dikumpulkan</th><th></th></tr></thead><tbody>
        ${r.siswa.map(s => `<tr><td><b>${esc(s.nama)}</b> <span class="kecil abu-teks">${esc(s.rombel)}</span></td><td>${status(s)}</td><td class="angka tebal">${s.nilai_terbaik ?? '–'}</td><td class="angka">${s.coba ? s.benar + '/' + s.jumlah : ''}</td>
          <td class="kecil">${s.selesai ? tglJam(s.selesai) + (s.coba > 1 ? ` (${s.coba}×)` : '') : ''}</td>
          <td style="white-space:nowrap">${s.coba ? `<button class="tombol kecil ${s.perlu_dinilai ? 'kuning' : 'abu'}" data-lihat="${esc(s.username)}">${s.perlu_dinilai ? '✍️ Nilai' : '👁️ Jawaban'}</button> <button class="tombol kecil abu" data-reset="${esc(s.username)}" title="Izinkan mengerjakan ulang">↺</button>` : ''}</td></tr>`).join('')}</tbody></table></div></div>
      <div class="kartu"><h2>Analisis butir soal</h2><p class="kecil abu-teks">Persentase siswa yang menjawab benar. Soal dengan persentase rendah perlu dibahas ulang di kelas.</p>
        ${butir.map((x, i) => { const pct = x.n ? Math.round(100 * (x.q.jenis === 'uraian' ? x.u : x.b) / x.n) : null; return `<div class="kartu-soal"><div class="pisah"><b>${i + 1}.</b><span class="kecil abu-teks">${esc(x.q.materi)} · ${x.q.jenis}</span></div><div>${kaya(x.q.soal)}</div>
          <div class="kecil" style="color:var(--hijau)">${x.q.jenis === 'uraian' ? 'Contoh jawaban' : 'Kunci'}: <b>${kaya(x.q.kunci_teks)}</b></div>
          <div class="hbar"><span class="kecil">${x.n} menjawab</span><div class="bar ${pct >= 70 ? 'hijau' : 'biru'}"><i style="width:${pct || 0}%"></i></div><b>${pct == null ? '–' : pct + '%'}</b></div></div>`; }).join('')}</div>`;
    $$('[data-lihat]').forEach(b => b.onclick = () => this.lihatJawaban(r.siswa.find(s => s.username === b.dataset.lihat)));
    $$('[data-reset]').forEach(b => b.onclick = async () => { if (!await tanya('Izinkan mengerjakan ulang?', 'Jawaban dan nilai siswa ini untuk PR ini akan dihapus, dan ia bisa mengerjakan dari awal.', 'Hapus & izinkan', true)) return; const x = await this.panggil('kj_g_pr_reset', { p_id: id, p_username: b.dataset.reset }, 'Siswa bisa mengerjakan ulang.'); if (x.ok && location.hash === '#/pr-hasil/' + id) this.halHasilPR(id); });
    $('#pr-hapus').onclick = async () => { if (!await tanya('Hapus PR?', 'PR dan semua jawaban siswa untuk PR ini akan dihapus permanen.', 'Hapus permanen', true)) return; const x = await this.panggil('kj_g_pr_hapus', { p_id: id }, 'PR dihapus.'); if (x.ok) { this.daftarPR = null; ke('pr'); } };
    $('#pr-csv').onclick = () => unduhCSV(`hasil-pr-${id}.csv`, [['Nama', 'Rombel', 'Status', 'Nilai terbaik', 'Nilai terakhir', 'Benar', 'Jumlah soal', 'Dikumpulkan', 'Percobaan', ...r.soal.map((q, i) => 'S' + (i + 1))],
      ...r.siswa.map(s => [s.nama, s.rombel, !s.coba ? 'Belum' : s.perlu_dinilai ? 'Perlu dinilai' : new Date(s.selesai) > tenggat ? 'Terlambat' : 'Selesai', s.nilai_terbaik ?? '', s.nilai ?? '', s.coba ? s.benar : '', s.coba ? s.jumlah : '', s.selesai ? new Date(s.selesai).toLocaleString('id-ID') : '', s.coba,
        ...r.soal.map(q => !s.hasil || !(q.id in s.hasil) ? '' : q.jenis === 'uraian' ? (s.nilai_uraian && q.id in s.nilai_uraian ? Math.round(100 * s.nilai_uraian[q.id]) + '%' : 'belum dinilai') : s.hasil[q.id] ? 1 : 0)])]);
  },
  lihatJawaban(s) {
    const r = this.hasilPR, nilaiU = { ...(s.nilai_uraian || {}) };
    const j = jendela('Jawaban ' + s.nama, `${r.soal.map((q, i) => { const jw = (s.jawaban || {})[q.id] || '', h = s.hasil ? s.hasil[q.id] : undefined; return `<div class="kartu-soal"><div class="pisah"><b>${i + 1}. ${q.jenis === 'uraian' ? '✍️' : h ? '✅' : '❌'}</b><span class="kecil abu-teks">${esc(q.materi)}</span></div>
      ${q.bacaan && r.bacaan[q.bacaan] ? `<details class="kecil"><summary>📄 Bacaan</summary>${kaya(r.bacaan[q.bacaan].teks)}</details>` : ''}<div>${kaya(q.soal)}</div>${gbrSoal(q)}
      <div class="kecil" style="margin-top:.3rem">Jawaban siswa: <b>${q.jenis === 'pg' && jw ? jw.toUpperCase() + '. ' + kaya(q.opsi['abcd'.indexOf(jw)] || '') : esc(teksJawab(q, jw) || '—').replace(/\n/g, '<br>')}</b></div>
      <div class="kecil" style="color:var(--hijau)">${q.jenis === 'uraian' ? 'Contoh jawaban' : 'Kunci'}: <b>${kaya(q.kunci_teks)}</b></div>
      ${q.jenis === 'uraian' ? `<div class="baris" role="radiogroup" aria-label="Nilai soal ${i + 1}" style="margin-top:.4rem">${[0, 0.25, 0.5, 0.75, 1].map(v => `<label class="cek kecil" style="flex:0 0 auto"><input type="radio" name="u-${q.id}" value="${v}" ${nilaiU[q.id] != null && +nilaiU[q.id] === v ? 'checked' : ''}> ${v * 100}%</label>`).join('')}</div>` : ''}</div>`; }).join('')}
      ${r.soal.some(q => q.jenis === 'uraian') ? '<div class="baris-tombol"><button class="tombol" id="simpan-u">💾 Simpan nilai uraian</button></div>' : ''}`, { lebar: true });
    const b = $('#simpan-u', j.el);
    if (b) b.onclick = async () => {
      const nv = {}; r.soal.filter(q => q.jenis === 'uraian').forEach(q => { const c = $(`input[name="u-${q.id}"]:checked`, j.el); if (c) nv[q.id] = +c.value; });
      const x = await this.panggil('kj_g_pr_nilai', { p_id: r.pr.id, p_username: s.username, p_nilai: nv }, 'Nilai disimpan.');
      if (x.ok) { j.tutup(); if (location.hash === '#/pr-hasil/' + r.pr.id) this.halHasilPR(r.pr.id); }
    };
  },

  /* ---------------- ANALISIS ---------------- */
  async halAnalisis(kelas, rombel) {
    kelas = kelas || bacaLokal('g_kelas', '1'); rombel = rombel || '';
    this.shell('analisis', 'Analisis Kelas', '<div class="memuat">Menganalisis…</div>');
    const r = await this.ambil('kj_g_analisis', { p_kelas: +kelas, p_rombel: rombel }); if (!r) return;
    tulisLokal('g_kelas', kelas);
    const mp = [...new Set(r.topik.map(t => t.mapel))], fm = bacaLokal('g_mapel_' + kelas, '');
    const urut = r.topik.filter(t => !fm || t.mapel === fm).sort((a, b) => (a.rata ?? 999) - (b.rata ?? 999));
    $('#isi').innerHTML = `<div class="kartu baris"><select id="an-k" aria-label="Kelas">${this.pilihanKelas(kelas, false)}</select>
        <select id="an-r" aria-label="Rombel"><option value="">Semua rombel</option>${this.rombelDari(kelas).map(x => `<option ${x === rombel ? 'selected' : ''}>${esc(x)}</option>`).join('')}</select>
        <select id="an-m" aria-label="Mapel"><option value="">Semua mapel</option>${mp.map(m => `<option ${m === fm ? 'selected' : ''}>${esc(m)}</option>`).join('')}</select></div>
      <div class="kartu"><h2>Penguasaan topik (${r.peserta} siswa)</h2><p class="kecil abu-teks">Diurutkan dari yang paling lemah. Penguasaan = rata-rata skor siswa yang sudah berlatih topik itu (0–100). Ketepatan = jawaban benar 30 hari terakhir.</p>
        <div class="tabel-geser"><table class="tabel"><thead><tr><th>Topik</th><th class="angka">Berlatih</th><th style="min-width:160px">Penguasaan</th><th class="angka">Ketepatan</th><th class="angka">🥇</th><th></th></tr></thead><tbody>
        ${urut.map(t => `<tr><td><span class="kecil abu-teks">${ikonMapel(t.mapel)} ${esc(t.mapel)}</span><br><b>${esc(t.materi)}</b></td><td class="angka">${t.berlatih}/${r.peserta}</td>
          <td>${t.rata == null ? '<span class="kecil abu-teks">belum ada data</span>' : `<div class="baris" style="flex-wrap:nowrap"><div class="bar ${t.rata >= 65 ? 'hijau' : 'biru'}" style="flex:1"><i style="width:${t.rata}%"></i></div><b class="kecil">${t.rata}</b></div>`}</td>
          <td class="angka">${t.total ? Math.round(100 * t.benar / t.total) + '%' : '–'}</td><td class="angka">${t.emas}</td>
          <td><a class="tombol kecil garis" href="#/pr-buat/${kelas}/${encodeURIComponent(t.mapel)}/${encodeURIComponent(t.materi)}">PR</a></td></tr>`).join('')}</tbody></table></div></div>
      <div class="grid dua"><div class="kartu"><h2>Soal paling sulit (30 hari)</h2>${r.sulit.length ? r.sulit.map(q => `<div class="kartu-soal"><div class="pisah"><span class="pita merah">${Math.round(100 * q.benar / q.total)}% benar (${q.total}×)</span><span class="kecil abu-teks">${esc(q.mapel)} · ${esc(q.materi)}</span></div><div>${kaya(q.soal)}</div><div class="kecil" style="color:var(--hijau)">Kunci: <b>${kaya(q.kunci_teks)}</b></div></div>`).join('') : '<p class="kosong">Belum cukup data (minimal 3 jawaban per soal).</p>'}</div>
        <div class="kartu"><h2>Siswa yang perlu bantuan</h2><p class="kecil abu-teks">Ketepatan di bawah 60% (minimal 10 jawaban dalam 30 hari).</p>${r.bantuan.length ? `<ul class="daftar">${r.bantuan.map(s => `<li class="pisah"><a href="#/detail/${encodeURIComponent(s.username)}"><b>${esc(s.nama)}</b></a><span class="pita kuning">${Math.round(100 * s.benar / s.total)}% dari ${s.total}</span></li>`).join('')}</ul>` : '<p class="kosong">Tidak ada. 👍</p>'}</div></div>`;
    $('#an-k').onchange = e => ke('analisis', e.target.value);
    $('#an-r').onchange = e => ke('analisis', kelas, e.target.value);
    $('#an-m').onchange = e => { tulisLokal('g_mapel_' + kelas, e.target.value); this.halAnalisis(kelas, rombel); };
  },

  /* ---------------- MATERI ---------------- */
  async halMateri(kelas) {
    kelas = kelas || bacaLokal('g_kelas', '1');
    this.shell('materi', 'Materi Pelajaran', '<div class="memuat">Memuat…</div>');
    const r = await this.ambil('kj_g_topik', { p_kelas: +kelas }); if (!r) return;
    tulisLokal('g_kelas', kelas);
    const per = {}; r.topik.forEach(t => (per[t.mapel] = per[t.mapel] || []).push(t));
    const bawaan = {}; for (const t of r.topik) if (await materiBawaan(kelas, t.mapel, t.materi)) bawaan[t.mapel + '|' + t.materi] = 1;
    if (!$('#isi')) return;
    const ada = r.topik.filter(t => t.ada_materi || bawaan[t.mapel + '|' + t.materi]).length;
    $('#isi').innerHTML = `<div class="kartu pisah"><select id="mt-k" aria-label="Kelas" style="max-width:220px">${this.pilihanKelas(kelas, false)}</select><span class="tebal">${ada} dari ${r.topik.length} topik sudah punya ringkasan materi</span></div><div class="info kecil">Topik berlabel <b>bawaan</b> memakai ringkasan siap pakai dari Kelas Juara (tersedia untuk semua 12 mapel). Buka lalu simpan bila ingin mengubahnya.</div>
      <p class="kecil abu-teks">Topik diambil dari Bank Soal. Klik topik untuk menulis atau mengubah ringkasan materi yang dibaca siswa sebelum latihan.</p>
      <div class="grid dua">${Object.keys(per).map(m => `<div class="kartu"><h3>${ikonMapel(m)} ${esc(m)}</h3><ul class="daftar">${per[m].map(t => `<li class="pisah"><a href="#/materi-edit/${kelas}/${encodeURIComponent(m)}/${encodeURIComponent(t.materi)}">${esc(t.materi)}</a>${t.ada_materi ? '<span class="pita hijau">✓ ditulis guru</span>' : bawaan[t.mapel + '|' + t.materi] ? '<span class="pita biru">bawaan</span>' : '<span class="pita">belum</span>'}</li>`).join('')}</ul></div>`).join('')}</div>`;
    $('#mt-k').onchange = e => ke('materi', e.target.value);
  },
  async editMateri(kelas, mapel, materi) {
    this.shell('materi', esc(materi), '<div class="memuat">Memuat…</div>', `<a class="tombol kecil abu" href="#/materi/${kelas}">← Daftar topik</a>`);
    const r = await this.ambil('kj_g_materi', { p_kelas: kelas, p_mapel: mapel, p_materi: materi }); if (!r) return;
    const bawaan = r.isi.trim() ? '' : await materiBawaan(kelas, mapel, materi); if (bawaan) r.isi = bawaan;
    if (!$('#isi')) return;
    $('#isi').innerHTML = `<div class="kartu">${bawaan ? '<div class="info kecil">Ini ringkasan <b>bawaan</b> Kelas Juara. Siswa sudah melihatnya. Ubah lalu simpan bila ingin menyesuaikan.</div>' : ''}<div class="abu-teks">Kelas ${kelas} · ${ikonMapel(mapel)} ${esc(mapel)}${r.diubah ? ` · terakhir diubah ${sejak(r.diubah)}${r.oleh ? ' oleh ' + esc(r.oleh) : ''}` : ''}</div>
      <div class="alat-md">${[['## ', 'Judul'], ['**', 'Tebal'], ['==', 'Sorot'], ['- ', '• Daftar'], ['1. ', '1. Urutan'], ['> 💡 ', 'Kotak Ingat'], ['|tabel', 'Tabel'], ['{1/2}', 'Pecahan'], ['^2', 'Pangkat'], ['[你好|nǐ hǎo]', 'Hanzi+pinyin']].map(([k, l]) => `<button type="button" class="tombol kecil abu" data-md="${esc(k)}">${esc(l)}</button>`).join('')}</div>
      <div class="editor"><div><label for="md-isi">Tulis materi</label><textarea id="md-isi" spellcheck="true">${esc(r.isi)}</textarea></div><div><label>Pratinjau (seperti dilihat siswa)</label><div class="pratinjau isi-materi" id="md-pra"></div></div></div>
      <label for="md-v">Video YouTube (boleh kosong)</label><input id="md-v" value="${esc(r.video)}" placeholder="https://www.youtube.com/watch?v=...">
      <details class="kecil" style="margin-top:.6rem"><summary class="tebal">Panduan format</summary><p><code>## Judul</code> · <code>**tebal**</code> · <code>==disorot==</code> · baris diawali <code>- </code> jadi daftar · <code>&gt; </code> jadi kotak "ingat" · <code>| a | b |</code> jadi tabel · <code>{3/4}</code> pecahan · <code>2{1/2}</code> pecahan campuran · <code>x^2</code> pangkat · <code>√{16}</code> akar · <code>[汉字|hàn zì]</code> hanzi dengan pinyin.</p></details>
      <div class="baris-tombol"><button class="tombol garis" id="md-contoh">Lihat soal topik ini</button><button class="tombol besar" id="md-simpan">💾 Simpan materi</button></div></div><div id="md-soal"></div>`;
    const ta = $('#md-isi'), pra = () => $('#md-pra').innerHTML = md(ta.value) || '<p class="abu-teks">Pratinjau muncul di sini.</p>';
    ta.oninput = pra; pra();
    $$('[data-md]').forEach(b => b.onclick = () => {
      const k = b.dataset.md, a = ta.selectionStart, z = ta.selectionEnd, pilih = ta.value.slice(a, z);
      let sisip;
      if (k === '**' || k === '==') sisip = k + (pilih || 'teks') + k;
      else if (k === '|tabel') sisip = '\n| Kolom 1 | Kolom 2 |\n|---|---|\n| isi | isi |\n';
      else if (/^(## |- |1\. |> )/.test(k)) sisip = (a && ta.value[a - 1] !== '\n' ? '\n' : '') + k + pilih;
      else sisip = pilih ? (k === '^2' ? pilih + '^2' : k) : k;
      ta.setRangeText(sisip, a, z, 'end'); ta.focus(); pra();
    });
    $('#md-simpan').onclick = async () => { await this.panggil('kj_g_materi_simpan', { p_kelas: kelas, p_mapel: mapel, p_materi: materi, p_isi: ta.value, p_video: $('#md-v').value.trim() }, 'Materi tersimpan dan langsung tampil untuk siswa.'); };
    $('#md-contoh').onclick = async () => {
      const s = await this.panggil('kj_g_soal', { p_kelas: kelas, p_mapel: mapel, p_materi: materi }); if (!$('#md-soal')) return;
      $('#md-soal').innerHTML = `<div class="kartu"><h2>Soal di topik ini (${(s.soal || []).length})</h2>${(s.soal || []).map(q => `<div class="kartu-soal"><span class="pita">${NAMA_JENIS[q.jenis] || esc(q.jenis)}</span> ${kaya(q.soal)}${gbrSoal(q)}<div class="kecil" style="color:var(--hijau)">Kunci: ${kaya(q.kunci_teks)}</div></div>`).join('')}</div>`;
    };
  },

  /* ---------------- PENGUMUMAN ---------------- */
  async halPengumuman() {
    this.shell('pengumuman', 'Pengumuman', '<div class="memuat">Memuat…</div>');
    const r = await this.ambil('kj_g_pengumuman', {}); if (!r) return;
    $('#isi').innerHTML = `<form class="kartu" id="f-pg"><h2>Pengumuman baru</h2><div class="baris"><div><label for="pg-k">Untuk</label><select id="pg-k"><option value="">Semua siswa</option>${[1, 2, 3, 4, 5, 6].map(k => `<option value="${k}">Kelas ${k}</option>`).join('')}</select></div>
      <div><label for="pg-r">Rombel (kosong = semua)</label><input id="pg-r" maxlength="10"></div></div>
      <label for="pg-j">Judul</label><input id="pg-j" required maxlength="120"><label for="pg-i">Isi</label><textarea id="pg-i" maxlength="2000"></textarea>
      <div class="baris-tombol"><button class="tombol">📢 Kirim</button></div></form>
      <div class="kartu"><h2>Terkirim</h2>${r.daftar.length ? `<ul class="daftar">${r.daftar.map(a => `<li class="pisah"><span><b>${esc(a.judul)}</b> <span class="pita">${a.kelas ? 'Kelas ' + a.kelas + esc(a.rombel) : 'Semua'}</span><br><span class="kecil abu-teks">${esc(a.guru)} · ${tglJam(a.dibuat)}</span><div class="kecil">${esc(a.isi)}</div></span>${a.milik ? `<button class="tombol kecil abu" data-hapus="${a.id}" aria-label="Hapus">🗑️</button>` : ''}</li>`).join('')}</ul>` : '<p class="kosong">Belum ada.</p>'}<p class="kecil abu-teks">Siswa melihat pengumuman 30 hari terakhir di berandanya.</p></div>`;
    $('#f-pg').onsubmit = async e => { e.preventDefault(); const k = $('#pg-k').value; const x = await this.panggil('kj_g_pengumuman_simpan', { p_kelas: k ? +k : null, p_rombel: $('#pg-r').value, p_judul: $('#pg-j').value, p_isi: $('#pg-i').value }, 'Pengumuman terkirim.'); if (x.ok) this.halPengumuman(); };
    $$('[data-hapus]').forEach(b => b.onclick = async () => { if (await tanya('Hapus pengumuman?', 'Pengumuman ini tidak akan tampil lagi.', 'Hapus', true)) { await this.panggil('kj_g_pengumuman_hapus', { p_id: +b.dataset.hapus }); this.halPengumuman(); } });
  },

  /* ---------------- LAPORAN SOAL ---------------- */
  async halLaporan(semua) {
    this.shell('laporan', 'Laporan Soal dari Siswa', '<div class="memuat">Memuat…</div>', `<a class="tombol kecil garis" href="#/laporan${semua ? '' : '/semua'}">${semua ? 'Hanya yang belum selesai' : 'Tampilkan semua'}</a><a class="tombol kecil" href="../bank-soal/" target="_blank" rel="noopener">Buka Bank Soal ↗</a>`);
    const r = await this.ambil('kj_g_laporan', { p_semua: !!semua }); if (!r) return;
    $('#isi').innerHTML = `<p class="kecil abu-teks">Siswa melaporkan soal yang menurut mereka salah. Bila kunci memang perlu diperbaiki, ubah soalnya di aplikasi Bank Soal; perubahan langsung berlaku di Kelas Juara.</p>
      ${r.daftar.length ? r.daftar.map(l => `<div class="kartu"><div class="pisah"><span class="kecil abu-teks">Kelas ${l.kelas} · ${esc(l.mapel || '')} · ${esc(l.materi || '')} · ID <code>${esc(l.soal_id)}</code></span>${l.selesai ? '<span class="pita hijau">Selesai</span>' : `<button class="tombol kecil hijau" data-selesai="${l.id}">✓ Tandai selesai</button>`}</div>
        <div class="soal-teks" style="font-size:1.05rem">${kaya(l.soal || '(soal sudah dihapus)')}</div>${gbrSoal(l)}${l.jenis === 'pg' ? `<div class="kecil">${(l.opsi || []).map((o, i) => 'ABCD'[i] + '. ' + kaya(o)).join(' &nbsp; ')}</div>` : ''}
        <div class="kecil" style="color:var(--hijau)">Kunci: <b>${kaya(l.kunci_teks || '')}</b></div><div class="info kecil">🚩 ${esc(l.siswa)}: "${esc(l.alasan)}"${l.jawaban ? ` — jawabannya: <b>${esc(teksJawab(l, l.jawaban))}</b>` : ''} <span class="abu-teks">(${sejak(l.dibuat)})</span></div></div>`).join('') : '<div class="kartu kosong">Tidak ada laporan. 👍</div>'}`;
    $$('[data-selesai]').forEach(b => b.onclick = async () => { await this.panggil('kj_g_laporan_selesai', { p_id: +b.dataset.selesai }); this.halLaporan(semua); });
  },

  /* ---------------- PENGATURAN ---------------- */
  async halAtur() {
    await this.segarkan();
    const a = this.d.atur, adm = this.admin, dis = adm ? '' : 'disabled';
    this.shell('atur', 'Pengaturan', '');
    const aktif = Array.isArray(a.mapel_aktif) ? new Set(a.mapel_aktif) : null;
    $('#isi').innerHTML = `${adm ? '' : '<div class="info">Hanya admin yang bisa mengubah pengaturan.</div>'}
      <div class="grid dua"><div class="kartu"><h2>Sekolah & misi harian</h2>
        <label for="at-s">Nama sekolah</label><div class="baris"><input id="at-s" value="${esc(a.sekolah || '')}" maxlength="80" ${dis}><button class="tombol kecil" style="flex:0 0 auto" data-simpan="sekolah" ${dis}>Simpan</button></div>
        <div class="baris"><div><label for="at-n">Soal per misi</label><input id="at-n" type="number" min="3" max="20" value="${a.misi_jumlah}" ${dis}></div><div><label for="at-b">Buka</label><input id="at-b" type="time" value="${esc(a.misi_buka)}" ${dis}></div><div><label for="at-t">Tutup</label><input id="at-t" type="time" value="${esc(a.misi_tutup)}" ${dis}></div></div>
        <div class="baris-tombol"><button class="tombol kecil" id="at-misi" ${dis}>Simpan misi</button></div>
        <label class="cek"><input type="checkbox" data-sakelar="akhir_pekan_libur" ${a.akhir_pekan_libur ? 'checked' : ''} ${dis}> Sabtu–Minggu tidak memutus runtun</label>
        <label class="cek"><input type="checkbox" data-sakelar="peringkat" ${a.peringkat ? 'checked' : ''} ${dis}> Papan peringkat mingguan</label>
        <label class="cek"><input type="checkbox" data-sakelar="toko" ${a.toko ? 'checked' : ''} ${dis}> Toko avatar</label>
        <label class="cek"><input type="checkbox" data-sakelar="pendaftaran" ${a.pendaftaran ? 'checked' : ''} ${dis}> Siswa boleh mendaftar sendiri (perlu persetujuan guru)</label>
        <label for="at-pin">Panjang PIN siswa baru</label><div class="baris"><select id="at-pin" ${dis}><option value="4" ${this.pinN() === 4 ? 'selected' : ''}>4 angka (mudah untuk kelas rendah)</option><option value="6" ${this.pinN() === 6 ? 'selected' : ''}>6 angka (lebih aman)</option></select></div>
        <p class="kecil abu-teks">PIN yang mudah ditebak (1234, 1111, tahun) selalu ditolak. Akun terkunci sementara setelah 5 kali salah PIN.</p></div>
      <div class="kartu"><h2>Mata pelajaran yang dipakai</h2><p class="kecil abu-teks">Hanya mapel yang dicentang muncul di misi harian dan menu Belajar siswa.</p>
        <label class="cek"><input type="checkbox" id="mp-semua" ${!aktif ? 'checked' : ''} ${dis}> <b>Semua mapel</b></label>
        <div id="mp-daftar">${this.d.mapel.map(m => `<label class="cek"><input type="checkbox" class="mp" value="${esc(m)}" ${!aktif || aktif.has(m) ? 'checked' : ''} ${dis || (!aktif ? 'disabled' : '')}> ${ikonMapel(m)} ${esc(m)}</label>`).join('')}</div>
        <div class="baris-tombol"><button class="tombol kecil" id="mp-simpan" ${dis}>Simpan mapel</button></div></div></div>
      ${adm ? `<div class="kartu"><h2>Akun guru</h2><div id="daftar-guru" class="tabel-geser"><div class="memuat">Memuat…</div></div>
        <h3 style="margin-top:1rem">Tambah guru</h3>
        <form id="f-guru-baru"><div class="baris"><input id="gb-n" placeholder="Nama guru" required aria-label="Nama guru"><input id="gb-u" placeholder="Username" required autocapitalize="none" aria-label="Username guru">
        <input id="gb-s" type="password" placeholder="Kata sandi sementara" required minlength="8" autocomplete="new-password" aria-label="Kata sandi sementara"><select id="gb-p" aria-label="Peran"><option value="guru">Guru</option><option value="admin">Admin</option></select></div>
        <div id="gb-kelas-wadah"><span class="kecil tebal">Kelas yang diampu:</span> ${[1, 2, 3, 4, 5, 6].map(k => `<label class="cek kecil" style="display:inline-flex;margin-right:.6rem"><input type="checkbox" class="gb-kelas" value="${k}"> ${k}</label>`).join('')} <span class="kecil abu-teks">(kosong = semua kelas)</span></div>
        <p class="kecil abu-teks">Kata sandi sementara: ${this.ATURAN_SANDI} Guru wajib menggantinya saat pertama masuk.</p>
        <div class="baris-tombol"><button class="tombol">➕ Tambah guru</button></div></form></div>` : ''}`;
    if (!adm) return;
    const simpan = async (k, v) => { const r = await this.panggil('kj_g_atur', { p_kunci: k, p_nilai: v }, 'Tersimpan.'); if (r.ok) this.d.atur = r.atur; return r; };
    $('[data-simpan=sekolah]').onclick = () => simpan('sekolah', $('#at-s').value.trim());
    $('#at-misi').onclick = async () => { await simpan('misi_jumlah', +$('#at-n').value); await simpan('misi_buka', $('#at-b').value); await simpan('misi_tutup', $('#at-t').value); };
    $$('[data-sakelar]').forEach(c => c.onchange = () => simpan(c.dataset.sakelar, c.checked));
    $('#at-pin').onchange = e => simpan('pin_panjang', +e.target.value);
    $('#gb-p').onchange = e => { $('#gb-kelas-wadah').hidden = e.target.value === 'admin'; };
    $('#mp-semua').onchange = e => $$('.mp').forEach(c => { c.disabled = e.target.checked; if (e.target.checked) c.checked = true; });
    $('#mp-simpan').onclick = () => { const p = $$('.mp:checked').map(c => c.value); if (!$('#mp-semua').checked && !p.length) return toast('Centang minimal 1 mapel.', 'galat'); simpan('mapel_aktif', $('#mp-semua').checked ? null : p); };
    const muatGuru = async () => {
      const r = await this.ambil('kj_g_guru', {}); if (!r) return;
      $('#daftar-guru').innerHTML = `<table class="tabel"><thead><tr><th>Nama</th><th>Username</th><th>Peran</th><th>Kelas</th><th>Status</th><th>Terakhir masuk</th><th></th></tr></thead><tbody>${r.daftar.map(g => `<tr><td>${esc(g.nama)}</td><td><code>${esc(g.username)}</code></td><td>${g.peran === 'admin' ? 'Admin' : 'Guru'}</td>
        <td>${g.peran === 'admin' || !g.kelas ? 'Semua' : g.kelas.join(', ')}</td>
        <td>${g.terkunci ? `<span class="pita merah">🔒 ${g.terkunci} mnt</span>` : ''}${g.wajib_ganti ? '<span class="pita kuning">wajib ganti sandi</span>' : ''}${!g.terkunci && !g.wajib_ganti ? '<span class="pita hijau">aktif</span>' : ''}</td><td class="kecil">${sejak(g.terakhir)}</td>
        <td style="white-space:nowrap">${g.username !== this.d.guru.username ? `${g.terkunci ? `<button class="tombol kecil merah" data-buka-g="${esc(g.username)}">🔓</button> ` : ''}<button class="tombol kecil abu" data-ubah-g="${esc(g.username)}">✏️ Ubah</button> <button class="tombol kecil abu" data-sandi="${esc(g.username)}">🔑 Sandi sementara</button> <button class="tombol kecil merah" data-hapus-g="${esc(g.username)}" aria-label="Hapus">🗑️</button>` : '<span class="kecil abu-teks">(Anda)</span>'}</td></tr>`).join('')}</tbody></table>`;
      $$('[data-buka-g]').forEach(b => b.onclick = async () => { const x = await this.panggil('kj_g_buka_kunci', { p_kunci: 'g:' + b.dataset.bukaG }, 'Kunci akun guru dibuka.'); if (x.ok) muatGuru(); });
      $$('[data-sandi]').forEach(b => b.onclick = () => {
        const j = jendela('Kata sandi sementara untuk ' + b.dataset.sandi, `<form id="f-sb"><label for="sb">Kata sandi sementara</label><input id="sb" type="password" minlength="8" required autocomplete="new-password">
          <p class="kecil abu-teks">${this.ATURAN_SANDI} Guru wajib menggantinya saat masuk; semua sesinya ditutup.</p>
          <label for="sb-a">Kata sandi Anda (admin)</label><input id="sb-a" type="password" required autocomplete="current-password"><div class="baris-tombol"><button class="tombol">Simpan</button></div></form>`);
        $('#f-sb', j.el).onsubmit = async e => { e.preventDefault(); const x = await this.panggil('kj_g_guru_sandi', { p_username: b.dataset.sandi, p_sandi: $('#sb', j.el).value, p_sandi_admin: $('#sb-a', j.el).value }, 'Kata sandi sementara disimpan.'); if (x.ok) { j.tutup(); muatGuru(); } };
      });
      $$('[data-ubah-g]').forEach(b => b.onclick = () => {
        const g = r.daftar.find(x => x.username === b.dataset.ubahG);
        const j = jendela('Ubah akun ' + g.nama, `<form id="f-ug"><label for="ug-n">Nama</label><input id="ug-n" value="${esc(g.nama)}" required maxlength="60">
          <label for="ug-p">Peran</label><select id="ug-p"><option value="guru" ${g.peran === 'guru' ? 'selected' : ''}>Guru</option><option value="admin" ${g.peran === 'admin' ? 'selected' : ''}>Admin</option></select>
          <div id="ug-kw" ${g.peran === 'admin' ? 'hidden' : ''}><label>Kelas yang diampu (kosong = semua kelas)</label><div>${[1, 2, 3, 4, 5, 6].map(k => `<label class="cek" style="display:inline-flex;margin-right:.8rem"><input type="checkbox" class="ug-kelas" value="${k}" ${g.kelas && g.kelas.includes(k) ? 'checked' : ''}> ${k}</label>`).join('')}</div>
          <p class="kecil abu-teks">Guru hanya bisa melihat dan mengelola siswa, PR, dan analisis kelas yang diampunya.</p></div>
          <label for="ug-a">Kata sandi Anda (admin)</label><input id="ug-a" type="password" required autocomplete="current-password"><div class="baris-tombol"><button class="tombol">Simpan</button></div></form>`);
        $('#ug-p', j.el).onchange = e => { $('#ug-kw', j.el).hidden = e.target.value === 'admin'; };
        $('#f-ug', j.el).onsubmit = async e => { e.preventDefault(); const x = await this.panggil('kj_g_guru_ubah', { p_username: g.username, p_data: { nama: $('#ug-n', j.el).value, peran: $('#ug-p', j.el).value, kelas: $$('.ug-kelas:checked', j.el).map(c => +c.value) }, p_sandi_admin: $('#ug-a', j.el).value }, 'Akun guru diperbarui.'); if (x.ok) { j.tutup(); muatGuru(); } };
      });
      $$('[data-hapus-g]').forEach(b => b.onclick = async () => { const x = await this.panggilSandi('kj_g_guru_hapus', { p_username: b.dataset.hapusG }, 'Hapus akun guru?', `Akun <b>${esc(b.dataset.hapusG)}</b> tidak bisa masuk lagi. PR yang dibuatnya tetap ada.`, 'Hapus', 'Akun guru dihapus.'); if (x.ok) muatGuru(); });
    };
    muatGuru();
    $('#f-guru-baru').onsubmit = async e => {
      e.preventDefault();
      const x = await this.panggilSandi('kj_g_guru_tambah', { p_username: $('#gb-u').value, p_nama: $('#gb-n').value, p_sandi: $('#gb-s').value, p_peran: $('#gb-p').value, p_kelas: $$('.gb-kelas:checked').map(c => +c.value) },
        'Tambah guru', 'Akun guru baru akan dibuat dengan kata sandi sementara.', 'Tambah', 'Akun guru dibuat. Berikan username dan kata sandi sementaranya secara langsung.', 'p_sandi_admin');
      if (x.ok) { e.target.reset(); muatGuru(); }
    };
  },
  async halAkun() {
    this.shell('akun', 'Akun Guru', `<div class="grid dua"><div class="kartu"><h2>${esc(this.d.guru.nama)}</h2><p>Username <code>${esc(this.d.guru.username)}</code> · ${this.admin ? 'Admin' : 'Guru'}${this.d.guru.kelas ? ' · kelas ' + this.d.guru.kelas.join(', ') : ''}</p>
      <h3>Perangkat yang sedang masuk</h3><div id="perangkat"><div class="memuat">Memuat…</div></div>
      <div class="baris-tombol" style="justify-content:flex-start"><button class="tombol merah" id="g-keluar">Keluar</button><button class="tombol garis" id="g-keluar-semua">Keluar dari semua perangkat</button></div><p class="kecil abu-teks">Kelas Juara v${VERSI}</p></div>
      <form class="kartu" id="f-gs"><h2>Ganti kata sandi</h2><label for="gs-l">Kata sandi lama</label><input id="gs-l" type="password" required autocomplete="current-password">
      <label for="gs-b">Kata sandi baru</label><input id="gs-b" type="password" minlength="8" required autocomplete="new-password"><p class="kecil abu-teks">${this.ATURAN_SANDI} Setelah diganti, perangkat lain otomatis keluar.</p>
      <label for="gs-b2">Ulangi kata sandi baru</label><input id="gs-b2" type="password" minlength="8" required autocomplete="new-password"><div class="baris-tombol"><button class="tombol">Simpan</button></div></form></div>`);
    $('#f-gs').onsubmit = async e => { e.preventDefault(); if ($('#gs-b').value !== $('#gs-b2').value) return toast('Kata sandi baru tidak sama.', 'galat'); const r = await this.panggil('kj_g_ganti_sandi', { p_lama: $('#gs-l').value, p_baru: $('#gs-b').value }, 'Kata sandi diganti.'); if (r.ok) e.target.reset(); };
    $('#g-keluar').onclick = () => this.keluar();
    $('#g-keluar-semua').onclick = async () => { if (await tanya('Keluar dari semua perangkat?', 'Semua komputer dan HP yang sedang masuk dengan akun ini akan keluar.', 'Keluar semua')) this.keluar('Akun sudah keluar dari semua perangkat.', true); };
    const r = await this.ambil('kj_g_keamanan', { p_jenis: 'masuk' }); if (!r || !$('#perangkat')) return;
    $('#perangkat').innerHTML = `<ul class="daftar">${r.perangkat.map(x => `<li class="pisah"><span>💻 ${esc(x.perangkat || 'Perangkat')}${x.ini ? ' <span class="pita hijau">perangkat ini</span>' : ''}<br><span class="kecil abu-teks">masuk ${tglJam(x.dibuat)} · aktif ${sejak(x.terakhir)}</span></span></li>`).join('')}</ul>`;
  },

  /* ---------------- KEAMANAN ---------------- */
  async halKeamanan(jenis) {
    jenis = jenis || '';
    this.shell('keamanan', 'Keamanan', '<div class="memuat">Memuat…</div>');
    const r = await this.ambil('kj_g_keamanan', { p_jenis: jenis || null }); if (!r) return;
    const NAMA = { masuk: 'Masuk', gagal_masuk: 'Gagal masuk', akun_dikunci: 'Akun dikunci', keluar_semua: 'Keluar semua perangkat', ganti_pin: 'Ganti PIN', ganti_sandi: 'Ganti kata sandi',
      daftar: 'Mendaftar', siswa_tambah: 'Tambah siswa', siswa_ubah: 'Ubah siswa', siswa_hapus: 'Hapus siswa', naik_kelas: 'Naik kelas', atur: 'Ubah pengaturan', guru_tambah: 'Tambah guru',
      guru_ubah: 'Ubah guru', guru_hapus: 'Hapus guru', guru_sandi: 'Sandi sementara guru', buka_kunci: 'Buka kunci', keluarkan_semua: 'Keluarkan semua siswa', pr_hapus: 'Hapus PR', pr_reset: 'Ulang PR siswa',
      konfirmasi_gagal: 'Konfirmasi sandi salah', admin_pertama: 'Admin pertama dibuat', siapkan_gagal: 'Kode penyiapan salah' };
    const merah = new Set(['gagal_masuk', 'akun_dikunci', 'konfirmasi_gagal', 'siapkan_gagal']);
    $('#isi').innerHTML = `<div class="grid dua"><section class="kartu"><h2>🔒 Akun terkunci</h2>${r.terkunci.length ? `<ul class="daftar">${r.terkunci.map(k => `<li class="pisah"><span><b>${esc(k.nama)}</b> <span class="pita">${esc(k.jenis)}</span><br><span class="kecil abu-teks">terbuka sendiri dalam ${k.menit} menit</span></span><button class="tombol kecil" data-buka-k="${esc(k.kunci)}">🔓 Buka</button></li>`).join('')}</ul>` : '<p class="kosong">Tidak ada akun yang terkunci. 👍</p>'}
        <p class="kecil abu-teks">Akun siswa terkunci 5 menit setelah 5 kali salah PIN (lebih lama bila terus diulang). Akun guru terkunci 15 menit setelah 5 kali salah.</p></section>
      <section class="kartu"><h2>🛡️ Perlindungan aktif</h2><ul class="kecil" style="margin:0;padding-left:1.2rem">
        <li>Sesi tersimpan hanya di tab yang dibuka; menutup peramban = keluar.</li><li>Keluar otomatis bila tidak ada kegiatan (siswa 30 menit, guru 20 menit).</li>
        <li>Paling banyak 3 perangkat per akun; ganti PIN/sandi menutup perangkat lain.</li><li>PIN dan kata sandi disimpan teracak (bcrypt); PIN/sandi lemah ditolak.</li>
        <li>Hapus siswa, naik kelas, dan kelola guru wajib konfirmasi kata sandi.</li><li>Guru hanya melihat siswa di kelas yang diampunya.</li></ul>
        ${r.admin ? `<p style="margin-top:.8rem"><b>${r.aktif.siswa}</b> siswa dan <b>${r.aktif.guru}</b> guru sedang masuk.</p><button class="tombol merah kecil" id="k-keluarkan">Keluarkan semua siswa sekarang</button>` : ''}</section></div>
      <section class="kartu"><div class="pisah"><h2>📜 Catatan keamanan ${r.admin ? '' : '(akun Anda)'}</h2><div class="tab" role="tablist">${[['', 'Semua'], ['penting', 'Penting'], ['masuk', 'Masuk'], ['guru', 'Guru']].map(t => `<button role="tab" class="${jenis === t[0] ? 'aktif' : ''}" data-ke="keamanan|${t[0]}">${t[1]}</button>`).join('')}</div></div>
        ${r.log.length ? `<div class="tabel-geser"><table class="tabel"><thead><tr><th>Waktu</th><th>Siapa</th><th>Kegiatan</th><th>Sasaran / keterangan</th><th>Perangkat</th></tr></thead><tbody>${r.log.map(l => `<tr><td class="kecil" style="white-space:nowrap">${tglJam(l.waktu)}</td><td><code>${esc(l.pelaku)}</code> <span class="kecil abu-teks">${esc(l.peran)}</span></td>
          <td><span class="pita ${merah.has(l.aksi) ? 'merah' : ''}">${esc(NAMA[l.aksi] || l.aksi)}</span></td><td class="kecil">${esc(l.sasaran)}${l.ket ? ' — ' + esc(l.ket) : ''}</td><td class="kecil">${esc(l.perangkat)}${l.ip ? '<br><span class="abu-teks">' + esc(l.ip) + '</span>' : ''}</td></tr>`).join('')}</tbody></table></div>` : '<p class="kosong">Belum ada catatan.</p>'}
        <p class="kecil abu-teks">Catatan disimpan 180 hari. Alamat jaringan disamarkan.</p></section>`;
    $$('[data-buka-k]').forEach(b => b.onclick = async () => { const x = await this.panggil('kj_g_buka_kunci', { p_kunci: b.dataset.bukaK }, 'Kunci dibuka.'); if (x.ok) this.halKeamanan(jenis); });
    const kk = $('#k-keluarkan'); if (kk) kk.onclick = async () => { const x = await this.panggilSandi('kj_g_keluarkan_semua', {}, 'Keluarkan semua siswa?', 'Semua siswa yang sedang masuk akan keluar dan harus masuk lagi.', 'Keluarkan'); if (x.ok) { toast(x.jumlah + ' sesi siswa ditutup.', 'ok'); this.halKeamanan(jenis); } };
  }
};
