"""Angklung v2.0 (halus): alat musik bambu tradisional Jawa Barat. Bingkai bambu + kaki kayu (satu permukaan),
tiga tabung bambu berbeda panjang yang bergoyang di alurnya (masing-masing satu tulang), rumbai benang berayun.
Klip: Diam, Bergetar (semua tabung bergetar), Bunyi Berurutan (tabung bergetar satu per satu, rendah ke tinggi).
python3 angklung.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'bambu': mat('#dcc56b', .55), 'ruas': mat('#a9822f', .6), 'bambu2': mat('#cdb35a', .55), 'kayu': mat('#8a5a2b', .65),
         'kayu2': mat('#6b4220', .7), 'rotan': mat('#b98a4e', .75), 'benang': mat('#e8742a', .8), 'benang2': mat('#f2b632', .8),
         'gelap': mat('#3b2a1a', .8)}

XB = 0.19                                    # setengah lebar bingkai
Y_BAWAH, Y_ATAS = .10, .88
TABUNG = [dict(x=-.105, atas=.80, r=.026, ring=.745, tulang='tabung_1'),
          dict(x=0.0,   atas=.64, r=.021, ring=.585, tulang='tabung_2'),
          dict(x=.105,  atas=.50, r=.017, ring=.445, tulang='tabung_3')]
X_RUMBAI = .153

def buat():
    m = Model('Angklung', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    for t in TABUNG: m.tulang(t['tulang'], 'akar', (t['x'], .125, 0))
    m.tulang('rumbai', 'akar', (X_RUMBAI, Y_ATAS - .01, 0))
    # ---- bingkai: dua tiang bambu + palang atas + palang bawah kayu + kaki kayu (satu permukaan)
    for s in (-1, 1):
        m.tambah(kapsul((s * XB, .03, 0), (s * XB, Y_ATAS, 0), .0135), 'akar', 'bambu2', k=.012, lentur=.01)
        m.tambah(kapsul((s * XB, .022, -.15), (s * XB, .022, .15), .02), 'akar', 'kayu', k=.02, lentur=.01)
    m.tambah(kapsul((-XB, Y_ATAS, 0), (XB, Y_ATAS, 0), .0135), 'akar', 'bambu2', k=.012, lentur=.01)
    m.tambah(kotak((0, Y_BAWAH, 0), (2 * XB + .02, .05, .046), .014), 'akar', 'kayu', k=.012, lentur=.01)
    # cat bingkai: ruas bambu pada tiang dan palang atas, alur gelap tempat tabung duduk
    for yn in (.30, .52, .72):
        m.cat(daerah(lambda P, yn=yn: np.maximum(np.abs(P[:, 1] - yn) - .005, np.abs(P[:, 0]) - XB - .03), (-.3, yn - .01, -.1), (.3, yn + .01, .1)), 'ruas')
    for t in TABUNG:
        m.cat(daerah(lambda P, t=t: np.maximum(np.linalg.norm(P[:, [0, 2]] - [t['x'], 0], axis=1) - t['r'] - .006, np.abs(P[:, 1] - (Y_BAWAH + .025)) - .008),
                     (t['x'] - .05, Y_BAWAH, -.05), (t['x'] + .05, Y_BAWAH + .05, .05)), 'gelap')
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 2]) - .03, np.abs(np.abs(P[:, 0]) - XB) - .04) + np.where(P[:, 1] < .06, 0, 1), (-.3, 0, -.2), (.3, .06, .2)), 'kayu2')
    m.kurang(kotak((0, -.1, 0), (3, .2, 3), .001), k=.006)     # tapak rata di lantai
    # ---- tabung bambu (kaku, satu tulang tiap tabung)
    for t in TABUNG:
        x, ya, r = t['x'], t['atas'], t['r']
        b = Bagian(BAHAN, res=.0021, segitiga=2000); b.perhalus = 0
        b.tambah(silinder((x, .112, 0), (x, ya, 0), r, r * .55), None, 'bambu', k=.004)
        for yn in np.arange(.22, ya - .03, .16):
            b.cat(daerah(lambda P, yn=yn: np.abs(P[:, 1] - yn) - .0045, (x - .1, yn - .01, -.1), (x + .1, yn + .01, .1)), 'ruas')
        b.cat(daerah(lambda P: P[:, 1] - .13, (x - .1, .0, -.1), (x + .1, .2, .1)), 'gelap')               # pangkal tabung di alur
        b.tambah(torus((x, t['ring'], 0), r + .0035, .0055), None, 'rotan', k=.002)                       # cincin rotan
        b.tambah(kapsul((x, t['ring'] + .004, -r - .004), (x, Y_ATAS - .002, -.003), .0042), None, 'rotan', k=.003)   # tali ke palang atas
        m.pasang(b, t['tulang'])
    # ---- rumbai benang oranye di palang atas
    rb = Bagian(BAHAN, res=.0013, segitiga=2000); rb.perhalus = 1
    x0 = X_RUMBAI; yk = Y_ATAS - .045
    rb.tambah(kapsul((x0, Y_ATAS - .005, .0), (x0, yk + .012, 0), .0045), None, 'rotan', k=.003)
    rb.tambah(elips((x0, yk, 0), (.013, .018, .013)), None, 'benang2', k=.004)
    for i in range(9):
        a = 2 * np.pi * i / 9; ca, sa = np.cos(a), np.sin(a)
        rb.tambah(kapsul((x0 + ca * .007, yk - .01, sa * .007), (x0 + ca * .0165, yk - .14 - .008 * (i % 3), sa * .0165), .0036, .0028), None, 'benang', k=.002)
    rb.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - (yk - .018)) - .0035, 0 * P[:, 0]), (x0 - .03, yk - .03, -.03), (x0 + .03, yk, .03)), 'benang2')
    m.pasang(rb, 'rumbai')
    m.sisi_maks = .05; m.perhalus = 1
    return m

def klip(m):
    D0 = 4.0
    def diam(t):
        o = {'rumbai': (0, 0, .05 * gel(t, D0, 1, .4))}
        for i, tb in enumerate(TABUNG):
            o[tb['tulang']] = (0, 0, .006 * gel(t, D0, 1, 1.7 * i))
        return gabung(o)
    def getar_tabung(t, D, f, A, fase, e):
        return A * e * np.sin(2 * np.pi * f * t + fase)
    Dg = 3.0
    def bergetar(t):
        e = amplop(t, Dg, .6, .6)
        o = {'rumbai': (.0, 0, .3 * e * np.sin(2 * np.pi * 3 * t / 1.0 + 1))}
        for i, tb in enumerate(TABUNG):
            f = 4.0 + .5 * i
            o[tb['tulang']] = (0, 0, getar_tabung(t, Dg, f, .05 - .008 * i, 1.3 * i, e) + .006 * gel(t * D0 / Dg, D0, 1, 1.7 * i) * (1 - e))
        return gabung(o)
    Db = 5.4
    def berurutan(t):
        o = {}
        r = 0
        for i, tb in enumerate(TABUNG):
            t0 = .6 + 1.4 * (2 - i)                    # tabung terpanjang (nada rendah) dahulu? urut dari panjang ke pendek
            t0 = .5 + 1.5 * i
            e = amplop(t - t0, 1.5, .35, .6) if 0 <= t - t0 <= 1.5 else 0.0
            r += e
            o[tb['tulang']] = (0, 0, .06 * e * np.sin(2 * np.pi * 4.5 * (t - t0)) + .006 * gel(t * D0 / Db, D0, 1, 1.7 * i) * (1 - e))
        o['rumbai'] = (0, 0, .05 * gel(t * D0 / Db, D0, 1, .4) + .12 * min(r, 1) * np.sin(2 * np.pi * 2 * t / Db * 2))
        return gabung(o)
    return [('Diam', D0, diam, True), ('Bergetar', Dg, bergetar, False), ('Bunyi Berurutan', Db, berurutan, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'angklung.glb'), m, klip(m), res=.0034, segitiga=7000, fps=30,
                    info={'nama': 'Angklung', 'versi': '2.0', 'kategori': 'benda'}))
