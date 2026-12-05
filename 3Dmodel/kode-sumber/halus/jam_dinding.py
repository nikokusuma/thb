"""Jam Dinding v2.0 (halus) - contoh BENDA dengan halus.py: badan halus + bagian bergerak kaku
(jarum) yang menempel ke tulangnya masing-masing. Jalankan: python3 jam_dinding.py [folder]"""
import sys, os, numpy as np
from halus import *

BAHAN = {'bingkai': mat('#d9534f', .45), 'muka': mat('#fbfaf5', .7), 'angka': mat('#2b2f36', .5),
         'jarum': mat('#2b2f36', .4), 'detik': mat('#e0a21b', .4), 'logam': mat('#c3cad2', .3, .8)}

C = np.array([0, .2, 0])
def buat():
    m = Model('Jam Dinding', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    for n in ('jarum_jam', 'jarum_menit', 'jarum_detik'):
        m.tulang(n, 'akar', C + (0, 0, .012))
    Rz = np.stack([[1, 0, 0], [0, 0, 1], [0, 1, 0]], 1)        # cincin di bidang XY
    m.tambah(silinder(C + (0, 0, -.035), C + (0, 0, .004), .172, .01), 'akar', 'muka', k=.01, lentur=.01)
    m.tambah(torus(C + (0, 0, -.004), .175, .022, Rz), 'akar', 'bingkai', k=.012, lentur=.01)
    m.tambah(kapsul(C + (0, .19, -.025), C + (0, .2, -.025), .012), 'akar', 'bingkai', k=.01, lentur=.01)   # gantungan
    m.kurang(kotak((0, -.1, 0), (2, .2, 2), .001), k=.004)
    for i in range(12):                                       # tanda jam (cat)
        a = 2 * np.pi * i / 12; u = np.array([np.sin(a), np.cos(a), 0])
        L, W = (.028, .009) if i % 3 == 0 else (.016, .006)
        R = np.stack([np.cross(u, (0, 0, 1)), u, (0, 0, 1)], 1)
        m.cat(kotak(C + u * .138 + (0, 0, .004), (W, L, .02), .002, R), 'angka')
    def jarum(panjang, lebar, bahan, z):
        b = Bagian(BAHAN, res=.0009, segitiga=1600); b.perhalus = 0
        b.tambah(kotak(C + (0, panjang / 2 - .02, z), (lebar, panjang, .006), .0028), None, bahan, k=.003)
        b.tambah(silinder(C + (0, 0, z - .002), C + (0, 0, z + .002), lebar * 1.2, .001), None, bahan, k=.003)
        return b
    m.pasang(jarum(.1, .012, 'jarum', .008), 'jarum_jam')
    m.pasang(jarum(.14, .008, 'jarum', .012), 'jarum_menit')
    sd = jarum(.15, .0045, 'detik', .018)
    sd.tambah(silinder(C + (0, 0, .013), C + (0, 0, .021), .007, .002), None, 'logam', k=.002)
    m.pasang(sd, 'jarum_detik')
    m.sisi_maks = .02       # muka jam datar: segitiga di sekitar tanda jam diperkecil dulu
    return m

def klip(m):
    awal = {'jarum_jam': -2 * np.pi * (10 + 10 / 60) / 12, 'jarum_menit': -2 * np.pi * 10 / 60}   # pukul 10.10
    def diam(t):       # jarum detik berdetak lembut (60 detik, loop)
        s = np.floor(t) + ss((t % 1) / .25)
        return gabung({'jarum_jam': (0, 0, awal['jarum_jam']), 'jarum_menit': (0, 0, awal['jarum_menit']),
                       'jarum_detik': (0, 0, -2 * np.pi * s / 60)})
    def putar(t):      # selang waktu cepat: 12 detik = 12 jam
        return gabung({'jarum_jam': (0, 0, awal['jarum_jam'] - 2 * np.pi * t / 12), 'jarum_menit': (0, 0, awal['jarum_menit'] - 2 * np.pi * t),
                       'jarum_detik': (0, 0, -2 * np.pi * t * 4)})
    return [('Diam', 60.0, diam, True), ('Berputar', 12.0, putar, True)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'jam_dinding.glb'), m, klip(m), res=.003, segitiga=3000, fps=30,
                    info={'nama': 'Jam Dinding', 'versi': '2.0', 'kategori': 'benda'}))
