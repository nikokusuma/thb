"""Kuda v2.0 (halus): kuda cokelat bersurai dan berekor hitam, garis putih di wajah, dua kaus kaki putih, kuku gelap.
Badan, leher, kepala, kaki satu permukaan mulus (sendi lentur); mata, lubang hidung, garis wajah, kaus kaki berupa cat.
Tulang: akar, pinggul, badan, leher, leher2, kepala, rahang, telinga_*, ekor, ekor2, ekor3, paha_/betis_/kaki_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (bernapas, telinga dan ekor bergerak), Jalan, Meringkik (kepala terangkat, rahang terbuka, kaki depan mengais), Merumput.
python3 kuda.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'cokelat': mat('#a65e2f', .55), 'gelap': mat('#4a2a17', .6), 'surai': mat('#2a1a12', .7), 'kuku': mat('#2f2520', .45),
         'putih': mat('#f4efe6', .6), 'mata': mat('#150f0e', .25), 'kilau': mat('#ffffff', .3), 'hidung': mat('#1f1512', .5),
         'moncong': mat('#4a3027', .6), 'dalam': mat('#d9998b', .7)}


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, lubang hidung, garis wajah tetap tajam
    saat dilihat dari dekat) tanpa menambah segitiga di badan."""
    pusat = None; radius = .2; lanjut = 1
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl <= s.lanjut: return super()._perhalus_batas(V, F, N, res)
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c in s.cat_list:
            dc = c['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        near &= (L > res * .5) & (np.linalg.norm(C - s.pusat, axis=1) < s.radius)
        return s._pecah(V, F, N, near)


m = ModelWajah('Kuda', BAHAN)
m.tulang('akar', None, (0, 0, 0))
m.tulang('pinggul', 'akar', (0, 1.1, -.55))
m.tulang('badan', 'pinggul', (0, 1.1, .25))
N0, N1, N2 = np.array([0, 1.36, .84]), np.array([0, 1.68, 1.03]), np.array([0, 1.93, 1.17])
m.tulang('leher', 'badan', tuple(N0)); m.tulang('leher2', 'leher', tuple(N1)); m.tulang('kepala', 'leher2', tuple(N2))
P0 = np.array([0, 2.02, 1.21])                                         # tengkuk (pangkal kepala)
hd = np.array([0, -.6, .8]); hd /= np.linalg.norm(hd); R = sumbu(hd, (0, 1, 0))
def Hk(x, y, z): return P0 + R[:, 0] * x + R[:, 1] * y + R[:, 2] * z      # kerangka kepala: x lateral, y ke moncong, z ke dahi
m.tulang('rahang', 'kepala', tuple(Hk(0, .1, -.1)))
for sn, s in SISI.items():
    m.tulang('telinga_' + sn, 'kepala', (s * .07, 2.03, 1.19))
m.tulang('ekor', 'pinggul', (0, 1.28, -1.0)); m.tulang('ekor2', 'ekor', (0, .98, -1.13)); m.tulang('ekor3', 'ekor2', (0, .62, -1.2))

# ---- badan: dada, perut, pinggul, gumba dilebur jadi satu
m.tambah(elips((0, 1.16, .42), (.235, .33, .55)), 'badan', 'cokelat', k=.12, lentur=.2)
m.tambah(elips((0, 1.14, -.1), (.25, .33, .7)), 'badan', 'cokelat', k=.15, lentur=.25)
m.tambah(elips((0, 1.18, -.62), (.26, .34, .46)), 'pinggul', 'cokelat', k=.14, lentur=.22)
m.tambah(elips((0, 1.1, .72), (.21, .31, .28)), 'badan', 'cokelat', k=.1, lentur=.15)               # dada
m.tambah(elips((0, 1.5, .5), (.085, .08, .28)), 'badan', 'cokelat', k=.1, lentur=.15)                  # gumba
# ---- leher berantai (bahu lebar menyempit ke kepala)
jr = [.165, .125, .095]
for i, (a, b, nm) in enumerate(((N0, N1, 'leher'), (N1, N2, 'leher2'))):
    m.tambah(kapsul(a, b, jr[i], jr[i + 1]), nm, 'cokelat', k=.08, lentur=.17)
m.tambah(elips(N1 + np.array([0, -.1, .0]), (.1, .15, .17)), 'leher', 'cokelat', k=.1, lentur=.15)       # kerongkongan
# ---- surai sepanjang tengkuk leher + jambul
dor = np.array([0, .55, -.83]); C = [N0 + dor * .2, N1 + dor * .17, N2 + dor * .115, np.array([0, 2.05, 1.18])]
m.tambah(kapsul(C[0], C[1], .05, .05), 'leher', 'surai', k=.045, lentur=.15)
m.tambah(kapsul(C[1], C[2], .048, .045), 'leher2', 'surai', k=.04, lentur=.15)
m.tambah(kapsul(C[2], C[3], .042, .04), 'kepala', 'surai', k=.04, lentur=.1)
m.tambah(kapsul(Hk(0, .02, .1), Hk(0, .2, .125), .03, .018), 'kepala', 'surai', k=.03, lentur=.05)      # jambul di dahi
# ---- kepala: tengkorak, wajah panjang, moncong, pipi, rahang bawah
m.tambah(elips(Hk(0, .12, 0), (.115, .17, .12), R), 'kepala', 'cokelat', k=.05, lentur=.1)
m.tambah(elips(Hk(0, .32, 0), (.082, .2, .088), R), 'kepala', 'cokelat', k=.07, lentur=.08)
m.tambah(elips(Hk(0, .52, -.005), (.072, .1, .07), R), 'kepala', 'cokelat', k=.05, lentur=.06)
for s in (-1, 1):
    m.tambah(elips(Hk(s * .07, .1, -.07), (.06, .1, .09), R), 'kepala', 'cokelat', k=.05, lentur=.06)
m.tambah(kapsul(Hk(0, .1, -.12), Hk(0, .5, -.07), .06, .045), 'rahang', 'cokelat', k=.05, lentur=.07)
# telinga runcing
for sn, s in SISI.items():
    b = np.array([s * .07, 2.03, 1.19])
    m.tambah(kapsul(b, b + np.array([s * .025, .17, .035]), .036, .012), 'telinga_' + sn, 'cokelat', k=.025, lentur=.04)
    m.cat(elips(b + np.array([s * .004, .085, .02]) + np.array([-s * .012, 0, .018]), (.016, .07, .014)), 'dalam')
# ---- ekor: pangkal, rumbai panjang berhelai
m.tambah(kapsul((0, 1.3, -1.0), (0, .98, -1.13), .055, .075), 'ekor', 'surai', k=.07, lentur=.1)
m.tambah(kapsul((0, .98, -1.13), (0, .62, -1.2), .075, .08), 'ekor2', 'surai', k=.03, lentur=.1)
m.tambah(kapsul((0, .62, -1.2), (0, .3, -1.22), .08, .04), 'ekor3', 'surai', k=.03, lentur=.08)
m.tambah(elips((0, .52, -1.2), (.055, .3, .08)), 'ekor3', 'surai', k=.04, lentur=.08)
# ---- kaki: kaki jenjang bersendi lutut dan pergelangan
for sn, s in SISI.items():
    kaki_hewan(m, 'depan', sn, [(s * .15, 1.0, .58), (s * .15, .52, .6), (s * .15, .17, .6), (s * .15, 0, .6)],
               [.105, .068, .048, .046], 'badan', 'cokelat', 'kuku', (.062, .05, .075), k_lebur=.045)
    kaki_hewan(m, 'belakang', sn, [(s * .16, 1.08, -.58), (s * .16, .66, -.46), (s * .16, .4, -.7), (s * .16, 0, -.68)],
               [.15, .09, .052, .048], 'pinggul', 'cokelat', 'kuku', (.062, .05, .078), k_lebur=.05)
m.kurang(kotak((0, -.2, 0), (6, .4, 6), .001), k=.012)

# ---- cat: kaki bawah gelap, kaus kaki putih, kuku, garis putih di wajah, moncong, hidung, mata
m.cat(daerah(lambda Q: Q[:, 1] - .5, (-1, -.1, -1.3), (1, .6, 1.3)), 'gelap')
for (cx, cz) in ((-.15, .6), (.16, -.68)):                          # kaus kaki: depan kanan dan belakang kiri
    m.cat(daerah(lambda Q, cx=cx, cz=cz: np.maximum.reduce([Q[:, 1] - .3, .085 - Q[:, 1], np.hypot(Q[:, 0] - cx, Q[:, 2] - cz) - .12]),
                 (cx - .2, 0, cz - .2), (cx + .2, .4, cz + .2)), 'putih')
m.cat(daerah(lambda Q: Q[:, 1] - .075, (-1, -.1, -1.3), (1, .2, 1.3)), 'kuku')
m.cat(elips(Hk(0, .3, .085), (.026, .2, .045), R), 'putih')         # garis putih di wajah
m.cat(elips(Hk(0, .55, -.005), (.077, .085, .073), R), 'moncong')
for s in (-1, 1):
    m.cat(elips(Hk(s * .043, .585, .015), (.016, .02, .024), R), 'hidung')
    e = Hk(s * .105, .17, .04)
    m.cat(elips(e, (.03, .034, .034), R), 'mata')
    m.cat(elips(e + R @ np.array([s * .01, .008, .014]), (.011, .011, .011), R), 'kilau')
m.perhalus = 3
m.pusat = Hk(0, .3, 0); m.radius = .48
m.sisi_maks = None

# ---- klip
KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']
def diam(t, D=4.0):
    return {'badan': (.012 * gel(t, D), 0, 0), 'pinggul': (0, 0, .008 * gel(t, D, 1, .6)),
            'leher': (.035 * gel(t, D, 1, .4), .03 * gel(t, D, 1, 1), 0), 'leher2': (.025 * gel(t, D, 1, .8), .04 * gel(t, D, 1, 1.3), 0),
            'kepala': (.04 * gel(t, D, 2, .3), .05 * gel(t, D, 1, 1.6), .02 * gel(t, D, 1, .9)),
            'rahang': (.02 + .02 * gel(t, D, 4, 0.0), 0, 0),
            'ekor': (.05 * gel(t, D, 2), 0, .25 * gel(t, D, 1)), 'ekor2': (.06 * gel(t, D, 2, .8), 0, .35 * gel(t, D, 1, .9)),
            'ekor3': (.05 * gel(t, D, 2, 1.5), 0, .4 * gel(t, D, 1, 1.7)),
            'telinga_kanan': (.05 * gel(t, D, 1), 0, .12 * gel(t, D, 2, .5)), 'telinga_kiri': (.05 * gel(t, D, 1, 1.4), 0, -.12 * gel(t, D, 2, 1.7))}
def jalan(t, D=1.8):
    o = pose_jalan4(t, D, kaki_list(m), .29, 'langkah', 1.0)
    ext = {'badan': (.012 * gel(t, D, 2), 0, .02 * gel(t, D)), 'pinggul': (0, .03 * gel(t, D), .015 * gel(t, D, 1, .5)),
           'leher': (.06 * gel(t, D, 2, 1), .04 * gel(t, D), 0), 'leher2': (.05 * gel(t, D, 2, .6), .04 * gel(t, D, 1, .3), 0),
           'kepala': (-.04 * gel(t, D, 2, .2), .02 * gel(t, D, 1, .6), 0), 'rahang': (.03, 0, 0),
           'ekor': (.12, 0, .2 * gel(t, D)), 'ekor2': (.1, 0, .3 * gel(t, D, 1, -.7)), 'ekor3': (.08, 0, .35 * gel(t, D, 1, -1.3)),
           'telinga_kanan': (.04 * gel(t, D, 2), 0, .06 * gel(t, D, 2, .4)), 'telinga_kiri': (.04 * gel(t, D, 2, .5), 0, -.06 * gel(t, D, 2, 1.1))}
    return gabung(o, ext)
def meringkik(t, D=5.0):
    e = amplop(t, D, 1.0, 1.0); ee = ss((t - 1.3) / .4) * ss((D - 1.2 - t) / .4)
    buka = (.42 + .06 * gel(t, .45)) * ee
    getar = .03 * gel(t, .3) * ee
    ais = lembut_pos(gel(t, 1.0, 1, -np.pi / 2), .3) * ss((t - 2.0) / .5) * ss((D - 1.4 - t) / .5)       # kaki depan kiri mengais tanah
    add = {'badan': (-.05 * e, 0, 0), 'leher': (-.38 * e + getar, 0, 0), 'leher2': (-.3 * e + getar, 0, 0), 'kepala': (-.45 * e + getar, 0, 0),
           'rahang': (buka, 0, 0), 'ekor': (-.45 * e, 0, .25 * gel(t, 1.25) * ee), 'ekor2': (-.2 * e, 0, .35 * gel(t, 1.25, 1, -.6) * ee),
           'ekor3': (-.1 * e, 0, .4 * gel(t, 1.25, 1, -1.2) * ee),
           'telinga_kanan': (-.3 * e, 0, .18 * e), 'telinga_kiri': (-.3 * e, 0, -.18 * e),
           'paha_depan_kiri': (-.45 * ais, 0, 0), 'betis_depan_kiri': (.55 * ais, 0, 0), 'kaki_depan_kiri': (.25 * ais, 0, 0)}
    return gabung(diam(t * 4.0 / D), add)
def merumput(t, D=6.0):
    e = amplop(t, D, 1.4, 1.2); ee = amplop(t, D, .8, .8)
    kunyah = .16 * lembut_pos(gel(t, .55, 1, -np.pi / 2) * .5 + .5, .1) * ss((t - 1.6) / .4) * ss((D - 1.4 - t) / .4)
    gigit = .04 * np.sin(2 * np.pi * (t - 1.5) / 1.5) * ss((t - 1.5) / .3) * ss((D - 1.5 - t) / .3)
    add = {'badan': (.05 * e, 0, 0), 'leher': (.5 * e + gigit, 0, 0), 'leher2': (.42 * e, 0, 0), 'kepala': (.38 * e, 0, 0),
           'rahang': (kunyah, 0, 0),
           'paha_depan_kanan': (-.3 * e, 0, 0), 'betis_depan_kanan': (.32 * e, 0, 0), 'kaki_depan_kanan': (-.05 * e, 0, 0),
           'paha_depan_kiri': (.1 * e, 0, 0), 'betis_depan_kiri': (.06 * e, 0, 0),
           'ekor': (.05 * e, 0, .3 * gel(t, 2.4) * ee), 'ekor2': (.05 * e, 0, .35 * gel(t, 2.4, 1, -.8) * ee), 'ekor3': (.05 * e, 0, .4 * gel(t, 2.4, 1, -1.4) * ee),
           'telinga_kanan': (.1 * e, 0, .12 * gel(t, 3, 1, 0) * e), 'telinga_kiri': (.1 * e, 0, -.12 * gel(t, 3, 1, 1.2) * e)}
    return gabung(diam(t * 4.0 / D), add)

def klip():
    return [('Diam', 4.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.8, jalan, True),
            ('Meringkik', 5.0, meringkik, False), ('Merumput', 6.0, merumput, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    print(tulis_glb(os.path.join(out, 'kuda.glb'), m, klip(), res=.009, segitiga=7500,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Kuda', 'versi': '2.0', 'kategori': 'hewan'}))
