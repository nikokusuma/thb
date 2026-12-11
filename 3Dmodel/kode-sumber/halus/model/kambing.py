"""Kambing v2.0 (halus): kambing cokelat berkaki putih dengan garis gelap di punggung, tanduk melengkung ke belakang,
janggut kecil, mata keemasan dengan pupil mendatar, dan telinga mendatar ke samping. Bercak, garis, dan wajah berupa cat.
Tulang: akar, pinggul, badan, leher, leher2, kepala, rahang, telinga_*, ekor, ekor2, paha_/betis_/kaki_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (mengunyah, ekor menegak bergerak, telinga bergerak), Jalan, Merumput (kepala turun ke rumput sambil mengunyah),
Mengembik (kepala naik, mulut terbuka, "mbeee").
python3 kambing.py <folder_keluaran>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, '/home/claude/thb/3Dmodel/kode-sumber/halus')
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'cokelat': mat('#a9713f', .8), 'tua': mat('#4d3121', .8), 'putih': mat('#f2ebd9', .8), 'kuku': mat('#2d2622', .5),
         'hidung': mat('#2b1f1b', .55), 'mata': mat('#14100f', .25), 'iris': mat('#dba92a', .3), 'kilau': mat('#ffffff', .3),
         'tanduk': mat('#d9cdaa', .5), 'dalam': mat('#e9a9a1', .7), 'krem': mat('#d8bd91', .8)}


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, telinga, moncong tetap tajam)."""
    pusat = None; radius = .2; lanjut = 1; ekstra = []     # ekstra = [(pusat, radius)]: telinga dan tanduk tipis dipecah lebih halus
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
        for pc, rr in s.ekstra: near |= (L > .011) & (np.linalg.norm(C - pc, axis=1) < rr)
        return s._pecah(V, F, N, near)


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


def buat():
    m = ModelWajah('Kambing', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .62, -.3))
    m.tulang('badan', 'pinggul', (0, .62, .16))
    LEHER = [(0, .78, .44), (0, .86, .56), (0, .92, .66)]       # leher, leher2, kepala
    m.tulang('leher', 'badan', LEHER[0]); m.tulang('leher2', 'leher', LEHER[1]); m.tulang('kepala', 'leher2', LEHER[2])
    hd = np.array([0, -.5, .87]); hd /= np.linalg.norm(hd); R = sumbu(hd, (0, 1, 0))
    hc = np.array([0, .91, .78])
    def Hk(x, y, z): return hc + R[:, 0] * x + R[:, 1] * y + R[:, 2] * z       # kerangka kepala: x lateral, y ke moncong, z ke atas kepala
    m.tulang('rahang', 'kepala', tuple(Hk(0, .0, -.06)))
    m.tulang('telinga_kanan', 'kepala', tuple(Hk(-.07, -.05, .05))); m.tulang('telinga_kiri', 'kepala', tuple(Hk(.07, -.05, .05)))
    m.tulang('ekor', 'pinggul', (0, .74, -.55)); m.tulang('ekor2', 'ekor', (0, .84, -.6))

    # ---- badan: dada, perut (tong), pantat, gumba dilebur jadi satu
    m.tambah(elips((0, .63, .3), (.18, .23, .3)), 'badan', 'cokelat', k=.07, lentur=.14)
    m.tambah(elips((0, .6, -.02), (.21, .22, .4)), 'badan', 'cokelat', k=.09, lentur=.18)
    m.tambah(elips((0, .65, -.33), (.17, .2, .26)), 'pinggul', 'cokelat', k=.08, lentur=.14)
    m.tambah(elips((0, .81, .3), (.1, .06, .17)), 'badan', 'cokelat', k=.06, lentur=.1)               # gumba
    # ---- leher (ramping, agak tegak)
    jr = [.13, .1, .082]
    for i, nm in enumerate(['leher', 'leher2']):
        m.tambah(kapsul(LEHER[i], LEHER[i + 1], jr[i], jr[i + 1]), nm, 'cokelat', k=.05, lentur=.11)
    # ---- kepala: tengkorak, moncong runcing, rahang bawah, pipi
    m.tambah(elips(hc, (.082, .12, .088), R), 'kepala', 'cokelat', k=.04, lentur=.07)
    m.tambah(elips(Hk(0, .16, -.015), (.058, .1, .055), R), 'kepala', 'cokelat', k=.05, lentur=.05)
    m.tambah(elips(Hk(0, .25, -.02), (.05, .05, .045), R), 'kepala', 'cokelat', k=.04, lentur=.04)     # ujung moncong
    m.tambah(kapsul(Hk(0, .06, -.07), Hk(0, .24, -.055), .042, .034), 'rahang', 'cokelat', k=.035, lentur=.05)
    for s in (-1, 1):
        m.tambah(elips(Hk(s * .05, .04, -.035), (.042, .065, .05), R), 'kepala', 'cokelat', k=.04, lentur=.05)
    # tanduk melengkung ke belakang
    for s in (-1, 1):
        P = [Hk(s * .04, -.01, .08), Hk(s * .055, -.06, .115), Hk(s * .075, -.12, .13), Hk(s * .1, -.19, .13), Hk(s * .13, -.25, .11)]
        from scipy.interpolate import CubicSpline
        tt = np.linspace(0, 4, 10); pts = CubicSpline(np.arange(5), np.array(P))(tt)        # lengkung halus tanpa tonjolan di sambungan
        rr = np.interp(tt, np.arange(5), [.03, .026, .021, .016, .009])
        for i in range(9):
            m.tambah(kapsul(pts[i], pts[i + 1], rr[i], rr[i + 1]), 'kepala', 'tanduk', k=.02, lentur=.03)
    # janggut kecil di bawah dagu
    m.tambah(elips(Hk(0, .17, -.115), (.02, .03, .06), R), 'kepala', 'krem', k=.03, lentur=.04)
    # telinga mendatar ke samping, sedikit terkulai
    for sn, s_ in SISI.items():
        c = Hk(s_ * .125, -.045, .055); Re = rotz(-s_ * .36)
        ear = elips(c, (.075, .042, .013), Re)
        m.tambah(ear, 'telinga_' + sn, 'cokelat', k=.016, lentur=.04)
        m.cat(daerah(lambda P, c=c, Re=Re, s_=s_: np.maximum(elips(c + np.array([0, -.003, .008]), (.056, .028, .009), Re).d(P), .075 - s_ * P[:, 0]),
                     (-.5, .6, .4), (.5, 1.3, 1.1)), 'dalam')
    # ---- ekor pendek menegak
    m.tambah(kapsul((0, .74, -.55), (0, .84, -.6), .034, .028), 'ekor', 'cokelat', k=.05, lentur=.07)
    m.tambah(kapsul((0, .84, -.6), (0, .95, -.585), .028, .02), 'ekor2', 'cokelat', k=.02, lentur=.05)
    # ---- kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, [(s * .12, .6, .31), (s * .12, .36, .32), (s * .12, .16, .31), (s * .12, 0, .32)],
                   [.085, .05, .034, .03], 'badan', 'cokelat', 'cokelat', (.036, .034, .044), k_lebur=.04)
        kaki_hewan(m, 'belakang', sn, [(s * .125, .62, -.32), (s * .125, .38, -.25), (s * .125, .2, -.36), (s * .125, 0, -.33)],
                   [.108, .06, .036, .03], 'pinggul', 'cokelat', 'cokelat', (.036, .034, .044), k_lebur=.04)
    m.kurang(kotak((0, -.2, 0), (6, .4, 6), .001), k=.008)

    # ---- cat: kaki & perut putih (tepi organik), garis punggung, bercak, kuku, wajah
    n1 = derau((-1.2, -.5, -1.6), .5, 5); n2 = derau((-1.2, -.5, -1.6), .2, 9)
    m.cat(daerah(lambda P: P[:, 1] - (.47 + .03 * n1(P) + .01 * n2(P)) + 5.0 * np.where((P[:, 2] > .66) | (P[:, 2] < -.66), 1, 0),
                 (-1, -.1, -1.2), (1, .8, 1.2)), 'putih')
    def garis(P):
        n = .006 * n2(P)
        return np.maximum.reduce([np.abs(P[:, 0]) - .03 - n, .71 - P[:, 1], np.abs(P[:, 2] - .02) - .58])
    m.cat(daerah(garis, (-.1, .6, -.7), (.1, 1.0, .7)), 'tua')
    n3 = derau((-1.2, -.5, -1.6), .36, 17)
    def bercak(P):
        n = n3(P) + .35 * n2(P)
        n = n - 3.0 * ss((.64 - P[:, 1]) / .12) - 3.0 * ss((P[:, 2] - .6) / .1) - 3.0 * ss((-.58 - P[:, 2]) / .1)
        return .62 - n
    m.cat(daerah(bercak, (-1, .2, -1.0), (1, 1.2, 1.0)), 'tua')
    m.cat(daerah(lambda P: P[:, 1] - .052, (-1, -.1, -1.2), (1, .2, 1.2)), 'kuku')
    # wajah: moncong gelap, lubang hidung, garis putih di wajah, mata emas dengan pupil mendatar
    m.cat(elips(Hk(0, .265, -.02), (.052, .04, .044), R), 'tua')
    for s in (-1, 1):
        m.cat(elips(Hk(s * .022, .295, -.015), (.011, .014, .016), R), 'hidung')
        e = Hk(s * .084, .05, .036)
        m.cat(elips(e, (.03, .03, .03), R), 'iris')
        m.cat(elips(e + R @ np.array([s * .006, 0, 0]), (.034, .026, .008), R), 'mata')
        m.cat(elips(e + R @ np.array([s * .012, .012, .016]), (.012, .008, .008), R), 'kilau')
    m.cat(elips(Hk(0, .14, .05), (.012, .1, .05), R), 'putih')                       # garis putih di tengah wajah
    m.perhalus = 3
    m.pusat = hc + np.array([0, 0, -.03]); m.radius = .3
    m.ekstra = [(Hk(s * .125, -.045, .055), .1) for s in (-1, 1)] + [(Hk(s * .08, -.12, .12), .12) for s in (-1, 1)]
    m.perhalus = 3
    m.sisi_maks = None
    return m


# ---- klip
def diam(t, D=4.0):
    return {'badan': (.01 * gel(t, D), 0, 0), 'pinggul': (0, 0, .008 * gel(t, D, 1, .6)),
            'leher': (.03 * gel(t, D, 1, .4), .04 * gel(t, D, 1, 1), 0), 'leher2': (.02 * gel(t, D, 1, .8), .05 * gel(t, D, 1, 1.3), 0),
            'kepala': (.03 * gel(t, D, 2, .3), .06 * gel(t, D, 1, 1.6), .02 * gel(t, D, 1, .9)),
            'rahang': (.03 + .03 * gel(t, D, 4, 0.0), 0, 0),
            'ekor': (.03 * gel(t, D, 2), 0, .25 * gel(t, D, 2, .4)), 'ekor2': (.05 * gel(t, D, 2, .8), 0, .3 * gel(t, D, 2, 1.2)),
            'telinga_kanan': (.05 * gel(t, D, 1), 0, .12 * gel(t, D, 2, .5)), 'telinga_kiri': (.05 * gel(t, D, 1, 1.4), 0, -.12 * gel(t, D, 2, 1.7))}

def jalan(m, t, D=1.4):
    o = pose_jalan4(t, D, kaki_list(m), .32, 'langkah', 1.0)
    ext = {'badan': (.012 * gel(t, D, 2), 0, .02 * gel(t, D)), 'pinggul': (0, .03 * gel(t, D), .015 * gel(t, D, 1, .5)),
           'leher': (.05 * gel(t, D, 2, 1), .04 * gel(t, D), 0), 'leher2': (.04 * gel(t, D, 2, .6), .04 * gel(t, D, 1, .3), 0),
           'kepala': (-.03 * gel(t, D, 2, .2), .02 * gel(t, D, 1, .6), 0), 'rahang': (.03, 0, 0),
           'ekor': (.05, 0, .25 * gel(t, D)), 'ekor2': (.05, 0, .3 * gel(t, D, 1, -.7)),
           'telinga_kanan': (.04 * gel(t, D, 2), 0, .08 * gel(t, D, 2, .4)), 'telinga_kiri': (.04 * gel(t, D, 2, .5), 0, -.08 * gel(t, D, 2, 1.1))}
    return gabung(o, ext)

def merumput(t, D=6.0):
    e = amplop(t, D, 1.4, 1.2); ee = amplop(t, D, .8, .8)
    kunyah = .16 * lembut_pos(gel(t, .55, 1, -np.pi / 2) * .5 + .5, .1) * ss((t - 1.6) / .4) * ss((D - 1.4 - t) / .4)
    gigit = .04 * np.sin(2 * np.pi * (t - 1.5) / 1.5) * ss((t - 1.5) / .3) * ss((D - 1.5 - t) / .3)
    add = {'badan': (.05 * e, 0, 0), 'leher': (.52 * e + gigit, 0, 0), 'leher2': (.42 * e, 0, 0), 'kepala': (.36 * e, 0, 0),
           'rahang': (kunyah, 0, 0),
           'paha_depan_kanan': (-.3 * e, 0, 0), 'betis_depan_kanan': (.32 * e, 0, 0), 'kaki_depan_kanan': (-.05 * e, 0, 0),
           'paha_depan_kiri': (.1 * e, 0, 0), 'betis_depan_kiri': (.06 * e, 0, 0),
           'ekor': (.04 * e, 0, .35 * gel(t, 2.4) * ee), 'ekor2': (.05 * e, 0, .4 * gel(t, 2.4, 1, -.8) * ee),
           'telinga_kanan': (.1 * e, 0, .14 * gel(t, 3, 1, 0) * e), 'telinga_kiri': (.1 * e, 0, -.14 * gel(t, 3, 1, 1.2) * e)}
    return gabung(diam(t * 4.0 / D), add)

def mengembik(t, D=3.8):
    e = amplop(t, D, .9, .9)
    getar = .02 * gel(t, D / 7, 1, 0) * ss((t - .9) / .3) * ss((D - .9 - t) / .3)
    buka = .42 * ss((t - 1.0) / .4) * ss((D - 1.2 - t) / .4)
    add = {'badan': (-.035 * e, 0, 0), 'leher': (-.3 * e + getar, 0, 0), 'leher2': (-.24 * e + getar, 0, 0), 'kepala': (-.5 * e + getar, 0, 0),
           'rahang': (buka, 0, 0), 'ekor': (.0, 0, .28 * gel(t, 1.9) * e), 'ekor2': (-.05 * e, 0, .35 * gel(t, 1.9, 1, -.6) * e),
           'telinga_kanan': (-.2 * e, 0, .15 * e), 'telinga_kiri': (-.2 * e, 0, -.15 * e),
           'paha_depan_kanan': (.05 * e, 0, 0), 'paha_depan_kiri': (.05 * e, 0, 0)}
    return gabung(diam(t * 4.0 / D), add)

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']
def klip(m):
    return [('Diam', 4.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.4, lambda t: jalan(m, t), True),
            ('Merumput', 6.0, merumput, False), ('Mengembik', 3.8, mengembik, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kambing.glb'), m, klip(m), res=.0075, segitiga=7000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Kambing', 'versi': '2.0', 'kategori': 'hewan'}))
