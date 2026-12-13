"""Rusa v2.0 (halus): rusa tutul jantan - bulu cokelat kemerahan bertutul putih, garis gelap di punggung, perut, dada dan dagu putih,
tanduk bercabang, telinga lebar, mata gelap besar, kuku gelap. Tutul, garis punggung, wajah, kuku = cat (tanpa tonjolan).
Tulang: akar, pinggul, badan, leher, leher2, kepala, rahang, telinga_*, ekor, ekor2, paha_/betis_/kaki_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (bernapas, telinga dan ekor bergerak), Jalan, Makan Daun (leher terulur ke depan menjangkau daun sambil mengunyah),
Waspada (kepala terangkat, telinga menghadap ke depan, menoleh pelan).
python3 rusa.py <folder_keluaran>"""
import sys, os
sys.path.insert(0, '/home/claude/thb/3Dmodel/kode-sumber/halus')
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from halus import *
from hewan_halus import *

BAHAN = {'cokelat': mat('#b9783f', .8), 'gelap': mat('#5b3519', .8), 'putih': mat('#f4eee0', .8), 'kuku': mat('#2c2420', .5),
         'hidung': mat('#17110f', .5), 'moncong': mat('#3d2d26', .6), 'mata': mat('#130d0b', .22), 'kilau': mat('#ffffff', .3),
         'iris': mat('#4b2a14', .3), 'tanduk': mat('#c9b48a', .55), 'ujung': mat('#efe4c6', .5), 'dalam': mat('#e7b9a8', .7), 'krem': mat('#dcc196', .8)}


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala, telinga dan tanduk."""
    pusat = None; radius = .2; lanjut = 2; ekstra = []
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
    G = np.random.default_rng(seed).normal(size=(16, 16, 16)); lo = np.asarray(lo, float)
    def f(P):
        u = (P - lo) / sp; i = np.clip(np.floor(u).astype(int), 0, 14); t = ss(u - i); v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                    v = v + w * G[i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz]
        return v
    return f


def bintik(lo, hi, jarak, r, seed=3, masker=None):
    """Bintik bulat acak (cat): negatif = di dalam bintik. Ukuran tiap bintik bervariasi."""
    rng = np.random.default_rng(seed); lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    n = np.ceil((hi - lo) / jarak).astype(int) + 1
    g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)
    pts = lo + (g + .2 + .6 * rng.random(g.shape)) * jarak
    rad = r * (.65 + .7 * rng.random(len(pts))); tree = cKDTree(pts)
    def fn(P):
        d, i = tree.query(P); v = d - rad[i]
        return np.where(masker(P), v, 1.0) if masker is not None else v
    return daerah(fn, lo, hi)


def buat():
    m = ModelWajah('Rusa', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .9, -.4))
    m.tulang('badan', 'pinggul', (0, .9, .2))
    LEHER = [(0, 1.02, .52), (0, 1.22, .67), (0, 1.4, .8)]
    m.tulang('leher', 'badan', LEHER[0]); m.tulang('leher2', 'leher', LEHER[1]); m.tulang('kepala', 'leher2', LEHER[2])
    d = np.array([0, -.5, .87]); d /= np.linalg.norm(d); up = np.array([0, .87, .5]); up /= np.linalg.norm(up)
    R = np.stack([[1, 0, 0], d, up], 1)
    hc = np.array([0, 1.46, .9])
    def Hk(x, y, z): return hc + np.array([x, 0, 0]) + d * y + up * z             # x = X dunia (kiri +), y ke moncong, z ke atas kepala
    m.tulang('rahang', 'kepala', tuple(Hk(0, .0, -.06)))
    m.tulang('telinga_kanan', 'kepala', tuple(Hk(-.065, -.07, .05))); m.tulang('telinga_kiri', 'kepala', tuple(Hk(.065, -.07, .05)))
    m.tulang('ekor', 'pinggul', (0, 1.0, -.64)); m.tulang('ekor2', 'ekor', (0, .93, -.74))

    # ---- badan: dada, perut, pantat, gumba dilebur jadi satu
    m.tambah(elips((0, .93, .44), (.17, .26, .3)), 'badan', 'cokelat', k=.09, lentur=.16)
    m.tambah(elips((0, .88, .0), (.19, .245, .42)), 'badan', 'cokelat', k=.11, lentur=.2)
    m.tambah(elips((0, .94, -.4), (.17, .235, .3)), 'pinggul', 'cokelat', k=.1, lentur=.16)
    m.tambah(elips((0, 1.09, .45), (.1, .07, .2)), 'badan', 'cokelat', k=.08, lentur=.12)              # gumba
    # ---- leher (tegak, ramping menuju kepala)
    jr = [.115, .088, .068]
    for i, nm in enumerate(['leher', 'leher2']):
        m.tambah(kapsul(LEHER[i], LEHER[i + 1], jr[i], jr[i + 1]), nm, 'cokelat', k=.06, lentur=.12)
    m.tambah(elips((0, 1.12, .58), (.1, .13, .13)), 'leher', 'cokelat', k=.07, lentur=.12)              # pangkal leher
    # ---- kepala
    m.tambah(elips(hc, (.07, .11, .075), R), 'kepala', 'cokelat', k=.035, lentur=.07)
    m.tambah(elips(Hk(0, .15, -.02), (.047, .09, .042), R), 'kepala', 'cokelat', k=.04, lentur=.05)
    m.tambah(elips(Hk(0, .235, -.025), (.04, .04, .036), R), 'kepala', 'cokelat', k=.03, lentur=.04)
    m.tambah(kapsul(Hk(0, .05, -.062), Hk(0, .225, -.048), .035, .026), 'rahang', 'cokelat', k=.03, lentur=.05)
    for s in (-1, 1):
        m.tambah(elips(Hk(s * .045, .04, -.03), (.038, .06, .045), R), 'kepala', 'cokelat', k=.035, lentur=.05)
    # ---- tanduk bercabang (kiri/kanan): batang utama melengkung ke atas-belakang-depan, dua cabang
    def tabung_spline(P, r0, r1, bone='kepala', mat_='tanduk', n=9):
        tt = np.linspace(0, len(P) - 1, n); pts = CubicSpline(np.arange(len(P)), np.array(P))(tt)
        rr = np.interp(tt, np.arange(len(P)), np.linspace(r0, r1, len(P)))
        bs = [kapsul(pts[i], pts[i + 1], rr[i], rr[i + 1]) for i in range(n - 1)]
        m.tambah(Bentuk(lambda Q: np.min([b.d(Q) for b in bs], 0), np.min([b.lo for b in bs], 0), np.max([b.hi for b in bs], 0)),
                 bone, mat_, k=.02, lentur=.03)
        return pts
    ant_pts = {}
    for s in (-1, 1):
        m.tambah(elips(Hk(s * .038, -.035, .07), (.03, .03, .026), R), 'kepala', 'cokelat', k=.025, lentur=.04)        # pangkal tanduk
        batang = [Hk(s * .038, -.035, .075), Hk(s * .062, -.075, .17), Hk(s * .105, -.1, .29), Hk(s * .15, -.06, .41), Hk(s * .17, .03, .52)]
        cab1 = [Hk(s * .058, -.06, .15), Hk(s * .068, .03, .21), Hk(s * .066, .1, .27)]
        cab2 = [Hk(s * .105, -.1, .29), Hk(s * .15, -.16, .37), Hk(s * .2, -.18, .46)]
        p1 = tabung_spline(batang, .03, .014, n=11)
        p2 = tabung_spline(cab1, .021, .011, n=6)
        p3 = tabung_spline(cab2, .021, .011, n=6)
        ant_pts[s] = [p1[-1], p2[-1], p3[-1]]
    # ---- telinga lebar (daun) menghadap ke samping-depan
    for sn, s_ in SISI.items():
        e = np.array([s_ * .8, -.1, .52]); e /= np.linalg.norm(e)
        c = Hk(s_ * .1, -.075, .07)
        Re = sumbu(e, (0, 0, 1))
        ear = elips(c + e * .06, (.052, .105, .013), Re)
        m.tambah(ear, 'telinga_' + sn, 'cokelat', k=.015, lentur=.04)
        m.cat(daerah(lambda P, c=c, e=e, Re=Re: np.maximum(elips(c + e * .062 + (Re[:, 2] * .006), (.038, .08, .01), Re).d(P), 0.0), (-.5, .7, .2), (.5, 1.6, 1.2)), 'dalam')
    # ---- ekor pendek
    m.tambah(kapsul((0, 1.0, -.64), (0, .93, -.74), .035, .03), 'ekor', 'cokelat', k=.04, lentur=.06)
    m.tambah(kapsul((0, .93, -.74), (0, .83, -.77), .03, .02), 'ekor2', 'cokelat', k=.02, lentur=.05)
    # ---- kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, [(s * .11, .86, .45), (s * .11, .5, .47), (s * .11, .27, .45), (s * .11, 0, .46)],
                   [.07, .04, .028, .026], 'badan', 'cokelat', 'cokelat', (.03, .03, .038), k_lebur=.04)
        kaki_hewan(m, 'belakang', sn, [(s * .12, .86, -.42), (s * .12, .56, -.31), (s * .12, .3, -.46), (s * .12, 0, -.43)],
                   [.095, .052, .03, .025], 'pinggul', 'cokelat', 'cokelat', (.03, .03, .038), k_lebur=.04)
    m.kurang(kotak((0, -.2, 0), (6, .4, 6), .001), k=.008)

    # ---- cat
    n1 = derau((-1.2, -.5, -1.6), .5, 5); n2 = derau((-1.2, -.5, -1.6), .2, 9)
    # perut, dada, bawah leher & lengan dalam: putih (tepi organik)
    kaki_tebal = []
    for s_ in (-1, 1):
        for pts, rr in (([(s_ * .11, .86, .45), (s_ * .11, .5, .47), (s_ * .11, .27, .45)], [.075, .05, .04]),
                        ([(s_ * .12, .86, -.42), (s_ * .12, .56, -.31), (s_ * .12, .3, -.46)], [.1, .065, .045])):
            for i in range(2): kaki_tebal.append(kapsul(pts[i], pts[i + 1], rr[i] + .03, rr[i + 1] + .03))
    perut_e = elips((0, .62, .02), (.24, .16, .66))
    def putih(P):
        dl = np.min([b.d(P) for b in kaki_tebal], 0)
        dp = perut_e.d(P) + .012 * n2(P) + .01 * n1(P)
        return np.maximum(dp, -dl)
    m.cat(daerah(putih, (-1, .2, -1.2), (1, 1.0, 1.2)), 'putih')
    for sn, s_ in SISI.items():                                                      # kaki lebih terang (cat mengikuti sumbu kaki)
        for pts, rr in (([(s_ * .11, .7, .45), (s_ * .11, .5, .47), (s_ * .11, .27, .45), (s_ * .11, 0, .46)], [.078, .062, .048, .042]),
                        ([(s_ * .12, .7, -.4), (s_ * .12, .56, -.31), (s_ * .12, .3, -.46), (s_ * .12, 0, -.43)], [.105, .078, .056, .045])):
            for i in range(3):
                m.cat(kapsul(pts[i], pts[i + 1], rr[i], rr[i + 1]), 'krem')
    m.cat(elips(Hk(0, .12, -.07), (.05, .1, .04), R), 'putih')                      # dagu
    m.cat(elips((0, 1.08, .62), (.045, .11, .12)), 'putih')                          # tenggorokan
    m.cat(elips((0, .96, -.74), (.07, .06, .04)), 'putih')                           # bantalan pantat
    m.cat(elips((0, .84, -.78), (.04, .05, .04)), 'putih')                           # ujung ekor
    # garis gelap di punggung, dari tengkuk ke ekor
    def garis(P):
        n = .005 * n2(P)
        return np.maximum.reduce([np.abs(P[:, 0]) - .026 - n, 1.03 - P[:, 1], np.abs(P[:, 2] + .12) - .6])
    m.cat(daerah(garis, (-.1, .95, -.8), (.1, 1.3, .8)), 'gelap')
    # tutul putih di badan, pantat, pangkal leher
    def masker(P):
        return (P[:, 1] > .76) & (P[:, 2] > -.7) & (P[:, 2] < .63) & (np.abs(P[:, 0]) > .02) & ~((P[:, 1] < .9) & (np.abs(P[:, 0]) < .1))
    m.cat(bintik((-.3, .7, -.8), (.3, 1.3, .7), .088, .022, seed=11, masker=masker), 'putih')
    def masker2(P):
        return (P[:, 1] > .9) & (P[:, 1] < 1.34) & (P[:, 2] > .5) & (P[:, 2] < .82) & (np.abs(P[:, 0]) > .02)
    m.cat(bintik((-.2, .9, .45), (.2, 1.4, .85), .085, .017, seed=21, masker=masker2), 'putih')
    m.cat(daerah(lambda P: P[:, 1] - .05, (-1, -.1, -1.2), (1, .2, 1.2)), 'kuku')
    # wajah: moncong gelap, hidung, mata gelap besar
    m.cat(elips(Hk(0, .265, -.024), (.046, .035, .04), R), 'moncong')
    for s in (-1, 1):
        m.cat(elips(Hk(s * .02, .292, -.01), (.011, .012, .014), R), 'hidung')
        e = Hk(s * .064, .05, .033)
        for _ in range(8): e = e - m.normal(e[None])[0] * m.sdf(e[None])[0]
        n_ = m.normal(e[None])[0]
        ut = up - (up @ n_) * n_; ut /= np.linalg.norm(ut); ft = d - (d @ n_) * n_; ft /= np.linalg.norm(ft)
        m.cat(elips(e, (.031, .031, .031)), 'iris')
        m.cat(elips(e + ft * .003, (.021, .021, .021)), 'mata')
        kc = e + ut * .014 + ft * .01
        for _ in range(6): kc = kc - m.normal(kc[None])[0] * m.sdf(kc[None])[0]
        m.cat(elips(kc, (.0085, .0085, .0085)), 'kilau')
        m.cat(elips(Hk(s * .066, .05, .075), (.02, .03, .006), R), 'krem')                     # alis terang
    # ujung tanduk berwarna gading
    for s in (-1, 1):
        for q in ant_pts[s]:
            m.cat(elips(q, .03), 'ujung')
    m.perhalus = 3
    m.pusat = hc + d * .05; m.radius = .3
    m.ekstra = [(Hk(s_ * .1, -.075, .07), .12) for s_ in (-1, 1)] + [(Hk(s * .1, -.09, .3), .16) for s in (-1, 1)]
    m.sisi_maks = None
    return m


# ---- klip
def diam(t, D=4.0):
    return {'badan': (.01 * gel(t, D), 0, 0), 'pinggul': (0, 0, .008 * gel(t, D, 1, .6)),
            'leher': (.03 * gel(t, D, 1, .4), .05 * gel(t, D, 1, 1), 0), 'leher2': (.03 * gel(t, D, 1, .8), .06 * gel(t, D, 1, 1.3), 0),
            'kepala': (.03 * gel(t, D, 2, .3), .07 * gel(t, D, 1, 1.6), .02 * gel(t, D, 1, .9)),
            'rahang': (.025 + .025 * gel(t, D, 4, 0), 0, 0),
            'ekor': (.03 * gel(t, D, 2), 0, .22 * gel(t, D, 2, .4)), 'ekor2': (.05 * gel(t, D, 2, .8), 0, .28 * gel(t, D, 2, 1.2)),
            'telinga_kanan': (.05 * gel(t, D, 1), 0, .14 * gel(t, D, 2, .5)), 'telinga_kiri': (.05 * gel(t, D, 1, 1.4), 0, -.14 * gel(t, D, 2, 1.7))}

def jalan(m, t, D=1.5):
    o = pose_jalan4(t, D, kaki_list(m), .27, 'langkah', 1.0)
    ext = {'badan': (.012 * gel(t, D, 2), 0, .02 * gel(t, D)), 'pinggul': (0, .03 * gel(t, D), .015 * gel(t, D, 1, .5)),
           'leher': (.06 * gel(t, D, 2, 1), .04 * gel(t, D), 0), 'leher2': (.05 * gel(t, D, 2, .6), .04 * gel(t, D, 1, .3), 0),
           'kepala': (-.04 * gel(t, D, 2, .2), .02 * gel(t, D, 1, .6), 0), 'rahang': (.03, 0, 0),
           'ekor': (.05, 0, .2 * gel(t, D)), 'ekor2': (.05, 0, .26 * gel(t, D, 1, -.7)),
           'telinga_kanan': (.04 * gel(t, D, 2), 0, .08 * gel(t, D, 2, .4)), 'telinga_kiri': (.04 * gel(t, D, 2, .5), 0, -.08 * gel(t, D, 2, 1.1))}
    return gabung(o, ext)

def makan_daun(t, D=6.0):
    e = amplop(t, D, 1.4, 1.3); ee = amplop(t, D, .8, .8)
    kunyah = .17 * lembut_pos(gel(t, .55, 1, -np.pi / 2) * .5 + .5, .1) * ss((t - 1.8) / .4) * ss((D - 1.5 - t) / .4)
    gigit = .06 * np.sin(2 * np.pi * (t - 1.7) / 1.5) * ss((t - 1.7) / .3) * ss((D - 1.6 - t) / .3)
    add = {'badan': (.025 * e, 0, 0), 'leher': (.5 * e + gigit, 0, 0), 'leher2': (.3 * e, 0, 0), 'kepala': (.22 * e + .5 * gigit, 0, 0),
           'rahang': (kunyah, 0, 0),
           'ekor': (.04 * e, 0, .3 * gel(t, 2.4) * ee), 'ekor2': (.05 * e, 0, .35 * gel(t, 2.4, 1, -.8) * ee),
           'telinga_kanan': (.1 * e, 0, .14 * gel(t, 3, 1, 0) * e), 'telinga_kiri': (.1 * e, 0, -.14 * gel(t, 3, 1, 1.2) * e)}
    return gabung(diam(t * 4.0 / D), add)

def waspada(t, D=5.0):
    e = amplop(t, D, .9, .9)
    toleh = kunci(t, [(0, 0), (1.2, 0), (2.0, .45), (2.9, .45), (3.7, -.4), (4.1, -.4), (D, 0)])
    add = {'badan': (-.02 * e, 0, 0), 'leher': (-.16 * e, toleh * .4, 0), 'leher2': (-.12 * e, toleh * .4, 0), 'kepala': (-.1 * e, toleh * .5, 0),
           'telinga_kanan': (-.35 * e, 0, -.3 * e + .1 * gel(t, 1.2) * e), 'telinga_kiri': (-.35 * e, 0, .3 * e - .1 * gel(t, 1.2, 1, 1) * e),
           'ekor': (.2 * e, 0, 0), 'ekor2': (.15 * e, 0, 0)}
    return gabung(diam(t * 4.0 / D), add)

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']
def klip(m):
    return [('Diam', 4.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.5, lambda t: jalan(m, t), True),
            ('Makan Daun', 6.0, makan_daun, False), ('Waspada', 5.0, waspada, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'rusa.glb'), m, klip(m), res=.0065, segitiga=2000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Rusa', 'versi': '2.0', 'kategori': 'hewan'}))
