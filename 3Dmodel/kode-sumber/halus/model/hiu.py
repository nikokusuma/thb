"""Hiu v2.0 (halus): hiu abu-abu bertubuh torpedo dengan moncong runcing. Badan, sirip punggung tinggi,
sirip punggung kedua, sirip dubur, sirip ekor tak simetris (cuping atas panjang) dan sirip dada lebar =
satu permukaan mulus (sirip = pelat yang menipis ke tepi dan dilebur ke badan). Mulut berupa celah di
bawah moncong; rahang bawah ikut tulang 'rahang' sehingga bisa membuka. Perut putih (countershading),
celah insang, mata, rongga mulut merah tua dan deretan gigi putih dicat (rata, tanpa tonjolan).
Tulang lama tetap: akar, badan_2, badan_1, badan_3, ekor, sirip_kanan, sirip_kiri, rahang.
Klip: Berenang, Diam, Menggigit.  python3 hiu.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from ikan import pelat

BAHAN = {'badan': mat('#7d8994', .5), 'perut': mat('#e8edef', .55), 'sirip': mat('#6e7b87', .5),
         'insang': mat('#4a5560', .6), 'hitam': mat('#0e0e10', .2), 'mulut': mat('#5a2026', .7),
         'gigi': mat('#fbfbf6', .35)}
SISI = {'kanan': -1, 'kiri': 1}
Y0 = .42
# celah mulut (elips pipih) di bawah moncong
MC, MR = np.array((0, .258, 1.02)), np.array((.175, .032, .27))
CELAH = elips(MC, MR, rotx(-.1))

def bobot_rahang(m, V, J4, W4):
    """Bagian di bawah celah mulut (dan di depan engsel) ikut tulang rahang, peralihannya halus."""
    j = m.names.index('rahang')
    q = (V - MC) @ rotx(-.1)
    w = ss((-q[:, 1] + .006) / .045) * ss((V[:, 2] - .74) / .14) * ss((1.27 - V[:, 2]) / .07) * ss((.62 - V[:, 1]) / .05)
    W = np.zeros((len(V), len(m.names)))
    for k in range(4): np.add.at(W, (np.arange(len(V)), J4[:, k].astype(int)), W4[:, k])
    W *= (1 - w)[:, None]; W[:, j] += w
    top = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, top, 1); w4[w4 < .01] = 0
    return top.astype(np.uint8), w4 / w4.sum(1, keepdims=True)

def buat():
    m = Model('Hiu', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan_2', 'akar', (0, Y0, 0))
    m.tulang('badan_1', 'badan_2', (0, Y0, .45)); m.tulang('badan_3', 'badan_2', (0, Y0, -.66))
    m.tulang('ekor', 'badan_3', (0, Y0, -1.2))
    for sn, s in SISI.items(): m.tulang('sirip_' + sn, 'badan_2', (s * .252, .288, .15))
    m.tulang('rahang', 'badan_1', (0, .25, .76))
    # badan torpedo
    m.tambah(elips((0, Y0 + .02, .98), (.25, .235, .68)), 'badan_1', 'badan', k=.2, lentur=.3)
    m.tambah(elips((0, Y0, .08), (.31, .31, .85)), 'badan_2', 'badan', k=.2, lentur=.35)
    m.tambah(elips((0, Y0 + .02, -.72), (.19, .2, .62)), 'badan_3', 'badan', k=.2, lentur=.3)
    m.tambah(kapsul((0, Y0 + .03, -1.05), (0, Y0 + .08, -1.36), .11, .055), 'ekor', 'badan', k=.1, lentur=.15)
    Z = (0, 0, -1.); Yv = (0, 1., 0)
    S = []
    def sirip(b, tl, k, lentur): S.append(b); m.tambah(b, tl, 'sirip', k=k, lentur=lentur)
    sirip(pelat((0, Y0 + .08, -1.3), Z, Yv, [(0, .07), (.22, .3), (.5, .66), (.6, .66), (.44, .3), (.36, .04),
                                            (.46, -.24), (.4, -.28), (.16, -.12), (0, -.06)], .062, .12), 'ekor', .05, .1)
    sirip(pelat((0, Y0, 0), Z, Yv, [(-.25, .22), (.12, .68), (.3, .73), (.25, .55), (.48, .2)], .065, .12), 'badan_2', .08, .2)
    sirip(pelat((0, Y0, 0), Z, Yv, [(.86, .14), (.98, .34), (1.04, .33), (1.06, .12)], .04, .05), 'badan_3', .04, .1)
    sirip(pelat((0, Y0, 0), Z, Yv, [(.88, -.12), (1.0, -.32), (1.06, -.31), (1.08, -.1)], .04, .05), 'badan_3', .04, .1)
    for sn, s in SISI.items():
        sirip(pelat((s * .1, .2, -.55), (s * .4, -.5, -1), (s * 1, .3, 0), [(0, .05), (.24, .0), (.27, -.04), (0, -.06)], .04, .05), 'badan_3', .04, .08)
        sirip(pelat((s * .24, .3, .15), (s * 1, -.38, -.55), (0, 0, 1), [(0, .3), (.3, .05), (.68, -.38), (.62, -.44), (.3, -.3), (0, -.2)], .06, .12),
              'sirip_' + sn, .06, .06)
    m.kurang(CELAH, k=.012)
    m.kait_bobot = [bobot_rahang]
    # cat: perut putih bergelombang, sirip, insang, mata, mulut + gigi
    m.cat(daerah(lambda P: P[:, 1] - (.34 + .03 * np.sin(P[:, 2] * 4.5) + .06 * np.clip((P[:, 2] - .7) / .8, 0, 1))), 'perut')
    for b in S: m.cat(daerah(lambda P, b=b: b.d(P) - .01), 'sirip')
    for s in (-1, 1):
        for i in range(5):
            z0 = .67 - i * .065
            m.cat(daerah(lambda P, z0=z0, s=s, i=i: np.maximum(np.abs(P[:, 2] - z0 + .06 * (P[:, 1] - .45) ** 2 * 10) - .011,
                                                         np.maximum(np.abs(P[:, 1] - .46) - .1 + i * .006, -s * P[:, 0]))), 'insang')
        e = np.array((s * .214, .52, 1.2))
        m.cat(elips(e, (.03, .03, .03)), 'hitam')
    def mulut(P): return CELAH.d(P) - .014
    m.cat(daerah(mulut), 'mulut')
    def gigi(P):
        q = (P - MC) @ rotx(-.1)
        rho = np.hypot(q[:, 0] / MR[0], q[:, 2] / MR[2]); a = np.arctan2(q[:, 0] / MR[0], q[:, 2] / MR[2])
        saw = np.abs(2 * ((a * 7 / np.pi) % 1) - 1)
        return np.maximum(np.maximum(mulut(P), (.97 - .2 * saw) - rho), np.maximum(rho - 1.15, q[:, 2] / MR[2] + .25))
    m.cat(daerah(gigi), 'gigi')
    m.perhalus = 1
    return m

def diam(t, D=2.0):
    o = {'akar': (0, 0, 0, 0, .008 * (1 + gel(t, D)), 0),
         'badan_2': (0, .012 * gel(t, D), 0), 'badan_1': (0, -.01 * gel(t, D, 1, .4), 0),
         'badan_3': (0, .035 * gel(t, D, 1, -1.1), 0), 'ekor': (0, .08 * gel(t, D, 1, -2.2), 0),
         'rahang': (.03 + .02 * gel(t, D, 1, 1), 0, 0)}
    for sn, s in SISI.items(): o['sirip_' + sn] = (.05 * gel(t, D, 1, 1), 0, s * .12 * gel(t, D, 1, .5))
    return o

def berenang(t, D=1.6):
    ph = 2 * np.pi * t / D
    o = {'akar': (0, 0, 0, .02 * np.sin(ph + .5), .012 * (1 + np.sin(2 * ph)), 0),
         'badan_2': (0, .04 * np.sin(ph), 0), 'badan_1': (0, -.04 * np.sin(ph + .5), 0),
         'badan_3': (0, .15 * np.sin(ph - 1.1), 0), 'ekor': (0, .3 * np.sin(ph - 2.2), 0),
         'rahang': (.04, 0, 0)}
    for sn, s in SISI.items(): o['sirip_' + sn] = (.08 * np.sin(ph), 0, s * .2 * np.sin(ph + .7))
    return o

def menggigit(t, D=1.2):
    """Ancang-ancang, menerjang maju sambil membuka rahang lebar, menggigit (rahang mengatup cepat), lalu mundur ke pose Diam."""
    maju = kunci(t, [(0, 0), (.15, -.06), (.5, 1), (.72, 1), (D, 0)])
    buka = kunci(t, [(0, 0), (.2, .1), (.45, 1), (.55, 1), (.66, -.04), (.8, 0), (D, 0)])
    ang = kunci(t, [(0, 0), (.3, -1), (.5, .3), (.7, .5), (D, 0)])
    ph = 2 * np.pi * t / D
    o = {'akar': (0, 0, 0, 0, 0, .54 * maju), 'badan_1': (-.16 * ang - .06 * buka, 0, 0), 'badan_2': (.03 * ang, .05 * np.sin(ph) * (1 - buka), 0),
         'badan_3': (.08 * ang, .12 * np.sin(2 * ph - 1) * amplop(t, D, .3, .4), 0), 'ekor': (.06 * ang, .25 * np.sin(2 * ph - 2) * amplop(t, D, .3, .4), 0),
         'rahang': (.42 * buka, 0, 0)}
    for sn, s in SISI.items(): o['sirip_' + sn] = (-.15 * maju, 0, s * .15 * maju)
    return gabung(diam(0), o)

def klip():
    return [('Berenang', 1.6, lambda t: gabung(berenang(t)), True), ('Diam', 2.0, lambda t: gabung(diam(t)), True),
            ('Menggigit', 1.2, menggigit, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'hiu.glb'), m, klip(), res=.009, segitiga=16000,
                    info={'nama': 'Hiu', 'versi': '2.0', 'kategori': 'hewan'}))
