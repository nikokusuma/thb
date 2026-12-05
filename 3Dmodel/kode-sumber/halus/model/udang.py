"""Udang v2.0 (halus): kepala-dada (karapas) jingga dengan cucuk (rostrum) runcing, mata bertangkai hitam,
perut 4 ruas melengkung dengan garis ruas lebih gelap (cat), perut bawah pucat, kipas ekor, kaki jalan dan
kaki renang ramping yang menyatu mulus dengan badan, sungut panjang melengkung ke belakang.
Tulang lama tetap: akar, dada, perut_1-4, ekor, antena_kanan/kiri, kaki_kanan/kiri.
Klip: Diam, Berenang, Melesat.  python3 udang.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'kulit': mat('#f08a60', .45), 'kulit2': mat('#d8603a', .45), 'perut': mat('#fbc8a8', .5),
         'mata': mat('#101010', .2), 'kilau': mat('#ffffff', .3), 'antena': mat('#e87848', .5)}
SISI = {'kanan': -1, 'kiri': 1}
YS = [.105, .1, .088, .072]; ZS = [-.04, -.09, -.13, -.16]
# ruas perut: pusat & jari-jari
RUAS = [((0, .104, -.035), (.031, .031, .038)), ((0, .097, -.08), (.028, .028, .033)),
        ((0, .086, -.118), (.024, .024, .029)), ((0, .072, -.15), (.019, .019, .025))]

def buat():
    m = Model('Udang', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('dada', 'akar', (0, .1, .03))
    prev = 'dada'
    for i in range(4): m.tulang('perut_%d' % (i + 1), prev, (0, YS[i], ZS[i])); prev = 'perut_%d' % (i + 1)
    m.tulang('ekor', prev, (0, .05, -.185))
    for sn, s in SISI.items():
        m.tulang('antena_' + sn, 'dada', (s * .012, .12, .1)); m.tulang('kaki_' + sn, 'dada', (s * .02, .085, .03))
    # karapas + cucuk
    m.tambah(elips((0, .105, .045), (.033, .034, .068)), 'dada', 'kulit', k=.01, lentur=.03)
    m.tambah(kapsul((0, .121, .095), (0, .134, .178), .009, .0014), 'dada', 'kulit2', k=.008, lentur=.02)
    for s in (-1, 1):   # tangkai mata + bola mata
        m.tambah(kapsul((s * .012, .118, .09), (s * .025, .125, .113), .0042, .0045), 'dada', 'kulit', k=.004, lentur=.01)
        m.tambah(elips((s * .0275, .1265, .118), (.0072, .0072, .0072)), 'dada', 'kulit', k=.003, lentur=.01)
    # perut beruas: elips yang dilebur dengan k kecil -> lekuk ruas lembut
    for i, (c, r) in enumerate(RUAS):
        m.tambah(elips(c, r), 'perut_%d' % (i + 1), 'kulit', k=.009, lentur=.025)
    m.tambah(kapsul((0, .066, -.163), (0, .054, -.19), .012, .0065), 'perut_4', 'kulit', k=.006, lentur=.015)
    # kipas ekor: telson + 2 uropod (pipih)
    m.tambah(elips((0, .051, -.215), (.008, .0034, .032), rotx(-.12)), 'ekor', 'kulit2', k=.004, lentur=.012)
    for s in (-1, 1):
        m.tambah(elips((s * .014, .052, -.208), (.0105, .003, .03), roty(s * .38) @ rotx(-.12)), 'ekor', 'kulit2', k=.004, lentur=.012)
    # kaki jalan (4 pasang, menekuk) & kaki renang di bawah tiap ruas perut
    for sn, s in SISI.items():
        for kk in range(4):
            z = .075 - kk * .022
            a = np.array((s * .012, .079, z)); b = np.array((s * .033, .058, z + .008)); c = np.array((s * .039, .031, z + .024))
            m.tambah(kapsul(a, b, .0036, .0028), 'kaki_' + sn, 'perut', k=.003, lentur=.008)
            m.tambah(kapsul(b, c, .0028, .0017), 'kaki_' + sn, 'perut', k=.0015, lentur=.006)
        for i, (c, r) in enumerate(RUAS):
            a = np.array((s * .01, c[1] - r[1] * .78, c[2])); b = a + (s * .008, -.024, -.012)
            m.tambah(kapsul(a, b, .0028, .0016), 'perut_%d' % (i + 1), 'perut', k=.0025, lentur=.008)
    # perut bawah pucat, garis ruas gelap, mata hitam + kilau
    def bawah(P):
        z = P[:, 2]
        yc = np.interp(-z, [-.1, .04, .08, .12, .16, .2], [.1, .104, .097, .086, .072, .055])
        return np.maximum(P[:, 1] - (yc - .017), z - .1)
    m.cat(daerah(bawah), 'perut')
    for i, (c, r) in enumerate(RUAS):
        z0 = c[2] + r[2] * .62
        m.cat(daerah(lambda P, z0=z0, c=c, r=r: np.maximum(np.abs(P[:, 2] - z0) - .0028, (c[1] - r[1] * .35) - P[:, 1])), 'kulit2')
    for s in (-1, 1):
        e = np.array((s * .0275, .1265, .118))
        m.cat(elips(e, (.0082, .0082, .0082)), 'mata')
        m.cat(elips(e + (s * .003, .004, .004), (.0028, .0028, .0028)), 'kilau')
    # sungut panjang (kaku tipis) + sungut kecil
    for sn, s in SISI.items():
        an = Bagian(BAHAN, res=.0006, segitiga=1600); an.perhalus = 0
        pts = [(s * .012, .12, .1), (s * .026, .132, .14), (s * .045, .148, .17), (s * .062, .158, .14),
               (s * .072, .163, .07), (s * .078, .165, .0), (s * .082, .163, -.07)]
        for j in range(len(pts) - 1):
            r0 = .0022 - .00022 * j; r1 = .0022 - .00022 * (j + 1)
            an.tambah(kapsul(pts[j], pts[j + 1], r0, r1), None, 'antena', k=.0008)
        an.tambah(kapsul((s * .008, .118, .104), (s * .016, .128, .15), .0016, .0011), None, 'antena', k=.0008)
        an.tambah(kapsul((s * .016, .128, .15), (s * .02, .13, .17), .0011, .0008), None, 'antena', k=.0008)
        m.pasang(an, 'antena_' + sn)
    m.kurang(kotak((0, -.05, 0), (1, .1, 1), .001), k=.001)
    m.perhalus = 1
    return m

def diam(t, D=2.0):
    o = {'akar': (0, 0, 0, 0, .003 * gel(t, D), 0),
         'antena_kanan': (.08 * gel(t, D, 2), .12 * gel(t, D), 0), 'antena_kiri': (.08 * gel(t, D, 2, 1), -.12 * gel(t, D, 1, 1), 0),
         'kaki_kanan': (.12 * gel(t, D, 2), 0, 0), 'kaki_kiri': (.12 * gel(t, D, 2, np.pi), 0, 0)}
    for i in range(4): o['perut_%d' % (i + 1)] = (-.025 * gel(t, D, 1, -.5 * i), 0, 0)
    o['ekor'] = (-.06 * gel(t, D, 1, -2.2), 0, 0)
    return o

def berenang(t, D=1.0):
    o = {'akar': (.03 * gel(t, D, 1, 1), 0, 0, 0, .008 * gel(t, D, 1, 1), 0),
         'antena_kanan': (.18 + .06 * gel(t, D, 1), .1 * gel(t, D, 1), 0), 'antena_kiri': (.18 + .06 * gel(t, D, 1, .5), -.1 * gel(t, D, 1, .5), 0),
         'kaki_kanan': (.4 * gel(t, D, 3), 0, 0), 'kaki_kiri': (.4 * gel(t, D, 3, .6), 0, 0)}
    for i in range(4): o['perut_%d' % (i + 1)] = (-.06 - .1 * gel(t, D, 1, -.6 * (i + 1)), 0, 0)
    o['ekor'] = (-.2 * gel(t, D, 1, -3.2), 0, 0)
    return gabung(o)

def melesat(t, D=1.2):
    """Kibasan ekor cepat ke bawah sehingga udang melesat mundur, lalu kembali tenang ke pose Diam."""
    c = kunci(t, [(0, 0), (.15, -.15), (.36, 1), (.52, 1), (.95, 0), (D, 0)])
    g = kunci(t, [(0, 0), (.3, 0), (.5, 1), (.8, .6), (1.1, 0), (D, 0)])
    add = {'akar': (-.12 * c, 0, 0, 0, .05 * c + .012 * g, -.07 * g),
           'antena_kanan': (.4 * g, .15 * g, 0), 'antena_kiri': (.4 * g, -.15 * g, 0),
           'kaki_kanan': (-.5 * c, 0, 0), 'kaki_kiri': (-.5 * c, 0, 0), 'ekor': (-.6 * c, 0, 0)}
    for i in range(4): add['perut_%d' % (i + 1)] = (-.42 * c, 0, 0)
    return gabung(diam(0), add)

def klip():
    return [('Diam', 2.0, lambda t: gabung(diam(t)), True), ('Berenang', 1.0, berenang, True), ('Melesat', 1.2, melesat, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'udang.glb'), m, klip(), res=.0011, segitiga=7000,
                    info={'nama': 'Udang', 'versi': '2.0', 'kategori': 'hewan'}))
