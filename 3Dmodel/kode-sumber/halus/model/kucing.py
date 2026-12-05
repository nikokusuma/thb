"""Kucing v2.0 (halus): kucing oren (belang cokelat jingga di punggung, ekor dan dahi), dada, moncong,
telapak dan ujung ekor putih, hidung merah muda, mata hijau berpupil celah, telinga runcing pipih dengan
bagian dalam merah muda, kumis tipis. Badan, kepala, kaki dan ekor satu permukaan mulus; pola dicat.
Tulang lama tetap: akar, pinggul, badan, leher, kepala, rahang, telinga_kanan/kiri, ekor_1..3,
paha_*, betis_*, kaki_*. Klip: Diam, Jalan, Lari, Duduk, Mengeong.  python3 kucing.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'bulu': mat('#e9954a', .8), 'putih': mat('#f6f1ea', .8), 'belang': mat('#a5521c', .8),
         'hidung': mat('#e98995', .5), 'dalam_telinga': mat('#f2b0b0', .7), 'mata': mat('#8ac34a', .25),
         'pupil': mat('#0a0a0a', .25), 'kilau': mat('#ffffff', .3), 'mulut': mat('#b0485a', .6),
         'kumis': mat('#f4f4f0', .5)}

KAKI_TITIK = {}
for _sn, _s in SISI.items():
    KAKI_TITIK['depan_' + _sn] = [(_s * .048, .232, .145), (_s * .048, .132, .118), (_s * .048, .036, .134), (_s * .048, 0, .148)]
    KAKI_TITIK['belakang_' + _sn] = [(_s * .048, .228, -.16), (_s * .048, .138, -.122), (_s * .048, .07, -.19), (_s * .048, 0, -.176)]
EKOR = [(0, .268, -.25), (0, .29, -.36), (0, .34, -.435), (0, .415, -.462), (0, .468, -.45)]
Y_MULUT = .3265

class ModelDetail(Model):
    """Model dengan pemecahan segitiga LOKAL: hanya di sekitar cat detail kecil (mata, pupil, hidung)
    segitiga dipecah sampai sisi_maks, supaya tepinya bulat mulus tanpa membengkakkan ukuran file."""
    def cat_detail(s, bentuk, bahan, sisi=None):
        s.cat(bentuk, bahan); s.cat_list[-1]['detail'] = sisi or True
    def mesh(s, res=0.008, segitiga=20000, chunk=400000):
        smax = s.sisi_maks; s.sisi_maks = None
        semua = s.cat_list; s.perhalus_asli = s.perhalus
        # 1) mesh dasar tanpa perhalus/potong warna
        s.cat_list = []; per = s.perhalus; s.perhalus = 0
        V, F, N, _ = Model.mesh(s, res, segitiga, chunk)
        s.cat_list = semua; s.perhalus = per; s.sisi_maks = smax
        det = [c for c in semua if c.get('detail')]
        for _ in range(6):                                  # pecah hanya segitiga yang dilalui batas cat detail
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

def telinga_pipih(alas, ujung, r0, r1, tebal, n):
    """Telinga runcing pipih: kerucut bulat yang dipipihkan sepanjang normal n."""
    k = kapsul(alas, ujung, r0, r1); a = np.asarray(alas, float); n = np.asarray(n, float); n = n / np.linalg.norm(n)
    return Bentuk(lambda P: np.maximum(k.d(P), np.abs((P - a) @ n) - tebal), k.lo, k.hi)

def buat():
    m = ModelDetail('Kucing', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .25, -.16))
    m.tulang('badan', 'pinggul', (0, .255, 0))
    m.tulang('leher', 'badan', (0, .285, .17))
    m.tulang('kepala', 'leher', (0, .345, .2))
    m.tulang('rahang', 'kepala', (0, Y_MULUT, .236))
    for sn, s in SISI.items():
        m.tulang('telinga_' + sn, 'kepala', (s * .033, .392, .214))
    m.tulang('ekor_1', 'pinggul', EKOR[0]); m.tulang('ekor_2', 'ekor_1', EKOR[1]); m.tulang('ekor_3', 'ekor_2', EKOR[3])
    # badan ramping: dada, perut, pinggul
    m.tambah(elips((0, .255, .085), (.062, .068, .1)), 'badan', 'bulu', k=.035, lentur=.07)
    m.tambah(elips((0, .252, -.035), (.056, .058, .12)), 'badan', 'bulu', k=.04, lentur=.08)
    m.tambah(elips((0, .257, -.16), (.06, .064, .085)), 'pinggul', 'bulu', k=.035, lentur=.065)
    m.tambah(kapsul((0, .27, .14), (0, .325, .198), .042, .036), 'leher', 'bulu', k=.025, lentur=.045)
    # kepala bulat, pipi, moncong kecil, rahang bawah dipisah celah mulut
    m.tambah(elips((0, .357, .212), (.056, .05, .048)), 'kepala', 'bulu', k=.018, lentur=.03)
    for s in (-1, 1):
        m.tambah(elips((s * .026, .343, .236), (.03, .022, .024)), 'kepala', 'bulu', k=.016, lentur=.02)
    m.tambah(elips((0, .338, .256), (.022, .0125, .016)), 'kepala', 'putih', k=.012, lentur=.015)
    m.tambah(kapsul((0, .317, .238), (0, .319, .262), .0125, .0095), 'rahang', 'putih', k=.007, lentur=.006)
    m.kurang(kotak((0, Y_MULUT, .275), (.09, .0045, .044), .002), k=.002)
    # telinga runcing pipih (bertulang sendiri)
    for sn, s in SISI.items():
        a = np.array((s * .032, .388, .212)); u = np.array((s * .016, .05, .0))
        n = np.array((0, -.25, 1.0))
        m.tambah(telinga_pipih(a, a + u, .019, .006, .006, n), 'telinga_' + sn, 'bulu', k=.008, lentur=.012)
        m.cat_detail(Bentuk(lambda P, a=a, u=u, n=n: np.maximum(kapsul(a + u * .1, a + u * .8, .012, .002).d(P),
                                                          .0035 - (P - a) @ (n / np.linalg.norm(n))), a - .05, a + .08), 'dalam_telinga')
    # ekor panjang melengkung ke atas
    jr = [.018, .016, .014, .012, .011]
    tul = ['ekor_1', 'ekor_2', 'ekor_2', 'ekor_3']
    for i in range(4):
        m.tambah(kapsul(EKOR[i], EKOR[i + 1], jr[i], jr[i + 1]), tul[i], 'bulu', k=.025 if i == 0 else .01, lentur=.035)
    # kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, KAKI_TITIK['depan_' + sn], [.03, .021, .016, .015], 'badan', 'bulu', 'putih', (.017, .012, .022), k_lebur=.014)
        kaki_hewan(m, 'belakang', sn, KAKI_TITIK['belakang_' + sn], [.04, .024, .016, .015], 'pinggul', 'bulu', 'putih', (.017, .012, .022), k_lebur=.014)
    m.kurang(kotak((0, -.2, 0), (3, .4, 3), .001), k=.002)
    # kumis (aksesori tipis kaku pada kepala)
    km = Bagian(BAHAN, res=.0004, segitiga=1600); km.perhalus = 0
    for s in (-1, 1):
        for j, (dy, dz) in enumerate(((.006, .004), (0, 0), (-.006, -.002))):
            a = np.array((s * .018, .336 + dy * .4, .262 + dz * .3))
            km.tambah(kapsul(a, a + (s * .062, dy * 2.2 + .004, -.012 + dz), .0011, .0005), None, 'kumis', k=.001)
    m.pasang(km, 'kepala')
    # ---- cat
    # belang punggung, sisi, dahi, ekor
    def belang_badan(P):
        u = P[:, 2] + .25 * (np.sqrt(P[:, 0] ** 2 + .0004) - .02)          # pita sedikit melengkung ke belakang di sisi
        ph = (u / .05) % 1.0
        v = -(np.abs(ph - .5) * .05 - (.025 - .0085))                       # pita selebar 17 mm
        tepi = .262 - P[:, 1] + .01 * np.cos(P[:, 2] * 63)                   # ujung pita di sisi badan (lengkung)
        return np.maximum.reduce([v, tepi, P[:, 2] - .11, -.24 - P[:, 2]])
    m.cat(daerah(belang_badan, (-.1, .2, -.25), (.1, .35, .12)), 'belang')
    for t, i0 in ((.55, 1), (.15, 1), (.6, 2), (.1, 2), (.55, 3)):      # cincin belang pada ekor
        q0, q1 = np.array(EKOR[i0]), np.array(EKOR[i0 + 1]); p = q0 + (q1 - q0) * t; dr = (q1 - q0) / np.linalg.norm(q1 - q0)
        m.cat(Bentuk(lambda P, p=p, dr=dr: np.maximum(np.abs((P - p) @ dr) - .0045, np.linalg.norm(P - p, axis=1) - .03), p - .03, p + .03), 'belang')
    for dx, dz in ((0, 0), (-.012, -.004), (.012, -.004)):
        m.cat_detail(kapsul((dx, .41, .212 + dz), (dx * 1.25, .392, .247 + dz), .0042), 'belang')
    # ujung ekor putih
    m.cat(elips(EKOR[4], (.03, .035, .03)), 'putih')
    # dada & perut putih
    m.cat(daerah(lambda P: np.maximum(np.linalg.norm((P - (0, .22, .15)) * (1, .9, 1.3), axis=1) - .06, .09 - P[:, 2])), 'putih')
    m.cat(daerah(lambda P: np.maximum.reduce([P[:, 1] - .2 + .004 * np.cos(P[:, 2] * 60), np.abs(P[:, 2] + .03) - .11, np.abs(P[:, 0]) - .045])), 'putih')
    # moncong & dagu putih
    m.cat(daerah(lambda P: np.maximum(.238 - P[:, 2], P[:, 1] - (.341 + .25 * (P[:, 2] - .238))), (-.06, .29, .22), (.06, .37, .3)), 'putih')
    # telapak putih
    for n, t in KAKI_TITIK.items():
        m.cat(elips(np.array(t[3]) + (0, .005, .006), (.025, .02, .03)), 'putih')
    # hidung, mulut
    m.cat_detail(elips((0, .3475, .2715), (.008, .0055, .008)), 'hidung')
    m.cat_detail(kapsul((0, .342, .272), (0, .335, .271), .0014), 'mulut')
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - Y_MULUT) - .0021, .248 - P[:, 2])), 'mulut')
    # mata hijau, pupil celah, kilau
    for s in (-1, 1):
        e = np.array([s * .025, .364, .255])
        m.cat_detail(elips(e, (.0115, .0105, .012)), 'mata')
        m.cat_detail(elips(e + (0, 0, .006), (.003, .0095, .008)), 'pupil')
        m.cat_detail(elips(e + (s * .003, .004, .01), (.0022, .0022, .003)), 'kilau')
    m.perhalus = 0; m.sisi_maks = .0022
    return m

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']

def jumlah(*ds):
    o = {}
    for d in ds:
        for k, v in d.items():
            v = list(v) + [0] * (6 - len(v)); o[k] = tuple(a + b for a, b in zip(o.get(k, (0,) * 6), v))
    return o

def ekor(t, D, a=1.0, k=1):
    return {'ekor_1': (.04 * gel(t, D, k, .4), .15 * a * gel(t, D, k), 0), 'ekor_2': (.05 * gel(t, D, k, -.2), .2 * a * gel(t, D, k, -.7), 0),
            'ekor_3': (.06 * gel(t, D, k, -.8), 0, -.25 * a * gel(t, D, k, -1.4))}

def telinga(t, D, a, ph=0.0, k=1):
    return {'telinga_kanan': (a * gel(t, D, k, ph), 0, -.6 * a * gel(t, D, k, ph + .5)),
            'telinga_kiri': (a * gel(t, D, k, ph + .3), 0, .6 * a * gel(t, D, k, ph + .8))}

def diam(t, D=3.0):
    o = {'badan': (.012 * gel(t, D), 0, 0), 'leher': (.02 * gel(t, D, 1, .5), .06 * gel(t, D, 1, 1), 0),
         'kepala': (.03 * gel(t, D, 2, .3), .14 * gel(t, D, 1, .5), .04 * gel(t, D, 1, 1))}
    return jumlah(o, ekor(t, D, .8), telinga(t, D, .06, 1.0, 2))

def derap(t, D, A, fase, angkat=1.0, tekuk=1.0):
    o = {}
    for nm, ph0 in fase.items():
        ph = 2 * np.pi * (t / D + ph0)
        sw = lembut_pos(np.cos(ph + .3), .25)
        o['paha_' + nm] = (-A * np.sin(ph), 0, 0)
        if nm.startswith('depan'):
            o['betis_' + nm] = (-.3 * sw * tekuk, 0, 0); o['kaki_' + nm] = (1.0 * sw * angkat, 0, 0)
        else:
            o['betis_' + nm] = (.5 * sw * tekuk, 0, 0); o['kaki_' + nm] = (-.6 * sw * angkat, 0, 0)
    return o

def jalan(t, D=1.0):
    o = derap(t, D, .34, {'belakang_kiri': 0, 'depan_kiri': .25, 'belakang_kanan': .5, 'depan_kanan': .75}, .9, .8)
    ext = {'badan': (.01 * gel(t, D, 2), .03 * gel(t, D), .02 * gel(t, D)), 'pinggul': (0, -.03 * gel(t, D), .02 * gel(t, D, 1, .5)),
           'kepala': (.04 * gel(t, D, 2, 1), -.04 * gel(t, D), 0), 'leher': (.03 * gel(t, D, 2, .6), 0, 0)}
    return gabung(o, ext, ekor(t, D, .6), telinga(t, D, .05, 1.5, 2))

def lari(t, D=.45):
    o = derap(t, D, .85, {'belakang_kiri': 0, 'belakang_kanan': .08, 'depan_kiri': .45, 'depan_kanan': .53}, 1.0, 1.2)
    ext = {'pinggul': (.12 * gel(t, D, 1, .2), 0, 0), 'badan': (.1 * gel(t, D, 1, 1.4), 0, 0),
           'leher': (.06 * gel(t, D, 1, 2.2), 0, 0), 'kepala': (-.1 * gel(t, D, 1, 2.6), 0, 0),
           'ekor_1': (.55 + .1 * gel(t, D, 1, .8), 0, 0), 'ekor_2': (.15 * gel(t, D, 1, .2), 0, 0), 'ekor_3': (.2 * gel(t, D, 1, -.4), 0, 0)}
    tl = telinga(t, D, .08, 2.4)
    for k in tl: tl[k] = (tl[k][0] - .25, tl[k][1], tl[k][2])
    return gabung(o, ext, tl)

def duduk(t, D=3.0):
    """Duduk tegak: pinggul turun, kaki belakang terlipat, ekor melingkar di samping; bernapas (loop)."""
    o = {'pinggul': (-.45, 0, 0), 'badan': (-.1 + .012 * gel(t, D), 0, 0),
         'leher': (.32 + .02 * gel(t, D, 1, .5), .06 * gel(t, D, 1, 1), 0), 'kepala': (.45 + .03 * gel(t, D, 2, .3), .16 * gel(t, D, 1, .5), .04 * gel(t, D, 1, 1)),
         'ekor_1': (1.25, .5, 0), 'ekor_2': (.35, .6 + .1 * gel(t, D), 0), 'ekor_3': (-.1, .5 + .15 * gel(t, D, 1, -.7), .1 * gel(t, D, 1, -1.2))}
    for sn in ('kanan', 'kiri'):
        o['paha_depan_' + sn] = (.55, 0, 0); o['betis_depan_' + sn] = (0, 0, 0); o['kaki_depan_' + sn] = (0, 0, 0)
        o['paha_belakang_' + sn] = (-.7, 0, 0); o['betis_belakang_' + sn] = (1.2, 0, 0); o['kaki_belakang_' + sn] = (-1.2, 0, 0)
    return gabung(o, telinga(t, D, .05, .9, 2))

def mengeong(t, D=1.6):
    """Kepala menengadah, mulut membuka perlahan (meong), telinga sedikit ke belakang, lalu kembali ke pose Diam."""
    e = amplop(t, D, .35, .45)
    mg = kunci(t, [(0, 0), (.35, 0), (.55, .7), (.85, 1), (1.1, .2), (1.25, 0), (D, 0)])
    add = {'leher': (-.15 * e, 0, 0), 'kepala': (-.28 * e + .06 * mg, 0, 0), 'rahang': (.5 * mg, 0, 0),
           'telinga_kanan': (-.2 * e, 0, .15 * e), 'telinga_kiri': (-.2 * e, 0, -.15 * e), 'badan': (-.02 * e, 0, 0)}
    return gabung(diam(0), add)

def klip():
    return [('Diam', 3.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.0, jalan, True), ('Lari', .45, lari, True),
            ('Duduk', 3.0, duduk, True), ('Mengeong', 1.6, mengeong, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kucing.glb'), m, klip(), res=.0016, segitiga=8000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Kucing', 'versi': '2.0', 'kategori': 'hewan'}))
