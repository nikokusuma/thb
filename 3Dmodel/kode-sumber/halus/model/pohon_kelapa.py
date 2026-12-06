"""Pohon kelapa v2.0 (halus): batang tinggi yang melengkung lembut, cincin batang dicat rata
(bukan tonjolan), pangkal melebar menyatu dengan tanah, bonggol mahkota dan 7 buah kelapa hijau
yang dilebur menjadi satu permukaan. 9 pelepah daun: tulang daun berupa tabung mulus yang naik lalu
melengkung turun, dengan anak daun tipis dua sisi yang meruncing di kiri-kanannya. Tiap pelepah
melentur di dua tulang (pangkal _a dan tengah _b).
Tulang lama tetap: akar, batang_1-6, mahkota, pelepah_1-9_a/_b.  Klip: Diam, Angin.
python3 pohon_kelapa.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan, kurva_buka, pita_mesh, tabung_mesh

BAHAN = {'batang': mat('#8f7656', .85), 'cincin': mat('#6a5038', .85), 'daun': mat('#3f8a38', .6),
         'daun_tua': mat('#2c6a28', .6), 'kelapa': mat('#5e7f24', .5), 'pelepah': mat('#7f8a3a', .7)}
for _b in ('daun', 'daun_tua'): BAHAN[_b]['dua_sisi'] = True

BATANG = [(0, 0, 0), (.025, 1.1, 0), (.1, 2.2, 0), (.225, 3.3, 0), (.4, 4.4, 0), (.625, 5.5, 0), (.9, 6.6, 0)]
MAHKOTA = np.array(BATANG[-1], float)
UP = np.array([0, 1., 0])
NP = 9


def arah_pelepah(i):
    a = 2 * np.pi * i / NP + .2
    return np.array([np.cos(a), 0, np.sin(a)])


def jalur_pelepah(i):
    """Titik kontrol tulang daun pelepah i (pangkal -> ujung)."""
    d = arah_pelepah(i)
    lapis = i % 2                        # pelepah berselang: atas lebih tegak, bawah lebih merunduk
    base = MAHKOTA + UP * .12 + d * .1
    naik = .5 if lapis == 0 else .32
    return [base, base + d * .45 + UP * (naik * .75), base + d * 1.25 + UP * naik,
            base + d * 1.95 + UP * (naik - .3), base + d * 2.45 - UP * (.3 if lapis == 0 else .55)]


def buat():
    m = ModelTumbuhan('Pohon kelapa', BAHAN)
    m.tepi = .15      # jarak eksak di sekitar tiap bentuk (leburan k besar di pangkal tetap bulat)
    m.tulang('akar', None, (0, 0, 0))
    for k, p in enumerate(BATANG[:-1]):
        m.tulang('batang_%d' % (k + 1), 'akar' if k == 0 else 'batang_%d' % k, p)
    m.tulang('mahkota', 'batang_6', tuple(MAHKOTA))
    PB = {}
    for i in range(NP):
        C = kurva_buka(jalur_pelepah(i), 9)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        jb = np.searchsorted(L, L[-1] * .42)
        PB[i] = (C, L, L[jb] / L[-1])
        m.tulang('pelepah_%d_a' % (i + 1), 'mahkota', tuple(MAHKOTA + UP * .12))
        m.tulang('pelepah_%d_b' % (i + 1), 'pelepah_%d_a' % (i + 1), tuple(C[jb]))

    # batang: kurva lembut lewat titik tulang, meruncing ke atas, pangkal melebar
    P = kurva_buka([(0, -.05, 0)] + BATANG[1:] + [(.96, 6.85, 0)], 4)
    nama = ['batang_%d' % (k + 1) for k in range(6)] + ['mahkota']
    r = lambda y: .17 - .035 * np.clip(y / 6.6, 0, 1)
    for j in range(len(P) - 1):
        y = (P[j][1] + P[j + 1][1]) / 2
        tl = nama[min(int(y / 1.1), 6)]
        m.tambah(kapsul(P[j], P[j + 1], r(P[j][1]), r(P[j + 1][1])), tl, 'batang', k=0, lentur=.3)
    m.tambah(kapsul((0, -.12, 0), (0, .5, 0), .27, .165), 'batang_1', 'batang', k=.12, lentur=.3)
    m.kurang(kotak((0, -.5, 0), (3, 1, 3), .001), k=.015)
    # bonggol mahkota (pangkal pelepah) dan buah kelapa
    m.tambah(elips(MAHKOTA + (.03, .16, 0), (.24, .26, .24)), 'mahkota', 'pelepah', k=.1, lentur=.25)
    for q in range(7):
        a = 2 * np.pi * q / 7 + .3; dd = np.array([np.cos(a), 0, np.sin(a)])
        c = MAHKOTA + dd * .22 + UP * (-.06 - .05 * (q % 2))
        m.tambah(elips(c, (.12, .13, .12)), 'mahkota', 'kelapa', k=.025, lentur=.2, prioritas=.01)
    # cincin batang: pita warna tua yang dicat rata mengikuti permukaan
    Lp = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for s in np.arange(1.0, Lp[-1] - .7, .62):
        c = np.array([np.interp(s, Lp, P[:, q]) for q in range(3)])
        tg = np.array([np.interp(s + .05, Lp, P[:, q]) for q in range(3)]) - np.array([np.interp(s - .05, Lp, P[:, q]) for q in range(3)])
        tg /= np.linalg.norm(tg)
        m.cat(silinder(c - tg * .028, c + tg * .028, r(c[1]) + .08, .001), 'cincin')

    # pelepah: tulang daun (tabung) + anak daun tipis
    for i in range(NP):
        C, L, ub = PB[i]; a_, b_ = 'pelepah_%d_a' % (i + 1), 'pelepah_%d_b' % (i + 1)
        u = L / L[-1]
        wfun = lambda uu: ss(np.clip((uu - (ub - .2)) / .35, 0, 1))
        V, F, Nn, uu = tabung_mesh(C, np.interp(u, [0, .1, 1], [.05, .035, .008]), na=7)
        w = wfun(uu); m.tambah_mesh(V, F, Nn, 'pelepah', [a_, b_], np.c_[1 - w, w])
        tgs = np.gradient(C, axis=0); tgs /= np.linalg.norm(tgs, axis=1, keepdims=True)
        bahan = 'daun' if i % 2 == 0 else 'daun_tua'
        for k, uk in enumerate(np.linspace(.12, .97, 21)):
            j = int(np.searchsorted(u, uk)); c = C[j]; tg = tgs[j]
            sp = np.cross(tg, UP); sp /= np.linalg.norm(sp)
            Ln = .18 + .5 * np.sin(np.pi * min(uk * 1.1, 1)) ** .7
            for sd in (-1, 1):
                dr = tg * .5 + sp * sd * .85 - UP * .3; dr /= np.linalg.norm(dr)
                ctrl = [c + sp * sd * .01, c + dr * Ln * .5 + UP * .03, c + dr * Ln - UP * Ln * .22]
                Vl, Fl, Nl, ul = pita_mesh(ctrl, [.008, .03, .002], tg, lekuk=.2, n=3, nx=3)
                wl = np.full(len(Vl), wfun(uk))
                m.tambah_mesh(Vl, Fl, Nl, bahan if sd > 0 else ('daun_tua' if bahan == 'daun' else 'daun'), [a_, b_], np.c_[1 - wl, wl])
    m.perhalus = 0; m.sisi_maks = .05; m.sisi_maks_cat = True; m.rapikan = 25; m.rapikan_cos = .3
    return m


def klip():
    def ayun(t, D, kuat, bengkok):
        o = {}
        for k in range(6):
            o['batang_%d' % (k + 1)] = (.004 * kuat * gel(t, D, 1, .6 + k * .2), 0, -bengkok * (k + 1) / 6 + .006 * kuat * gel(t, D, 1, k * .25))
        return gabung(o)

    def pelepah(t, D, kuat, angin):
        out = {}
        for i in range(NP):
            d = arah_pelepah(i); ax = np.cross(d, UP); ax /= np.linalg.norm(ax)
            ph = i * 1.9
            ang_a = kuat * .05 * gel(t, D, 1, ph) - angin * .06 * d[0]
            ang_b = kuat * .1 * gel(t, D, 1, ph - .9) - angin * (.1 * d[0] + .05) + angin * .06 * gel(t, D, 2, ph)
            putar = kuat * .04 * gel(t, D, 1, ph + 1.3)
            out['pelepah_%d_a' % (i + 1)] = AA(ax, ang_a) @ AA(UP, putar)
            out['pelepah_%d_b' % (i + 1)] = AA(ax, ang_b) @ AA(d, angin * .12 * gel(t, D, 2, ph + .5))
        return out

    def diam(t, D=4.0):
        o = ayun(t, D, 1, 0); o.update(pelepah(t, D, .6, 0)); return o

    def angin(t, D=2.0):
        o = ayun(t, D, 2.5, .05); o.update(pelepah(t, D, 1.2, 1)); return o
    return [('Diam', 4.0, diam, True), ('Angin', 2.0, angin, True)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'pohon_kelapa.glb'), m, klip(), res=.018, segitiga=4500,
                    info={'nama': 'Pohon kelapa', 'versi': '2.0', 'kategori': 'tanaman'}))
