"""Rumput laut v2.0 (halus): 5 batang kelp cokelat tua yang tumbuh dari batu abu-abu di dasar laut.
Tiap batang adalah satu tabung mulus yang meruncing dan melentur halus di 3 tulang; di sepanjang
batang tumbuh helai daun pipih hijau zaitun (lembar tipis dua sisi yang meruncing dan sedikit
bergelombang), dengan gelembung udara kuning zaitun di pangkal tiap daun.
Tulang lama tetap: akar, kelp1-5_0, kelp1-5_1, kelp1-5_2.
Klip: Diam, Gelombang, Dimakan.  python3 rumput_laut.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan, kurva_buka, tabung_mesh, elips_mesh, pita_mesh

BAHAN = {'daun': mat('#8a8a22', .5), 'daun2': mat('#6a7a1c', .5), 'batang': mat('#5a4a1c', .6),
         'batu': mat('#7a7a82', .85), 'gelembung': mat('#c8b858', .4)}
for _b in ('daun', 'daun2'): BAHAN[_b]['dua_sisi'] = True
N = 5


def tata():
    rng = np.random.RandomState(11); out = []
    for i in range(N):
        a = 2 * np.pi * i / N + rng.uniform(-.3, .3); rad = rng.uniform(.04, .16)
        x, z = np.cos(a) * rad, np.sin(a) * rad; h = rng.uniform(.5, .75)
        out.append(dict(a=a, x=x, z=z, h=h))
    return out


def tinggi_batu(x, z):
    """Perkiraan tinggi permukaan batu di (x, z) (untuk pangkal batang)."""
    e1 = .03 + .06 * np.sqrt(np.clip(1 - (x / .2) ** 2 - (z / .18) ** 2, 0, 1))
    e2 = .05 + .07 * np.sqrt(np.clip(1 - ((x - .08) / .1) ** 2 - ((z - .05) / .1) ** 2, 0, 1))
    return max(e1, e2)


def bobot_kelp(y, ys, top):
    """Bobot 3 tulang menurut tinggi (peralihan halus di sekitar tiap sendi)."""
    y = np.asarray(y, float)
    w = .06 * (top - ys[0])
    b1 = ss(np.clip((y - ys[1] + w) / (2 * w), 0, 1)); b2 = ss(np.clip((y - ys[2] + w) / (2 * w), 0, 1))
    return np.c_[1 - b1, b1 - b2, b2]


def buat():
    m = ModelTumbuhan('Rumput laut', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    # batu dasar laut: dua bongkah dilebur halus, bawahnya rata di y = 0
    m.tambah(elips((0, .03, 0), (.2, .06, .18)), 'akar', 'batu', k=.03, lentur=.05)
    m.tambah(elips((.08, .05, .05), (.1, .07, .1)), 'akar', 'batu', k=.03, lentur=.05)
    m.tambah(elips((-.09, .025, -.06), (.08, .045, .07)), 'akar', 'batu', k=.03, lentur=.05)
    m.kurang(kotak((0, -.1, 0), (1, .2, 1), .001), k=.006)
    for i, T in enumerate(tata()):
        a, x, z, h = T['a'], T['x'], T['z'], T['h']
        d = np.array([np.cos(a), 0, np.sin(a)]); sd = np.array([-np.sin(a), 0, np.cos(a)])
        nb = ['kelp%d_%d' % (i + 1, k) for k in range(3)]
        y0 = .07; ys = [y0, y0 + h * .33, y0 + h * .66]; top = y0 + h
        for k in range(3):
            m.tulang(nb[k], 'akar' if k == 0 else nb[k - 1], (x + .012 * k * d[0], ys[k], z + .012 * k * d[2]))
        yb = tinggi_batu(x, z)
        ctrl = [(x, yb - .03, z), (x, ys[0] + .02, z), np.array([x, ys[1], z]) + d * .012 + sd * .004,
                np.array([x, ys[2], z]) + d * .024 - sd * .004, np.array([x, top, z]) + d * .04]
        C = kurva_buka(ctrl, 12)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = L / L[-1]
        r = np.interp(u, [0, .1, .4, .75, 1], [.013, .012, .009, .006, .0022])
        V, F, Nn, uu = tabung_mesh(C, r, na=10)
        m.tambah_mesh(V, F, Nn, 'batang', nb, bobot_kelp(V[:, 1], ys, top))
        # helai daun: dua per ruas, kiri-kanan bergantian, melengkung ke atas dan keluar
        for k in range(3):
            for j, sgn in enumerate((-1, 1)):
                f = .1 + .29 * k + .13 * j + .02 * (i % 2)          # posisi pangkal di sepanjang batang
                if f > .9: continue
                tt = f * L[-1]
                c = np.array([np.interp(tt, L, C[:, q]) for q in range(3)])
                rr = np.interp(f, u, r)
                out = sd * sgn * np.cos(.5) + d * np.sin(.5) * (1 if (k + j) % 2 else -1); out /= np.linalg.norm(out)
                Lb = .2 * (1 - .25 * f)                              # daun makin pendek ke atas
                ctrl = [c + out * (rr * .6), c + out * (rr + .015) + (0, .015, 0), c + out * .06 + (0, Lb * .45, 0),
                        c + out * .085 + (0, Lb * .8, 0), c + out * .085 + (0, Lb, 0)]
                side = np.cross(out, (0, 1, 0)); side /= np.linalg.norm(side)
                wl = .045 * (1 - .2 * f)
                V, F, Nn, uL = pita_mesh(ctrl, [.004, .018 * wl / .045, wl, wl * .75, .001], side, lekuk=.12, n=10, nx=7)
                # sedikit bergelombang di tepi daun
                ed = ((V - c) @ side); V = V + np.outer(.006 * np.sin(V[:, 1] * 60 + i) * (ed / wl) ** 2, out)
                m.tambah_mesh(V, F, Nn, 'daun' if (k + i + j) % 2 else 'daun2', nb, bobot_kelp(V[:, 1], ys, top))
                # gelembung udara di pangkal daun (menempel di batang)
                gr = .016 * (1 - .3 * f)
                gc = c + out * (rr + gr * .55) + (0, gr * .3, 0)
                Ve, Fe, Ne = elips_mesh(gc, (gr, gr * 1.15, gr), np.stack([side, (0, 1, 0), out], 1), nu=14, nv=10)
                m.tambah_mesh(Ve, Fe, Ne, 'gelembung', nb, np.tile(bobot_kelp([gc[1]], ys, top), (len(Ve), 1)))
    m.perhalus = 0
    return m


def klip():
    def diam(t, D=3.5):
        o = {}
        for i in range(N):
            for k in range(3):
                o['kelp%d_%d' % (i + 1, k)] = (.012 * (k + 1) * gel(t, D, 1, i * .9 - k * .6 + 1), 0,
                                              .018 * (k + 1) * gel(t, D, 1, i * .9 - k * .6))
        return gabung(o)

    def gelombang(t, D=3.5):
        o = {}
        for i in range(N):
            for k in range(3):
                ph = i * .7 - k * .8
                o['kelp%d_%d' % (i + 1, k)] = ((.05 + .03 * k) * gel(t, D, 1, ph + 1.2), 0, (.08 + .04 * k) * gel(t, D, 1, ph))
        return gabung(o)

    def dimakan(t, D=1.2):
        s = amplop(t, D, .3, .4); o = {}
        for i in range(N):
            o['kelp%d_2' % (i + 1)] = (0, 0, .45 * s * gel(t, .4, 1, i))
            o['kelp%d_1' % (i + 1)] = (.28 * s * gel(t, .4, 1, i + 1), 0, 0)
            o['kelp%d_0' % (i + 1)] = (.05 * s * gel(t, .4, 1, i + 2), 0, 0)
        return gabung(o)
    return [('Diam', 3.5, diam, True), ('Gelombang', 3.5, gelombang, True), ('Dimakan', 1.2, dimakan, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'rumput_laut.glb'), m, klip(), res=.003, segitiga=9000,
                    info={'nama': 'Rumput laut', 'versi': '2.0', 'kategori': 'tanaman'}))
