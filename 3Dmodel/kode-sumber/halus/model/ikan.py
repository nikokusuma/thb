"""Ikan v2.0 (halus): ikan mas kuning-jingga bertubuh pipih lonjong. Badan, kepala, pangkal ekor, sirip
punggung, sirip dubur, sirip ekor bercabang dan sirip dada = satu permukaan mulus (sirip = pelat tipis
yang menipis ke tepi dan dilebur ke badan). Perut pucat, punggung lebih gelap, garis insang, mulut,
dan mata besar putih berpupil semuanya dicat (rata, tanpa tonjolan).
Tulang lama tetap: akar, badan_2, badan_1, badan_3, ekor, sirip_kanan, sirip_kiri.
Klip: Diam, Berenang.  python3 ikan.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'badan': mat('#f2a638', .45), 'punggung': mat('#e08a24', .45), 'perut': mat('#ffdc8e', .5),
         'sirip': mat('#ff8a3a', .5), 'garis': mat('#c9661c', .5), 'putih': mat('#f4f4ee', .3),
         'hitam': mat('#121212', .2)}
SISI = {'kanan': -1, 'kiri': 1}
Y0 = .065

def poli_sdf(p, v):
    """SDF 2D poligon (p: N x 2, v: M x 2), negatif di dalam."""
    d = np.sum((p - v[0]) ** 2, 1); s = np.ones(len(p))
    for i in range(len(v)):
        j = i - 1; e = v[j] - v[i]; w = p - v[i]
        b = w - np.outer(np.clip((w @ e) / (e @ e), 0, 1), e)
        d = np.minimum(d, np.sum(b * b, 1))
        c1 = p[:, 1] >= v[i][1]; c2 = p[:, 1] < v[j][1]; c3 = e[0] * w[:, 1] > e[1] * w[:, 0]
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)

def pelat(o, u, v, titik, tebal, tepi=.006):
    """Sirip: pelat tipis berbentuk poligon (titik dalam koordinat u,v), menipis ke tepi, ujung membulat."""
    o = np.asarray(o, float); u = np.asarray(u, float); u /= np.linalg.norm(u)
    v = np.asarray(v, float); v = v - (v @ u) * u; v /= np.linalg.norm(v); n = np.cross(u, v)
    T = np.asarray(titik, float)
    def fn(P):
        q = P - o; a = q @ u; b = q @ v; w = q @ n
        d2 = poli_sdf(np.stack([a, b], 1), T)
        h = tebal / 2 * (.6 + .4 * ss(-d2 / tepi))
        r = h * .9
        q0, q1 = d2 + r, np.abs(w) - h + r
        return np.sqrt(np.maximum(q0, 0) ** 2 + np.maximum(q1, 0) ** 2) + np.minimum(np.maximum(q0, q1), 0) - r
    W = np.array([o + x * u + y * v for x, y in T])
    return Bentuk(fn, W.min(0) - tebal, W.max(0) + tebal)

def buat():
    m = Model('Ikan', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan_2', 'akar', (0, Y0, 0))
    m.tulang('badan_1', 'badan_2', (0, Y0, .045)); m.tulang('badan_3', 'badan_2', (0, Y0, -.066))
    m.tulang('ekor', 'badan_3', (0, Y0, -.12))
    for sn, s in SISI.items(): m.tulang('sirip_' + sn, 'badan_2', (s * .021, .041, .015))
    # badan: kepala, tengah, belakang, pangkal ekor (dilebur jadi satu lonjong)
    m.tambah(elips((0, Y0 + .002, .086), (.0235, .046, .068)), 'badan_1', 'badan', k=.02, lentur=.03)
    m.tambah(elips((0, Y0 + .001, .005), (.026, .053, .08)), 'badan_2', 'badan', k=.02, lentur=.035)
    m.tambah(elips((0, Y0, -.066), (.019, .038, .06)), 'badan_3', 'badan', k=.02, lentur=.03)
    m.tambah(kapsul((0, Y0, -.095), (0, Y0, -.133), .013, .006), 'ekor', 'badan', k=.012, lentur=.02)
    Z = (0, 0, -1.); Yv = (0, 1., 0)
    SIRIP = []
    def sirip(b, tl, **kw):
        SIRIP.append(b); m.tambah(b, tl, 'sirip', **kw)
    # sirip ekor bercabang (bidang y-z), sirip punggung, sirip dubur
    sirip(pelat((0, Y0, -.128), Z, Yv, [(0, .012), (.04, .056), (.056, .052), (.04, .008), (.034, 0),
                                            (.04, -.008), (.056, -.052), (.04, -.056), (0, -.012)], .0052, .012),
             'ekor', k=.008, lentur=.015)
    sirip(pelat((0, Y0, 0), Z, Yv, [(-.03, .038), (.0, .086), (.045, .084), (.075, .028), (.02, .04)], .0052, .01),
             'badan_2', k=.012, lentur=.03)
    sirip(pelat((0, Y0, 0), Z, Yv, [(.048, -.032), (.07, -.057), (.094, -.053), (.098, -.028)], .005, .008),
             'badan_3', k=.008, lentur=.02)
    # sirip perut kecil (sepasang) dan sirip dada pada tulangnya sendiri
    for sn, s in SISI.items():
        sirip(pelat((s * .012, .022, -.01), (s * .25, -.25, -1), Yv, [(0, .004), (.03, -.004), (.034, -.012), (.01, -.008)], .0046, .006),
                 'badan_2', k=.006, lentur=.012)
        sirip(pelat((s * .02, .041, .022), (s * .55, -.35, -1), (s * -.3, 1, 0), [(0, .006), (.036, .01), (.042, -.002), (.03, -.012), (0, -.006)], .0046, .008),
                 'sirip_' + sn, k=.006, lentur=.008)
    # cat: perut pucat, punggung gelap, garis insang, mulut, mata
    m.cat(daerah(lambda P: P[:, 1] - (.044 + .006 * np.sin(P[:, 2] * 40))), 'perut')
    m.cat(daerah(lambda P: np.maximum(np.maximum((.1 - .25 * np.maximum(-P[:, 2], 0)) - P[:, 1], P[:, 1] - .116),
                                      -.125 - P[:, 2])), 'punggung')
    for b in SIRIP: m.cat(daerah(lambda P, b=b: b.d(P) - .0012), 'sirip')
    m.cat(daerah(lambda P: np.maximum(np.abs(np.hypot(P[:, 2] - .095, (P[:, 1] - Y0) * .8) - .042) - .0022,
                                      np.maximum(np.maximum(.035 - P[:, 1], P[:, 1] - .1), P[:, 2] - .07))), 'garis')
    for s in (-1, 1):
        e = np.array((s * .0212, Y0 + .013, .112))
        m.cat(elips(e, (.0115, .0115, .0115)), 'putih')
        m.cat(elips(e + (s * .002, .0005, .0035), (.0068, .0068, .0068)), 'hitam')
        m.cat(elips(e + (s * .003, .0035, .0068), (.0021, .0021, .0021)), 'putih')
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - (Y0 - .006)) - .0016, (.142 - P[:, 2]))), 'garis')
    m.perhalus = 1
    return m

def diam(t, D=2.0):
    o = {'akar': (0, 0, 0, 0, .002 * (1 + gel(t, D)), 0),
         'badan_2': (0, .02 * gel(t, D), 0), 'badan_1': (0, -.015 * gel(t, D, 1, .4), 0),
         'badan_3': (0, .06 * gel(t, D, 1, -1.1), 0), 'ekor': (0, .12 * gel(t, D, 1, -2.2), 0)}
    for sn, s in SISI.items(): o['sirip_' + sn] = (0, s * .12 * gel(t, D, 2, (s + 1) * .8), s * .25 * gel(t, D, 2, (s + 1) * .8 + .6))
    return o

def berenang(t, D=.8):
    ph = 2 * np.pi * t / D
    o = {'akar': (0, 0, 0, .004 * np.sin(ph + .5), .003 * (1 + np.sin(2 * ph)), 0),
         'badan_2': (0, .07 * np.sin(ph), 0), 'badan_1': (0, -.06 * np.sin(ph + .5), 0),
         'badan_3': (0, .24 * np.sin(ph - 1.1), 0), 'ekor': (0, .42 * np.sin(ph - 2.2), 0)}
    for sn, s in SISI.items(): o['sirip_' + sn] = (0, s * .2 * np.sin(2 * ph), s * .3 * np.sin(2 * ph + .7))
    return o

def klip():
    return [('Berenang', .8, lambda t: gabung(berenang(t)), True), ('Diam', 2.0, lambda t: gabung(diam(t)), True)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'ikan.glb'), m, klip(), res=.001, segitiga=9000,
                    info={'nama': 'Ikan', 'versi': '2.0', 'kategori': 'hewan'}))
