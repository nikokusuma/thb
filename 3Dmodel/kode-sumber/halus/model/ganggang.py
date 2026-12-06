"""Ganggang v2.0 (halus): 9 helai ganggang hijau yang meliuk dari gundukan dasar kolam hijau tua.
Tiap helai adalah satu tabung mulus yang meruncing ke ujung dan melentur halus di 3 tulang
(bawah - tengah - ujung), dengan gelembung udara hijau tua kecil di sisinya.
Tulang lama tetap: akar, helai1-9_bawah, helai1-9_tengah, helai1-9_ujung.
Klip: Diam, Gelombang, Dimakan.  python3 ganggang.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan, kurva_buka, tabung_mesh, elips_mesh

BAHAN = {'hijau': mat('#3fae3a', .45), 'hijau2': mat('#76cf46', .45), 'gelap': mat('#2a7a2c', .5),
         'dasar': mat('#2f6a33', .8)}
N = 9


def tata():
    rng = np.random.RandomState(3); out = []
    for i in range(N):
        a = 2 * np.pi * i / N + rng.uniform(-.3, .3); rad = rng.uniform(.03, .13)
        x, z = np.cos(a) * rad, np.sin(a) * rad; h = rng.uniform(.28, .45)
        out.append(dict(a=a, x=x, z=z, h=h))
    return out


def tinggi_dasar(x, z):
    return .035 * np.sqrt(np.clip(1 - (x * x + z * z) / .17 ** 2, 0, 1))


def bobot_helai(u):
    b0 = 1 - ss(np.clip((u - .3) / .2, 0, 1)); b2 = ss(np.clip((u - .62) / .2, 0, 1))
    return np.c_[b0, np.clip(1 - b0 - b2, 0, 1), b2]


def buat():
    m = ModelTumbuhan('Ganggang', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tambah(elips((0, 0, 0), (.17, .035, .17)), 'akar', 'dasar', k=.01, lentur=.03)
    m.kurang(kotak((0, -.1, 0), (1, .2, 1), .001), k=.004)
    for i, T in enumerate(tata()):
        a, x, z, h = T['a'], T['x'], T['z'], T['h']
        d = np.array([np.cos(a), 0, np.sin(a)]); sd = np.array([-np.sin(a), 0, np.cos(a)])
        nb = ['helai%d_%s' % (i + 1, s) for s in ('bawah', 'tengah', 'ujung')]
        y0 = tinggi_dasar(x, z)
        m.tulang(nb[0], 'akar', (x, y0, z)); m.tulang(nb[1], nb[0], (x, h * .4, z))
        m.tulang(nb[2], nb[1], (x + d[0] * .03, h * .75, z + d[2] * .03))
        ctrl = [(x, y0 - .012, z), (x, y0 + .05, z), np.array([x, h * .4, z]) + sd * .006,
                np.array([x, h * .75, z]) + d * .03 - sd * .006, np.array([x, h, z]) + d * .07]
        C = kurva_buka(ctrl, 10)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = L / L[-1]
        r = np.interp(u, [0, .05, .4, .75, 1], [.017, .016, .012, .008, .0028])
        V, F, Nn, uu = tabung_mesh(C, r, na=10)
        m.tambah_mesh(V, F, Nn, 'hijau' if i % 2 else 'hijau2', nb, bobot_helai(uu))
        # gelembung udara kecil di sisi helai
        tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
        for k, f in enumerate((.22, .42, .62, .8)):
            j = int(f * (len(C) - 1)); sgn = 1 if k % 2 else -1
            side = np.cross(tg[j], (0, 1, 0)) + d * .3; side -= (side @ tg[j]) * tg[j]; side /= np.linalg.norm(side) + 1e-9
            rr = .0105 * (1 - .35 * f)
            c = C[j] + side * sgn * (r[j] + rr * .45)
            Ve, Fe, Ne = elips_mesh(c, (rr, rr * 1.15, rr), np.stack([side, tg[j], np.cross(side, tg[j])], 1), nu=12, nv=9)
            m.tambah_mesh(Ve, Fe, Ne, 'gelap', nb, np.tile(bobot_helai(np.array([f])), (len(Ve), 1)))
    m.perhalus = 0
    return m


def klip():
    def diam(t, D=3.0):
        o = {}
        for i in range(N):
            ph = i * .8
            o['helai%d_bawah' % (i + 1)] = (.015 * gel(t, D, 1, ph + 1), 0, .015 * gel(t, D, 1, ph))
            o['helai%d_tengah' % (i + 1)] = (.025 * gel(t, D, 1, ph + .4), 0, .03 * gel(t, D, 1, ph - .6))
            o['helai%d_ujung' % (i + 1)] = (.04 * gel(t, D, 1, ph - .2), 0, .05 * gel(t, D, 1, ph - 1.2))
        return gabung(o)

    def gelombang(t, D=3.0):
        o = {}
        for i, T in enumerate(tata()):
            ph = i * .5 - T['x'] * 6          # arus air: gelombang merambat dari pangkal ke ujung
            o['helai%d_bawah' % (i + 1)] = (.07 * gel(t, D, 1, ph + 1), 0, .1 * gel(t, D, 1, ph))
            o['helai%d_tengah' % (i + 1)] = (.1 * gel(t, D, 1, ph + .4), 0, .18 * gel(t, D, 1, ph - .7))
            o['helai%d_ujung' % (i + 1)] = (.15 * gel(t, D, 1, ph - .2), 0, .25 * gel(t, D, 1, ph - 1.5))
        return gabung(o)

    def dimakan(t, D=1.2):
        s = amplop(t, D, .3, .4); o = {}
        for i in range(N):
            o['helai%d_tengah' % (i + 1)] = (0, 0, .35 * s * gel(t, .4, 1, i))
            o['helai%d_ujung' % (i + 1)] = (.45 * s * gel(t, .4, 1, i + 1), 0, 0)
            o['helai%d_bawah' % (i + 1)] = (.06 * s * gel(t, .4, 1, i + 2), 0, 0)
        return gabung(o)
    return [('Diam', 3.0, diam, True), ('Gelombang', 3.0, gelombang, True), ('Dimakan', 1.2, dimakan, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'ganggang.glb'), m, klip(), res=.0022, segitiga=5000,
                    info={'nama': 'Ganggang', 'versi': '2.0', 'kategori': 'tanaman'}))
