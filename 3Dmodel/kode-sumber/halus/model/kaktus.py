"""Kaktus v2.0 (halus): kaktus saguaro hijau di atas gundukan pasir. Batang dan dua lengan (siku
melengkung mulus) menjadi SATU permukaan yang menyatu dengan pasir. Alur rusuk hijau tua dan titik
duri krem dicat rata di permukaan. Di puncak ada bunga merah muda: 8 kelopak tipis dan putik kuning.
Tulang lama tetap: akar, batang_1, batang_2, pucuk, lengan_kanan_1/2, lengan_kiri_1/2, bunga, kelopak_1-8.
Klip: Diam, Angin, Mekar (kelopak menguncup lalu mekar, berakhir di pose Diam).
python3 kaktus.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan

BAHAN = {'kaktus': mat('#4f9a4a', .55), 'duri': mat('#f3edd0', .5),
         'kelopak': mat('#ff94c0', .5), 'putik': mat('#ffd240', .45), 'pasir': mat('#d8b67b', .9),
         'kerikil': mat('#b89660', .9)}
Y_BUNGA = 1.64
R_SIKU = .1


def jalur_lengan(s, y0, puncak):
    """Garis tengah lengan: mendatar dari batang, siku seperempat lingkaran, lalu tegak ke atas."""
    xe = s * (.45 - R_SIKU)
    P = [np.array([s * .05, y0, 0.]), np.array([xe, y0, 0.])]
    for ph in np.linspace(0, np.pi / 2, 9)[1:]:
        P.append(np.array([xe + s * R_SIKU * np.sin(ph), y0 + R_SIKU - R_SIKU * np.cos(ph), 0.]))
    P.append(np.array([s * .45, puncak - .086, 0.]))
    P = np.array(P)
    # rapatkan (tiap ~3 cm)
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / .03)))
        for u in np.linspace(0, 1, n + 1)[1:]: out.append(a + (b - a) * u)
    return np.array(out)


def kerangka_jalur(C):
    """Kerangka minim-putar sepanjang jalur: (tangen, acuan) per titik; acuan awal = atas."""
    tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    X = [np.array([0, 1., 0])]
    for i in range(1, len(C)):
        x = X[-1] - (X[-1] @ tg[i]) * tg[i]; X.append(x / np.linalg.norm(x))
    return tg, np.array(X)


def proyeksi(C, P):
    """Titik terdekat pada jalur C untuk tiap P: (indeks segmen, t, jarak sepanjang jalur)."""
    A, B = C[:-1], C[1:]; AB = B - A; L2 = (AB * AB).sum(1)
    best = np.full(len(P), np.inf); j = np.zeros(len(P), int); tt = np.zeros(len(P))
    for i in range(len(A)):
        r = P - A[i]; t = np.clip((r @ AB[i]) / L2[i], 0, 1)
        d2 = ((r - t[:, None] * AB[i]) ** 2).sum(1)
        m = d2 < best; best[m] = d2[m]; j[m] = i; tt[m] = t[m]
    Ls = np.r_[0, np.cumsum(np.sqrt(L2))]
    return j, tt, Ls[j] + tt * np.sqrt(L2)[j], Ls[-1]


def buat():
    m = ModelTumbuhan('Kaktus', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('batang_1', 'akar', (0, 0, 0))
    m.tulang('batang_2', 'batang_1', (0, .6, 0))
    m.tulang('pucuk', 'batang_2', (0, 1.2, 0))
    m.tulang('lengan_kanan_1', 'batang_2', (-.15, .7, 0))
    m.tulang('lengan_kanan_2', 'lengan_kanan_1', (-.45 + R_SIKU, .7, 0))
    m.tulang('lengan_kiri_1', 'batang_2', (.15, .9, 0))
    m.tulang('lengan_kiri_2', 'lengan_kiri_1', (.45 - R_SIKU, .9, 0))
    m.tulang('bunga', 'pucuk', (0, Y_BUNGA, 0))
    for k in range(8): m.tulang('kelopak_%d' % (k + 1), 'bunga', (0, Y_BUNGA, 0))
    # gundukan pasir (bawah rata di y = 0)
    # (pasir dibuat sebagai bagian kaku pada tulang akar; batang tertanam di dalamnya)
    pasir = Bagian(BAHAN, res=.012, segitiga=2500); pasir.perhalus = 1
    pasir.tambah(elips((0, 0, 0), (.45, .08, .45)), None, 'pasir', k=.01)
    pasir.kurang(kotak((0, -.5, 0), (2, 1, 2), .001), k=.006)
    # rusuk tegak sebagai bentuk halus (lekuk kosinus kecil, normal dari gradien -> bayangan mulus)
    N_B, A_B, N_L, A_L = 14, .011, 10, .0075
    def rusuk_batang(P):
        th = np.arctan2(P[:, 2], P[:, 0])
        f = ss(np.clip((P[:, 1] - .1) / .14, 0, 1)) * ss(np.clip((1.47 - P[:, 1]) / .16, 0, 1))
        return A_B * (1 - np.cos(N_B * th)) / 2 * f
    def sumbu_lengan(C):
        tg, X = kerangka_jalur(C)
        def fn(P):
            j, t, s, Ltot = proyeksi(C, P)
            c = C[j] + (C[j + 1] - C[j]) * t[:, None]
            x = X[j]; y = np.cross(tg[j], x); r = P - c
            return np.arctan2((r * y).sum(1), (r * x).sum(1)), s, Ltot + .086 - s
        return fn
    def rusuk_lengan(fn):
        def f(P):
            th, s, sisa = fn(P)
            return A_L * (1 - np.cos(N_L * th)) / 2 * ss(np.clip((s - .1) / .1, 0, 1)) * ss(np.clip(sisa / .12, 0, 1))
        return f
    def berusuk(b, fr):
        return Bentuk(lambda P: b.d(P) + fr(P), b.lo, b.hi)
    # batang utama: menyatu lembut dengan pasir, puncak membulat
    m.tambah(berusuk(kapsul((0, -.04, 0), (0, .6, 0), .178, .17), rusuk_batang), 'batang_1', 'kaktus', k=0, lentur=.12)
    m.tambah(berusuk(kapsul((0, .6, 0), (0, 1.2, 0), .17, .163), rusuk_batang), 'batang_2', 'kaktus', k=0, lentur=.12)
    m.tambah(berusuk(kapsul((0, 1.2, 0), (0, 1.455, 0), .163, .155), rusuk_batang), 'pucuk', 'kaktus', k=0, lentur=.1)
    # kuncup bunga hijau + putik kuning (bagian permukaan yang sama)
    m.tambah(elips((0, Y_BUNGA - .03, 0), (.04, .034, .04)), 'bunga', 'kaktus', k=.03, lentur=.03)
    m.tambah(elips((0, Y_BUNGA + .01, 0), (.022, .016, .022)), 'bunga', 'kaktus', k=.008, lentur=.02)
    m.cat(daerah(lambda P: np.maximum(np.linalg.norm(P - (0, Y_BUNGA + .01, 0), axis=1) - .03, Y_BUNGA + .012 - P[:, 1]),
                 (-.04, Y_BUNGA, -.04), (.04, Y_BUNGA + .04, .04)), 'putik')
    # lengan dengan siku melengkung
    SUMBU = {}
    for s, y0, puncak, b1, b2 in ((-1, .7, 1.24, 'lengan_kanan_1', 'lengan_kanan_2'), (1, .9, 1.44, 'lengan_kiri_1', 'lengan_kiri_2')):
        C = jalur_lengan(s, y0, puncak); SUMBU[s] = sumbu_lengan(C); fr = rusuk_lengan(SUMBU[s])
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        lsiku = np.linalg.norm(C - np.array([s * (.45 - R_SIKU), y0, 0]), axis=1).argmin()
        r = np.interp(L, [0, L[-1]], [.09, .082])
        for i in range(len(C) - 1):
            tl = b1 if i < lsiku + 4 else b2
            m.tambah(berusuk(kapsul(C[i], C[i + 1], r[i], r[i + 1]), fr), tl, 'kaktus', k=(.07 if i == 0 else 0), lentur=.07)
    # ---- cat: titik duri krem di puncak rusuk, kerikil di pasir
    def titik(th, s, n, jarak, r0, fade):
        per = 2 * np.pi / n; u = th / per; k = np.round(u)
        v = (s + (k % 2) * jarak / 2) / jarak
        rl = .17 if n == N_B else .086
        return np.hypot((u - k) * per * rl, (v - np.round(v)) * jarak) - r0 * fade
    def duri_batang(P):
        th = np.arctan2(P[:, 2], P[:, 0])
        f = ss(np.clip((P[:, 1] - .14) / .1, 0, 1)) * ss(np.clip((1.45 - P[:, 1]) / .1, 0, 1))
        return np.maximum(titik(th, P[:, 1], N_B, .1, .011, f), np.hypot(P[:, 0], P[:, 2]) - .2)
    m.cat(daerah(duri_batang, (-.25, .05, -.25), (.25, 1.65, .25)), 'duri')
    for s in (-1, 1):
        def duri_lengan(P, s=s):
            th, ss_, sisa = SUMBU[s](P)
            f = ss(np.clip((ss_ - .16) / .08, 0, 1)) * ss(np.clip((sisa - .04) / .08, 0, 1))
            return np.maximum.reduce([titik(th, ss_, N_L, .09, .0095, f), .2 - s * P[:, 0], .5 - P[:, 1], P[:, 1] - 1.5])
        m.cat(daerah(duri_lengan, (min(0, s * .6), .55, -.15), (max(0, s * .6), 1.5, .15)), 'duri')
    rng = np.random.RandomState(5)
    for _ in range(14):
        a = rng.uniform(0, 2 * np.pi); rr = rng.uniform(.24, .4)
        c = np.array([np.cos(a) * rr, .08 * np.sqrt(max(1 - (rr / .45) ** 2, 0)), np.sin(a) * rr])
        pasir.cat(elips(c, (.016, .02, .013), roty(a)), 'kerikil')
    m.pasang(pasir, 'akar')
    # kelopak: lembar tipis kaku pada tulangnya, mekar ke luar (pose ikat = mekar)
    for k in range(8):
        th = 2 * np.pi * k / 8
        rad = np.array([np.cos(th), 0, np.sin(th)]); tan_ = np.array([-np.sin(th), 0, np.cos(th)])
        up = np.array([0, 1., 0]); a = .22                              # kelopak terangkat 13 derajat
        ax = rad * np.cos(a) + up * np.sin(a); nr = np.cross(ax, tan_)
        b = Bagian(BAHAN, res=.0011, segitiga=500); b.perhalus = 0
        c = np.array([0, Y_BUNGA + .006, 0]) + ax * .044
        b.tambah(elips(c, (.015, .0036, .036), np.stack([tan_, nr, ax], 1)), None, 'kelopak', k=.002)
        m.pasang(b, 'kelopak_%d' % (k + 1))
    m.perhalus = 0
    return m


def kelopak(o, buka):
    """buka = 1 (mekar, pose Diam) .. 0 (kuncup). Kelopak berputar ke atas pada sumbu tangennya."""
    for k in range(8):
        th = 2 * np.pi * k / 8
        tan_ = np.array([-np.sin(th), 0, np.cos(th)])
        R = AA(tan_, 1.15 * (1 - buka))
        nm = 'kelopak_%d' % (k + 1)
        o[nm] = o[nm] @ R if nm in o else R
    return o


def klip():
    def diam(t, D=4.0):
        o = gabung({'batang_2': (.003 * gel(t, D), 0, .006 * gel(t, D, 1, 1.2)), 'pucuk': (0, 0, .006 * gel(t, D, 1, .6)),
                    'lengan_kiri_2': (0, 0, .01 * gel(t, D, 1, .3)), 'lengan_kanan_2': (0, 0, .01 * gel(t, D, 1, 2.0)),
                    'bunga': (.014 * gel(t, D, 1, .4), 0, .014 * gel(t, D, 1, 1.9))})
        return o

    def angin(t, D=2.0):
        ang = {'batang_2': (.008 * gel(t, D, 1, .3), 0, -.03 + .02 * gel(t, D, 1, 0)),
               'pucuk': (0, 0, -.04 + .03 * gel(t, D, 1, -.5)),
               'lengan_kanan_1': (0, 0, .02 * gel(t, D, 1, .4)), 'lengan_kanan_2': (0, 0, -.02 + .035 * gel(t, D, 1, -.3)),
               'lengan_kiri_1': (0, 0, .02 * gel(t, D, 1, .2)), 'lengan_kiri_2': (0, 0, -.02 + .04 * gel(t, D, 1, -.4)),
               'bunga': (.05 * gel(t, D, 1, 1.0), 0, -.03 + .05 * gel(t, D, 1, -.9))}
        o = gabung(ang)
        for k in range(8):                       # kelopak bergetar ditiup angin
            th = 2 * np.pi * k / 8; tan_ = np.array([-np.sin(th), 0, np.cos(th)])
            o['kelopak_%d' % (k + 1)] = AA(tan_, .13 * gel(t, D, 2, k * .8))
        return o

    def mekar(t, D=3.0):
        buka = ss(np.clip((t - .3) / 1.7, 0, 1))
        o = gabung({'bunga': (0, 0, .03 * np.sin(np.pi * buka) * amplop(t, D, .3, .6))})
        return kelopak(o, buka)
    return [('Diam', 4.0, diam, True), ('Angin', 2.0, angin, True), ('Mekar', 3.0, mekar, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kaktus.glb'), m, klip(), res=.0185, segitiga=10 ** 7,
                    info={'nama': 'Kaktus', 'versi': '2.0', 'kategori': 'tanaman'}))
