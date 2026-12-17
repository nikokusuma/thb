# Panduan Guru · Tebak Vocab

**Tujuan belajar:** murid dapat mengenali, menyebut, dan mengeja kosakata bahasa Inggris (benda, hewan, kegiatan, perasaan, tempat) dari gambar, dikelompokkan per tema.

**Alamat:** https://nikokusuma.github.io/thb/tebak-vocab/ (juga ada di menu Ruang Aplikasi THB).

## Cara main
1. Murid memilih kelasnya (sekali saja, tersimpan). Cara menjawab menyesuaikan kelas, tetapi bisa diganti di halaman tema.
   | Kelas | Cara menjawab | Kotak terbuka di awal |
   |---|---|---|
   | 1–2 | **Pilih Kata**: pilih 1 dari 3 kata, tombol 🔊 membacakan setiap pilihan | 3 |
   | 3–4 | **Susun Huruf**: susun huruf acak menjadi kata | 2 |
   | 5–6 | **Ketik Kata**: ketik sendiri katanya | 2 |
2. Pilih tema. Satu ronde = 8 gambar (sekitar 5–10 menit).
3. Gambar tertutup 16 kotak. Murid boleh mengetuk kotak mana saja atau menekan **Intip** (kotak acak). Kotak yang ternyata kosong tidak dihitung.
4. Bintang per kata: mulai 3. Berkurang 1 saat membuka kotak ke-3 dan ke-6, dan berkurang 1 setiap jawaban salah (minimal 1 bila akhirnya benar). Menyerah = 0 bintang.
5. Saat salah, game menjelaskan: arti kata yang keliru dipilih, huruf yang sudah di tempat benar dikunci (Susun Huruf), atau huruf petunjuk muncul (Ketik Kata). Satu kotak bantuan juga dibuka.
6. Setelah benar, gambar terbuka penuh, kata dibacakan, dan artinya ditampilkan. Kata masuk **Kamus Saya**.
7. Di akhir ronde ada tombol **Latih Kata yang Sulit** (kata dengan 0–1 bintang).

## Tema (377 kata)
- **Mudah:** Pets & Farm Animals, Wild Animals, Sea Animals, Fruits, Vegetables, Food & Drinks, Body Parts, Clothes, School Things, Transportation
- **Sedang:** Insects & Small Animals, My House, In the Kitchen, Sky & Weather, Nature, Jobs, Sports & Toys, Musical Instruments
- **Menantang:** Places, Feelings, Actions (kata kerja), dan **Mixed Themes** (campuran semua tema)

Kata yang belum pernah ditebak murid diutamakan muncul, jadi kosakatanya terus bertambah.

## Mode Kelas (proyektor)
Untuk permainan bersama di depan kelas: pilih tema, jumlah tim (2 atau 3), dan jumlah gambar. Guru membuka kotak satu per satu (klik kotak atau tombol **Spasi**), murid menebak dengan suara keras. Tim yang benar pertama ditekan tombolnya (**1 / 2 / 3**) dan mendapat poin sebanyak kotak yang masih tertutup. **Enter** menampilkan jawaban tanpa poin, **→** lanjut ke gambar berikutnya.

## Catatan teknis
- Tanpa login, tanpa data pribadi. Progres (kelas, Kamus Saya, bintang terbaik) tersimpan di browser perangkat masing-masing.
- Suara baca memakai suara bawaan Chrome/Edge. Bila tidak bersuara di Windows, pasang paket suara bahasa Inggris: Pengaturan > Waktu & bahasa > Ucapan.
- Semua gambar ada di folder `img/`, sehingga game tetap jalan tanpa internet setelah dibuka.

## Menambah kata
Buka `js/data.js`, tambahkan baris di tema yang sesuai, lalu simpan gambarnya di `img/`:
```
["kata inggris", "arti", ["jawaban lain yang juga benar"], "nama-gambar.svg"],
```
Contoh: `["durian", "durian"]` dengan gambar `img/durian.svg` (nama berkas = kata inggris, huruf kecil, spasi diganti `-`). Gambar boleh .svg, .png, atau .jpg; untuk selain .svg tulis nama berkasnya di kolom keempat, misalnya `["durian", "durian", [], "durian.png"]`. Gambar sebaiknya persegi dengan latar transparan.

Gambar: Twemoji © Twitter, Inc. & kontributor, CC-BY 4.0 (lihat `LISENSI-GAMBAR.txt`).
