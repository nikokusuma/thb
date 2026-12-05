"""Jerapah v2.0 (halus) - contoh model hewan dengan halus.py + hewan_halus.py.
Jalankan: python3 jerapah.py [folder_keluaran]"""
import sys, os, numpy as np
from halus import *
from hewan_halus import *

BAHAN = {
    'krem': mat('#ecd29c', .75), 'cokelat': mat('#a65f27', .75), 'surai': mat('#7a4320', .8),
    'kuku': mat('#3a2a22', .5), 'tanduk': mat('#4a2e1c', .7), 'mata': mat('#1c1716', .3),
    'putih': mat('#ffffff', .4), 'hidung': mat('#5a3a2a', .6), 'perut': mat('#f3e2bd', .8),
}

def buat():
    m = Model('Jerapah', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', (0, 2.08, 0))
    leher = [(0, 2.36, .72), (0, 2.86, .98), (0, 3.36, 1.2), (0, 3.8, 1.4)]
    m.tulang('leher1', 'badan', leher[0]); m.tulang('leher2', 'leher1', leher[1])
    m.tulang('leher3', 'leher2', leher[2]); m.tulang('kepala', 'leher3', leher[3])
    m.tulang('ekor1', 'badan', (0, 2.2, -.98)); m.tulang('ekor2', 'ekor1', (0, 1.78, -1.1))
    # badan: tiga elipsoid dilebur besar -> satu bentuk mulus
    m.tambah(elips((0, 2.2, .38), (.4, .5, .66)), 'badan', 'krem', k=.1, lentur=.2)
    m.tambah(elips((0, 2.04, -.44), (.36, .44, .6)), 'badan', 'krem', k=.2, lentur=.2)
    m.tambah(elips((0, 2.02, 0), (.36, .4, .72)), 'badan', 'krem', k=.2, lentur=.2)
    # leher berantai
    jr = [.24, .17, .135, .115]
    for i in range(3):
        m.tambah(kapsul(leher[i], leher[i + 1], jr[i], jr[i + 1]), ['leher1', 'leher2', 'leher3'][i], 'krem', k=.06, lentur=.16)
    # surai sepanjang tengkuk
    for i in range(3):
        a = np.array(leher[i]); b = np.array(leher[i + 1]); dn = b - a; dn /= np.linalg.norm(dn)
        bk = np.cross(dn, (1, 0, 0)); bk *= -np.sign(bk[2]) if bk[2] else 1
        m.tambah(kapsul(a + bk * (jr[i] - .02), b + bk * (jr[i + 1] - .02), .045, .04), ['leher1', 'leher2', 'leher3'][i], 'surai', k=.04, lentur=.16)
    # kepala
    hd = np.array([0, -.42, 1.0]); hd /= np.linalg.norm(hd); R = sumbu(hd, (0, 1, 0))
    hc = np.array([0, 3.95, 1.56])
    m.tambah(elips(hc, (.13, .25, .14), R), 'kepala', 'krem', k=.05, lentur=.08)
    m.tambah(elips(hc + hd * .22, (.095, .14, .1), R), 'kepala', 'krem', k=.06, lentur=.05)
    for s in (-1, 1):
        ea = np.array([s * .1, 4.04, 1.43]); ed = np.array([s * 1.0, .35, -.25])
        m.tambah(kapsul(ea, ea + ed / np.linalg.norm(ed) * .1, .035, .028), 'kepala', 'krem', k=.03, lentur=.04)
        ob = np.array([s * .055, 4.06, 1.46]); ot = ob + np.array([s * .015, .15, -.03])
        m.tambah(kapsul(ob, ot, .026, .022), 'kepala', 'krem', k=.03, lentur=.03)
        m.tambah(elips(ot, .036), 'kepala', 'tanduk', k=.015, lentur=.03)
        e = np.array([s * .118, 3.98, 1.6])
        m.cat(elips(e, (.034, .038, .04)), 'mata')
        m.cat(elips(e + np.array([s * .012, .014, .014]), (.03, .012, .012)), 'putih')
        m.cat(elips(hc + hd * .34 + np.array([s * .045, .02, 0]), (.016, .012, .03)), 'hidung')
    m.cat(elips(hc + hd * .3 + np.array([0, -.06, 0]), (.08, .03, .09), R), 'perut')   # moncong terang
    # ekor
    m.tambah(kapsul((0, 2.2, -.98), (0, 1.78, -1.1), .045, .03), 'ekor1', 'krem', k=.06, lentur=.08)
    m.tambah(kapsul((0, 1.78, -1.1), (0, 1.42, -1.14), .03, .022), 'ekor2', 'krem', k=.02, lentur=.06)
    m.tambah(elips((0, 1.36, -1.14), (.055, .13, .055)), 'ekor2', 'surai', k=.03, lentur=.04)
    # kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, [(s * .2, 2.0, .62), (s * .2, 1.36, .56), (s * .2, .72, .6), (s * .2, 0, .6)],
                   [.15, .085, .062, .055], 'badan', 'krem', 'kuku', (.072, .075, .085))
        kaki_hewan(m, 'belakang', sn, [(s * .19, 2.02, -.68), (s * .19, 1.45, -.55), (s * .19, .78, -.8), (s * .19, 0, -.76)],
                   [.17, .1, .062, .055], 'badan', 'krem', 'kuku', (.072, .075, .085))
    m.kurang(kotak((0, -.2, 0), (5, .4, 5), .001), k=.01)
    # perut & kaki bawah lebih terang, bercak sel di badan/leher/paha
    m.cat(daerah(lambda P: np.maximum(P[:, 1] - 1.82, -(P[:, 1] - 1.2)) + np.where(np.abs(P[:, 2]) < .55, 0, .3)), 'perut')
    def masker(P):
        return (P[:, 1] > 1.25) & (np.linalg.norm(P - (hc + hd * .12), axis=1) > .42) & (P[:, 2] > -1.05) & ~((P[:, 1] < 1.85) & (np.abs(P[:, 2]) < .5))
    m.cat(pola_sel((-.6, 1.0, -1.3), (.6, 4.3, 1.9), .23, .04, masker=masker), 'cokelat')
    m.perhalus = 0          # pola sel cukup dipotong rapi, tidak perlu dipecah lagi
    return m

def klip(m):
    D0 = 4.0
    def diam(t):
        return {'leher1': (.025 * gel(t, D0), .04 * gel(t, D0, 1, .5), 0), 'leher2': (.02 * gel(t, D0, 1, .6), .05 * gel(t, D0, 1, 1.0), 0),
                'leher3': (.015 * gel(t, D0, 1, 1.2), .05 * gel(t, D0, 1, 1.4), 0), 'kepala': (.05 * gel(t, D0, 2, .3), .08 * gel(t, D0, 1, 1.8), .03 * gel(t, D0, 1, 2)),
                'ekor1': (.08 * gel(t, D0, 2), 0, .25 * gel(t, D0, 1)), 'ekor2': (.1 * gel(t, D0, 2, .8), 0, .35 * gel(t, D0, 1, .9)),
                'badan': (.008 * gel(t, D0), 0, 0)}
    Dj = 1.8
    def ext(t):
        ph = 2 * np.pi * t / Dj
        return {'leher1': (.07 * np.sin(2 * ph), .03 * np.sin(ph), 0), 'leher2': (.04 * np.sin(2 * ph - .5), .02 * np.sin(ph - .4), 0),
                'leher3': (.02 * np.sin(2 * ph - 1), 0, 0), 'kepala': (-.1 * np.sin(2 * ph - 1.2), -.04 * np.sin(ph), 0),
                'badan': (.012 * np.sin(2 * ph), 0, .02 * np.sin(ph)),
                'ekor1': (.1, 0, .2 * np.sin(ph)), 'ekor2': (.1, 0, .3 * np.sin(ph - .7))}
    Dm = 5.0
    kunyah = [(1.6 + .35 * i, (.05 if i % 2 else -.03)) for i in range(8)]
    def makan(t):
        e = amplop(t, Dm, 1.2, 1.2)
        add = {'leher1': (-.5 * e, 0, 0), 'leher2': (-.25 * e, 0, 0), 'leher3': (-.15 * e, 0, 0),
               'kepala': ((-.55 + kunci(t, [(0, 0), (1.5, 0)] + kunyah + [(Dm - 1, 0), (Dm, 0)])) * e, 0, 0),
               'badan': (-.04 * e, 0, 0)}
        return gabung(diam(t * D0 / Dm), add)
    kk = kaki_list(m)
    return [('Diam', D0, lambda t: gabung(diam(t)), True),
            ('Jalan', Dj, lambda t: gabung(pose_jalan4(t, Dj, kk, .32, 'pace'), ext(t)), True),
            ('Makan', Dm, makan, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    kaki = ['kaki_' + n for n in kaki_list(m)]
    info = tulis_glb(os.path.join(out, 'jerapah.glb'), m, klip(m), res=.014, segitiga=18000,
                     ground=(kaki, m.bind[kaki[0]][1, 3]), info={'nama': 'Jerapah', 'versi': '2.0', 'kategori': 'hewan'})
    print(info)
