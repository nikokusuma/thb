"""Lumba-lumba v2.0 (halus): lumba-lumba biru keabu-abuan dengan dahi bulat (melon) dan moncong pendek.
Badan, moncong, sirip punggung melengkung, sirip dada dan ekor (fluke) mendatar = satu permukaan mulus
(sirip = pelat yang menipis ke tepi dan dilebur ke badan). Perut pucat, punggung lebih gelap, mata, garis
mulut dan lubang napas dicat (rata, tanpa tonjolan). Gerak renang naik-turun seperti lumba-lumba asli.
Tulang lama tetap: akar, badan_2, badan_1, badan_3, ekor, sirip_kanan, sirip_kiri.
Klip: Berenang, Diam, Melompat.  python3 lumba_lumba.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from ikan import pelat

BAHAN = {'badan': mat('#7f97ad', .35), 'punggung': mat('#647d94', .35), 'perut': mat('#dfe7ee', .4),
         'sirip': mat('#7590a4', .35), 'hitam': mat('#101216', .2), 'garis': mat('#4c5f70', .5)}
SISI = {'kanan': -1, 'kiri': 1}
Y0 = .33

def buat():
    m = Model('Lumba-lumba', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan_2', 'akar', (0, Y0, 0))
    m.tulang('badan_1', 'badan_2', (0, Y0, .36)); m.tulang('badan_3', 'badan_2', (0, Y0, -.53))
    m.tulang('ekor', 'badan_3', (0, Y0, -.96))
    for sn, s in SISI.items(): m.tulang('sirip_' + sn, 'badan_2', (s * .19, .22, .12))
    # badan: melon, moncong, badan tengah, belakang, pangkal ekor pipih
    m.tambah(elips((0, .36, .78), (.2, .2, .42)), 'badan_1', 'badan', k=.12, lentur=.25)
    m.tambah(kapsul((0, .29, 1.08), (0, .283, 1.32), .07, .048), 'badan_1', 'badan', k=.06, lentur=.1)
    m.tambah(elips((0, Y0, .1), (.245, .25, .72)), 'badan_2', 'badan', k=.15, lentur=.3)
    m.tambah(elips((0, Y0 + .01, -.55), (.14, .17, .55)), 'badan_3', 'badan', k=.15, lentur=.25)
    m.tambah(elips((0, Y0 + .01, -.92), (.045, .075, .17)), 'ekor', 'badan', k=.08, lentur=.12)
    S = []
    def sirip(b, tl, k, lentur): S.append(b); m.tambah(b, tl, 'sirip', k=k, lentur=lentur)
    sirip(pelat((0, Y0 + .01, -1.0), (1., 0, 0), (0, 0, -1.),
                [(0, -.03), (.14, .04), (.3, .17), (.34, .24), (.18, .23), (0, .15), (-.18, .23), (-.34, .24), (-.3, .17), (-.14, .04)],
                .045, .08), 'ekor', .04, .08)
    sirip(pelat((0, Y0, 0), (0, 0, -1.), (0, 1., 0), [(-.22, .18), (.04, .42), (.2, .53), (.25, .53), (.16, .38), (.24, .16)], .045, .08),
          'badan_2', .06, .15)
    for sn, s in SISI.items():
        sirip(pelat((s * .17, .23, .12), (s * 1, -.5, -.35), (0, 0, 1.), [(0, .12), (.18, .0), (.3, -.1), (.28, -.15), (.12, -.13), (0, -.1)], .045, .07),
              'sirip_' + sn, .05, .05)
    # cat: perut pucat (sampai rahang bawah), punggung gelap, sirip, mata, garis mulut, lubang napas
    m.cat(daerah(lambda P: P[:, 1] - (.235 + .03 * np.sin(P[:, 2] * 3.2 + .5) + .045 * ss((P[:, 2] - .7) / .4))), 'perut')
    m.cat(daerah(lambda P: (.5 - .1 * ss((-P[:, 2] - .2) / .7) - .03 * ss((P[:, 2] - .3) / .4)) - P[:, 1]), 'punggung')
    for b in S: m.cat(daerah(lambda P, b=b: b.d(P) - .008), 'sirip')
    for s in (-1, 1):
        e = np.array((s * .168, .37, 1.0))
        m.cat(elips(e, (.024, .02, .028)), 'hitam')
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - (.276 + .03 * ss((1.1 - P[:, 2]) / .12))) - .0075, np.maximum(1.0 - P[:, 2], P[:, 2] - 1.4))), 'garis')
    m.cat(elips((0, .556, .72), (.03, .03, .014)), 'garis')
    m.perhalus = 1
    return m

def diam(t, D=2.0):
    o = {'akar': (0, 0, 0, 0, .02 * gel(t, D), 0),
         'badan_2': (.015 * gel(t, D, 1, .6), 0, 0), 'badan_1': (-.02 * gel(t, D, 1, 1), 0, 0),
         'badan_3': (.035 * gel(t, D, 1, -.4), 0, 0), 'ekor': (.08 * gel(t, D, 1, -1.4), 0, 0)}
    for sn, s in SISI.items(): o['sirip_' + sn] = (.06 * gel(t, D, 1, 1), 0, s * .15 * gel(t, D, 1, .3))
    return o

def berenang(t, D=1.2):
    ph = 2 * np.pi * t / D
    o = {'akar': (0, 0, 0, 0, .02 * np.sin(ph + 1.2), 0),
         'badan_2': (.04 * np.sin(ph), 0, 0), 'badan_1': (-.05 * np.sin(ph + .4), 0, 0),
         'badan_3': (.14 * np.sin(ph - 1.0), 0, 0), 'ekor': (.3 * np.sin(ph - 2.0), 0, 0)}
    for sn, s in SISI.items(): o['sirip_' + sn] = (.1 * np.sin(ph), 0, s * .22 * np.sin(ph + .5))
    return o

def melompat(t, D=2.0):
    """Ancang-ancang menyelam sedikit, melompat melengkung ke udara (moncong naik lalu turun), lalu kembali ke pose Diam."""
    z = kunci(t, [(0, 0), (.35, -.3), (1.0, .05), (1.6, .3), (D, 0)])
    y = kunci(t, [(0, 0), (.3, -.04), (.6, .75), (1.0, 1.7), (1.4, .75), (1.7, -.04), (D, 0)])
    p = kunci(t, [(0, 0), (.3, .12), (.6, -.7), (1.0, 0), (1.4, .7), (1.7, .08), (D, 0)])
    ph = 2 * np.pi * t / D * 2; g = amplop(t, D, .4, .4)
    add = {'akar': (0, 0, 0, 0, y, z), 'badan_2': (p, 0, 0), 'badan_1': (-.06 * g * np.sin(ph), 0, 0),
           'badan_3': (.16 * g * np.sin(ph - 1), 0, 0), 'ekor': (.32 * g * np.sin(ph - 2), 0, 0)}
    for sn, s in SISI.items(): add['sirip_' + sn] = (-.25 * g, 0, s * .2 * g)
    return gabung(diam(0), add)

def klip():
    return [('Berenang', 1.2, lambda t: gabung(berenang(t)), True), ('Diam', 2.0, lambda t: gabung(diam(t)), True),
            ('Melompat', 2.0, melompat, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'lumba_lumba.glb'), m, klip(), res=.008, segitiga=15000,
                    info={'nama': 'Lumba-lumba', 'versi': '2.0', 'kategori': 'hewan'}))
