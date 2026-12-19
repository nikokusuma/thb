/* Lab Blok — kurikulum: Paket Dasar, Menengah, Akhir, dan Detektif Bug (debugging).
   Setiap pelajaran: materi + contoh blok + tugas latihan yang diperiksa otomatis.
   Setiap paket ditutup Misi Uji (tanpa petunjuk) untuk mengetes penguasaan. */
(function () {
'use strict';

/* pembantu menulis program contoh */
function P(fn) { return function () { const p = LB.Pembuat(); return fn(p); }; }

const janganTembus = xKiri => h => (h.robot.x > xKiri + 2 ? 'Bito menembus tembok! Seharusnya berhenti saat menyentuh tembok.' : null);
const kotak = (t, s) => { for (let i = 0; i < 4; i++) { t.maju(s); t.kanan(90); } };
const poli = (t, n, s) => { for (let i = 0; i < n; i++) { t.maju(s); t.kanan(360 / n); } };
const urut = (a, b) => { const r = []; for (let i = a; i >= b; i--) r.push(String(i)); return r; };
const tingtung = () => { const r = []; for (let i = 1; i <= 15; i++) r.push(i % 15 === 0 ? 'TingTung' : i % 3 === 0 ? 'Ting' : i % 5 === 0 ? 'Tung' : String(i)); return r; };

const KURIKULUM = [
/* =====================================================================
   PAKET DASAR
   ===================================================================== */
{
  id: 'dasar', nama: 'Paket Dasar', warna: 'biru', ikon: '🧩',
  deskripsi: 'Urutan, gerak, koordinat, pena, perulangan, animasi, dan peristiwa tombol.',
  item: [
  {
    id: 'd1', jenis: 'pelajaran', judul: 'Halo, Bito!', ringkas: 'Blok pertama & bendera hijau', tingkat: 'awal',
    dunia: { robot: { x: 0, y: -30 } },
    materi: [
      { h: 'Apa itu program?' },
      { p: 'Program adalah <b>daftar perintah</b> untuk komputer. Di Lab Blok, perintah itu berbentuk <b>blok</b> warna-warni yang disusun seperti puzzle. Robot kecil bernama <b>Bito</b> akan menjalankan perintahmu di panggung.' },
      { p: 'Setiap program butuh <b>pemicu</b>, yaitu blok kuning berpuncak bundar: <b>ketika 🏁 diklik</b>. Blok-blok di bawahnya baru berjalan saat tombol 🏁 (Jalankan) ditekan.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_katakan_detik', { TEKS: 'Halo!', DETIK: 2 })])), ket: 'Saat 🏁 diklik, Bito berkata “Halo!” selama 2 detik.' },
      { h: 'Cara menyusun blok' },
      { daftar: ['Klik nama kategori di kiri (misalnya <b>Peristiwa</b>).', 'Seret blok ke area kode yang luas.', 'Tempelkan blok di bawah blok lain sampai menempel (terdengar “klik”).', 'Klik kotak putih pada blok untuk mengetik teks atau angka.', 'Untuk membuang blok, seret kembali ke daftar blok di kiri.'] },
      { tips: 'Blok yang tidak menempel ke blok “ketika 🏁 diklik” tidak akan dijalankan. Pastikan semua blok tersambung!' },
      { kuis: { tanya: 'Blok mana yang membuat program mulai berjalan?', pilihan: ['katakan Halo!', 'ketika 🏁 diklik', 'gerak 10 langkah'], benar: 1, jelas: 'Blok kuning “ketika 🏁 diklik” adalah pemicu. Tanpa pemicu, blok lain diam saja.' } }
    ],
    tugas: 'Buat program: ketika 🏁 diklik, Bito mengatakan <b>Halo, aku Bito!</b>',
    target: ['Bito mengatakan “Halo, aku Bito!”'],
    uji: [{ harap: { akhir: 'Halo, aku Bito!' } }],
    maksBlok: 2,
    petunjuk: ['Buka kategori <b>Peristiwa</b> (kuning), seret blok “ketika 🏁 diklik” ke area kode.',
      'Buka kategori <b>Tampilan</b> (ungu), seret blok “katakan” dan tempelkan tepat di bawah blok bendera.',
      'Klik kotak putih di blok “katakan”, hapus tulisan lama, lalu ketik: Halo, aku Bito!']
  },
  {
    id: 'd2', jenis: 'pelajaran', judul: 'Urutan Langkah', ringkas: 'Gerak, putar, dan urutan', tingkat: 'gerak1',
    dunia: { robot: { x: -150, y: -100, arah: 90 }, bintang: [[50, -100], [50, 50]] },
    materi: [
      { h: 'Komputer mengikuti urutan' },
      { p: 'Blok dijalankan <b>dari atas ke bawah</b>, satu per satu. Susunan langkah yang berurutan untuk menyelesaikan masalah disebut <b>algoritma</b>. Kalau urutannya ditukar, hasilnya bisa berbeda!' },
      { p: '<b>gerak 10 langkah</b> membuat Bito maju ke arah hidungnya menghadap. <b>putar ↻</b> berputar searah jarum jam (ke kanan), <b>putar ↺</b> berlawanan arah jarum jam (ke kiri). Putaran 90 derajat = belok siku-siku.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_gerak', { LANGKAH: 100 }), p.b('lb_kanan', { DERAJAT: 90 }), p.b('lb_gerak', { LANGKAH: 50 })])), ket: 'Maju 100, belok kanan, lalu maju 50.' },
      { tips: 'Bito mengumpulkan bintang yang dilewatinya. Hidung kuning Bito menunjukkan arahnya.' },
      { kuis: { tanya: 'Bito menghadap ke kanan. Setelah “putar ↺ 90 derajat”, Bito menghadap ke mana?', pilihan: ['Atas', 'Bawah', 'Kiri'], benar: 0, jelas: 'Putar ↺ berarti berlawanan arah jarum jam. Dari kanan, berputar 90° ke kiri membuat Bito menghadap ke atas.' } }
    ],
    tugas: 'Kumpulkan <b>2 bintang</b>. Bintang pertama 200 langkah di depan Bito, bintang kedua 150 langkah di atas bintang pertama.',
    target: ['Kumpulkan semua bintang'],
    uji: [{ harap: { semuaBintang: true } }], maksBlok: 4,
    petunjuk: ['Mulai dengan “ketika 🏁 diklik”, lalu “gerak 200 langkah”.', 'Setelah sampai di bintang pertama, Bito harus menghadap ke atas: “putar ↺ 90 derajat”.', 'Terakhir “gerak 150 langkah”.']
  },
  {
    id: 'd3', jenis: 'pelajaran', judul: 'Koordinat x dan y', ringkas: 'Peta panggung & pergi ke', tingkat: 'koordinat',
    dunia: { robot: { x: 0, y: 0 }, bintang: [[120, 100], [-160, 120], [-100, -120]], grid: true },
    materi: [
      { h: 'Panggung adalah peta' },
      { p: 'Setiap titik di panggung punya alamat: <b>x</b> (kiri–kanan) dan <b>y</b> (bawah–atas). Titik tengah adalah <b>x: 0, y: 0</b>. Ke kanan x makin besar (sampai 240), ke kiri x negatif (sampai −240). Ke atas y makin besar (sampai 180), ke bawah y negatif (sampai −180).' },
      { p: 'Arahkan tetikus ke panggung: angka x dan y di bawah panggung menunjukkan alamat titik itu.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_pergi', { X: 100, Y: 50 }), p.b('lb_luncur', { DETIK: 1, X: -100, Y: 50 })])), ket: '“pergi ke” langsung melompat. “meluncur” bergerak perlahan.' },
      { tips: 'Panah merah di sumbu menunjukkan x: 0 dan y: 0. Garis tebal tiap 100 langkah.' },
      { kuis: { tanya: 'Titik di pojok kiri bawah panggung kira-kira…', pilihan: ['x: 240, y: 180', 'x: −240, y: −180', 'x: 0, y: 0'], benar: 1, jelas: 'Kiri berarti x negatif, bawah berarti y negatif.' } }
    ],
    tugas: 'Kumpulkan <b>3 bintang</b> dengan blok <b>pergi ke x: y:</b> atau <b>meluncur</b>. Arahkan tetikus ke bintang untuk membaca koordinatnya.',
    target: ['Kumpulkan semua bintang', 'Pakai “pergi ke” atau “meluncur”'],
    uji: [{ harap: { semuaBintang: true } }], wajibSalah: [['lb_pergi'], ['lb_luncur']], maksBlok: 4,
    petunjuk: ['Bintang pertama di x: 120, y: 100.', 'Bintang kedua di x: −160, y: 120. Bintang ketiga di x: −100, y: −120.', 'Susun: ketika 🏁 diklik → pergi ke (120, 100) → pergi ke (−160, 120) → pergi ke (−100, −120).']
  },
  {
    id: 'd4', jenis: 'pelajaran', judul: 'Menggambar dengan Pena', ringkas: 'Pena turun, naik, warna', tingkat: 'pena',
    dunia: { robot: { x: -50, y: 0, arah: 90 } },
    materi: [
      { h: 'Bito membawa pena' },
      { p: 'Setelah <b>pena turun</b>, setiap gerakan Bito meninggalkan garis. <b>pena naik</b> membuat Bito bergerak tanpa menggambar. Kamu juga bisa mengganti warna dan ukuran pena, atau <b>hapus semua gambar</b>.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_warna_pena', { WARNA: '#E63946' }), p.b('lb_pena_turun'), p.b('lb_gerak', { LANGKAH: 100 }), p.b('lb_kanan', { DERAJAT: 90 }), p.b('lb_gerak', { LANGKAH: 50 })])), ket: 'Menggambar garis merah berbentuk huruf L terbalik.' },
      { h: 'Persegi' },
      { p: 'Persegi punya 4 sisi yang sama panjang dan 4 sudut siku-siku. Jadi: maju, belok 90°, maju, belok 90°, … sebanyak 4 kali.' },
      { tips: 'Mulailah dengan pena turun, lalu maju dulu sebelum berbelok. Belok ke kanan atau ke kiri sama-sama boleh.' }
    ],
    tugas: 'Gambar <b>persegi</b> dengan sisi <b>100 langkah</b>. (Belum perlu perulangan — itu pelajaran berikutnya.)',
    target: ['Persegi 4 sisi, tiap sisi 100 langkah'],
    uji: [{ harap: { poligon: { sisi: 4, panjang: 100 } } }], wajib: ['lb_pena_turun'], maksBlok: 10,
    petunjuk: ['Awali dengan “pena turun”.', 'Ulangi pasangan “gerak 100 langkah” + “putar ↻ 90 derajat” sebanyak 4 kali.']
  },
  {
    id: 'd5', jenis: 'pelajaran', judul: 'Perulangan: Ulangi', ringkas: 'Ulangi … kali', tingkat: 'ulangi',
    dunia: { robot: { x: -40, y: 0, arah: 90 } },
    materi: [
      { h: 'Jangan menulis hal yang sama berkali-kali' },
      { p: 'Persegi tadi memakai pasangan blok yang sama 4 kali. Programmer memakai <b>perulangan</b> supaya program lebih pendek dan mudah diubah. Blok <b>ulangi 4 kali</b> menjalankan blok di dalam “mulut”-nya sebanyak 4 kali.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_pena_turun'), p.b('lb_ulangi', { KALI: 4 }, { DO: [p.b('lb_gerak', { LANGKAH: 100 }), p.b('lb_kanan', { DERAJAT: 90 })] })])), ket: 'Persegi hanya dengan 5 blok.' },
      { h: 'Rumus sudut' },
      { p: 'Untuk bangun datar beraturan, besar putaran = <b>360 ÷ banyak sisi</b>.<br>Segitiga: 360 ÷ 3 = 120°. Persegi: 90°. Segi lima: 72°. Segi enam: 60°.' },
      { kuis: { tanya: 'Untuk menggambar segi delapan beraturan, Bito harus berputar berapa derajat setiap sudut?', pilihan: ['80°', '45°', '60°'], benar: 1, jelas: '360 ÷ 8 = 45 derajat.' } }
    ],
    tugas: 'Gambar <b>segi enam beraturan</b> dengan sisi <b>80 langkah</b> memakai blok <b>ulangi</b>.',
    target: ['Segi enam, tiap sisi 80 langkah', 'Pakai “ulangi … kali”', '⭐ Hemat: maksimal 5 blok'],
    uji: [{ harap: { poligon: { sisi: 6, panjang: 80 } } }], wajib: ['lb_ulangi', 'lb_pena_turun'], maksBlok: 5,
    petunjuk: ['Segi enam punya 6 sisi, jadi ulangi 6 kali.', 'Putaran tiap sudut = 360 ÷ 6.', 'Di dalam ulangi: “gerak 80 langkah” lalu “putar ↻ 60 derajat”.']
  },
  {
    id: 'd6', jenis: 'pelajaran', judul: 'Animasi: Tunggu & Kostum', ringkas: 'Kostum berganti, gerak terlihat', tingkat: 'dasar',
    dunia: { robot: { x: -150, y: 0, arah: 90 } },
    materi: [
      { h: 'Rahasia animasi' },
      { p: 'Film kartun sebenarnya kumpulan gambar yang berganti cepat. Bito punya 4 <b>kostum</b>. Kalau kostumnya diganti sedikit demi sedikit sambil bergerak, Bito terlihat berjalan.' },
      { p: 'Komputer bekerja sangat cepat, jadi gerakan bisa selesai sebelum mata melihatnya. Blok <b>tunggu … detik</b> memberi jeda supaya setiap langkah terlihat.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_ulangi', { KALI: 6 }, { DO: [p.b('lb_kostum_lanjut'), p.b('lb_tunggu', { DETIK: 0.3 })] })])), ket: 'Bito berganti kostum 6 kali, tiap 0,3 detik.' },
      { tips: 'Coba ubah angka tunggu. Semakin kecil, semakin cepat animasinya.' }
    ],
    tugas: 'Buat Bito <b>berjalan 100 langkah</b> ke kanan dengan animasi: ulangi 10 kali → gerak 10 langkah, kostum berikutnya, tunggu 0,2 detik.',
    target: ['Bito berpindah 100 langkah', 'Kostum berganti setiap langkah', 'Ada jeda (tunggu)'],
    uji: [{ harap: { x: -50, kostumGanti: 8, waktuMin: 1.5 } }], wajib: ['lb_ulangi', 'lb_tunggu', 'lb_kostum_lanjut'], maksBlok: 5,
    petunjuk: ['Pakai “ulangi 10 kali”.', 'Di dalamnya: “gerak 10 langkah”, “kostum berikutnya” (Tampilan), “tunggu 0.2 detik” (Kontrol).']
  },
  {
    id: 'd7', jenis: 'pelajaran', judul: 'Kendalikan dengan Tombol', ringkas: 'Peristiwa: ketika tombol ditekan', tingkat: 'dasar',
    dunia: { robot: { x: 0, y: 0, arah: 90 }, grid: true },
    materi: [
      { h: 'Program yang menunggu kejadian' },
      { p: 'Selain bendera hijau, ada pemicu lain: <b>ketika tombol … ditekan</b>. Kejadian seperti menekan tombol atau mengeklik disebut <b>peristiwa (event)</b>. Satu program boleh punya banyak pemicu, masing-masing dengan susunan bloknya sendiri.' },
      { contoh: P(p => p.prog([p.b('lb_tombol', { KUNCI: 'kanan' }), p.b('lb_ubah_x', { NILAI: 20 })], [p.b('lb_tombol', { KUNCI: 'spasi' }), p.b('lb_katakan_detik', { TEKS: 'Hop!', DETIK: 1 })])), ket: 'Dua pemicu berbeda.' },
      { tips: 'Klik panggung dulu, lalu tekan tombol panah di papan ketik untuk mencoba.' }
    ],
    tugas: 'Setiap tombol <b>panah</b> ditekan, Bito bergerak <b>20 langkah</b> ke arah panah itu (kanan, kiri, atas, bawah).',
    target: ['Panah kanan/kiri: x bertambah/berkurang 20', 'Panah atas/bawah: y bertambah/berkurang 20'],
    uji: [
      { nama: 'Tes tombol 1', tombol: [{ t: 0.1, k: 'kanan' }, { t: 0.4, k: 'kanan' }, { t: 0.7, k: 'atas' }, { t: 1.0, k: 'kiri' }, { t: 1.3, k: 'kanan' }, { t: 1.6, k: 'atas' }, { t: 1.9, k: 'bawah' }], durasi: 2.6, harap: { posisi: { x: 40, y: 20, tol: 2 }, selesai: false } },
      { nama: 'Tes tombol 2', tombol: [{ t: 0.1, k: 'kiri' }, { t: 0.4, k: 'kiri' }, { t: 0.7, k: 'bawah' }, { t: 1.0, k: 'bawah' }, { t: 1.3, k: 'bawah' }, { t: 1.6, k: 'kanan' }], durasi: 2.3, harap: { posisi: { x: -20, y: -60, tol: 2 }, selesai: false } }
    ],
    wajib: ['lb_tombol'], maksBlok: 8,
    petunjuk: ['Pakai 4 blok “ketika tombol … ditekan”, pilih panah kanan, kiri, atas, bawah.', 'Panah kanan: “ubah x sebesar 20”. Panah kiri: “ubah x sebesar −20”.', 'Panah atas: “ubah y sebesar 20”. Panah bawah: “ubah y sebesar −20”.']
  },
  {
    id: 'du1', jenis: 'uji', judul: 'Misi Uji: Tangga Bintang', tingkat: 'dasar',
    dunia: { robot: { x: -180, y: -120, arah: 90 }, bintang: [[-100, -120], [-100, -40], [-20, -40], [-20, 40], [60, 40], [60, 120]] },
    tugas: 'Kumpulkan <b>6 bintang</b> yang tersusun seperti tangga. Jarak antarbintang 80 langkah. Gunakan <b>perulangan</b>.',
    target: ['Kumpulkan semua bintang', 'Pakai perulangan', '⭐ Hemat: maksimal 6 blok'],
    uji: [{ harap: { semuaBintang: true } }], wajib: ['lb_ulangi'], maksBlok: 6
  },
  {
    id: 'du2', jenis: 'uji', judul: 'Misi Uji: Segitiga Sama Sisi', tingkat: 'dasar',
    dunia: { robot: { x: -60, y: 0, arah: 90 } },
    tugas: 'Gambar <b>segitiga sama sisi</b> dengan sisi <b>120 langkah</b> memakai perulangan.',
    target: ['Segitiga, tiap sisi 120 langkah', 'Pakai perulangan', '⭐ Hemat: maksimal 5 blok'],
    uji: [{ harap: { poligon: { sisi: 3, panjang: 120 } } }], wajib: ['lb_ulangi', 'lb_pena_turun'], maksBlok: 5
  },
  {
    id: 'du3', jenis: 'uji', judul: 'Misi Uji: Persegi yang Rusak', tingkat: 'dasar', debug: true,
    dunia: { robot: { x: -50, y: 0, arah: 90 } },
    tugas: 'Program ini seharusnya menggambar <b>persegi bersisi 100</b>, tetapi hasilnya aneh. Jalankan, temukan kesalahannya, lalu perbaiki.',
    target: ['Persegi 4 sisi, tiap sisi 100 langkah'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_pena_turun'), p.b('lb_ulangi', { KALI: 3 }, { DO: [p.b('lb_gerak', { LANGKAH: 100 }), p.b('lb_kanan', { DERAJAT: 80 })] })])),
    uji: [{ harap: { poligon: { sisi: 4, panjang: 100 } } }], maksBlok: 5
  }
  ]
},

/* =====================================================================
   PAKET MENENGAH
   ===================================================================== */
{
  id: 'menengah', nama: 'Paket Menengah', warna: 'kuning', ikon: '🔀', syarat: 'dasar',
  deskripsi: 'Variabel, operator, bertanya, percabangan jika–maka, sensor, dan logika.',
  item: [
  {
    id: 'm1', jenis: 'pelajaran', judul: 'Variabel: Kotak Penyimpan', ringkas: 'Membuat & mengubah variabel', tingkat: 'menengah',
    dunia: { robot: { x: -150, y: 0, arah: 90 } },
    materi: [
      { h: 'Variabel = kotak bernama' },
      { p: '<b>Variabel</b> adalah kotak bernama untuk menyimpan nilai, misalnya skor, nyawa, atau jumlah langkah. Nilainya bisa berubah saat program berjalan.' },
      { daftar: ['Klik kategori <b>Variabel</b> → <b>Buat Variabel</b>, beri nama (misalnya <i>skor</i>).', '<b>atur skor ke 0</b> mengisi kotak dengan nilai baru.', '<b>ubah skor sebesar 1</b> menambah isinya (pakai angka negatif untuk mengurangi).', 'Blok bundar <b>skor</b> membaca isinya — bisa dimasukkan ke blok lain, misalnya “katakan”.'] },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_var_atur', { VAR: 'skor', NILAI: '0' }), p.b('lb_ulangi', { KALI: 3 }, { DO: [p.b('lb_var_ubah', { VAR: 'skor', NILAI: 10 })] }), p.b('lb_katakan', { TEKS: p.v('skor') })])), ket: 'Skor akhirnya 30.' },
      { tips: 'Variabel <b>tidak kembali ke 0 sendiri</b> ketika program dijalankan lagi. Biasakan selalu “atur … ke 0” di awal program! Nilai variabel tampil di pojok panggung.' },
      { kuis: { tanya: 'Program: atur poin ke 5, ubah poin sebesar 3, ubah poin sebesar −1. Berapa isi poin?', pilihan: ['9', '7', '8'], benar: 1, jelas: '5 + 3 − 1 = 7.' } }
    ],
    tugas: 'Buat variabel <b>langkah</b>. Atur ke 0, lalu ulangi 5 kali: gerak 20 langkah dan ubah langkah sebesar 1. Terakhir, Bito mengatakan nilai <b>langkah</b>.',
    target: ['Bito maju 100 langkah', 'Bito mengatakan 5', 'Variabel langkah bernilai 5'],
    uji: [{ harap: { akhir: '5', x: -50, var: { langkah: 5 } } }], wajib: ['lb_var_atur', 'lb_var_ubah', 'lb_ulangi'], maksBlok: 7,
    petunjuk: ['Klik <b>Variabel → Buat Variabel</b>, ketik “langkah”.', 'Urutan: atur langkah ke 0 → ulangi 5 kali (gerak 20, ubah langkah sebesar 1) → katakan (langkah).', 'Blok bundar “langkah” dimasukkan ke lubang blok “katakan”.']
  },
  {
    id: 'm2', jenis: 'pelajaran', judul: 'Bertanya & Menghitung', ringkas: 'Tanya, jawaban, operator', tingkat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Program yang bisa diajak bicara' },
      { p: 'Blok <b>tanya … dan tunggu</b> (kategori Indra) membuat Bito bertanya dan menunggu kamu mengetik. Apa yang kamu ketik tersimpan di blok bundar <b>jawaban</b>.' },
      { h: 'Operator' },
      { p: 'Blok hijau <b>Operator</b> menghitung: <b>+</b>, <b>−</b>, <b>×</b>, <b>÷</b>, juga <b>acak</b>. Blok <b>gabungkan</b> menyambung dua teks menjadi kalimat.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_tanya', { TEKS: 'Siapa namamu?' }), p.b('lb_katakan', { TEKS: p.b('lb_gabung', { A: 'Halo, ', B: p.b('lb_jawaban') }) })])), ket: 'Bito menyapa dengan namamu.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_tanya', { TEKS: 'Masukkan angka' }), p.b('lb_katakan', { TEKS: p.b('lb_kali', { A: p.b('lb_jawaban'), B: '2' }) })])), ket: 'Bito mengatakan dua kali lipat angkamu.' },
      { tips: 'Saat dijalankan dengan 🏁, ketik jawaban di kotak bawah panggung lalu tekan Enter.' }
    ],
    tugas: 'Bito bertanya <b>“Berapa umurmu?”</b>, lalu mengatakan umurmu <b>5 tahun lagi</b> (jawaban + 5).',
    target: ['Untuk jawaban 10, Bito mengatakan 15'],
    uji: [{ masukan: ['10'], harap: { akhir: '15' } }, { masukan: ['7'], harap: { akhir: '12' } }, { masukan: ['12'], harap: { akhir: '17' } }],
    wajib: ['lb_tanya', 'lb_tambah'], maksBlok: 5,
    petunjuk: ['Susun: ketika 🏁 diklik → tanya “Berapa umurmu?” dan tunggu → katakan (…).', 'Masukkan blok “( ) + ( )” ke dalam “katakan”.', 'Isi lubang kiri dengan blok “jawaban”, lubang kanan dengan angka 5.']
  },
  {
    id: 'm3', jenis: 'pelajaran', judul: 'Jika … Maka', ringkas: 'Percabangan & perbandingan', tingkat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Program yang bisa memilih' },
      { p: 'Blok <b>jika &lt;syarat&gt; maka</b> hanya menjalankan blok di dalamnya bila syaratnya <b>benar</b>. Syarat berbentuk segi enam, misalnya <b>( ) = ( )</b>, <b>( ) &gt; ( )</b>, <b>( ) &lt; ( )</b>. Pada blok perbandingan, klik tanda di tengah untuk memilih =, &gt;, &lt;, ≥, ≤, atau ≠.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_tanya', { TEKS: 'Berapa 3 + 4?' }), p.b('lb_jika', { SYARAT: p.b('lb_banding', { A: p.b('lb_jawaban'), OP: 'eq', B: '7' }) }, { DO: [p.b('lb_katakan', { TEKS: 'Benar!' })] })])), ket: 'Jika jawabannya 7, Bito berkata “Benar!”. Kalau bukan, Bito diam.' },
      { kuis: { tanya: 'Syarat (8 > 10) bernilai…', pilihan: ['benar', 'salah'], benar: 1, jelas: '8 tidak lebih besar dari 10, jadi syaratnya salah dan blok di dalam “jika” dilewati.' } }
    ],
    tugas: 'Bito menjadi penjaga pintu. Bito bertanya <b>“Apa kata sandinya?”</b>. Jika jawabannya <b>bito123</b>, Bito mengatakan <b>Silakan masuk!</b> Jika salah, Bito diam saja.',
    target: ['Sandi benar → “Silakan masuk!”', 'Sandi salah → Bito tidak mempersilakan masuk'],
    uji: [{ masukan: ['bito123'], harap: { akhir: 'Silakan masuk!' } }, { masukan: ['apel'], harap: { tidakKatakan: 'Silakan masuk!' } }, { masukan: ['bito12'], harap: { tidakKatakan: 'Silakan masuk!' } }],
    wajib: ['lb_jika'], maksBlok: 6,
    petunjuk: ['Setelah blok “tanya”, pasang blok “jika … maka” (Kontrol).', 'Masukkan blok “( ) = ( )” ke lubang segi enam. Kiri: jawaban, kanan: bito123.', 'Di dalam “jika”: katakan “Silakan masuk!”.']
  },
  {
    id: 'm4', jenis: 'pelajaran', judul: 'Jika … Lainnya: Genap atau Ganjil', ringkas: 'Dua pilihan & sisa bagi', tingkat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Dua jalan' },
      { p: 'Blok <b>jika … maka … lainnya</b> punya dua mulut. Bila syarat benar, mulut atas dijalankan; bila salah, mulut <b>lainnya</b> yang dijalankan. Pasti salah satu.' },
      { h: 'Sisa bagi' },
      { p: '<b>sisa bagi 7 oleh 2</b> = 1 (karena 7 = 3 × 2 + 1). Bilangan <b>genap</b> selalu bersisa 0 jika dibagi 2, bilangan <b>ganjil</b> bersisa 1.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_tanya', { TEKS: 'Berapa nilaimu?' }), p.b('lb_jika_lain', { SYARAT: p.b('lb_banding', { A: p.b('lb_jawaban'), OP: 'ge', B: '60' }) }, { DO: [p.b('lb_katakan', { TEKS: 'Bagus!' })], ELSE: [p.b('lb_katakan', { TEKS: 'Ayo belajar lagi!' })] })])), ket: 'Pilih salah satu dari dua kalimat.' }
    ],
    tugas: 'Bito bertanya <b>“Masukkan angka”</b>. Jika angkanya genap, Bito mengatakan <b>genap</b>; jika tidak, Bito mengatakan <b>ganjil</b>.',
    target: ['8 → genap, 3 → ganjil, 0 → genap'],
    uji: [8, 3, 0, 15, 22].map(n => ({ masukan: [String(n)], harap: { akhir: n % 2 ? 'ganjil' : 'genap' } })),
    wajib: ['lb_jika_lain', 'lb_sisa'], maksBlok: 9,
    petunjuk: ['Pakai “jika … maka … lainnya”.', 'Syaratnya: ( sisa bagi (jawaban) oleh 2 ) = 0.', 'Mulut atas: katakan genap. Mulut lainnya: katakan ganjil.']
  },
  {
    id: 'm5', jenis: 'pelajaran', judul: 'Sensor: Berhenti di Tembok', ringkas: 'Menyentuh? & ulangi sampai', tingkat: 'menengah',
    dunia: { robot: { x: -190, y: 0, arah: 90 }, tembok: [[100, 0, 20, 140]] },
    materi: [
      { h: 'Bito bisa merasakan' },
      { p: 'Blok biru muda <b>Indra</b> adalah sensor. <b>menyentuh tembok?</b> bernilai benar saat Bito menempel tembok. Sensor dipakai sebagai syarat.' },
      { p: '<b>ulangi sampai &lt;syarat&gt;</b> terus mengulang <i>sampai</i> syaratnya benar. Ini cocok kalau kita tidak tahu berapa kali harus mengulang.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_ulangi_sampai', { SYARAT: p.b('lb_menyentuh', { BENDA: 'tepi' }) }, { DO: [p.b('lb_gerak', { LANGKAH: 5 })] }), p.b('lb_katakan', { TEKS: 'Ujung panggung!' })])), ket: 'Bito berjalan sampai tepi panggung, di mana pun ia mulai.' },
      { tips: 'Saat diperiksa, posisi tembok akan berbeda-beda. Jadi jangan menghitung langkah sendiri — pakai sensor!' }
    ],
    tugas: 'Bito berjalan ke kanan <b>sampai menyentuh tembok</b>, lalu berhenti dan mengatakan <b>Sampai!</b>',
    target: ['Bito berhenti tepat saat menyentuh tembok', 'Bito mengatakan “Sampai!”', 'Bekerja untuk posisi tembok mana pun'],
    uji: [100, 20, 170].map(x => ({ nama: `Tembok di x: ${x}`, dunia: { tembok: [[x, 0, 20, 140]] }, harap: { menyentuhTembok: true, akhir: 'Sampai!', custom: janganTembus(x - 18) } })),
    maksBlok: 5,
    petunjuk: ['Pakai “ulangi sampai &lt; &gt;” dari Kontrol.', 'Syaratnya: “menyentuh tembok ?” (Indra).', 'Di dalam ulangi: “gerak 5 langkah”. Setelah ulangi: katakan “Sampai!”.']
  },
  {
    id: 'm6', jenis: 'pelajaran', judul: 'Logika: dan, atau, tidak', ringkas: 'Syarat bertingkat', tingkat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Menggabungkan syarat' },
      { p: '<b>&lt;A&gt; dan &lt;B&gt;</b> benar jika keduanya benar. <b>&lt;A&gt; atau &lt;B&gt;</b> benar jika salah satunya benar. <b>tidak &lt;A&gt;</b> membalik benar ↔ salah.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_tanya', { TEKS: 'Suhu hari ini?' }), p.b('lb_jika', { SYARAT: p.b('lb_dan', { A: p.b('lb_banding', { A: p.b('lb_jawaban'), OP: 'ge', B: '20' }), B: p.b('lb_banding', { A: p.b('lb_jawaban'), OP: 'le', B: '30' }) }) }, { DO: [p.b('lb_katakan', { TEKS: 'Sejuk!' })] })])), ket: 'Sejuk jika suhu antara 20 dan 30.' },
      { h: 'Jika di dalam jika' },
      { p: 'Blok “jika … lainnya” boleh dimasukkan ke mulut “lainnya” untuk membuat tiga pilihan atau lebih.' },
      { kuis: { tanya: 'Jika umur = 15, syarat (umur ≥ 13) dan (umur ≤ 17) bernilai…', pilihan: ['benar', 'salah'], benar: 0, jelas: '15 ≥ 13 benar dan 15 ≤ 17 benar, jadi “dan” bernilai benar.' } }
    ],
    tugas: 'Bito bertanya <b>“Berapa umurmu?”</b>. Di bawah 13 → <b>anak</b>. 13 sampai 17 → <b>remaja</b>. 18 ke atas → <b>dewasa</b>.',
    target: ['12 → anak, 13 → remaja, 17 → remaja, 18 → dewasa'],
    uji: [5, 12, 13, 17, 18, 40].map(n => ({ masukan: [String(n)], harap: { akhir: n < 13 ? 'anak' : n <= 17 ? 'remaja' : 'dewasa' } })),
    maksBlok: 12,
    petunjuk: ['Pakai “jika … lainnya”. Syarat pertama: jawaban &lt; 13 → anak.', 'Di mulut “lainnya”, pasang “jika … lainnya” lagi: jawaban &lt; 18 → remaja, lainnya → dewasa.', 'Perhatikan batasnya: 13 harus remaja, 18 harus dewasa.']
  },
  {
    id: 'm7', jenis: 'pelajaran', judul: 'Selamanya & Pantul', ringkas: 'Perulangan tanpa akhir', tingkat: 'menengah',
    dunia: { robot: { x: 0, y: 0, arah: 90 } },
    materi: [
      { h: 'Selamanya' },
      { p: 'Blok <b>selamanya</b> mengulang terus sampai tombol ⏹ ditekan. Ini dipakai di game: musuh yang terus bergerak, latar yang terus berputar, atau sensor yang terus memeriksa.' },
      { p: '<b>jika di tepi, pantulkan</b> membuat Bito berbalik arah ketika menyentuh tepi panggung. <b>atur gaya putar kiri-kanan</b> membuat Bito tidak terbalik saat berbalik.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_selamanya', {}, { DO: [p.b('lb_kanan', { DERAJAT: 5 }), p.b('lb_gerak', { LANGKAH: 4 })] })])), ket: 'Bito berputar-putar membentuk lingkaran tanpa henti.' },
      { tips: 'Tidak ada blok yang bisa ditempel di bawah “selamanya”, karena perulangannya tidak pernah selesai.' }
    ],
    tugas: 'Buat Bito <b>mondar-mandir</b> dari tepi kiri ke tepi kanan panggung terus-menerus, tanpa terbalik.',
    target: ['Bito bolak-balik menyentuh tepi kiri dan kanan', 'Pakai “selamanya” dan “jika di tepi, pantulkan”'],
    uji: [{ durasi: 8, harap: { selesai: false, custom: h => (h.minX < -205 && h.maxX > 205 ? null : 'Bito belum bolak-balik sampai tepi kiri dan tepi kanan.') } }],
    wajib: ['lb_selamanya', 'lb_pantul'], maksBlok: 5,
    petunjuk: ['Mulai: atur gaya putar kiri-kanan.', 'Lalu “selamanya”: gerak 6 langkah + jika di tepi, pantulkan.']
  },
  {
    id: 'mu1', jenis: 'uji', judul: 'Misi Uji: Kalkulator Luas', tingkat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    tugas: 'Bito bertanya <b>panjang</b>, lalu bertanya <b>lebar</b> sebuah persegi panjang. Setelah itu Bito mengatakan <b>luasnya</b> (panjang × lebar).',
    target: ['Bertanya dua kali', 'Mengatakan luas yang benar'],
    uji: [[5, 4], [7, 3], [10, 10], [12, 0]].map(([a, b]) => ({ masukan: [String(a), String(b)], harap: { akhir: String(a * b) } })),
    wajib: ['lb_tanya', 'lb_kali'], maksBlok: 9
  },
  {
    id: 'mu2', jenis: 'uji', judul: 'Misi Uji: Nilai Ujian', tingkat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    tugas: 'Bito bertanya <b>nilai ujian</b>. Nilai <b>75 atau lebih</b> → Bito mengatakan <b>Lulus</b>. Di bawah 75 → <b>Remedial</b>.',
    target: ['Benar untuk semua nilai, termasuk tepat 75'],
    uji: [80, 75, 74, 100, 0].map(n => ({ masukan: [String(n)], harap: { akhir: n >= 75 ? 'Lulus' : 'Remedial' } })),
    maksBlok: 7
  },
  {
    id: 'mu3', jenis: 'uji', judul: 'Misi Uji: Hitung Mundur', tingkat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    tugas: 'Bito bertanya <b>“Mulai dari berapa?”</b>. Lalu Bito menghitung mundur sampai 1 (mengatakan setiap angka), kemudian mengatakan <b>Selesai!</b> Contoh untuk 3: 3, 2, 1, Selesai!',
    target: ['Menghitung mundur dengan benar', 'Diakhiri “Selesai!”'],
    uji: [3, 5, 1].map(n => ({ masukan: [String(n)], harap: { katakan: urut(n, 1).concat(['Selesai!']) } })),
    wajib: ['lb_var_ubah'], maksBlok: 10
  }
  ]
},

/* =====================================================================
   PAKET AKHIR
   ===================================================================== */
{
  id: 'akhir', nama: 'Paket Akhir', warna: 'merah', ikon: '🚀', syarat: 'menengah',
  deskripsi: 'Perulangan bersarang, blok buatan sendiri, daftar, algoritma, dan teks.',
  item: [
  {
    id: 'a1', jenis: 'pelajaran', judul: 'Perulangan Bersarang', ringkas: 'Ulangi di dalam ulangi', tingkat: 'akhir',
    dunia: { robot: { x: 0, y: 0, arah: 90 } },
    materi: [
      { h: 'Perulangan di dalam perulangan' },
      { p: 'Perulangan boleh diletakkan di dalam perulangan lain. Perulangan dalam selesai seluruhnya dulu, baru perulangan luar maju satu putaran. Seperti jam: jarum menit berputar penuh untuk setiap satu langkah jarum jam.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_pena_turun'), p.b('lb_ulangi', { KALI: 3 }, { DO: [p.b('lb_ulangi', { KALI: 4 }, { DO: [p.b('lb_gerak', { LANGKAH: 40 }), p.b('lb_kanan', { DERAJAT: 90 })] }), p.b('lb_pena_naik'), p.b('lb_gerak', { LANGKAH: 60 }), p.b('lb_pena_turun')] })])), ket: 'Tiga persegi berjajar.' },
      { kuis: { tanya: 'ulangi 3 kali { ulangi 4 kali { gerak } } — berapa kali “gerak” dijalankan?', pilihan: ['7', '12', '34'], benar: 1, jelas: '3 × 4 = 12 kali.' } }
    ],
    tugas: 'Gambar <b>bunga</b> dari <b>6 persegi</b> bersisi <b>60</b>: setelah menggambar satu persegi, Bito berputar <b>60°</b> lalu menggambar persegi berikutnya.',
    target: ['6 persegi yang berputar membentuk bunga', 'Pakai perulangan bersarang', '⭐ Hemat: maksimal 7 blok'],
    uji: [{ harap: { gambar: t => { for (let i = 0; i < 6; i++) { kotak(t, 60); t.kanan(60); } } } }],
    bersarang: true, wajib: ['lb_pena_turun'], maksBlok: 7,
    petunjuk: ['Perulangan luar: ulangi 6 kali.', 'Di dalamnya: perulangan persegi (ulangi 4 kali: gerak 60, putar ↻ 90), lalu putar ↻ 60.']
  },
  {
    id: 'a2', jenis: 'pelajaran', judul: 'Blok Buatan Sendiri', ringkas: 'Fungsi dengan masukan', tingkat: 'akhir',
    dunia: { robot: { x: -60, y: 0, arah: 90 } },
    materi: [
      { h: 'Membuat perintah baru' },
      { p: 'Kalau ada susunan blok yang sering dipakai, jadikan <b>blok buatan sendiri</b> (di bahasa pemrograman disebut <b>fungsi</b> atau <b>prosedur</b>). Programnya jadi lebih rapi dan mudah dibaca.' },
      { daftar: ['Buka kategori <b>Blok Saya</b> → <b>Buat Blok Baru</b>.', 'Beri nama (misalnya <i>persegi</i>) dan nama masukan (misalnya <i>ukuran</i>).', 'Susun blok di bawah “definisikan persegi”. Pakai blok bundar <b>ukuran</b> sebagai angka.', 'Blok baru <b>persegi (…)</b> muncul di Blok Saya. Pakai berkali-kali dengan angka berbeda!'] },
      { contoh: P(p => p.prog(p.def('persegi', ['ukuran'], [p.b('lb_ulangi', { KALI: 4 }, { DO: [p.b('lb_gerak', { LANGKAH: p.v('ukuran') }), p.b('lb_kanan', { DERAJAT: 90 })] })]), [p.b('lb_bendera'), p.b('lb_pena_turun'), p.call('persegi', ['ukuran'], [50])])), ket: 'Blok “persegi” dengan masukan ukuran.' }
    ],
    tugas: 'Buat blok <b>persegi</b> dengan masukan <b>ukuran</b>. Gunakan untuk menggambar 3 persegi dari titik yang sama: ukuran <b>40</b>, <b>80</b>, dan <b>120</b>.',
    target: ['Tiga persegi 40, 80, 120 dari titik yang sama', 'Pakai blok buatan sendiri dengan masukan'],
    uji: [{ harap: { gambar: t => { kotak(t, 40); kotak(t, 80); kotak(t, 120); } } }],
    blokSaya: { masukan: 1 }, maksBlok: 10,
    petunjuk: ['Blok Saya → Buat Blok Baru → nama: persegi, masukan: ukuran.', 'Di bawah “definisikan persegi”: ulangi 4 kali (gerak (ukuran), putar ↻ 90).', 'Program utama: ketika 🏁 diklik → pena turun → persegi 40 → persegi 80 → persegi 120.']
  },
  {
    id: 'a3', jenis: 'pelajaran', judul: 'Daftar (List)', ringkas: 'Menyimpan banyak nilai', tingkat: 'akhir',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Satu nama, banyak isi' },
      { p: 'Variabel hanya menyimpan satu nilai. <b>Daftar</b> menyimpan banyak nilai berurutan, misalnya daftar belanja atau daftar nilai. Setiap isi punya nomor urut mulai dari 1.' },
      { daftar: ['<b>tambahkan … ke daftar</b>: menaruh isi baru di paling bawah.', '<b>item ke 2 dari daftar</b>: membaca isi nomor 2.', '<b>panjang daftar</b>: banyaknya isi.', '<b>hapus semua isi daftar</b>: mengosongkan daftar — lakukan di awal program!'] },
      { contoh: P(p => { p.variabel('buah', 'daftar'); return p.prog([p.b('lb_bendera'), p.b('lb_daftar_kosong', { DAFTAR: 'buah' }), p.b('lb_daftar_tambah', { ITEM: 'mangga', DAFTAR: 'buah' }), p.b('lb_daftar_tambah', { ITEM: 'jeruk', DAFTAR: 'buah' }), p.b('lb_katakan', { TEKS: p.b('lb_daftar_item', { N: 2, DAFTAR: 'buah' }) })]); }), ket: 'Bito mengatakan “jeruk”.' },
      { tips: 'Seperti variabel, isi daftar tidak hilang saat program dijalankan ulang. Kosongkan dulu dengan “hapus semua isi”.' }
    ],
    tugas: 'Buat daftar <b>belanja</b>. Bito bertanya <b>“Mau beli apa?”</b> sebanyak 3 kali dan menyimpan setiap jawaban ke daftar. Lalu Bito mengatakan ketiga barang itu satu per satu sesuai urutan.',
    target: ['Bertanya 3 kali', 'Mengatakan barang ke-1, ke-2, ke-3 berurutan'],
    uji: [['apel', 'roti', 'susu'], ['teh', 'gula', 'kopi'], ['buku', 'pensil', 'penghapus']].map(a => ({ masukan: a, harap: { katakan: a } })),
    wajib: ['lb_daftar_tambah', 'lb_daftar_item'], maksBlok: 14,
    petunjuk: ['Daftar → Buat Daftar → “belanja”. Mulai dengan “hapus semua isi belanja”.', 'ulangi 3 kali: tanya “Mau beli apa?” → tambahkan (jawaban) ke belanja.', 'Lalu pakai variabel nomor: atur nomor ke 1, ulangi 3 kali: katakan (item ke (nomor) dari belanja) selama 1 detik, ubah nomor sebesar 1.']
  },
  {
    id: 'a4', jenis: 'pelajaran', judul: 'Algoritma: Rata-rata', ringkas: 'Menjumlah dalam perulangan', tingkat: 'akhir',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Pola penjumlah' },
      { p: 'Untuk menjumlahkan banyak angka, siapkan variabel <b>total</b> yang mulai dari 0. Setiap angka baru ditambahkan ke total di dalam perulangan. Pola ini dipakai di mana-mana: menghitung skor, belanja, nilai rapor.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_var_atur', { VAR: 'total', NILAI: '0' }), p.b('lb_ulangi', { KALI: 3 }, { DO: [p.b('lb_tanya', { TEKS: 'Harga barang?' }), p.b('lb_var_ubah', { VAR: 'total', NILAI: p.b('lb_jawaban') })] }), p.b('lb_katakan', { TEKS: p.v('total') })])), ket: 'Menjumlahkan 3 harga.' },
      { p: '<b>Rata-rata</b> = total ÷ banyak data.' }
    ],
    tugas: 'Bito meminta <b>5 nilai</b> (bertanya “Masukkan nilai” 5 kali), lalu mengatakan <b>rata-ratanya</b>.',
    target: ['2, 4, 6, 8, 10 → 6'],
    uji: [[2, 4, 6, 8, 10], [1, 2, 3, 4, 5], [10, 0, 5, 5, 5], [7, 8, 9, 8, 9]].map(a => ({ masukan: a.map(String), harap: { akhir: String(a.reduce((x, y) => x + y, 0) / 5) } })),
    wajib: ['lb_bagi'], maksBlok: 9,
    petunjuk: ['atur total ke 0, lalu ulangi 5 kali: tanya → ubah total sebesar (jawaban).', 'Setelah perulangan: katakan (total ÷ 5).']
  },
  {
    id: 'a5', jenis: 'pelajaran', judul: 'Algoritma: Mencari Terbesar', ringkas: 'Membandingkan satu per satu', tingkat: 'akhir',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Juara sementara' },
      { p: 'Bayangkan lomba lari dengan satu per satu peserta. Kita ingat <b>juara sementara</b>. Setiap peserta baru dibandingkan: kalau lebih hebat, dia jadi juara sementara yang baru. Setelah semua peserta, juara sementara adalah juara sebenarnya.' },
      { p: 'Juara sementara pertama sebaiknya <b>angka pertama</b>, bukan 0. Kenapa? Bagaimana kalau semua angkanya negatif?' },
      { kuis: { tanya: 'Angka: −5, −2, −9. Jika “terbesar” dimulai dari 0, hasilnya…', pilihan: ['−2 (benar)', '0 (salah, karena 0 tidak ada di data)'], benar: 1, jelas: 'Tidak ada angka yang lebih besar dari 0, jadi “terbesar” tetap 0. Itu bug! Mulailah dari angka pertama.' } }
    ],
    tugas: 'Bito bertanya <b>“Ada berapa angka?”</b>, lalu meminta angka-angka itu satu per satu. Terakhir Bito mengatakan <b>angka terbesar</b>.',
    target: ['Benar juga untuk angka negatif', 'Benar untuk hanya 1 angka'],
    uji: [[3, 9, 2, 7], [-5, -2, -9], [42], [5, 5, 1, 5, 0]].map(a => ({ masukan: [String(a.length)].concat(a.map(String)), harap: { akhir: String(Math.max.apply(null, a)) } })),
    maksBlok: 19,
    petunjuk: ['Simpan banyak angka: tanya → atur jumlah ke (jawaban).', 'Tanya angka pertama → atur terbesar ke (jawaban).', 'ulangi (jumlah − 1) kali: tanya → jika (jawaban &gt; terbesar) maka atur terbesar ke (jawaban). Terakhir katakan terbesar.']
  },
  {
    id: 'a6', jenis: 'pelajaran', judul: 'Teks: Membalik Kata', ringkas: 'Huruf ke, panjang, gabungkan', tingkat: 'akhir',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Teks adalah deretan huruf' },
      { p: '<b>panjang (apel)</b> = 4. <b>huruf ke 1 dari (apel)</b> = a. <b>gabungkan (ap) (el)</b> = apel. Dengan tiga blok ini kita bisa mengolah kata.' },
      { contoh: P(p => p.prog([p.b('lb_bendera'), p.b('lb_tanya', { TEKS: 'Ketik kata' }), p.b('lb_katakan', { TEKS: p.b('lb_huruf', { N: p.b('lb_panjang', { TEKS: p.b('lb_jawaban') }), TEKS: p.b('lb_jawaban') }) })])), ket: 'Mengatakan huruf terakhir dari kata.' },
      { p: 'Untuk membalik kata, ambil huruf dari belakang ke depan, lalu sambungkan satu per satu ke variabel <b>hasil</b> yang mula-mula kosong.' }
    ],
    tugas: 'Bito bertanya <b>“Ketik sebuah kata”</b>, lalu mengatakan kata itu <b>dibalik</b>. Contoh: kasur → rusak.',
    target: ['buku → ukub, kasur → rusak'],
    uji: ['buku', 'kasur', 'a', 'lab blok'].map(w => ({ masukan: [w], harap: { akhir: w.split('').reverse().join('') } })),
    wajib: ['lb_huruf', 'lb_panjang'], maksBlok: 18,
    petunjuk: ['atur hasil ke (kosongkan isinya), atur nomor ke (panjang (jawaban)).', 'ulangi (panjang (jawaban)) kali: atur hasil ke (gabungkan (hasil) (huruf ke (nomor) dari (jawaban))), ubah nomor sebesar −1.', 'Terakhir katakan hasil.']
  },
  {
    id: 'au1', jenis: 'uji', judul: 'Misi Uji: Ting Tung', tingkat: 'akhir',
    dunia: { robot: { x: 0, y: -20 } },
    tugas: 'Bito menghitung dari <b>1 sampai 15</b>. Kelipatan 3 diganti <b>Ting</b>, kelipatan 5 diganti <b>Tung</b>, kelipatan 3 dan 5 diganti <b>TingTung</b>. Contoh: 1, 2, Ting, 4, Tung, Ting, …',
    target: ['15 kata/angka dengan urutan yang benar'],
    uji: [{ harap: { katakan: tingtung() } }], wajib: ['lb_sisa'], maksBlok: 21
  },
  {
    id: 'au2', jenis: 'uji', judul: 'Misi Uji: Pabrik Poligon', tingkat: 'akhir',
    dunia: { robot: { x: -50, y: 0, arah: 90 } },
    tugas: 'Buat blok <b>poligon</b> dengan 2 masukan: <b>sisi</b> dan <b>panjang</b>. Gunakan untuk menggambar dari titik yang sama: segitiga panjang 100, persegi panjang 80, dan segi lima panjang 60.',
    target: ['Segitiga, persegi, segi lima dari titik yang sama', 'Blok buatan sendiri dengan 2 masukan'],
    uji: [{ harap: { gambar: t => { poli(t, 3, 100); poli(t, 4, 80); poli(t, 5, 60); } } }],
    blokSaya: { masukan: 2 }, maksBlok: 13
  },
  {
    id: 'au3', jenis: 'uji', judul: 'Misi Uji: Palindrom', tingkat: 'akhir',
    dunia: { robot: { x: 0, y: -20 } },
    tugas: 'Palindrom adalah kata yang sama jika dibaca dari depan atau belakang (contoh: <i>katak</i>). Bito bertanya sebuah kata, lalu mengatakan <b>Palindrom</b> atau <b>Bukan palindrom</b>.',
    target: ['malam → Palindrom, siang → Bukan palindrom'],
    uji: ['malam', 'siang', 'a', 'kodok', 'buku', 'ab'].map(w => ({ masukan: [w], harap: { akhir: w === w.split('').reverse().join('') ? 'Palindrom' : 'Bukan palindrom' } })),
    maksBlok: 22
  }
  ]
},

/* =====================================================================
   PAKET DETEKTIF BUG (DEBUGGING)
   ===================================================================== */
{
  id: 'debug', nama: 'Detektif Bug', warna: 'hijau', ikon: '🔍', syarat: 'dasar',
  deskripsi: 'Belajar menemukan dan memperbaiki kesalahan program (debugging) dengan alat-alat detektif.',
  item: [
  {
    id: 'b1', jenis: 'pelajaran', judul: 'Apa Itu Bug?', ringkas: '5 langkah detektif', tingkat: 'pena', debug: true,
    dunia: { robot: { x: -50, y: -50, arah: 90 } },
    materi: [
      { h: 'Bug dan debugging' },
      { p: '<b>Bug</b> adalah kesalahan dalam program yang membuat hasilnya tidak sesuai harapan. <b>Debugging</b> adalah kegiatan mencari dan memperbaiki bug. Semua programmer, bahkan yang paling hebat, membuat bug setiap hari — yang penting tahu cara menemukannya.' },
      { p: 'Ada kisah terkenal: pada tahun 1947, para ilmuwan menemukan seekor ngengat (serangga) tersangkut di dalam komputer Harvard Mark II dan menempelkannya di buku catatan sebagai “bug” pertama yang benar-benar ditemukan.' },
      { h: '5 langkah detektif' },
      { daftar: ['<b>Jalankan dan amati.</b> Apa yang sebenarnya terjadi?', '<b>Bandingkan.</b> Apa yang seharusnya terjadi? Di mana bedanya?', '<b>Lacak.</b> Jalankan <b>Langkah demi langkah</b> untuk melihat blok mana yang sedang bekerja.', '<b>Perbaiki satu hal saja</b>, lalu…', '<b>Uji lagi.</b> Belum beres? Ulangi dari langkah 1.'] },
      { h: 'Alat detektif di Lab Blok' },
      { daftar: ['<b>Kecepatan → Lambat</b>: setiap blok disorot kuning saat dijalankan.', '<b>Kecepatan → Langkah demi langkah</b>: program berhenti di setiap blok; tekan <b>Langkah ▸</b> untuk lanjut.', '<b>Kotak x / y / arah</b> di bawah panggung menunjukkan posisi Bito.', '<b>Pengamat variabel</b> di pojok panggung menunjukkan isi variabel.'] },
      { h: 'Jenis bug yang sering muncul' },
      { daftar: ['<b>Urutan salah</b> — blok benar tapi letaknya tertukar.', '<b>Nilai salah</b> — angka di dalam blok keliru.', '<b>Perulangan salah</b> — jumlah ulangan keliru atau blok salah masuk/keluar perulangan.', '<b>Syarat salah</b> — tanda &gt;, &lt;, = keliru, terutama di angka batas.', '<b>Lupa nilai awal</b> — variabel tidak diatur di awal.', '<b>Tidak tersambung</b> — blok lepas dari pemicunya.'] },
      { kuis: { tanya: 'Program seharusnya menggambar dua garis, tapi hanya satu garis yang muncul. Garis pertama hilang. Kemungkinan bugnya…', pilihan: ['Pena turun diletakkan terlambat (urutan salah)', 'Warna pena kurang terang', 'Bito terlalu cepat'], benar: 0, jelas: 'Gerakan sebelum “pena turun” tidak meninggalkan garis. Ini bug urutan.' } }
    ],
    tugas: 'Program ini seharusnya menggambar huruf <b>L</b> (garis 100 ke kanan lalu garis 100 ke atas), tetapi garis pertamanya hilang. Pakai <b>Langkah demi langkah</b> untuk melacak, lalu perbaiki.',
    target: ['Huruf L lengkap: dua garis 100 langkah'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_gerak', { LANGKAH: 100 }), p.b('lb_pena_turun'), p.b('lb_kiri', { DERAJAT: 90 }), p.b('lb_gerak', { LANGKAH: 100 })])),
    uji: [{ harap: { gambar: t => { t.maju(100); t.kiri(90); t.maju(100); } } }], maksBlok: 5,
    petunjuk: ['Jalankan dengan kecepatan “Langkah demi langkah”. Perhatikan: saat “gerak 100” pertama, apakah ada garis?', 'Pena belum turun saat Bito bergerak pertama kali.', 'Pindahkan “pena turun” ke atas, tepat di bawah blok bendera.']
  },
  {
    id: 'b2', jenis: 'pelajaran', judul: 'Bug Nilai yang Salah', ringkas: 'Angka keliru di dalam blok', tingkat: 'ulangi', debug: true,
    dunia: { robot: { x: -60, y: 50, arah: 90 } },
    materi: [
      { h: 'Satu angka, hasil berantakan' },
      { p: 'Kadang semua blok sudah benar dan urutannya tepat, tetapi <b>satu angka</b> di dalam blok keliru. Bug seperti ini sering terjadi karena salah hitung atau salah ketik.' },
      { p: 'Cara melacak: tuliskan apa yang <b>seharusnya</b> terjadi, lalu bandingkan dengan yang terjadi. Misalnya: “Setelah sisi pertama, Bito seharusnya menghadap ke kiri-atas, tapi ternyata hampir lurus.” Berarti putarannya kurang besar.' },
      { tips: 'Ingat rumus: putaran bangun datar beraturan = 360 ÷ banyak sisi.' }
    ],
    tugas: 'Program ini seharusnya menggambar <b>segitiga sama sisi</b> bersisi 120, tetapi bentuknya tidak tertutup. Temukan angka yang salah.',
    target: ['Segitiga, tiap sisi 120 langkah'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_pena_turun'), p.b('lb_ulangi', { KALI: 3 }, { DO: [p.b('lb_gerak', { LANGKAH: 120 }), p.b('lb_kanan', { DERAJAT: 60 })] })])),
    uji: [{ harap: { poligon: { sisi: 3, panjang: 120 } } }], maksBlok: 5,
    petunjuk: ['Jumlah ulangan (3) dan panjang sisi (120) sudah benar.', 'Putaran segitiga = 360 ÷ 3. Berapa hasilnya?']
  },
  {
    id: 'b3', jenis: 'pelajaran', judul: 'Bug di Dalam atau di Luar Perulangan', ringkas: 'Blok salah tempat', tingkat: 'ulangi', debug: true,
    dunia: { robot: { x: -180, y: 0, arah: 90 }, bintang: [[-120, 0], [-60, 0], [0, 0], [60, 0], [120, 0]] },
    materi: [
      { h: 'Masuk mulut atau tidak?' },
      { p: 'Blok di <b>dalam</b> mulut perulangan diulang setiap putaran. Blok di <b>luar</b> (sebelum atau sesudahnya) hanya dijalankan sekali. Bug sering terjadi karena satu blok terselip ke dalam perulangan padahal seharusnya di luar, atau sebaliknya.' },
      { tips: 'Pakai kecepatan <b>Lambat</b> dan perhatikan sorotan kuning: blok mana saja yang diulang?' }
    ],
    tugas: 'Bito seharusnya berjalan lurus mengumpulkan <b>5 bintang</b>, tetapi malah berputar-putar. Perbaiki programnya.',
    target: ['Kumpulkan semua bintang'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_ulangi', { KALI: 5 }, { DO: [p.b('lb_gerak', { LANGKAH: 60 }), p.b('lb_kanan', { DERAJAT: 90 })] })])),
    uji: [{ harap: { semuaBintang: true } }], maksBlok: 3,
    petunjuk: ['Bintang tersusun lurus, jadi Bito tidak perlu berbelok sama sekali.', 'Keluarkan blok “putar ↻ 90 derajat” dari perulangan dan buang.']
  },
  {
    id: 'b4', jenis: 'pelajaran', judul: 'Bug Pemicu & Blok Lepas', ringkas: 'Program tidak berjalan', tingkat: 'dasar', debug: true,
    dunia: { robot: { x: -150, y: 0, arah: 90 }, grid: true },
    materi: [
      { h: '“Kok tidak terjadi apa-apa?”' },
      { p: 'Kalau program diam saja, periksa dua hal ini dulu:' },
      { daftar: ['<b>Pemicunya benar?</b> Blok “ketika tombol spasi ditekan” tidak akan berjalan saat 🏁 diklik.', '<b>Semua blok tersambung?</b> Blok yang terpisah dari pemicunya tidak pernah dijalankan. Lab Blok memberi peringatan jika ada blok lepas.'] },
      { tips: 'Seret blok paling atas sebuah tumpukan, maka seluruh tumpukan di bawahnya ikut. Blok yang tidak ikut berarti tidak tersambung.' }
    ],
    tugas: 'Ketika 🏁 diklik, Bito seharusnya mengatakan <b>Siap!</b> selama 1 detik, lalu <b>meluncur ke x: 150, y: 0</b>. Programnya tidak bekerja. Perbaiki!',
    target: ['Bito mengatakan “Siap!”', 'Bito sampai di x: 150, y: 0'],
    awal: P(p => p.prog([p.b('lb_tombol', { KUNCI: 'spasi' }), p.b('lb_katakan_detik', { TEKS: 'Siap!', DETIK: 1 })], [p.b('lb_luncur', { DETIK: 1, X: 150, Y: 0 })])),
    uji: [{ harap: { katakan: ['Siap!'], posisi: { x: 150, y: 0, tol: 2 } } }], maksBlok: 3,
    petunjuk: ['Pemicunya salah: ganti blok “ketika tombol spasi ditekan” dengan “ketika 🏁 diklik”.', 'Blok “meluncur” terpisah. Tempelkan di bawah blok “katakan”.']
  },
  {
    id: 'b5', jenis: 'pelajaran', judul: 'Bug Kasus Batas', ringkas: 'Uji angka di perbatasan', tingkat: 'menengah', debug: true, syarat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Bug yang bersembunyi di perbatasan' },
      { p: 'Program yang benar untuk angka 80 dan 60 belum tentu benar untuk angka <b>tepat di batas</b>, misalnya 75. Perbedaan <b>&gt;</b> (lebih dari) dan <b>≥</b> (lebih dari atau sama dengan) sering menjadi sumber bug.' },
      { p: 'Detektif yang baik menguji dengan beberapa jenis angka: angka jauh di atas batas, <b>tepat di batas</b>, satu di bawah batas, dan angka ekstrem (0, 100).' },
      { kuis: { tanya: 'Syarat (75 > 75) bernilai…', pilihan: ['benar', 'salah'], benar: 1, jelas: '75 tidak lebih besar dari 75 (sama besar), jadi salah. Untuk “75 ke atas” gunakan ≥.' } }
    ],
    tugas: 'Nilai <b>75 ke atas</b> seharusnya <b>Lulus</b>, tetapi siswa dengan nilai tepat 75 malah dinyatakan Remedial. Uji programnya dengan angka 75, temukan bugnya, lalu perbaiki.',
    target: ['75 → Lulus, 74 → Remedial'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_tanya', { TEKS: 'Berapa nilaimu?' }), p.b('lb_jika_lain', { SYARAT: p.b('lb_banding', { A: p.b('lb_jawaban'), OP: 'gt', B: '75' }) }, { DO: [p.b('lb_katakan', { TEKS: 'Lulus' })], ELSE: [p.b('lb_katakan', { TEKS: 'Remedial' })] })])),
    uji: [80, 75, 60, 100, 74].map(n => ({ masukan: [String(n)], harap: { akhir: n >= 75 ? 'Lulus' : 'Remedial' } })), maksBlok: 7,
    petunjuk: ['Jalankan dan ketik 75. Apa yang dikatakan Bito?', 'Klik tanda “&gt;” pada blok perbandingan dan ganti dengan “≥”.']
  },
  {
    id: 'b6', jenis: 'pelajaran', judul: 'Bug Lupa Nilai Awal', ringkas: 'Jalankan dua kali!', tingkat: 'menengah', debug: true, syarat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Benar sekali, salah kemudian' },
      { p: 'Variabel menyimpan nilainya walaupun program sudah selesai. Kalau program tidak mengatur nilai awal, menjalankannya kedua kali akan melanjutkan dari nilai lama. Hasilnya: benar di percobaan pertama, salah di percobaan berikutnya.' },
      { p: 'Trik detektif: <b>jalankan program dua kali</b> dan lihat pengamat variabel di pojok panggung. Apakah hasilnya sama?' }
    ],
    tugas: 'Program ini seharusnya selalu mengatakan <b>50</b>. Klik 🏁 dua kali — hasil kedua salah! Perbaiki supaya selalu benar.',
    target: ['Selalu mengatakan 50, berapa kali pun dijalankan'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_ulangi', { KALI: 5 }, { DO: [p.b('lb_var_ubah', { VAR: 'skor', NILAI: 10 })] }), p.b('lb_katakan', { TEKS: p.v('skor') })])),
    uji: [{ harap: { akhir: '50' } }, { harap: { akhir: '50' } }], maksBlok: 6,
    petunjuk: ['Apa isi skor sebelum perulangan dimulai?', 'Tambahkan “atur skor ke 0” tepat di bawah blok bendera.']
  },
  {
    id: 'b7', jenis: 'pelajaran', judul: 'Bug Perulangan Tanpa Akhir', ringkas: 'Program tidak mau berhenti', tingkat: 'menengah', debug: true, syarat: 'menengah',
    dunia: { robot: { x: -150, y: 0, arah: 90 }, finis: [150, 0] },
    materi: [
      { h: 'Terjebak selamanya' },
      { p: 'Blok <b>ulangi sampai</b> berhenti hanya jika syaratnya menjadi benar. Kalau syaratnya <b>tidak pernah</b> benar, program terjebak dalam <b>perulangan tanpa akhir</b>.' },
      { daftar: ['Tekan <b>⏹</b> untuk menghentikan program yang macet.', 'Lihat kotak <b>x</b> di bawah panggung: apakah nilainya bergerak mendekati syarat atau menjauh?', 'Periksa blok di dalam perulangan: apakah ia membuat syarat suatu saat menjadi benar?'] }
    ],
    tugas: 'Bito seharusnya berjalan ke kanan sampai <b>x lebih dari 140</b> (bendera finis), lalu mengatakan <b>Sampai finis!</b> Programnya tidak pernah berhenti. Perbaiki.',
    target: ['Bito sampai di bendera finis', 'Program berhenti dan mengatakan “Sampai finis!”'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_ulangi_sampai', { SYARAT: p.b('lb_banding', { A: p.b('lb_x'), OP: 'gt', B: '140' }) }, { DO: [p.b('lb_gerak', { LANGKAH: -5 })] }), p.b('lb_katakan', { TEKS: 'Sampai finis!' })])),
    uji: [{ durasi: 20, harap: { finis: true, akhir: 'Sampai finis!' } }], maksBlok: 6,
    petunjuk: ['Jalankan dan perhatikan nilai x. Bertambah atau berkurang?', '“gerak −5 langkah” membuat Bito mundur ke kiri, menjauhi x = 140.', 'Ganti menjadi “gerak 5 langkah”.']
  },
  {
    id: 'b8', jenis: 'pelajaran', judul: 'Melacak dengan Katakan', ringkas: 'Intip isi variabel', tingkat: 'menengah', debug: true, syarat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    materi: [
      { h: 'Membuat program bercerita' },
      { p: 'Saat bug sulit ditemukan, buat program <b>melaporkan</b> apa yang terjadi. Selipkan blok <b>katakan</b> sementara di dalam perulangan untuk menampilkan isi variabel setiap putaran. Programmer menyebutnya <i>print debugging</i>.' },
      { contoh: P(p => p.prog([p.b('lb_katakan_detik', { TEKS: p.b('lb_gabung', { A: 'i = ', B: p.v('i') }), DETIK: 1 })])), ket: 'Selipkan ini di dalam perulangan untuk melihat nilai i.' },
      { tips: 'Setelah bug ditemukan dan diperbaiki, blok pelacak boleh dihapus lagi.' }
    ],
    tugas: 'Program ini seharusnya menjumlahkan <b>1 + 2 + 3 + 4 + 5 = 15</b>, tetapi hasilnya 5. Selipkan blok katakan untuk melacak nilai <b>i</b> dan <b>total</b>, lalu perbaiki.',
    target: ['Bito mengatakan 15 di akhir'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_var_atur', { VAR: 'i', NILAI: '1' }), p.b('lb_var_atur', { VAR: 'total', NILAI: '0' }), p.b('lb_ulangi', { KALI: 5 }, { DO: [p.b('lb_var_ubah', { VAR: 'total', NILAI: p.v('i') })] }), p.b('lb_katakan', { TEKS: p.v('total') })])),
    uji: [{ harap: { akhir: '15' } }], maksBlok: 12,
    petunjuk: ['Lacak: selipkan “katakan (gabungkan i = (i)) selama 1 detik” di dalam perulangan. Apakah i pernah berubah?', 'i selalu 1! Seharusnya i bertambah setiap putaran.', 'Tambahkan “ubah i sebesar 1” di dalam perulangan, setelah “ubah total sebesar (i)”.']
  },
  {
    id: 'bu1', jenis: 'uji', judul: 'Misi Uji Detektif: Segi Lima', tingkat: 'ulangi', debug: true,
    dunia: { robot: { x: -40, y: 0, arah: 90 } },
    tugas: 'Program ini seharusnya menggambar <b>segi lima beraturan</b> bersisi <b>80</b>. Ada lebih dari satu bug! Temukan dan perbaiki semuanya.',
    target: ['Segi lima, tiap sisi 80 langkah'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_ulangi', { KALI: 4 }, { DO: [p.b('lb_gerak', { LANGKAH: 80 }), p.b('lb_kanan', { DERAJAT: 60 })] })])),
    uji: [{ harap: { poligon: { sisi: 5, panjang: 80 } } }], maksBlok: 5
  },
  {
    id: 'bu2', jenis: 'uji', judul: 'Misi Uji Detektif: Genap Ganjil Rusak', tingkat: 'menengah', debug: true, syarat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    tugas: 'Program ini seharusnya mengatakan <b>genap</b> untuk bilangan genap dan <b>ganjil</b> untuk bilangan ganjil. Hasilnya sering salah. Perbaiki semua bugnya.',
    target: ['8 → genap, 3 → ganjil, 9 → ganjil, 0 → genap'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_tanya', { TEKS: 'Masukkan angka' }), p.b('lb_jika_lain', { SYARAT: p.b('lb_banding', { A: p.b('lb_sisa', { A: p.b('lb_jawaban'), B: 3 }), OP: 'eq', B: '0' }) }, { DO: [p.b('lb_katakan', { TEKS: 'ganjil' })], ELSE: [p.b('lb_katakan', { TEKS: 'genap' })] })])),
    uji: [8, 3, 9, 0, 14, 7].map(n => ({ masukan: [String(n)], harap: { akhir: n % 2 ? 'ganjil' : 'genap' } })), maksBlok: 9
  },
  {
    id: 'bu3', jenis: 'uji', judul: 'Misi Uji Detektif: Hitung Mundur Macet', tingkat: 'menengah', debug: true, syarat: 'menengah',
    dunia: { robot: { x: 0, y: -20 } },
    tugas: 'Program ini seharusnya menghitung mundur dari angka yang diketik sampai 1, lalu mengatakan <b>Selesai!</b> (contoh 3: 3, 2, 1, Selesai!). Programnya macet. Perbaiki!',
    target: ['Berhenti dengan benar', 'Urutan hitungan tepat sampai 1'],
    awal: P(p => p.prog([p.b('lb_bendera'), p.b('lb_tanya', { TEKS: 'Mulai dari berapa?' }), p.b('lb_var_atur', { VAR: 'n', NILAI: p.b('lb_jawaban') }), p.b('lb_ulangi_sampai', { SYARAT: p.b('lb_banding', { A: p.v('n'), OP: 'lt', B: '0' }) }, { DO: [p.b('lb_katakan_detik', { TEKS: p.v('n'), DETIK: 0.5 }), p.b('lb_var_ubah', { VAR: 'n', NILAI: 1 })] }), p.b('lb_katakan', { TEKS: 'Selesai!' })])),
    uji: [3, 5, 1].map(n => ({ masukan: [String(n)], durasi: 30, harap: { katakan: urut(n, 1).concat(['Selesai!']) } })), maksBlok: 11
  }
  ]
}
];

/* dunia proyek bebas */
const DUNIA_BEBAS = {
  kosong: { nama: 'Panggung kosong', robot: { x: 0, y: 0 } },
  grid: { nama: 'Kertas berpetak (koordinat)', robot: { x: 0, y: 0 }, grid: true },
  bintang: { nama: 'Taman bintang', robot: { x: -200, y: -140 }, bintang: [[-120, 100], [-40, -60], [40, 120], [120, -100], [180, 40], [0, 20], [-180, 20]] },
  labirin: { nama: 'Labirin mini', robot: { x: -200, y: -140 }, finis: [200, 140], tembok: [[-120, -60, 20, 240], [0, 60, 20, 240], [120, -60, 20, 240]], bintang: [[-60, 140], [60, -140]] }
};

window.LB = window.LB || {};
LB.KURIKULUM = KURIKULUM;
LB.DUNIA_BEBAS = DUNIA_BEBAS;
LB.semuaItem = function () { const a = []; KURIKULUM.forEach(pk => pk.item.forEach(it => { it.paket = pk.id; a.push(it); })); return a; };
})();
