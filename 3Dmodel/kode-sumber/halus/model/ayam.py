"""Ayam v2.0 (halus): ayam jago bertubuh cokelat kemerahan, bulu leher keemasan (cat), dada gelap (cat), jengger dan pial merah,
paruh kuning, mata hitam bercincin kuning (cat), sayap terlipat di sisi badan, ekor melengkung dari tiga bulu panjang
hijau tua dan cokelat jingga, kaki kuning bercakar empat jari. Badan, leher, kepala, jengger, paruh, sayap, ekor, dan kaki
= satu permukaan mulus; sayap diberi celah tipis supaya bisa dikepakkan tanpa merobek badan.
Tulang: akar, badan, leher, kepala, paruh_bawah, ekor, sayap_kanan/kiri, kaki_kanan/kiri, telapak_kanan/kiri.
Klip: Diam, Jalan (kepala mengangguk), Mematuk (menunduk mematuk tanah tiga kali), Berkokok (dada membusung, paruh terbuka).
python3 ayam.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'bulu': mat('#b4522a', .85), 'emas': mat('#e5a52c', .85), 'dada': mat('#5a2a1c', .85), 'sayap': mat('#8e3d20', .85),
         'ekor': mat('#1b4f44', .6), 'ekor2': mat('#c4651f', .75), 'merah': mat('#d92b2b', .6), 'paruh': mat('#f2b43a', .5),
         'kaki': mat('#e6b848', .6), 'mata': mat('#0d0d0d', .2), 'kilau': mat('#ffffff', .3), 'cincin': mat('#f4c84a', .5),
         'putih': mat('#f4efe6', .6)}
SISI = {'kanan': -1, 'kiri': 1}

def buat():
    m = Model('Ayam', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .27, 0))
    m.tulang('leher', 'badan', (0, .40, .13)); m.tulang('kepala', 'leher', (0, .54, .19))
    m.tulang('paruh_bawah', 'kepala', (0, .562, .255)); m.tulang('ekor', 'badan', (0, .36, -.2))
    for sn, s in SISI.items():
        m.tulang('sayap_' + sn, 'badan', (s * .12, .36, .0))
        m.tulang('kaki_' + sn, 'akar', (s * .075, .2, .0)); m.tulang('telapak_' + sn, 'kaki_' + sn, (s * .075, .045, .015))
    # badan: punggung, dada membusung, pantat
    m.tambah(elips((0, .30, -.03), (.125, .115, .2), rotx(-.12)), 'badan', 'bulu', k=.05, lentur=.08)
    m.tambah(elips((0, .31, .11), (.115, .125, .11)), 'badan', 'bulu', k=.06, lentur=.08)
    m.tambah(elips((0, .31, -.17), (.09, .09, .1)), 'badan', 'bulu', k=.05, lentur=.07)
    # leher + bulu leher
    m.tambah(kapsul((0, .38, .12), (0, .52, .19), .064, .046), 'leher', 'bulu', k=.05, lentur=.06)
    m.tambah(elips((0, .455, .085), (.088, .1, .085)), 'leher', 'bulu', k=.05, lentur=.07)
    # kepala + jengger + pial + paruh
    m.tambah(elips((0, .585, .205), (.047, .052, .058)), 'kepala', 'bulu', k=.035, lentur=.04)
    m.tambah(kapsul((0, .632, .168), (0, .628, .25), .017), 'kepala', 'merah', k=.012, lentur=.03, prioritas=.004)
    for z, h in ((.172, .03), (.195, .046), (.22, .052), (.243, .038)):
        m.tambah(elips((0, .632 + h * .35, z), (.0135, h, .022)), 'kepala', 'merah', k=.012, lentur=.03, prioritas=.004)
    m.tambah(elips((0, .532, .247), (.014, .03, .016)), 'kepala', 'merah', k=.012, lentur=.03, prioritas=.004)
    m.tambah(kapsul((0, .58, .246), (0, .57, .31), .025, .008), 'kepala', 'paruh', k=.012, lentur=.02, prioritas=.004)
    m.tambah(kapsul((0, .552, .252), (0, .547, .294), .016, .007), 'paruh_bawah', 'paruh', k=.004, lentur=.01, prioritas=.004)
    # sayap terlipat (celah tipis dengan badan)
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .1, .37, .03), (s * .137, .345, .0), .022, .019), 'sayap_' + sn, 'sayap', k=.03, lentur=.03)
        m.tambah(elips((s * .142, .31, -.06), (.022, .078, .15), roty(s * .1) @ rotx(.12)), 'sayap_' + sn, 'sayap', k=.008, lentur=.03)
    # ekor: tiga bulu panjang melengkung (pipih ke samping, seperti bilah bulu)
    def bulu(pts, lebar, tebal, bahan):
        for i in range(len(pts) - 1):
            p0, p1 = np.array(pts[i], float), np.array(pts[i + 1], float); d = p1 - p0; L = np.linalg.norm(d)
            w = lebar[i] + (lebar[i + 1] - lebar[i]) * .5
            m.tambah(elips((p0 + p1) / 2, (w, L / 2 + .022, tebal), sumbu(d, (1, 0, 0))), 'ekor', bahan, k=.02, lentur=.05)
    bulu([(0, .385, -.19), (0, .435, -.31), (0, .54, -.375), (0, .65, -.345), (0, .715, -.27)], (.05, .045, .04, .032, .022), .018, 'ekor')
    for sx in (-1, 1):
        bulu([(sx * .02, .38, -.19), (sx * .05, .425, -.3), (sx * .075, .5, -.352), (sx * .088, .585, -.34)], (.042, .038, .032, .022), .016, 'ekor2')
    # kaki: paha berbulu + betis kuning + jari
    for sn, s in SISI.items():
        m.tambah(elips((s * .075, .215, -.01), (.055, .07, .075)), 'badan', 'bulu', k=.04, lentur=.05)
        m.tambah(kapsul((s * .075, .185, 0), (s * .075, .05, .012), .023, .017), 'kaki_' + sn, 'kaki', k=.03, lentur=.035, prioritas=.002)
        m.tambah(kapsul((s * .075, .05, .012), (s * .075, .03, .03), .018, .014), 'telapak_' + sn, 'kaki', k=.012, lentur=.02)
        for dx in (-.034, 0, .034):
            m.tambah(kapsul((s * .075, .03, .025), (s * .075 + dx, .011, .097), .014, .01), 'telapak_' + sn, 'kaki', k=.008, lentur=.015)
        m.tambah(kapsul((s * .075, .03, .02), (s * .075, .012, -.038), .013, .009), 'telapak_' + sn, 'kaki', k=.008, lentur=.015)
    m.kurang(kotak((0, -.05, 0), (2, .1, 2), .001), k=.001)
    # ---- cat: bulu leher emas, dada gelap, bulu sayap, mata, daun telinga
    m.cat(elips((0, .455, .085), (.108, .105, .115)), 'emas')
    m.cat(elips((0, .27, .165), (.135, .14, .1)), 'dada')
    for s in (-1, 1):
        e = np.array((s * .04, .596, .238))
        m.cat(elips(e, (.0145, .0175, .02)), 'cincin')
        m.cat(elips(e + (s * .003, 0, .004), (.0095, .012, .016)), 'mata')
        m.cat(elips(e + (s * .006, .005, .012), (.0035, .0035, .0035)), 'kilau')
        m.cat(elips((s * .046, .562, .182), (.008, .014, .014)), 'putih')
    m.perhalus = 1
    return m

KAKI = ['telapak_kanan', 'telapak_kiri']

def sayap(o, a=0.0, geser=0.0):
    for sn, s in SISI.items(): o['sayap_' + sn] = (0, 0, s * a)
    return o

def diam_sudut(t, D=2.8):
    return {'badan': (.015 * gel(t, D), 0, 0), 'leher': (.04 * gel(t, D, 1, .6), .12 * gel(t, D, 1, 1.2), 0),
            'kepala': (.05 * gel(t, D, 2), .3 * gel(t, D, 1, 1.6), .06 * gel(t, D, 1)), 'ekor': (.04 * gel(t, D, 2, 1), .05 * gel(t, D, 1), 0)}

def diam(t, D=2.8):
    return gabung(sayap(diam_sudut(t, D), .02 + .015 * gel(t, D)))

def jalan(t, D=.8):
    ph = 2 * np.pi * t / D; o = {}
    for sn, ph0 in (('kanan', 0), ('kiri', np.pi)):
        p = 2 * np.pi * t / D + ph0
        s_ = -.5 * np.sin(p); up = lembut_pos(np.cos(p + .25), .2)
        o['kaki_' + sn] = (s_, 0, 0, 0, .03 * up, 0); o['telapak_' + sn] = (-s_ + .45 * up, 0, 0)
    o.update({'badan': (.03 + .02 * np.sin(2 * ph), .06 * np.sin(ph), .07 * np.sin(ph)),
              'leher': (.16 * np.sin(2 * ph + .5), -.05 * np.sin(ph), -.04 * np.sin(ph)),
              'kepala': (-.12 * np.sin(2 * ph + .5), 0, -.03 * np.sin(ph)), 'ekor': (.06 * np.sin(2 * ph + 1), .12 * np.sin(ph + .5), 0)})
    return gabung(sayap(o, .03 + .015 * np.sin(2 * ph)))

def mematuk(t, D=3.0):
    a = ss(t / .6) * ss((D - t) / .6)
    k = np.sin(np.pi * np.clip((t - .6) / 1.7, 0, 1) * 3) ** 2 * a
    add = {'badan': (.42 * a, 0, 0), 'leher': (.8 * a + .14 * k, 0, 0), 'kepala': (.32 * a - .1 * k, 0, 0),
           'paruh_bawah': (.3 * k, 0, 0), 'ekor': (-.3 * a, 0, 0)}
    return gabung(sayap(diam_sudut(0), .02), add)

def berkokok(t, D=3.6):
    a = ss(t / .7) * ss((D - t) / .7)
    buka = kunci(t, [(0, 0), (.7, 0), (1.0, 1), (1.3, .5), (1.6, 1), (1.9, .55), (2.2, 1), (2.6, 0), (D, 0)])
    getar = .03 * np.sin(2 * np.pi * 9 * t / D) * a * (1 if 1.0 < t < 2.6 else 0)
    add = {'badan': (-.22 * a, 0, 0), 'leher': (-.45 * a, 0, 0), 'kepala': (-.6 * a + getar, 0, 0),
           'paruh_bawah': (.55 * buka, 0, 0), 'ekor': (-.35 * a, 0, 0)}
    o = gabung(diam_sudut(0), add)
    for sn, s in SISI.items():
        off = O(0, 0, s * (.02 + .5 * a * ss(buka)))
        o['sayap_' + sn] = off
    return o

def klip():
    return [('Diam', 2.8, diam, True), ('Jalan', .8, jalan, True), ('Mematuk', 3.0, mematuk, False), ('Berkokok', 3.6, berkokok, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'ayam.glb'), m, klip(), res=.0036, segitiga=14000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Ayam', 'versi': '2.0', 'kategori': 'hewan'}))
