"""Harimau v2.0 (halus): harimau Sumatra jingga dengan belang hitam (cat), perut dan pipi putih,
pipi berjumbai, telinga bulat berbintik putih, ekor bercincin berujung hitam, mata kuning.
Rahang bawah terpisah oleh celah mulut (membuka saat mengaum).
Tulang: akar, pinggul, badan, leher, kepala, rahang, ekor1-3, paha_/betis_/kaki_ x depan/belakang x kanan/kiri.
Klip: Diam, Jalan, Mengaum.
python3 harimau.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'bulu': mat('#e07f26', .78), 'belang': mat('#1b1411', .8), 'perut': mat('#f6ecd8', .82),
         'hidung': mat('#c9777a', .55), 'mata': mat('#e9b81e', .3), 'pupil': mat('#050505', .3),
         'kilau': mat('#ffffff', .3), 'mulut': mat('#7a2f3a', .6), 'gigi': mat('#f4f0e4', .45), 'cakar': mat('#f1dcb4', .65)}

def belang(sumbu, jarak, lebar, gelombang, f):
    """Belang dengan lebar berubah halus: f(P) dalam 0..1 (0 = belang menghilang)."""
    def fn(P):
        u = P[:, sumbu] + gelombang * np.sin(P[:, 1] * 9 + P[:, 0] * 4) * np.cos(P[:, 2] * 5)
        dist = np.abs(((u / jarak + .5) % 1.0) - .5) * jarak
        ff = f(P); w = np.where(ff > .3, lebar * (.4 + .6 * np.sqrt(np.clip((ff - .3) / .5, 0, 1))), 0.0)
        return dist - w / 2
    return daerah(fn)

KAKI_TITIK = {}
for _sn, _s in SISI.items():
    KAKI_TITIK['depan_' + _sn] = [(_s * .15, .66, .3), (_s * .15, .37, .33), (_s * .15, .11, .31), (_s * .15, 0, .35)]
    KAKI_TITIK['belakang_' + _sn] = [(_s * .16, .72, -.4), (_s * .16, .42, -.3), (_s * .16, .18, -.46), (_s * .16, 0, -.42)]
EKOR = [(0, .8, -.66), (0, .64, -.88), (0, .42, -.98), (0, .22, -.98)]
Y_MULUT = .81

def buat():
    m = Model('Harimau', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .74, -.32))
    m.tulang('badan', 'pinggul', (0, .8, .2))
    m.tulang('leher', 'badan', (0, .84, .4))
    m.tulang('kepala', 'leher', (0, .9, .6))
    m.tulang('rahang', 'kepala', (0, Y_MULUT, .72))
    m.tulang('ekor1', 'pinggul', EKOR[0]); m.tulang('ekor2', 'ekor1', EKOR[1]); m.tulang('ekor3', 'ekor2', EKOR[2])
    # badan: dada dalam, pinggang ramping, pinggul berotot
    m.tambah(elips((0, .8, .2), (.23, .27, .34)), 'badan', 'bulu', k=.1, lentur=.18)
    m.tambah(elips((0, .77, -.04), (.2, .23, .33)), 'badan', 'bulu', k=.12, lentur=.2)
    m.tambah(elips((0, .78, -.34), (.215, .25, .31)), 'pinggul', 'bulu', k=.1, lentur=.18)
    m.tambah(kapsul((0, .82, .32), (0, .88, .55), .16, .135), 'leher', 'bulu', k=.06, lentur=.12)
    # kepala: tengkorak lebar, moncong putih, pipi berjumbai
    m.tambah(elips((0, .91, .67), (.135, .12, .125)), 'kepala', 'bulu', k=.04, lentur=.06)
    m.tambah(elips((0, .858, .8), (.09, .066, .08)), 'kepala', 'perut', k=.045, lentur=.04)
    m.tambah(kapsul((0, .915, .7), (0, .885, .82), .052, .042), 'kepala', 'bulu', k=.04, lentur=.04)
    for s in (-1, 1):
        m.tambah(elips((s * .05, .846, .82), (.047, .04, .046)), 'kepala', 'perut', k=.03, lentur=.03)    # pipi kumis
        m.tambah(elips((s * .112, .85, .65), (.036, .056, .06), roty(s * .45)), 'kepala', 'bulu', k=.05, lentur=.05)
        m.cat(elips((s * .124, .83, .665), (.03, .042, .052), roty(s * .45)), 'perut')   # jumbai pipi
        R = rotz(-s * .3)
        m.tambah(elips((s * .092, 1.015, .62), (.045, .042, .022), R), 'kepala', 'bulu', k=.025, lentur=.04)  # telinga
        m.cat(elips((s * .092, 1.012, .596), (.047, .044, .02), R), 'belang')                           # punggung telinga gelap
        m.cat(elips((s * .092, 1.015, .64), (.026, .024, .012), R), 'perut')                            # bintik putih depan
    m.tambah(kapsul((0, .797, .73), (0, .795, .83), .046, .037), 'rahang', 'perut', k=.02, lentur=.012)
    m.kurang(kotak((0, Y_MULUT, .84), (.22, .007, .2), .0025), k=.003)
    # ekor berantai
    jr = [.04, .032, .028, .026]
    for i, nm in enumerate(['ekor1', 'ekor2', 'ekor3']):
        m.tambah(kapsul(EKOR[i], EKOR[i + 1], jr[i], jr[i + 1]), nm, 'bulu', k=.02 if i else .05, lentur=.07)
    m.tambah(elips((0, .19, -.98), (.034, .075, .034)), 'ekor3', 'bulu', k=.03, lentur=.04)
    # kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, KAKI_TITIK['depan_' + sn], [.11, .072, .056, .052], 'badan', 'bulu', 'bulu', (.068, .045, .082), k_lebur=.04)
        kaki_hewan(m, 'belakang', sn, KAKI_TITIK['belakang_' + sn], [.13, .076, .054, .05], 'pinggul', 'bulu', 'bulu', (.066, .045, .08), k_lebur=.04)
    m.kurang(kotak((0, -.2, 0), (3, .4, 3), .001), k=.005)
    # ---- cat
    # perut, dada dan sisi dalam kaki putih (batas lengkung halus)
    m.cat(elips((0, .47, -.06), (.115, .2, .5)), 'perut')
    m.cat(elips((0, .6, .34), (.15, .2, .13)), 'perut')                       # dada
    # belang badan: pita tegak, menebal di punggung dan menipis ke arah perut, bergelombang
    def f_badan(P):
        return ss((P[:, 1] - .6 - .03 * np.sin(P[:, 2] * 21)) / .16) * ss((P[:, 2] + .92) / .1) * ss((.5 - P[:, 2]) / .08)
    m.cat(belang(2, .13, .05, .04, f_badan), 'belang')
    # belang kaki (melintang), hanya sisi luar
    def f_kaki(P):
        dk = np.minimum(np.abs(P[:, 2] - .32) - .1, np.abs(P[:, 2] + .42) - .16)
        return ss(-dk / .03) * ss((.52 - P[:, 1]) / .05) * ss((P[:, 1] - .26) / .06) * ss((np.abs(P[:, 0]) - .1) / .06)
    m.cat(belang(1, .085, .03, .0, f_kaki), 'belang')
    # ekor: cincin dan ujung hitam
    jalur_ekor = tabung_jalur(EKOR + [(0, .19, -.98)], 0.0)
    def f_ekor(P):
        return ss((.058 - jalur_ekor.d(P)) / .01) * ss((.7 - P[:, 1]) / .04) * ss((P[:, 1] - .2) / .05)
    m.cat(belang(1, .1, .05, .0, f_ekor), 'belang')
    m.cat(daerah(lambda P: np.maximum(P[:, 1] - .27, P[:, 2] + .72)), 'belang')    # ujung ekor
    # wajah: belang dahi dan pipi, hidung, mulut, mata
    for s in (-1, 1):
        for i in range(3):                                      # dahi
            x = s * (.02 + .028 * i)
            m.cat(kapsul((x, .985 - .004 * i, .7 - .015 * i), (x * 1.12, .94 - .004 * i, .735 - .01 * i), .0075, .005), 'belang')
        for i in range(2):                                      # pipi
            y = .87 - .035 * i
            m.cat(kapsul((s * .115, y + .01, .74), (s * .145, y - .008, .7), .0085, .0055), 'belang')
            m.cat(kapsul((s * .13, y - .02, .66), (s * .165, y - .03, .6), .008, .005), 'belang')
        e = np.array([s * .066, .942, .775])
        m.cat(elips(e, (.034, .025, .026)), 'belang')
        m.cat(elips(e, (.027, .02, .024)), 'mata')
        m.cat(elips(e + (s * .002, 0, 0), (.0085, .016, .024)), 'pupil')
        m.cat(elips(e + (s * .007, .009, .004), (.006, .005, .02)), 'kilau')
        m.cat(elips((s * .066, .975, .775), (.032, .008, .02)), 'perut')                              # alis putih
    for s in (-1, 1):                                          # bintik kumis di moncong
        for i, (dx, dy) in enumerate([(.03, .0), (.05, -.012), (.022, -.016), (.042, .014)]):
            m.cat(elips((s * dx, .862 + dy, .838 - .012 * i + .01), .0042), 'belang')
    m.cat(elips((0, .895, .868), (.04, .026, .028)), 'hidung')
    m.cat(kapsul((0, .882, .876), (0, .86, .878), .006), 'belang')
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - Y_MULUT) - .0042, .735 - P[:, 2])), 'mulut')
    m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 1] - Y_MULUT) - .005, .0032 - np.abs(P[:, 1] - Y_MULUT), .85 - P[:, 2]])), 'gigi')
    # telapak krem
    for n, t in KAKI_TITIK.items():
        p = np.array(t[3])
        m.cat(elips(p + (0, .012, .085), (.065, .03, .036)), 'cakar')
    m.perhalus = 1
    return m

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']

def diam(t, D=3.0):
    return {'badan': (.012 * gel(t, D), 0, 0), 'leher': (.02 * gel(t, D, 1, .5), .05 * gel(t, D, 1, 1), 0),
            'kepala': (.04 * gel(t, D, 2, .3), .15 * gel(t, D, 1, .5), .02 * gel(t, D, 1, 1)), 'rahang': (.02 + .01 * gel(t, D, 2), 0, 0),
            'ekor1': (.05 * gel(t, D, 2), 0, .12 * gel(t, D)), 'ekor2': (.05 * gel(t, D, 2, .4), 0, .2 * gel(t, D, 1, .9)),
            'ekor3': (.1 * gel(t, D, 2, .8), 0, .3 * gel(t, D, 1, 1.6))}

def jalan(t, D=1.5):
    kk = kaki_list(m_ref[0])
    o = pose_jalan4(t, D, kk, .32, 'langkah', .95)
    ext = {'badan': (.01 * gel(t, D, 2), .03 * gel(t, D), .02 * gel(t, D)), 'pinggul': (0, -.03 * gel(t, D), .02 * gel(t, D, 1, .5)),
           'kepala': (.05 * gel(t, D, 2, 1), -.04 * gel(t, D), 0), 'leher': (.06 + .03 * gel(t, D, 2, .6), 0, 0),
           'ekor1': (.1, 0, .2 * gel(t, D)), 'ekor2': (.05, 0, .3 * gel(t, D, 1, -.7)), 'ekor3': (.1, 0, .35 * gel(t, D, 1, -1.4))}
    return gabung(o, ext)

def mengaum(t, D=2.6):
    e = amplop(t, D, .5, .6)
    aum = ss((t - .4) / .3) * ss((D - .6 - t) / .35)
    get = .025 * np.sin(2 * np.pi * 7 * t) * aum
    add = {'badan': (-.06 * e, 0, 0, 0, .01 * e, 0), 'leher': (-.25 * e, 0, 0), 'kepala': (-.3 * e + get, 0, 0),
           'rahang': (.55 * aum, 0, 0), 'ekor1': (-.2 * e, 0, 0), 'ekor2': (.2 * e, 0, 0),
           'paha_depan_kanan': (-.12 * e, 0, 0), 'paha_depan_kiri': (-.12 * e, 0, 0),
           'betis_depan_kanan': (.1 * e, 0, 0), 'betis_depan_kiri': (.1 * e, 0, 0)}
    return gabung(diam(t * 3.0 / D), add)

m_ref = [None]
def klip():
    return [('Diam', 3.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.5, jalan, True), ('Mengaum', 2.6, mengaum, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat(); m_ref[0] = m
    print(tulis_glb(os.path.join(out, 'harimau.glb'), m, klip(), res=.005, segitiga=7000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Harimau', 'versi': '2.0', 'kategori': 'hewan'}))
