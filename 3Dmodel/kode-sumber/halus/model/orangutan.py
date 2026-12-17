"""Orangutan v2.0 (halus): orangutan kartun berbulu oranye kemerahan dengan lengan sangat panjang, kaki belakang pendek,
wajah cokelat muda berhidung-moncong (dicat), alis, mata, dan mulut (cat), serta rumbai bulu panjang di lengan dan badan.
Seluruh badan, leher, kepala, dan keempat anggota gerak = satu permukaan mulus.
Tulang: akar, badan, leher, kepala, rahang, paha/betis/kaki x (depan, belakang) x (kanan, kiri).
Klip: Diam (bernapas, menoleh, rahang bergerak pelan), Jalan (berjalan bertumpu pada empat anggota gerak),
Melambai (berdiri tiga kaki, lengan kanan terangkat dan melambai).
python3 orangutan.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'bulu': mat('#c4571c', .8), 'bulu2': mat('#b64c19', .8), 'perut': mat('#d9925a', .8), 'wajah': mat('#c88f69', .65),
         'moncong': mat('#e6c29e', .65), 'kulit': mat('#4d352b', .7), 'mata': mat('#1a1514', .3), 'putih': mat('#ffffff', .4),
         'hidung': mat('#3a2620', .6), 'mulut': mat('#7c3a32', .6), 'alis': mat('#6a2f12', .7)}

HC = np.array([0, .89, .58])          # pusat kepala
Y_PERGELANGAN = .15


def buat():
    m = Model('Orangutan', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .74, 0))
    m.tulang('leher', 'badan', (0, .88, .40)); m.tulang('kepala', 'leher', (0, .88, .52))
    m.tulang('rahang', 'kepala', (0, .80, .64))
    # ---- badan: beberapa elipsoid dilebur besar -> satu bentuk mulus
    m.tambah(elips((0, .84, .22), (.29, .27, .30)), 'badan', 'bulu', k=.1, lentur=.18)           # dada
    m.tambah(elips((0, .70, -.06), (.30, .27, .34)), 'badan', 'bulu', k=.12, lentur=.18)          # perut
    m.tambah(elips((0, .62, -.30), (.25, .22, .24)), 'badan', 'bulu', k=.12, lentur=.18)          # pinggul
    for s in (-1, 1):
        m.tambah(elips((s * .21, .95, .24), (.13, .12, .16)), 'badan', 'bulu', k=.08, lentur=.12)  # punuk bahu
    m.tambah(kapsul((0, .86, .36), (0, .9, .5), .15, .13), 'leher', 'bulu', k=.08, lentur=.14)    # leher tebal
    # ---- kepala
    m.tambah(elips(HC, (.17, .18, .17)), 'kepala', 'bulu', k=.05, lentur=.08)
    m.tambah(elips(HC + (0, .1, -.05), (.18, .12, .16)), 'kepala', 'bulu', k=.05, lentur=.08)      # jambul
    m.tambah(elips(HC + (0, -.1, .15), (.095, .08, .085)), 'kepala', 'moncong', k=.04, lentur=.06, prioritas=.01)   # moncong
    for s in (-1, 1):
        m.tambah(elips(HC + (s * .17, -.02, -.07), (.03, .048, .028)), 'kepala', 'wajah', k=.02, lentur=.04)       # telinga
        m.tambah(elips(HC + (s * .13, -.07, .06), (.06, .075, .075)), 'kepala', 'bulu2', k=.04, lentur=.06)        # rumbai pipi
    m.tambah(elips(HC + (0, -.145, .14), (.072, .036, .07)), 'rahang', 'moncong', k=.012, lentur=.03, prioritas=.012)  # rahang bawah
    # ---- anggota gerak
    for sn, s in SISI.items():
        sh = np.array([s * .24, .88, .24]); el = np.array([s * .29, .50, .33]); wr = np.array([s * .30, Y_PERGELANGAN, .42]); tp = np.array([s * .30, 0, .45])
        kaki_hewan(m, 'depan', sn, [sh, el, wr, tp], [.085, .062, .05, .045], 'badan', 'bulu', 'kulit', (.055, .04, .08), k_lebur=.05)
        hp = np.array([s * .17, .56, -.30]); kn = np.array([s * .25, .32, -.15]); an = np.array([s * .23, Y_PERGELANGAN, -.30]); tt = np.array([s * .23, 0, -.25])
        kaki_hewan(m, 'belakang', sn, [hp, kn, an, tt], [.1, .07, .052, .047], 'badan', 'bulu', 'kulit', (.055, .04, .08), k_lebur=.05)
        # rumbai bulu panjang di belakang lengan (dua tona)
        m.tambah(kapsul(sh + (s * .05, -.04, -.07), el + (s * .07, -.02, -.07), .075, .06), 'paha_depan_' + sn, 'bulu2', k=.05, lentur=.12, prioritas=-.004)
        m.tambah(kapsul(el + (s * .07, -.02, -.07), wr + (s * .06, .06, -.06), .06, .045), 'betis_depan_' + sn, 'bulu2', k=.04, lentur=.1, prioritas=-.004)
    m.kurang(kotak((0, -.2, 0), (5, .4, 5), .001), k=.01)
    # ---- cat: perut terang, wajah, mata, alis, hidung, mulut
    m.cat(elips((0, .50, .08), (.14, .16, .40)), 'perut')
    m.cat(elips(HC + (0, -.02, .15), (.125, .125, .07)), 'wajah')                                  # piringan wajah
    m.cat(elips(HC + (0, -.1, .16), (.085, .07, .08)), 'moncong')
    for s in (-1, 1):
        m.cat(elips(HC + (s * .058, .0, .165), (.034, .036, .05)), 'mata')
        m.cat(elips(HC + (s * .052, .012, .17), (.014, .014, .05)), 'putih')
        m.cat(elips(HC + (s * .06, .047, .16), (.044, .009, .05)), 'alis')
        m.cat(elips(HC + (s * .022, -.085, .235), (.011, .013, .03)), 'hidung')
    yM = HC[1] - .135
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - (yM + 2.4 * P[:, 0] ** 2)) - .0045, np.abs(P[:, 0]) - .052) + np.where(P[:, 2] > HC[2] + .18, 0, 1),
                 (-.1, yM - .05, HC[2]), (.1, yM + .05, HC[2] + .4)), 'mulut')
    m.perhalus = 2
    return m


KK = None
def klip(m):
    kk = kaki_list(m)
    D0 = 4.0
    def diam_o(t, D=D0):
        o = {'badan': (.012 * gel(t, D), 0, .008 * gel(t, D, 1, .8)), 'leher': (.02 * gel(t, D, 1, .5), .07 * gel(t, D, 1, 1.2), 0),
             'kepala': (.03 * gel(t, D, 2, .3), .1 * gel(t, D, 1, 2.1), .03 * gel(t, D, 1, 1.0)),
             'rahang': (.05 + .05 * gel(t, D, 2, .2), 0, 0)}
        o['paha_depan_kanan'] = (.02 * gel(t, D, 1, .7), 0, 0); o['paha_depan_kiri'] = (.02 * gel(t, D, 1, 1.7), 0, 0)
        return o
    def diam(t): return gabung(diam_o(t))
    Dj = 1.5
    def jalan(t):
        ph = 2 * np.pi * t / Dj
        o = pose_jalan4(t, Dj, kk, .34, 'langkah')
        ex = {'badan': (.02 * np.sin(2 * ph), .06 * np.sin(ph), .05 * np.sin(ph + .4)), 'leher': (.03 * np.sin(2 * ph - .6), -.05 * np.sin(ph), 0),
              'kepala': (-.03 * np.sin(2 * ph - .8), -.04 * np.sin(ph), 0), 'rahang': (.04, 0, 0)}
        return gabung(o, ex)
    Dw = 5.0
    def melambai(t):
        e = ss(t / 1.0) * ss((Dw - t) / 1.0)
        ang = kunci(t, [(0, 0), (1.0, 1), (Dw - 1.0, 1), (Dw, 0)])       # naik -> turun
        w = np.sin(2 * np.pi * 2.5 * (t - 1.0) / (Dw - 2.0)) * (1 if 1.0 < t < Dw - 1.0 else 0) * ang
        add = {'paha_depan_kanan': (-.15 * ang, 0, -1.55 * ang), 'betis_depan_kanan': (0, 0, -1.3 * ang + .4 * w),
               'kaki_depan_kanan': (0, 0, .12 * w * ang), 'badan': (0, 0, .07 * ang), 'kepala': (0, 0, -.08 * ang + .03 * w),
               'leher': (0, .14 * ang, 0), 'rahang': (.1 * ang, 0, 0)}
        for k_, v_ in list(add.items()): add[k_] = tuple(x for x in v_)
        return gabung(diam_o(t * D0 / Dw), add)
    return [('Diam', D0, diam, True), ('Jalan', Dj, jalan, True), ('Melambai', Dw, melambai, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    kaki = ['kaki_' + n for n in kaki_list(m)]
    print(tulis_glb(os.path.join(out, 'orangutan.glb'), m, klip(m), res=.011, segitiga=13000,
                    ground=(kaki, m.bind[kaki[0]][1, 3]), info={'nama': 'Orangutan', 'versi': '2.0', 'kategori': 'hewan'}))
