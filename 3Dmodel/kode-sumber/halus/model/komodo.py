"""Komodo v2.0 (halus): kadal komodo ramah anak bertubuh kokoh berkulit cokelat keabuan berpita gelap dan bintik terang, leher panjang,
moncong tumpul, kaki kekar merentang, ekor tebal meruncing. Badan, leher, kepala, kaki, dan ekor = satu permukaan mulus;
pita punggung, perut krem, garis mulut, lubang hidung dicat. Mata kuning berpupil tegak dan lidah bercabang kuning = Bagian halus.
Tulang: akar, pinggul, badan, leher1, leher2, kepala, lidah, ekor1-4, kaki_/betis_/telapak_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (bernapas, leher bergoyang), Jalan (merayap, badan meliuk), Menjulurkan Lidah (lidah menjulur dan menyentak, kepala menoleh).
python3 komodo.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from scipy.spatial import cKDTree
from halus import *
from hewan_halus import pola_belang
import fast_simplification as _fs
_simp_asli = _fs.simplify
def _simp(V, F, r, **k):
    return _simp_asli(V, F, r, agg=4, **k)
_fs.simplify = _simp

SISI = {'kanan': -1, 'kiri': 1}
BAHAN = {'badan': mat('#7c6c50', .72), 'gelap': mat('#4b3f2e', .75), 'perut': mat('#cdbd90', .72), 'terang': mat('#b3a279', .75),
         'mata': mat('#e3a526', .28), 'pupil': mat('#0a0a0a', .25), 'hidung': mat('#2a231a', .6), 'dalam': mat('#a24b4a', .6),
         'lidah': mat('#e8c23a', .5), 'kuku': mat('#dcd3b0', .55), 'kilau': mat('#ffffff', .3)}


class ModelDetail(Model):
    """Pemecahan segitiga LOKAL hanya di sekitar cat detail kecil (garis mulut, hidung): tepi mulus tanpa membengkakkan file."""
    def cat_detail(s, bentuk, bahan, sisi=None):
        s.cat(bentuk, bahan); s.cat_list[-1]['detail'] = sisi or True
    def mesh(s, res=0.008, segitiga=20000, chunk=400000):
        smax = s.sisi_maks; s.sisi_maks = None
        semua = s.cat_list
        s.cat_list = []; per = s.perhalus; s.perhalus = 0
        V, F, N, _ = Model.mesh(s, res, segitiga, chunk)
        s.cat_list = semua; s.perhalus = per; s.sisi_maks = smax
        for _ in range(6):                                                    # cat lebar (pita): pecah segitiga besar di dekat batasnya
            C = V[F].mean(1)
            Lm = np.max([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 0)
            mk = np.zeros(len(F), bool)
            for c in semua:
                sm = smax if c.get('detail') is None else (smax if c['detail'] is True else c['detail'])
                dc = c['b'].d(C); dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
                mk |= ((np.abs(dc) < Lm * .6) | ((dv < 0) != (dc < 0)[:, None]).any(1)) & (Lm > sm)
            if not mk.any(): break
            V, F, N = s._pecah(V, F, N, mk)
        V, F, N = s._potong_warna(V, F, N)
        nl = np.linalg.norm(N, axis=1); jelek = nl < .5
        if jelek.any():
            fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fl = np.linalg.norm(fn, axis=1); fn = fn / np.maximum(fl, 1e-12)[:, None]
            acc = np.zeros_like(N)
            for i in range(3): np.add.at(acc, F[:, i], fn)
            al = np.linalg.norm(acc, axis=1); acc = acc / np.maximum(al, 1e-12)[:, None]
            N = N.copy(); N[jelek] = acc[jelek]
            masih = np.linalg.norm(N, axis=1) < .5; N[masih] = (0, 1, 0)
        N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        return V, F, N, s.label(V[F].mean(1))


def pola_bintik(lo, hi, jarak, r, seed=3, masker=None):
    """Bercak bulat tersebar acak: negatif = di dalam bercak."""
    rng = np.random.default_rng(seed)
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    n = np.ceil((hi - lo) / jarak).astype(int) + 1
    g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)
    pts = lo + (g + .15 + .7 * rng.random(g.shape)) * jarak
    tree = cKDTree(pts)
    def fn(P):
        d, _ = tree.query(P)
        v = d - r
        if masker is not None: v = np.where(masker(P), v, 1.0)
        return v
    return daerah(fn, lo, hi)


YB = .3                                                     # tinggi poros badan
EK = [(0, .27, -.62), (0, .24, -.98), (0, .2, -1.34), (0, .16, -1.7), (0, .12, -2.05)]
KAKI_T = {}
for _sn, _s in SISI.items():
    KAKI_T['depan_' + _sn] = [(_s * .15, .23, .34), (_s * .31, .15, .38), (_s * .33, .03, .45)]
    KAKI_T['belakang_' + _sn] = [(_s * .16, .23, -.3), (_s * .32, .15, -.35), (_s * .34, .03, -.28)]
MULUT_Y = .268


def buat():
    m = ModelDetail('Komodo', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .29, -.3))
    m.tulang('badan', 'pinggul', (0, .3, .1))
    m.tulang('leher1', 'badan', (0, .33, .48)); m.tulang('leher2', 'leher1', (0, .33, .76)); m.tulang('kepala', 'leher2', (0, .32, .98))
    m.tulang('lidah', 'kepala', (0, .262, 1.36))
    m.tulang('ekor1', 'pinggul', EK[0]); m.tulang('ekor2', 'ekor1', EK[1]); m.tulang('ekor3', 'ekor2', EK[2]); m.tulang('ekor4', 'ekor3', EK[3])
    for sn in SISI:
        for nm, ind in (('depan', 'badan'), ('belakang', 'pinggul')):
            t = KAKI_T['%s_%s' % (nm, sn)]
            m.tulang('kaki_%s_%s' % (nm, sn), ind, t[0]); m.tulang('betis_%s_%s' % (nm, sn), 'kaki_%s_%s' % (nm, sn), t[1])
            m.tulang('telapak_%s_%s' % (nm, sn), 'betis_%s_%s' % (nm, sn), t[2])
    # badan: dada, perut, pinggul (elipsoid lebar dilebur besar)
    m.tambah(elips((0, .3, .2), (.21, .19, .4)), 'badan', 'badan', k=.1, lentur=.14)
    m.tambah(elips((0, .29, -.26), (.22, .19, .38)), 'pinggul', 'badan', k=.11, lentur=.14)
    m.tambah(elips((0, .26, -.02), (.2, .17, .4)), 'badan', 'badan', k=.12, lentur=.14)
    # leher panjang berantai + kepala + moncong tumpul
    m.tambah(kapsul((0, .33, .45), (0, .335, .78), .135, .11), 'leher1', 'badan', k=.07, lentur=.1)
    m.tambah(kapsul((0, .335, .76), (0, .325, 1.0), .11, .098), 'leher2', 'badan', k=.06, lentur=.08)
    m.tambah(elips((0, .315, 1.09), (.1, .09, .14)), 'kepala', 'badan', k=.05, lentur=.07)
    m.tambah(kapsul((0, .3, 1.12), (0, .278, 1.31), .088, .06), 'kepala', 'badan', k=.045, lentur=.05)
    m.tambah(elips((0, .274, 1.33), (.058, .052, .055)), 'kepala', 'badan', k=.03, lentur=.04)
    # dagu/rahang bawah lebih terang
    m.tambah(kapsul((0, .243, 1.1), (0, .236, 1.31), .068, .045), 'kepala', 'perut', k=.03, lentur=.05, prioritas=-.01)
    # tonjolan alis di atas mata
    for s in (-1, 1):
        m.tambah(elips((s * .07, .358, 1.1), (.032, .02, .05)), 'kepala', 'badan', k=.02, lentur=.03)
    # ekor tebal meruncing
    ek = [((0, .26, -.7), (.15, .14, .3), 'ekor1'), ((0, .225, -1.05), (.11, .11, .3), 'ekor2'),
          ((0, .19, -1.4), (.075, .08, .3), 'ekor3'), ((0, .15, -1.76), (.045, .055, .3), 'ekor4'), ((0, .115, -2.1), (.022, .03, .2), 'ekor4')]
    for c, r, b in ek: m.tambah(elips(c, r), b, 'badan', k=.1, lentur=.1)
    # kaki
    for sn, s in SISI.items():
        for nm in ('depan', 'belakang'):
            t = [np.array(q) for q in KAKI_T['%s_%s' % (nm, sn)]]
            m.tambah(kapsul(t[0], t[1], .1, .066), 'kaki_%s_%s' % (nm, sn), 'badan', k=.06, lentur=.09)
            m.tambah(kapsul(t[1], t[2] + (0, .02, 0), .066, .048), 'betis_%s_%s' % (nm, sn), 'badan', k=.035, lentur=.06)
            f = t[2] + np.array([0, 0, .05])
            m.tambah(elips(f + (0, .005, 0), (.055, .022, .09)), 'telapak_%s_%s' % (nm, sn), 'badan', k=.025, lentur=.04)
            for j in (-1, 0, 1):
                a = f + np.array([s * .016 * j, 0, .075]); b = a + np.array([s * .03 * j, 0, .05])
                m.tambah(kapsul(a, b, .02, .013), 'telapak_%s_%s' % (nm, sn), 'badan', k=.015, lentur=.03)
                m.tambah(elips(b + (s * .006 * j, -.002, .022), (.011, .009, .026)), 'telapak_%s_%s' % (nm, sn), 'kuku', k=.008, lentur=.02, prioritas=.004)
    m.kurang(kotak((0, -.2, 0), (6, .4, 8), .001), k=.01)
    # ---- cat: perut krem, pita punggung gelap, bercak terang, garis mulut, hidung
    def perut(P):
        y0 = np.where(P[:, 2] > .5, .3, np.where(P[:, 2] > -.5, .28, .22))
        return np.maximum(P[:, 1] - (y0 - .08), -2.2 - P[:, 2])
    m.cat(daerah(perut, (-.6, -.01, -2.2), (.6, .5, 1.5)), 'perut')
    kaki_k = []
    for sn in SISI:
        for nm in ('depan', 'belakang'):
            t = [np.array(q) for q in KAKI_T['%s_%s' % (nm, sn)]]
            kaki_k += [kapsul(t[0], t[1], .093), kapsul(t[1], t[2] + (0, .05, .0), .062)]
    m.cat(daerah(lambda P: np.min([b.d(P) for b in kaki_k], 0), (-.6, -.05, -.6), (.6, .3, .7)), 'badan')                  # kaki tetap cokelat
    def punggung(P): return (P[:, 1] > .33 + np.where(P[:, 2] < -.7, -.1 * (-.7 - P[:, 2]) * 1.0, 0)) & (P[:, 2] > -2.1) & (P[:, 2] < 1.0)
    m.cat(pola_belang(2, .2, .07, .02, masker=punggung), 'gelap')
    m.cat(pola_bintik((-.4, .1, -2.1), (.4, .5, 1.0), .12, .028, seed=5, masker=lambda P: punggung(P) & (P[:, 1] > .3)), 'terang')
    m.cat_detail(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 1] - MULUT_Y) - .0035, 1.07 - P[:, 2]]) + np.where(P[:, 2] < 1.5, 0, 1), (-.2, MULUT_Y - .03, 1.0), (.2, MULUT_Y + .03, 1.55)), 'gelap', sisi=.012)   # garis mulut
    for s in (-1, 1):
        m.cat_detail(elips((s * .024, .298, 1.375), (.012, .008, .02)), 'hidung', sisi=.01)                                     # lubang hidung
    m.perhalus = 0; m.sisi_maks = .06
    # ---- mata (Bagian halus): bola kuning + pupil tegak, di kepala
    for s in (-1, 1):
        e = np.array((s * .084, .352, 1.075))
        b = Bagian(BAHAN, res=.0012, segitiga=420); b.perhalus = 1
        b.tambah(elips(e, (.03, .03, .032)), None, 'mata', k=.003)
        b.cat(elips(e + (s * .017, .003, .014), (.009, .027, .014)), 'pupil')
        b.cat(elips(e + (s * .02, .013, .024), (.005, .005, .009)), 'kilau')
        m.pasang(b, 'kepala')
    # ---- lidah bercabang
    ld = Bagian(BAHAN, res=.0016, segitiga=800); ld.perhalus = 0
    p0 = np.array((0, .262, 1.36))
    ld.tambah(kapsul(p0, p0 + (0, 0, .22), .015, .009), None, 'lidah', k=.004)
    for s in (-1, 1):
        ld.tambah(kapsul(p0 + (0, 0, .21), p0 + (s * .075, .0, .31), .0095, .004), None, 'lidah', k=.003)
    m.pasang(ld, 'lidah')
    return m


KAKI = ['telapak_%s_%s' % (n, s) for n in ('depan', 'belakang') for s in ('kanan', 'kiri')]
Y_LIDAH = .001

def ekor_g(t, D, a=1.0, k=1, ph=0.0):
    return {'ekor1': (0, .1 * a * gel(t, D, k, ph), 0), 'ekor2': (0, .14 * a * gel(t, D, k, ph - .7), 0),
            'ekor3': (0, .18 * a * gel(t, D, k, ph - 1.4), 0), 'ekor4': (0, .22 * a * gel(t, D, k, ph - 2.1), 0)}

def lidah_o(g, s):
    skala_tulang(g, {'lidah': (1, 1, max(float(s), .001))})
    return g

def diam(t, D=4.0):
    o = {'badan': (.012 * gel(t, D), .025 * gel(t, D, 1, 1), 0), 'pinggul': (.006 * gel(t, D, 1, .5), 0, 0),
         'leher1': (-.02 * gel(t, D, 1, .5), .06 * gel(t, D, 1, 1.4), 0), 'leher2': (.02 * gel(t, D, 1, 1.2), .08 * gel(t, D, 1, 2.0), 0),
         'kepala': (.015 * gel(t, D, 2, .3), .06 * gel(t, D, 1, 2.6), 0)}
    o.update(ekor_g(t, D, 1.0))
    return o

def melangkah(t, D=2.0, A=.42, L=.3, liuk=.12):
    o = {}
    fase = {('depan', 'kanan'): 0, ('belakang', 'kiri'): 0, ('depan', 'kiri'): .5, ('belakang', 'kanan'): .5}
    for (nm, sn), ph0 in fase.items():
        s = SISI[sn]; ph = 2 * np.pi * (t / D + ph0)
        naik = lembut_pos(np.cos(ph + .25), .25) / 1.1
        o['kaki_%s_%s' % (nm, sn)] = (0, -s * A * np.sin(ph), s * L * naik)
        o['betis_%s_%s' % (nm, sn)] = (0, 0, -s * .5 * L * naik)
        o['telapak_%s_%s' % (nm, sn)] = (0, s * .5 * A * np.sin(ph), 0)
    ph = 2 * np.pi * t / D
    o.update({'pinggul': (0, -liuk * .8 * np.sin(ph), 0), 'badan': (0, liuk * 1.4 * np.sin(ph), 0),
              'leher1': (0, -liuk * 1.3 * np.sin(ph - .3), 0), 'leher2': (0, -liuk * 1.0 * np.sin(ph - .6), 0), 'kepala': (0, liuk * .6 * np.sin(ph - .9), 0),
              'ekor1': (0, -liuk * 1.2 * np.sin(ph - .6), 0), 'ekor2': (0, liuk * 1.4 * np.sin(ph - 1.4), 0),
              'ekor3': (0, liuk * 1.6 * np.sin(ph - 2.2), 0), 'ekor4': (0, liuk * 1.8 * np.sin(ph - 3.0), 0)})
    return o

def klip():
    def f_diam(t): return lidah_o(gabung(diam(t)), Y_LIDAH)
    def f_jalan(t): return lidah_o(gabung(melangkah(t, 2.0)), Y_LIDAH)
    def f_lidah(t, D=6.0):
        e = amplop(t, D, 1.2, 1.2)
        ju = kunci(t, [(0, 0), (1.3, 0), (1.8, 1.0), (2.1, .25), (2.4, 1.0), (2.7, .3), (3.0, .95), (3.6, 0), (D, 0)])
        toleh = kunci(t, [(0, 0), (1.2, 0), (2.0, .45), (3.4, -.35), (4.6, 0), (D, 0)])
        naik = kunci(t, [(0, 0), (1.2, 0), (2.0, 1), (3.6, 1), (4.6, 0), (D, 0)])
        add = {'leher1': (-.1 * naik, .35 * toleh, 0), 'leher2': (-.12 * naik, .4 * toleh, 0), 'kepala': (-.1 * naik, .3 * toleh, 0),
               'badan': (.03 * naik, 0, 0)}
        g = gabung(diam(t * 4.0 / D), add)
        return lidah_o(g, Y_LIDAH + (1 - Y_LIDAH) * ju)
    return [('Diam', 4.0, f_diam, True), ('Jalan', 2.0, f_jalan, True), ('Menjulurkan Lidah', 6.0, f_lidah, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    res = float(sys.argv[2]) if len(sys.argv) > 2 else .007
    m = buat()
    print(tulis_glb(os.path.join(out, 'komodo.glb'), m, klip(), res=res, segitiga=9000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Komodo', 'versi': '2.0', 'kategori': 'hewan'}))
