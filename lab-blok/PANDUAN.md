# Lab Blok — Panduan Guru

Aplikasi belajar **pemrograman visual blok** ala Scratch untuk siswa SD–SMP. Siswa menyusun blok, robot **Bito** menjalankan programnya di panggung, dan setiap misi diperiksa otomatis.

Alamat: `https://nikokusuma.github.io/thb/lab-blok/`

## Isi pelajaran

| Paket | Pelajaran | Misi Uji (penguasaan) | Terbuka setelah |
|---|---|---|---|
| 🧩 **Dasar** | Halo Bito · Urutan · Koordinat x–y · Pena · Ulangi · Animasi (tunggu & kostum) · Peristiwa tombol | Tangga Bintang · Segitiga Sama Sisi · Persegi yang Rusak | — |
| 🔀 **Menengah** | Variabel · Tanya & operator · Jika–maka · Jika–lainnya (genap/ganjil) · Sensor menyentuh · Logika dan/atau/tidak · Selamanya & pantul | Kalkulator Luas · Nilai Ujian · Hitung Mundur | Dasar dikuasai |
| 🚀 **Akhir** | Perulangan bersarang · Blok buatan sendiri (fungsi) · Daftar (list) · Rata-rata · Mencari terbesar · Membalik kata | Ting Tung (FizzBuzz) · Pabrik Poligon · Palindrom | Menengah dikuasai |
| 🔍 **Detektif Bug** | Apa itu bug (5 langkah detektif) · Bug nilai · Bug di dalam/luar perulangan · Bug pemicu & blok lepas · Bug kasus batas* · Bug lupa nilai awal* · Perulangan tanpa akhir* · Melacak dengan katakan* | Segi Lima rusak · Genap–Ganjil rusak* · Hitung Mundur macet* | Dasar dikuasai (*butuh Menengah) |

- Setiap **pelajaran** = materi (penjelasan, contoh blok, cek pemahaman) + latihan dengan petunjuk bertahap.
- **Misi Uji** dikerjakan tanpa petunjuk. Paket dinyatakan **dikuasai 🏆** jika semua Misi Ujinya lulus.
- Program diuji dengan beberapa kasus tersembunyi (jawaban berbeda, posisi tembok berbeda, angka batas, nilai awal variabel acak), jadi siswa tidak bisa lulus dengan “menghafal” jawaban.
- Bintang: ⭐ lulus · ⭐ hemat blok · ⭐ lulus dalam 3 percobaan pertama.

## Alat debugging untuk siswa

- **Kecepatan Lambat** — blok yang sedang berjalan disorot kuning.
- **Langkah demi langkah** — program berhenti di setiap blok, lanjut dengan tombol *Langkah ▸*.
- **Pengamat variabel & daftar** di pojok panggung, posisi **x / y / arah** Bito di bawah panggung.
- Peringatan **blok lepas** (tidak tersambung ke pemicu).
- Saat misi gagal: pesan jelas per kasus uji + tombol **▶ Tonton tes ini** untuk melihat kasus yang gagal dijalankan.

## Akun siswa

- Siswa **daftar sendiri**: nama, kelas, username, PIN 4 angka. Lalu **masuk** dengan username + PIN.
- Progres (bintang, jumlah percobaan, tanggal lulus) dan **kode program terakhir** tersimpan ke database, jadi siswa bisa pindah komputer.
- 5 kali salah PIN → akun dikunci 5 menit. Guru bisa mengatur ulang PIN.
- **Mode Coba** (tanpa akun): semua paket terbuka, progres hanya di perangkat itu.
- **Proyek Bebas**: semua blok terbuka, 4 pilihan panggung, tersimpan otomatis.

## Panel Guru

Di halaman masuk, klik **👩‍🏫 Panel Guru** lalu ketik kode guru.

- Tabel semua siswa per kelas: pelajaran lulus, Misi Uji, 🏆 paket dikuasai, total bintang, terakhir aktif.
- Klik baris siswa → rincian setiap misi, **lihat kode program siswa**, atur ulang PIN, hapus akun.
- Saklar **Pendaftaran akun dibuka/ditutup** dan **Buka semua paket** (untuk demonstrasi).
- **Unduh CSV** untuk rekap nilai.
- Kode guru bisa diganti dari panel. Panel terkunci 10 menit setelah 8 kali kode salah.

## Database (Supabase, proyek thb-app)

Semua tabel/fungsi berawalan `lb_` (aman berbagi proyek dengan aplikasi lain). Jalankan `supabase.sql` sekali di **SQL Editor** (aman dijalankan ulang). Kode guru disimpan sebagai hash:

```sql
insert into public.lb_pengaturan (kunci, nilai)
values ('kode_guru', extensions.crypt('GANTI-DENGAN-KODE-GURU', extensions.gen_salt('bf')))
on conflict (kunci) do update set nilai = excluded.nilai;
```

## Berkas

- `index.html` — tampilan & gaya · `js/blok.js` — blok, toolbox, generator kode · `js/mesin.js` — mesin penjalan, panggung, pemeriksa misi · `js/kurikulum.js` — semua materi dan misi · `js/app.js` — akun, progres, panel guru
- `lib/blockly/` — Google Blockly 13.5.1 (lisensi Apache 2.0, lihat `LICENSE`)
- `config.js` — alamat & kunci publishable Supabase
