# Data goresan hanzi

Berkas `00.json` sampai `ff.json` berisi bentuk dan garis tengah (median) setiap goresan
untuk 9.574 hanzi (sederhana dan tradisional). Satu hanzi disimpan di berkas
`kode-Unicode % 256` (heksadesimal dua digit), contoh 你 (U+4F60) → `60.json`.

Sumber: paket `hanzi-writer-data` v2.0.1 dari proyek Hanzi Writer, yang diturunkan dari
[Make Me a Hanzi](https://github.com/skishore/makemeahanzi) dan huruf Arphic PL KaitiM GB / UKai.
Data ini boleh disebarkan ulang di bawah Arphic Public License (lihat `ARPHICPL.TXT`).

Hanzi yang tidak ada di sini dicari otomatis di
`https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0.1/`.
