# Kelas Juara — Panduan Guru

Aplikasi belajar harian untuk siswa SD kelas 1–6, terinspirasi cara kerja KooBits: **misi harian**, **materi dan latihan per kelas**, **PR dari guru**, dan **hadiah** berupa koin, XP, runtun, lencana, serta toko avatar (Komo si komodo, Lumi si lumba-lumba, dan 30 monster lucu).

Alamat: `https://nikokusuma.github.io/thb/kelas-juara/`

## Soal diambil dari Bank Soal

Kelas Juara tidak punya bank soal sendiri. Semua soal dibaca langsung dari aplikasi **Bank Soal SD** (Supabase proyek thb-app, skema `bank`).

- Soal pilihan ganda, benar/salah (juga sesuai/tidak sesuai dan fakta/tidak fakta), dan isian dinilai otomatis. Soal benar/salah dihitung benar bila semua pernyataannya tepat. Soal uraian hanya dipakai di PR dan dinilai guru.
- Soal baru atau soal yang diperbaiki di Bank Soal langsung berlaku di Kelas Juara.
- Topik (materi) mengikuti kolom *materi* di Bank Soal: 17 mapel × 6 kelas, lebih dari 520 topik (termasuk Pendidikan Agama Islam, Kristen, Katolik, Hindu, Buddha, dan Khonghucu).
- Notasi Bank Soal ikut tampil: pecahan `{3/4}`, pangkat `x^2`, akar `√{16}`, hanzi dengan pinyin `[汉字|hàn zì]`, dan aksara Jawa (font Hanacaraka, cadangan Noto Sans Javanese).

## Untuk siswa

| Fitur | Penjelasan |
|---|---|
| 🎯 Misi Harian | 10 soal campuran setiap hari dari kelasnya sendiri (jumlah dan jam buka bisa diatur). Soal disesuaikan: lebih banyak dari topik yang masih lemah, ditambah 2 soal yang pernah salah. Setiap soal boleh dicoba 2 kali; sesudah itu kunci dan tautan ke materi ditampilkan. |
| 🔥 Runtun | Bertambah setiap hari misi selesai. Sabtu–Minggu tidak memutus runtun (bisa diatur). *Pembeku runtun* (dibeli dengan koin) melindungi runtun bila lupa sehari. |
| 🎁 Bonus harian | Koin setiap hari masuk, makin banyak bila masuk berturut-turut (3–9 koin). |
| 📚 Belajar | Mapel → topik → **materi** (ringkasan, video YouTube, contoh soal) → **latihan** 10 soal. Siswa **hanya bisa membuka topik kelasnya sendiri** (dicek di server). |
| 🥇 Medali topik | Perunggu, perak, emas, berdasarkan ketepatan menjawab yang terus diperbarui. |
| 🔁 Ulangi soal salah | Kumpulan soal yang pernah salah dan belum dijawab benar. |
| 📝 PR | Daftar PR, mengerjakan dengan jawaban tersimpan otomatis di perangkat, mengumpulkan, melihat nilai dan pembahasan (sesuai pengaturan guru). |
| 🛍️ Toko Avatar | Pilih karakter: **Komo** si komodo dan **Lumi** si lumba-lumba (gratis), atau **30 monster lucu** bertema jajanan Indonesia; setiap monster datang dengan 1 aksesori bonus. Juga warna, topi, aksesori, dan latar yang cocok untuk semua karakter. Dibeli dengan koin, **tanpa uang sungguhan dan tanpa undian**. |
| 🏆 Peringkat | XP minggu ini, per rombel atau satu angkatan, memakai nama pendek. Diulang setiap Senin. Bisa dimatikan. |
| 📊 Rapor | Kegiatan 14 hari, ketepatan per mapel, penguasaan setiap topik, 20 lencana, riwayat PR dan koin. |
| 🔊 Dibacakan | Tombol 🔊 membacakan soal dan materi. Materi Bahasa Inggris, Mandarin, dan Jawa dibaca dengan suara bahasanya (penjelasan Indonesia tetap suara Indonesia); mapel lain berbahasa Indonesia. Untuk kelas 1–2 soal dibacakan otomatis (bisa dimatikan). |
| 🕊️ Agama | Mapel agama mengikuti data agama siswa: misi, topik, latihan, dan PR agama hanya muncul untuk siswa seagama. |
| ⏱️ Waktu belajar | Dihitung hanya saat siswa masuk dan aplikasi sedang dipakai. Tampil di beranda, rapor, dan panel guru. |
| ⏰ Istirahat | Pengingat istirahat setiap 30 menit waktu belajar. |

Hadiah: misi (benar pertama 10 XP + 5 koin, benar kedua 5 XP + 2 koin; selesai misi +20 koin +30 XP, sempurna +10 koin), latihan (4 XP + 1 koin per soal benar, sekali per soal per hari), ulangi soal salah (6 XP + 2 koin), PR (+20 XP +10 koin, nilai 100 +10 koin).

Level: naik dari level L ke L+1 butuh 100 × L XP (Pemula, Penjelajah, Pelajar Tekun, Cendekia Cilik, Juara Muda, Bintang Sekolah, Legenda).

## Untuk guru (tab **Guru** di halaman masuk)

**Pertama kali:** buka aplikasi → tab Guru → isi *Buat Akun Admin* beserta kode penyiapan. Akun pertama otomatis menjadi admin. Admin bisa menambah akun guru lain di **Pengaturan** (bisa dibatasi pada kelas tertentu); guru baru wajib mengganti kata sandi saat pertama masuk.

**Isi agama siswa** di menu Siswa (atau kolom *Agama* saat impor Excel). Siswa yang agamanya belum diisi tidak mendapat mapel agama; ringkasan guru menampilkan jumlahnya.

| Menu | Isi |
|---|---|
| 📊 Ringkasan | Siswa aktif, masuk hari ini, misi selesai per kelas, waktu belajar hari ini, ketepatan 7 hari, grafik kegiatan, PR aktif, uraian yang perlu dinilai, laporan soal, pendaftar baru, siswa tanpa data agama, akun terkunci. |
| 👥 Siswa | Tambah satu per satu atau **impor dari Excel** (salin kolom Nama, Kelas, Rombel lalu tempel; username dan PIN dibuat otomatis). **Cetak kartu masuk**, buat PIN baru massal, ubah kelas/rombel, setujui pendaftar, unduh CSV, dan **naik kelas** akhir tahun (kelas 6 menjadi lulus). Klik nama siswa untuk rapor lengkapnya (bisa dicetak untuk orang tua). |
| 📝 PR | Buat PR: pilih kelas, rombel, mapel, topik, lalu **acak otomatis** atau **pilih soal sendiri** (lihat kunci). Atur waktu mulai, tenggat, jumlah kesempatan, kapan kunci ditampilkan, dan acak urutan. Hasil PR: nilai per siswa, status terlambat, **analisis butir soal**, **menilai uraian** (0–100%), izinkan mengerjakan ulang, unduh CSV. |
| 🔍 Analisis | Penguasaan setiap topik per kelas/rombel (diurutkan dari yang terlemah), soal paling sulit, dan siswa yang perlu bantuan. Tombol **PR** langsung membuat PR dari topik lemah. |
| 📖 Materi | Tulis ringkasan materi per topik dengan pratinjau langsung (judul, tebal, sorot, daftar, kotak "ingat", tabel, pecahan, pangkat, hanzi+pinyin) dan video YouTube. **Semua 363 topik (12 mapel, kelas 1–6) sudah punya materi bawaan** yang bisa diubah. |
| 📢 Pengumuman | Untuk semua siswa, satu kelas, atau satu rombel. Tampil di beranda siswa selama 30 hari. |
| 🚩 Laporan Soal | Siswa bisa melaporkan soal yang kuncinya keliru. Perbaiki di Bank Soal, lalu tandai selesai. |
| ⚙️ Pengaturan | Nama sekolah, mapel yang dipakai, jumlah soal dan jam misi, akhir pekan, peringkat, toko, pendaftaran mandiri, panjang minimal PIN, dan akun guru (admin). |
| 🛡️ Keamanan | Akun siswa/guru yang terkunci (bisa dibuka), daftar perlindungan, perangkat aktif dan **keluarkan semua siswa** (admin), catatan aktivitas: masuk, gagal masuk, perubahan data penting. |

## Keamanan

- **Siswa:** username + PIN 4–6 angka. PIN mudah ditebak (1234, 1111, 1212, …) ditolak; siswa dengan PIN lama yang lemah diminta menggantinya.
- **Guru:** username + kata sandi minimal 8 karakter berisi huruf dan angka, tidak memuat username, bukan sandi umum. Sandi lemah lama, akun baru, dan sandi yang direset admin wajib diganti saat masuk.
- **Penguncian bertahap:** siswa salah PIN 5× → 5, 15, lalu 60 menit; guru salah sandi 5× → 15, 60, lalu 240 menit. Username yang tidak ada mendapat pesan yang sama. Percobaan dari satu alamat IP dibatasi.
- **Sesi:** token acak disimpan sebagai hash; siswa 12 jam, guru 8 jam; keluar otomatis bila tidak aktif (siswa 30 menit, guru 20 menit, ada peringatan 1 menit sebelumnya); paling banyak 3 perangkat; sesi hanya tersimpan di tab itu, jadi menutup browser berarti keluar. Ada tombol **Keluar dari semua perangkat**.
- **Tindakan penting minta kata sandi lagi:** hapus siswa, naik kelas, kelola akun guru, keluarkan semua siswa.
- **Wewenang:** guru bisa dibatasi pada kelas tertentu; hanya admin yang bisa mengubah pengaturan dan akun guru. Semua tindakan penting tercatat di menu Keamanan (180 hari).
- PIN dan sandi disimpan sebagai hash bcrypt. Semua tabel `kj_*` memakai RLS dan tidak bisa dibaca langsung dari web; semua lewat fungsi yang memeriksa sesi, kelas, dan agama siswa. Kunci jawaban tidak pernah dikirim ke siswa sebelum ia menjawab.
- Halaman memakai Content-Security-Policy (hanya skrip sendiri, hanya terhubung ke Supabase sekolah), tidak bisa disematkan di situs lain, dan tidak mengirim referrer.
- Tidak ada obrolan antar siswa, iklan, atau pembelian.

## Waktu belajar

Aplikasi siswa mengirim tanda aktif setiap 30 detik **hanya** bila siswa sedang masuk, tab terlihat, dan ada aktivitas (klik, ketik, gulir) dalam 3 menit terakhir atau video/suara sedang diputar. Server menambah paling banyak 50 detik per tanda, sehingga waktu saat aplikasi ditinggalkan atau tab disembunyikan tidak terhitung.

## Berkas

- `index.html` — tampilan dan gaya · `config.js` — alamat Supabase (kunci publishable)
- `js/inti.js` — sambungan database, teks soal (pecahan, hanzi, aksara Jawa), suara
- `js/avatar.js` — gambar avatar (Komo, Lumi, 30 monster), katalog toko, ikon lumba-lumba
- `assets/ikon.svg` — ikon aplikasi (lumba-lumba)
- `js/siswa.js` — aplikasi siswa · `js/guru.js` — panel guru · `js/mulai.js` — pemicu awal (tanpa skrip sebaris, demi CSP)
- `data/materi.json` — materi bawaan 17 mapel (513 topik) · `data/kata.json` — daftar kata untuk memilih suara per bahasa
- `assets/aksara-jawa.woff2` — font cadangan aksara Jawa (Noto Sans Javanese, OFL)
- `supabase.sql` — seluruh skrip database (sudah terpasang; aman dijalankan ulang)
