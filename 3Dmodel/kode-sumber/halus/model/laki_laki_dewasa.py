"""Laki-laki dewasa v2.0 (halus): kemeja biru lengan pendek, celana gelap, sabuk. python3 laki_laki_dewasa.py <folder>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *
B = bahan({'kulit': '#b57a4f', 'rambut': '#1a1817', 'atas': '#305e8c', 'bawah': '#384049', 'sepatu': '#5a3826',
           'sabuk': '#1e1610', 'kancing': '#1d2630'}, {'sepatu': .4, 'rambut': .7})
del B['pipi']
m = Model('Laki-laki dewasa', B)
c = tubuh(m, dict(tinggi_total=1.74, lengan='pendek', bawah='celana', rambut='pendek', bahu_lebar=1.04))
sabuk(m, c); kancing(m, c, (1.37, 1.29, 1.21, 1.13), x=0.0, z=.13); saku(m, c, bahan='kancing')
print(tulis(m, c, ['Diam', 'Jalan', 'Lari', 'Lambai', 'Duduk'], os.path.join(sys.argv[1], 'laki_laki_dewasa.glb'), 'manusia', 'Laki-laki dewasa'))
