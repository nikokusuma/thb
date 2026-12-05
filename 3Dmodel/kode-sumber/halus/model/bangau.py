"""Bangau v2.0 (halus): burung putih berkaki panjang. Badan, leher S, kepala, paruh kuning panjang, ekor dan
sayap = satu permukaan mulus (sayap dari elips pipih yang dilebur di bahu, dua tulang berantai; dalam pose
diam sayap terlipat rapi di sisi badan, saat terbang terbentang dan mengepak). Mata kuning dicat, ujung sayap
abu-abu, paha kuning dan kaki hitam dengan jari-jari menapak.
Tulang lama tetap: akar, badan, leher1, leher2, kepala, ekor, sayap_*, ujung_sayap_*, paha_*, betis_* (+ telapak_*).
Klip: Diam, Jalan, Terbang, Mematuk.  python3 bangau.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial.transform import Rotation
from halus import *

BAHAN = {'bulu': mat('#f5f5f2', .8), 'bulu2': mat('#d2d3cc', .8), 'paruh': mat('#e8a820', .5),
         'kaki': mat('#2a2a28', .6), 'mata': mat('#e8c830', .3), 'pupil': mat('#101010', .2)}
SISI = {'kanan': -1, 'kiri': 1}
BAHU_X, BAHU_Y, BAHU_Z = .083, .69, .06
PANJANG_DALAM = .18

def lipat(s, f=1.0):
    """Rotasi bahu: sayap terbentang (f=0) -> terlipat di sisi badan (f=1), lewat satu sumbu (mulus)."""
    span0 = np.array([s, 0., 0]); chord0 = np.array([0, 0, -1.]); n0 = np.cross(span0, chord0)
    span1 = np.array([s * .12, -.08, -1.]); span1 /= np.linalg.norm(span1)
    chord1 = np.array([-s * .04, -1, 0.]); chord1 -= (chord1 @ span1) * span1; chord1 /= np.linalg.norm(chord1)
    n1 = np.cross(span1, chord1)
    R = np.stack([span1, chord1, n1], 1) @ np.stack([span0, chord0, n0], 1).T
    rv = Rotation.from_matrix(R).as_rotvec() * f
    M = np.eye(4); M[:3, :3] = Rotation.from_rotvec(rv).as_matrix(); return M

def buat():
    m = Model('Bangau', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .62, 0))
    m.tulang('leher1', 'badan', (0, .68, .14)); m.tulang('leher2', 'leher1', (0, .82, .1)); m.tulang('kepala', 'leher2', (0, .96, .18))
    m.tulang('ekor', 'badan', (0, .64, -.18))
    for sn, s in SISI.items():
        m.tulang('sayap_' + sn, 'badan', (s * BAHU_X, BAHU_Y, BAHU_Z))
        m.tulang('ujung_sayap_' + sn, 'sayap_' + sn, (s * (BAHU_X + PANJANG_DALAM), BAHU_Y, BAHU_Z))
        m.tulang('paha_' + sn, 'badan', (s * .04, .58, -.01)); m.tulang('betis_' + sn, 'paha_' + sn, (s * .04, .3, 0))
        m.tulang('telapak_' + sn, 'betis_' + sn, (s * .04, .018, 0))
    # badan + dada
    m.tambah(elips((0, .63, -.01), (.078, .092, .2)), 'badan', 'bulu', k=.03, lentur=.06)
    m.tambah(elips((0, .63, .08), (.07, .08, .1)), 'badan', 'bulu', k=.04, lentur=.06)
    # ekor pipih
    m.tambah(elips((0, .64, -.25), (.055, .016, .1), rotx(-.18)), 'ekor', 'bulu', k=.03, lentur=.05)
    # leher S + kepala + paruh
    m.tambah(kapsul((0, .65, .15), (0, .68, .14), .042, .034), 'badan', 'bulu', k=.035, lentur=.05)
    m.tambah(kapsul((0, .68, .14), (0, .82, .1), .03, .022), 'leher1', 'bulu', k=.01, lentur=.05)
    m.tambah(kapsul((0, .82, .1), (0, .96, .18), .022, .019), 'leher2', 'bulu', k=.008, lentur=.04)
    m.tambah(elips((0, .968, .2), (.024, .026, .045)), 'kepala', 'bulu', k=.018, lentur=.03)
    m.tambah(kapsul((0, .963, .232), (0, .944, .43), .0125, .0015), 'kepala', 'paruh', k=.008, lentur=.02, prioritas=.002)
    # sayap (terbentang dalam pose ikat), menyatu di bahu
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .05, BAHU_Y - .005, .04), (s * (BAHU_X + .04), BAHU_Y, .02), .032, .02), 'sayap_' + sn, 'bulu', k=.03, lentur=.04)
        m.tambah(elips((s * (BAHU_X + .1), BAHU_Y, BAHU_Z - .068), (.11, .011, .07)), 'sayap_' + sn, 'bulu', k=.025, lentur=.05)
        m.tambah(elips((s * (BAHU_X + .27), BAHU_Y, BAHU_Z - .08), (.105, .008, .056), roty(s * .12)), 'ujung_sayap_' + sn, 'bulu2', k=.03, lentur=.06)
    # kaki: paha kuning, betis hitam, jari menapak
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .04, .6, -.01), (s * .04, .3, 0), .012, .0085), 'paha_' + sn, 'paruh', k=.02, lentur=.03)
        m.tambah(kapsul((s * .04, .3, 0), (s * .04, .018, 0), .008, .0068), 'betis_' + sn, 'kaki', k=.006, lentur=.02, prioritas=.001)
        for dx, dz in ((-.03, .06), (0, .085), (.03, .06), (0, -.045)):
            m.tambah(kapsul((s * .04, .018, 0), (s * .04 + dx, .0055, dz), .006, .0045), 'telapak_' + sn, 'kaki', k=.006, lentur=.012)
    m.kurang(kotak((0, -.05, 0), (2, .1, 2), .001), k=.001)
    # mata kuning berpupil
    for s in (-1, 1):
        e = np.array((s * .0225, .981, .214))
        m.cat(elips(e, (.0065, .0085, .0085)), 'mata')
        m.cat(elips(e + (s * .002, 0, .001), (.0045, .0045, .0045)), 'pupil')
    m.perhalus = 1
    return m

KAKI = ['telapak_kanan', 'telapak_kiri']

def sayap_lipat(o, napas=0.0):
    for sn, s in SISI.items():
        o['sayap_' + sn] = lipat(s, 1.0) @ E(0, 0, s * napas)
    return o

def diam_sudut(t, D=3.0):
    return {'badan': (.015 * gel(t, D), 0, 0), 'leher1': (.04 * gel(t, D), 0, 0), 'leher2': (-.05 * gel(t, D, 1, .5), 0, 0),
            'kepala': (.05 * gel(t, D, 2), .18 * gel(t, D, 1, 1), 0), 'ekor': (.05 * gel(t, D, 2), 0, 0)}

def diam(t, D=3.0):
    return sayap_lipat(gabung(diam_sudut(t, D)), .01 * gel(t, D))

def jalan(t, D=2.0):
    o = {}
    for sn, ph0 in (('kanan', 0), ('kiri', np.pi)):
        ph = 2 * np.pi * t / D + ph0
        p = -.38 * np.sin(ph); b = .7 * lembut_pos(np.cos(ph + .3), .2) / 1.1
        o['paha_' + sn] = (p - .1 * b, 0, 0); o['betis_' + sn] = (b, 0, 0); o['telapak_' + sn] = (-(p + .9 * b), 0, 0)
    ph = 2 * np.pi * t / D
    o.update({'badan': (.03 + .02 * np.sin(2 * ph), 0, .03 * np.sin(ph)),
              'leher1': (.1 * np.sin(2 * ph + .5), 0, 0), 'leher2': (-.12 * np.sin(2 * ph + .5), 0, 0),
              'kepala': (.03 * np.sin(2 * ph), -.04 * np.sin(ph), 0), 'ekor': (.06 * np.sin(2 * ph + 1), 0, 0)})
    return sayap_lipat(gabung(o), .015 * np.sin(2 * ph))

def terbang(t, D=.8):
    ph = 2 * np.pi * t / D
    o = {}
    for sn, s in SISI.items():
        o['paha_' + sn] = (1.15, 0, 0); o['betis_' + sn] = (.25, 0, 0); o['telapak_' + sn] = (.6, 0, 0)
    o.update({'akar': (0, 0, 0, 0, .03 * np.sin(ph - 1.2), 0), 'badan': (-.08 + .03 * np.sin(ph), 0, 0),
              'leher1': (.55, 0, 0), 'leher2': (-.45, 0, 0), 'kepala': (-.1 - .03 * np.sin(ph), 0, 0), 'ekor': (.08 * np.sin(ph - .8), 0, 0)})
    g = gabung(o)
    for sn, s in SISI.items():
        g['sayap_' + sn] = E(0, s * .08 * np.sin(ph + 1.2), s * (.12 + .6 * np.sin(ph)))
        g['ujung_sayap_' + sn] = E(0, 0, s * (.08 + .4 * np.sin(ph - 1.1)))
    g['_bebas'] = True
    return g

def mematuk(t, D=1.6):
    """Leher ditarik sedikit (ancang-ancang), mematuk cepat ke tanah di depan kaki, lalu kembali tegak."""
    a = kunci(t, [(0, 0), (.35, 1), (.45, 1), (.62, 0), (D, 0)])
    b = kunci(t, [(0, 0), (.42, 0), (.62, 1), (.85, 1), (1.4, 0), (D, 0)])
    add = {'badan': (.6 * b, 0, 0), 'leher1': (-.2 * a + 1.15 * b, 0, 0), 'leher2': (.35 * a + .15 * b, 0, 0),
           'kepala': (.15 * a - .15 * b, 0, 0), 'ekor': (-.25 * b, 0, 0)}
    for sn in SISI: add['paha_' + sn] = (-.6 * b, 0, 0)
    return sayap_lipat(gabung(diam_sudut(0), add), 0.0)

def klip():
    return [('Diam', 3.0, diam, True), ('Jalan', 2.0, jalan, True), ('Terbang', .8, terbang, True), ('Mematuk', 1.6, mematuk, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'bangau.glb'), m, klip(), res=.0032, segitiga=14000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Bangau', 'versi': '2.0', 'kategori': 'hewan'}))
