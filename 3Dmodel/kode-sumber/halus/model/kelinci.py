"""Kelinci v2.0 (halus): kelinci cokelat keabuan, dada, perut, moncong, telapak dan ekor bulat putih, telinga panjang tegak
dengan bagian dalam merah muda dan ujung gelap, mata besar bulat berkilau, hidung merah muda, kumis tipis. Badan, kepala, kaki
belakang yang besar, dan ekor satu permukaan mulus; pola dicat.
Tulang: akar, pinggul, badan, leher, kepala, rahang, telinga_kanan/kiri (+ telinga_*2 ruas ujung), ekor, paha_/betis_/kaki_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (bernapas, telinga dan hidung bergerak), Jalan (melompat-lompat), Makan (menunduk mengunyah).
python3 kelinci.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'bulu': mat('#b79a80', .85), 'gelap': mat('#7d6350', .85), 'putih': mat('#f5efe6', .85), 'dalam_telinga': mat('#f0b1b4', .7),
         'hidung': mat('#e8828f', .5), 'mata': mat('#241812', .2), 'kilau': mat('#ffffff', .25), 'mulut': mat('#8b4a4a', .6),
         'kumis': mat('#f4f1ea', .5), 'kuku': mat('#e9dfd0', .6)}


class ModelDetail(Model):
    """Model dengan pemecahan segitiga LOKAL: hanya di sekitar cat detail kecil (mata, hidung, telinga) segitiga
    dipecah sampai sisi_maks, supaya tepinya bulat mulus tanpa membengkakkan ukuran file."""
    def cat_detail(s, bentuk, bahan, sisi=None):
        s.cat(bentuk, bahan); s.cat_list[-1]['detail'] = sisi or True
    def mesh(s, res=0.008, segitiga=20000, chunk=400000):
        smax = s.sisi_maks; s.sisi_maks = None
        semua = s.cat_list
        s.cat_list = []; per = s.perhalus; s.perhalus = 0
        V, F, N, _ = Model.mesh(s, res, segitiga, chunk)
        s.cat_list = semua; s.perhalus = per; s.sisi_maks = smax
        det = [c for c in semua if c.get('detail')]
        for _ in range(6):
            C = V[F].mean(1)
            Lm = np.max([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 0)
            mk = np.zeros(len(F), bool)
            for c in det:
                sm = smax if c['detail'] is True else c['detail']
                dc = c['b'].d(C); dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
                mk |= ((np.abs(dc) < Lm * .6) | ((dv < 0) != (dc < 0)[:, None]).any(1)) & (Lm > sm)
            if not mk.any(): break
            V, F, N = s._pecah(V, F, N, mk)
        for _ in range(s.perhalus): V, F, N = s._perhalus_batas(V, F, N, res)
        V, F, N = s._potong_warna(V, F, N)
        return V, F, N, s.label(V[F].mean(1))


def daun(alas, ujung, r0, r1, tebal, n):
    """Telinga/daun pipih: kerucut bulat yang dipipihkan sepanjang normal n."""
    k = kapsul(alas, ujung, r0, r1); a = np.asarray(alas, float); n = np.asarray(n, float); n = n / np.linalg.norm(n)
    return Bentuk(lambda P: np.maximum(k.d(P), np.abs((P - a) @ n) - tebal), k.lo, k.hi)


KAKI_TITIK = {}
for _sn, _s in SISI.items():
    KAKI_TITIK['depan_' + _sn] = [(_s * .055, .125, .095), (_s * .057, .072, .08), (_s * .052, .032, .108), (_s * .052, 0, .13)]
    KAKI_TITIK['belakang_' + _sn] = [(_s * .075, .15, -.135), (_s * .092, .088, -.075), (_s * .08, .036, -.215), (_s * .08, 0, -.085)]


def buat():
    m = ModelDetail('Kelinci', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .14, -.13))
    m.tulang('badan', 'pinggul', (0, .145, .02))
    m.tulang('leher', 'badan', (0, .165, .11))
    m.tulang('kepala', 'leher', (0, .2, .165))
    m.tulang('rahang', 'kepala', (0, .19, .225))
    m.tulang('ekor', 'pinggul', (0, .17, -.235))
    TE = {}
    for sn, s in SISI.items():
        a = np.array([s * .034, .255, .163]); b = np.array([s * .05, .345, .152]); c = np.array([s * .066, .435, .118])
        m.tulang('telinga_' + sn, 'kepala', tuple(a)); m.tulang('telinga_%s2' % sn, 'telinga_' + sn, tuple(b)); TE[sn] = (a, b, c)
    # badan: dada, tengah, pinggul besar
    m.tambah(elips((0, .15, .06), (.088, .092, .105)), 'badan', 'bulu', k=.04, lentur=.07)
    m.tambah(elips((0, .145, -.03), (.09, .09, .12)), 'badan', 'bulu', k=.05, lentur=.08)
    m.tambah(elips((0, .15, -.14), (.105, .105, .105)), 'pinggul', 'bulu', k=.05, lentur=.08)
    for s in (-1, 1):
        m.tambah(elips((s * .075, .125, -.125), (.062, .082, .1)), 'pinggul', 'bulu', k=.03, lentur=.05)       # paha besar
    m.tambah(kapsul((0, .165, .105), (0, .2, .155), .07, .056), 'leher', 'bulu', k=.035, lentur=.06)
    # kepala: tengkorak, pipi, moncong, dagu
    m.tambah(elips((0, .214, .185), (.058, .056, .068)), 'kepala', 'bulu', k=.02, lentur=.035)
    for s in (-1, 1):
        m.tambah(elips((s * .03, .198, .215), (.034, .03, .04)), 'kepala', 'bulu', k=.02, lentur=.03)
    m.tambah(elips((0, .206, .252), (.032, .03, .036)), 'kepala', 'bulu', k=.018, lentur=.025)
    m.tambah(kapsul((0, .184, .222), (0, .182, .255), .02, .015), 'rahang', 'putih', k=.01, lentur=.012)
    # telinga panjang: dua ruas
    for sn, s in SISI.items():
        a, b, c = TE[sn]
        n = np.array([s * .55, .0, .83])
        m.tambah(daun(a, b, .029, .03, .0065, n), 'telinga_' + sn, 'bulu', k=.012, lentur=.02)
        m.tambah(daun(b, c, .03, .014, .0065, n), 'telinga_%s2' % sn, 'bulu', k=.012, lentur=.02)
        nn = n / np.linalg.norm(n)
        for (p, q, r0, r1, nm) in ((a, b + (b - a) * .1, .019, .02, 'telinga_' + sn), (b - (b - a) * .1, c, .02, .008, 'telinga_%s2' % sn)):
            m.cat_detail(Bentuk(lambda P, p=p, q=q, r0=r0, r1=r1, nn=nn: np.maximum(kapsul(p + (q - p) * .04, q - (q - p) * .04, r0, r1).d(P), .003 - (P - p) @ nn),
                                np.minimum(p, q) - .04, np.maximum(p, q) + .04), 'dalam_telinga')
        m.cat_detail(Bentuk(lambda P, b=b, c=c: np.maximum(.22 * 0 + (b[1] + (c[1] - b[1]) * .55) - P[:, 1], np.abs(P[:, 0] - (b[0] + c[0]) / 2) - .06),
                            b - .05, c + .05), 'gelap')                                                           # ujung telinga gelap
    # ekor bulat
    m.tambah(elips((0, .172, -.255), (.042, .042, .042)), 'ekor', 'putih', k=.02, lentur=.03, prioritas=.01)
    # kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, KAKI_TITIK['depan_' + sn], [.034, .025, .018, .016], 'badan', 'bulu', 'putih', (.018, .011, .028), k_lebur=.014)
        kaki_hewan(m, 'belakang', sn, KAKI_TITIK['belakang_' + sn], [.052, .034, .02, .018], 'pinggul', 'bulu', 'putih', (.02, .012, .034), k_lebur=.016)
    m.kurang(kotak((0, -.2, 0), (3, .4, 3), .001), k=.002)
    # kumis (aksesori tipis kaku pada kepala)
    km = Bagian(BAHAN, res=.0005, segitiga=1500); km.perhalus = 0
    for s in (-1, 1):
        for (dy, dz) in ((.008, .008), (0, 0), (-.008, -.006)):
            a = np.array((s * .024, .2 + dy * .3, .275 + dz * .2))
            km.tambah(kapsul(a, a + (s * .085, dy * 2.4, -.02 + dz), .0012, .0005), None, 'kumis', k=.001)
    m.pasang(km, 'kepala')
    # ---- cat
    m.cat(daerah(lambda P: np.maximum.reduce([P[:, 1] - .105, np.abs(P[:, 0]) - .075, np.abs(P[:, 2] + .02) - .15]), (-.15, 0, -.25), (.15, .12, .15)), 'putih')   # perut
    m.cat(daerah(lambda P: np.maximum(np.linalg.norm((P - (0, .12, .14)) * (1, .9, 1.1), axis=1) - .075, .1 - P[:, 2]), (-.1, .04, .05), (.1, .2, .22)), 'putih')    # dada
    m.cat(daerah(lambda P: np.maximum(.232 - P[:, 2], P[:, 1] - (.21 + .5 * (P[:, 2] - .232))), (-.06, .15, .2), (.06, .27, .3)), 'putih')                           # moncong
    for n_, t in KAKI_TITIK.items():
        t = [np.array(q) for q in t]
        m.cat(kapsul(t[1] if n_.startswith('depan') else t[2], t[3] + (0, .006, 0), .05 if n_.startswith('belakang') else .04), 'putih')                          # kaki bawah dan telapak putih
    # hidung, mulut, mata
    m.cat_detail(elips((0, .214, .284), (.0105, .008, .008)), 'hidung')
    m.cat_detail(kapsul((0, .208, .286), (0, .192, .285), .0012), 'mulut')
    m.cat_detail(kapsul((0, .192, .285), (-.012, .184, .278), .0012), 'mulut')
    m.cat_detail(kapsul((0, .192, .285), (.012, .184, .278), .0012), 'mulut')
    for s in (-1, 1):
        e = np.array([s * .05, .228, .205])
        m.cat_detail(elips(e, (.0145, .0185, .0175)), 'mata')
        m.cat_detail(elips(e + (s * .004, .007, .0105), (.0042, .0047, .0045)), 'kilau')
        m.cat_detail(elips(e + (-s * .002, -.007, .014), (.002, .002, .002)), 'kilau')
    m.perhalus = 0; m.sisi_maks = .0035
    return m


# ---- animasi
KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']

def telinga(t, D, a=1.0, k=1, ph=0.0, dasar=0.0):
    o = {}
    for sn, s in SISI.items():
        f = ph + (0 if sn == 'kanan' else .9)
        o['telinga_' + sn] = (dasar + .04 * a * gel(t, D, k, f), 0, s * .05 * a * gel(t, D, k, f + .6))
        o['telinga_%s2' % sn] = (dasar * .8 + .05 * a * gel(t, D, k, f + .5), 0, s * .05 * a * gel(t, D, k, f + 1.2))
    return o

def diam_o(t, D=3.0):
    o = {'badan': (.012 * gel(t, D), 0, 0), 'pinggul': (.008 * gel(t, D, 1, .5), 0, 0),
         'leher': (.02 * gel(t, D, 1, .4), .05 * gel(t, D, 1, 1.0), 0), 'kepala': (.03 * gel(t, D, 2, .3), .1 * gel(t, D, 1, .5), .03 * gel(t, D, 1, 1.0)),
         'rahang': (.035 * (.5 + .5 * gel(t, D, 6, 0)), 0, 0), 'ekor': (.05 * gel(t, D, 2), .08 * gel(t, D), 0)}
    ear = telinga(t, D, 1.0, 2, .4)
    ear['telinga_kanan'] = (ear['telinga_kanan'][0] + .12 * lembut_pos(gel(t, D, 1, 2.0), .3), ear['telinga_kanan'][1], ear['telinga_kanan'][2])   # satu telinga berkedut
    o.update(ear)
    return o

def hop(t, D=.85):
    """Melompat-lompat di tempat (loop): jongkok -> dorongan kaki belakang -> melayang -> kaki depan mendarat lebih dulu."""
    T = [0, .18, .4, .62, .8, 1.0]
    kp = lambda v: kunci(t, [(T[i] * D, v[i]) for i in range(6)], loop=D)
    o = {'badan': (kp([.14, -.1, -.25, -.05, .2, .14]), 0, 0), 'pinggul': (kp([.12, -.2, -.28, -.1, .15, .12]), 0, 0),
         'leher': (kp([.1, -.12, -.2, .0, .14, .1]), 0, 0), 'kepala': (kp([.05, -.1, -.14, -.02, .1, .05]), 0, 0),
         'rahang': (.03, 0, 0), 'ekor': (kp([.05, .15, .35, .2, .0, .05]), 0, 0)}
    for sn, s in SISI.items():
        o['paha_belakang_' + sn] = (kp([-.4, .85, 1.45, .75, -.15, -.4]), 0, 0)
        o['betis_belakang_' + sn] = (kp([.65, -.05, -.3, .25, .6, .65]), 0, 0)
        o['kaki_belakang_' + sn] = (kp([-.2, .45, .85, .45, -.1, -.2]), 0, 0)
        o['paha_depan_' + sn] = (kp([.15, -.4, -.8, -.95, -.2, .15]), 0, 0)
        o['betis_depan_' + sn] = (kp([.0, .3, .6, .55, .1, .0]), 0, 0)
        o['kaki_depan_' + sn] = (kp([.0, .2, .5, .35, -.1, .0]), 0, 0)
    ear = telinga(t, D, 1.0, 1, 0.0, -.0)
    for sn in SISI:
        ea = kp([.0, -.25, -.55, -.35, -.05, .0])
        e2 = kp([.0, -.2, -.45, -.3, -.05, .0])
        ear['telinga_' + sn] = (ear['telinga_' + sn][0] + ea, ear['telinga_' + sn][1], ear['telinga_' + sn][2])
        ear['telinga_%s2' % sn] = (ear['telinga_%s2' % sn][0] + e2, ear['telinga_%s2' % sn][1], ear['telinga_%s2' % sn][2])
    off = gabung(o, ear)
    off['_angkat'] = float(kp([0, 0, .16, .08, 0, 0]))
    return off

def makan(t, D=5.0):
    """Menunduk, hidung dan mulut mengunyah cepat, telinga bergerak lembut, lalu kembali tegak (aksi, mulai dan selesai di pose Diam)."""
    e = amplop(t, D, 1.1, 1.1); ek = amplop(t, D, 1.6, 1.6)
    kun = lembut_pos(gel(t, D / 14, 1, -np.pi / 2) * .5 + .5, .1) * ek
    add = {'badan': (.1 * e, 0, 0), 'pinggul': (.05 * e, 0, 0), 'leher': (.5 * e + .03 * gel(t, D / 7) * ek, 0, 0), 'kepala': (.4 * e, 0, 0),
           'rahang': (.16 * kun, 0, 0), 'ekor': (.1 * e, .12 * gel(t, D / 4) * ek, 0),
           'paha_depan_kanan': (-.08 * e, 0, 0), 'paha_depan_kiri': (-.08 * e, 0, 0)}
    ear = telinga(t, D, .6, 3, 0.0, -.12)
    for k_ in ear: ear[k_] = tuple(v * ek for v in ear[k_])
    return gabung(diam_o(0), add, ear)

def klip():
    return [('Diam', 3.0, lambda t: gabung(diam_o(t)), True), ('Jalan', .85, hop, True), ('Makan', 5.0, makan, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kelinci.glb'), m, klip(), res=.0018, segitiga=7200,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Kelinci', 'versi': '2.0', 'kategori': 'hewan'}))
