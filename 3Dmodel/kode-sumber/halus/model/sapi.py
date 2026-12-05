"""Sapi v2.0 (halus): sapi perah putih berbercak hitam (bercak = cat, tepinya organik), moncong merah muda,
telinga hitam melebar, tanduk kecil, ambing merah muda, ekor berjumbai hitam, kuku gelap.
Sapi perah tanpa tanduk. Tulang: akar, pinggul, badan, leher, leher2, kepala, rahang, telinga_*, ekor, ekor2, paha_/betis_/kaki_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (mengunyah, ekor mengibas), Jalan, Merumput (kepala turun ke rumput sambil mengunyah), Melenguh (kepala naik, "mooo").
python3 sapi.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'putih': mat('#f5f2ea', .75), 'hitam': mat('#26272c', .7), 'kuku': mat('#4b403b', .5), 'moncong': mat('#eba79f', .6),
         'hidung': mat('#7a4742', .55), 'mata': mat('#14100f', .25), 'kilau': mat('#ffffff', .3), 'tanduk': mat('#e9ddc0', .5),
         'ambing': mat('#f1b5ab', .7), 'dalam': mat('#e8a39b', .7)}


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, telinga, moncong tetap tajam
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

m = ModelWajah('Sapi', BAHAN)
m.tulang('akar', None, (0, 0, 0))
m.tulang('pinggul', 'akar', (0, 1.0, -.5))
m.tulang('badan', 'pinggul', (0, 1.0, .25))
LEHER = [(0, 1.27, .78), (0, 1.22, 1.02), (0, 1.16, 1.24)]       # leher, leher2, kepala
m.tulang('leher', 'badan', LEHER[0]); m.tulang('leher2', 'leher', LEHER[1]); m.tulang('kepala', 'leher2', LEHER[2])
m.tulang('rahang', 'kepala', (0, 1.0, 1.52))
m.tulang('telinga_kanan', 'kepala', (-.19, 1.27, 1.31)); m.tulang('telinga_kiri', 'kepala', (.19, 1.27, 1.31))
m.tulang('ekor', 'pinggul', (0, 1.24, -.95)); m.tulang('ekor2', 'ekor', (0, .86, -1.0))

# ---- badan: dada, perut (tong), pantat, gumba dilebur jadi satu
m.tambah(elips((0, 1.03, .52), (.33, .39, .5)), 'badan', 'putih', k=.12, lentur=.22)
m.tambah(elips((0, .98, -.02), (.4, .4, .68)), 'badan', 'putih', k=.15, lentur=.28)
m.tambah(elips((0, 1.05, -.56), (.34, .38, .44)), 'pinggul', 'putih', k=.14, lentur=.22)
m.tambah(elips((0, 1.34, .55), (.2, .11, .3)), 'badan', 'putih', k=.1, lentur=.15)               # gumba
m.tambah(elips((0, .66, -.42), (.1, .1, .14)), 'pinggul', 'putih', k=.07, lentur=.1)            # ambing (warna: cat)
for sx, sz in ((-.04, -.36), (.04, -.36), (-.04, -.5), (.04, -.5)):
    m.tambah(kapsul((sx, .62, sz), (sx, .53, sz), .016, .013), 'pinggul', 'putih', k=.02, lentur=.05)
m.cat(daerah(lambda P: np.maximum(elips((0, .66, -.42), (.112, .113, .152)).d(P), P[:, 1] - .72), (-.2, .4, -.7), (.2, .8, -.1)), 'ambing')
# ---- leher (tebal, melebar ke bahu) + gelambir
jr = [.24, .2, .165]
for i, nm in enumerate(['leher', 'leher2']):
    m.tambah(kapsul(LEHER[i], LEHER[i + 1], jr[i], jr[i + 1]), nm, 'putih', k=.08, lentur=.17)
m.tambah(elips((0, 1.0, .95), (.1, .13, .22)), 'leher', 'putih', k=.1, lentur=.15)               # gelambir
# ---- kepala
hd = np.array([0, -.55, .84]); hd /= np.linalg.norm(hd); R = sumbu(hd, (0, 1, 0))
hc = np.array([0, 1.12, 1.4])
def Hk(x, y, z): return hc + R[:, 0] * x + R[:, 1] * y + R[:, 2] * z       # titik di kerangka kepala (x lateral, y ke moncong, z atas)
m.tambah(elips(hc, (.15, .2, .165), R), 'kepala', 'putih', k=.06, lentur=.1)
m.tambah(elips(Hk(0, .24, -.01), (.12, .17, .12), R), 'kepala', 'putih', k=.07, lentur=.08)
m.tambah(elips(Hk(0, .39, -.015), (.105, .105, .09), R), 'kepala', 'putih', k=.05, lentur=.06)   # moncong lebar
m.tambah(kapsul(Hk(0, .12, -.1), Hk(0, .34, -.09), .075, .07), 'rahang', 'putih', k=.05, lentur=.07)   # rahang bawah
for s in (-1, 1):
    m.tambah(elips(Hk(s * .09, .05, -.05), (.07, .1, .09), R), 'kepala', 'putih', k=.05, lentur=.06)   # pipi
# telinga melebar ke samping (hitam di luar, merah muda di bagian dalam yang menghadap depan)
for sn, s_ in SISI.items():
    c = np.array([s_ * .21, 1.25, 1.3]); Re = rotz(-s_ * .38)
    ear = elips(c, (.13, .072, .024), Re)
    m.tambah(ear, 'telinga_' + sn, 'putih', k=.022, lentur=.05)
    eb = elips(c, (.152, .098, .052), Re)
    m.cat(daerah(lambda P, eb=eb, s_=s_: np.maximum(eb.d(P), .125 - s_ * P[:, 0]), (-.5, 1.0, 1.0), (.5, 1.5, 1.6)), 'hitam')
    m.cat(daerah(lambda P, c=c, Re=Re, s_=s_: np.maximum(elips(c + np.array([0, -.004, .016]), (.1, .052, .012), Re).d(P), .14 - s_ * P[:, 0]),
                 (-.5, 1.0, 1.0), (.5, 1.5, 1.6)), 'dalam')
# ---- ekor: pangkal tipis, jumbai hitam
m.tambah(kapsul((0, 1.24, -.95), (0, .86, -1.0), .04, .028), 'ekor', 'putih', k=.08, lentur=.09)
m.tambah(kapsul((0, .86, -1.0), (0, .62, -1.0), .028, .024), 'ekor2', 'putih', k=.02, lentur=.07)
m.tambah(elips((0, .5, -1.0), (.06, .15, .06)), 'ekor2', 'putih', k=.03, lentur=.05)
m.cat(daerah(lambda P: np.maximum(P[:, 1] - .67, np.abs(P[:, 2] + 1.0) - .2), (-.2, .2, -1.3), (.2, .8, -.7)), 'hitam')   # jumbai ekor
# ---- kaki
for sn, s in SISI.items():
    kaki_hewan(m, 'depan', sn, [(s * .2, 1.0, .52), (s * .2, .6, .54), (s * .2, .26, .52), (s * .2, 0, .54)],
               [.15, .092, .064, .058], 'badan', 'putih', 'putih', (.07, .068, .08), k_lebur=.05)
    kaki_hewan(m, 'belakang', sn, [(s * .22, 1.0, -.5), (s * .22, .62, -.42), (s * .22, .34, -.58), (s * .22, 0, -.54)],
               [.185, .105, .066, .058], 'pinggul', 'putih', 'putih', (.07, .068, .08), k_lebur=.05)
m.kurang(kotak((0, -.2, 0), (6, .4, 6), .001), k=.012)
m.cat(daerah(lambda P: P[:, 1] - .088, (-1, -.1, -1.2), (1, .2, 1.2)), 'kuku')                 # kuku

# ---- bercak hitam: derau halus 3D (tepi organik); memudar di kaki bawah dan kepala
def derau(lo, sp, seed):
    G = np.random.default_rng(seed).normal(size=(16, 16, 16))
    lo = np.asarray(lo, float)
    def f(P):
        u = (P - lo) / sp; i = np.clip(np.floor(u).astype(int), 0, 14); t = ss(u - i)
        v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                    v = v + w * G[i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz]
        return v
    return f
n1 = derau((-1.2, -.5, -1.6), .62, 5); n2 = derau((-1.2, -.5, -1.6), .26, 9)
def bercak(P):
    n = n1(P) + .32 * n2(P)
    n = n - 2.6 * ss((.74 - P[:, 1]) / .3) - 3.2 * ss((P[:, 2] - 1.02) / .2) - 2.5 * ss((.58 - P[:, 1]) / .2) - 4.0 * ss((-.78 - P[:, 2]) / .05)
    return .22 - n
m.cat(daerah(bercak, (-1, -.1, -1.4), (1, 1.6, 1.3)), 'hitam')
# ---- wajah: moncong merah muda, lubang hidung, mata, bercak mata
m.cat(elips(Hk(0, .41, -.015), (.11, .115, .098), R), 'moncong')
for s in (-1, 1):
    m.cat(elips(Hk(s * .045, .5, -.02), (.017, .02, .022), R), 'hidung')
    e = Hk(s * .13, .06, .075)
    m.cat(elips(e, (.026, .03, .03), R), 'mata')
    m.cat(elips(e + R @ np.array([s * .01, .01, .012]), (.011, .011, .011), R), 'kilau')
m.cat(elips(Hk(-.1, .08, .05), (.06, .08, .07), R), 'hitam')           # bercak di mata kanan
m.cat(elips(Hk(-.13, .06, .075), (.026, .03, .03), R), 'mata')
m.cat(elips(Hk(-.14, .07, .087), (.011, .011, .011), R), 'kilau')
m.perhalus = 3
m.pusat = hc + np.array([0, 0, -.04]); m.radius = .46
m.sisi_maks = None

# ---- klip
KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']
def diam(t, D=4.0):
    return {'badan': (.01 * gel(t, D), 0, 0), 'pinggul': (0, 0, .008 * gel(t, D, 1, .6)),
            'leher': (.03 * gel(t, D, 1, .4), .03 * gel(t, D, 1, 1), 0), 'leher2': (.02 * gel(t, D, 1, .8), .04 * gel(t, D, 1, 1.3), 0),
            'kepala': (.03 * gel(t, D, 2, .3), .05 * gel(t, D, 1, 1.6), .02 * gel(t, D, 1, .9)),
            'rahang': (.035 + .035 * gel(t, D, 4, 0.0), 0, 0),
            'ekor': (.04 * gel(t, D, 2), 0, .22 * gel(t, D, 1)), 'ekor2': (.08 * gel(t, D, 2, .8), 0, .3 * gel(t, D, 1, .9)),
            'telinga_kanan': (.05 * gel(t, D, 1), 0, .1 * gel(t, D, 2, .5)), 'telinga_kiri': (.05 * gel(t, D, 1, 1.4), 0, -.1 * gel(t, D, 2, 1.7))}
def jalan(t, D=1.9):
    o = pose_jalan4(t, D, kaki_list(m), .27, 'langkah', 1.0)
    ph = 2 * np.pi * t / D
    ext = {'badan': (.012 * gel(t, D, 2), 0, .02 * gel(t, D)), 'pinggul': (0, .03 * gel(t, D), .015 * gel(t, D, 1, .5)),
           'leher': (.05 * gel(t, D, 2, 1), .04 * gel(t, D), 0), 'leher2': (.04 * gel(t, D, 2, .6), .04 * gel(t, D, 1, .3), 0),
           'kepala': (-.03 * gel(t, D, 2, .2), .02 * gel(t, D, 1, .6), 0), 'rahang': (.03, 0, 0),
           'ekor': (.05, 0, .25 * gel(t, D)), 'ekor2': (.05, 0, .3 * gel(t, D, 1, -.7)),
           'telinga_kanan': (.04 * gel(t, D, 2), 0, .06 * gel(t, D, 2, .4)), 'telinga_kiri': (.04 * gel(t, D, 2, .5), 0, -.06 * gel(t, D, 2, 1.1))}
    return gabung(o, ext)
def merumput(t, D=6.0):
    e = amplop(t, D, 1.4, 1.2); ee = amplop(t, D, .8, .8)
    kunyah = .16 * lembut_pos(gel(t, .55, 1, -np.pi / 2) * .5 + .5, .1) * ss((t - 1.6) / .4) * ss((D - 1.4 - t) / .4)
    gigit = .04 * np.sin(2 * np.pi * (t - 1.5) / 1.5) * ss((t - 1.5) / .3) * ss((D - 1.5 - t) / .3)
    add = {'badan': (.05 * e, 0, 0), 'leher': (.5 * e + gigit, 0, 0), 'leher2': (.44 * e, 0, 0), 'kepala': (.4 * e, 0, 0),
           'rahang': (kunyah, 0, 0),
           'paha_depan_kanan': (-.3 * e, 0, 0), 'betis_depan_kanan': (.32 * e, 0, 0), 'kaki_depan_kanan': (-.05 * e, 0, 0),
           'paha_depan_kiri': (.1 * e, 0, 0), 'betis_depan_kiri': (.06 * e, 0, 0),
           'ekor': (.04 * e, 0, .3 * gel(t, 2.4) * ee), 'ekor2': (.05 * e, 0, .35 * gel(t, 2.4, 1, -.8) * ee),
           'telinga_kanan': (.1 * e, 0, .12 * gel(t, 3, 1, 0) * e), 'telinga_kiri': (.1 * e, 0, -.12 * gel(t, 3, 1, 1.2) * e)}
    return gabung(diam(t * 4.0 / D), add)
def melenguh(t, D=3.8):
    e = amplop(t, D, .9, .9)
    getar = .02 * gel(t, D / 7, 1, 0) * ss((t - .9) / .3) * ss((D - .9 - t) / .3)
    buka = .38 * ss((t - 1.0) / .4) * ss((D - 1.2 - t) / .4)
    add = {'badan': (-.035 * e, 0, 0), 'leher': (-.28 * e + getar, 0, 0), 'leher2': (-.22 * e + getar, 0, 0), 'kepala': (-.5 * e + getar, 0, 0),
           'rahang': (buka, 0, 0), 'ekor': (-.35 * e, 0, .28 * gel(t, 1.9)), 'ekor2': (-.1 * e, 0, .35 * gel(t, 1.9, 1, -.6)),
           'telinga_kanan': (-.25 * e, 0, .15 * e), 'telinga_kiri': (-.25 * e, 0, -.15 * e),
           'paha_depan_kanan': (.05 * e, 0, 0), 'paha_depan_kiri': (.05 * e, 0, 0)}
    return gabung(diam(t * 4.0 / D), add)

def klip():
    return [('Diam', 4.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.9, jalan, True),
            ('Merumput', 6.0, merumput, False), ('Melenguh', 3.8, melenguh, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    print(tulis_glb(os.path.join(out, 'sapi.glb'), m, klip(), res=.009, segitiga=7000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Sapi', 'versi': '2.0', 'kategori': 'hewan'}))
