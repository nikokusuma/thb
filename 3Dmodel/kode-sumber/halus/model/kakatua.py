"""Kakatua v2.0 (halus): kakatua jambul kuning bertubuh putih, jambul kuning dari lima helai yang bisa
mengembang, paruh bengkok gelap, cincin mata biru pucat, kaki abu-abu berjari dua depan dua belakang.
Badan, leher, kepala, paruh, jambul, ekor, sayap dan kaki = satu permukaan mulus; mata, pipi dan garis bulu dicat.
Tulang: akar, badan, leher, kepala, paruh_bawah, jambul1, jambul2, ekor, sayap_*, kaki_*, telapak_*.
Klip: Diam, Jalan, Mengepak, Jambul Mengembang.  python3 kakatua.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'putih': mat('#f6f4ec', .85), 'kuning': mat('#f4d23c', .8), 'kuning_pucat': mat('#f3e69a', .85),
         'garis': mat('#dcd8c8', .85), 'paruh': mat('#3a3a3f', .45), 'kaki': mat('#85827e', .7),
         'mata': mat('#0c0c0c', .2), 'cincin': mat('#bcd3e6', .6), 'kilau': mat('#ffffff', .3), 'mulut': mat('#1b1b1e', .5)}
SISI = {'kanan': -1, 'kiri': 1}
BAHU = np.array((.085, .325, .0))
JAMBUL0 = np.array((0, .452, .02)); JAMBUL1 = np.array((0, .5, -.012))

def buat():
    m = Model('Kakatua', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .22, 0))
    m.tulang('leher', 'badan', (0, .34, .03)); m.tulang('kepala', 'leher', (0, .4, .045))
    m.tulang('paruh_bawah', 'kepala', (0, .384, .09)); m.tulang('ekor', 'badan', (0, .2, -.06))
    m.tulang('jambul1', 'kepala', tuple(JAMBUL0)); m.tulang('jambul2', 'jambul1', tuple(JAMBUL1))
    for sn, s in SISI.items():
        m.tulang('sayap_' + sn, 'badan', (s * BAHU[0], BAHU[1], BAHU[2]))
        m.tulang('kaki_' + sn, 'akar', (s * .045, .15, .0)); m.tulang('telapak_' + sn, 'kaki_' + sn, (s * .045, .024, .014))
    # badan telur tegak + dada
    m.tambah(elips((0, .25, -.005), (.093, .14, .088), rotx(.12)), 'badan', 'putih', k=.05, lentur=.08)
    m.tambah(elips((0, .29, .035), (.086, .1, .07)), 'badan', 'putih', k=.05, lentur=.07)
    # leher + kepala
    m.tambah(kapsul((0, .31, .02), (0, .375, .04), .062, .05), 'leher', 'putih', k=.04, lentur=.05)
    m.tambah(elips((0, .41, .048), (.063, .062, .066)), 'kepala', 'putih', k=.035, lentur=.045)
    # paruh bengkok: atas ikut kepala, bawah ikut paruh_bawah
    m.tambah(kapsul((0, .405, .092), (0, .398, .13), .031, .024), 'kepala', 'paruh', k=.014, lentur=.02, prioritas=.003)
    m.tambah(kapsul((0, .398, .128), (0, .372, .142), .021, .0075), 'kepala', 'paruh', k=.008, lentur=.015, prioritas=.003)
    m.tambah(elips((0, .372, .108), (.02, .0115, .03)), 'paruh_bawah', 'paruh', k=.008, lentur=.014, prioritas=.003)
    # jambul: lima helai berantai (jambul1 pangkal, jambul2 ujung), melengkung ke belakang
    for i in range(-2, 3):
        a = JAMBUL0 + (i * .013, -.005, .0 + .012 * abs(i) * 0)
        mid = np.array((i * .024, .508 - .004 * abs(i), -.012 - .01 * abs(i)))
        tip = np.array((i * .04, .535 - .014 * abs(i), -.062 - .018 * abs(i)))
        m.tambah(kapsul(a, mid, .014, .012), 'jambul1', 'kuning', k=.008, lentur=.02, prioritas=.004)
        m.tambah(kapsul(mid, tip, .012, .0035), 'jambul2', 'kuning', k=.006, lentur=.03, prioritas=.004)
    # ekor: bidang pipih menjuntai ke belakang-bawah
    m.tambah(elips((0, .14, -.115), (.045, .011, .1), rotx(.78)), 'ekor', 'putih', k=.03, lentur=.05)
    m.tambah(kapsul((0, .21, -.07), (0, .17, -.1), .04, .03), 'ekor', 'putih', k=.04, lentur=.05)
    # sayap terlipat di sisi badan: pangkal menyatu di bahu, bilah bulu menonjol tipis
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .082, .325, .0), (s * .105, .3, -.03), .02, .016), 'sayap_' + sn, 'putih', k=.03, lentur=.03)
        m.tambah(elips((s * .104, .245, -.065), (.016, .075, .125), roty(s * .12) @ rotx(-.38)), 'sayap_' + sn, 'putih', k=.01, lentur=.035)
    # kaki: paha berbulu + tungkai abu-abu + jari (dua depan, satu atau dua belakang)
    for sn, s in SISI.items():
        m.tambah(elips((s * .05, .175, .0), (.03, .045, .04)), 'kaki_' + sn, 'putih', k=.03, lentur=.035)
        m.tambah(kapsul((s * .045, .15, .0), (s * .045, .03, .012), .02, .013), 'kaki_' + sn, 'kaki', k=.02, lentur=.03, prioritas=.001)
        a = np.array((s * .045, .024, .014))
        for tuj in ((s * .03, .008, .068), (s * .06, .008, .068), (s * .045, .008, -.034)):
            m.tambah(kapsul(a, tuj, .0095, .0065), 'telapak_' + sn, 'kaki', k=.01, lentur=.014)
    m.kurang(kotak((0, -.05, 0), (2, .1, 2), .001), k=.002)
    # ---- cat
    # tepi bulu di bawah ekor dan sayap, rona kuning pucat di pipi dan ekor
    for s in (-1, 1):
        e = np.array((s * .041, .425, .097))
        m.cat(elips(e, (.02, .022, .024)), 'cincin')
        m.cat(elips(e + (s * .001, 0, 0), (.0135, .0155, .024)), 'mata')
        m.cat(elips(e + (s * .004, .006, .0), (.0045, .0045, .024)), 'kilau')
        m.cat(elips((s * .058, .395, .035), (.012, .022, .03)), 'kuning_pucat')           # bercak pipi
        for j in range(5):                                                                   # garis bulu sayap
            p = np.array((s * .118, .3 - .045 * j, -.015 - .025 * j))
            m.cat(elips(p, (.006, .005, .06), rotx(-.38)), 'garis')
        m.cat(elips((s * .104, .17, -.12), (.02, .03, .03)), 'kuning_pucat')               # ujung sayap
    m.cat(elips((0, .115, -.12), (.03, .006, .07), rotx(.78)), 'kuning_pucat')              # bawah ekor
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - .378) - .0016, np.abs(P[:, 0]) - .03) + np.where(P[:, 2] > .088, 0, 1)), 'mulut')
    m.perhalus = 1
    return m

KAKI = ['telapak_kanan', 'telapak_kiri']

def diam_sudut(t, D=3.0):
    return {'badan': (.025 * gel(t, D), 0, 0), 'leher': (.04 * gel(t, D, 1, .6), .12 * gel(t, D, 1, 1.2), 0),
            'kepala': (.05 * gel(t, D, 2), .22 * gel(t, D, 1, 1.6), .05 * gel(t, D, 1)), 'ekor': (.04 * gel(t, D, 2, 1), .06 * gel(t, D), 0),
            'jambul1': (-.12 + .05 * gel(t, D, 2, .4), 0, .05 * gel(t, D, 1, .8)), 'jambul2': (-.06 + .06 * gel(t, D, 2, 1.2), 0, 0),
            'paruh_bawah': (.03 + .02 * gel(t, D, 2, .3), 0, 0)}

def sayap(o, a=0.0):
    for sn, s in SISI.items(): o['sayap_' + sn] = (0, 0, s * a)
    return o

def diam(t, D=3.0):
    return gabung(sayap(diam_sudut(t, D), .02 + .015 * gel(t, D)))

def jalan(t, D=1.0):
    o = {}
    for sn, ph0 in (('kanan', 0), ('kiri', np.pi)):
        ph = 2 * np.pi * t / D + ph0
        p = -.42 * np.sin(ph); up = lembut_pos(np.cos(ph + .25), .2)
        o['kaki_' + sn] = (p, 0, 0, 0, .026 * up, 0); o['telapak_' + sn] = (-p + .4 * up, 0, 0)
    ph = 2 * np.pi * t / D
    o.update({'badan': (.03 + .02 * np.sin(2 * ph), .06 * np.sin(ph), .1 * np.sin(ph)),
              'leher': (.08 * np.sin(2 * ph + .4), -.05 * np.sin(ph), -.06 * np.sin(ph)),
              'kepala': (-.08 * np.sin(2 * ph + .4), 0, -.04 * np.sin(ph)), 'ekor': (.06 * np.sin(2 * ph + 1), .25 * np.sin(ph + .5), 0),
              'jambul1': (-.12 + .06 * np.sin(2 * ph + .8), 0, 0), 'jambul2': (-.06 + .08 * np.sin(2 * ph + 1.6), 0, 0)})
    return gabung(sayap(o, .03 + .02 * np.sin(2 * ph)))

def mengepak(t, D=1.0):
    ph = 2 * np.pi * 2 * t / D
    f = .5 - .5 * np.cos(ph)
    e = .5 - .5 * np.cos(2 * np.pi * t / D)
    o = {'badan': (-.2 * e, 0, 0), 'leher': (-.1 * e, 0, 0), 'kepala': (.15 * e, 0, 0), 'ekor': (.12 * np.sin(ph), 0, 0),
         'jambul1': (.5 * e - .1, 0, 0), 'jambul2': (.3 * e - .05, 0, 0), 'paruh_bawah': (.2 * e, 0, 0)}
    for sn, s in SISI.items():
        o['sayap_' + sn] = (0, -s * .15 * f, s * (.02 + 1.3 * f))
        o['kaki_' + sn] = (.35 * e, 0, 0); o['telapak_' + sn] = (.25 * e, 0, 0)
    g = gabung(o); g['_bebas'] = True; g['_angkat'] = .06 * e + .02 * np.sin(ph - 1.0)
    return g

def jambul(t, D=3.6):
    """Jambul menegak dan mengembang seperti kipas, kepala sedikit mendongak dan menoleh, paruh membuka kecil."""
    e = amplop(t, D, .8, .9)
    k = ss((t - .6) / .6) * ss((D - .9 - t) / .6)          # jambul penuh
    kiri = kunci(t, [(0, 0), (1.0, 0), (1.5, .35), (2.1, -.3), (2.6, 0), (D, 0)])
    add = {'jambul1': (1.15 * k, 0, 0), 'jambul2': (.9 * k + .05 * np.sin(2 * np.pi * 3 * t) * k, 0, .0),
           'kepala': (-.14 * e, .3 * kiri, 0), 'leher': (-.08 * e, .1 * kiri, 0), 'badan': (-.04 * e, 0, 0),
           'paruh_bawah': (.3 * k * (.5 + .5 * np.sin(2 * np.pi * 2 * t)), 0, 0)}
    o = gabung(sayap(diam_sudut(t * 3.0 / D), .02), add)
    skala_tulang(o, {'jambul1': (1 + .35 * k, 1, 1), 'jambul2': (1 + .45 * k, 1, 1)})
    return o

def klip():
    return [('Diam', 3.0, diam, True), ('Jalan', 1.0, jalan, True), ('Mengepak', 1.0, mengepak, True), ('Jambul Mengembang', 3.6, jambul, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kakatua.glb'), m, klip(), res=.0026, segitiga=14000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Kakatua', 'versi': '2.0', 'kategori': 'hewan'}))
