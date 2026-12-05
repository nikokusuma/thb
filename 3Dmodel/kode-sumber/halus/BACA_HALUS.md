# Model 3D HALUS v2.0 (halus.py)

Alat untuk membuat model 3D yang **halus di setiap bagian**. Sambungannya tidak patah, tidak ada tonjolan yang tidak semestinya, dan **gerakannya mulus**. Setiap model selalu dibuat lengkap dengan rangka tulang dan animasi.

## Bedanya dengan cara lama (rig.py v1)

| | Lama (v1) | Halus (v2.0) |
|---|---|---|
| Bentuk | Potongan kaku (hull bersudut) yang ditempel | Satu permukaan utuh: bentuk SDF dilebur halus, lalu marching cubes, pengurangan segitiga, dan penempelan titik ke permukaan |
| Bayangan | Bersudut (faset) | Normal dari gradien SDF, jadi mulus |
| Sendi | Potongan berputar sendiri, sehingga tampak patah, bercelah, atau saling tembus | Bobot lentur sampai 4 tulang per titik, sehingga siku, lutut, leher, dan pinggang melengkung |
| Detail (mata, kancing, bintik, belang) | Bola atau kotak yang menonjol | **CAT** di permukaan: rata, batasnya dipotong rapi mengikuti garis halus |
| Animasi | Ramp linear, `min()` untuk menapak (ada sentakan) | smootherstep C2, Catmull-Rom, gelombang periodik, ground-lock soft-min, klip aksi yang selalu mulai dan selesai di pose Diam |

## Isi folder

- `halus.py`: inti: bentuk (kapsul, elips, kotak, silinder, torus, kerucut_elips, tabung_jalur, daerah), `Model`, `Bagian` (aksesori kaku), kurva animasi, dan `tulis_glb`.
- `manusia_halus.py`: tubuh manusia 18 tulang standar (sama dengan model orang lama), pakaian (lengan panjang/pendek, celana, celana pendek, rok, jas), rambut (pendek, sanggul, kuncir, panjang, botak), wajah dari cat. Klip: `diam`, `jalan`, `lari`, `lambai`, `aksi(...)`.
- `hewan_halus.py`: kaki 3 ruas (`kaki_hewan`), pola `pola_sel` (jerapah) dan `pola_belang` (zebra/harimau), serta jalan 4 kaki (`pose_jalan4`, gaya `langkah`/`pace`).
- `orang_umum.py`: pembuat cepat orang (bahan, kaus kaki, kancing, sabuk, dasi, saku) dan peta klip `Diam/Jalan/Lari/Lompat/Lambai/Duduk`. Pilihan `tubuh()`: `tinggi_total` (sampai ujung rambut) dan `kepala` (1,3 untuk anak).
- Contoh siap pakai: `dokter.py` (profesi), `jerapah.py` (hewan), `jam_dinding.py` (benda), dan `model/<id>.py` untuk model yang sudah diperbaiki.
- `antrian_perbaikan.json`: antrean perbaikan model lama menjadi versi halus.
- Pemeriksaan: `v.js` (gltf-validator), `render.py` + `view.html` (foto cek three.js), `cek_gerak.py` (kehalusan gerak dan sambungan loop).

## Cara pakai

```bash
pip install trimesh numpy scipy scikit-image fast-simplification playwright pillow --break-system-packages
npm install three gltf-validator            # di folder ini (node_modules tidak di-commit)
python3 dokter.py ../../models/profesi      # menulis dokter.glb
node v.js ../../models/profesi/dokter.glb   # harus: errors 0
RENDER_ROOT=/home/claude python3 render.py cek.jpg '[{"file":"/thb/3Dmodel/models/profesi/dokter.glb","clip":"Jalan","t":0.3,"cam":[2,1.3,2],"tgt":[0,.95,0]}]'
python3 cek_gerak.py ../../models/profesi/dokter.glb
```

## Membuat model baru

- **Profesi**: salin `dokter.py`. Panggil `tubuh(m, dict(...))` untuk pakaian dan rambut, tambah detail seragam sebagai `m.cat(...)`, lalu alat kerja sebagai `Bagian` yang dipasang ke `tangan_kanan`/`tangan_kiri` (atau `badan`). Klip: `diam`, `jalan`, ditambah 1-2 `aksi(...)` kerja.
- **Hewan**: salin `jerapah.py`. Badan dibuat dari beberapa elips yang dilebur (k besar). Leher dan ekor berupa rantai tulang. Kaki memakai `kaki_hewan`. Pola bulu memakai `pola_sel`/`pola_belang`/`m.cat`. Jalan memakai `pose_jalan4`.
- **Benda**: salin `jam_dinding.py`. Badan utama memakai `m.tambah(...)` pada tulang `akar`. Setiap bagian bergerak (roda, pintu, baling-baling, jarum) dibuat sebagai `Bagian` yang dipasang ke tulangnya. Beri poros atau engsel supaya tidak tampak lepas.

## Aturan supaya hasilnya halus

1. Satu tubuh = satu permukaan. Semua bagian tubuh memakai `m.tambah(..., k=...)`. `k` adalah jari-jari leburan (umumnya 0,01-0,05 m untuk orang, 0,05-0,2 m untuk hewan besar).
2. Jangan menempel bola/kotak untuk mata, kancing, bintik, atau belang. Pakai `m.cat(bentuk, bahan)`.
3. Pose ikat (bind) dibuat terbuka: lengan A-pose dan kaki sedikit terpisah, supaya bagian yang tidak seharusnya menyatu tidak ikut melebur.
4. `lentur` di setiap bentuk = lebar peralihan bobot di sekitar sendi (kira-kira jari-jari anggota tubuh). Lapisan luar (jas, rok) diberi `prioritas` supaya warnanya menang.
5. Rok atau jas panjang: `bobot_rok` membuat ujungnya ikut paha secara bertahap, jadi tidak tertembus kaki.
6. Siku dan pergelangan memakai `kerangka_anggota` (sumbu engsel mengikuti arah lengan), jadi lengan miring tetap menekuk seperti engsel.
7. Animasi: loop memakai `gel()` (sinus periodik) atau `kunci(..., loop=D)`. Klip aksi memakai `aksi()`/`amplop()`, yang masuk dan keluar lembut dan kembali ke pose Diam. Jangan memakai lompatan nilai atau ramp linear.
8. Cek: `v.js` harus menunjukkan errors 0. Lihat 2 foto `render.py` (Diam dan aksi di tengah gerak). Di `cek_gerak.py`, "beda awal-akhir" untuk loop harus sekitar 0.
9. Ukuran: orang sekitar 1,0-1,4 MB, hewan besar sekitar 1,5-1,8 MB, benda 0,5-1,2 MB. Atur dengan `segitiga=` dan `res=` di `tulis_glb`.

Konvensi: glTF 2.0, Y atas, menghadap +Z, 1 unit = 1 m, kaki di y = 0, kanan = -X, kiri = +X. Nama tulang dan klip dalam bahasa Indonesia.
