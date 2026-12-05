"""Elang v2.0 (halus): elang botak - badan cokelat tua, kepala dan leher putih, ekor kipas putih, paruh
kuning bengkok, kaki kuning bercakar hitam. Badan, leher, kepala, paruh, ekor, sayap (dengan bulu primer
yang terbuka seperti jari) dan kaki = satu permukaan mulus. Sayap dari elips pipih yang dilebur di bahu,
dua tulang berantai; pada pose diam sayap terlipat di sisi badan, saat terbang terbentang dan mengepak.
Mata kuning berpupil dan batas bulu putih dicat (rata, tanpa tonjolan).
Tulang lama tetap: akar, badan, leher, kepala, ekor, sayap_1_*, sayap_2_*, paha_*, kaki_*.
Klip: Diam, Terbang, Melayang.  python3 elang.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial.transform import Rotation
from halus import *

BAHAN = {'badan': mat('#50301a', .8), 'sayap': mat('#59382a', .8), 'ujung': mat('#301c18', .8),
         'putih': mat('#f2efe6', .8), 'paruh': mat('#f0b526', .45), 'kaki': mat('#f2b530', .55),
         'mata': mat('#f2c030', .3), 'hitam': mat('#101010', .2), 'cakar': mat('#1a1a1a', .4)}
SISI = {'kanan': -1, 'kiri': 1}
BAHU = np.array((.15, .40, .08)); SIKU = .53
TINGGI = 1.0   # sayap terbentang: bulu
TERBANG_Y = .47

def lipat(s, f=1.0):
    """Rotasi bahu: sayap terbentang (f=0) -> terlipat di sisi badan (f=1), lewat satu sumbu (mulus)."""
    span0 = np.array([s, 0., 0]); chord0 = np.array([0, 0, -1.]); n0 = np.cross(span0, chord0)
    span1 = np.array([s * .06, -.07, -1.]); span1 /= np.linalg.norm(span1)
    chord1 = np.array([-s * .15, -1, .1]); chord1 -= (chord1 @ span1) * span1; chord1 /= np.linalg.norm(chord1)
    n1 = np.cross(span1, chord1)
    R = np.stack([span1, chord1, n1], 1) @ np.stack([span0, chord0, n0], 1).T
    rv = Rotation.from_matrix(R).as_rotvec() * f
    M = np.eye(4); M[:3, :3] = Rotation.from_rotvec(rv).as_matrix(); return M

def buat():
    m = Model('Elang', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .33, 0))
    m.tulang('leher', 'badan', (0, .41, .18)); m.tulang('kepala', 'leher', (0, .53, .31))
    m.tulang('ekor', 'badan', (0, .35, -.26))
    for sn, s in SISI.items():
        m.tulang('sayap_1_' + sn, 'badan', (s * BAHU[0], BAHU[1], BAHU[2]))
        m.tulang('sayap_2_' + sn, 'sayap_1_' + sn, (s * SIKU, BAHU[1], BAHU[2]))
        m.tulang('paha_' + sn, 'badan', (s * .065, .23, .02)); m.tulang('kaki_' + sn, 'paha_' + sn, (s * .067, .035, .03))
    # badan miring (dada ke depan-atas), dada, leher, kepala
    m.tambah(elips((0, .33, -.01), (.125, .135, .25), rotx(-.42)), 'badan', 'badan', k=.05, lentur=.08)
    m.tambah(elips((0, .37, .1), (.105, .12, .12)), 'badan', 'badan', k=.06, lentur=.08)
    m.tambah(kapsul((0, .41, .15), (0, .5, .27), .078, .062), 'leher', 'putih', k=.05, lentur=.06)
    m.tambah(elips((0, .55, .31), (.068, .068, .09)), 'kepala', 'putih', k=.035, lentur=.05)
    # paruh bengkok
    m.tambah(kapsul((0, .548, .37), (0, .536, .44), .03, .019), 'kepala', 'paruh', k=.014, lentur=.03, prioritas=.004)
    m.tambah(kapsul((0, .536, .44), (0, .51, .465), .019, .005), 'kepala', 'paruh', k=.01, lentur=.02, prioritas=.004)
    # ekor kipas putih
    m.tambah(kapsul((0, .31, -.17), (0, .26, -.3), .075, .035), 'ekor', 'badan', k=.05, lentur=.06)
    m.tambah(elips((0, .265, -.35), (.085, .018, .18), rotx(-.52)), 'ekor', 'putih', k=.04, lentur=.06)
    # sayap terbentang (pose ikat), dilebur di bahu; bulu primer terbuka seperti jari
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .08, BAHU[1] - .005, .09), (s * .21, BAHU[1], .06), .042, .028), 'sayap_1_' + sn, 'sayap', k=.04, lentur=.05)
        m.tambah(elips((s * .36, BAHU[1], -.03), (.24, .02, .16)), 'sayap_1_' + sn, 'sayap', k=.04, lentur=.07)
        m.tambah(elips((s * .72, BAHU[1], -.03), (.26, .016, .14), roty(s * .06)), 'sayap_2_' + sn, 'sayap', k=.06, lentur=.08)
        for i, (dz, a) in enumerate(((.045, -.12), (.0, -.01), (-.045, .1), (-.085, .21))):
            c = np.array((s * (.92 + .015 * i), BAHU[1], -.03 + dz * 1.3))
            m.tambah(elips(c + (s * .07 * np.cos(a), 0, -.07 * np.sin(a)), (.1, .008, .024), roty(s * a)), 'sayap_2_' + sn, 'ujung', k=.035, lentur=.05)
    # kaki: "celana" bulu, tungkai kuning, jari menapak bercakar hitam
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .065, .27, .02), (s * .066, .14, .03), .048, .03), 'paha_' + sn, 'badan', k=.04, lentur=.05)
        m.tambah(kapsul((s * .066, .15, .03), (s * .067, .04, .03), .017, .015), 'kaki_' + sn, 'kaki', k=.012, lentur=.03, prioritas=.002)
        for dx, dz in ((-.03, .05), (0, .065), (.03, .05), (0, -.045)):
            a = np.array((s * .067, .035, .03)); b = a + (s * dx, -.021, dz)
            m.tambah(kapsul(a, b, .012, .009), 'kaki_' + sn, 'kaki', k=.008, lentur=.015)
            d = np.array((s * dx, 0, dz)); d /= np.linalg.norm(d)
            m.tambah(kapsul(b, b + d * .022 + (0, -.006, 0), .008, .0025), 'kaki_' + sn, 'cakar', k=.004, lentur=.01, prioritas=.002)
    m.kurang(kotak((0, -.05, 0), (3, .1, 3), .001), k=.001)
    # cat: batas tudung putih di pangkal leher, mata kuning berpupil
    m.cat(daerah(lambda P: np.maximum(np.maximum(.44 - (P[:, 1] + .3 * (P[:, 2] - .2)), .1 - P[:, 2]), P[:, 2] - .372)), 'putih')
    for s in (-1, 1):
        e = np.array((s * .061, .566, .345))
        m.cat(elips(e, (.0135, .0135, .0135)), 'mata')
        m.cat(elips(e + (s * .002, 0, .003), (.0068, .0068, .0068)), 'hitam')
        m.cat(daerah(lambda P, e=e: np.maximum(np.abs(P[:, 1] - (e[1] + .016 - 8 * (P[:, 2] - e[2]) ** 2)) - .0035,
                                                np.maximum(np.abs(P[:, 2] - e[2] - .004) - .02, -s * P[:, 0]))), 'badan')
    m.perhalus = 1
    return m

KAKI = ['kaki_kanan', 'kaki_kiri']

def sayap_lipat(o, napas=0.0):
    for sn, s in SISI.items():
        o['sayap_1_' + sn] = lipat(s, 1.0) @ E(0, 0, s * napas)
        o['sayap_2_' + sn] = E(0, s * .06, s * .3)
    return o

def diam(t, D=3.0):
    o = {'badan': (.015 * gel(t, D), 0, 0), 'leher': (.04 * gel(t, D, 1, .5), .1 * gel(t, D, 1, 1), 0),
         'kepala': (.05 * gel(t, D, 2), .3 * gel(t, D, 1, 1.4), .05 * gel(t, D, 1)), 'ekor': (.05 * gel(t, D, 2, 1), 0, 0)}
    return sayap_lipat(gabung(o), .012 * gel(t, D))

def kaki_lipat(o, a=1.2):
    for sn in SISI: o['paha_' + sn] = (a, 0, 0); o['kaki_' + sn] = (.6, 0, 0)
    return o

def terbang(t, D=.9):
    ph = 2 * np.pi * t / D
    o = kaki_lipat({'badan': (.38 + .04 * np.sin(ph), 0, 0), 'leher': (-.25, 0, 0), 'kepala': (-.12 - .04 * np.sin(ph), 0, 0),
                    'ekor': (-.15 + .08 * np.sin(ph - .8), 0, 0)})
    g = gabung(o)
    for sn, s in SISI.items():
        g['sayap_1_' + sn] = E(0, s * .1 * np.sin(ph + 1.2), s * (.1 + .62 * np.sin(ph)))
        g['sayap_2_' + sn] = E(0, s * .06 * np.sin(ph + 1.6), s * (.06 + .4 * np.sin(ph - 1.0)))
    g['_bebas'] = True; g['_angkat'] = TERBANG_Y + .03 * np.sin(ph - 1.4)
    return g

def melayang(t, D=3.0):
    ph = 2 * np.pi * t / D
    o = kaki_lipat({'akar': (0, .06 * np.sin(ph + .6), .2 * np.sin(ph), 0, 0, 0), 'badan': (.38, 0, 0), 'leher': (-.25, 0, 0),
                    'kepala': (-.12, -.18 * np.sin(ph + .3), .1 * np.sin(ph)), 'ekor': (-.15, .1 * np.sin(ph + .5), 0)})
    g = gabung(o)
    for sn, s in SISI.items():
        g['sayap_1_' + sn] = E(0, 0, s * (-.06 + .05 * np.sin(ph + s * .5)))
        g['sayap_2_' + sn] = E(0, 0, s * (.1 + .05 * np.sin(2 * ph + 1)))
    g['_bebas'] = True; g['_angkat'] = TERBANG_Y + .04 * np.sin(ph + 1)
    return g

def klip():
    return [('Diam', 3.0, diam, True), ('Terbang', .9, terbang, True), ('Melayang', 3.0, melayang, True)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'elang.glb'), m, klip(), res=.0045, segitiga=15000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Elang', 'versi': '2.0', 'kategori': 'hewan'}))
