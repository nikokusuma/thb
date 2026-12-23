/* Kelas Juara — halaman masuk dan aplikasi siswa. */
'use strict';

/* KATALOG toko ada di js/avatar.js */

const LENCANA = [
  ['langkah', '👣', 'Langkah Pertama', 'Jawab 1 soal dengan benar', s => s.benar >= 1],
  ['misi1', '🎯', 'Misi Pertama', 'Selesaikan 1 misi harian', s => s.misi >= 1],
  ['runtun3', '🔥', 'Mulai Menyala', 'Runtun 3 hari', s => s.runtun_maks >= 3],
  ['pr1', '📝', 'PR Pertama', 'Kumpulkan 1 PR', s => s.pr >= 1],
  ['sempurna1', '⭐', 'Sempurna!', 'Misi harian tanpa salah', s => s.sempurna >= 1],
  ['gaya', '🎩', 'Tampil Gaya', 'Beli 1 barang di toko', s => s.barang >= 1],
  ['emas1', '🥇', 'Topik Emas', 'Kuasai 1 topik (emas)', s => s.emas >= 1],
  ['misi10', '🗓️', 'Rajin Bermisi', '10 misi harian', s => s.misi >= 10],
  ['benar100', '💯', 'Penjawab Tangguh', '100 jawaban benar', s => s.benar >= 100],
  ['runtun7', '🌋', 'Seminggu Penuh', 'Runtun 7 hari', s => s.runtun_maks >= 7],
  ['pr10', '📚', 'Rajin PR', 'Kumpulkan 10 PR', s => s.pr >= 10],
  ['sempurna10', '🌟', 'Bintang Kelas', '10 misi sempurna', s => s.sempurna >= 10],
  ['emas5', '🏆', 'Kolektor Emas', '5 topik emas', s => s.emas >= 5],
  ['misi50', '🏅', 'Pejuang Misi', '50 misi harian', s => s.misi >= 50],
  ['benar500', '🧠', 'Otak Encer', '500 jawaban benar', s => s.benar >= 500],
  ['kolektor', '🛍️', 'Kolektor', 'Punya 8 barang', s => s.barang >= 8],
  ['runtun30', '☄️', 'Api Abadi', 'Runtun 30 hari', s => s.runtun_maks >= 30],
  ['emas15', '💎', 'Maha Juara', '15 topik emas', s => s.emas >= 15],
  ['misi100', '👑', 'Raja Misi', '100 misi harian', s => s.misi >= 100],
  ['benar1000', '🚀', 'Roket Ilmu', '1.000 jawaban benar', s => s.benar >= 1000]
].map(([id, ikon, nama, syarat, cek]) => ({ id, ikon, nama, syarat, cek }));

function bagianRute() { return (location.hash || '#/').slice(2).split('/').map(x => { try { return decodeURIComponent(x); } catch (e) { return x; } }); }
function ke(...p) { location.hash = '#/' + p.map(encodeURIComponent).join('/'); }
function idYoutube(u) { const m = /(?:v=|youtu\.be\/|embed\/|shorts\/)([A-Za-z0-9_-]{6,})/.exec(u || ''); return m ? m[1] : null; }

/* =============================== MASUK =============================== */
const Aplikasi = {
  info: null,
  async mulai() {
    if (window.top !== window.self) {   // tolak dibingkai situs lain (clickjacking)
      let asing = true; try { asing = window.top.location.origin !== location.origin; } catch (e) { }
      if (asing) { document.body.innerHTML = '<p style="padding:2rem;font-family:sans-serif">Kelas Juara harus dibuka langsung, bukan di dalam halaman lain. <a href="' + esc(location.href) + '" target="_top">Buka Kelas Juara</a></p>'; return; }
    }
    tulisLokal('sesi', null);           // sesi versi lama (localStorage) tidak dipakai lagi
    KJ.onSesiHabis = p => { Penjaga.henti(); Bacakan.diam(); bersihSesi(); Siswa.t = null; Guru.t = null; toast(p || 'Sesi berakhir. Silakan masuk lagi.', 'galat'); Aplikasi.layarMasuk(); };
    window.addEventListener('hashchange', () => Aplikasi.rute());
    const s = bacaSesi('sesi', null);
    if (s && s.peran === 'guru') return Guru.mulai(s.token);
    if (s && s.peran === 'siswa') return Siswa.mulai(s.token);
    this.layarMasuk();
  },
  rute() {
    const s = bacaSesi('sesi', null);
    if (!s) return;
    if (s.peran === 'guru') Guru.rute(); else Siswa.rute();
  },
  async layarMasuk(tab) {
    document.body.classList.remove('fokus');
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);
    tab = tab || bacaLokal('tab_masuk', 'siswa');
    $('#app').innerHTML = `<div class="layar-masuk"><div class="kotak-masuk">
      <div class="kepala">${komo({ karakter: 'k-lumba', topi: 't-toga' }, 120, { label: 'Lumi si lumba-lumba, maskot Kelas Juara' })}<h1>Kelas Juara</h1>
      <div class="abu-teks tebal" id="nama-sekolah">&nbsp;</div></div>
      <div class="kartu"><div class="tab-masuk" role="tablist">
        <button role="tab" data-tab="siswa" class="${tab === 'siswa' ? 'aktif' : ''}">🎒 Siswa</button>
        <button role="tab" data-tab="guru" class="${tab === 'guru' ? 'aktif' : ''}">👩‍🏫 Guru</button></div>
        <div id="isi-masuk"><div class="memuat">Menyambung…</div></div></div>
      <footer class="kaki">Kelas Juara v${VERSI} · misi harian, materi, dan PR</footer></div></div>`;
    $$('.tab-masuk button').forEach(b => b.onclick = () => { tulisLokal('tab_masuk', b.dataset.tab); this.layarMasuk(b.dataset.tab); });
    try { this.info = await rpc('kj_info', {}); $('#nama-sekolah').textContent = this.info.sekolah || ''; }
    catch (e) { $('#isi-masuk').innerHTML = `<div class="galat">${esc(e.message)}</div><button class="tombol penuh" data-aksi="layar-masuk">Coba lagi</button>`; return; }
    if (tab === 'guru') return Guru.formMasuk($('#isi-masuk'), this.info);
    this.formSiswa();
  },
  formSiswa() {
    const w = $('#isi-masuk'), ingat = bacaLokal('ingat_siswa', '');
    w.innerHTML = `<form id="f-masuk" autocomplete="off">
      <label for="m-u">Username</label><input id="m-u" name="u" autocapitalize="none" spellcheck="false" required placeholder="contoh: budi.s" value="${esc(ingat)}">
      <label for="m-p">PIN</label><input id="m-p" name="p" class="pin-input" type="password" inputmode="numeric" maxlength="6" pattern="\\d{4,6}" required autocomplete="off">
      <label class="cek kecil"><input type="checkbox" id="m-ingat" ${bacaLokal('ingat_siswa_mati', false) ? '' : 'checked'}> Ingat username di perangkat ini</label>
      <div id="m-galat"></div>
      <button class="tombol besar penuh" style="margin-top:1rem">Masuk ➜</button></form>
      ${this.info.pendaftaran ? '<p class="kecil" style="text-align:center">Belum punya akun? <a href="#" id="ke-daftar">Daftar di sini</a></p>' : '<p class="kecil abu-teks" style="text-align:center">Belum punya akun? Minta kepada gurumu.</p>'}`;
    $('#f-masuk').onsubmit = async e => {
      e.preventDefault();
      const b = $('button', e.target); b.disabled = true; $('#m-galat').innerHTML = '';
      try {
        const u = $('#m-u').value.trim().toLowerCase(), pin = $('#m-p').value;
        const r = await rpc('kj_masuk', { p_username: u, p_pin: pin });
        if (!r.ok) { $('#m-galat').innerHTML = `<div class="galat">${esc(r.pesan)}</div>`; $('#m-p').value = ''; b.disabled = false; return; }
        tulisLokal('ingat_siswa', $('#m-ingat').checked ? u : null); tulisLokal('ingat_siswa_mati', $('#m-ingat').checked ? null : true);
        tulisSesi('sesi', { peran: 'siswa', token: r.token });
        Siswa.pinLama = r.pin_lemah ? pin : null;
        location.hash = '#/beranda'; Siswa.mulai(r.token);
      } catch (er) { $('#m-galat').innerHTML = `<div class="galat">${esc(er.message)}</div>`; b.disabled = false; }
    };
    const d = $('#ke-daftar'); if (d) d.onclick = e => { e.preventDefault(); this.formDaftar(); };
  },
  formDaftar() {
    const w = $('#isi-masuk');
    w.innerHTML = `<form id="f-daftar" autocomplete="off"><h2>Daftar Akun</h2>
      <label for="d-n">Nama lengkap</label><input id="d-n" required maxlength="60">
      <div class="baris"><div><label for="d-k">Kelas</label><select id="d-k">${[1, 2, 3, 4, 5, 6].map(k => `<option>${k}</option>`).join('')}</select></div>
      <div><label for="d-r">Rombel (boleh kosong)</label><input id="d-r" maxlength="10" placeholder="A"></div></div>
      <label for="d-a">Agama</label><select id="d-a"><option value="">— Pilih agama —</option>${AGAMA.map(a => `<option>${a}</option>`).join('')}</select>
      <label for="d-u">Buat username</label><input id="d-u" required autocapitalize="none" spellcheck="false" placeholder="huruf kecil/angka, tanpa spasi">
      <label for="d-p">Buat PIN (${this.info.pin_panjang || 4}–6 angka)</label><input id="d-p" class="pin-input" type="password" inputmode="numeric" maxlength="6" required autocomplete="new-password">
      <p class="kecil abu-teks">Jangan pakai PIN yang mudah ditebak seperti 1234, 1111, atau tahun lahir.</p>
      <div id="d-galat"></div><button class="tombol besar penuh" style="margin-top:1rem">Kirim Pendaftaran</button>
      <p class="kecil" style="text-align:center"><a href="#" id="ke-masuk">← Kembali ke Masuk</a></p></form>`;
    $('#ke-masuk').onclick = e => { e.preventDefault(); this.formSiswa(); };
    $('#f-daftar').onsubmit = async e => {
      e.preventDefault();
      try {
        const pin = $('#d-p').value;
        if (pinLemah(pin)) { $('#d-galat').innerHTML = '<div class="galat">PIN terlalu mudah ditebak. Pilih angka lain.</div>'; return; }
        const r = await rpc('kj_daftar', { p_nama: $('#d-n').value, p_kelas: +$('#d-k').value, p_rombel: $('#d-r').value, p_username: $('#d-u').value, p_pin: pin, p_agama: $('#d-a').value });
        if (!r.ok) { $('#d-galat').innerHTML = `<div class="galat">${esc(r.pesan)}</div>`; return; }
        w.innerHTML = `<div class="info">${esc(r.pesan)}</div><button class="tombol penuh" id="ok">Kembali ke Masuk</button>`;
        $('#ok').onclick = () => this.formSiswa();
      } catch (er) { $('#d-galat').innerHTML = `<div class="galat">${esc(er.message)}</div>`; }
    };
  }
};

/* =============================== SISWA =============================== */
const Siswa = {
  t: null, d: null, topik: null, istirahat: 0, pinLama: null, _detikAwal: null,
  get s() { return this.d && this.d.siswa; },
  async mulai(t) {
    this.t = t;
    $('#app').innerHTML = '<div class="memuat">Memuat…</div>';
    try { await this.muat(); } catch (e) { if (!e.sesi) $('#app').innerHTML = `<div class="kartu" style="margin:2rem auto;max-width:480px"><div class="galat">${esc(e.message)}</div><button class="tombol" data-aksi="siswa-ulang">Coba lagi</button></div>`; return; }
    if (!location.hash || location.hash === '#/') location.hash = '#/beranda'; else this.rute();
    this.istirahat = 0; this._detikAwal = this.d.waktu_hari || 0;
    // waktu belajar hanya dihitung selama login, halaman terlihat, dan siswa sedang aktif
    Penjaga.mulai({ menit: 30,
      detak: async () => { const r = await rpc('kj_detak', { p_t: this.t }); if (r.ok) this.catatWaktu(r.detik); },
      jeda: keep => { rpc('kj_jeda', { p_t: this.t }, { keepalive: keep }).then(r => r.ok && this.catatWaktu(r.detik)).catch(() => { }); },
      keluar: () => this.keluar('Kamu keluar otomatis karena tidak ada kegiatan selama 30 menit.') });
    if (this.pinLama) this.sarankanGantiPin();
  },
  catatWaktu(detik) {
    if (this.d) this.d.waktu_hari = detik;
    if (detik < this._detikAwal) this._detikAwal = 0;              // hari berganti
    $$('.waktu-hari').forEach(el => el.textContent = durasi(detik));
    const sesi = detik - this._detikAwal;
    if (sesi >= 1800 * (this.istirahat + 1)) { this.istirahat++; toast('Sudah ' + Math.round(sesi / 60) + ' menit belajar. Istirahatkan mata sebentar, ya 👀'); }
  },
  async keluar(pesan, semua) {
    Penjaga.henti(); Bacakan.diam();
    const t = this.t; this.t = null; this.d = null; this.topik = null;
    try { await rpc('kj_keluar', { p_t: t, p_semua: !!semua }); } catch (e) { }
    bersihSesi(); Aplikasi.layarMasuk('siswa'); if (pesan) toast(pesan);
  },
  sarankanGantiPin() {
    const lama = this.pinLama; this.pinLama = null;
    const j = jendela('Ganti PIN-mu, yuk', `<p>PIN-mu mudah ditebak orang lain (misalnya angka berurutan atau kembar). Ganti dengan PIN baru supaya akunmu aman.</p>
      <form id="f-pin-b"><label for="pb-1">PIN baru (4–6 angka)</label><input id="pb-1" class="pin-input" type="password" inputmode="numeric" maxlength="6" required autocomplete="new-password">
      <label for="pb-2">Ulangi PIN baru</label><input id="pb-2" class="pin-input" type="password" inputmode="numeric" maxlength="6" required autocomplete="new-password">
      <div id="pb-galat"></div><div class="baris-tombol"><button type="button" class="tombol abu" id="pb-nanti">Nanti saja</button><button class="tombol">Simpan PIN</button></div></form>`);
    $('#pb-nanti', j.el).onclick = () => j.tutup();
    $('#f-pin-b', j.el).onsubmit = async e => {
      e.preventDefault();
      const a = $('#pb-1', j.el).value, b = $('#pb-2', j.el).value, g = $('#pb-galat', j.el);
      if (a !== b) { g.innerHTML = '<div class="galat">PIN tidak sama.</div>'; return; }
      if (pinLemah(a)) { g.innerHTML = '<div class="galat">PIN ini juga mudah ditebak. Coba angka lain.</div>'; return; }
      try { const r = await rpc('kj_ganti_pin', { p_t: this.t, p_lama: lama, p_baru: a }); if (r.ok) { toast('PIN baru tersimpan. Ingat baik-baik, ya!', 'ok'); j.tutup(); } else g.innerHTML = `<div class="galat">${esc(r.pesan)}</div>`; } catch (er) { g.innerHTML = `<div class="galat">${esc(er.message)}</div>`; }
    };
  },
  async muat() { const r = await rpc('kj_saya', { p_t: this.t }); if (r.ok) this.d = r; return r; },
  bacaOtomatis() { return bacaLokal('baca_otomatis', this.s && this.s.kelas <= 2); },
  rute() {
    if (!this.t) return;
    Bacakan.diam();
    const [h, a, b] = bagianRute();
    document.body.classList.remove('fokus');
    const peta = {
      beranda: () => this.beranda(), belajar: () => this.belajar(), mapel: () => this.halMapel(a), materi: () => this.halMateri(a, b),
      latihan: () => this.mulaiLatihan(a, b), ulang: () => this.mulaiUlang(), misi: () => this.mulaiMisi(), pr: () => this.halPR(),
      kerjakan: () => this.kerjakanPR(+a), toko: () => this.halToko(a), peringkat: () => this.halPeringkat(a), rapor: () => this.halRapor(), akun: () => this.halAkun()
    };
    (peta[h] || peta.beranda)();
    window.scrollTo(0, 0);
  },
  shell(aktif, judul, isi) {
    const s = this.s || {}, at = (this.d && this.d.atur) || {};
    const nav = [['beranda', '🏠', 'Beranda'], ['belajar', '📚', 'Belajar'], ['pr', '📝', 'PR', (this.d && this.d.pr || []).length],
      at.toko !== false && ['toko', '🛍️', 'Toko'], at.peringkat !== false && ['peringkat', '🏆', 'Peringkat'], ['rapor', '📊', 'Rapor']].filter(Boolean);
    $('#app').innerHTML = `<div class="kerangka"><nav class="samping" aria-label="Menu utama">
      <div class="merek"><span class="logo" aria-hidden="true">${ikonLumba(26)}</span>Kelas Juara</div>
      <div class="navi">${nav.map(n => `<a href="#/${n[0]}" class="${aktif === n[0] ? 'aktif' : ''}" ${aktif === n[0] ? 'aria-current="page"' : ''}><span class="ik" aria-hidden="true">${n[1]}</span><span class="lbl">${n[2]}</span>${n[3] ? `<span class="lencana-n">${n[3]}</span>` : ''}</a>`).join('')}</div>
      <a href="#/akun" class="bawah-samping">${komo(s.avatar, 44)}<span class="kecil tebal" style="flex:1;min-width:0">${esc(s.nama || '')}<br><span class="abu-teks">Kelas ${s.kelas || ''}${esc(s.rombel || '')}</span></span></a></nav>
      <main class="utama" id="utama"><div class="atas"><h1>${judul}</h1><div class="baris" style="flex:0 0 auto;flex-wrap:nowrap">
        <span class="cip kuning" title="Koin">🪙 <span id="cip-koin">${angka(s.koin)}</span></span>
        <span class="cip merah" title="Runtun hari berturut-turut">🔥 ${angka(s.runtun)}</span>
        <button class="tombol-avatar" data-ke="akun" aria-label="Akun saya">${komo(s.avatar, 42)}</button></div></div>
        <div id="isi">${isi}</div></main></div>`;
    return $('#isi');
  },
  fokus(html) { document.body.classList.add('fokus'); $('#app').innerHTML = `<main class="utama" style="margin:0 auto">${html}</main>`; return $('main'); },

  /* ---------------- BERANDA ---------------- */
  async beranda() {
    const w0 = this.shell('beranda', 'Beranda', '<div class="memuat">Memuat…</div>');
    try { await this.muat(); } catch (e) { return; }
    if (!w0.isConnected) return;
    const d = this.d, s = d.siswa, at = d.atur, lv = level(s.xp), st = d.statistik, depan = esc(s.nama.split(' ')[0]);
    const m = d.misi;
    let misiHTML;
    if (!at.buka && !(m && m.selesai)) misiHTML = `<div class="gede">🌙</div><h2>Misi sedang tutup</h2><p>Misi harian bisa dikerjakan pukul <b>${esc(at.misi_buka)}–${esc(at.misi_tutup)}</b>. Sampai jumpa nanti!</p>`;
    else if (!m) misiHTML = `<div class="pisah" style="align-items:flex-start"><div><div class="gede">🎯</div><h2>Misi Harian</h2><p><b>${at.misi_jumlah || 10} soal</b> campuran dari pelajaran kelasmu, disesuaikan dengan topik yang perlu kamu latih. Selesaikan untuk <b>+20 koin</b> dan menjaga runtun 🔥</p></div></div><button class="tombol besar merah penuh" data-ke="misi">Mulai Misi Hari Ini ➜</button>`;
    else if (m.selesai) misiHTML = `<div class="pisah"><div><div class="gede">${m.sempurna ? '🌟' : '✅'}</div><h2>Misi hari ini selesai!</h2><p><b>${m.benar} dari ${m.jumlah}</b> benar${m.sempurna ? ' — sempurna!' : ''}. Besok ada misi baru.</p></div><div class="cincin" style="--p:100"><b>${m.benar}/${m.jumlah}</b></div></div><button class="tombol garis penuh" data-ke="misi">Lihat Hasil Misi</button>`;
    else misiHTML = `<div class="pisah"><div><div class="gede">🎯</div><h2>Lanjutkan misimu</h2><p>Sudah ${m.dijawab} dari ${m.jumlah} soal. Ayo selesaikan!</p></div><div class="cincin" style="--p:${Math.round(100 * m.dijawab / m.jumlah)}"><b>${m.dijawab}/${m.jumlah}</b></div></div><button class="tombol besar merah penuh" data-ke="misi">Lanjutkan Misi ➜</button>`;
    const dapat = LENCANA.filter(l => l.cek(st));
    const isi = `
      <section class="hero">${komo(s.avatar, 108)}<div style="flex:1;min-width:0">
        <h1>Halo, ${depan}! 👋</h1><div>Kelas ${s.kelas}${esc(s.rombel)} · ${esc(at.sekolah || '')}</div>
        <div class="cip putih" title="Dihitung hanya saat kamu login dan aktif belajar">⏱️ Belajar hari ini: <b class="waktu-hari">${durasi(d.waktu_hari)}</b></div>
        <div class="pisah" style="margin:.5rem 0 .3rem"><b>Level ${lv.L} · ${lv.gelar}</b><span class="kecil">${angka(s.xp)} / ${angka(lv.akhir)} XP</span></div>
        <div class="bar" role="progressbar" aria-valuenow="${lv.persen}" aria-valuemin="0" aria-valuemax="100" aria-label="Kemajuan level"><i style="width:${lv.persen}%"></i></div></div></section>
      <div class="grid dua" style="margin-top:1rem">
        <section class="kartu kartu-misi">${misiHTML}</section>
        <section class="kartu"><h2>🔥 Runtun ${s.runtun} hari</h2>
          <p class="kecil abu-teks">Selesaikan misi harian setiap hari sekolah agar runtunmu terus menyala.${s.pembeku ? ` Kamu punya <b>${s.pembeku} pembeku</b> yang melindungi runtun bila lupa sehari.` : ''}</p>
          ${d.bonus ? `<button class="tombol kuning besar penuh" id="ambil-bonus">🎁 Ambil Bonus Harian</button>` : `<div class="info">🎁 Bonus hari ini sudah diambil (hari ke-${d.bonus_hari}). Kembali besok!</div>`}
          <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:.5rem;margin-top:.8rem">
            <div class="stat"><b>${angka(st.misi)}</b><span>misi</span></div><div class="stat"><b>${angka(st.benar)}</b><span>benar</span></div><div class="stat"><b>${angka(st.emas)}</b><span>topik emas</span></div></div>
        </section>
      </div>
      <div class="grid dua">
        <section class="kartu"><div class="pisah"><h2>📝 PR dari Guru</h2><a href="#/pr" class="kecil tebal">Semua PR</a></div>
          ${d.pr.length ? `<ul class="daftar">${d.pr.map(p => `<li class="pisah"><span><b>${esc(p.judul)}</b><br><span class="kecil abu-teks">${ikonMapel(p.mapel)} ${esc(p.mapel || 'Campuran')} · ${p.jumlah} soal · tenggat ${relatif(p.tenggat)}</span></span><a class="tombol kecil" href="#/kerjakan/${p.id}">Kerjakan</a></li>`).join('')}</ul>` : '<p class="kosong">Tidak ada PR yang menunggu. Hebat! 🎉</p>'}
        </section>
        <section class="kartu"><h2>📚 Belajar</h2>
          ${d.ulang ? `<div class="info">🔁 Ada <b>${d.ulang} soal</b> yang pernah salah. Perbaiki untuk +6 XP tiap soal!</div><button class="tombol hijau penuh" data-ke="ulang">Ulangi Soal yang Salah</button>` : '<p class="abu-teks">Baca materi dan latihan per topik sesuai kelasmu.</p>'}
          <button class="tombol garis penuh" style="margin-top:.6rem" data-ke="belajar">Buka Materi & Latihan</button>
        </section>
      </div>
      ${d.pengumuman.length ? `<section class="kartu"><h2>📢 Pengumuman</h2><ul class="daftar">${d.pengumuman.map(a => `<li><b>${esc(a.judul)}</b> <span class="kecil abu-teks">— ${esc(a.guru)}, ${tglPendek(a.dibuat)}</span><div>${esc(a.isi).replace(/\n/g, '<br>')}</div></li>`).join('')}</ul></section>` : ''}
      <section class="kartu"><div class="pisah"><h2>🏅 Lencana (${dapat.length}/${LENCANA.length})</h2><a href="#/rapor" class="kecil tebal">Lihat semua</a></div>
        <div class="grid-lencana">${(dapat.length ? dapat.slice(-6) : LENCANA.slice(0, 3)).map(l => this.lencanaHTML(l, st)).join('')}</div></section>`;
    $('#isi').innerHTML = isi;
    const b = $('#ambil-bonus');
    if (b) b.onclick = async () => {
      b.disabled = true;
      try {
        const r = await rpc('kj_bonus', { p_t: this.t });
        if (r.ok) { Suara.koin(); konfeti(); toast(`🎁 Bonus hari ke-${r.hari}: +${r.koin} koin, +${r.xp} XP`, 'ok'); }
        else toast(r.pesan);
        this.beranda();
      } catch (e) { toast(e.message, 'galat'); b.disabled = false; }
    };
  },
  lencanaHTML(l, st) { const ok = l.cek(st); return `<div class="lencana ${ok ? '' : 'kunci'}" title="${esc(l.syarat)}"><div class="ik" aria-hidden="true">${l.ikon}</div><b>${esc(l.nama)}</b><span>${ok ? 'Didapat ✓' : esc(l.syarat)}</span></div>`; },

  /* ---------------- BELAJAR ---------------- */
  async muatTopik() { const r = await rpc('kj_topik', { p_t: this.t }); if (r.ok) this.topik = r; return r; },
  async belajar() {
    const w0 = this.shell('belajar', 'Belajar', '<div class="memuat">Memuat…</div>');
    try { await this.muatTopik(); } catch (e) { w0.innerHTML = `<div class="galat">${esc(e.message)}</div>`; return; }
    if (!w0.isConnected) return;
    const per = {};
    this.topik.topik.forEach(t => { (per[t.mapel] = per[t.mapel] || []).push(t); });
    const mapel = Object.keys(per);
    $('#isi').innerHTML = `
      <p class="abu-teks">Materi dan latihan untuk <b>Kelas ${this.topik.kelas}</b>. Pilih mata pelajaran.</p>
      ${this.s && !this.s.agama ? '<div class="info">🙏 Data agamamu belum diisi, jadi materi Pendidikan Agama belum muncul. Minta gurumu mengisinya, ya.</div>' : ''}
      ${this.topik.ulang ? `<div class="kartu pisah" style="background:var(--hijau-muda)"><span>🔁 <b>${this.topik.ulang} soal</b> pernah salah dan menunggu diperbaiki.</span><button class="tombol hijau" data-ke="ulang">Ulangi Sekarang</button></div>` : ''}
      <div class="grid" style="margin-top:1rem">${mapel.map(m => {
        const ts = per[m], rata = Math.round(ts.reduce((a, t) => a + t.skor, 0) / ts.length), emas = ts.filter(t => t.medali === 'emas').length;
        return `<a class="ubin" href="#/mapel/${encodeURIComponent(m)}"><div class="pisah"><span class="ikon-mapel" style="background:${warnaMapel(m)}" aria-hidden="true">${ikonMapel(m)}</span><span class="medali emas" title="Topik emas">🥇 ${emas}/${ts.length}</span></div>
          <b style="font-size:1.08rem">${esc(m)}</b><span class="kecil abu-teks">${ts.length} topik · penguasaan ${rata}%</span>
          <div class="bar biru" aria-hidden="true"><i style="width:${rata}%"></i></div></a>`;
      }).join('') || '<p class="kosong">Belum ada materi untuk kelasmu.</p>'}</div>`;
  },
  async halMapel(m) {
    const w0 = this.shell('belajar', esc(m), '<div class="memuat">Memuat…</div>');
    if (!this.topik) try { await this.muatTopik(); } catch (e) { return; }
    if (!w0.isConnected) return;
    const ts = this.topik.topik.filter(t => t.mapel === m);
    $('#isi').innerHTML = `<p><a href="#/belajar">← Semua pelajaran</a></p>
      <div class="kartu"><div class="baris" style="flex-wrap:nowrap"><span class="ikon-mapel" style="flex:none;width:52px;height:52px;border-radius:16px;display:grid;place-items:center;font-size:1.7rem;color:#fff;background:${warnaMapel(m)}">${ikonMapel(m)}</span>
      <p class="abu-teks" style="margin:0">Baca materinya dulu, lalu latihan. Kumpulkan medali 🥉🥈🥇 dengan menjawab benar terus-menerus.</p></div></div>
      ${ts.map(t => `<div class="kartu topik"><div class="nama"><span class="medali ${t.medali}">${MEDALI[t.medali][0]} ${MEDALI[t.medali][1]}</span>
        <h3 style="margin:.35rem 0">${esc(t.materi)}</h3><div class="bar biru" role="progressbar" aria-label="Penguasaan ${t.skor}%" aria-valuenow="${t.skor}" aria-valuemin="0" aria-valuemax="100"><i style="width:${t.skor}%"></i></div>
        <span class="kecil abu-teks">Penguasaan ${t.skor}% · ${t.total} kali dijawab · ${t.n} soal latihan</span></div>
        <div class="baris" style="flex:0 0 auto"><a class="tombol garis" href="#/materi/${encodeURIComponent(m)}/${encodeURIComponent(t.materi)}">📖 Materi</a>
        ${t.n ? `<a class="tombol" href="#/latihan/${encodeURIComponent(m)}/${encodeURIComponent(t.materi)}">✏️ Latihan</a>` : ''}</div></div>`).join('') || '<p class="kosong">Topik tidak ditemukan.</p>'}`;
  },
  async halMateri(m, mt) {
    const w0 = this.shell('belajar', esc(mt), '<div class="memuat">Memuat materi…</div>');
    let r; try { r = await rpc('kj_materi_buka', { p_t: this.t, p_mapel: m, p_materi: mt }); } catch (e) { return; }
    if (!r.ok) { if (w0.isConnected) $('#isi').innerHTML = `<div class="galat">${esc(r.pesan)}</div><a href="#/belajar">← Kembali</a>`; return; }
    if (!r.isi.trim()) r.isi = await materiBawaan(r.kelas, m, mt);
    if (!w0.isConnected) return;
    const yt = idYoutube(r.video);
    $('#isi').innerHTML = `<p><a href="#/mapel/${encodeURIComponent(m)}">← ${esc(m)}</a></p>
      <div class="kartu"><div class="pisah"><span class="label-mapel" style="background:${warnaMapel(m)}">${ikonMapel(m)} ${esc(m)} · Kelas ${r.kelas}</span><span class="medali ${r.medali}">${MEDALI[r.medali][0]} ${MEDALI[r.medali][1]} · ${r.skor}%</span></div>
        ${r.isi.trim() ? `<div class="isi-materi">${md(r.isi)}</div>` : `<div class="info">Ringkasan materi untuk topik ini belum ditulis gurumu. Pelajari contoh soal di bawah, lalu coba latihan.</div>`}
        ${yt ? `<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/${yt}" title="Video materi" allow="encrypted-media; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>` : ''}
        ${r.isi.trim() && Bacakan.ada ? `<button class="tombol abu kecil" id="baca-materi">🔊 Bacakan materi</button>` : ''}</div>
      ${r.contoh.length ? `<div class="kartu"><h2>🧩 Contoh Soal</h2>${r.contoh.map((c, i) => `<div class="kartu-soal"><b>Contoh ${i + 1}.</b> <span class="soal-teks" style="font-size:1.05rem">${kaya(c.soal)}</span>${gbrSoal(c)}
          ${c.jenis === 'pg' ? `<ol type="A" style="margin:.3rem 0">${c.opsi.map(o => `<li>${kaya(o)}</li>`).join('')}</ol>` : ''}
          <details><summary class="tebal" style="cursor:pointer">Lihat jawaban</summary><div class="umpan benar" style="margin-top:.5rem">✔ ${kaya(c.kunci_teks)}</div></details></div>`).join('')}</div>` : ''}
      <div class="kartu pisah"><span>Siap berlatih? Ada <b>${r.n} soal</b> untuk topik ini.</span>${r.n ? `<a class="tombol besar" href="#/latihan/${encodeURIComponent(m)}/${encodeURIComponent(mt)}">✏️ Mulai Latihan</a>` : ''}</div>`;
    const bm = $('#baca-materi'); if (bm) tombolBaca(bm, () => polos(mt) + '.\n' + teksBacaan(r.isi), m);
  },

  /* ---------------- MISI / LATIHAN / ULANG ---------------- */
  async mulaiMisi() {
    const w = this.fokus('<div class="memuat">Menyiapkan misi hari ini…</div>');
    let r; try { r = await rpc('kj_misi', { p_t: this.t }); if (!w.isConnected) return; } catch (e) { w.innerHTML = `<div class="galat">${esc(e.message)}</div><a class="tombol" href="#/beranda">Kembali</a>`; return; }
    if (!r.ok) { w.innerHTML = `<div class="kartu"><div class="galat">${esc(r.pesan)}</div><a class="tombol" href="#/beranda">Kembali</a></div>`; return; }
    if (r.tutup) { w.innerHTML = `<div class="kartu hasil-akhir"><div class="besar">🌙</div><h2>Misi harian sedang tutup</h2><p>Buka pukul <b>${esc(r.buka)}–${esc(r.jam_tutup)}</b> setiap hari.</p><a class="tombol" href="#/beranda">Kembali ke Beranda</a></div>`; return; }
    this.pemain({ mode: 'misi', judul: '🎯 Misi Harian', soal: r.soal, status: r.status || {}, bacaan: {}, selesai: r.selesai });
  },
  async mulaiLatihan(m, mt) {
    const w = this.fokus('<div class="memuat">Menyiapkan latihan…</div>');
    let r; try { r = await rpc('kj_latihan', { p_t: this.t, p_mapel: m, p_materi: mt, p_jumlah: 10 }); if (!w.isConnected) return; } catch (e) { w.innerHTML = `<div class="galat">${esc(e.message)}</div><a class="tombol" href="#/belajar">Kembali</a>`; return; }
    if (!r.ok) { w.innerHTML = `<div class="kartu"><div class="galat">${esc(r.pesan)}</div><a class="tombol" href="#/belajar">Kembali</a></div>`; return; }
    this.topik = null;
    this.pemain({ mode: 'latihan', judul: '✏️ ' + mt, soal: r.soal, status: {}, bacaan: r.bacaan || {}, mapel: m, materi: mt });
  },
  async mulaiUlang() {
    const w = this.fokus('<div class="memuat">Mengambil soal yang pernah salah…</div>');
    let r; try { r = await rpc('kj_ulang', { p_t: this.t }); if (!w.isConnected) return; } catch (e) { w.innerHTML = `<div class="galat">${esc(e.message)}</div>`; return; }
    if (!r.ok || !r.soal.length) { w.innerHTML = `<div class="kartu hasil-akhir"><div class="besar">🎉</div><h2>Tidak ada soal yang perlu diulang</h2><p>Semua soal yang pernah salah sudah kamu perbaiki. Keren!</p><a class="tombol" href="#/beranda">Kembali</a></div>`; return; }
    this.topik = null;
    this.pemain({ mode: 'ulang', judul: '🔁 Ulangi Soal yang Salah', soal: r.soal, status: {}, bacaan: r.bacaan || {}, total: r.total });
  },
  pemain(cfg) {
    const P = { ...cfg, hasil: {}, koin: 0, xp: 0, bonus: null, pilih: null };
    cfg.soal.forEach(q => { const st = cfg.status[q.id]; if (st) P.hasil[q.id] = { c: st.c, b: st.b, kunci: st.kunci, kunci_teks: st.kunci_teks, j: st.j }; });
    const selesai = q => { const h = P.hasil[q.id]; return h && (h.b || h.c >= 2); };
    const berikut = () => cfg.soal.findIndex(q => !selesai(q));
    P.idx = berikut();
    if (P.idx < 0 || cfg.selesai) return this.ringkasan(P);
    const gambarKe = async (id, el) => { const web = gbrSoal({ gambar: id }); if (web) { el.innerHTML = web; return; } try { const g = await rpc('kj_gambar', { p_t: this.t, p_id: id }); if (g.ok && /^data:image\//.test(g.data)) el.innerHTML = `<img class="gbr-soal" src="${g.data}" alt="Gambar soal">`; } catch (e) { } };
    const tampil = () => {
      Bacakan.diam();
      const q = cfg.soal[P.idx], h = P.hasil[q.id] || { c: 0 }, sudah = selesai(q);
      P.pilih = null; P._lanjut = false;
      const titik = cfg.soal.map((x, i) => { const hx = P.hasil[x.id]; const k = hx && hx.b ? 'benar' : hx && hx.c >= 2 ? 'salah' : ''; return `<span class="titik ${k} ${i === P.idx ? 'ini' : ''}" aria-label="Soal ${i + 1}${k === 'benar' ? ' benar' : k === 'salah' ? ' salah' : ''}">${k === 'benar' ? '✓' : k === 'salah' ? '✗' : i + 1}</span>`; }).join('');
      const bc = q.bacaan && cfg.bacaan[q.bacaan];
      const jawab = q.jenis === 'pg'
        ? `<div class="opsi" role="radiogroup" aria-label="Pilihan jawaban">${q.opsi.map((o, i) => `<button type="button" role="radio" aria-checked="false" data-h="${'abcde'[i]}"><span class="huruf">${'ABCDE'[i]}</span><span>${kaya(o)}</span></button>`).join('')}</div>`
        : q.jenis === 'bs' ? htmlBS(q, h.j)
        : `<div class="isian-baris">${Array.from({ length: q.n || 1 }, (_, i) => `<input type="text" class="isi-jawab" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Jawaban ${q.n > 1 ? i + 1 : ''}" placeholder="${q.n > 1 ? 'Jawaban ' + (i + 1) : 'Ketik jawabanmu'}">`).join('')}</div>
           ${/\{[^}]*\/[^}]*\}/.test(q.soal) ? '<p class="kecil abu-teks">Tulis pecahan seperti <b>3/4</b>, pecahan campuran seperti <b>1 1/2</b>.</p>' : ''}`;
      const w = this.fokus(`<div class="pemain">
        <div class="pisah"><a class="tombol abu kecil" href="#/${cfg.mode === 'latihan' ? 'mapel/' + encodeURIComponent(cfg.mapel) : 'beranda'}">✕ Keluar</a><b>${esc(cfg.judul)}</b><span class="cip kuning">🪙 +${P.koin} · ⭐ +${P.xp} XP</span></div>
        <div class="titik-progres" aria-label="Kemajuan">${titik}</div>
        <div class="kartu" id="kartu-soal">
          <div class="pisah"><span class="label-mapel" style="background:${warnaMapel(q.mapel)}">${ikonMapel(q.mapel)} ${esc(q.mapel)}</span>
            ${Bacakan.ada ? '<button class="tombol-dengar" id="dengar" aria-label="Bacakan soal" title="Bacakan soal">🔊</button>' : ''}</div>
          <div class="kecil abu-teks" style="margin-top:.3rem">${esc(q.materi)} · Soal ${P.idx + 1} dari ${cfg.soal.length}</div>
          ${bc ? `<details class="bacaan" open><summary>📄 Bacaan: ${esc(bc.judul || '')}</summary><div style="margin-top:.5rem">${kaya(bc.teks || '')}</div></details>` : ''}
          <div id="gbr"></div>
          <div class="soal-teks">${kaya(q.jenis === 'bs' ? pisahBS(q.soal).awal : q.soal)}</div>
          <div id="jawab">${jawab}</div>
          <div id="umpan" aria-live="polite"></div>
          <div class="baris-tombol"><button class="tombol besar" id="periksa">Periksa</button></div>
        </div></div>`);
      if (q.gambar) gambarKe(q.gambar, $('#gbr'));
      const dengar = $('#dengar');
      const kalimat = () => polos(q.soal) + (q.jenis === 'pg' ? '. ' + q.opsi.map((o, i) => 'ABCDE'[i] + '. ' + polos(o)).join('. ') : '');
      if (dengar) tombolBaca(dengar, kalimat, q.mapel);
      if (this.bacaOtomatis()) setTimeout(() => Bacakan.bicara(kalimat(), q.mapel), 300);
      $$('.opsi button', w).forEach(b => b.onclick = () => {
        if (b.disabled) return;
        Suara.klik();
        $$('.opsi button', w).forEach(x => { x.classList.remove('pilih'); x.setAttribute('aria-checked', 'false'); });
        b.classList.add('pilih'); b.setAttribute('aria-checked', 'true'); P.pilih = b.dataset.h;
      });
      pasangBS(w);
      $$('.isi-jawab', w).forEach((inp, i, all) => inp.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); if (all[i + 1]) all[i + 1].focus(); else $('#periksa').click(); } }));
      const pertama = $('.isi-jawab', w); if (pertama && !matchMedia('(pointer:coarse)').matches) pertama.focus();
      if (sudah) tunjukkanHasil(q, P.hasil[q.id], null);
      else if (h.c === 1 && q.jenis === 'pg' && h.j) { const b = $(`.opsi button[data-h="${h.j}"]`, w); if (b) { b.classList.add('salah'); b.disabled = true; } }
      $('#periksa').onclick = () => sudah || P._lanjut ? lanjut() : periksa(q);
    };
    const tunjukkanHasil = (q, h, r) => {
      const u = $('#umpan'), btn = $('#periksa');
      if (q.jenis === 'bs' && h.kunci) periksaBS($('#jawab'), h.kunci);
      $$('.opsi button').forEach(b => { b.disabled = true; if (q.jenis === 'pg' && h.kunci && b.dataset.h === String(h.kunci).toLowerCase()) b.classList.add('benar'); if (h.j && b.dataset.h === h.j && !h.b) b.classList.add('salah'); });
      $$('.isi-jawab').forEach((inp, i) => { inp.disabled = true; if (h.j) inp.value = String(h.j).split(';')[i] || inp.value; });
      if (h.b) u.innerHTML = `<div class="umpan benar"><div class="judul-umpan">🎉 ${['Benar!', 'Hebat!', 'Mantap!', 'Tepat sekali!'][Math.floor(Math.random() * 4)]}</div>${r ? `+${r.xp} XP${r.koin ? ` · +${r.koin} koin` : ''}` : ''}</div>`;
      else u.innerHTML = `<div class="umpan salah"><div class="judul-umpan">💡 Belum tepat</div>Jawaban yang benar: <b>${kaya(h.kunci_teks || '')}</b>
        <div class="baris" style="margin-top:.6rem"><a class="tombol garis kecil" style="flex:0 0 auto" href="#/materi/${encodeURIComponent(q.mapel)}/${encodeURIComponent(q.materi)}">📖 Pelajari materinya</a>
        <button class="tombol abu kecil" style="flex:0 0 auto" id="lapor">🚩 Laporkan soal</button></div></div>`;
      const lp = $('#lapor'); if (lp) lp.onclick = () => this.laporSoal(q, h.j);
      btn.textContent = berikut() < 0 ? 'Lihat Hasil 🏁' : 'Lanjut ➜'; btn.disabled = false; P._lanjut = true; btn.focus();
    };
    const periksa = async q => {
      const btn = $('#periksa');
      let j = q.jenis === 'pg' ? P.pilih : q.jenis === 'bs' ? nilaiBS($('#jawab')).join(';') : $$('.isi-jawab').map(x => x.value.trim()).join(';');
      const kurangBS = q.jenis === 'bs' ? $$('.bs-baris').filter(r => !$('button.pilih', r)) : [];
      if (!j || kurangBS.length || (q.jenis !== 'pg' && $$('.isi-jawab').some(x => !x.value.trim()))) {
        kurangBS.forEach(r => r.classList.add('kurang'));
        $('#kartu-soal').classList.remove('goyang'); void $('#kartu-soal').offsetWidth; $('#kartu-soal').classList.add('goyang');
        toast(q.jenis === 'pg' ? 'Pilih salah satu jawaban dulu, ya.' : q.jenis === 'bs' ? `Pilih ${labelBS(q.soal).join(' atau ')} untuk semua pernyataan dulu, ya.` : 'Isi jawabanmu dulu, ya.'); return;
      }
      btn.disabled = true;
      const h0 = P.hasil[q.id] || { c: 0 };
      let r;
      try { r = await rpc('kj_jawab', { p_t: this.t, p_soal: q.id, p_jawab: j, p_sumber: cfg.mode, p_coba: (h0.c || 0) + 1 }); }
      catch (e) { toast(e.message, 'galat'); btn.disabled = false; return; }
      if (!r.ok) {
        if (r.status) { P.hasil[q.id] = { c: r.status.c, b: r.status.b, kunci: r.status.kunci, kunci_teks: r.status.kunci_teks, j: r.status.j }; tunjukkanHasil(q, P.hasil[q.id], null); }
        else { toast(r.pesan, 'galat'); btn.disabled = false; }
        return;
      }
      P.koin += r.koin; P.xp += r.xp; if (r.bonus) P.bonus = r.bonus;
      if (this.s) { this.s.koin += r.koin; this.s.xp += r.xp; }
      const h = P.hasil[q.id] = { c: r.coba, b: r.benar, kunci: r.kunci, kunci_teks: r.kunci_teks, j };
      $('.cip.kuning').textContent = `🪙 +${P.koin} · ⭐ +${P.xp} XP`;
      if (r.benar) { Suara.benar(); if (r.koin) setTimeout(() => Suara.koin(), 250); tunjukkanHasil(q, h, r); }
      else if (r.boleh_ulang) {
        Suara.salah();
        $('#umpan').innerHTML = '<div class="umpan coba"><div class="judul-umpan">🤔 Hampir! Coba sekali lagi.</div>' + (q.jenis === 'bs' && r.tepat != null ? `<b>${r.tepat} dari ${r.butir} pernyataan</b> sudah tepat. Periksa lagi, lalu ubah yang menurutmu keliru.` : 'Baca soalnya pelan-pelan, ya.') + '</div>';
        if (q.jenis === 'pg') { const b = $(`.opsi button[data-h="${j}"]`); if (b) { b.classList.remove('pilih'); b.classList.add('salah'); b.disabled = true; } P.pilih = null; }
        else { const f = $('.isi-jawab'); if (f) f.select(); }
        btn.disabled = false;
      } else { Suara.salah(); tunjukkanHasil(q, h, r); }
    };
    const lanjut = () => { P._lanjut = false; const n = berikut(); if (n < 0) return this.ringkasan(P); P.idx = n; tampil(); };
    tampil();
  },
  async laporSoal(q, jawabanku) {
    const j = jendela('Laporkan soal', `<p class="kecil abu-teks">Gurumu akan memeriksa soal ini. Terima kasih sudah teliti!</p>
      ${['Kunci jawabannya salah', 'Jawabanku benar tapi dianggap salah', 'Soalnya tidak jelas atau ada salah ketik', 'Lainnya'].map((a, i) => `<label class="cek"><input type="radio" name="al" value="${esc(a)}" ${i === 1 ? 'checked' : ''}> ${esc(a)}</label>`).join('')}
      <label for="lp-k">Keterangan (boleh kosong)</label><textarea id="lp-k" maxlength="250" style="min-height:70px"></textarea>
      <div class="baris-tombol"><button class="tombol" id="kirim-lp">Kirim Laporan</button></div>`);
    $('#kirim-lp', j.el).onclick = async () => {
      const al = $('input[name=al]:checked', j.el).value + ($('#lp-k', j.el).value.trim() ? ': ' + $('#lp-k', j.el).value.trim() : '');
      try { const r = await rpc('kj_lapor', { p_t: this.t, p_soal: q.id, p_alasan: al, p_jawaban: jawabanku || '' }); toast(r.pesan, r.ok ? 'ok' : 'galat'); j.tutup(); } catch (e) { toast(e.message, 'galat'); }
    };
  },
  ringkasan(P) {
    Bacakan.diam();
    const n = P.soal.length, benar1 = P.soal.filter(q => P.hasil[q.id] && P.hasil[q.id].b && P.hasil[q.id].c === 1).length;
    const benar = P.soal.filter(q => P.hasil[q.id] && P.hasil[q.id].b).length;
    const salah = P.soal.filter(q => P.hasil[q.id] && !P.hasil[q.id].b);
    const pr = n ? benar1 / n : 0;
    let kepala;
    if (P.mode === 'misi') {
      kepala = `<div class="besar">${P.bonus && P.bonus.sempurna ? '🌟' : '🏁'}</div><h1>Misi Hari Ini Selesai!</h1>
        ${P.bonus ? `<p>Bonus misi: <b>+${P.bonus.koin} koin, +${P.bonus.xp} XP</b>${P.bonus.sempurna ? ' (termasuk bonus sempurna!)' : ''}</p>
        <p class="cip merah" style="font-size:1.1rem">🔥 Runtun ${P.bonus.runtun} hari${P.bonus.pembeku_dipakai ? ` (pembeku dipakai ${P.bonus.pembeku_dipakai}×)` : ''}</p>` : '<p>Kamu sudah menyelesaikan misi hari ini. Datang lagi besok untuk misi baru!</p>'}`;
    } else if (P.mode === 'latihan') {
      const b = pr >= 0.9 ? 3 : pr >= 0.7 ? 2 : pr >= 0.5 ? 1 : 0;
      kepala = `<div class="bintang" aria-label="${b} bintang">${'★'.repeat(b)}<span style="color:#cbd5e1">${'★'.repeat(3 - b)}</span></div><h1>${b === 3 ? 'Luar biasa!' : b === 2 ? 'Bagus sekali!' : b === 1 ? 'Lumayan, terus berlatih!' : 'Jangan menyerah!'}</h1>`;
    } else kepala = `<div class="besar">🔁</div><h1>${benar} soal berhasil diperbaiki!</h1>`;
    if ((P.mode === 'misi' && P.bonus) || pr >= 0.9) { Suara.hore(); konfeti(); }
    this.fokus(`<div class="pemain"><div class="kartu hasil-akhir">${kepala}
      <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:.6rem;margin:1rem 0">
        <div class="stat"><b>${benar}/${n}</b><span>benar</span></div><div class="stat"><b>+${P.koin + (P.bonus ? P.bonus.koin : 0)}</b><span>koin</span></div><div class="stat"><b>+${P.xp + (P.bonus ? P.bonus.xp : 0)}</b><span>XP</span></div></div>
      <div class="baris-tombol" style="justify-content:center">
        ${P.mode === 'latihan' ? `<a class="tombol" href="#/latihan/${encodeURIComponent(P.mapel)}/${encodeURIComponent(P.materi)}" data-aksi="rute-ulang">✏️ Latihan Lagi</a><a class="tombol garis" href="#/materi/${encodeURIComponent(P.mapel)}/${encodeURIComponent(P.materi)}">📖 Baca Materi</a>` : ''}
        ${salah.length && P.mode !== 'ulang' ? `<a class="tombol hijau" href="#/ulang">🔁 Ulangi yang Salah</a>` : ''}
        <a class="tombol ${P.mode === 'latihan' ? 'abu' : ''}" href="#/beranda">🏠 Beranda</a></div></div>
      <div class="kartu"><h2>Tinjau jawaban</h2>${P.soal.map((q, i) => { const h = P.hasil[q.id] || {}; return `<div class="kartu-soal"><div class="pisah"><b>${i + 1}. ${h.b ? '✅' : '❌'}</b><span class="kecil abu-teks">${esc(q.mapel)} · ${esc(q.materi)}</span></div>
        <div>${kaya(q.soal)}</div>${gbrSoal(q)}<div class="kecil" style="margin-top:.3rem">Jawaban benar: <b>${kaya(h.kunci_teks || '—')}</b></div></div>`; }).join('')}</div></div>`);
  },

  /* ---------------- PR ---------------- */
  async halPR() {
    const w0 = this.shell('pr', 'PR dari Guru', '<div class="memuat">Memuat PR…</div>');
    let r; try { r = await rpc('kj_pr_daftar', { p_t: this.t }); } catch (e) { return; }
    if (!w0.isConnected) return;
    const belum = r.pr.filter(p => p.coba === 0), sudah = r.pr.filter(p => p.coba > 0);
    const kartu = p => `<div class="kartu topik"><div class="nama"><b style="font-size:1.08rem">${esc(p.judul)}</b><br>
      <span class="kecil abu-teks">${ikonMapel(p.mapel)} ${esc(p.mapel || 'Campuran')} · ${p.jumlah} soal · dari ${esc(p.guru)}</span><br>
      ${p.coba === 0 ? (p.lewat ? '<span class="pita merah">Terlambat — masih bisa dikumpulkan</span>' : `<span class="pita kuning">Tenggat ${tglJam(p.tenggat)} (${relatif(p.tenggat)})</span>`)
        : `<span class="pita hijau">Nilai ${p.nilai_terbaik ?? '-'}</span> ${p.perlu_dinilai ? '<span class="pita biru">Uraian sedang dinilai guru</span>' : ''} <span class="pita">Dikerjakan ${p.coba}/${p.maks_coba}×</span>`}
      ${p.catatan ? `<div class="kecil" style="margin-top:.3rem">📌 ${esc(p.catatan)}</div>` : ''}</div>
      <a class="tombol ${p.coba ? 'garis' : ''}" href="#/kerjakan/${p.id}">${p.coba === 0 ? 'Kerjakan ➜' : p.coba < p.maks_coba ? 'Lihat / Ulangi' : 'Lihat Hasil'}</a></div>`;
    $('#isi').innerHTML = `<h2>Perlu dikerjakan (${belum.length})</h2>${belum.map(kartu).join('') || '<div class="kartu kosong">Semua PR sudah dikerjakan. 🎉</div>'}
      <h2 style="margin-top:1.5rem">Sudah dikumpulkan (${sudah.length})</h2>${sudah.map(kartu).join('') || '<div class="kartu kosong">Belum ada.</div>'}`;
  },
  async kerjakanPR(id) {
    const w = this.fokus('<div class="memuat">Membuka PR…</div>');
    let r; try { r = await rpc('kj_pr_buka', { p_t: this.t, p_id: id }); if (!w.isConnected) return; } catch (e) { w.innerHTML = `<div class="galat">${esc(e.message)}</div>`; return; }
    if (!r.ok) { w.innerHTML = `<div class="kartu"><div class="galat">${esc(r.pesan)}</div><a class="tombol" href="#/pr">Kembali</a></div>`; return; }
    if (r.kerja && (!r.boleh || bacaSesi('pr_lihat_' + id, false))) { tulisSesi('pr_lihat_' + id, null); return this.hasilPR(r); }
    const kunciDraf = 'draf_pr_' + this.s.username + '_' + id;
    const draf = bacaSesi(kunciDraf, null) || { j: {}, urut: null };
    if (!draf.urut || draf.urut.length !== r.soal.length) { draf.urut = r.soal.map(q => q.id); if (r.pr.acak) draf.urut.sort(() => Math.random() - 0.5); }
    const peta = Object.fromEntries(r.soal.map(q => [q.id, q])), urut = draf.urut.filter(x => peta[x]);
    let idx = 0;
    const simpan = () => tulisSesi(kunciDraf, draf);
    const terisi = qid => { const v = draf.j[qid]; if (peta[qid].jenis === 'bs') return v != null && String(v).split(';').filter(Boolean).length === pisahBS(peta[qid].soal).butir.length; return v != null && String(v).replace(/;/g, '').trim() !== ''; };
    const tampil = () => {
      const q = peta[urut[idx]], bc = q.bacaan && r.bacaan[q.bacaan], v = draf.j[q.id] || '';
      const jw = q.jenis === 'pg' ? `<div class="opsi" role="radiogroup">${q.opsi.map((o, i) => `<button type="button" role="radio" aria-checked="${v === 'abcde'[i]}" class="${v === 'abcde'[i] ? 'pilih' : ''}" data-h="${'abcde'[i]}"><span class="huruf">${'ABCDE'[i]}</span><span>${kaya(o)}</span></button>`).join('')}</div>`
        : q.jenis === 'bs' ? htmlBS(q, v)
        : q.jenis === 'uraian' ? `<textarea id="uraian" aria-label="Jawaban uraian" placeholder="Tulis jawabanmu dengan kalimat lengkap…" maxlength="1500">${esc(v)}</textarea>`
        : `<div class="isian-baris">${Array.from({ length: q.n || 1 }, (_, i) => `<input class="isi-jawab" autocomplete="off" spellcheck="false" aria-label="Jawaban ${i + 1}" placeholder="${q.n > 1 ? 'Jawaban ' + (i + 1) : 'Ketik jawabanmu'}" value="${esc(String(v).split(';')[i] || '')}">`).join('')}</div>`;
      w.innerHTML = `<div class="pemain"><div class="pisah"><a class="tombol abu kecil" href="#/pr">✕ Tutup</a><b>📝 ${esc(r.pr.judul)}</b><span class="pita ${r.pr.lewat ? 'merah' : 'kuning'}">Tenggat ${tglJam(r.pr.tenggat)}</span></div>
        ${r.pr.catatan ? `<div class="info">📌 ${esc(r.pr.catatan)}</div>` : ''}
        ${r.kerja ? `<div class="info">Kamu sudah mengerjakan ${r.kerja.coba}× (nilai terbaik ${r.kerja.nilai_terbaik}). Kesempatan tersisa ${r.pr.maks_coba - r.kerja.coba}×. <a href="#" id="lihat-hasil">Lihat hasil sebelumnya</a></div>` : ''}
        <div class="titik-progres">${urut.map((x, i) => `<button class="titik ${terisi(x) ? 'isi' : ''} ${i === idx ? 'ini' : ''}" data-i="${i}" aria-label="Soal ${i + 1}${terisi(x) ? ' sudah diisi' : ''}">${i + 1}</button>`).join('')}</div>
        <div class="kartu"><div class="pisah"><span class="label-mapel" style="background:${warnaMapel(q.mapel)}">${ikonMapel(q.mapel)} ${esc(q.mapel)}</span>${Bacakan.ada ? '<button class="tombol-dengar" id="dengar" aria-label="Bacakan soal">🔊</button>' : ''}</div>
          <div class="kecil abu-teks" style="margin-top:.3rem">Soal ${idx + 1} dari ${urut.length}${q.jenis === 'uraian' ? ' · uraian (dinilai guru)' : ''}</div>
          ${bc ? `<details class="bacaan" open><summary>📄 Bacaan: ${esc(bc.judul || '')}</summary><div style="margin-top:.5rem">${kaya(bc.teks || '')}</div></details>` : ''}
          <div class="soal-teks">${kaya(q.jenis === 'bs' ? pisahBS(q.soal).awal : q.soal)}</div>${gbrSoal(q)}${jw}
          <div class="baris-tombol" style="justify-content:space-between"><button class="tombol abu" id="sblm" ${idx === 0 ? 'disabled' : ''}>← Sebelumnya</button>
            ${idx < urut.length - 1 ? '<button class="tombol" id="brkt">Berikutnya →</button>' : ''}</div></div>
        <div class="kartu pisah"><span><span id="n-isi">${urut.filter(terisi).length}</span> dari ${urut.length} soal terisi. Jawaban tersimpan otomatis selama tab ini terbuka.</span><button class="tombol hijau besar" id="kumpul">📤 Kumpulkan</button></div></div>`;
      $$('.opsi button', w).forEach(b => b.onclick = () => { draf.j[q.id] = b.dataset.h; simpan(); Suara.klik(); tampil(); });
      pasangBS(w, nv => { draf.j[q.id] = nv; simpan(); const t = $(`.titik[data-i="${idx}"]`, w); if (t) t.classList.toggle('isi', terisi(q.id)); const n = $('#n-isi', w); if (n) n.textContent = urut.filter(terisi).length; });
      const ur = $('#uraian', w); if (ur) ur.oninput = () => { draf.j[q.id] = ur.value; simpan(); };
      $$('.isi-jawab', w).forEach(inp => inp.oninput = () => { draf.j[q.id] = $$('.isi-jawab', w).map(x => x.value.trim()).join(';'); simpan(); });
      $$('.titik', w).forEach(b => b.onclick = () => { idx = +b.dataset.i; tampil(); });
      $('#sblm', w).onclick = () => { if (idx > 0) { idx--; tampil(); } };
      const br = $('#brkt', w); if (br) br.onclick = () => { idx++; tampil(); };
      const lh = $('#lihat-hasil', w); if (lh) lh.onclick = e => { e.preventDefault(); this.hasilPR(r); };
      const dg = $('#dengar', w); if (dg) tombolBaca(dg, () => polos(q.soal) + (q.jenis === 'pg' ? '. ' + q.opsi.map((o, i) => 'ABCDE'[i] + '. ' + polos(o)).join('. ') : ''), q.mapel);
      $('#kumpul', w).onclick = async () => {
        const kosong = urut.filter(x => !terisi(x)).length;
        if (!await tanya('Kumpulkan PR?', kosong ? `Masih ada <b>${kosong} soal kosong</b>. Yakin mau dikumpulkan sekarang?` : 'Semua soal sudah terisi. Kumpulkan sekarang?', 'Kumpulkan')) return;
        $('#kumpul', w).disabled = true;
        try {
          const k = await rpc('kj_pr_kumpul', { p_t: this.t, p_id: id, p_jawaban: draf.j });
          if (!k.ok) { toast(k.pesan, 'galat'); $('#kumpul', w).disabled = false; return; }
          tulisSesi(kunciDraf, null);
          if (k.nilai >= 80) { Suara.hore(); konfeti(); } else Suara.benar();
          toast(`PR terkumpul! Nilai ${k.nilai}${k.koin ? ` · +${k.koin} koin` : ''}`, 'ok');
          tulisSesi('pr_lihat_' + id, true); this.kerjakanPR(id);
        } catch (e) { toast(e.message, 'galat'); $('#kumpul', w).disabled = false; }
      };
    };
    tampil();
  },
  hasilPR(r) {
    const k = r.kerja;
    this.fokus(`<div class="pemain"><div class="kartu hasil-akhir"><div class="besar">${k.nilai_terbaik >= 80 ? '🏆' : k.nilai_terbaik >= 60 ? '👍' : '💪'}</div>
      <h1>${esc(r.pr.judul)}</h1><p style="font-size:2.4rem;font-weight:900;margin:.2rem 0;color:var(--biru3)">${k.nilai_terbaik ?? '-'}</p>
      <p>Nilai terakhir ${k.nilai} · ${k.benar} dari ${k.jumlah} soal benar · dikerjakan ${k.coba}×</p>
      ${k.perlu_dinilai ? '<div class="info">Soal uraianmu sedang dinilai guru. Nilai akan bertambah setelah dinilai.</div>' : ''}
      ${!r.tampil ? `<div class="info">${r.pr.tampil_kunci === 'tidak' ? 'Gurumu tidak menampilkan kunci jawaban untuk PR ini.' : r.boleh ? 'Kunci jawaban tampil setelah kesempatanmu habis atau tenggat lewat.' : 'Kunci jawaban tampil setelah tenggat lewat.'}</div>` : ''}
      <div class="baris-tombol" style="justify-content:center">${r.boleh ? `<button class="tombol" id="ulangi">Kerjakan Lagi (${r.pr.maks_coba - k.coba}× lagi)</button>` : ''}<a class="tombol garis" href="#/pr">Kembali ke PR</a></div></div>
      ${r.tampil ? `<div class="kartu"><h2>Pembahasan</h2>${r.soal.map((q, i) => { const jw = (k.jawaban || {})[q.id]; const ok = q.hasil; return `<div class="kartu-soal"><div class="pisah"><b>${i + 1}. ${q.jenis === 'uraian' ? (q.nilai_uraian != null ? '📝 ' + Math.round(q.nilai_uraian * 100) + '%' : '⏳') : ok ? '✅' : '❌'}</b><span class="kecil abu-teks">${esc(q.materi)}</span></div>
        <div>${kaya(q.soal)}</div>${gbrSoal(q)}<div class="kecil" style="margin-top:.3rem">Jawabanmu: <b>${q.jenis === 'pg' && jw ? jw.toUpperCase() + '. ' + kaya(q.opsi['abcde'.indexOf(jw)] || '') : kaya(teksJawab(q, jw) || '—')}</b></div>
        <div class="kecil">${q.jenis === 'uraian' ? 'Contoh jawaban' : 'Kunci'}: <b>${kaya(q.kunci_teks || '')}</b></div></div>`; }).join('')}</div>` : ''}</div>`);
    const u = $('#ulangi'); if (u) u.onclick = () => { tulisSesi('pr_lihat_' + r.pr.id, null); this.kerjakanPR(r.pr.id); };
  },

  /* ---------------- TOKO ---------------- */
  async halToko(tab) {
    tab = tab || 'karakter';
    const w0 = this.shell('toko', 'Toko Avatar', '<div class="memuat">Memuat…</div>');
    try { await this.muat(); } catch (e) { return; }
    if (!w0.isConnected) return;
    const s = this.s, av = { ...s.avatar }, milik = id => KATALOG.find(b => b.id === id && b.harga === 0) || s.barang.includes(id);
    const namaBarang = id => (KATALOG.find(b => b.id === id) || {}).nama || id;
    const tabs = [['karakter', '🐬 Karakter'], ['warna', '🎨 Warna'], ['topi', '🎩 Topi'], ['aksesori', '🕶️ Aksesori'], ['latar', '🏞️ Latar'], ['lain', '🧊 Lainnya']];
    const kartu = (b, pratinjau, dipakai, catatan = '') => {
      const punya = milik(b.id);
      return `<div class="barang ${dipakai ? 'dipakai' : ''}">${komo(pratinjau, 86, { label: b.nama })}<b>${esc(b.nama)}</b>${catatan}
        ${punya ? `<button class="tombol kecil ${dipakai ? 'abu' : 'hijau'}" data-pakai="${b.id}" ${dipakai ? 'disabled' : ''}>${dipakai ? 'Dipakai ✓' : 'Pakai'}</button>`
        : `<span class="harga">🪙 ${b.harga}</span><button class="tombol kecil" data-beli="${b.id}" ${s.koin < b.harga ? 'disabled' : ''}>${s.koin < b.harga ? 'Koin kurang' : 'Beli'}</button>`}</div>`;
    };
    const isiTab = () => {
      if (tab === 'lain') return `<div class="barang" style="max-width:360px"><div style="font-size:3rem">🧊</div><b>Pembeku Runtun</b><span class="kecil abu-teks">Melindungi runtunmu bila lupa misi 1 hari sekolah. Paling banyak 2.</span><span>Kamu punya <b>${s.pembeku}/2</b></span><span class="harga">🪙 50</span><button class="tombol kecil" data-beli="pembeku" ${s.pembeku >= 2 || s.koin < 50 ? 'disabled' : ''}>${s.pembeku >= 2 ? 'Sudah penuh' : s.koin < 50 ? 'Koin kurang' : 'Beli'}</button></div>`;
      const daftar = KATALOG.filter(b => b.jenis === tab);
      const grid = isi => `<div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(150px,1fr))">${isi}</div>`;
      if (tab === 'karakter') return `<p class="kecil abu-teks" style="margin:.2rem 0 .6rem">Setiap monster datang dengan <b>1 aksesori bonus</b>. Karakter baru memakai warna aslinya; warnanya bisa diganti lagi di tab Warna.</p>` +
        grid(daftar.map(b => kartu(b, { ...av, karakter: b.id, warna: '' }, (av.karakter || 'k-komo') === b.id,
          b.bonus ? `<span class="kecil abu-teks">🎁 ${milik(b.id) ? '' : 'Bonus: '}${esc(namaBarang(b.bonus))}</span>` : '')).join(''));
      const kosong = tab === 'warna' ? 'Warna asli' : 'Tanpa ' + tab;
      const lepas = `<div class="barang ${!av[tab] ? 'dipakai' : ''}">${komo({ ...av, [tab]: '' }, 86)}<b>${kosong}</b><button class="tombol kecil abu" data-pakai="" ${!av[tab] ? 'disabled' : ''}>${!av[tab] ? 'Dipakai ✓' : 'Pakai'}</button></div>`;
      return grid(lepas + daftar.map(b => kartu(b, { ...av, [tab]: b.id }, av[tab] === b.id)).join(''));
    };
    $('#isi').innerHTML = `<div class="grid dua"><div class="kartu" style="text-align:center">${komo(av, 190, { label: 'Avatar milikmu' })}
      <h2 style="margin:.4rem 0 0">Avatar milik ${esc(s.nama.split(' ')[0])}</h2><p class="abu-teks kecil">Kumpulkan koin dari misi harian, latihan, dan PR. Semua barang dibeli dengan koin, tanpa uang sungguhan.</p>
      <span class="cip kuning" style="font-size:1.2rem">🪙 ${angka(s.koin)} koin</span></div>
      <div class="kartu"><div class="tab" role="tablist">${tabs.map(t => `<button role="tab" class="${tab === t[0] ? 'aktif' : ''}" data-ke="toko|${t[0]}">${t[1]}</button>`).join('')}</div>${isiTab()}</div></div>`;
    $$('[data-beli]').forEach(b => b.onclick = async () => {
      const it = KATALOG.find(x => x.id === b.dataset.beli) || { nama: 'Pembeku Runtun', harga: 50 };
      const bonus = it.bonus && !s.barang.includes(it.bonus) ? `<br>🎁 Bonus: <b>${esc(namaBarang(it.bonus))}</b>` : '';
      if (!await tanya('Beli ' + it.nama + '?', `Harga <b>🪙 ${it.harga}</b>. Koinmu sekarang ${angka(s.koin)}.${bonus}`, 'Beli')) return;
      try { const r = await rpc('kj_beli', { p_t: this.t, p_id: b.dataset.beli }); if (r.ok) { Suara.koin(); toast('Berhasil membeli ' + r.nama + '!' + (r.bonus ? ' Bonus: ' + r.bonus + ' 🎁' : ''), 'ok'); } else toast(r.pesan, 'galat'); this.halToko(tab); } catch (e) { toast(e.message, 'galat'); }
    });
    $$('[data-pakai]').forEach(b => b.onclick = async () => {
      const baru = { ...av }; if (b.dataset.pakai) baru[tab] = b.dataset.pakai; else delete baru[tab];
      if (tab === 'karakter') delete baru.warna;
      try { const r = await rpc('kj_avatar', { p_t: this.t, p_avatar: baru }); if (r.ok) { Suara.klik(); this.halToko(tab); } else toast(r.pesan, 'galat'); } catch (e) { toast(e.message, 'galat'); }
    });
  },

  /* ---------------- PERINGKAT ---------------- */
  async halPeringkat(lingkup) {
    lingkup = lingkup === 'kelas' ? 'kelas' : 'rombel';
    const w0 = this.shell('peringkat', 'Papan Peringkat', '<div class="memuat">Memuat…</div>');
    let r; try { r = await rpc('kj_peringkat', { p_t: this.t, p_lingkup: lingkup }); } catch (e) { return; }
    if (!w0.isConnected) return;
    if (!r.ok) { $('#isi').innerHTML = `<div class="kartu kosong">${esc(r.pesan)}</div>`; return; }
    const s = this.s;
    $('#isi').innerHTML = `<div class="tab" role="tablist"><button role="tab" class="${lingkup === 'rombel' ? 'aktif' : ''}" data-ke="peringkat|rombel">Kelas ${s.kelas}${esc(s.rombel)}</button><button role="tab" class="${lingkup === 'kelas' ? 'aktif' : ''}" data-ke="peringkat|kelas">Semua kelas ${s.kelas}</button></div>
      <div class="kartu"><p class="abu-teks kecil">XP yang dikumpulkan <b>minggu ini</b> (mulai Senin). Peringkat diulang setiap minggu, jadi semua punya kesempatan!</p>
      ${r.daftar.length ? r.daftar.map(x => `<div class="baris-peringkat ${x.saya ? 'saya' : ''}"><span class="no">${x.nomor === 1 ? '🥇' : x.nomor === 2 ? '🥈' : x.nomor === 3 ? '🥉' : x.nomor}</span>${komo(x.avatar, 44)}<b>${esc(x.nama)}${x.saya ? ' (kamu)' : ''}</b><span class="xp">${angka(x.xp)} XP</span></div>`).join('')
        : '<p class="kosong">Belum ada yang mengumpulkan XP minggu ini. Jadilah yang pertama!</p>'}
      ${r.saya && !r.daftar.some(x => x.saya) ? `<div class="baris-peringkat saya"><span class="no">${r.saya.nomor}</span>${komo(s.avatar, 44)}<b>Kamu</b><span class="xp">${angka(r.saya.xp)} XP</span></div>` : ''}</div>`;
  },

  /* ---------------- RAPOR ---------------- */
  async halRapor() {
    const w0 = this.shell('rapor', 'Rapor Saya', '<div class="memuat">Memuat…</div>');
    let r; try { r = await rpc('kj_rapor', { p_t: this.t }); } catch (e) { return; }
    if (!w0.isConnected) return;
    $('#isi').innerHTML = raporHTML(r, this.s);
  },

  /* ---------------- AKUN ---------------- */
  halAkun() {
    const s = this.s;
    this.shell('', 'Akun Saya', `<div class="grid dua"><div class="kartu" style="text-align:center">${komo(s.avatar, 140)}<h2>${esc(s.nama)}</h2>
      <p>Kelas ${s.kelas}${esc(s.rombel)} · username <b>${esc(s.username)}</b></p>
      <p class="kecil">Agama: <b>${s.agama ? esc(s.agama) : 'belum diisi'}</b>${s.agama ? '' : ' — minta gurumu mengisinya'}</p>
      <p class="kecil">⏱️ Belajar hari ini: <b class="waktu-hari">${durasi(this.d.waktu_hari)}</b> <span class="abu-teks">(dihitung hanya saat login dan aktif)</span></p>
      <a class="tombol garis" href="#/toko">🛍️ Ganti avatar</a></div>
      <div class="kartu"><h2>Pengaturan</h2>
        <label class="cek"><input type="checkbox" id="st-suara" ${Suara.hidup ? 'checked' : ''}> Efek suara</label>
        ${Bacakan.ada ? `<label class="cek"><input type="checkbox" id="st-baca" ${this.bacaOtomatis() ? 'checked' : ''}> Bacakan soal otomatis</label>` : ''}
        <h3 style="margin-top:1rem">Ganti PIN</h3><form id="f-pin" class="baris"><input type="password" inputmode="numeric" maxlength="6" id="pin-l" placeholder="PIN lama" aria-label="PIN lama" required autocomplete="off">
        <input type="password" inputmode="numeric" maxlength="6" id="pin-b" placeholder="PIN baru (4–6 angka)" aria-label="PIN baru" required autocomplete="new-password"><button class="tombol" style="flex:0 0 auto">Simpan</button></form>
        <p class="kecil abu-teks">Jangan beri tahu PIN-mu kepada teman. Setelah PIN diganti, akunmu otomatis keluar dari perangkat lain.</p>
        <div class="baris-tombol"><button class="tombol garis" id="keluar-semua">Keluar dari semua perangkat</button><button class="tombol merah" id="keluar">Keluar</button></div>
        <p class="kecil abu-teks">Kelas Juara v${VERSI}</p></div></div>`);
    $('#st-suara').onchange = e => { Suara.hidup = e.target.checked; tulisLokal('suara', Suara.hidup); };
    const sb = $('#st-baca'); if (sb) sb.onchange = e => tulisLokal('baca_otomatis', e.target.checked);
    $('#f-pin').onsubmit = async e => {
      e.preventDefault();
      if (pinLemah($('#pin-b').value)) return toast('PIN baru terlalu mudah ditebak. Pilih angka lain.', 'galat');
      try { const r = await rpc('kj_ganti_pin', { p_t: this.t, p_lama: $('#pin-l').value, p_baru: $('#pin-b').value }); toast(r.ok ? 'PIN berhasil diganti.' : r.pesan, r.ok ? 'ok' : 'galat'); e.target.reset(); } catch (er) { if (!er.sesi) toast(er.message, 'galat'); }
    };
    $('#keluar').onclick = () => this.keluar();
    $('#keluar-semua').onclick = async () => { if (await tanya('Keluar dari semua perangkat?', 'Akunmu akan keluar di komputer, laptop, dan HP mana pun yang sedang dipakai.', 'Keluar semua')) this.keluar('Akunmu sudah keluar dari semua perangkat.', true); };
  }
};

/* rapor siswa — dipakai juga oleh panel guru */
function raporHTML(r, s) {
  const st = r.statistik, maxH = Math.max(1, ...r.harian.map(h => h.total));
  const per = {}; r.topik.forEach(t => (per[t.mapel] = per[t.mapel] || []).push(t));
  return `<div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(130px,1fr))">
      <div class="stat"><b>${angka(st.benar)}</b><span>jawaban benar</span></div><div class="stat"><b>${angka(st.misi)}</b><span>misi selesai</span></div>
      <div class="stat"><b>${angka(st.runtun_maks)}</b><span>runtun terbaik</span></div><div class="stat"><b>${angka(st.pr)}</b><span>PR dikumpulkan</span></div>
      <div class="stat"><b>${angka(st.emas)}</b><span>topik emas</span></div><div class="stat"><b>${angka(st.perak)}</b><span>topik perak ke atas</span></div></div>
    <div class="grid dua" style="margin-top:1rem">
      <section class="kartu"><h2>Kegiatan 14 hari terakhir</h2><p class="kecil abu-teks">Jumlah soal yang dijawab per hari (hijau = misi harian selesai).</p>
        <div class="grafik" role="img" aria-label="Grafik jumlah soal per hari">${r.harian.map(h => `<div class="kolom" title="${tglPendek(h.tgl)}: ${h.total} soal, ${h.benar} benar"><span class="nilai">${h.total || ''}</span>
          <div class="batang ${h.misi ? 'misi' : ''}" style="height:${Math.round(100 * h.total / maxH)}%"></div><span class="lbl">${new Date(h.tgl).getDate()}</span></div>`).join('')}</div></section>
      ${r.waktu ? (() => { const maxW = Math.max(60, ...r.waktu.map(w => w.detik)), minggu = r.waktu.slice(-7).reduce((a, w) => a + w.detik, 0);
        return `<section class="kartu"><h2>⏱️ Waktu belajar 14 hari</h2><p class="kecil abu-teks">Dihitung hanya saat login dan aktif belajar. 7 hari terakhir: <b>${durasi(minggu)}</b>.</p>
        <div class="grafik" role="img" aria-label="Grafik menit belajar per hari">${r.waktu.map(w => `<div class="kolom" title="${tglPendek(w.tgl)}: ${durasi(w.detik)}"><span class="nilai">${w.detik >= 60 ? Math.round(w.detik / 60) : ''}</span>
          <div class="batang" style="height:${Math.round(100 * w.detik / maxW)}%"></div><span class="lbl">${new Date(w.tgl).getDate()}</span></div>`).join('')}</div><p class="kecil abu-teks">Angka di atas batang = menit.</p></section>`; })() : ''}
      <section class="kartu"><h2>Ketepatan per pelajaran (30 hari)</h2>${r.akurasi.length ? r.akurasi.map(a => { const p = Math.round(100 * a.benar / a.total); return `<div class="hbar"><span>${ikonMapel(a.mapel)} ${esc(a.mapel)}</span><div class="bar ${p >= 70 ? 'hijau' : 'biru'}" title="${a.benar} dari ${a.total} benar"><i style="width:${p}%"></i></div><b>${p}%</b></div>`; }).join('') : '<p class="kosong">Belum ada jawaban.</p>'}</section></div>
    <section class="kartu"><h2>Penguasaan topik</h2>${Object.keys(per).map(m => { const ts = per[m]; const e = ts.filter(t => t.medali === 'emas').length;
      return `<details style="margin:.4rem 0"><summary class="pisah" style="cursor:pointer;padding:.4rem 0"><b>${ikonMapel(m)} ${esc(m)}</b><span><span class="medali emas">🥇 ${e}/${ts.length}</span> <span class="kecil abu-teks">lihat topik ▾</span></span></summary>
        ${ts.map(t => `<div class="hbar"><span class="kecil">${esc(t.materi)}</span><div class="bar biru" title="Penguasaan ${t.skor}%"><i style="width:${t.skor}%"></i></div><span class="medali ${t.medali}" title="${MEDALI[t.medali][1]}">${MEDALI[t.medali][0]}</span></div>`).join('')}</details>`; }).join('')}</section>
    <section class="kartu"><h2>🏅 Lencana</h2><div class="grid-lencana">${LENCANA.map(l => Siswa.lencanaHTML(l, st)).join('')}</div></section>
    <div class="grid dua"><section class="kartu"><h2>Riwayat PR</h2>${r.pr.length ? `<ul class="daftar">${r.pr.map(p => `<li class="pisah"><span><b>${esc(p.judul)}</b><br><span class="kecil abu-teks">${esc(p.mapel || 'Campuran')} · ${tglPendek(p.selesai)}</span></span><span class="pita hijau">${p.nilai ?? '-'}</span></li>`).join('')}</ul>` : '<p class="kosong">Belum ada.</p>'}</section>
      <section class="kartu"><h2>Riwayat koin</h2>${r.log.length ? `<ul class="daftar">${r.log.map(l => `<li class="pisah"><span class="kecil">${esc(l.ket)}<br><span class="abu-teks">${sejak(l.waktu)}</span></span><b style="color:${l.koin < 0 ? 'var(--merah)' : 'var(--hijau)'}">${l.koin > 0 ? '+' : ''}${l.koin} 🪙</b></li>`).join('')}</ul>` : '<p class="kosong">Belum ada.</p>'}</section></div>`;
}
