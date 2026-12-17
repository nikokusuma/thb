# Panduan Guru · Susun Kalimat Mandarin (连词成句)

**Alamat:** https://nikokusuma.github.io/thb/susun-kalimat/ (juga ada di menu Ruang Aplikasi THB).

**Tujuan belajar:** murid berlatih urutan kata (struktur kalimat) bahasa Mandarin: menyusun potongan kata yang diacak menjadi kalimat yang benar, lalu melihat pinyin dan artinya.

## Membuat paket (guru)
1. Tekan **Saya guru → Buat paket baru**, isi judul (mis. *Kelas 4 · Keluargaku*).
2. Ketik kalimat dalam hanzi, mis. `我喜欢吃苹果。` Aplikasi otomatis:
   - memotong kalimat **per kata** (我 / 喜欢 / 吃 / 苹果), tanda baca akhir (。？！) tetap di ujung;
   - membuat **pinyin** tiap potongan (memperhatikan nada 一/不 dan nada ringan, mis. *xǐhuan*);
   - mengisi **arti** dengan terjemahan otomatis bila kolom arti kosong (tandanya *terjemahan mesin* — periksa lagi).
3. Bila potongan kurang pas, buka **Atur potongan & pinyin**:
   - pilih **Per kata** atau **Per huruf** (setiap hanzi jadi satu potongan, cocok untuk pemula);
   - atau atur sendiri: spasi = batas potongan. Bisa juga langsung mengetik kalimat dengan spasi: `我 每天 早上 七点 起床。`;
   - pinyin dipisah dengan `/`, boleh diketik dengan angka nada (`ni3 hao3` → `nǐ hǎo`).
4. **Urutan lain yang juga benar** (opsional): mis. `每天早上我七点起床` untuk kalimat `我每天早上七点起床。` — keduanya dinilai benar.
5. **Tempel banyak**: satu kalimat per baris; arti boleh ditulis sesudah `|` atau tempel 2 kolom dari Excel.
6. Pengaturan paket:
   - *Acak urutan kalimat* — tiap murid mendapat urutan kalimat berbeda;
   - *Pinyin tampil saat menyusun* — untuk pemula (bila mati, pinyin baru muncul setelah benar);
   - *Arti tampil sebagai petunjuk* — murid melihat arti lalu menyusun kalimatnya.
7. Tekan **Coba** untuk mencoba sebagai murid, lalu **Simpan & bagikan**.
   - Pertama kali menyimpan, buat **PIN guru** (4–8 angka). Catat PIN ini: dipakai untuk mengubah atau menghapus paket.
   - Aplikasi memberi **kode 5 huruf**, tautan, dan kode QR. **Tampilkan di layar** menampilkan kode besar untuk proyektor.

Draf tersimpan otomatis di perangkat. Paket yang pernah disimpan muncul di **Paket saya** (di perangkat itu). Dari komputer lain: **Buka paket dengan kode + PIN**.

## Murid
1. Buka alamat aplikasi → **Saya murid** → ketik kode → **Mulai** (atau pindai QR / buka tautan dari guru).
2. Ketuk potongan kata sesuai urutan (atau seret). Ketuk potongan di kalimat untuk mengembalikannya.
3. Tekan **Periksa**:
   - **Benar** → muncul pinyin di atas tiap kata, pinyin kalimat, arti, dan tombol 🔊 Dengarkan.
   - **Belum tepat** → potongan yang sudah di tempat benar berwarna hijau, yang perlu dipindah oranye.
   - **Petunjuk** memasang potongan berikutnya (ditandai biru, terkunci).
4. ⭐ didapat bila benar di percobaan pertama tanpa petunjuk. Di akhir ada ringkasan semua kalimat dengan pinyin dan arti.

Tanpa login, tanpa data pribadi murid. Tombol layar penuh tersedia untuk proyektor/papan interaktif.

## Catatan
- Suara 🔊 memakai suara Mandarin bawaan peramban (paling bagus di Chrome/Edge). Bila tidak bersuara di Windows: Pengaturan > Waktu & bahasa > Ucapan > tambahkan suara *Chinese (Simplified)*.
- Bila database sedang tidak tersambung saat menyimpan, aplikasi memberi **tautan berisi kalimat** (tanpa kode) yang tetap bisa dibagikan ke murid.
- Database: Supabase proyek thb-app, tabel `sk_paket` (lihat `supabase.sql`).
