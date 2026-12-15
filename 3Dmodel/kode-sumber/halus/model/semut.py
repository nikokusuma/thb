"""Semut v2.0 (halus): semut merah kecokelatan bertubuh tiga ruas (kepala, dada berpunuk, perut bulat meruncing) dengan pinggang
sempit, sepasang sungut bersiku, sepasang rahang yang bisa membuka-menutup, mata majemuk hitam (cat), pita terang di perut (cat),
dan enam kaki beruas (paha, betis, telapak). Seluruh tubuh dan kaki = satu permukaan mulus.
Tulang: akar, badan (dada), kepala, perut, antena1/antena2 x2, rahang x2, paha/betis/telapak x (depan, tengah, belakang) x (kanan, kiri).
Klip: Diam, Jalan (gaya tripod: tiga kaki melangkah bergantian), Meraba (kaki depan terangkat, sungut menyapu, rahang bergerak).
python3 semut.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'badan': mat('#8c3a1d', .55), 'perut': mat('#5c2616', .5), 'pita': mat('#8a3c22', .5), 'kaki': mat('#6e2e18', .55),
         'mata': mat('#0e0c0c', .2), 'kilau': mat('#ffffff', .3), 'rahang': mat('#e0b97a', .5), 'sungut': mat('#6e2e18', .55)}
SISI = {'kanan': -1, 'kiri': 1}
RUAS = {'depan': (.075, .05, .10), 'tengah': (.035, .0, .03), 'belakang': (-.005, -.05, -.10)}   # z pinggul, geser lutut, geser telapak

def buat():
    m = Model('Semut', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .12, .03))
    m.tulang('kepala', 'badan', (0, .12, .105)); m.tulang('perut', 'badan', (0, .118, -.045))
    for sn, s in SISI.items():
        m.tulang('antena1_' + sn, 'kepala', (s * .018, .14, .165)); m.tulang('antena2_' + sn, 'antena1_' + sn, (s * .042, .192, .212))
        m.tulang('rahang_' + sn, 'kepala', (s * .014, .105, .178))
        for ln, (zi, dk, df) in RUAS.items():
            H = np.array((s * .03, .1, zi)); K = np.array((s * .088, .168, zi + dk)); F = np.array((s * .14, .014, zi + df))
            m.tulang('paha_%s_%s' % (ln, sn), 'badan', tuple(H)); m.tulang('betis_%s_%s' % (ln, sn), 'paha_%s_%s' % (ln, sn), tuple(K))
            m.tulang('telapak_%s_%s' % (ln, sn), 'betis_%s_%s' % (ln, sn), tuple(F))
            m.tambah(kapsul(H, K, .015, .011), 'paha_%s_%s' % (ln, sn), 'kaki', k=.02, lentur=.02)
            m.tambah(kapsul(K, F + (0, .004, 0), .0105, .0065), 'betis_%s_%s' % (ln, sn), 'kaki', k=.012, lentur=.02)
            m.tambah(elips(F + (0, .005, .004), (.011, .0075, .016)), 'telapak_%s_%s' % (ln, sn), 'kaki', k=.008, lentur=.012)
    # kepala, dada berpunuk, pinggang, perut
    m.tambah(elips((0, .122, .118), (.042, .04, .047)), 'kepala', 'badan', k=.03, lentur=.03)
    m.tambah(elips((0, .106, .15), (.03, .024, .028)), 'kepala', 'badan', k=.03, lentur=.025)
    m.tambah(elips((0, .126, .035), (.036, .042, .072)), 'badan', 'badan', k=.03, lentur=.04)
    m.tambah(elips((0, .142, .05), (.03, .03, .04)), 'badan', 'badan', k=.03, lentur=.04)
    m.tambah(elips((0, .118, -.043), (.016, .022, .022)), 'perut', 'perut', k=.012, lentur=.02)
    m.tambah(elips((0, .116, -.125), (.058, .058, .098)), 'perut', 'perut', k=.04, lentur=.04)
    m.tambah(elips((0, .108, -.205), (.022, .022, .035)), 'perut', 'perut', k=.03, lentur=.03)
    # sungut (siku) dan rahang
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .018, .14, .165), (s * .042, .192, .212), .01, .008), 'antena1_' + sn, 'sungut', k=.012, lentur=.02)
        m.tambah(kapsul((s * .042, .192, .212), (s * .03, .222, .282), .0075, .0055), 'antena2_' + sn, 'sungut', k=.008, lentur=.02)
        m.tambah(elips((s * .03, .224, .286), (.0075, .0075, .012)), 'antena2_' + sn, 'sungut', k=.008, lentur=.02)
        m.tambah(kapsul((s * .016, .105, .178), (s * .034, .1, .214), .0115, .0065), 'rahang_' + sn, 'rahang', k=.006, lentur=.012, prioritas=.003)
        m.tambah(kapsul((s * .034, .1, .214), (s * .014, .099, .238), .0065, .0035), 'rahang_' + sn, 'rahang', k=.004, lentur=.012, prioritas=.003)
    m.kurang(kotak((0, -.05, 0), (1, .1, 1), .001), k=.001)
    # cat: pita perut, mata majemuk
    for zc in (-.085, -.115, -.145, -.175):
        m.cat(daerah(lambda P, zc=zc: np.where(P[:, 2] < -.06, np.abs(P[:, 2] - zc) - .007, 1.0), (-.1, .0, zc - .02), (.1, .3, zc + .02)), 'pita')
    for s in (-1, 1):
        e = np.array((s * .0385, .13, .128))
        m.cat(elips(e, (.0125, .018, .022)), 'mata')
        m.cat(elips(e + (s * .005, .006, .012), (.0045, .0045, .0045)), 'kilau')
    m.perhalus = 1
    return m

LEGS = ['%s_%s' % (l, sn) for l in RUAS for sn in SISI]
KAKI = ['telapak_' + n for n in LEGS]
GRUP_A = {'depan_kiri', 'tengah_kanan', 'belakang_kiri'}

def antena(t, D, amp=1.0, f=1):
    o = {}
    for sn, s in SISI.items():
        ph = s * .8
        o['antena1_' + sn] = (amp * .12 * gel(t, D, f, ph), s * amp * .16 * gel(t, D, f, ph + 1.2), 0)
        o['antena2_' + sn] = (amp * .3 * gel(t, D, 2 * f, ph + .5), s * amp * .2 * gel(t, D, f, ph + .3), 0)
    return o

def diam_o(t, D=3.0):
    o = antena(t, D)
    o.update({'badan': (.012 * gel(t, D, 2), 0, .006 * gel(t, D)), 'kepala': (.05 * gel(t, D, 1, .8), .1 * gel(t, D, 1, 1.9), 0),
              'perut': (.03 * gel(t, D, 2, .6), 0, 0)})
    for sn, s in SISI.items():
        o['rahang_' + sn] = (0, -s * (.02 + .02 * gel(t, D, 3, s)), 0)
    return o

def diam(t, D=3.0):
    return gabung(diam_o(t, D))

def jalan(t, D=1.1):
    ph0 = 2 * np.pi * t / D; o = {}
    A = {'depan': .42, 'tengah': .3, 'belakang': .42}
    for ln in RUAS:
        for sn, s in SISI.items():
            ph = ph0 + (0 if ('%s_%s' % (ln, sn)) in GRUP_A else np.pi)
            f = A[ln] * np.sin(ph); ang = lembut_pos(np.cos(ph), .5)
            nm = '%s_%s' % (ln, sn)
            o['paha_' + nm] = (0, -s * f, s * .6 * ang)
            o['betis_' + nm] = (0, 0, s * .55 * ang)
    o['badan'] = (.012 * np.sin(2 * ph0), .05 * np.sin(ph0), .035 * np.sin(ph0 + .6))
    o['perut'] = (.025 * np.sin(2 * ph0 + .5), -.09 * np.sin(ph0), 0)
    o['kepala'] = (.03 * np.sin(2 * ph0 + 1), -.05 * np.sin(ph0), 0)
    for k, v in antena(t, D, 1.0, 1).items(): o[k] = v
    return gabung(o)

def meraba(t, D=4.0):
    a = ss(t / .8) * ss((D - t) / .8)
    ketuk = np.sin(2 * np.pi * 3 * (t - .8) / (D - 1.6)) * a * (1 if .8 < t < D - .8 else 0)
    add = {'badan': (-.14 * a, 0, 0), 'kepala': (-.12 * a + .06 * ketuk, 0, 0), 'perut': (.08 * a, 0, 0)}
    for sn, s in SISI.items():
        add['paha_depan_' + sn] = (-.2 * a, -s * (.25 * ketuk), s * .95 * a)
        add['betis_depan_' + sn] = (0, 0, s * (.7 * a + .25 * ketuk))
        add['rahang_' + sn] = (0, -s * .45 * (.5 + .5 * np.sin(2 * np.pi * 4 * t / D)) * a, 0)
        add['antena1_' + sn] = (-.2 * a + .12 * gel(t, D, 2, s) * a, s * .35 * gel(t, D, 3, s * .9) * a, 0)
        add['antena2_' + sn] = (.3 * gel(t, D, 4, s) * a, s * .3 * gel(t, D, 3, s + 1) * a, 0)
    return gabung(diam_o(t * 3.0 / D), add)

def klip():
    return [('Diam', 3.0, diam, True), ('Jalan', 1.1, jalan, True), ('Meraba', 4.0, meraba, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'semut.glb'), m, klip(), res=.0028, segitiga=9000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3] - .0096), info={'nama': 'Semut', 'versi': '2.0', 'kategori': 'hewan'}))
