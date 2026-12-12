"""Perahu Layar v2.0 (halus) - BENDA: perahu cadik ganda dengan lambung mulus (haluan dan buritan terangkat,
dua cadik di sisi, dua bangku), tiang, layar segitiga berkelok (kain tipis mulus dengan garis warna),
bendera kecil polos di puncak tiang dan kemudi di buritan. Mata perahu dicat di haluan.
Tulang: akar, layar (berporos di tiang), bendera, kemudi.
Klip: Diam (terayun gelombang pelan), Berlayar (melaju, layar dan bendera berkibar), Berbelok (kemudi diputar, perahu miring berbelok).
python3 perahu_layar.py [folder]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'badan': mat('#1f8c98', .5), 'merah': mat('#d9453b', .5), 'putih': mat('#f6f1e2', .5), 'kayu': mat('#c98c55', .6),
         'kayu_tua': mat('#8f6038', .65), 'cadik': mat('#e9d6a3', .6), 'layar': mat('#f8f0dd', .85), 'garis_merah': mat('#d9453b', .8),
         'garis_kuning': mat('#f2b632', .8), 'bendera': mat('#f08a1d', .7), 'mata': mat('#17191c', .3), 'pupil': mat('#0b0c0e', .25), 'tali': mat('#6e4d2c', .7),
         'logam': mat('#b9c0c7', .3, .8)}

ZM = .15                    # letak tiang di sepanjang perahu (z)
Y_BOOM = .68                # tinggi bom layar
Y_PUCUK = 2.2               # puncak tiang
L_LAYAR = 1.12              # panjang bom
Y_LAYAR = 2.08              # puncak layar
KEMUDI = np.array([0, .46, -1.3])

LAMBUNG_CAT = dict(atas=.5, bawah=0.0, r_atas=(.33, 1.2), r_bawah=(.15, .88))
def rongga():
    return kerucut_elips(.64, .17, (.255, 1.1), (.1, .8), .05)

def buat():
    m = Model('Perahu Layar', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('layar', 'akar', (0, Y_BOOM, ZM))
    m.tulang('bendera', 'akar', (0, Y_PUCUK + .02, ZM))
    m.tulang('kemudi', 'akar', tuple(KEMUDI))
    # lambung: kerucut elips (denah lonjong, sisi miring), haluan dan buritan terangkat
    m.tambah(kerucut_elips(.5, 0.0, (.33, 1.2), (.15, .88), .06), 'akar', 'badan', k=.05, lentur=.01)
    m.tambah(kapsul((0, .42, 1.06), (0, .74, 1.3), .075, .035), 'akar', 'merah', k=.06, lentur=.01, prioritas=.01)      # haluan
    m.tambah(kapsul((0, .42, -1.06), (0, .68, -1.27), .07, .033), 'akar', 'merah', k=.06, lentur=.01, prioritas=.01)    # buritan
    for yk, zk in ((.56, -1.17), (.3, -1.0)):       # gelang penahan poros kemudi
        m.tambah(kapsul((0, yk, zk), (0, yk, KEMUDI[2] + .004), .022, .02), 'akar', 'kayu_tua', k=.03, lentur=.01)
    m.kurang(rongga(), k=.03)
    # cadik ganda: lengan bambu melengkung + pelampung
    for s in (-1, 1):
        for z0 in (.5, -.5):
            m.tambah(tabung_jalur([(s * .2, .3, z0), (s * .48, .28, z0), (s * .74, .2, z0), (s * .93, .12, z0)], .024), 'akar', 'kayu_tua', k=.05, lentur=.01)
        m.tambah(elips((s * .95, .1, 0), (.068, .064, .95)), 'akar', 'cadik', k=.03, lentur=.01)
    # ---- cat
    cav = rongga()
    m.cat(daerah(lambda P: cav.d(P) - .006, (-.5, .1, -1.4), (.5, .7, 1.4)), 'kayu')                                        # bagian dalam
    m.cat(daerah(lambda P: np.maximum(.478 - P[:, 1], -(cav.d(P) - .02)), (-.5, .4, -1.4), (.5, .8, 1.4)), 'merah')          # bibir lambung
    for z in (-.3, .42):   # gelang cat pada pelampung
        for s in (-1, 1):
            m.cat(daerah(lambda P, s=s, z=z: np.maximum(np.abs(P[:, 2] - z) - .06, np.abs(P[:, 0] - s * .95) - .15), (-1.2, 0, -1.1), (1.2, .3, 1.1)), 'badan')
    # mata perahu di haluan (cat menempel di permukaan)
    def tempel(p):
        p = np.array(p, float).reshape(1, 3)
        for _ in range(14): p = p - m.normal(p) * m.sdf(p)[:, None]
        return p[0]
    for s in (-1, 1):
        p0 = tempel((s * .17, .3, .85)); n = m.normal(p0[None])[0]
        tf = np.array([0, 0, 1.]) - n * n[2]; tf /= np.linalg.norm(tf)
        p1 = tempel(p0 + tf * .014)
        m.cat(elips(p0, .085), 'mata')
        m.cat(elips(p0 + tf * .006, .07), 'putih')
        m.cat(elips(p1 + tf * .006, .04), 'pupil')
    m.perhalus = 2
    return m

# ---------------------------------------------------------------- kain (layar, bendera)
class Kain(Bagian):
    """Kain tipis mulus: permukaan P(u, v) dengan ketebalan, tepi tertutup, normal halus."""
    def __init__(s, mats, P_fn, nu, nv, tebal, lab_fn):
        super().__init__(mats)
        s.P_fn, s.nu, s.nv, s.tebal, s.lab_fn = P_fn, nu, nv, tebal, lab_fn
    def mesh(s, res=None, segitiga=None):
        u = np.linspace(0, 1, s.nu); v = np.linspace(0, 1, s.nv)
        U, Vv = np.meshgrid(u, v, indexing='ij'); P = s.P_fn(U, Vv)
        dU = np.gradient(P, axis=0); dV = np.gradient(P, axis=1)
        n = np.cross(dU, dV); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-12)
        F_ = (P + n * s.tebal / 2).reshape(-1, 3); B_ = (P - n * s.tebal / 2).reshape(-1, 3)
        N0 = s.nu * s.nv; idx = np.arange(N0).reshape(s.nu, s.nv)
        V = np.vstack([F_, B_]); F = []; lab = []
        lc = s.lab_fn(U, Vv)
        for i in range(s.nu - 1):
            for j in range(s.nv - 1):
                a, b, c, d = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]
                L = s.matidx[lc[i, j]]
                F += [[a, b, c], [a, c, d], [b + N0, a + N0, c + N0], [c + N0, a + N0, d + N0]]; lab += [L] * 4
        Lt = s.matidx[lc[0, 0]]
        for j in range(s.nv - 1):                                       # tepi u = 0 dan u = 1
            f0, f1, b0, b1 = idx[0, j], idx[0, j + 1], idx[0, j] + N0, idx[0, j + 1] + N0
            F += [[f0, f1, b1], [f0, b1, b0]]; lab += [s.matidx[lc[0, j]]] * 2
            f0, f1, b0, b1 = idx[-1, j], idx[-1, j + 1], idx[-1, j] + N0, idx[-1, j + 1] + N0
            F += [[f0, b1, f1], [f0, b0, b1]]; lab += [s.matidx[lc[-2, j]]] * 2
        for i in range(s.nu - 1):                                       # tepi v = 0 dan v = 1
            f0, f1, b0, b1 = idx[i, 0], idx[i + 1, 0], idx[i, 0] + N0, idx[i + 1, 0] + N0
            F += [[f0, b1, f1], [f0, b0, b1]]; lab += [s.matidx[lc[i, 0]]] * 2
            f0, f1, b0, b1 = idx[i, -1], idx[i + 1, -1], idx[i, -1] + N0, idx[i + 1, -1] + N0
            F += [[f0, f1, b1], [f0, b1, b0]]; lab += [s.matidx[lc[i, -2]]] * 2
        F = np.array(F, np.int64); lab = np.array(lab)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        Nv = np.zeros_like(V)
        for i in range(3): np.add.at(Nv, F[:, i], fn)
        Nv /= np.maximum(np.linalg.norm(Nv, axis=1, keepdims=True), 1e-12)
        return V, F, Nv, lab

class Tabung(Bagian):
    """Pipa mulus mengikuti jalur titik (tiang, bom, tali): cincin teratur, normal analitik, tutup ujung."""
    def __init__(s, mats, jalur, radius, bahan, sisi=16, tutup=True):
        super().__init__(mats)
        s.jalur = np.asarray(jalur, float); s.radius = np.broadcast_to(np.asarray(radius, float), (len(s.jalur),)).copy()
        s.bahan, s.sisi, s.tutup = bahan, sisi, tutup
    def mesh(s, res=None, segitiga=None):
        P = s.jalur; n = len(P); S = s.sisi
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        up = np.array([1., 0, 0]) if abs(T[0, 0]) < .9 else np.array([0, 0, 1.])
        Nn = np.cross(T[0], up); Nn /= np.linalg.norm(Nn); frames = []
        for i in range(n):
            Nn = Nn - (Nn @ T[i]) * T[i]; Nn /= np.linalg.norm(Nn); frames.append((Nn.copy(), np.cross(T[i], Nn)))
        th = 2 * np.pi * np.arange(S) / S
        V = []; Nr = []
        for i in range(n):
            a, b = frames[i]
            for j in range(S):
                d = np.cos(th[j]) * a + np.sin(th[j]) * b
                V.append(P[i] + d * s.radius[i]); Nr.append(d)
        F = []
        for i in range(n - 1):
            for j in range(S):
                a0, a1 = i * S + j, i * S + (j + 1) % S; b0, b1 = a0 + S, a1 + S
                F += [[a0, b0, b1], [a0, b1, a1]]
        if s.tutup:
            for end, idx0, sg in ((0, 0, -1), (1, (n - 1) * S, 1)):
                c = len(V); V.append(P[0] if end == 0 else P[-1]); Nr.append(sg * T[0 if end == 0 else -1])
                base = len(V)
                for j in range(S):
                    V.append(V[idx0 + j]); Nr.append(sg * T[0 if end == 0 else -1])
                for j in range(S):
                    a, b = base + j, base + (j + 1) % S
                    F.append([c, b, a] if sg > 0 else [c, a, b])
        V = np.array(V); Nr = np.array(Nr); F = np.array(F, np.int64)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if ((fn * Nr[F[:, 0]]).sum(1) < 0).mean() > .5: F = F[:, ::-1].copy()
        return V, F, Nr, np.full(len(F), s.matidx[s.bahan])

def layar_kain():
    def P(U, V):
        v = V * .985
        y = Y_BOOM + .012 + v * (Y_LAYAR - Y_BOOM - .012)
        lebar = L_LAYAR * (1 - v) ** .92 * (1 + .1 * np.sin(np.pi * np.clip(v / .5, 0, 1)) * 0)
        z = ZM - .02 - U * lebar
        x = .12 * np.sin(np.pi * U) ** .9 * (1 - .55 * v) * np.sin(np.pi * np.clip(.04 + v * .96, 0, 1)) ** .25 * (1 - v * .3)
        return np.stack([x, y, z], -1)
    def lab(U, V):
        v = V * .985
        L = np.full(U.shape, 'layar', dtype=object)
        L[(v > .3) & (v < .37)] = 'garis_merah'
        L[(v > .58) & (v < .64)] = 'garis_kuning'
        return L
    return Kain(BAHAN, P, 30, 34, .012, lab)

def bendera_kain():
    def P(U, V):
        u = U * .97
        hw = .055 * (1 - u)
        y = Y_PUCUK + .02 + (V - .5) * 2 * hw
        z = ZM - .03 - u * .34
        x = .012 * np.sin(2.2 * np.pi * u)
        return np.stack([x, y, z], -1)
    return Kain(BAHAN, P, 14, 5, .006, lambda U, V: np.full(U.shape, 'bendera', dtype=object))

def rakit(m):
    # tiang, bom (pipa mulus) dan kelengkapannya
    m.pasang(Tabung(BAHAN, [(0, .17, ZM), (0, 1.2, ZM), (0, Y_PUCUK + .02, ZM)], [.036, .032, .027], 'kayu_tua', 18), 'akar')
    t = Bagian(BAHAN, res=.003, segitiga=1600); t.perhalus = 0
    t.tambah(elips((0, Y_PUCUK + .03, ZM), (.036, .03, .036)), None, 'kayu', k=.008)
    t.tambah(silinder((0, .45, ZM), (0, .5, ZM), .056, .01), None, 'kayu', k=.01)
    m.pasang(t, 'akar')
    m.pasang(Tabung(BAHAN, [(0, Y_BOOM - .012, ZM + .02), (0, Y_BOOM - .012, ZM - L_LAYAR * .5), (0, Y_BOOM - .012, ZM - L_LAYAR - .03)], [.023, .02, .016], 'kayu_tua', 14), 'layar')
    bom = Bagian(BAHAN, res=.003, segitiga=900); bom.perhalus = 0
    bom.tambah(silinder((0, Y_BOOM - .045, ZM), (0, Y_BOOM + .035, ZM), .042, .01), None, 'logam', k=.008)
    m.pasang(bom, 'layar')
    m.pasang(layar_kain(), 'layar')
    m.pasang(bendera_kain(), 'bendera')
    # bangku dan penahan tiang di dalam perahu
    d = Bagian(BAHAN, res=.004, segitiga=2400); d.perhalus = 0
    for z in (.6, ZM, -.5):
        d.tambah(kotak((0, .36, z), (.4, .04, .13), .015), None, 'kayu', k=.01)
    m.pasang(d, 'akar')
    # tali penahan dari puncak tiang ke haluan (lengkung Bezier ringan)
    p0 = np.array([0, Y_PUCUK - .02, ZM + .03]); p1 = np.array([0, 1.05, .8]); p2 = np.array([0, .74, 1.29])
    tt = np.linspace(0, 1, 26)[:, None]
    m.pasang(Tabung(BAHAN, (1 - tt) ** 2 * p0 + 2 * tt * (1 - tt) * p1 + tt ** 2 * p2, .0085, 'tali', 8), 'akar')
    # kemudi di buritan: poros, bilah, gagang
    k = Bagian(BAHAN, res=.0035, segitiga=1800); k.perhalus = 0
    k.tambah(silinder(KEMUDI + (0, -.3, 0), KEMUDI + (0, .36, 0), .021, .006), None, 'kayu_tua', k=.006)
    k.tambah(kotak(KEMUDI + (0, -.12, -.1), (.034, .42, .2), .013), None, 'kayu', k=.008)
    k.tambah(kapsul(KEMUDI + (0, .34, 0), KEMUDI + (0, .3, .36), .02, .015), None, 'kayu_tua', k=.008)
    k.tambah(elips(KEMUDI + (0, .36, 0), .03), None, 'kayu', k=.01)
    k.cat(daerah(lambda P: np.maximum(P[:, 1] - (KEMUDI[1] - .2) , -(P[:, 1] - (KEMUDI[1] - .15)) + 0.0) + np.where(P[:, 2] < KEMUDI[2] - .02, 0, 1)), 'merah')
    m.pasang(k, 'kemudi')
    return m

def klip(m):
    LAYAR0 = -.2        # layar sedikit membuka ke samping
    def diam_s(t, D=4.0):
        return ({'akar': (.022 * gel(t, D), .0, .028 * gel(t, D, 1, .8), 0, .014 * gel(t, D, 1, .4), 0),
                       'layar': (0, LAYAR0 + .06 * gel(t, D, 1, 1.3), 0),
                       'bendera': (0, .34 * gel(t, D, 3, .5) + .1 * gel(t, D, 5, 1.7), .05 * gel(t, D, 2, 0)),
                       'kemudi': (0, .05 * gel(t, D, 1, .5), 0)})
    def diam(t, D=4.0): return gabung(diam_s(t, D))
    def berlayar(t, D=3.2):
        return gabung({'akar': (.05 * gel(t, D, 1, .5), 0, .07 * gel(t, D), 0, .03 * gel(t, D, 2, .4) + .015 * gel(t, D, 1, 1.2), 0),
                       'layar': (0, LAYAR0 - .16 + .07 * gel(t, D, 2, 1.1), .0),
                       'bendera': (0, .45 * gel(t, D, 4, .3) + .12 * gel(t, D, 7, 1.1), .07 * gel(t, D, 3, 0)),
                       'kemudi': (0, .07 * gel(t, D, 2, 2.0), 0)})
    def berbelok(t, D=7.0):
        e = amplop(t, D, 1.0, 1.4)
        kem = kunci(t, [(0, 0), (1.2, 0), (2.2, .55), (3.6, .55), (4.6, -.4), (5.4, 0), (D, 0)])
        yaw = kunci(t, [(0, 0), (1.4, 0), (3.0, .3), (4.2, .3), (5.4, -.12), (6.2, 0), (D, 0)])
        miring = .09 * np.sin(np.pi * np.clip((t - 1.2) / 3.4, 0, 1)) - .04 * np.sin(np.pi * np.clip((t - 4.4) / 1.8, 0, 1))
        sayap = kunci(t, [(0, 0), (1.6, 0), (3.0, -.3), (4.3, -.3), (5.6, .1), (D, 0)])
        add = {'akar': (0, yaw, miring, 0, .02 * e, 0), 'kemudi': (0, kem, 0), 'layar': (0, sayap, 0),
               'bendera': (0, .35 * e * gel(t, 3.5, 3), 0)}
        return gabung(diam_s(t * 4.0 / D, 4.0), add)
    return [('Diam', 4.0, diam, True), ('Berlayar', 3.2, berlayar, True), ('Berbelok', 7.0, berbelok, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = rakit(buat())
    print(tulis_glb(os.path.join(out, 'perahu_layar.glb'), m, klip(m), res=.008, segitiga=4200, fps=30,
                    info={'nama': 'Perahu Layar', 'versi': '2.0', 'kategori': 'benda'}))
