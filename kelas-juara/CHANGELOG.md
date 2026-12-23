# Catatan perubahan · Kelas Juara

## v1.6.0 (23 Desember 2026)
**Sesuai/Tidak Sesuai dan Fakta/Tidak Fakta**
- Soal Benar/Salah dari Bank Soal kini bisa tampil dengan pilihan Sesuai/Tidak Sesuai atau Fakta/Tidak Fakta, mengikuti kalimat perintah di soalnya. Penilaian, draf PR, dan jawaban tersimpan bekerja seperti sebelumnya.
- Materi baru dari Bank Soal: 7 topik **Literasi** kelas 6 (500 soal, 111 teks bacaan). Soal yang memakai bacaan muncul di latihan dan PR; misi harian memakai soal tanpa bacaan.
- Kotak bacaan lebih tinggi, dan tepinya diberi bayangan bila teksnya masih bisa digeser.
- **Database** (migrasi `kelas_juara_13_sesuai_fakta`): `kj__bs` mengenali kunci Sesuai, Tidak Sesuai, Fakta, Tidak Fakta, dan Bukan Fakta.

## v1.5.0 (23 Desember 2026)
**Soal Benar/Salah**
- Soal jenis Benar/Salah dari Bank Soal kini bisa dikerjakan di misi harian, latihan, ulang soal, dan PR. Siswa memilih Benar atau Salah untuk setiap pernyataan.
- Dinilai otomatis: soal dihitung benar bila semua pernyataan tepat. Bila percobaan pertama belum tepat, siswa diberi tahu berapa pernyataan yang sudah tepat, tanpa menunjukkan yang mana.
- Setelah selesai, setiap pernyataan ditandai hijau atau merah. Draf jawaban PR tersimpan seperti soal lain.
- Guru: saringan jenis Benar/Salah saat membuat PR, dan jawaban siswa ditampilkan per pernyataan. Gambar soal ikut tampil di hasil PR dan laporan soal.
- Berkas skrip diberi nomor versi supaya peramban selalu memakai versi terbaru.
- **Database** (migrasi `kelas_juara_12_benar_salah`): fungsi baru `kj__bs` dan `kj__bs_tepat`, fungsi penilaian, misi, latihan, dan PR mengenali jenis `bs`. Uji 19 langkah lulus dalam transaksi yang dibatalkan.

## v1.4.1 (23 Desember 2026)
- Soal bergambar dari Bank Soal (materi **Numerasi** kelas 6) kini tampil bersama gambarnya di misi, latihan, PR, pembahasan, dan halaman guru.
- Soal jenis **Benar/Salah** di Bank Soal belum bisa dinilai otomatis di sini, jadi tidak ditampilkan dalam daftar soal PR.

## v1.4.0 (20 Desember 2026)
**Avatar baru**
- **Lumi si lumba-lumba** (gratis untuk semua siswa) dan **30 monster lucu** bertema jajanan Indonesia: Cilok, Klepon, Bakpao, Getuk, Serabi, Onde, Cimol, Dawet, Wingko, Lemper, Bolu, Putu, Cendol, Combro, Lupis, Kerupuk, Rengginang, Apem, Bakwan, Pempek, Lontong, Martabak, Risol, Kroket, Pastel, Siomay, Batagor, Molen, Gemblong, Dodol (🪙 150–450).
- Setiap monster datang dengan **1 aksesori bonus** yang juga dijual terpisah: 15 topi baru (topi koki, mahkota bunga, pita besar, kupluk, udeng Bali, topi penyihir, topi bajak laut, headphone, helm proyek, topi baling-baling, lingkaran cahaya, dll.) dan 15 aksesori baru (kacamata hitam, kacamata bintang, monokel, kumis, kalung melati, kalung mutiara, jubah pahlawan, sayap kupu-kupu, balon, es krim, permen, kipas batik, angklung, tongkat sihir, gelembung sabun). Bila aksesorinya sudah dimiliki, tidak dihitung dua kali.
- Semua topi, aksesori, warna, dan latar (lama maupun baru) bisa dipakai oleh semua karakter dan menyesuaikan bentuknya (mis. monster bermata satu memakai lensa tunggal).
- Toko kini bernama **Toko Avatar** dengan tab baru **🐬 Karakter**. Tab Warna punya pilihan **Warna asli**; karakter yang baru dipilih memakai warna aslinya.
- Komo tetap karakter bawaan; avatar lama siswa tidak berubah.

**Ikon**
- Ikon aplikasi (favicon, logo menu siswa dan guru, ubin di Portal THB) diganti **lumba-lumba**. Maskot di halaman masuk kini Lumi.

**Database**
- Tabel baru `kj_karakter` (RLS aktif, tertutup untuk klien); `kj_avatar` menerima kunci `karakter`; `kj_beli` memberi aksesori bonus dan mencatatnya di log. Uji 19 langkah lulus (dalam transaksi yang dibatalkan).

## v1.3.1 (20 Desember 2026)
- **Misi harian seimbang per mapel:** setiap mapel kini punya peluang yang sama untuk masuk misi, berapa pun banyak soalnya di Bank Soal. Sebelumnya mapel agama Kristen, Katolik, Hindu, Buddha, dan Khonghucu (40 soal per kelas) lebih jarang muncul dibanding mapel lain (100 soal per kelas). Soal dari topik yang masih lemah tetap lebih sering muncul.
- **Sesi:** saat masuk dari perangkat keempat, sesi yang baru dibuat selalu dipertahankan; yang ditutup adalah sesi terlama.
- **Uji database** 60 langkah lulus semua (masuk, penguncian, sesi, waktu belajar, agama, PR, wewenang guru, log keamanan). Uji dijalankan dalam transaksi yang selalu dibatalkan, sehingga tidak ada data yang berubah.
- `supabase.sql` diperbarui dengan semua fungsi v1.3 langsung dari database, termasuk cara membuat kode penyiapan admin untuk pemasangan baru.

## v1.3.0 (19 Desember 2026)
**Keamanan masuk**
- PIN siswa 4–6 angka (panjang minimal diatur admin); PIN mudah ditebak (1234, 1111, 1212, dll.) ditolak. Siswa dengan PIN lama yang lemah diminta menggantinya.
- Kata sandi guru minimal 8 karakter, huruf + angka, tidak memuat nama pengguna, bukan sandi umum. Sandi lama yang lemah, akun guru baru, dan sandi yang direset admin **wajib diganti** saat masuk.
- Penguncian bertahap: siswa salah 5× → 5, 15, lalu 60 menit; guru salah 5× → 15, 60, lalu 240 menit. Pesan yang sama untuk username yang tidak ada (tidak bisa dipakai menebak username). Pembatasan per alamat IP dan antrean pendaftaran.
- Sesi: token disimpan sebagai hash, siswa 12 jam / guru 8 jam, **keluar otomatis bila tidak aktif** (dengan peringatan 1 menit), paling banyak 3 perangkat, sesi hanya di tab itu (menutup browser = keluar), tombol **Keluar dari semua perangkat**. Ganti PIN menutup sesi di perangkat lain.
- Konfirmasi kata sandi untuk tindakan penting: hapus siswa, naik kelas, kelola akun guru, keluarkan semua siswa.
- Guru bisa dibatasi pada kelas tertentu; hanya admin yang mengubah pengaturan dan akun guru. Buat akun admin pertama kini butuh kode penyiapan.
- Menu baru **🛡️ Keamanan**: akun terkunci (buka kunci), perangkat aktif, catatan aktivitas 180 hari. Banner "terakhir masuk" dan jumlah percobaan gagal di ringkasan guru.
- Halaman dilindungi Content-Security-Policy (hanya skrip sendiri, hanya terhubung ke Supabase sekolah), tidak bisa disematkan di situs lain, tanpa referrer; batas 30 jawaban per menit.

**Agama siswa**
- Data agama siswa (Islam, Kristen, Katolik, Hindu, Buddha, Khonghucu) di form siswa, impor Excel, pendaftaran, dan akun siswa.
- Misi harian, topik belajar, latihan, ulangi soal salah, dan PR mapel agama hanya untuk siswa seagama (dicek di server). Siswa yang agamanya belum diisi tidak mendapat mapel agama; guru diberi pengingat.
- Materi baru **Pendidikan Agama Kristen, Katolik, Hindu, Buddha, dan Khonghucu** kelas 1–6: 150 topik dan 1.200 soal (masuk Bank Soal). Total materi bawaan kini 513 topik di 17 mapel.

**Waktu belajar**
- Dihitung hanya saat siswa masuk **dan** aplikasi sedang dipakai (tab terlihat, ada aktivitas dalam 3 menit, atau video/suara sedang diputar). Berhenti saat tab disembunyikan, keluar, atau sesi habis.
- Tampil di beranda siswa, rapor (grafik 14 hari), dan panel guru (hari ini dan 7 hari).

**Suara**
- Materi bahasa dibacakan dengan suara bahasanya: Inggris, Mandarin (pinyin tidak dibaca), Jawa (bila suara tersedia); penjelasan berbahasa Indonesia tetap dengan suara Indonesia. Mapel lain dibacakan berbahasa Indonesia.
- Pecahan, titik-titik, dan simbol matematika dibaca dengan benar ("1 per 4", "sama dengan"); suara yang lebih alami dipilih bila tersedia; tombol **🔊 Bacakan materi**.

## v1.2.0 (19 Desember 2026)
- Materi bawaan untuk 7 mapel lagi: **IPA, IPS, Pendidikan Pancasila, Pendidikan Agama Islam, PJOK, Seni dan Budaya, dan Bahasa Jawa** (213 topik).
- Kini **semua 363 topik** di Bank Soal (12 mapel, kelas 1–6) punya ringkasan materi.
- Materi Bahasa Jawa memuat contoh aksara Jawa (nglegena, sandhangan, pasangan, murda, swara, rékan) dan paugeran tembang macapat.
- Materi IPS memakai data terbaru: ASEAN beranggotakan 11 negara (Timor-Leste bergabung 26 Oktober 2025).

## v1.1.0 (19 Desember 2026)
- Materi bawaan baru untuk **Bahasa Indonesia**, **Bahasa Inggris**, dan **Bahasa Mandarin** kelas 1–6 (90 topik). Total materi bawaan kini 150 topik di 5 mapel.
- Materi Mandarin memakai hanzi dengan pinyin di atasnya, termasuk di dalam tabel.
- Perbaikan: tabel materi kini benar bila sel berisi hanzi + pinyin (`[汉字|pinyin]`).

## v1.0.0 (19 Desember 2026)
- Aplikasi baru **Kelas Juara**, terinspirasi KooBits, untuk siswa SD kelas 1–6, dengan maskot orisinal Komo si komodo.
- Soal dibaca langsung dari Bank Soal SD (12.016 soal, 12 mapel); pemeriksa jawaban isian menerima pecahan, desimal koma/titik, pemisah ribuan, satuan, daftar, alternatif, dan beberapa kotak isian.
- Misi harian adaptif (topik lemah + soal yang pernah salah), 2 kesempatan per soal, bonus selesai dan sempurna, runtun dengan pembeku, bonus masuk harian, jam buka misi.
- Belajar per kelas (siswa hanya bisa membuka kelasnya): materi + video + contoh soal, latihan 10 soal, medali penguasaan topik, ulangi soal salah.
- PR dari guru: acak atau pilih soal, tenggat, kesempatan, kunci tampil, uraian dinilai guru, analisis butir, CSV.
- Koin, XP, level, 20 lencana, toko avatar (warna, topi, aksesori, latar), peringkat mingguan, rapor siswa.
- Panel guru: ringkasan, kelola siswa + impor Excel + kartu masuk, analisis kelas, editor materi, pengumuman, laporan soal, pengaturan, akun guru, naik kelas.
- Materi bawaan Matematika dan IPAS kelas 1–6 (60 topik).
- Dibacakan (TTS) untuk kelas 1–2, efek suara, pengingat istirahat, tampilan HP dan laptop.
