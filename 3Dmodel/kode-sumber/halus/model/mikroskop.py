"""Mikroskop v2.0 (halus): mikroskop cahaya biru tua bertabung miring, lensa objektif tiga ukuran pada revolver,
meja sediaan dengan kaca preparat, dua kenop fokus (poros terlihat) dan lampu di alas. Badan, lengan, kepala, tabung
dan lensa okuler = satu permukaan mulus; garis kenop dan lampu dicat. Revolver, meja, dan kenop = Bagian bertulang sendiri.
Tulang: akar, kenop (poros x), meja (naik-turun), revolver (poros y).
Klip: Diam, Fokus (kenop diputar, meja naik-turun), Ganti Lensa (revolver berputar 360 derajat).
python3 mikroskop.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'badan': mat('#2a6fb0', .45), 'badan2': mat('#1f5489', .5), 'logam': mat('#c5ccd4', .38, .3), 'hitam': mat('#25282e', .5),
         'kaca': mat('#dff1f7', .25), 'sampel': mat('#9b59b6', .5), 'lampu': mat('#ffd24a', .35, 0, '#ffb300'), 'garis': mat('#eef2f6', .5),
         'cincin': mat('#e8b53b', .4, .3), 'karet': mat('#3c4048', .7)}


class ModelRata(Model):
    """Model yang segitiganya dibagi merata (sisi_rata) sebelum warna dipotong: bidang datar tidak bergaris dan batas cat rapi."""
    sisi_rata = None
    def _perhalus_batas(s, V, F, N, res=.008):
        V, F, N = Model._perhalus_batas(s, V, F, N, res)
        for _ in range(6 if s.sisi_rata else 0):
            Lm = np.max([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 0)
            mk = Lm > s.sisi_rata
            if getattr(s, 'rata_mask', None) is not None: mk &= s.rata_mask(V[F].mean(1))
            if not mk.any(): break
            V, F, N = s._pecah(V, F, N, mk)
        return V, F, N

class BagianRata(Bagian, ModelRata):
    def __init__(s, *a, sisi=None, **k):
        Bagian.__init__(s, *a, **k); s.sisi_rata = sisi
    def _perhalus_batas(s, V, F, N, res=.008): return ModelRata._perhalus_batas(s, V, F, N, res)

PV = np.array((0, .285, 0.0))        # poros revolver
PK = np.array((0, .105, -.105))      # poros kenop
PM = np.array((0, .15, .04))         # meja
ZO = .04                             # sumbu optik (z)

def buat():
    m = ModelRata('Mikroskop', BAHAN); m.sisi_rata = .03
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('kenop', 'akar', tuple(PK))
    m.tulang('meja', 'akar', tuple(PM))
    m.tulang('revolver', 'akar', tuple(PV))
    # alas
    m.tambah(elips((0, .018, 0), (.1, .032, .138)), 'akar', 'badan', k=.02, lentur=.02)
    m.tambah(elips((0, .014, 0), (.108, .022, .144)), 'akar', 'badan2', k=.02, lentur=.02, prioritas=-.004)
    # lengan melengkung (rantai kapsul)
    A = [(0, .04, -.075, .036), (0, .12, -.108, .03), (0, .21, -.118, .028), (0, .29, -.092, .03), (0, .325, -.03, .034)]
    for i in range(len(A) - 1):
        a, b = np.array(A[i][:3]), np.array(A[i + 1][:3])
        m.tambah(kapsul(a, b, A[i][3], A[i + 1][3]), 'akar', 'badan', k=.05, lentur=.03)
    # kepala + tabung miring + okuler
    m.tambah(elips((0, .318, -.005), (.042, .036, .05)), 'akar', 'badan', k=.05, lentur=.03)
    d = np.array((0, .7, .714)); d /= np.linalg.norm(d)
    p0 = np.array((0, .335, .0)); p1 = p0 + d * .1
    m.tambah(kapsul(p0, p1, .031, .027), 'akar', 'logam', k=.02, lentur=.03, prioritas=.004)
    p2 = p1 + d * .05
    m.tambah(kapsul(p1 - d * .005, p2, .0215, .0215), 'akar', 'hitam', k=.006, lentur=.02, prioritas=.008)
    m.tambah(elips(p2 + d * .002, (.021, .006, .021), sumbu(d, (1, 0, 0))), 'akar', 'karet', k=.004, lentur=.02, prioritas=.01)
    m.kurang(kotak((0, -.1, 0), (2, .2, 2), .001), k=.004)
    # cat: cincin tabung, lampu di alas, label di lengan
    Rt = sumbu(d, (1, 0, 0))
    def cincin(P, t0, t1):
        u = (P - p0) @ d; rad = np.linalg.norm(np.cross(P - p0, d), axis=1)
        return np.maximum(np.abs(u - (t0 + t1) / 2) - (t1 - t0) / 2, rad - .06)
    m.cat(daerah(lambda P: cincin(P, .03, .037), p0 - .1, p1 + .1), 'cincin')
    m.cat(daerah(lambda P: cincin(P, .11, .115), p0 - .1, p2 + .1), 'cincin')
    m.perhalus = 1
    lp = Bagian(BAHAN, res=.0007, segitiga=1500); lp.perhalus = 0
    lp.tambah(silinder((0, .044, ZO), (0, .0505, ZO), .0295, .002), None, 'hitam', k=.001)
    lp.tambah(silinder((0, .046, ZO), (0, .0516, ZO), .0235, .0015), None, 'lampu', k=.001, prioritas=.002)
    m.pasang(lp, 'akar')
    # ---- revolver: cakram + tiga lensa objektif (pendek, sedang, panjang)
    rv = BagianRata(BAHAN, res=.001, segitiga=5000, sisi=None); rv.perhalus = 1
    rv.tambah(elips(PV, (.054, .014, .054)), None, 'logam', k=.004)
    rv.tambah(silinder(PV + (0, .01, 0), PV + (0, .022, 0), .018, .004), None, 'hitam', k=.004)
    for ang, pj, w in ((0, .062, 'cincin'), (2 * np.pi / 3, .04, 'badan'), (4 * np.pi / 3, .05, 'logam')):
        c = PV + np.array((np.sin(ang) * .04, 0, np.cos(ang) * .04))
        dirn = np.array((np.sin(ang) * .03, -1, np.cos(ang) * .03)); dirn /= np.linalg.norm(dirn)
        top = c + (0, -.01, 0); bot = top + dirn * pj
        rv.tambah(kapsul(top, bot, .0125, .0075), None, 'hitam', k=.004)
        rv.tambah(silinder(top + dirn * .004, top + dirn * (pj * .5), .0135, .003), None, w, k=.003)
        rv.tambah(elips(bot, (.0072, .003, .0072)), None, 'kaca', k=.002)
    m.pasang(rv, 'revolver')
    # ---- meja sediaan + penyangga yang meluncur di lengan + kaca preparat dan sampel
    mj = BagianRata(BAHAN, res=.0016, segitiga=2600, sisi=.03); mj.perhalus = 2
    mj.tambah(elips(PM, (.074, .012, .064)), None, 'logam', k=.003)
    mj.tambah(kapsul(PM + (0, -.012, -.1), PM + (0, -.012, -.035), .02, .016), None, 'badan2', k=.006)
    mj.tambah(kapsul(PM + (0, -.002, -.045), PM + (0, -.004, -.02), .014, .012), None, 'badan2', k=.004)
    mj.tambah(kotak(PM + (0, .0125, .0), (.078, .005, .026), .0024), None, 'kaca', k=.001, prioritas=.002)
    for s_ in (-1, 1):
        mj.tambah(kotak(PM + (s_ * .043, .0135, .0), (.026, .005, .01), .0024), None, 'logam', k=.002)      # penjepit kaca
    mj.cat(daerah(lambda P: np.maximum(np.linalg.norm((P - PM)[:, [0, 2]], axis=1) - .021, np.abs(P[:, 1] - PM[1] - .0075) - .0055), PM - .1, PM + .1), 'hitam')
    mj.cat(elips(PM + (0, .0145, 0), (.011, .004, .008)), 'sampel')
    m.pasang(mj, 'meja')
    # ---- kenop fokus (dua sisi) + poros terlihat
    kn = BagianRata(BAHAN, res=.0014, segitiga=4200, sisi=None); kn.perhalus = 2
    kn.tambah(silinder(PK + (-.098, 0, 0), PK + (.098, 0, 0), .0085, .003), None, 'logam', k=.003)
    ex = np.array((1.0, 0, 0))
    for s_ in (-1, 1):
        kn.tambah(silinder(PK + (s_ * .042, 0, 0), PK + (s_ * .074, 0, 0), .034, .008), None, 'hitam', k=.005)
        kn.tambah(silinder(PK + (s_ * .074, 0, 0), PK + (s_ * .088, 0, 0), .019, .005), None, 'logam', k=.004)
        for j in range(10):                                     # rusuk genggam di tepi
            a = 2 * np.pi * j / 10; u = np.array((0, np.cos(a), np.sin(a)))
            kn.tambah(kapsul(PK + (s_ * .047, 0, 0) + u * .0345, PK + (s_ * .069, 0, 0) + u * .0345, .0046), None, 'hitam', k=.004)
        a = .6; u = np.array((0, np.cos(a), np.sin(a))); v = np.array((0, -np.sin(a), np.cos(a)))
        kn.cat(kotak(PK + (s_ * .0745, 0, 0) + u * .027, (.004, .01, .008), .001, np.stack([ex, u, v], 1)), 'cincin')
    m.pasang(kn, 'kenop')
    return m

def klip(m):
    RISE = .014
    def dasar(t, D=4.0):
        th = .1 * gel(t, D)
        return th
    def tubuh(th, rev=0.0):
        return gabung({'kenop': (th, 0, 0), 'meja': (0, 0, 0, 0, RISE * th / (2 * np.pi), 0), 'revolver': (0, rev, 0)})
    def diam(t): return tubuh(dasar(t))
    def fokus(t):
        th = kunci(t, [(0, 0), (.7, 0), (2.4, 2 * np.pi), (3.0, 2 * np.pi), (4.9, 0), (5.6, 0)])
        return tubuh(th)
    def ganti(t):
        rev = kunci(t, [(0, 0), (.9, 0), (1.9, 2 * np.pi / 3), (2.5, 2 * np.pi / 3), (3.5, 4 * np.pi / 3), (4.1, 4 * np.pi / 3), (5.2, 2 * np.pi), (6.2, 2 * np.pi)])
        e = amplop(t, 6.2, 1.1, 1.1)
        th = -2 * np.pi * .8 * e
        return tubuh(th, rev)
    return [('Diam', 4.0, diam, True), ('Fokus', 5.6, fokus, False), ('Ganti Lensa', 6.2, ganti, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'mikroskop.glb'), m, klip(m), res=.0026, segitiga=6500, fps=30,
                    info={'nama': 'Mikroskop', 'versi': '2.0', 'kategori': 'benda'}))
