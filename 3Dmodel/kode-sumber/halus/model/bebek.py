"""Bebek v2.0 (halus): bebek kuning bertubuh bulat, ekor kecil mencuat ke atas, leher pendek, kepala bulat,
paruh jingga pipih (paruh bawah bisa membuka), mata hitam berkilau, kaki jingga dengan telapak berselaput.
Badan, leher, kepala, paruh, ekor, sayap dan kaki = satu permukaan mulus. Sayap terlipat di sisi badan
(dengan celah tipis supaya bisa dikepakkan tanpa merobek badan). Mata dan ujung sayap dicat (rata).
Tulang lama tetap: akar, badan, leher, kepala, paruh_bawah, ekor, sayap_*, kaki_* (+ telapak_* untuk telapak kaki).
Klip: Diam, Jalan (berjalan megal-megol), Makan (menunduk mematuk-matuk tanah), Mengepak.
python3 bebek.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'bulu': mat('#f3dc72', .85), 'sayap': mat('#e9c54a', .85), 'jingga': mat('#f07c1e', .5),
         'mata': mat('#0d0d0d', .2), 'kilau': mat('#ffffff', .3)}
SISI = {'kanan': -1, 'kiri': 1}
BAHU = np.array((.1, .3, .02))

def buat():
    m = Model('Bebek', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .2, 0))
    m.tulang('leher', 'badan', (0, .3, .14)); m.tulang('kepala', 'leher', (0, .4, .19))
    m.tulang('paruh_bawah', 'kepala', (0, .385, .235)); m.tulang('ekor', 'badan', (0, .25, -.2))
    for sn, s in SISI.items():
        m.tulang('sayap_' + sn, 'badan', (s * BAHU[0], BAHU[1], BAHU[2]))
        m.tulang('kaki_' + sn, 'akar', (s * .07, .14, .02)); m.tulang('telapak_' + sn, 'kaki_' + sn, (s * .07, .022, .03))
    # badan bulat lonjong + dada
    m.tambah(elips((0, .225, -.03), (.128, .102, .19), rotx(.08)), 'badan', 'bulu', k=.05, lentur=.08)
    m.tambah(elips((0, .23, .09), (.108, .1, .1)), 'badan', 'bulu', k=.05, lentur=.07)
    # ekor kecil mencuat ke atas
    m.tambah(kapsul((0, .25, -.17), (0, .3, -.255), .055, .014), 'ekor', 'bulu', k=.04, lentur=.05)
    # leher + kepala bulat
    m.tambah(kapsul((0, .28, .13), (0, .37, .18), .058, .046), 'leher', 'bulu', k=.04, lentur=.05)
    m.tambah(elips((0, .412, .192), (.072, .072, .076)), 'kepala', 'bulu', k=.035, lentur=.045)
    # paruh pipih: atas ikut kepala, bawah ikut paruh_bawah (celah tipis = mulut)
    m.tambah(elips((0, .398, .272), (.038, .0125, .058), rotx(-.12)), 'kepala', 'jingga', k=.016, lentur=.02, prioritas=.002)
    m.tambah(elips((0, .3795, .252), (.028, .0075, .038), rotx(-.12)), 'paruh_bawah', 'jingga', k=.006, lentur=.012, prioritas=.002)
    # sayap terlipat di sisi badan, pangkal menyatu di bahu
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .085, .3, .03), (s * .112, .294, .005), .014, .012), 'sayap_' + sn, 'sayap', k=.03, lentur=.03)
        m.tambah(elips((s * .116, .272, -.07), (.014, .058, .115), roty(s * .25) @ rotx(.22)), 'sayap_' + sn, 'sayap', k=.008, lentur=.03)
    # kaki jingga + telapak berselaput
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .07, .16, .02), (s * .07, .025, .03), .017, .013), 'kaki_' + sn, 'jingga', k=.02, lentur=.03, prioritas=.001)
        m.tambah(kapsul((s * .07, .03, .03), (s * .07, .012, .05), .013, .01), 'telapak_' + sn, 'jingga', k=.012, lentur=.015)
        for dx in (-.03, 0, .03):
            m.tambah(kapsul((s * .07, .01, .04), (s * (.07 + dx), .007, .1), .008, .006), 'telapak_' + sn, 'jingga', k=.006, lentur=.012)
        m.tambah(elips((s * .07, .007, .08), (.032, .004, .026)), 'telapak_' + sn, 'jingga', k=.008, lentur=.012)
    m.kurang(kotak((0, -.05, 0), (2, .1, 2), .001), k=.001)
    # mata hitam berkilau
    for s in (-1, 1):
        e = np.array((s * .053, .428, .236))
        m.cat(elips(e, (.0145, .016, .016)), 'mata')
        m.cat(elips(e + (s * .002, .006, .004), (.0045, .0045, .0045)), 'kilau')
    # bulu sayap ujung sedikit lebih tua
    m.cat(daerah(lambda P: np.maximum.reduce([P[:, 2] + .12, np.abs(P[:, 0]) - .2, .13 - np.abs(P[:, 0])])), 'sayap')
    m.perhalus = 1
    return m

KAKI = ['telapak_kanan', 'telapak_kiri']

def diam_sudut(t, D=2.5):
    return {'badan': (.02 * gel(t, D), 0, 0), 'leher': (.04 * gel(t, D, 1, .6), .1 * gel(t, D, 1, 1.2), 0),
            'kepala': (.05 * gel(t, D, 2), .25 * gel(t, D, 1, 1.6), .05 * gel(t, D, 1)), 'ekor': (.06 * gel(t, D, 2, 1), .12 * gel(t, D, 1), 0)}

def sayap(o, a=0.0):
    for sn, s in SISI.items(): o['sayap_' + sn] = (0, 0, s * a)
    return o

def diam(t, D=2.5):
    return gabung(sayap(diam_sudut(t, D), .02 + .02 * gel(t, D)))

def jalan(t, D=.9):
    o = {}
    for sn, ph0 in (('kanan', 0), ('kiri', np.pi)):
        ph = 2 * np.pi * t / D + ph0
        p = -.45 * np.sin(ph); up = lembut_pos(np.cos(ph + .25), .2)
        o['kaki_' + sn] = (p, 0, 0, 0, .022 * up, 0); o['telapak_' + sn] = (-p + .35 * up, 0, 0)
    ph = 2 * np.pi * t / D
    o.update({'badan': (.03 + .02 * np.sin(2 * ph), .06 * np.sin(ph), .1 * np.sin(ph)),
              'leher': (.1 * np.sin(2 * ph + .4), -.04 * np.sin(ph), -.06 * np.sin(ph)),
              'kepala': (-.08 * np.sin(2 * ph + .4), 0, -.04 * np.sin(ph)), 'ekor': (.05 * np.sin(2 * ph + 1), .25 * np.sin(ph + .5), 0)})
    return gabung(sayap(o, .03 + .02 * np.sin(2 * ph)))

def makan(t, D=2.4):
    """Menunduk, paruh mematuk-matuk tanah tiga kali sambil membuka-tutup, lalu tegak lagi."""
    a = ss(t / .45) * ss((D - t) / .5)
    k = np.sin(np.pi * np.clip((t - .45) / 1.45, 0, 1) * 3) ** 2 * a
    add = {'badan': (.42 * a, 0, 0), 'leher': (.85 * a + .12 * k, 0, 0), 'kepala': (.35 * a - .1 * k, 0, 0),
           'paruh_bawah': (.32 * k, 0, 0), 'ekor': (-.35 * a, 0, 0)}
    return gabung(sayap(diam_sudut(0), .02), add)

def mengepak(t, D=1.2):
    ph = 2 * np.pi * 2 * t / D
    f = .5 - .5 * np.cos(ph)
    e = .5 - .5 * np.cos(2 * np.pi * t / D)
    o = {'badan': (-.18 * e, 0, 0), 'leher': (-.1 * e, 0, 0), 'kepala': (.15 * e, 0, 0), 'ekor': (.1 * np.sin(ph), 0, 0),
         'paruh_bawah': (.25 * e, 0, 0)}
    for sn, s in SISI.items(): o['sayap_' + sn] = (0, -s * .15 * f, s * (.02 + 1.25 * f))
    return gabung(o)

def klip():
    return [('Diam', 2.5, diam, True), ('Jalan', .9, jalan, True), ('Makan', 2.4, makan, False), ('Mengepak', 1.2, mengepak, True)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'bebek.glb'), m, klip(), res=.0026, segitiga=16000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Bebek', 'versi': '2.0', 'kategori': 'hewan'}))
