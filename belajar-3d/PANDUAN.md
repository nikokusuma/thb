# Belajar 3D (v1.1.1)

Media belajar 3D untuk Matematika, IPA, dan IPS. Tidak perlu database atau login.

Alamat: https://thbwebapp.github.io/thb/belajar-3d/
Langsung ke satu model: tambahkan `#nama_model`, misalnya `.../belajar-3d/#kubus` atau `.../belajar-3d/#globe_peta_dunia`.

## Isi
- **Matematika**: kubus, balok, prisma segitiga, limas segi empat, tabung, kerucut, bola.
  Pilih alas, pilih jenis jaring-jaring (kubus 11 macam, prisma 9, limas 8, tabung 4, kerucut 3), buka/tutup, tebak tutup, kalkulator volume dan luas.
- **IPA**: rangka manusia, sistem pernapasan, sistem pencernaan. Ketuk bagian untuk melihat nama dan fungsinya; bagian yang dipilih diberi warna terang.
- **IPS**: globe yang bisa dibuka menjadi peta dunia. Ketuk benua untuk melihat negara-negaranya.

## Berkas
- `index.html` - aplikasi
- `lib/` - three.js (disimpan sendiri, tidak bergantung CDN)
- `models/*.glb` - 11 model 3D ber-rig (sama dengan Koleksi Model 3D v1.4.0)
- `data/bangun.json` - data jaring-jaring; `data/negara.json` - batas negara (Natural Earth, domain publik)

## Riwayat versi
- 1.1.1 - model langsung dimuat dari folder models/ di alamat website mana pun (siap domain sekolah).
- 1.1.0 - pilih alas, macam-macam jaring-jaring, tebak tutup; sorotan warna bagian; negara per benua.
- 1.0.0 - rilis pertama.
