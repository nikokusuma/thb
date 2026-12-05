"""Perempuan dewasa v2.0 (halus): blus salem, rok biru tua, rambut sebahu. python3 perempuan_dewasa.py <folder>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *
B = bahan({'kulit': '#dba17a', 'rambut': '#1b1918', 'atas': '#e07a5e', 'bawah': '#30405e', 'sepatu': '#7a3830'}, {'sepatu': .4, 'rambut': .65})
del B['pipi']
m = Model('Perempuan dewasa', B)
c = tubuh(m, dict(tinggi_total=1.62, lengan='pendek', bawah='rok', rok_bawah=.42, rok_lebar=1.08, rambut='sebahu', bahu_lebar=.92, perut=.94))
print(tulis(m, c, ['Diam', 'Jalan', 'Lari', 'Lambai', 'Duduk'], os.path.join(sys.argv[1], 'perempuan_dewasa.glb'), 'manusia', 'Perempuan dewasa'))
