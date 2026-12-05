"""Anak laki-laki v2.0 (halus): seragam SD putih-merah. python3 anak_laki_laki.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *
B = bahan({'kulit': '#c98f65', 'rambut': '#1b1a1a', 'atas': '#f3f3ef', 'bawah': '#c4202b', 'sepatu': '#1d1d1f',
           'kaos': '#f7f7f5', 'dasi': '#c4202b', 'kancing': '#8a8f96'}, {'sepatu': .35, 'rambut': .7})
m = Model('Anak laki-laki', B)
c = tubuh(m, dict(tinggi_total=1.28, kepala=1.3, lengan='pendek', bawah='celana_pendek', rambut='pendek', bahu_lebar=.95))
kaus_kaki(m, c); dasi(m, c); kancing(m, c, (1.14, 1.09), x=.0); saku(m, c)
print(tulis(m, c, ['Diam', 'Jalan', 'Lari', 'Lompat', 'Lambai', 'Duduk'], os.path.join(sys.argv[1], 'anak_laki_laki.glb'), 'manusia', 'Anak laki-laki'))
