# Kelas Juara — Panduan Guru

Aplikasi belajar harian untuk siswa SD kelas 1–6, terinspirasi cara kerja KooBits: **misi harian**, **materi dan latihan per kelas**, **PR dari guru**, dan **hadiah** berupa koin, XP, runtun, lencana, serta toko avatar **Komo si komodo**.

Alamat: `https://nikokusuma.github.io/thb/kelas-juara/`

## Soal diambil dari Bank Soal

Kelas Juara tidak punya bank soal sendiri. Semua soal dibaca langsung dari aplikasi **Bank Soal SD** (Supabase proyek thb-app, skema `bank`).

- Soal pilihan ganda dan isian dinilai otomatis. Soal uraian hanya dipakai di PR dan dinilai guru.
- Soal baru atau soal yang diperbaiki di Bank Soal langsung berlaku di Kelas Juara.
- Topik (materi) mengikuti kolom *materi* di Bank Soal: 13 mapel × 6 kelas × 5 topik.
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
| 🛍️ Toko | Warna, topi (peci, blangkon, caping, toga, mahkota, dll.), aksesori, dan latar untuk Komo. Dibeli dengan koin, **tanpa uang sungguhan dan tanpa undian**. |
| 🏆 Peringkat | XP minggu ini, per rombel atau satu angkatan, memakai nama pendek. Diulang setiap Senin. Bisa dimatikan. |
| 📊 Rapor | Kegiatan 14 hari, ketepatan per mapel, penguasaan setiap topik, 20 lencana, riwayat PR dan koin. |
| 🔊 Dibacakan | Tombol 🔊 membacakan soal. Untuk kelas 1–2 soal dibacakan otomatis (bisa dimatikan). |
| ⏰ Istirahat | Pengingat istirahat setiap 30 menit pemakaian. |

Hadiah: misi (benar pertama 10 XP + 5 koin, benar kedua 5 XP + 2 koin; selesai misi +20 koin +30 XP, sempurna +10 koin), latihan (4 XP + 1 koin per soal benar, sekali per soal per hari), ulangi soal salah (6 XP + 2 koin), PR (+20 XP +10 koin, nilai 100 +10 koin).

Level: naik dari level L ke L+1 butuh 100 × L XP (Pemula, Penjelajah, Pelajar Tekun, Cendekia Cilik, Juara Muda, Bintang Sekolah, Legenda).

## Untuk guru (tab **Guru** di halaman masuk)

**Pertama kali:** buka aplikasi → tab Guru → isi *Buat Akun Admin*. Akun pertama otomatis menjadi admin. Admin bisa menambah akun guru lain di **Pengaturan**.

| Menu | Isi |
|---|---|
| 📊 Ringkasan | Siswa aktif, masuk hari ini, misi selesai per kelas, ketepatan 7 hari, grafik kegiatan, PR aktif, uraian yang perlu dinilai, laporan soal, pendaftar baru. |
| 👥 Siswa | Tambah satu per satu atau **impor dari Excel** (salin kolom Nama, Kelas, Rombel lalu tempel; username dan PIN dibuat otomatis). **Cetak kartu masuk**, buat PIN baru massal, ubah kelas/rombel, setujui pendaftar, unduh CSV, dan **naik kelas** akhir tahun (kelas 6 menjadi lulus). Klik nama siswa untuk rapor lengkapnya (bisa dicetak untuk orang tua). |
| 📝 PR | Buat PR: pilih kelas, rombel, mapel, topik, lalu **acak otomatis** atau **pilih soal sendiri** (lihat kunci). Atur waktu mulai, tenggat, jumlah kesempatan, kapan kunci ditampilkan, dan acak urutan. Hasil PR: nilai per siswa, status terlambat, **analisis butir soal**, **menilai uraian** (0–100%), izinkan mengerjakan ulang, unduh CSV. |
| 🔍 Analisis | Penguasaan setiap topik per kelas/rombel (diurutkan dari yang terlemah), soal paling sulit, dan siswa yang perlu bantuan. Tombol **PR** langsung membuat PR dari topik lemah. |
| 📖 Materi | Tulis ringkasan materi per topik dengan pratinjau langsung (judul, tebal, sorot, daftar, kotak "ingat", tabel, pecahan, pangkat, hanzi+pinyin) dan video YouTube. **Matematika, IPAS, Bahasa Indonesia, Bahasa Inggris, dan Bahasa Mandarin kelas 1–6 sudah punya materi bawaan** (150 topik) yang bisa diubah. |
| 📢 Pengumuman | Untuk semua siswa, satu kelas, atau satu rombel. Tampil di beranda siswa selama 30 hari. |
| 🚩 Laporan Soal | Siswa bisa melaporkan soal yang kuncinya keliru. Perbaiki di Bank Soal, lalu tandai selesai. |
| ⚙️ Pengaturan | Nama sekolah, mapel yang dipakai, jumlah soal dan jam misi, akhir pekan, peringkat, toko, pendaftaran mandiri, dan akun guru (admin). |

## Keamanan

- Siswa masuk dengan **username + PIN 4 angka**; guru dengan **username + kata sandi**. Salah PIN 5× → akun dikunci 5 menit; salah sandi guru 8× → 10 menit.
- PIN dan sandi disimpan sebagai hash bcrypt. Sesi memakai token acak (siswa 30 hari, guru 12 jam).
- Semua tabel `kj_*` memakai RLS dan tidak bisa dibaca langsung dari web; semua lewat fungsi yang memeriksa sesi. Kunci jawaban tidak pernah dikirim ke siswa sebelum ia menjawab.
- Tidak ada obrolan antar siswa, iklan, atau pembelian.

## Berkas

- `index.html` — tampilan dan gaya · `config.js` — alamat Supabase (kunci publishable)
- `js/inti.js` — sambungan database, teks soal (pecahan, hanzi, aksara Jawa), suara, avatar Komo
- `js/siswa.js` — aplikasi siswa · `js/guru.js` — panel guru
- `data/materi.json` — materi bawaan 5 mapel (150 topik) · `assets/aksara-jawa.woff2` — font cadangan aksara Jawa (Noto Sans Javanese, OFL)
- `supabase.sql` — seluruh skrip database (sudah terpasang; aman dijalankan ulang)
