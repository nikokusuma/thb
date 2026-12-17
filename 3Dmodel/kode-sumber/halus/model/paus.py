"""Paus v2.0 (halus): paus biru kartun bertubuh besar dengan kepala lebar, rahang bawah bergaris-garis lipatan, sirip dada panjang,
sirip punggung kecil melengkung, dan ekor (fluke) lebar mendatar. Badan, kepala, sirip, dan ekor = satu permukaan mulus
(sirip = pelat yang menipis ke tepi dan dilebur ke badan). Perut pucat, lipatan tenggorokan, mata, garis mulut, dan lubang napas dicat.
Enam semburan air kecil (kaku, ikut tulang) muncul dari lubang napas saat klip Menyemburkan Air.
Tulang: akar, badan_2, badan_1, badan_3, ekor, sirip_kanan, sirip_kiri, air_1..6.
Klip: Diam (mengapung pelan), Berenang (gelombang badan dan kibasan ekor), Menyemburkan Air (kepala terangkat, air menyembur dari lubang napas).
python3 paus.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus', '/home/claude/thb/3Dmodel/kode-sumber/halus/model'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *
from ikan import pelat

BAHAN = {'badan': mat('#5f84a8', .4), 'punggung': mat('#4a6c91', .4), 'perut': mat('#e4edf4', .45), 'sirip': mat('#4f7398', .4),
         'garis': mat('#9db4c8', .5), 'hitam': mat('#12161c', .25), 'putih': mat('#ffffff', .4), 'air': mat('#dcf2fc', .25)}
SISI = {'kanan': -1, 'kiri': 1}
Y0 = 1.0
BLOW = np.array([0, Y0 + .6, 1.0])


def buat():
    m = Model('Paus', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan_2', 'akar', (0, Y0, 0))
    m.tulang('badan_1', 'badan_2', (0, Y0, .8)); m.tulang('badan_3', 'badan_2', (0, Y0, -1.2))
    m.tulang('ekor', 'badan_3', (0, Y0 + .05, -2.4))
    for sn, s in SISI.items(): m.tulang('sirip_' + sn, 'badan_2', (s * .66, Y0 - .38, .7))
    for i in range(1, 7): m.tulang('air_%d' % i, 'badan_1', tuple(BLOW))
    # badan: kepala lebar, badan tengah, belakang, pangkal ekor pipih
    m.tambah(elips((0, Y0 - .03, 1.4), (.64, .55, 1.0)), 'badan_1', 'badan', k=.25, lentur=.5)
    m.tambah(elips((0, Y0 - .3, 1.45), (.56, .3, .86)), 'badan_1', 'perut', k=.2, lentur=.4)           # rahang bawah
    m.tambah(elips((0, Y0, .0), (.82, .78, 1.65)), 'badan_2', 'badan', k=.3, lentur=.6)
    m.tambah(elips((0, Y0 + .03, -1.45), (.6, .55, 1.15)), 'badan_3', 'badan', k=.3, lentur=.5)
    m.tambah(kapsul((0, Y0 + .04, -1.7), (0, Y0 + .09, -3.0), .5, .27), 'ekor', 'badan', k=.3, lentur=.45)
    S = []
    def sirip(b, tl, k, lentur): S.append(b); m.tambah(b, tl, 'sirip', k=k, lentur=lentur)
    def lead(u): return -.1 + .5 * (u / 1.1) ** 1.3 + .35 * (u / 1.1) ** 6
    def trail(u): return .47 + .31 * (u / 1.12) ** 1.6
    kanan = [(u, lead(u)) for u in np.linspace(0, 1.1, 9)] + [(1.13, .79)] + [(u, trail(u)) for u in np.linspace(1.05, .06, 8)]
    kiri = [(-x, y) for x, y in kanan[::-1][:-0 or None]]
    fl = kanan + [(0, .47)] + [(-x, y) for x, y in kanan[::-1][:-1]]
    sirip(pelat((0, Y0 + .08, -2.95), (1., 0, 0), (0, 0, -1.), fl, .14, .25), 'ekor', .12, .25)
    sirip(pelat((0, Y0, -1.6), (0, 0, -1.), (0, 1., 0), [(-.3, .3), (-.3, .5), (-.05, .66), (.2, .84), (.32, .82), (.26, .66), (.4, .5), (.55, .3)], .12, .12),
          'badan_3', .1, .3)
    for sn, s in SISI.items():
        sirip(pelat((s * .62, Y0 - .38, .75), (s * 1, -.5, -.3), (0, 0, 1.), [(0, .24), (.4, .16), (.9, .02), (1.35, -.12), (1.38, -.24), (.85, -.26), (0, -.2)], .11, .18),
              'sirip_' + sn, .12, .25)
    m.kurang(kotak((0, -.5, 0), (20, 1.0, 20), .001), k=.01)
    # cat: perut pucat, punggung gelap, lipatan tenggorokan, mata, garis mulut, lubang napas
    m.cat(daerah(lambda P: P[:, 1] - (Y0 - .28 + .06 * np.sin(P[:, 2] * 1.4 + .5) + .22 * ss((P[:, 2] - 1.4) / 1.0))), 'perut')
    m.cat(daerah(lambda P: (Y0 + .48 - .1 * ss((-P[:, 2] - .5) / 1.2) - .08 * ss((P[:, 2] - .6) / .8)) - P[:, 1]), 'punggung')
    for b in S[2:]: m.cat(daerah(lambda P, b=b: b.d(P) - .012), 'sirip')       # sirip dada tetap berwarna sirip
    def lipatan(P):
        g = np.abs(((P[:, 0] / .13) + .5) % 1.0 - .5) * .13 - .02
        zona = np.maximum.reduce([P[:, 1] - (Y0 - .3), .15 - P[:, 2], P[:, 2] - 1.95, np.abs(P[:, 0]) - .56])
        return np.maximum(g, zona)
    m.cat(daerah(lipatan, (-1, Y0 - 1, 0), (1, Y0, 2.4)), 'garis')
    for s in (-1, 1):
        e = np.array((s * .59, Y0 - .1, 1.72))
        m.cat(elips(e, (.06, .088, .095)), 'hitam')
        m.cat(elips(e + (s * .03, .038, .036), (.05, .03, .03)), 'putih')
    yM = lambda z: Y0 - .24 + .11 * ss((1.7 - z) / .9)
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - yM(P[:, 2])) - .02, np.maximum(.75 - P[:, 2], P[:, 2] - 2.55)), (-1, Y0 - .4, .6), (1, Y0, 2.6)), 'hitam')
    for s in (-1, 1):
        m.cat(elips(BLOW + (s * .065, -.03, 0), (.028, .035, .1)), 'hitam')
    m.perhalus = 2
    # ---- semburan air (bagian kaku, hilang kecuali saat Menyemburkan Air)
    for i in range(1, 7):
        a = Bagian(BAHAN, res=.011, segitiga=500); a.perhalus = 0
        a.tambah(elips(BLOW, .15), None, 'air', k=.05)
        a.tambah(elips(BLOW + (.08, .06, .02), .085), None, 'air', k=.05)
        a.tambah(elips(BLOW + (-.07, .09, -.02), .08), None, 'air', k=.05)
        m.pasang(a, 'air_%d' % i)
    m.skala_awal = {'air_%d' % i: .001 for i in range(1, 7)}
    return m


NAIR = 6
def air_(t, mulai, jeda, umur, tinggi):
    """Offset + skala enam gumpalan air; tiap gumpalan naik berbentuk busur lalu mengecil kembali."""
    o = {}; sk = {}
    for i in range(1, NAIR + 1):
        u = (t - mulai - jeda * (i - 1)) / umur
        if 0 < u < 1:
            lat = (1 if i % 2 else -1) * (.18 + .08 * (i % 3))
            o['air_%d' % i] = (0, 0, 0, lat * ss(u) ** 1.3, tinggi * (1 - (1 - u) ** 2) - .25 * u ** 3, .12 * u)
            sk['air_%d' % i] = .001 + 1.05 * np.sin(np.pi * u) ** .8
        else:
            o['air_%d' % i] = (0, 0, 0, 0, 0, 0); sk['air_%d' % i] = .001
    return o, sk

def sembunyi_air(off):
    return skala_tulang(off, {'air_%d' % i: .001 for i in range(1, NAIR + 1)})

D0 = 3.0
def diam_o(t, D=D0):
    o = {'akar': (0, 0, 0, 0, .035 * gel(t, D), 0), 'badan_2': (.012 * gel(t, D, 1, .6), 0, 0), 'badan_1': (-.02 * gel(t, D, 1, 1.0), 0, 0),
         'badan_3': (.03 * gel(t, D, 1, -.4), .02 * gel(t, D, 1, .5), 0), 'ekor': (.07 * gel(t, D, 1, -1.4), 0, 0)}
    for sn, s in SISI.items(): o['sirip_' + sn] = (.05 * gel(t, D, 1, 1), 0, s * (.12 + .1 * gel(t, D, 1, .3)))
    return o

def berenang_o(t, D=2.4):
    ph = 2 * np.pi * t / D
    o = {'akar': (0, 0, 0, 0, .03 * np.sin(ph + 1.2), 0), 'badan_2': (.035 * np.sin(ph), 0, 0), 'badan_1': (-.04 * np.sin(ph + .4), 0, 0),
         'badan_3': (.1 * np.sin(ph - 1.0), 0, 0), 'ekor': (.24 * np.sin(ph - 2.0), 0, 0)}
    for sn, s in SISI.items(): o['sirip_' + sn] = (.08 * np.sin(ph), 0, s * (.2 + .12 * np.sin(ph + .5)))
    return o

def diam_(t): return sembunyi_air(gabung(diam_o(t)))
def berenang_(t): return sembunyi_air(gabung(berenang_o(t)))

D_S = 5.0
def semburan_(t, D=D_S):
    e = ss(t / 1.0) * ss((D - t) / 1.1)
    add = {'badan_1': (-.2 * e, 0, 0), 'badan_2': (-.05 * e, 0, 0), 'badan_3': (.06 * e, 0, 0), 'akar': (0, 0, 0, 0, .04 * e, 0)}
    for sn, s in SISI.items(): add['sirip_' + sn] = (0, 0, s * .1 * e)
    a, sk = air_(t, 1.1, .22, 1.3, 1.5)
    off = gabung(diam_o(t * D0 / D), add, a)
    return skala_tulang(off, sk)

def klip(m=None):
    return [('Diam', D0, diam_, True), ('Berenang', 2.4, berenang_, True), ('Menyemburkan Air', D_S, semburan_, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'paus.glb'), m, klip(m), res=.02, segitiga=5200,
                    info={'nama': 'Paus', 'versi': '2.0', 'kategori': 'hewan'}))
