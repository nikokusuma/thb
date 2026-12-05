"""Anak perempuan v2.0 (halus): seragam SD putih-merah, rambut kuncir dua. python3 anak_perempuan.py <folder>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *
B = bahan({'kulit': '#d1996f', 'rambut': '#1b1a19', 'atas': '#f3f3ef', 'bawah': '#c8222f', 'sepatu': '#1d1d1f',
           'kaos': '#f7f7f5', 'kancing': '#8a8f96'}, {'sepatu': .35, 'rambut': .7})
m = Model('Anak perempuan', B)
c = tubuh(m, dict(tinggi_total=1.24, kepala=1.3, lengan='pendek', bawah='rok', rok_bawah=.56, rambut='kuncir_dua', bahu_lebar=.92, perut=.95))
kaus_kaki(m, c); kancing(m, c, (1.33, 1.25, 1.17, 1.09)); saku(m, c)
print(tulis(m, c, ['Diam', 'Jalan', 'Lari', 'Lompat', 'Lambai', 'Duduk'], os.path.join(sys.argv[1], 'anak_perempuan.glb'), 'manusia', 'Anak perempuan'))
