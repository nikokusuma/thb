"""Zebra v2.0 (halus): badan kuda putih dengan belang hitam yang DICAT (badan tegak, kaki melingkar,
leher & wajah mengikuti arah leher), surai tegak belang, moncong hitam, kuku hitam, ekor berjumbai.
Tulang lama tetap (akar, pinggul, badan, leher, kepala, rahang, ekor, telinga_*, paha_*, betis_*)
+ leher2, ekor2, kaki_* (ruas bawah kaki). Klip: Diam, Jalan, Lari, Makan.
python3 zebra.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'putih': mat('#f2f0ea', .7), 'hitam': mat('#1a1a1a', .65), 'kuku': mat('#222222', .5),
         'hidung': mat('#2e2e2e', .6), 'mata': mat('#070707', .25), 'kilau': mat('#ffffff', .3),
         'dalam': mat('#d9a8a0', .7)}

class ModelBelang(Model):
    """Model dengan banyak garis cat. Pemotongan batas warna dibuat sekali per batas: titik potong
    hasil batas sebelumnya dianggap 'ikut' warna tetangganya, jadi tidak ada potongan ganda
    (serpih tipis) dan jumlah segitiga tetap hemat."""
    def _potong_warna(s, V, F, N):
        potong = np.zeros(len(V), bool)
        for m in np.unique(s.label(V)):
            inside = s.label(V) == m
            Im = inside[F].copy(); Cm = potong[F]
            asli = ~Cm
            n_asli = asli.sum(1)
            ada_in = (Im & asli).any(1); ada_out = (~Im & asli).any(1)
            # titik potong lama mengikuti titik asli bila titik asli sepakat
            sepakat = (n_asli > 0) & (ada_in ^ ada_out)
            Im = np.where(Cm & sepakat[:, None], ada_in[:, None], Im)
            cnt = Im.sum(1)
            mix = np.where((cnt == 1) | (cnt == 2))[0]
            if len(mix) == 0: continue
            keep = np.ones(len(F), bool); keep[mix] = False
            Fm = F[mix]; Imx = Im[mix]
            lone = np.where(Imx.sum(1) == 1, np.argmax(Imx, 1), np.argmin(Imx, 1))
            r = np.stack([lone, (lone + 1) % 3, (lone + 2) % 3], 1)
            Fr = np.take_along_axis(Fm, r, 1)
            ea = np.sort(Fr[:, [0, 1]], 1); eb = np.sort(Fr[:, [0, 2]], 1)
            E = np.unique(np.vstack([ea, eb]), axis=0)
            pa, pb = V[E[:, 0]], V[E[:, 1]]; ia = s.label(pa) == m
            lo_, hi_ = np.zeros(len(E)), np.ones(len(E))
            for _ in range(8):
                mid = (lo_ + hi_) / 2
                P = pa + (pb - pa) * mid[:, None]
                same = (s.label(P) == m) == ia
                lo_ = np.where(same, mid, lo_); hi_ = np.where(same, hi_, mid)
            tt = (lo_ + hi_) / 2
            NP = pa + (pb - pa) * tt[:, None]
            NN = N[E[:, 0]] * (1 - tt[:, None]) + N[E[:, 1]] * tt[:, None]
            NN /= np.linalg.norm(NN, axis=1, keepdims=True)
            base = len(V); V = np.vstack([V, NP]); N = np.vstack([N, NN]); potong = np.concatenate([potong, np.ones(len(E), bool)])
            key = {(int(a_), int(b_)): base + i for i, (a_, b_) in enumerate(E)}
            pab = np.array([key[(int(a_), int(b_))] for a_, b_ in ea]); pac = np.array([key[(int(a_), int(b_))] for a_, b_ in eb])
            a_, b_, c_ = Fr[:, 0], Fr[:, 1], Fr[:, 2]
            new = np.vstack([np.stack([a_, pab, pac], 1), np.stack([pab, b_, c_], 1), np.stack([pab, c_, pac], 1)])
            F = np.vstack([F[keep], new])
        s._potong = potong
        return V, F, N

KAKI_TITIK = {}
for _sn, _s in SISI.items():
    KAKI_TITIK['depan_' + _sn] = [(_s * .15, .92, .42), (_s * .15, .52, .44), (_s * .15, .2, .42), (_s * .15, 0, .44)]
    KAKI_TITIK['belakang_' + _sn] = [(_s * .16, .95, -.42), (_s * .16, .6, -.36), (_s * .16, .34, -.52), (_s * .16, 0, -.48)]

LEHER = [(0, 1.1, .5), (0, 1.36, .7), (0, 1.62, .9)]   # leher, leher2, kepala (tengkuk)

def buat():
    m = ModelBelang('Zebra', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .98, -.3))
    m.tulang('badan', 'pinggul', (0, 1.0, .3))
    m.tulang('leher', 'badan', LEHER[0]); m.tulang('leher2', 'leher', LEHER[1]); m.tulang('kepala', 'leher2', LEHER[2])
    m.tulang('rahang', 'kepala', (0, 1.47, 1.0))
    m.tulang('telinga_kanan', 'kepala', (-.05, 1.67, .86)); m.tulang('telinga_kiri', 'kepala', (.05, 1.67, .86))
    m.tulang('ekor', 'pinggul', (0, 1.08, -.7)); m.tulang('ekor2', 'ekor', (0, .8, -.8))
    # badan: dada, perut, pinggul dilebur jadi satu
    m.tambah(elips((0, 1.0, .33), (.25, .3, .4)), 'badan', 'putih', k=.12, lentur=.2)
    m.tambah(elips((0, .97, 0), (.25, .28, .42)), 'badan', 'putih', k=.15, lentur=.25)
    m.tambah(elips((0, 1.0, -.34), (.27, .3, .38)), 'pinggul', 'putih', k=.12, lentur=.2)
    m.tambah(elips((0, 1.1, .45), (.17, .2, .2)), 'badan', 'putih', k=.1, lentur=.12)          # gumba
    # leher berantai (melebar ke bawah)
    jr = [.16, .115, .085]
    for i, nm in enumerate(['leher', 'leher2']):
        m.tambah(kapsul(LEHER[i], LEHER[i + 1], jr[i], jr[i + 1]), nm, 'putih', k=.07, lentur=.13)
    # kepala: tengkorak -> moncong meruncing
    hd = np.array([0, -.62, .78]); hd /= np.linalg.norm(hd)
    m.tambah(elips((0, 1.6, .93), (.085, .1, .1)), 'kepala', 'putih', k=.05, lentur=.07)
    m.tambah(kapsul((0, 1.6, .94), (0, 1.41, 1.17), .085, .068), 'kepala', 'putih', k=.05, lentur=.07)
    m.tambah(elips((0, 1.39, 1.18), (.072, .066, .07)), 'kepala', 'putih', k=.04, lentur=.05)
    m.tambah(kapsul((0, 1.5, .98), (0, 1.37, 1.13), .05, .042), 'rahang', 'putih', k=.03, lentur=.05)
    for s in (-1, 1):
        m.tambah(elips((s * .045, 1.53, .96), (.05, .07, .07)), 'kepala', 'putih', k=.05, lentur=.06)   # pipi
    # telinga: daun pipih tegak
    for sn, s in SISI.items():
        R = rotz(-s * .22) @ rotx(-.12)
        c = np.array([s * .065, 1.75, .85])
        m.tambah(elips(c, (.032, .08, .02), R), 'telinga_' + sn, 'putih', k=.02, lentur=.04)
        m.cat(elips(c + R @ np.array([0, -.005, .016]), (.018, .055, .01), R), 'dalam')
        m.cat(daerah(lambda P, c=c: (P[:, 1] - 1.79) * -1 + np.where(np.linalg.norm(P - c, axis=1) < .12, 0, 1)), 'hitam')
    # surai tegak sepanjang tengkuk
    sur = [(0, 1.27, .42), (0, 1.5, .62), (0, 1.73, .84)]
    sr = [.03, .03, .025]
    for i, nm in enumerate(['leher', 'leher2']):
        m.tambah(kapsul(sur[i], sur[i + 1], sr[i], sr[i + 1]), nm, 'putih', k=.04, lentur=.12)
    # ekor: pangkal tipis, jumbai hitam
    m.tambah(kapsul((0, 1.08, -.7), (0, .8, -.8), .04, .026), 'ekor', 'putih', k=.05, lentur=.08)
    m.tambah(kapsul((0, .8, -.8), (0, .55, -.82), .026, .022), 'ekor2', 'putih', k=.02, lentur=.07)
    m.tambah(elips((0, .5, -.82), (.04, .12, .04)), 'ekor2', 'hitam', k=.03, lentur=.05)
    # kaki: depan lurus, belakang dengan tumit (hock)
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, KAKI_TITIK['depan_' + sn],
                   [.1, .058, .042, .038], 'badan', 'putih', 'kuku', (.048, .05, .058), k_lebur=.04)
        kaki_hewan(m, 'belakang', sn, KAKI_TITIK['belakang_' + sn],
                   [.13, .07, .044, .038], 'pinggul', 'putih', 'kuku', (.048, .05, .058), k_lebur=.04)
    m.kurang(kotak((0, -.2, 0), (4, .4, 4), .001), k=.005)
    # ---- belang (cat); batas daerah dipotong lurus/di celah putih supaya tidak ada ujung runcing
    kepala_c = np.array([0, 1.52, 1.04])
    nd = np.array([0, .52, .4]); nd /= np.linalg.norm(nd)
    L0 = np.array(LEHER[0])
    def garis(u, periode, lebar, runcing):
        """negatif = di dalam garis; runcing 0..1 mengecilkan lebar garis sampai hilang."""
        ph = (u / periode) % 1.0
        return (.5 - lebar / (2 * periode) * runcing) - np.abs(ph - .5)
    def badan_fn(P):   # kipas: sudut di sekitar titik di bawah perut -> tegak di sisi, miring di dada & bokong
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        th = np.arctan2(z, y - .3) + .012 * np.sin(y * 11) * np.cos(x * 6)
        ok = (y > .8) & ((P - L0) @ nd < 0) & ~((z > .34) & (y < 1.06)) & ~((z < -.62) & (y < .98))
        return np.where(ok, garis(th, .17, .075, 1) * .17 * np.maximum(y - .3, .05), 1.0)
    m.cat(daerah(badan_fn), 'hitam')
    sumbu_kaki = [kapsul(KAKI_TITIK[n][i], KAKI_TITIK[n][i + 1], 0) for n in KAKI_TITIK for i in range(3)]
    def kaki_fn(P):
        y = P[:, 1]
        dk = np.min([b.d(P) for b in sumbu_kaki], 0)
        ok = (y < .7225) & (dk < .16)
        return np.where(ok, garis(y, .085, .036, 1) * .085, 1.0)
    m.cat(daerah(kaki_fn), 'hitam')
    m.cat(daerah(lambda P: P[:, 1] - .17), 'hitam')                    # pergelangan bawah gelap
    def leher_fn(P):
        un = (P - L0) @ nd; uk = (P - kepala_c) @ hd
        ok = (un >= 0) & (un < .6) & (uk < -.07) & ~((P[:, 2] > .34) & (P[:, 1] < 1.12))
        return np.where(ok, garis(un + .05, .1, .042, 1) * .1, 1.0)
    m.cat(daerah(leher_fn), 'hitam')
    def wajah_fn(P):   # garis melintang di wajah
        uk = (P - kepala_c) @ hd
        ok = (uk >= 0) & (uk < .13)
        return np.where(ok, garis(uk + .0325, .065, .028, 1) * .065, 1.0)
    m.cat(daerah(wajah_fn), 'hitam')
    m.cat(daerah(lambda P: np.maximum(.14 - (P - kepala_c) @ hd, np.linalg.norm(P - kepala_c, axis=1) - .3)), 'hidung')     # moncong hitam
    for s in (-1, 1):
        m.cat(elips((s * .03, 1.38, 1.245), (.012, .016, .02)), 'hitam')   # lubang hidung
        e = np.array([s * .088, 1.585, .96])
        m.cat(elips(e, (.03, .02, .024)), 'mata')
        m.cat(elips(e + (s * .006, .007, .009), (.022, .006, .007)), 'kilau')
    m.cat(daerah(lambda P: np.maximum(P[:, 1] - .66, .3 - P[:, 1]) + np.where((np.abs(P[:, 2] + .81) < .1), 0, 1)), 'hitam')  # jumbai ekor
    m.perhalus = 0
    m.sisi_maks = .045     # segitiga panjang di dekat garis dipecah dulu (garis tidak berserpih)
    return m

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']

def diam(t, D=3.0):
    return {'badan': (.012 * gel(t, D), 0, 0), 'leher': (.03 * gel(t, D, 1, .4), .03 * gel(t, D, 1, 1), 0),
            'leher2': (.02 * gel(t, D, 1, .8), .04 * gel(t, D, 1, 1.3), 0), 'kepala': (.04 * gel(t, D, 2, .3), .05 * gel(t, D, 1, 1.6), 0),
            'ekor': (.12 + .06 * gel(t, D, 2), 0, .18 * gel(t, D, 1)), 'ekor2': (.05, 0, .25 * gel(t, D, 1, .9)),
            'telinga_kanan': (.06 * gel(t, D, 1), 0, .1 * gel(t, D, 2, .5)), 'telinga_kiri': (.06 * gel(t, D, 1, 1), 0, -.1 * gel(t, D, 2, 1.7)),
            'rahang': (.015 * gel(t, D, 2), 0, 0)}

def derap(t, D, A, fase, angkat=1.0, tekuk=1.0):
    o = {}
    for nm, ph0 in fase.items():
        ph = 2 * np.pi * (t / D + ph0)
        sw = lembut_pos(np.cos(ph + .3), .25)
        o['paha_' + nm] = (-A * np.sin(ph), 0, 0)
        if nm.startswith('depan'):
            o['betis_' + nm] = (-.25 * sw * tekuk, 0, 0); o['kaki_' + nm] = (1.1 * sw * angkat, 0, 0)
        else:
            o['betis_' + nm] = (.45 * sw * tekuk, 0, 0); o['kaki_' + nm] = (-.6 * sw * angkat, 0, 0)
    return o

def jalan(t, D=1.6):
    o = derap(t, D, .3, {'belakang_kiri': 0, 'depan_kiri': .25, 'belakang_kanan': .5, 'depan_kanan': .75}, .9, .8)
    ext = {'badan': (.01 * gel(t, D, 2), 0, .015 * gel(t, D)), 'pinggul': (0, .02 * gel(t, D), .015 * gel(t, D, 1, .5)),
           'leher': (.05 * gel(t, D, 2, 1), 0, 0), 'leher2': (.03 * gel(t, D, 2, .6), 0, 0), 'kepala': (-.05 * gel(t, D, 2, .2), 0, 0),
           'ekor': (.15, 0, .2 * gel(t, D)), 'ekor2': (.05, 0, .25 * gel(t, D, 1, -.7)),
           'telinga_kanan': (.05 * gel(t, D, 2), 0, 0), 'telinga_kiri': (.05 * gel(t, D, 2, .5), 0, 0)}
    return gabung(o, ext)

def lari(t, D=.8):
    o = derap(t, D, .6, {'belakang_kiri': 0, 'belakang_kanan': .1, 'depan_kiri': .42, 'depan_kanan': .52}, 1.0, 1.2)
    ext = {'pinggul': (.06 * gel(t, D, 1, .2), 0, 0), 'badan': (.05 * gel(t, D, 1, 1.2), 0, 0),
           'leher': (-.08 + .12 * gel(t, D, 1, 2.0), 0, 0), 'leher2': (.06 * gel(t, D, 1, 2.4), 0, 0), 'kepala': (.1 + .08 * gel(t, D, 1, 2.8), 0, 0),
           'ekor': (.55 + .1 * gel(t, D, 1, 1), 0, .08 * gel(t, D)), 'ekor2': (.25 + .15 * gel(t, D, 1, .3), 0, 0),
           'telinga_kanan': (-.35, 0, 0), 'telinga_kiri': (-.35, 0, 0)}
    return gabung(o, ext)

def makan(t, D=3.0):
    e = amplop(t, D, .7, .7)
    kunyah = .12 * lembut_pos(gel(t, D / 6, 1, -np.pi / 2) * .5 + .5, .1) * ss((t - .7) / .3) * ss((D - .7 - t) / .3)
    add = {'badan': (.14 * e, 0, 0), 'leher': (.72 * e, 0, 0), 'leher2': (.62 * e, 0, 0), 'kepala': (.5 * e, 0, 0),
           'rahang': (kunyah, 0, 0),
           'paha_depan_kanan': (-.32 * e, 0, 0), 'betis_depan_kanan': (.2 * e, 0, 0), 'kaki_depan_kanan': (.1 * e, 0, 0),
           'paha_depan_kiri': (-.08 * e, 0, 0),
           'paha_belakang_kanan': (-.1 * e, 0, 0), 'paha_belakang_kiri': (-.1 * e, 0, 0),
           'telinga_kanan': (.25 * e, 0, 0), 'telinga_kiri': (.25 * e, 0, 0)}
    return gabung(diam(t), add)

def klip():
    return [('Diam', 3.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.6, jalan, True),
            ('Lari', .8, lari, True), ('Makan', 3.0, makan, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'zebra.glb'), m, klip(), res=.005, segitiga=15000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Zebra', 'versi': '2.0', 'kategori': 'hewan'}))
