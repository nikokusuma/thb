"""Pohon v2.0 (halus): pohon rindang berbatang cokelat dengan akar papan dan tajuk hijau lebat.
Batang, akar papan, 4 dahan dan tajuk (gumpalan daun yang dilebur menjadi satu awan daun) adalah
SATU permukaan mulus yang melentur di tulang batang dan dahan. Bercak daun hijau terang dicat rata
di bagian atas gumpalan (bukan tonjolan tempelan).
Tulang lama tetap: akar, batang_1-3, pucuk, dahan_1-4.  Klip: Diam, Angin.
python3 pohon.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan, kurva_buka

BAHAN = {'kayu': mat('#6b4a27', .85), 'daun': mat('#3f8f38', .7), 'daun_terang': mat('#61ad45', .7)}

# dahan: (tulang, pangkal di batang, ujung, induk)
DAHAN = [('dahan_1', (0, 1.9, .02), (-1.05, 2.95, .35), 'batang_2'),
         ('dahan_4', (0, 2.1, 0), (1.0, 3.05, -.25), 'batang_2'),
         ('dahan_2', (.02, 2.6, .05), (.35, 3.45, .95), 'batang_3'),
         ('dahan_3', (.03, 2.85, .03), (-.35, 3.65, -.9), 'batang_3')]

# gumpalan daun: (pusat, jari-jari, tulang)
GUMPAL = [((0, 4.1, 0), (1.05, .75, 1.0), 'pucuk'), ((.05, 4.75, .05), (.75, .5, .72), 'pucuk'),
          ((-1.2, 3.25, .38), (.68, .5, .64), 'dahan_1'), ((1.15, 3.4, -.28), (.68, .5, .64), 'dahan_4'),
          ((.4, 3.75, 1.1), (.64, .48, .6), 'dahan_2'), ((-.4, 3.95, -1.05), (.64, .48, .6), 'dahan_3'),
          ((-.7, 3.55, .85), (.5, .42, .5), 'dahan_1'), ((.85, 3.75, .7), (.5, .42, .5), 'dahan_2'),
          ((.75, 3.8, -.85), (.5, .42, .5), 'dahan_4'), ((-.95, 3.75, -.6), (.5, .42, .5), 'dahan_3'),
          ((.85, 4.35, .3), (.55, .45, .55), 'pucuk'), ((-.85, 4.35, -.15), (.55, .45, .55), 'pucuk'),
          ((.35, 4.5, -.75), (.5, .42, .5), 'pucuk'), ((-.35, 4.3, .75), (.52, .44, .5), 'pucuk'),
          ((-.4, 5.1, -.2), (.4, .32, .4), 'pucuk'), ((.45, 5.0, .3), (.4, .32, .4), 'pucuk')]


def buat():
    m = ModelTumbuhan('Pohon', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('batang_1', 'akar', (0, 0, 0))
    m.tulang('batang_2', 'batang_1', (0, 1.2, 0))
    m.tulang('batang_3', 'batang_2', (0, 2.3, .05))
    m.tulang('pucuk', 'batang_3', (.05, 3.2, 0))
    for b, p, _, ind in DAHAN: m.tulang(b, ind, p)

    # tajuk: gumpalan daun dilebur menjadi satu awan daun (dibuat lebih dulu; kayu masuk ke dalamnya)
    for c, r, b in GUMPAL:
        m.tambah(elips(c, r), b, 'daun', k=.3, lentur=.5, prioritas=.03)
    # batang: kurva lembut yang meruncing ke atas
    P = kurva_buka([(0, -.05, 0), (0, 1.2, 0), (0, 2.3, .05), (.05, 3.3, 0), (.05, 3.9, 0)], 5)
    for j in range(len(P) - 1):
        y = (P[j][1] + P[j + 1][1]) / 2
        tl = 'batang_1' if y < 1.2 else ('batang_2' if y < 2.3 else ('batang_3' if y < 3.2 else 'pucuk'))
        r = lambda yy: .2 - .09 * np.clip(yy / 3.9, 0, 1) ** .7
        m.tambah(kapsul(P[j], P[j + 1], r(P[j][1]), r(P[j + 1][1])), tl, 'kayu', k=0, lentur=.35)
    # pangkal batang melebar, lalu 5 akar rendah yang menjalar dan menyatu mulus
    m.tambah(elips((0, .05, 0), (.33, .32, .33)), 'batang_1', 'kayu', k=.14, lentur=.3)
    for i in range(5):
        a = 2 * np.pi * i / 5 + .4; d = np.array([np.cos(a), 0, np.sin(a)])
        m.tambah(kapsul(d * .2 + (0, .14, 0), d * .55 + (0, .02, 0), .075, .04), 'batang_1', 'kayu', k=.1, lentur=.3)
    m.kurang(kotak((0, -.5, 0), (4, 1, 4), .001), k=.015)
    # dahan: melengkung sedikit ke atas, menyatu dengan batang
    for b, p, q, _ in DAHAN:
        p = np.array(p, float); q = np.array(q, float)
        mid = p + (q - p) * .5 + (0, .12, 0)
        m.tambah(kapsul(p, mid, .085, .065), b, 'kayu', k=.06, lentur=.25)
        m.tambah(kapsul(mid, q, .065, .045), b, 'kayu', k=.0, lentur=.25)
    # bercak hijau terang di bagian atas gumpalan (cat rata)
    for c, r, b in GUMPAL:
        c = np.array(c, float); r = np.array(r, float)
        m.cat(elips(c + (r[0] * .15, r[1] * .75, r[2] * .12), r * (.55, .4, .52)), 'daun_terang')
    m.perhalus = 1; m.rapikan = 25; m.rapikan_cos = .3
    return m


def klip():
    def diam(t, D=4.0):
        o = {'batang_2': (.006 * gel(t, D, 1, .5), 0, .008 * gel(t, D, 1)),
             'batang_3': (.006 * gel(t, D, 1, 1.1), 0, .01 * gel(t, D, 1, -.4)),
             'pucuk': (.01 * gel(t, D, 1, 1.6), 0, .012 * gel(t, D, 1, -.9))}
        for i, (b, *_rest) in enumerate(DAHAN):
            o[b] = (.012 * gel(t, D, 1, i * 1.3), 0, .015 * gel(t, D, 1, i * 1.3 + .7))
        return gabung(o)

    def angin(t, D=2.0):
        o = {'batang_2': (.008 * gel(t, D, 1, .3), 0, -.02 + .012 * gel(t, D, 1)),
             'batang_3': (.01 * gel(t, D, 1, .8), 0, -.025 + .016 * gel(t, D, 1, -.5)),
             'pucuk': (.015 * gel(t, D, 1, 1.3), .02 * gel(t, D, 1, -.3), -.035 + .025 * gel(t, D, 1, -1.0))}
        for i, (b, *_rest) in enumerate(DAHAN):
            o[b] = (.03 * gel(t, D, 2, i * 1.7), 0, -.03 + .045 * gel(t, D, 1, -.6 - i * .5))
        return gabung(o)
    return [('Diam', 4.0, diam, True), ('Angin', 2.0, angin, True)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'pohon.glb'), m, klip(), res=.018, segitiga=26000,
                    info={'nama': 'Pohon', 'versi': '2.0', 'kategori': 'tanaman'}))
