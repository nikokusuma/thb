"""Kelelawar v2.0 (halus): kelelawar buah cokelat ramah anak berdiri di atas dua kaki: badan berbulu, kepala bermoncong rubah, telinga besar
berwarna merah muda di dalam, mata bulat besar, sayap selaput lebar dengan lengan atas, siku, pergelangan, dan empat jari tulang.
Badan, kepala, telinga, kaki, lengan, jari, dan selaput = satu permukaan mulus (selaput dari lempeng tipis yang dilebur, tepi belakangnya
bergelombang); perut, bagian dalam telinga, garis mulut dicat. Mata dan tiga gelombang bunyi = Bagian halus.
Tulang: akar, badan, kepala, telinga_kanan/kiri, sayap_atas_/sayap_siku_/sayap_tangan_ x (kanan|kiri), kaki_kanan/kiri, gema1-3.
Klip: Diam (sayap terbentang santai, bernapas, telinga bergerak), Terbang (sayap mengepak, badan melayang, kaki dilipat), Ekolokasi (kepala
mendongak, telinga menegak, gelombang bunyi memancar ke depan).
python3 kelelawar.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *
import fast_simplification as _fs
_simp_asli = _fs.simplify
def _simp(V, F, r, **k):
    return _simp_asli(V, F, r, agg=4, **k)
_fs.simplify = _simp

SISI = {'kanan': -1, 'kiri': 1}
BAHAN = {'bulu': mat('#6b4a36', .85), 'perut': mat('#b08a66', .85), 'gelap': mat('#3f2b20', .7), 'selaput': mat('#865a49', .7),
         'telinga': mat('#e49a9a', .7), 'hidung': mat('#2a1c17', .5), 'mata': mat('#120d0c', .2), 'kilau': mat('#ffffff', .25),
         'kaki': mat('#4a3328', .7), 'mulut': mat('#2a1c17', .6), 'gema': mat('#c4e6ff', .3, 0, '#8ccfff')}


class ModelDetail(Model):
    """Pemecahan segitiga LOKAL hanya di sekitar cat kecil (bagian dalam telinga, perut, garis mulut)."""
    def cat_detail(s, bentuk, bahan, sisi=None):
        s.cat(bentuk, bahan); s.cat_list[-1]['detail'] = sisi or True
    def mesh(s, res=0.008, segitiga=20000, chunk=400000):
        smax = s.sisi_maks; s.sisi_maks = None
        semua = s.cat_list
        s.cat_list = []; per = s.perhalus; s.perhalus = 0
        V, F, N, _ = Model.mesh(s, res, segitiga, chunk)
        s.cat_list = semua; s.perhalus = per; s.sisi_maks = smax
        for _ in range(6):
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


def lempeng(a, b, c, tebal=.014, rad=.004):
    """Lempeng segitiga tipis (SDF) dengan tepi membulat: dasar selaput sayap."""
    a, b, c = [np.asarray(x, float) for x in (a, b, c)]
    n = np.cross(b - a, c - a); n /= np.linalg.norm(n)
    u = (b - a) / np.linalg.norm(b - a); v = np.cross(n, u)
    P2 = np.array([[0, 0], [(b - a) @ u, (b - a) @ v], [(c - a) @ u, (c - a) @ v]])
    e = [P2[1] - P2[0], P2[2] - P2[1], P2[0] - P2[2]]
    sg = np.sign(e[0][0] * e[2][1] - e[0][1] * e[2][0])
    def fn(P):
        q = P - a; h = q @ n; X = np.stack([q @ u, q @ v], 1)
        dmin = np.full(len(P), 1e9); smin_ = np.full(len(P), 1e9)
        for i in range(3):
            vv = X - P2[i]; ee = e[i]
            t = np.clip((vv @ ee) / (ee @ ee), 0, 1)
            pq = vv - np.outer(t, ee)
            dd = (pq * pq).sum(1); cr = sg * (vv[:, 0] * ee[1] - vv[:, 1] * ee[0])
            dmin = np.minimum(dmin, dd); smin_ = np.minimum(smin_, cr)
        d2 = -np.sqrt(dmin) * np.sign(smin_) + rad
        dh = np.abs(h) - (tebal / 2 - rad)
        return np.sqrt(np.maximum(d2, 0) ** 2 + np.maximum(dh, 0) ** 2) + np.minimum(np.maximum(d2, dh), 0) - rad
    pts = np.array([a, b, c])
    return Bentuk(fn, pts.min(0) - tebal, pts.max(0) + tebal)


# koordinat sayap (sisi kiri +X; kanan dicerminkan)
S_ = np.array((.1, .44, -.01)); E_ = np.array((.37, .51, -.1)); W_ = np.array((.68, .62, .04))
TIP = [np.array(p) for p in ((1.12, .72, .14), (1.2, .52, -.1), (1.0, .4, -.3), (.74, .32, -.42))]
H_ = np.array((.13, .22, -.14))
EAR_C = {-1: np.array((-.075, .745, .0)), 1: np.array((.075, .745, .0))}


def mir(p, s): return np.array((s * p[0], p[1], p[2]))


def buat():
    m = ModelDetail('Kelelawar', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .3, 0)); m.tulang('kepala', 'badan', (0, .52, .02))
    for sn, s in SISI.items():
        m.tulang('telinga_' + sn, 'kepala', (s * .06, .64, .02))
        m.tulang('sayap_atas_' + sn, 'badan', tuple(mir(S_, s))); m.tulang('sayap_siku_' + sn, 'sayap_atas_' + sn, tuple(mir(E_, s)))
        m.tulang('sayap_tangan_' + sn, 'sayap_siku_' + sn, tuple(mir(W_, s)))
        m.tulang('kaki_' + sn, 'akar', (s * .065, .17, 0))
    for i in (1, 2, 3): m.tulang('gema%d' % i, 'akar', (0, .54, .2))
    # badan berbulu
    m.tambah(elips((0, .3, 0), (.14, .2, .11)), 'badan', 'bulu', k=.06, lentur=.1)
    m.tambah(elips((0, .43, 0), (.115, .09, .09)), 'badan', 'bulu', k=.06, lentur=.08)
    m.tambah(elips((0, .2, -.015), (.12, .1, .1)), 'badan', 'bulu', k=.05, lentur=.08)
    # kepala: tengkorak, moncong, hidung
    m.tambah(elips((0, .57, .04), (.098, .09, .09)), 'kepala', 'bulu', k=.04, lentur=.05)
    m.tambah(kapsul((0, .55, .08), (0, .535, .15), .05, .03), 'kepala', 'bulu', k=.03, lentur=.04)
    m.tambah(elips((0, .54, .158), (.024, .016, .02)), 'kepala', 'hidung', k=.008, lentur=.02, prioritas=.01)
    # telinga besar pipih
    for sn, s in SISI.items():
        d = np.array((s * .08, .2, -.035)); d /= np.linalg.norm(d)
        c = np.array((s * .095, .745, .0)); R = sumbu(d, (1, 0, 0))
        m.tambah(elips(c, (.015, .13, .062), R), 'telinga_' + sn, 'bulu', k=.02, lentur=.05)
        m.tambah(kapsul((s * .06, .64, .02), (s * .09, .72, .01), .038, .03), 'telinga_' + sn, 'bulu', k=.03, lentur=.05)
    # kaki pendek dan telapak
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .065, .17, 0), (s * .075, .05, .0), .045, .03), 'kaki_' + sn, 'bulu', k=.03, lentur=.05)
        m.tambah(elips((s * .08, .02, .035), (.04, .02, .07)), 'kaki_' + sn, 'kaki', k=.015, lentur=.03, prioritas=.005)
        for j in (-1, 0, 1):
            m.tambah(kapsul((s * .08 + j * .02, .017, .09), (s * .08 + j * .026, .012, .13), .011, .007), 'kaki_' + sn, 'kaki', k=.01, lentur=.02)
    # sayap: lengan, jari tulang, selaput (lempeng tipis berkipas dengan tepi belakang bergelombang)
    for sn, s in SISI.items():
        S, E, W, Hh = mir(S_, s), mir(E_, s), mir(W_, s), mir(H_, s)
        T = [mir(p, s) for p in TIP]
        m.tambah(kapsul(S, E, .042, .03), 'sayap_atas_' + sn, 'bulu', k=.035, lentur=.07)
        m.tambah(kapsul(E, W, .03, .02), 'sayap_siku_' + sn, 'bulu', k=.03, lentur=.06)
        for t_ in T:
            m.tambah(kapsul(W, t_, .016, .007), 'sayap_tangan_' + sn, 'gelap', k=.012, lentur=.08, prioritas=.003)
        # selaput antar jari: kipas dari pergelangan, titik tengah ditarik ke dalam (tepi bergelombang)
        for i in range(3):
            a, b = T[i], T[i + 1]
            mid = (a + b) / 2 + (W - (a + b) / 2) * .16
            for p, q in ((a, mid), (mid, b)):
                m.tambah(lempeng(W, p, q), 'sayap_tangan_' + sn, 'selaput', k=.01, lentur=.09, prioritas=-.004)
        mid2 = (T[3] + Hh) / 2 + (E - (T[3] + Hh) / 2) * .14
        for tri, bn in (((E, W, T[3]), 'sayap_siku_'), ((E, T[3], mid2), 'sayap_siku_'), ((E, mid2, Hh), 'sayap_atas_'), ((S, E, Hh), 'badan')):
            m.tambah(lempeng(*tri), (bn + sn) if bn.endswith('_') else bn, 'selaput', k=.01, lentur=.1, prioritas=-.004)
    m.kurang(kotak((0, -.2, 0), (6, .4, 6), .001), k=.006)
    # ---- cat: perut terang, bagian dalam telinga, garis mulut
    m.cat_detail(elips((0, .3, .1), (.09, .16, .06)), 'perut', sisi=.02)
    m.cat_detail(elips((0, .5, .08), (.05, .045, .06)), 'perut', sisi=.015)
    for sn, s in SISI.items():
        d = np.array((s * .08, .2, -.035)); d /= np.linalg.norm(d)
        R = sumbu(d, (1, 0, 0)); zf = R[:, 0]
        if zf[2] < 0: zf = -zf
        c = np.array((s * .095, .745, .0)) + zf * .024 + d * (-.005)
        m.cat_detail(elips(c, (.026, .105, .042), R), 'telinga', sisi=.014)
    yM = .515
    m.cat_detail(daerah(lambda P: np.maximum(np.abs(P[:, 1] - (yM + 3.5 * (P[:, 0]) ** 2)) - .0032, np.abs(P[:, 0]) - .038) + np.where(P[:, 2] > .105, 0, 1), (-.1, yM - .03, .05), (.1, yM + .03, .2)), 'mulut', sisi=.012)
    m.perhalus = 0; m.sisi_maks = .06
    # ---- mata Bagian halus
    for s in (-1, 1):
        e = np.array((s * .045, .585, .1))
        b = Bagian(BAHAN, res=.0012, segitiga=420); b.perhalus = 1
        b.tambah(elips(e, (.026, .028, .026)), None, 'mata', k=.003)
        b.cat(elips(e + (s * .007, .012, .017), (.0085, .0085, .01)), 'kilau')
        m.pasang(b, 'kepala')
    # ---- gelombang bunyi: cincin tipis
    for i in (1, 2, 3):
        g = Bagian(BAHAN, res=.0018, segitiga=500); g.perhalus = 0
        g.tambah(torus((0, .54, .2), .1, .008, np.stack([(1, 0, 0), (0, 0, 1), (0, 1, 0)], 1)), None, 'gema', k=.003)
        m.pasang(g, 'gema%d' % i)
    return m


def skala_gema(g, t, D, env=0.0):
    for i in (1, 2, 3):
        skala_tulang(g, {'gema%d' % i: .001})
    return g


def sayap_o(o, a_atas, a_siku, a_tangan):
    for sn, s in SISI.items():
        o['sayap_atas_' + sn] = (0, 0, s * a_atas[0], 0, 0, 0)
        o['sayap_siku_' + sn] = (0, 0, s * a_siku[0], 0, 0, 0)
        o['sayap_tangan_' + sn] = (a_tangan[1], 0, s * a_tangan[0], 0, 0, 0)
    return o


def klip():
    def f_diam(t, D=4.0):
        o = {'badan': (.012 * gel(t, D), .04 * gel(t, D, 1, .5), 0), 'kepala': (.03 * gel(t, D, 2, .3), .1 * gel(t, D, 1, 1.4), .03 * gel(t, D, 1, 2.2)),
             'telinga_kanan': (0, 0, -.1 * gel(t, D, 2, 0)), 'telinga_kiri': (0, 0, .1 * gel(t, D, 2, 1.5))}
        sayap_o(o, (.03 * gel(t, D, 1, 0), 0), (.04 * gel(t, D, 1, -.6), 0), (.05 * gel(t, D, 1, -1.2), .02 * gel(t, D, 2, .5)))
        g = gabung(o)
        return skala_gema(g, t, 4.0, env=0.0)
    def f_terbang(t, D=.8):
        ph = 2 * np.pi * t / D
        o = {'akar': (.12, 0, 0, 0, .5 - .07 * np.sin(ph - .35), 0), 'badan': (.15 + .05 * np.sin(2 * ph), 0, 0), 'kepala': (-.12 + .04 * np.sin(2 * ph - .5), 0, 0),
             'telinga_kanan': (-.2 * np.sin(ph), 0, -.1), 'telinga_kiri': (-.2 * np.sin(ph), 0, .1)}
        sayap_o(o, (.62 * np.sin(ph), 0), (.5 * np.sin(ph - .7), 0), (.5 * np.sin(ph - 1.4), .15 * np.sin(ph - .9)))
        for sn, s in SISI.items():
            o['kaki_' + sn] = (.75, 0, 0)
        g = gabung(o)
        g['_bebas'] = True
        return skala_gema(g, t, 4.0, env=0.0)
    def f_eko(t, D=5.0):
        e = amplop(t, D, 1.0, 1.0)
        ang = kunci(t, [(0, 0), (1.2, 1), (3.6, 1), (D, 0)])
        o = {'badan': (-.12 * e, 0, 0), 'kepala': (-.2 * ang + .02 * gel(t, D / 2, 3) * e, .1 * kunci(t, [(0, 0), (1.5, 0), (2.4, 1), (3.3, -1), (4.2, 0), (D, 0)]), 0),
             'telinga_kanan': (-.35 * ang, -.2 * ang, -.1 * ang), 'telinga_kiri': (-.35 * ang, .2 * ang, .1 * ang)}
        sayap_o(o, (.2 * ang + .03 * gel(t, D / 2, 2) * e, 0), (.18 * ang, 0), (.2 * ang, .05 * ang))
        g = gabung(o)
        # gelombang bunyi: tiga cincin memancar ke depan dari moncong
        for i, f in enumerate((0, 1 / 3, 2 / 3)):
            u = ((t - 1.0) / 1.0 + f) % 1.0
            on = float(ss((t - .9) / .3) * ss((D - 1.1 - t) / .3))
            s = max(float(ss(u / .12) * ss((1 - u) / .5) * (.5 + 3.0 * u)) * on, .001)
            skala_tulang(g, {'gema%d' % (i + 1): s})
            M = np.array(g['gema%d' % (i + 1)], float); M[:3, 3] = (0, 0, 0 + .9 * u * on)
            g['gema%d' % (i + 1)] = M
        return g
    return [('Diam', 4.0, f_diam, True), ('Terbang', .8, f_terbang, True), ('Ekolokasi', 5.0, f_eko, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    res = float(sys.argv[2]) if len(sys.argv) > 2 else .006
    m = buat()
    print(tulis_glb(os.path.join(out, 'kelelawar.glb'), m, klip(), res=res, segitiga=26000,
                    info={'nama': 'Kelelawar', 'versi': '2.0', 'kategori': 'hewan'}))
