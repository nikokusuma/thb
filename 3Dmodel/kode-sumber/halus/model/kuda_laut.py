"""Kuda Laut v2.0 (halus): kuda laut kuning keemasan berdiri tegak di air, kepala menekuk dengan moncong tabung panjang,
jambul kecil di kepala, mata besar beriris jingga, perut bulat menonjol, badan bercincin tulang (cincin dicat), ekor melengkung
menggulung ke depan (rantai 6 tulang), sirip punggung tipis dan sepasang sirip dada kecil. Badan, kepala, dan ekor satu permukaan mulus.
Tulang: akar, badan, leher, kepala, ekor1-6, sirip_punggung, sirip_dada_kanan/kiri.
Klip: Diam (melayang, bernapas), Berenang (sirip punggung berkibar cepat), Menggulung Ekor (ekor membuka lalu menggulung lagi).
python3 kuda_laut.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
import numpy as np
from scipy.interpolate import CubicSpline
from halus import *

BAHAN = {'badan': mat('#eda53c', .5), 'punggung': mat('#d98a26', .5), 'perut': mat('#f8d98a', .55), 'cincin': mat('#b9681f', .55),
         'sirip': mat('#f6d98e', .45), 'garis': mat('#d79a3a', .5), 'iris': mat('#e07a1d', .3), 'mata': mat('#1a1210', .2),
         'kilau': mat('#ffffff', .25), 'mulut': mat('#7a3b1d', .5), 'jambul': mat('#c9741f', .5), 'pipi': mat('#f9c9a0', .55)}
SISI = {'kanan': -1, 'kiri': 1}

# garis tengah badan (y, z) dari leher ke ujung ekor, dan jari-jari penampang
KTRL = np.array([(.248, .024), (.205, .009), (.165, -.004), (.125, -.014), (.095, -.016), (.066, -.011), (.043, .004),
                 (.034, .027), (.045, .048), (.065, .056), (.078, .047), (.078, .034)])
JARI = [.019, .03, .034, .029, .0235, .0205, .0175, .0148, .0119, .0092, .0066, .0042]
BONE_T = [(0, 1, 'leher'), (1, 4, 'badan'), (4, 5, 'ekor1'), (5, 6, 'ekor2'), (6, 7, 'ekor3'), (7, 8, 'ekor4'), (8, 9, 'ekor5'), (9, 99, 'ekor6')]
CY = CubicSpline(np.arange(len(KTRL)), KTRL[:, 0]); CZ = CubicSpline(np.arange(len(KTRL)), KTRL[:, 1])
def titik(t): return np.array([0.0, float(CY(t)), float(CZ(t))])
def arah(t):
    d = np.array([0.0, float(CY(t, 1)), float(CZ(t, 1))]); return d / np.linalg.norm(d)
def jari(t): return float(np.interp(t, np.arange(len(JARI)), JARI))
def bone_t(t):
    for a, b, n in BONE_T:
        if a <= t < b: return n
    return 'ekor6'

class ModelDetail(Model):
    """Pemecahan segitiga LOKAL hanya di sekitar cat detail (perut, mata, mulut) supaya tepinya halus tanpa membengkakkan file."""
    def cat_detail(s, bentuk, bahan, sisi=None):
        s.cat(bentuk, bahan); s.cat_list[-1]['detail'] = sisi or True
    def mesh(s, res=0.008, segitiga=20000, chunk=400000):
        smax = s.sisi_maks; s.sisi_maks = None
        semua = s.cat_list
        s.cat_list = []; per = s.perhalus; s.perhalus = 0
        V, F, N, _ = Model.mesh(s, res, segitiga, chunk)
        s.cat_list = semua; s.perhalus = per; s.sisi_maks = smax
        det = [c for c in semua if c.get('detail')]
        for _ in range(14):
            C = V[F].mean(1)
            Lm = np.max([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 0)
            mk = np.zeros(len(F), bool)
            for c in det:
                sm = smax if c['detail'] is True else c['detail']
                dc = c['b'].d(C); dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
                mk |= ((np.abs(dc) < Lm * .6) | ((dv < 0) != (dc < 0)[:, None]).any(1)) & (Lm > sm)
            if not mk.any(): break
            V, F, N = s._pecah_terpanjang(V, F, N, mk)
        for _ in range(s.perhalus): V, F, N = s._perhalus_batas(V, F, N, res)
        V, F, N = s._potong_warna(V, F, N)
        return V, F, N, s._lab_tri

    def _pecah_terpanjang(s, V, F, N, mask):
        """Belah hanya sisi TERPANJANG tiap segitiga bertanda (1->2; tetangga ikut menyesuaikan, tanpa celah). Segitiga ramping
        jadi rapi tanpa membengkakkan jumlah segitiga."""
        if not mask.any(): return V, F, N
        T = F[mask]
        e = np.stack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1)             # (n,3,2)
        ln = np.linalg.norm(V[e[:, :, 0]] - V[e[:, :, 1]], axis=2)
        pil = e[np.arange(len(T)), np.argmax(ln, 1)]
        E = np.unique(np.sort(pil, 1), axis=0)
        M = (V[E[:, 0]] + V[E[:, 1]]) / 2
        for _ in range(3): M = M - s.normal(M) * s.sdf(M)[:, None]
        base = len(V); V = np.vstack([V, M]); N = np.vstack([N, s.normal(M)])
        key = {(int(a), int(b)): base + i for i, (a, b) in enumerate(E)}
        def mid(a, b): return key.get((a, b) if a < b else (b, a), -1)
        out = []
        for a, b, c_ in F.tolist():
            m_ = [mid(a, b), mid(b, c_), mid(c_, a)]; n_ = sum(x >= 0 for x in m_)
            if n_ == 0: out.append((a, b, c_)); continue
            if n_ == 3:
                ab, bc, ca = m_; out += [(a, ab, ca), (ab, b, bc), (ca, bc, c_), (ab, bc, ca)]; continue
            vs = [a, b, c_]; ms = m_
            for r in range(3):
                if n_ == 1 and ms[0] >= 0: break
                if n_ == 2 and ms[2] < 0: break
                vs = vs[1:] + vs[:1]; ms = ms[1:] + ms[:1]
            a, b, c_ = vs; ab, bc, ca = ms
            if n_ == 1: out += [(a, ab, c_), (ab, b, c_)]
            else: out += [(ab, b, bc), (a, ab, bc), (a, bc, c_)]
        return V, np.array(out, np.int64), N

    def _potong_warna(s, V, F, N):
        """Pemotongan warna bersih: setiap titik potong di tepi dihitung sekali (dipakai bersama), setiap segitiga baru
        mendapat warna dari sudutnya sendiri. Batas warna lurus dari titik potong ke titik potong, tanpa duri."""
        for _ in range(7):                         # pita tipis yang lolos dari semua sudut: pecah dulu supaya tertangkap
            vl = s.label(V); sv = vl[F]; miss = np.zeros(len(F), bool)
            for P in ((V[F[:, 0]] + V[F[:, 1]]) / 2, (V[F[:, 1]] + V[F[:, 2]]) / 2, (V[F[:, 2]] + V[F[:, 0]]) / 2, V[F].mean(1)):
                ml = s.label(P); miss |= ~((ml == sv[:, 0]) | (ml == sv[:, 1]) | (ml == sv[:, 2]))
            if not miss.any(): break
            V, F, N = s._pecah(V, F, N, miss)
        vl = s.label(V); nv = len(V)
        la, lb, lc = vl[F[:, 0]], vl[F[:, 1]], vl[F[:, 2]]
        beda = (la != lb) | (lb != lc) | (lc != la)
        E = np.vstack([F[beda][:, [0, 1]], F[beda][:, [1, 2]], F[beda][:, [2, 0]]])
        E = E[vl[E[:, 0]] != vl[E[:, 1]]]
        E = np.unique(np.sort(E, 1), axis=0)
        pa, pb = V[E[:, 0]], V[E[:, 1]]; l0 = vl[E[:, 0]]
        lo_, hi_ = np.zeros(len(E)), np.ones(len(E))
        for _ in range(14):
            mid = (lo_ + hi_) / 2; P = pa + (pb - pa) * mid[:, None]
            same = s.label(P) == l0
            lo_ = np.where(same, mid, lo_); hi_ = np.where(same, hi_, mid)
        tt = (lo_ + hi_) / 2; NP = pa + (pb - pa) * tt[:, None]
        NN = N[E[:, 0]] * (1 - tt[:, None]) + N[E[:, 1]] * tt[:, None]; NN /= np.linalg.norm(NN, axis=1, keepdims=True)
        key = {(int(a), int(b)): nv + i for i, (a, b) in enumerate(E)}
        def cut(a, b): return key.get((a, b) if a < b else (b, a), -1)
        out = []; lab = []
        for f, l in zip(F.tolist(), vl[F].tolist()):
            a, b, c = f
            if l[0] == l[1] == l[2]: out.append(f); lab.append(l[0]); continue
            if l[0] == l[1] or l[1] == l[2] or l[2] == l[0]:
                r = 0 if (l[1] == l[2]) else (1 if l[2] == l[0] else 2)         # indeks sudut sendiri
                v = [f[r], f[(r + 1) % 3], f[(r + 2) % 3]]; ll = [l[r], l[(r + 1) % 3], l[(r + 2) % 3]]
                c1, c2 = cut(v[0], v[1]), cut(v[0], v[2])
                out += [[v[0], c1, c2], [c1, v[1], v[2]], [c1, v[2], c2]]; lab += [ll[0], ll[1], ll[1]]
            else:
                c01, c12, c20 = cut(a, b), cut(b, c), cut(c, a)
                out += [[a, c01, c20], [b, c12, c01], [c, c20, c12], [c01, c12, c20]]
                cen = (V[a] + V[b] + V[c]) / 3; lab += [l[0], l[1], l[2], int(s.label(cen[None])[0])]
        s._lab_tri = np.array(lab)
        return np.vstack([V, NP]), np.array(out, np.int64), np.vstack([N, NN])


def pelat_sdf(p, v):
    d = np.sum((p - v[0]) ** 2, 1); s = np.ones(len(p))
    for i in range(len(v)):
        j = i - 1; e = v[j] - v[i]; w = p - v[i]
        b = w - np.outer(np.clip((w @ e) / (e @ e), 0, 1), e)
        d = np.minimum(d, np.sum(b * b, 1))
        c1 = p[:, 1] >= v[i][1]; c2 = p[:, 1] < v[j][1]; c3 = e[0] * w[:, 1] > e[1] * w[:, 0]
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)

def pelat(o, u, v, pts, tebal, tepi=.004):
    o = np.asarray(o, float); u = np.asarray(u, float); u /= np.linalg.norm(u)
    v = np.asarray(v, float); v = v - (v @ u) * u; v /= np.linalg.norm(v); n = np.cross(u, v)
    T = np.asarray(pts, float)
    def fn(P):
        q = P - o; a = q @ u; b = q @ v; w = q @ n
        d2 = pelat_sdf(np.stack([a, b], 1), T)
        h = tebal / 2 * (.6 + .4 * ss(-d2 / tepi)); r = h * .9
        q0, q1 = d2 + r, np.abs(w) - h + r
        return np.sqrt(np.maximum(q0, 0) ** 2 + np.maximum(q1, 0) ** 2) + np.minimum(np.maximum(q0, q1), 0) - r
    W = np.array([o + x * u + y * v for x, y in T])
    return Bentuk(fn, W.min(0) - tebal, W.max(0) + tebal)


def buat():
    m = ModelDetail('Kuda Laut', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', tuple(titik(2)))
    m.tulang('leher', 'badan', tuple(titik(1)))
    m.tulang('kepala', 'leher', tuple(titik(0)))
    nm = ['ekor1', 'ekor2', 'ekor3', 'ekor4', 'ekor5', 'ekor6']
    for i, n in enumerate(nm): m.tulang(n, 'badan' if i == 0 else nm[i - 1], tuple(titik(4 + i)))
    m.tulang('sirip_punggung', 'badan', (0, .15, -.034))
    for sn, s in SISI.items(): m.tulang('sirip_dada_' + sn, 'leher', (s * .03, .205, .0))
    # ---- badan + ekor: rantai kapsul rapat mengikuti garis tengah (satu tabung mulus)
    ts = np.arange(0, 11.0001, .34)
    for a, b in zip(ts[:-1], ts[1:]):
        tm = (a + b) / 2
        m.tambah(kapsul(titik(a), titik(b), jari(a), jari(b)), bone_t(tm), 'badan', k=.004 if tm > 4.2 else .01, lentur=max(.012, jari(tm) * .8))
    m.tambah(elips((0, .172, .02), (.033, .062, .044)), 'badan', 'badan', k=.02, lentur=.03)          # perut bulat menonjol
    # ---- kepala: tengkorak, moncong tabung, jambul
    hd = np.array([0, -.3, .95]); hd /= np.linalg.norm(hd); RH = sumbu(hd, (0, 1, 0))
    hc = np.array([0, .284, .047])
    m.tambah(elips(hc, (.0235, .028, .031)), 'kepala', 'badan', k=.012, lentur=.02)
    m.tambah(kapsul(hc + hd * .02, hc + hd * .105, .0175, .0105), 'kepala', 'badan', k=.012, lentur=.015)
    m.tambah(elips(hc + hd * .12, (.0105, .0105, .016), RH), 'kepala', 'badan', k=.006, lentur=.01)
    m.tambah(kapsul(hc + (0, .024, -.01), hc + (0, .052, -.026), .0105, .0045), 'kepala', 'jambul', k=.008, lentur=.01)
    m.tambah(kapsul(hc + (0, .014, -.022), hc + (0, .034, -.046), .008, .004), 'kepala', 'jambul', k=.008, lentur=.01)
    # ---- sirip punggung dan sirip dada (pelat tipis membulat, dilebur ke badan)
    def kipas(v0, v1, dalam, kuat=.75, n=16, geser=0.0):
        vc = (v0 + v1) / 2; L = (v1 - v0) / 2; pts = [(0, v0)]
        for ph in np.linspace(-1.5, 1.5, n):
            pts.append((dalam * np.cos(ph) ** kuat * (1 + geser * np.sin(ph)), vc + L * np.sin(ph)))
        pts.append((0, v1)); return pts
    sp = pelat((0, 0, -.031), (0, 0, -1), (0, 1, 0), kipas(.128, .205, .036, .8), .003, .008)
    m.tambah(sp, 'sirip_punggung', 'sirip', k=.008, lentur=.016)
    SIRIP = [sp]
    for sn, s in SISI.items():
        sd = pelat((s * .027, .205, -.002), (s * .55, 0, -1), (0, 1, 0), kipas(-.013, .013, .03, .8, 12, .15), .0034, .006)
        m.tambah(sd, 'sirip_dada_' + sn, 'sirip', k=.006, lentur=.01); SIRIP.append(sd)
    # ---- cat: punggung gelap, perut terang, cincin tulang, sirip bergaris, mata, mulut
    def cincin(t, tebal=.0017, R=None):
        c = titik(t); u = arah(t); r = (jari(t) + .03) if R is None else R
        return daerah(lambda P: np.maximum(np.abs((P - c) @ u) - tebal, np.linalg.norm(P - c, axis=1) - r), c - .08, c + .08)
    for t in np.arange(1.15, 4.0, .58): m.cat_detail(cincin(t, .0028), 'cincin', .0032)
    for t in np.arange(4.25, 10.9, .72): m.cat_detail(cincin(t, .0026 - .0007 * (t - 4) / 7), 'cincin', .0032)
    BADAN = [t_['b'] for t_ in m.tambah_list if t_['mat'] != m.matidx['sirip'] and t_['tulang'] in ('badan', 'leher', 'ekor1', 'ekor2', 'ekor3', 'ekor4', 'ekor5', 'ekor6')]
    for b in SIRIP:
        m.cat(daerah(lambda P, b=b: np.maximum(b.d(P) - .0008, .0016 - np.min([x.d(P) for x in BADAN], 0)), (-.2, 0, -.2), (.2, .4, .2)), 'sirip')
    # perut terang: sisi depan badan dari tenggorokan sampai pangkal ekor
    ys_ = KTRL[::-1, 0][:5]; zs_ = KTRL[::-1, 1][:5]
    def perut_fn(P):
        zc = np.interp(P[:, 1], ys_, zs_)
        el = np.sqrt((P[:, 0] / .024) ** 2 + ((P[:, 1] - .168) / .082) ** 2) - 1
        return np.maximum.reduce([el, (zc + .004) - P[:, 2], P[:, 1] - .236])
    m.cat(daerah(perut_fn, (-.05, .07, -.05), (.05, .27, .1)), 'perut'); m.cat_list[-1]['detail'] = .0033
    # pipi, mata, mulut, lubang hidung
    for s in (-1, 1):
        m.cat(elips(hc + (s * .02, -.012, .014), (.01, .011, .012)), 'pipi')
        e = hc + (s * .0215, .003, .01)
        m.cat(elips(e, (.0092, .0108, .0108)), 'iris')
        m.cat(elips(e + (s * .0022, .0008, .0016), (.0066, .0078, .0078)), 'mata')
        m.cat(elips(e + (s * .0036, .0036, .0046), (.0022, .0022, .0022)), 'kilau')
    m.cat(elips(hc + hd * .134, (.0052, .0052, .005), RH), 'mulut')
    m.perhalus = 0; m.sisi_maks = .003
    return m


NAMA_EKOR = ['ekor1', 'ekor2', 'ekor3', 'ekor4', 'ekor5', 'ekor6']

def diam_o(t, D=3.0):
    o = {'akar': (0, 0, 0, 0, .004 * gel(t, D), 0), 'badan': (.03 * gel(t, D, 1, .3), .04 * gel(t, D, 1, 1.0), 0),
         'leher': (.04 * gel(t, D, 1, .8), 0, 0), 'kepala': (.06 * gel(t, D, 1, 1.5), .08 * gel(t, D, 2, .4), 0),
         'sirip_punggung': (0, .12 * gel(t, D, 6, 0), 0)}
    for i, n in enumerate(NAMA_EKOR):
        o[n] = (.06 * gel(t, D, 1, -.7 * i), .05 * gel(t, D, 1, -.9 * i + .5), 0)
    for sn, s in SISI.items():
        o['sirip_dada_' + sn] = (0, s * .3 * gel(t, D, 6, s * .5), s * .12 * gel(t, D, 6, .8))
    return o

def berenang(t, D=1.6):
    ph = 2 * np.pi * t / D
    o = {'akar': (0, 0, 0, 0, .006 * np.sin(2 * ph), 0), 'badan': (.05 * np.sin(ph + .3), .1 * np.sin(ph), 0),
         'leher': (.06 * np.sin(ph + .6), 0, 0), 'kepala': (.08 * np.sin(ph + 1.2), .1 * np.sin(2 * ph), 0),
         'sirip_punggung': (0, .2 * np.sin(5 * ph), 0)}
    for i, n in enumerate(NAMA_EKOR): o[n] = (.16 * np.sin(ph - .8 * i), .1 * np.sin(ph - .8 * i + .6), 0)
    for sn, s in SISI.items(): o['sirip_dada_' + sn] = (0, s * .5 * np.sin(5 * ph + s * .4), s * .2 * np.sin(5 * ph + .9))
    return o

def gulung(t, D=5.0):
    """Ekor membuka (lurus ke bawah) lalu menggulung lagi dengan gelombang dari pangkal ke ujung; mulai dan selesai di pose Diam."""
    o = dict(diam_o(t * 3.0 / D, 3.0))
    e = amplop(t, D, .8, .8)
    for i, n in enumerate(NAMA_EKOR):
        a = kunci(t, [(0, 0), (.6 + .18 * i, 0), (1.5 + .22 * i, 1.0), (2.6 + .2 * i, 1.0), (3.6 + .25 * i, -.35), (4.3 + .12 * i, 0), (D, 0)])
        v = o.get(n, (0, 0, 0))
        o[n] = (v[0] + a * .5, v[1], v[2])
    o['badan'] = (o['badan'][0] - .05 * e, o['badan'][1], o['badan'][2]); o['kepala'] = (o['kepala'][0] + .08 * e, o['kepala'][1], o['kepala'][2])
    return o

def klip():
    return [('Diam', 3.0, lambda t: gabung(diam_o(t)), True), ('Berenang', 1.6, lambda t: gabung(berenang(t)), True),
            ('Menggulung Ekor', 5.0, lambda t: gabung(gulung(t)), False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kuda_laut.glb'), m, klip(), res=.0013, segitiga=9000, ground=(['ekor3', 'ekor4', 'ekor5', 'ekor6'], .055),
                    info={'nama': 'Kuda Laut', 'versi': '2.0', 'kategori': 'hewan'}))
