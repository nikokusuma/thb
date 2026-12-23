# Ruang Aplikasi THB

Portal aplikasi belajar dan alat guru Sekolah Tunas Harum Bangsa.

**Alamat:** https://thbwebapp.github.io/thb/

Pindahan dari `nikokusuma/thb` (Desember 2026), lengkap dengan riwayat perubahannya.

## Isi

| Kelompok | Folder |
|---|---|
| Alat Guru | `bank-soal`, `sampul` (Cetak Rapor), `3Dmodel` (Koleksi Model 3D) |
| Pelajaran | `kelas-juara`, `lab-blok`, `spasial`, `belajar-3d`, `rantai-makanan`, `unsur-rupa`, `grammar-lab`, `a-atau-an` |
| Mandarin | `urutan-goresan`, `lengkapi-goresan`, `cari-radikal`, `susun-kalimat` |
| Game | `nusablok`, `penjaga-kode`, `3D-fashion`, `tebak-vocab` |
| Video | `video-cerita`, `video-faceless` |
| Pendukung | `nusablok-apk` (pembungkus Android), `index.html` (portal), `pindah.html` (penerima progres dari alamat lama) |

## Menambah aplikasi

Buat folder baru berisi `index.html`. Menu di portal muncul otomatis. Untuk mengatur nama, ikon, dan warnanya, tambahkan `app.json`:

```json
{"nama":"Nama Aplikasi","ikon":"🎨","warna":"merah","kategori":"Game","deskripsi":"Penjelasan singkat."}
```

## Folder yang saling bergantung

Jangan mengganti nama folder ini tanpa mengubah aplikasi yang memakainya:

- `kelas-juara` memakai `bank-soal`
- `rantai-makanan` memakai `3Dmodel`
- `cari-radikal` dan `lengkapi-goresan` memakai `urutan-goresan`

## Otomatis

- `.github/workflows/jaga-aktif.yml`: menyentuh database Supabase setiap hari.
- `.github/workflows/nusablok-apk.yml`: membuat `NusaBlok.apk` di halaman Releases.
