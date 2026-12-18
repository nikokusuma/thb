"""Unta v2.0 (halus): unta berpunuk satu berbulu cokelat pasir, punuk tinggi dengan jambul gelap, leher panjang melengkung,
kepala bermoncong tebal dengan alis menonjol, bantalan telapak lebar, bantalan dada dan lutut gelap (cat), ekor pendek berumbai.
Badan, leher, kepala, punuk, kaki = satu permukaan mulus (sendi lentur); mata, lubang hidung, belahan bibir, bantalan = cat.
Tulang: akar, pinggul, badan, leher, leher2, leher3, kepala, rahang, telinga_*, ekor, ekor2, ekor3, paha_/betis_/kaki_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (bernapas, telinga dan ekor bergerak), Jalan (langkah santai pace), Makan (menunduk dan mengunyah).
python3 unta.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'kulit': mat('#c99b62', .8), 'bulu': mat('#8c6038', .85), 'perut': mat('#e4c898', .8), 'kuku': mat('#6a5446', .7),
         'mata': mat('#17100e', .25), 'kilau': mat('#ffffff', .3), 'hidung': mat('#2a1b15', .55), 'dalam': mat('#d9998b', .7),
         'bantalan': mat('#7c5a43', .75), 'moncong': mat('#dcb98a', .75), 'mulut': mat('#5a3a2c', .6)}


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, hidung, belahan bibir tetap tajam)."""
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


m = ModelWajah('Unta', BAHAN)
m.tulang('akar', None, (0, 0, 0))
m.tulang('pinggul', 'akar', (0, 1.5, -.7))
m.tulang('badan', 'pinggul', (0, 1.5, .3))
N0, N1, N2, N3 = np.array([0, 1.62, .84]), np.array([0, 1.98, 1.0]), np.array([0, 2.3, 1.1]), np.array([0, 2.52, 1.22])
m.tulang('leher', 'badan', tuple(N0)); m.tulang('leher2', 'leher', tuple(N1)); m.tulang('leher3', 'leher2', tuple(N2)); m.tulang('kepala', 'leher3', tuple(N3))
P0 = np.array([0, 2.58, 1.3])                                           # tengkuk (pangkal kepala)
hd = np.array([0, -.45, .89]); hd /= np.linalg.norm(hd); R = sumbu(hd, (0, 1, 0))
def Hk(x, y, z): return P0 + R[:, 0] * x + R[:, 1] * y + R[:, 2] * z      # kerangka kepala: x lateral, y ke moncong, z ke dahi
m.tulang('rahang', 'kepala', tuple(Hk(0, .08, -.1)))
for sn, s in SISI.items():
    m.tulang('telinga_' + sn, 'kepala', (s * .075, 2.66, 1.28))
m.tulang('ekor', 'pinggul', (0, 1.78, -1.12)); m.tulang('ekor2', 'ekor', (0, 1.3, -1.2)); m.tulang('ekor3', 'ekor2', (0, .86, -1.25))

# ---- badan: dada, perut, pinggul, punuk
m.tambah(elips((0, 1.5, .55), (.31, .43, .5)), 'badan', 'kulit', k=.14, lentur=.25)
m.tambah(elips((0, 1.5, .0), (.34, .42, .72)), 'badan', 'kulit', k=.16, lentur=.3)
m.tambah(elips((0, 1.58, -.72), (.31, .4, .5)), 'pinggul', 'kulit', k=.16, lentur=.25)
m.tambah(elips((0, 1.52, .78), (.24, .36, .3)), 'badan', 'kulit', k=.12, lentur=.2)                   # dada
m.tambah(elips((0, 1.98, -.1), (.22, .31, .34)), 'badan', 'kulit', k=.14, lentur=.3)                  # punuk
# ---- leher berantai
jr = [.185, .15, .12, .098]
for i, (a, b, nm) in enumerate(((N0, N1, 'leher'), (N1, N2, 'leher2'), (N2, N3, 'leher3'))):
    m.tambah(kapsul(a, b, jr[i], jr[i + 1]), nm, 'kulit', k=.09, lentur=.18)
m.tambah(elips(N1 + np.array([0, -.12, .06]), (.1, .2, .2)), 'leher', 'kulit', k=.1, lentur=.15)       # pangkal kerongkongan
# jumbai bulu di bawah leher (bulu tebal)
m.tambah(kapsul(N0 + np.array([0, -.12, .16]), N1 + np.array([0, -.1, .15]), .055, .04), 'leher', 'bulu', k=.05, lentur=.15, prioritas=.004)
# ---- kepala: tengkorak, wajah panjang, moncong tebal, pipi, rahang bawah
m.tambah(elips(Hk(0, .08, 0), (.125, .15, .13), R), 'kepala', 'kulit', k=.05, lentur=.1)
m.tambah(elips(Hk(0, .23, 0), (.095, .16, .1), R), 'kepala', 'kulit', k=.07, lentur=.08)
m.tambah(elips(Hk(0, .38, -.005), (.098, .1, .094), R), 'kepala', 'kulit', k=.05, lentur=.06)
for s in (-1, 1):
    m.tambah(elips(Hk(s * .075, .1, -.07), (.065, .1, .095), R), 'kepala', 'kulit', k=.05, lentur=.06)
    m.tambah(elips(Hk(s * .092, .19, .075), (.05, .055, .04), R), 'kepala', 'kulit', k=.035, lentur=.05)     # alis menonjol
m.tambah(kapsul(Hk(0, .1, -.13), Hk(0, .36, -.08), .065, .055), 'rahang', 'kulit', k=.05, lentur=.07)
for sn, s in SISI.items():                                                                              # telinga kecil bulat
    b = np.array([s * .075, 2.66, 1.28])
    m.tambah(kapsul(b, b + np.array([s * .03, .075, .0]), .04, .024), 'telinga_' + sn, 'kulit', k=.03, lentur=.04)
    m.cat(elips(b + np.array([s * .012, .04, .024]), (.014, .036, .012)), 'dalam')
# ---- ekor pendek berumbai
m.tambah(kapsul((0, 1.78, -1.12), (0, 1.3, -1.2), .055, .04), 'ekor', 'kulit', k=.06, lentur=.1)
m.tambah(kapsul((0, 1.3, -1.2), (0, .86, -1.25), .04, .035), 'ekor2', 'kulit', k=.03, lentur=.08)
m.tambah(kapsul((0, .86, -1.25), (0, .62, -1.27), .035, .05), 'ekor3', 'bulu', k=.03, lentur=.06)
m.tambah(elips((0, .54, -1.27), (.058, .13, .058)), 'ekor3', 'bulu', k=.04, lentur=.06)
# ---- kaki: kaki jenjang, lutut menonjol, telapak lebar
for sn, s in SISI.items():
    kaki_hewan(m, 'depan', sn, [(s * .2, 1.4, .6), (s * .2, .8, .58), (s * .2, .28, .6), (s * .2, 0, .63)],
               [.14, .09, .062, .06], 'badan', 'kulit', 'kuku', (.074, .05, .105), k_lebur=.05)
    kaki_hewan(m, 'belakang', sn, [(s * .21, 1.52, -.78), (s * .21, .98, -.6), (s * .21, .5, -.88), (s * .21, 0, -.84)],
               [.17, .105, .064, .06], 'pinggul', 'kulit', 'kuku', (.074, .05, .108), k_lebur=.05)
m.kurang(kotak((0, -.2, 0), (6, .4, 6), .001), k=.012)

# ---- cat: perut terang, bantalan dada dan lutut, jambul punuk, bulu leher, wajah
m.cat(elips((0, 2.3, -.1), (.16, .11, .27)), 'bulu')                                                  # jambul punuk
m.cat(elips((0, 1.1, .92), (.14, .14, .13)), 'bantalan')                       # bantalan dada
for s in (-1, 1):
    m.cat(elips((s * .2, .78, .66), (.06, .08, .06)), 'bantalan')               # bantalan lutut depan
    m.cat(elips((s * .21, .98, -.5), (.055, .07, .07)), 'bantalan')             # lutut belakang
m.cat(daerah(lambda Q: Q[:, 1] - .09, (-1, -.1, -1.3), (1, .2, 1.3)), 'kuku')
m.cat(elips(Hk(0, .39, -.005), (.1, .105, .096), R), 'moncong')
m.cat(elips(Hk(0, .45, .087), (.006, .055, .012), R), 'mulut')                  # belahan bibir atas
for s in (-1, 1):
    m.cat(elips(Hk(s * .06, .47, .05), (.017, .026, .02), R), 'hidung')
    e = Hk(s * .113, .185, .03)
    m.cat(elips(e, (.026, .03, .03), R), 'mata')
    m.cat(elips(e + R @ np.array([s * .012, .008, .014]), (.011, .011, .011), R), 'kilau')
    m.cat(elips(Hk(s * .1, .37, -.045), (.01, .11, .008), R), 'mulut')       # garis mulut samping
m.perhalus = 3
m.pusat = Hk(0, .3, 0); m.radius = .5
m.sisi_maks = None

# ---- klip
KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']
def diam(t, D=4.0):
    return {'badan': (.012 * gel(t, D), 0, 0), 'pinggul': (0, 0, .008 * gel(t, D, 1, .6)),
            'leher': (.03 * gel(t, D, 1, .4), .03 * gel(t, D, 1, 1), 0), 'leher2': (.025 * gel(t, D, 1, .8), .035 * gel(t, D, 1, 1.3), 0),
            'leher3': (.02 * gel(t, D, 1, 1.1), .03 * gel(t, D, 1, 1.6), 0),
            'kepala': (.04 * gel(t, D, 2, .3), .05 * gel(t, D, 1, 1.6), .02 * gel(t, D, 1, .9)),
            'rahang': (.015 + .015 * gel(t, D, 4, 0.0), 0, 0),
            'ekor': (.05 * gel(t, D, 2), 0, .22 * gel(t, D, 1)), 'ekor2': (.05 * gel(t, D, 2, .8), 0, .3 * gel(t, D, 1, .9)),
            'ekor3': (.05 * gel(t, D, 2, 1.5), 0, .35 * gel(t, D, 1, 1.7)),
            'telinga_kanan': (.05 * gel(t, D, 1), 0, .12 * gel(t, D, 2, .5)), 'telinga_kiri': (.05 * gel(t, D, 1, 1.4), 0, -.12 * gel(t, D, 2, 1.7))}
def jalan(t, D=2.2):
    o = pose_jalan4(t, D, kaki_list(m), .27, 'pace', 1.0)
    ext = {'badan': (.012 * gel(t, D, 2), 0, .035 * gel(t, D)), 'pinggul': (0, .03 * gel(t, D), .02 * gel(t, D, 1, .5)),
           'leher': (.05 * gel(t, D, 2, 1), .05 * gel(t, D), 0), 'leher2': (.06 * gel(t, D, 2, .5), .05 * gel(t, D, 1, .3), 0),
           'leher3': (.05 * gel(t, D, 2, .1), .03 * gel(t, D, 1, .6), 0),
           'kepala': (-.05 * gel(t, D, 2, -.3), .02 * gel(t, D, 1, .6), 0), 'rahang': (.02, 0, 0),
           'ekor': (.1, 0, .2 * gel(t, D)), 'ekor2': (.08, 0, .3 * gel(t, D, 1, -.7)), 'ekor3': (.06, 0, .35 * gel(t, D, 1, -1.3)),
           'telinga_kanan': (.04 * gel(t, D, 2), 0, .06 * gel(t, D, 2, .4)), 'telinga_kiri': (.04 * gel(t, D, 2, .5), 0, -.06 * gel(t, D, 2, 1.1))}
    return gabung(o, ext)
def makan(t, D=7.0):
    e = amplop(t, D, 1.6, 1.4); ee = amplop(t, D, .9, .9)
    kunyah = .15 * lembut_pos(gel(t, .6, 1, -np.pi / 2) * .5 + .5, .1) * ss((t - 2.0) / .4) * ss((D - 1.8 - t) / .4)
    geser = .07 * np.sin(2 * np.pi * (t - 2.0) / 1.2) * ss((t - 2.0) / .4) * ss((D - 1.8 - t) / .4)
    add = {'badan': (.04 * e, 0, 0), 'leher': (.55 * e, 0, 0), 'leher2': (.5 * e, 0, 0), 'leher3': (.42 * e, 0, 0), 'kepala': (.3 * e + geser, 0, 0),
           'rahang': (kunyah, 0, 0),
           'paha_depan_kanan': (-.12 * e, 0, 0), 'betis_depan_kanan': (.16 * e, 0, 0), 'paha_depan_kiri': (-.12 * e, 0, 0), 'betis_depan_kiri': (.16 * e, 0, 0),
           'ekor': (.05 * e, 0, .25 * gel(t, 2.4) * ee), 'ekor2': (.05 * e, 0, .3 * gel(t, 2.4, 1, -.8) * ee), 'ekor3': (.05 * e, 0, .35 * gel(t, 2.4, 1, -1.4) * ee),
           'telinga_kanan': (.1 * e, 0, .1 * gel(t, 3, 1, 0) * e), 'telinga_kiri': (.1 * e, 0, -.1 * gel(t, 3, 1, 1.2) * e)}
    return gabung(diam(t * 4.0 / D), add)

def klip():
    return [('Diam', 4.0, lambda t: gabung(diam(t)), True), ('Jalan', 2.2, jalan, True), ('Makan', 7.0, makan, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    print(tulis_glb(os.path.join(out, 'unta.glb'), m, klip(), res=.010, segitiga=14000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Unta', 'versi': '2.0', 'kategori': 'hewan'}))
