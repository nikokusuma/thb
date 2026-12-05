"""Merpati v2.0 (halus): merpati batu abu-abu kebiruan, leher hijau mengilap, paruh gelap dengan cere putih,
mata jingga, kaki merah muda. Badan, dada, leher, kepala, paruh, ekor, sayap dan kaki = satu permukaan mulus.
Sayap dari elips pipih yang dilebur di bahu (dua tulang berantai); pada pose diam terlipat di sisi badan,
saat terbang terbentang dan mengepak. Dua garis gelap di sayap, ujung sayap dan ujung ekor gelap, leher hijau
dan mata dicat (rata, tanpa tonjolan).
Tulang lama tetap: akar, badan, leher, kepala, ekor, sayap_1_*, sayap_2_*, paha_*, kaki_* (+ betis_* untuk tumit).
Klip: Diam, Jalan (kepala mengangguk khas merpati), Mematuk, Terbang.  python3 burung_merpati.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial.transform import Rotation
from halus import *

BAHAN = {'badan': mat('#8e99aa', .8), 'kepala': mat('#7c8796', .8), 'leher': mat('#5a8b7e', .45),
         'leher2': mat('#7e6d94', .45), 'sayap': mat('#a3aebb', .8), 'ujung': mat('#3b404c', .8),
         'paruh': mat('#2e2e30', .5), 'cere': mat('#ece8df', .7), 'kaki': mat('#d06470', .55),
         'mata': mat('#f07a18', .3), 'hitam': mat('#0c0c0c', .2)}
SISI = {'kanan': -1, 'kiri': 1}
BAHU = np.array((.074, .192, .04)); SIKU = .188

def lipat(s, f=1.0):
    """Rotasi bahu: sayap terbentang (f=0) -> terlipat di sisi badan (f=1), lewat satu sumbu (mulus)."""
    span0 = np.array([s, 0., 0]); chord0 = np.array([0, 0, -1.]); n0 = np.cross(span0, chord0)
    span1 = np.array([-s * .01, -.1, -1.]); span1 /= np.linalg.norm(span1)
    chord1 = np.array([s * .12, -1, 0.]); chord1 -= (chord1 @ span1) * span1; chord1 /= np.linalg.norm(chord1)
    n1 = np.cross(span1, chord1)
    R = np.stack([span1, chord1, n1], 1) @ np.stack([span0, chord0, n0], 1).T
    rv = Rotation.from_matrix(R).as_rotvec() * f
    M = np.eye(4); M[:3, :3] = Rotation.from_rotvec(rv).as_matrix(); return M

LIPAT_UJUNG = (0, 0, .03)   # koreksi siku saat terlipat (ujung sayap sejajar ekor)

def peta_sayap(s):
    """Peta titik sayap terbentang -> terlipat. fin: bagian dalam (bahu), fout: bagian luar (lewat siku)."""
    S = np.array((s * BAHU[0], BAHU[1], BAHU[2])); El = np.array((s * SIKU, BAHU[1], BAHU[2]))
    Lm = lipat(s)[:3, :3]; C = E(LIPAT_UJUNG[0], s * LIPAT_UJUNG[1], s * LIPAT_UJUNG[2])[:3, :3]
    fin = lambda p: S + Lm @ (np.asarray(p, float) - S)
    fout = lambda p: S + Lm @ (El + C @ (np.asarray(p, float) - El) - S)
    return fin, fout, Lm, C

def ke_terbentang(P, bagian='dalam'):
    """Kebalikan peta_sayap untuk banyak titik (sisi dipilih dari tanda x): untuk mengecat pola sayap."""
    out = np.empty_like(P)
    for s in (-1, 1):
        k = (P[:, 0] * s) >= 0
        S = np.array((s * BAHU[0], BAHU[1], BAHU[2])); El = np.array((s * SIKU, BAHU[1], BAHU[2]))
        Lm = lipat(s)[:3, :3]; C = E(LIPAT_UJUNG[0], s * LIPAT_UJUNG[1], s * LIPAT_UJUNG[2])[:3, :3]
        q = S + (P[k] - S) @ Lm
        if bagian == 'luar': q = El + (q - El) @ C
        out[k] = q
    return out

def buat():
    m = Model('Merpati', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .152, 0))
    m.tulang('leher', 'badan', (0, .197, .082)); m.tulang('kepala', 'leher', (0, .261, .142))
    m.tulang('ekor', 'badan', (0, .166, -.128))
    for sn, s in SISI.items():
        m.tulang('sayap_1_' + sn, 'badan', (s * BAHU[0], BAHU[1], BAHU[2]))
        m.tulang('sayap_2_' + sn, 'sayap_1_' + sn, tuple(peta_sayap(s)[0]((s * SIKU, BAHU[1], BAHU[2]))))
        m.tulang('paha_' + sn, 'badan', (s * .034, .098, .04))
        m.tulang('betis_' + sn, 'paha_' + sn, (s * .035, .066, .044))
        m.tulang('kaki_' + sn, 'betis_' + sn, (s * .036, .014, .05))
    # badan (sedikit menukik ke depan-atas) + dada bulat
    m.tambah(elips((0, .158, -.025), (.078, .072, .135), rotx(-.18)), 'badan', 'badan', k=.03, lentur=.06)
    m.tambah(elips((0, .168, .055), (.072, .074, .074)), 'badan', 'badan', k=.035, lentur=.06)
    # leher + kepala bulat + paruh
    m.tambah(kapsul((0, .19, .085), (0, .248, .135), .044, .03), 'leher', 'kepala', k=.03, lentur=.04)
    m.tambah(elips((0, .27, .148), (.037, .038, .043)), 'kepala', 'kepala', k=.02, lentur=.03)
    m.tambah(kapsul((0, .263, .183), (0, .254, .218), .0085, .0025), 'kepala', 'paruh', k=.008, lentur=.015, prioritas=.002)
    # ekor kipas
    m.tambah(kapsul((0, .17, -.12), (0, .158, -.17), .04, .025), 'ekor', 'badan', k=.03, lentur=.04)
    m.tambah(elips((0, .152, -.205), (.05, .011, .075), rotx(-.22)), 'ekor', 'badan', k=.025, lentur=.04)
    # sayap: dibentuk terbentang lalu dilipat (rotasi kaku di bahu) sehingga pose ikat = sayap terlipat rapi
    # di sisi badan (tanpa lipatan kulit di bahu); saat terbang sayap dibuka lagi oleh tulangnya.
    for sn, s in SISI.items():
        fin, fout, Lm, C = peta_sayap(s)
        m.tambah(kapsul(fin((s * .072, BAHU[1] - .002, .034)), fin((s * .11, BAHU[1], .03)), .014, .011), 'sayap_1_' + sn, 'sayap', k=.02, lentur=.02)
        m.tambah(elips(fin((s * .16, BAHU[1], -.004)), (.072, .009, .05), Lm), 'sayap_1_' + sn, 'sayap', k=.008, lentur=.02)
        m.tambah(elips(fout((s * .265, BAHU[1], -.018)), (.075, .007, .042), Lm @ C), 'sayap_2_' + sn, 'sayap', k=.008, lentur=.03)
    # kaki pendek merah muda, jari menapak
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .034, .11, .035), (s * .035, .066, .044), .02, .011), 'paha_' + sn, 'badan', k=.02, lentur=.025)
        m.tambah(kapsul((s * .035, .07, .044), (s * .036, .016, .05), .0062, .0055), 'betis_' + sn, 'kaki', k=.006, lentur=.015, prioritas=.001)
        for dx, dz in ((-.016, .03), (0, .036), (.016, .03), (0, -.022)):
            a = np.array((s * .036, .014, .05)); b = a + (s * dx, -.0085, dz)
            m.tambah(kapsul(a, b, .0048, .0034), 'kaki_' + sn, 'kaki', k=.004, lentur=.01)
    m.kurang(kotak((0, -.05, 0), (2, .1, 2), .001), k=.001)
    # cat: leher hijau-ungu mengilap, cere, mata, garis sayap, ujung sayap dan ekor gelap
    ax = np.array((0, .19, .085)); bx = np.array((0, .25, .136)); dd = (bx - ax) / np.linalg.norm(bx - ax)
    def leher_fn(P, lo=0.0, hi=1.0):
        u = (P - ax) @ dd / np.linalg.norm(bx - ax)
        return np.maximum(np.maximum(lo - u, u - hi), np.abs(P[:, 0]) - .08)
    m.cat(daerah(lambda P: leher_fn(P, .08, .95)), 'leher')
    m.cat(daerah(lambda P: leher_fn(P, .08, .4)), 'leher2')
    m.cat(elips((0, .2665, .188), (.0095, .0062, .0115)), 'cere')
    for s in (-1, 1):
        e = np.array((s * .031, .278, .166))
        m.cat(elips(e, (.0095, .0095, .0095)), 'mata')
        m.cat(elips(e + (s * .002, 0, .001), (.0052, .0052, .0052)), 'hitam')
    def garis(P):
        Q = ke_terbentang(P, 'dalam'); ax_ = np.abs(Q[:, 0])
        v = np.minimum(np.abs(ax_ - .14), np.abs(ax_ - .175)) - .0085
        return np.maximum.reduce([v, Q[:, 2] - .03, -.06 - Q[:, 2], np.abs(Q[:, 1] - BAHU[1]) - .02, .1 - ax_])
    m.cat(daerah(garis), 'ujung')
    def ujung(P):
        Q = ke_terbentang(P, 'luar')
        return np.maximum.reduce([.262 - np.abs(Q[:, 0]) - .1 * Q[:, 2], np.abs(Q[:, 1] - BAHU[1]) - .02, P[:, 1] - .21])
    m.cat(daerah(ujung), 'ujung')
    m.cat(daerah(lambda P: np.maximum(P[:, 2] + .25, P[:, 1] - .19)), 'ujung')
    m.perhalus = 1
    return m

KAKI = ['kaki_kanan', 'kaki_kiri']

def sayap_lipat(o, napas=0.0):
    for sn, s in SISI.items():
        o['sayap_1_' + sn] = E(0, 0, s * napas)
    return o

def diam_sudut(t, D=3.0):
    return {'badan': (.02 * gel(t, D), 0, 0), 'leher': (.05 * gel(t, D, 1, .6), .12 * gel(t, D, 1, 1.2), 0),
            'kepala': (.06 * gel(t, D, 2), .35 * gel(t, D, 1, 1.6), .06 * gel(t, D, 1)), 'ekor': (.06 * gel(t, D, 2, 1), 0, 0)}

def diam(t, D=3.0):
    return sayap_lipat(gabung(diam_sudut(t, D)), .015 * gel(t, D))

def jalan(t, D=.6):
    o = {}
    for sn, ph0 in (('kanan', 0), ('kiri', np.pi)):
        ph = 2 * np.pi * t / D + ph0
        p = -.42 * np.sin(ph); b = .75 * lembut_pos(np.cos(ph + .3), .2) / 1.1
        o['paha_' + sn] = (p - .15 * b, 0, 0); o['betis_' + sn] = (b, 0, 0); o['kaki_' + sn] = (-(p + .85 * b), 0, 0)
    ph = 2 * np.pi * t / D
    # anggukan khas merpati: kepala maju lalu ditahan saat badan menyusul (dua kali per siklus)
    maju = np.sin(2 * ph) + .25 * np.sin(4 * ph)
    o.update({'badan': (.04 + .02 * np.sin(2 * ph), 0, .04 * np.sin(ph)),
              'leher': (.12 + .16 * maju, 0, 0, 0, 0, .012 * maju), 'kepala': (-.12 - .14 * maju, -.05 * np.sin(ph), 0),
              'ekor': (.08 * np.sin(2 * ph + 1), 0, .05 * np.sin(ph))})
    return sayap_lipat(gabung(o), .02 * np.sin(2 * ph))

def mematuk(t, D=1.2):
    """Ancang-ancang sebentar, mematuk biji di tanah depan kaki, lalu kembali tegak."""
    a = kunci(t, [(0, 0), (.22, 1), (.3, 1), (.42, 0), (D, 0)])
    b = kunci(t, [(0, 0), (.28, 0), (.44, 1), (.6, 1), (1.0, 0), (D, 0)])
    add = {'badan': (.55 * b, 0, 0), 'leher': (-.25 * a + .95 * b, 0, 0), 'kepala': (.2 * a + .25 * b, 0, 0),
           'ekor': (-.45 * b, 0, 0)}
    for sn in SISI: add['paha_' + sn] = (-.55 * b, 0, 0)
    return sayap_lipat(gabung(diam_sudut(0), add), 0.0)

def terbang(t, D=.45):
    ph = 2 * np.pi * t / D
    o = {}
    for sn in SISI:
        o['paha_' + sn] = (.9, 0, 0); o['betis_' + sn] = (.6, 0, 0); o['kaki_' + sn] = (.5, 0, 0)
    o.update({'badan': (.25 + .04 * np.sin(ph), 0, 0), 'leher': (-.2, 0, 0), 'kepala': (-.1 - .04 * np.sin(ph), 0, 0),
              'ekor': (-.12 + .1 * np.sin(ph - .8), 0, 0)})
    g = gabung(o)
    for sn, s in SISI.items():
        L = lipat(s); C = E(LIPAT_UJUNG[0], s * LIPAT_UJUNG[1], s * LIPAT_UJUNG[2])
        g['sayap_1_' + sn] = E(0, s * .12 * np.sin(ph + 1.2), s * (.15 + .75 * np.sin(ph))) @ L.T
        g['sayap_2_' + sn] = L @ E(0, s * (.2 + .08 * np.sin(ph + 1.6)), s * (.08 + .45 * np.sin(ph - 1.0))) @ C.T @ L.T
    g['_bebas'] = True; g['_angkat'] = .2 + .015 * np.sin(ph - 1.4)
    return g

def klip():
    return [('Diam', 3.0, diam, True), ('Jalan', .6, jalan, True), ('Mematuk', 1.2, mematuk, False), ('Terbang', .45, terbang, True)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'burung_merpati.glb'), m, klip(), res=.0018, segitiga=14000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Merpati', 'versi': '2.0', 'kategori': 'hewan'}))
