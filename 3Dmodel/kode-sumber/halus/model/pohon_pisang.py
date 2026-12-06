"""Pohon pisang v2.0 (halus): batang semu hijau yang meruncing dan melebar mulus di pangkal, 7 daun
lebar yang melengkung (tangkai daun dilebur ke puncak batang, helai daun tipis dua sisi dengan tulang
daun di tengah), dan setandan pisang: tangkai melengkung, 4 sisir pisang hijau-kuning yang melengkung
ke atas, dan jantung pisang ungu di ujungnya.
Tulang lama tetap: akar, batang_1-3, pucuk, daun_1-7, tandan.
Klip: Diam, Angin, Buah_Jatuh (tandan bergoyang, lalu jatuh dan rebah di tanah).
python3 pohon_pisang.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan, kurva_buka, pita_mesh, tabung_mesh, elips_mesh

BAHAN = {'batang': mat('#86a54f', .7), 'daun': mat('#4e9a3a', .6), 'pisang': mat('#b5ce40', .5),
         'jantung': mat('#7a1f3a', .55), 'tangkai': mat('#6d8a3a', .7)}
BAHAN['daun']['dua_sisi'] = True
UP = np.array([0, 1., 0])
C0 = np.array([0, 2.55, 0])            # pusat puncak batang (pangkal daun)
ND = 7
T0 = np.array([0, 2.3, .5])            # pangkal tandan (titik putus saat jatuh)


def arah_daun(i):
    a = 2 * np.pi * i / ND - .25
    return np.array([np.cos(a), 0, np.sin(a)])


def jalur_daun(i):
    d = arah_daun(i)
    muda = i in (2, 5)                    # dua daun muda lebih tegak
    h, v = (.7, 1.35) if muda else (1.0, 1.0)
    pet = [C0 + d * .03 - UP * .05, C0 + d * .16 * h + UP * .22 * v, C0 + d * .32 * h + UP * .42 * v]
    blade = [pet[-1], C0 + d * .75 * h + UP * .62 * v, C0 + d * 1.25 * h + UP * .6 * v,
             C0 + d * 1.7 * h + UP * (.36 * v + (.25 if muda else 0)), C0 + d * 2.0 * h + UP * (.02 + (.45 if muda else 0))]
    return pet, blade


def buat():
    m = ModelTumbuhan('Pohon pisang', BAHAN)
    m.tepi = .08
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('batang_1', 'akar', (0, 0, 0))
    m.tulang('batang_2', 'batang_1', (0, .9, 0))
    m.tulang('batang_3', 'batang_2', (0, 1.8, 0))
    m.tulang('pucuk', 'batang_3', (0, 2.5, 0))
    for i in range(ND): m.tulang('daun_%d' % (i + 1), 'pucuk', tuple(C0 + UP * (.0 + .03 * (i % 3))))
    m.tulang('tandan', 'pucuk', tuple(T0))

    # batang semu: meruncing, pangkal melebar, puncak membulat
    P = kurva_buka([(0, -.08, 0), (0, .3, 0), (0, .9, 0), (0, 1.8, 0), (0, 2.55, 0)], 6)
    r = lambda y: .175 - .045 * np.clip(y / 2.55, 0, 1) + .075 * np.exp(-max(y, 0) / .28)
    for j in range(len(P) - 1):
        y = (P[j][1] + P[j + 1][1]) / 2
        tl = 'batang_1' if y < .9 else ('batang_2' if y < 1.8 else ('batang_3' if y < 2.5 else 'pucuk'))
        m.tambah(kapsul(P[j], P[j + 1], r(P[j][1]), r(P[j + 1][1])), tl, 'batang', k=0, lentur=.3)
    m.kurang(kotak((0, -.5, 0), (3, 1, 3), .001), k=.025)
    m.tambah(kapsul((0, 2.42, 0), (0, 2.72, 0), .135, .06), 'pucuk', 'batang', k=.06, lentur=.15)   # puncak meruncing ke kumpulan tangkai
    # tangkai daun: dilebur mulus ke puncak batang
    for i in range(ND):
        pet, _ = jalur_daun(i); b = 'daun_%d' % (i + 1)
        Q = kurva_buka(pet, 3)
        for j in range(len(Q) - 1):
            ra = .045 - .025 * j / (len(Q) - 1); rb = .045 - .025 * (j + 1) / (len(Q) - 1)
            m.tambah(kapsul(Q[j], Q[j + 1], ra, rb), b, 'batang', k=.06 if j == 0 else 0, lentur=.12)
    # tangkai tandan bagian atas (tetap di batang): dari puncak batang melengkung ke depan
    Q = kurva_buka([C0 + (0, -.08, .1), C0 + (0, -.02, .3), T0 + (0, .1, 0), T0], 3)
    for j in range(len(Q) - 1):
        m.tambah(kapsul(Q[j], Q[j + 1], .03, .028), 'pucuk', 'batang', k=.06 if j == 0 else 0, lentur=.1)

    # helai daun: lembar tipis dua sisi + tulang daun
    for i in range(ND):
        pet, blade = jalur_daun(i); b = 'daun_%d' % (i + 1); d = arah_daun(i)
        sp = np.cross(d, UP)
        V, F, Nn, u = pita_mesh(blade, [.03, .22, .25, .19, .015], sp, lekuk=.18, n=8, nx=9)
        m.tambah_mesh(V, F, Nn, 'daun', b)
        C = kurva_buka(blade, 8)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        V, F, Nn, u = tabung_mesh(C, np.interp(L / L[-1], [0, 1], [.02, .004]), na=6)
        m.tambah_mesh(V, F, Nn, 'tangkai', b)

    # tandan (ikut tulang tandan): tangkai bawah, 4 sisir pisang, jantung
    S = kurva_buka([T0, T0 + (0, -.25, .02), T0 + (0, -.55, .02), T0 + (0, -.82, 0)], 6)
    V, F, Nn, u = tabung_mesh(S, .026, na=8)
    m.tambah_mesh(V, F, Nn, 'batang', 'tandan')
    global TANDAN_V
    TANDAN_V = [V]
    for h in range(4):
        y = -.1 - .16 * h; c = T0 + (0, y, .015)
        for q in range(9):
            a = 2 * np.pi * q / 9 + h * .35; rd = np.array([np.cos(a), 0, np.sin(a)])
            s = 1 - .1 * h
            ctrl = [c + rd * .02, c + rd * .08 * s - UP * .015, c + rd * .13 * s + UP * .03, c + rd * .15 * s + UP * .1 * s]
            Cf = kurva_buka(ctrl, 5)
            Lf = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Cf, axis=0), axis=1))]
            V, F, Nn, u = tabung_mesh(Cf, np.interp(Lf / Lf[-1], [0, .15, .5, .85, 1], [.01, .02, .023, .018, .007]), na=8)
            m.tambah_mesh(V, F, Nn, 'pisang', 'tandan'); TANDAN_V.append(V)
    J = kurva_buka([T0 + (0, -.8, 0), T0 + (0, -.9, .01), T0 + (0, -1.02, .02), T0 + (0, -1.12, .025)], 5)
    Lj = np.r_[0, np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))]
    V, F, Nn, u = tabung_mesh(J, np.interp(Lj / Lj[-1], [0, .25, .5, .8, 1], [.03, .065, .07, .045, .012]), na=12)
    m.tambah_mesh(V, F, Nn, 'jantung', 'tandan'); TANDAN_V.append(V)
    m.perhalus = 0; m.rapikan = 25; m.rapikan_cos = .3
    return m


SUDUT_REBAH = np.radians(80)
B_LOKAL = np.array([0, -1.12, .03])     # ujung jantung (titik tumpu saat rebah), relatif pangkal tandan


def pose_tandan(jt, rb, tumpu=None):
    """jt = 0..1 jatuh tegak sampai ujung jantung menyentuh tanah; rb = 0..1 rebah ke depan (+Z)
    berporos di ujung jantung; tumpu = geser akhir agar titik terendah tepat di tanah."""
    turun = T0[1] + B_LOKAL[1]
    M = Tm(0, -turun * jt, 0) @ Tm(*B_LOKAL) @ E(SUDUT_REBAH * rb, 0, 0) @ Tm(*(-B_LOKAL))
    if tumpu is not None: M = Tm(0, tumpu * rb, 0) @ M
    return M


def tumpu_akhir():
    V = np.vstack(TANDAN_V) - T0
    M = pose_tandan(1, 1)
    y = (V @ M[:3, :3].T + M[:3, 3])[:, 1] + T0[1]
    return -y.min() + .002


def klip():
    tumpu = tumpu_akhir()

    def dasar(t, D, kuat):
        o = {'batang_2': (.004 * kuat * gel(t, D, 1, .4), 0, .006 * kuat * gel(t, D, 1)),
             'batang_3': (.005 * kuat * gel(t, D, 1, .9), 0, .008 * kuat * gel(t, D, 1, -.5)),
             'pucuk': (.006 * kuat * gel(t, D, 1, 1.4), 0, .01 * kuat * gel(t, D, 1, -1))}
        return gabung(o)

    def daun(t, D, kuat, angin):
        out = {}
        for i in range(ND):
            d = arah_daun(i); ax = np.cross(d, UP)
            ph = i * 2.1
            angkat = kuat * .05 * gel(t, D, 1, ph) - angin * (.08 * d[0] + .04)
            out['daun_%d' % (i + 1)] = AA(ax, angkat + angin * .07 * gel(t, D, 2, ph + .7)) @ AA(d, kuat * .05 * gel(t, D, 1, ph + 1.5) + angin * .1 * gel(t, D, 2, ph))
        return out

    def diam(t, D=4.0):
        o = dasar(t, D, 1); o.update(daun(t, D, .6, 0)); o['tandan'] = O(.02 * gel(t, D, 1, 2.2), 0, .015 * gel(t, D, 1, 1)); return o

    def angin(t, D=2.0):
        o = dasar(t, D, 2.5); o.update(daun(t, D, 1.2, 1)); o['tandan'] = O(.05 * gel(t, D, 1, 2.2), 0, -.03 + .03 * gel(t, D, 1, 1)); return o

    def buah_jatuh(t, D=3.0):
        o = dasar(t, 3.0, 1); o.update(daun(t, 3.0, .6, 0))
        goyang = amplop(min(t, 1.0), 1.0, .3, .3) * .07 * np.sin(2 * np.pi * 3 * t)
        jt = np.clip((t - 1.0) / .5, 0, 1); jt = jt * jt                 # makin cepat seperti benda jatuh
        rb = ss(np.clip((t - 1.5) / .8, 0, 1)) ** 1.5                    # rebah ke depan setelah menyentuh tanah
        pantul = .025 * np.sin(np.pi * np.clip((t - 2.3) / .2, 0, 1))  # sedikit memantul saat rebah
        o['tandan'] = Tm(0, pantul, 0) @ pose_tandan(jt, rb, tumpu) @ E(goyang, 0, 0)
        return o
    return [('Diam', 4.0, diam, True), ('Angin', 2.0, angin, True), ('Buah_Jatuh', 3.0, buah_jatuh, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'pohon_pisang.glb'), m, klip(), res=.011, segitiga=18000,
                    info={'nama': 'Pohon pisang', 'versi': '2.0', 'kategori': 'tanaman'}))
