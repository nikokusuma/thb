"""Rumput v2.0 (halus): serumpun rumput di atas gundukan tanah cokelat. 14 rumpun kecil, tiap rumpun
2 bilah daun pipih yang meruncing dan melengkung keluar (lembar tipis mulus, bahan dua sisi, hijau
muda dan hijau tua). Tiap bilah melentur halus dari pangkal ke ujung.
Tulang lama tetap: akar, bilah_1-14 (+ bilah_N_ujung untuk lenturan ujung).
Klip: Diam, Angin.  python3 rumput.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan, pita_mesh

BAHAN = {'rumput': mat('#4f9a39', .6), 'rumput_tua': mat('#397b2c', .6), 'tanah': mat('#6b4f34', .9)}
for _b in ('rumput', 'rumput_tua'): BAHAN[_b]['dua_sisi'] = True
DASAR = [(.092, .011), (.024, .006), (.047, .084), (.031, .094), (-.008, .02), (-.053, .076), (-.041, .026),
         (-.027, -.005), (-.037, -.019), (-.017, -.024), (-.024, -.089), (.029, -.088), (.066, -.084), (.099, -.028)]
R_TANAH, H_TANAH = .16, .045


def tinggi_tanah(x, z):
    return H_TANAH * np.sqrt(np.clip(1 - (x * x + z * z) / R_TANAH ** 2, 0, 1))


def bilah():
    """Daftar bilah: (indeks rumpun, titik kontrol, lebar, sisi, bahan, tinggi)."""
    rng = np.random.RandomState(11); out = []
    for i, (x, z) in enumerate(DASAR):
        for k in range(2):
            ang = np.arctan2(z, x) + rng.uniform(-.9, .9) if (x * x + z * z) > 1e-4 else rng.uniform(0, 6.3)
            d = np.array([np.cos(ang), 0, np.sin(ang)])
            h = (.33 if k == 0 else .21) * rng.uniform(.75, 1.0)
            lean = rng.uniform(.03, .1) * (1 if k == 0 else 1.4)
            y0 = tinggi_tanah(x, z) - .008
            p0 = np.array([x, y0, z]) + d * .004 * k
            ctrl = [p0, p0 + (0, h * .35, 0) + d * lean * .15, p0 + (0, h * .7, 0) + d * lean * .55, p0 + (0, h, 0) + d * lean * 1.3]
            w = rng.uniform(.0048, .0062) * (1 if k == 0 else .85)
            twist = rng.uniform(-.6, .6)
            s0 = np.array([-np.sin(ang + twist), 0, np.cos(ang + twist)])
            out.append((i, ctrl, [w, w * .95, w * .7, .0002], s0, 'rumput' if (i + k) % 2 == 0 else 'rumput_tua', h))
    return out


def buat():
    m = ModelTumbuhan('Rumput', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    for i, (x, z) in enumerate(DASAR):
        y0 = tinggi_tanah(x, z)
        m.tulang('bilah_%d' % (i + 1), 'akar', (x, y0, z))
        m.tulang('bilah_%d_ujung' % (i + 1), 'bilah_%d' % (i + 1), (x, y0 + .13, z))
    m.tambah(elips((0, 0, 0), (R_TANAH, H_TANAH, R_TANAH)), 'akar', 'tanah', k=.01, lentur=.03)
    m.kurang(kotak((0, -.1, 0), (1, .2, 1), .001), k=.004)
    for (i, ctrl, w, s0, bh, h) in bilah():
        V, F, N, u = pita_mesh(ctrl, w, s0, lekuk=-.25, n=10, nx=5)
        a, b = 'bilah_%d' % (i + 1), 'bilah_%d_ujung' % (i + 1)
        wu = ss(np.clip((u * h - .05) / .15, 0, 1))                 # lentur bertahap ke ujung
        m.tambah_mesh(V, F, N, bh, [a, b], np.c_[1 - wu, wu])
    m.perhalus = 0
    return m


def klip():
    def diam(t, D=3.0):
        o = {}
        for i, (x, z) in enumerate(DASAR):
            ph = i * .7
            o['bilah_%d' % (i + 1)] = (.02 * gel(t, D, 1, ph + 1), 0, .025 * gel(t, D, 1, ph))
            o['bilah_%d_ujung' % (i + 1)] = (.03 * gel(t, D, 1, ph + .4), 0, .04 * gel(t, D, 1, ph - .7))
        return gabung(o)

    def angin(t, D=1.2):
        o = {}
        for i, (x, z) in enumerate(DASAR):
            ph = -x * 14 + z * 3                  # hembusan merambat dari kanan (-X) ke kiri
            o['bilah_%d' % (i + 1)] = (.05 * gel(t, D, 1, ph + 1.2), 0, .07 + .1 * gel(t, D, 1, ph))
            o['bilah_%d_ujung' % (i + 1)] = (.06 * gel(t, D, 1, ph + .5), 0, .1 + .16 * gel(t, D, 1, ph - .9))
        return gabung(o)
    return [('Diam', 3.0, diam, True), ('Angin', 1.2, angin, True)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'rumput.glb'), m, klip(), res=.0018, segitiga=9000,
                    info={'nama': 'Rumput', 'versi': '2.0', 'kategori': 'tanaman'}))
