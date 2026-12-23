"""Kanguru v2.0 (halus): kanguru merah berdiri tegak bertumpu pada ekor tebal, bulu cokelat kemerahan, dada dan perut krem,
garis pipi putih, telinga tinggi runcing, moncong gelap, lengan depan pendek dengan cakar, kaki belakang besar dengan telapak panjang.
Badan, kepala, kaki, dan ekor satu permukaan mulus; pola dicat.
Tulang: akar, pinggul, badan, leher, kepala, rahang, telinga_kanan/kiri, ekor1-3, paha_/betis_/kaki_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (bernapas, telinga berkedut), Jalan (melompat), Makan (merumput).
python3 kanguru.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'bulu': mat('#b9693b', .85), 'punggung': mat('#a35a31', .85), 'krem': mat('#ecd6b4', .85), 'putih': mat('#f6efe2', .85),
         'gelap': mat('#4a3022', .8), 'telinga_dalam': mat('#f2c9b4', .75), 'hidung': mat('#2a1c18', .45), 'mata': mat('#1d1512', .2),
         'kilau': mat('#ffffff', .25), 'mulut': mat('#6b3a30', .6), 'kuku': mat('#2e2018', .5)}


class ModelDetail(Model):
    """Pemecahan segitiga LOKAL hanya di sekitar cat detail kecil (mata, hidung, telinga) supaya tepinya bulat tanpa membengkakkan file."""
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
    k = kapsul(alas, ujung, r0, r1); a = np.asarray(alas, float); n = np.asarray(n, float); n = n / np.linalg.norm(n)
    return Bentuk(lambda P: np.maximum(k.d(P), np.abs((P - a) @ n) - tebal), k.lo, k.hi)


KAKI_TITIK = {}
for _sn, _s in SISI.items():
    KAKI_TITIK['depan_' + _sn] = [(_s * .15, 1.0, .1), (_s * .17, .85, .22), (_s * .13, .77, .35), (_s * .13, .73, .41)]
    KAKI_TITIK['belakang_' + _sn] = [(_s * .15, .66, -.2), (_s * .2, .45, .02), (_s * .16, .13, -.3), (_s * .16, .035, .12)]


def buat():
    m = ModelDetail('Kanguru', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .62, -.22))
    m.tulang('badan', 'pinggul', (0, .8, -.08))
    m.tulang('leher', 'badan', (0, 1.08, .12))
    m.tulang('kepala', 'leher', (0, 1.28, .2))
    m.tulang('rahang', 'kepala', (0, 1.31, .33))
    m.tulang('ekor1', 'pinggul', (0, .55, -.34)); m.tulang('ekor2', 'ekor1', (0, .38, -.72)); m.tulang('ekor3', 'ekor2', (0, .2, -1.1))
    TE = {}
    for sn, s in SISI.items():
        a = np.array([s * .05, 1.42, .22]); b = np.array([s * .075, 1.56, .2]); c = np.array([s * .09, 1.68, .18])
        m.tulang('telinga_' + sn, 'kepala', tuple(a)); TE[sn] = (a, b, c)
    # ---- badan: panggul besar, perut, dada, bahu (condong ke depan-atas)
    m.tambah(elips((0, .66, -.2), (.2, .24, .26), sumbu((0, .6, .8))), 'pinggul', 'bulu', k=.08, lentur=.14)
    d = np.array([0, .8, .55]); d /= np.linalg.norm(d); R = sumbu(d)
    m.tambah(elips((0, .84, -.05), (.18, .3, .17), R), 'badan', 'bulu', k=.1, lentur=.14)
    m.tambah(elips((0, 1.0, .06), (.15, .2, .15), R), 'badan', 'bulu', k=.08, lentur=.12)
    m.tambah(kapsul((0, 1.04, .09), (0, 1.3, .21), .085, .062), 'leher', 'bulu', k=.06, lentur=.1)
    # ---- kepala: tengkorak, pipi, moncong panjang, hidung
    m.tambah(elips((0, 1.37, .26), (.07, .075, .085)), 'kepala', 'bulu', k=.04, lentur=.06)
    m.tambah(kapsul((0, 1.36, .3), (0, 1.325, .52), .052, .026), 'kepala', 'bulu', k=.05, lentur=.06)
    m.tambah(kapsul((0, 1.325, .34), (0, 1.3, .49), .032, .019), 'rahang', 'krem', k=.02, lentur=.03)
    # telinga tinggi runcing
    for sn, s in SISI.items():
        a, b, c = TE[sn]
        n = np.array([s * .6, 0, .8])
        m.tambah(daun(a, b, .036, .034, .011, n), 'telinga_' + sn, 'bulu', k=.02, lentur=.04)
        m.tambah(daun(b, c, .034, .011, .011, n), 'telinga_' + sn, 'bulu', k=.02, lentur=.04)
        nn = n / np.linalg.norm(n)
        m.cat_detail(Bentuk(lambda P, a=a, c=c, nn=nn: np.maximum(kapsul(a + (c - a) * .06, c - (c - a) * .12, .024, .008).d(P), .004 - (P - a) @ nn),
                            np.minimum(a, c) - .05, np.maximum(a, c) + .05), 'telinga_dalam', .008)
        dn = daun(b, c, .034, .011, .011, n)
        m.cat_detail(Bentuk(lambda P, dn=dn, c=c: np.maximum(dn.d(P) - .004, (c[1] - .055) - P[:, 1]), dn.lo, dn.hi), 'gelap', .006)
    # ---- ekor tebal bertumpu di tanah
    m.tambah(kapsul((0, .55, -.34), (0, .38, -.72), .1, .07), 'ekor1', 'bulu', k=.012, lentur=.22)
    m.tambah(kapsul((0, .38, -.72), (0, .2, -1.1), .07, .045), 'ekor2', 'bulu', k=.01, lentur=.2)
    m.tambah(kapsul((0, .2, -1.1), (0, .13, -1.36), .045, .022), 'ekor3', 'bulu', k=.01, lentur=.16)
    # ---- kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, KAKI_TITIK['depan_' + sn], [.05, .036, .028, .024], 'badan', 'bulu', 'kuku', (.03, .02, .05), k_lebur=.03)
        kaki_hewan(m, 'belakang', sn, KAKI_TITIK['belakang_' + sn], [.115, .07, .05, .045], 'pinggul', 'bulu', 'kuku', (.05, .028, .075), k_lebur=.06)
        t = KAKI_TITIK['belakang_' + sn]
        m.tambah(elips((t[2][0], .07, t[2][2] - .03), (.045, .065, .06)), 'kaki_belakang_' + sn, 'bulu', k=.03, lentur=.04)   # tumit
    m.kurang(kotak((0, -.2, 0), (4, .4, 4), .001), k=.01)
    # ---- cat
    m.cat(daerah(lambda P: np.maximum(np.linalg.norm((P - (0, .86, .08)) / (.115, .4, .13), axis=1) - 1, (-.05 + .69 * (P[:, 1] - .84) + .045) - P[:, 2]), (-.2, .4, -.1), (.2, 1.3, .3)), 'krem')   # dada dan perut (hanya sisi depan)
    m.cat(daerah(lambda P: np.linalg.norm((P - (0, .62, .0)) / (.12, .2, .12), axis=1) - 1, (-.2, .4, -.1), (.2, .9, .3)), 'krem')              # kantong perut
    m.cat(daerah(lambda P: np.linalg.norm((P - (0, 1.2, .245)) / (.05, .16, .055), axis=1) - 1, (-.2, 1, 0), (.2, 1.5, .4)), 'krem')               # leher depan
    m.cat(daerah(lambda P: np.linalg.norm((P - (0, 1.32, .44)) / (.05, .03, .09), axis=1) - 1 + 0 * P[:, 0], (-.1, 1.2, .3), (.1, 1.45, .6)), 'krem')   # moncong terang
    for sn, s in SISI.items():
        t = [np.array(q) for q in KAKI_TITIK['belakang_' + sn]]
        up = t[2] + (t[1] - t[2]) / np.linalg.norm(t[1] - t[2]) * .13
        sh = [kapsul(up, t[2], .068, .072), kapsul(t[2], t[3] + (0, 0, .08), .078, .068), elips((t[2][0], .075, t[2][2] - .03), (.072, .088, .082))]
        m.cat(Bentuk(lambda P, sh=sh: np.min([b.d(P) for b in sh], 0), np.min([b.lo for b in sh], 0), np.max([b.hi for b in sh], 0)), 'gelap')   # kaki bawah gelap
        a_ = [np.array(q) for q in KAKI_TITIK['depan_' + sn]]
        m.cat(kapsul(a_[2] + (0, .01, .0), a_[3] + (0, -.01, .05), .04, .036), 'gelap')         # lengan bawah dan cakar gelap
        m.cat_detail(kapsul((s * .03, 1.335, .44), (s * .066, 1.362, .27), .011), 'putih', .01)             # garis pipi putih
    m.cat(elips((0, .14, -1.36), (.07, .07, .14)), 'gelap')                                                                   # ujung ekor gelap
    # hidung, mulut, mata
    m.cat_detail(elips((0, 1.325, .538), (.022, .018, .02)), 'hidung', .007)
    m.cat_detail(kapsul((0, 1.306, .52), (0, 1.3, .44), .0025), 'mulut', .006)
    for s in (-1, 1):
        e = np.array([s * .056, 1.395, .31])
        m.cat_detail(elips(e, (.0155, .021, .02)), 'mata', .007)
        m.cat_detail(elips(e + (s * .004, .008, .012), (.0048, .0055, .005)), 'kilau', .004)
    m.perhalus = 0; m.sisi_maks = .01
    return m


KAKI = ['kaki_belakang_kanan', 'kaki_belakang_kiri']
EKOR = ['ekor1', 'ekor2', 'ekor3']

def diam_o(t, D=4.0):
    o = {'badan': (.012 * gel(t, D), 0, 0), 'pinggul': (.01 * gel(t, D, 1, .5), 0, 0),
         'leher': (.03 * gel(t, D, 1, .4), .08 * gel(t, D, 1, 1.0), 0), 'kepala': (.03 * gel(t, D, 2, .3), .12 * gel(t, D, 1, .5), .03 * gel(t, D, 1, 1.0)),
         'rahang': (.03 * (.5 + .5 * gel(t, D, 4, 0)), 0, 0),
         'ekor1': (.03 * gel(t, D, 1, .8), .06 * gel(t, D), 0), 'ekor2': (.04 * gel(t, D, 1, 1.4), .09 * gel(t, D, 1, .5), 0), 'ekor3': (.05 * gel(t, D, 1, 2.0), .1 * gel(t, D, 1, 1.0), 0)}
    for sn, s in SISI.items():
        f = 0 if sn == 'kanan' else .9
        o['telinga_' + sn] = (.05 * gel(t, D, 2, f), 0, s * .1 * gel(t, D, 1, f + .6))
        o['paha_depan_' + sn] = (.05 * gel(t, D, 1, .3 + f), 0, 0)
        o['betis_depan_' + sn] = (.06 * gel(t, D, 1, .8 + f), 0, 0)
    o['telinga_kanan'] = (o['telinga_kanan'][0] + .3 * lembut_pos(gel(t, D, 1, 2.0), .3), o['telinga_kanan'][1], o['telinga_kanan'][2] + .18 * lembut_pos(gel(t, D, 1, 2.0), .3))
    return o

def hop(t, D=.95):
    T = [0, .2, .42, .62, .82, 1.0]
    kp = lambda v: kunci(t, [(T[i] * D, v[i]) for i in range(6)], loop=D)
    o = {'badan': (kp([.32, .1, .3, .38, .4, .32]), 0, 0), 'pinggul': (kp([.18, .0, .12, .2, .22, .18]), 0, 0),
         'leher': (kp([.0, -.1, -.15, -.1, -.05, .0]), 0, 0), 'kepala': (kp([-.1, -.1, -.14, -.1, -.1, -.1]), 0, 0), 'rahang': (.04, 0, 0),
         'ekor1': (kp([.1, .3, .35, .2, .05, .1]), 0, 0), 'ekor2': (kp([.08, .2, .25, .15, .05, .08]), 0, 0), 'ekor3': (kp([.06, .15, .2, .12, .06, .06]), 0, 0)}
    for sn, s in SISI.items():
        o['paha_belakang_' + sn] = (kp([-.4, .3, -.1, -.4, -.5, -.4]), 0, 0)
        o['betis_belakang_' + sn] = (kp([.6, -.1, .5, .6, .65, .6]), 0, 0)
        o['kaki_belakang_' + sn] = (kp([-.2, .55, -.2, -.05, -.1, -.2]), 0, 0)
        o['paha_depan_' + sn] = (kp([-.1, -.15, -.2, -.15, -.1, -.1]), 0, 0)
        o['betis_depan_' + sn] = (kp([-.4, -.55, -.65, -.55, -.5, -.4]), 0, 0)
        o['telinga_' + sn] = (kp([-.0, -.35, -.5, -.3, -.05, .0]), 0, 0)
    off = gabung(o)
    off['_angkat'] = float(kp([0, 0, .32, .16, 0, 0]))
    return off

def makan(t, D=6.0):
    e = amplop(t, D, 1.4, 1.4)
    kun = lembut_pos(gel(t, D / 12, 1, -np.pi / 2) * .5 + .5, .1) * amplop(t, D, 2.0, 2.0)
    add = {'pinggul': (.2 * e, 0, 0), 'badan': (.7 * e, 0, 0), 'leher': (.35 * e + .03 * gel(t, D / 6) * e, 0, 0), 'kepala': (.45 * e, 0, 0),
           'rahang': (.18 * kun, 0, 0), 'ekor1': (.15 * e, .1 * gel(t, D / 3) * e, 0), 'ekor2': (.1 * e, 0, 0),
           'paha_belakang_kanan': (-.12 * e, 0, 0), 'paha_belakang_kiri': (-.12 * e, 0, 0),
           'paha_depan_kanan': (-1.0 * e, 0, 0), 'paha_depan_kiri': (-1.0 * e, 0, 0),
           'betis_depan_kanan': (.1 * e, 0, 0), 'betis_depan_kiri': (.1 * e, 0, 0)}
    for sn, s in SISI.items():
        add['telinga_' + sn] = (-.75 * e + .05 * gel(t, D / 2, 1, s) * e, 0, s * .06 * gel(t, D / 3, 1, 1.0 + s) * e)
    return gabung(diam_o(t * 4.0 / D, 4.0), add)

def klip():
    return [('Diam', 4.0, lambda t: gabung(diam_o(t)), True), ('Jalan', .95, hop, True), ('Makan', 6.0, makan, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kanguru.glb'), m, klip(), res=.0058, segitiga=22000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Kanguru', 'versi': '2.0', 'kategori': 'hewan'}))
