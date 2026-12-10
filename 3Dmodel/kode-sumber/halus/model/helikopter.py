"""Helikopter v2.0 (halus) - BENDA: badan mulus (kabin, hidung kaca, punggung mesin, ekor panjang, sirip, kaki seluncur),
baling-baling utama (3 bilah) dan baling-baling ekor (3 bilah) sebagai Bagian pada tulangnya sendiri, berporos pada tiang dan as.
Tulang: akar, rotor, rotor_ekor.
Klip: Diam (mesin menyala pelan, baling-baling berputar lambat), Terbang (melayang, baling-baling cepat),
Lepas Landas (baling-baling memutar cepat, naik, melayang, lalu mendarat kembali ke pose Diam).
Jalankan: python3 helikopter.py [folder]"""
import sys, os, numpy as np
sys.path.insert(0, '/home/claude/thb/3Dmodel/kode-sumber/halus')
from halus import *

BAHAN = {'badan': mat('#e2553a', .42), 'garis': mat('#fff1d0', .5), 'kaca': mat('#2d4f68', .12, .15),
         'kilau': mat('#a9d6ea', .2), 'rangka': mat('#4b5058', .5, .3), 'logam': mat('#aeb6bf', .3, .8),
         'bilah': mat('#30353c', .45), 'ujung': mat('#ffcf33', .45), 'lampu': mat('#fff6c2', .3, 0, '#fff6c2'),
         'merah': mat('#d92d2d', .35), 'knalpot': mat('#2b2f35', .5, .4)}

POROS = np.array([0, 1.27, -.05])           # tiang baling-baling utama
EKOR = np.array([.085, 1.07, -1.9])         # as baling-baling ekor
RBL = 1.22                                  # panjang bilah utama (dari poros)
RBE = .27                                   # panjang bilah ekor


def buat():
    m = Model('Helikopter', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('rotor', 'akar', POROS)
    m.tulang('rotor_ekor', 'akar', EKOR)
    # kabin dan hidung kaca
    m.tambah(elips((0, .7, .08), (.37, .34, .66)), 'akar', 'badan', k=.1, lentur=.01)
    m.tambah(elips((0, .64, .52), (.31, .27, .43)), 'akar', 'badan', k=.1, lentur=.01)
    m.tambah(elips((0, .5, .0), (.31, .17, .72)), 'akar', 'badan', k=.1, lentur=.01)                 # perut
    # punggung mesin dan tiang
    m.tambah(elips((0, 1.0, -.4), (.26, .2, .5)), 'akar', 'badan', k=.12, lentur=.01)
    m.tambah(silinder((0, 1.0, -.05), (0, POROS[1] - .03, -.05), .045, .01), 'akar', 'logam', k=.02, lentur=.01)
    m.tambah(silinder((0, 1.1, -.05), (0, 1.17, -.05), .085, .02), 'akar', 'rangka', k=.02, lentur=.01)
    # knalpot kecil di belakang mesin
    m.tambah(kapsul((.11, 1.07, -.74), (.11, 1.1, -.98), .038, .03), 'akar', 'knalpot', k=.02, lentur=.01)
    # ekor panjang, sirip tegak, sirip datar
    m.tambah(kapsul((0, .9, -.65), (0, .98, -1.78), .17, .055), 'akar', 'badan', k=.14, lentur=.01)
    m.tambah(elips((0, 1.14, -1.86), (.024, .25, .17), rotx(-.22)), 'akar', 'badan', k=.045, lentur=.01)
    m.tambah(elips((0, .99, -1.62), (.31, .026, .1)), 'akar', 'badan', k=.05, lentur=.01)
    # as baling-baling ekor
    m.tambah(silinder((.02, EKOR[1], EKOR[2]), (EKOR[0] + .01, EKOR[1], EKOR[2]), .02, .006), 'akar', 'logam', k=.02, lentur=.01)
    # kaki seluncur (skid) dan penopang
    for s in (-1, 1):
        x = s * .31
        pts = [(x, .03, -.62), (x, .03, .55), (x, .065, .74), (x, .17, .86)]
        m.tambah(tabung_jalur(pts, .03), 'akar', 'rangka', k=.02, lentur=.01)
        for z in (.38, -.22):
            m.tambah(kapsul((x, .04, z), (s * .2, .5, z), .026, .022), 'akar', 'rangka', k=.025, lentur=.01)
    m.kurang(kotak((0, -.1, 0), (6, .2, 6), .001), k=.004)       # dasar rata
    # ---- cat
    def kotak2(u, v, cu, cv, hu, hv, r):                 # jendela persegi membulat pada bidang (u, v)
        q0 = np.abs(u - cu) - (hu - r); q1 = np.abs(v - cv) - (hv - r)
        return np.hypot(np.maximum(q0, 0), np.maximum(q1, 0)) + np.minimum(np.maximum(q0, q1), 0) - r
    def kaca(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        depan = np.maximum(kotak2(x, y, 0, .75, .235, .105, .06), .43 - z)
        pintu = np.maximum(kotak2(z, y, .15, .76, .2, .115, .06), .15 - np.abs(x))
        belak = np.maximum(kotak2(z, y, -.3, .76, .085, .1, .05), .15 - np.abs(x))
        return np.minimum(np.minimum(depan, pintu), belak)
    m.cat(daerah(kaca, (-.6, .4, -.5), (.6, 1.1, 1.0)), 'kaca')
    # kilau jendela depan (bercak halus)
    m.cat(elips((.12, .84, .76), (.06, .02, .06), rotz(-.3)), 'kilau')
    # pita krem sepanjang badan, cincin kuning di ekor, ujung sirip merah
    m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 1] - .53) - .04, P[:, 2] - .78, -.8 - P[:, 2]]),
                 (-.6, .4, -.9), (.6, .65, .9)), 'garis')
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 2] + 1.36) - .05, .7 - P[:, 1]), (-.4, .6, -1.5), (.4, 1.2, -1.2)), 'ujung')
    m.cat(daerah(lambda P: 1.25 - P[:, 1], (-.1, 1.1, -2.1), (.1, 1.5, -1.5)), 'merah')
    m.cat(elips((0, .55, .93), (.07, .05, .08)), 'lampu')
    m.sisi_maks = .13; m.perhalus = 1
    return m


class BilahPlat(Bagian):
    """Bilah baling-baling dengan mesh buatan sendiri: penampang kotak membulat (superelips), ujung membulat, normal halus."""
    def __init__(s, mats, pusat, u, w, t, r0, r1, hw, ht, mulai_ujung=None, mt='bilah', mu='ujung', M=24):
        super().__init__(mats)
        s.pusat, s.u, s.w, s.t, s.r0, s.r1, s.hw, s.ht, s.mulai, s.mt, s.mu, s.M = pusat, u, w, t, r0, r1, hw, ht, mulai_ujung, mt, mu, M
    def mesh(s, res=None, segitiga=None):
        st = [(r, 1.0, 1.0) for r in np.linspace(s.r0, s.r1 - s.hw, 24)]
        for ph in np.linspace(0, np.pi / 2, 10)[1:-1]: st.append((s.r1 - s.hw + s.hw * np.sin(ph), np.cos(ph), np.cos(ph) ** .8))
        th = 2 * np.pi * np.arange(s.M) / s.M
        ex = lambda q: np.sign(q) * np.abs(q) ** .5
        px, py = ex(np.cos(th)), ex(np.sin(th))
        V = []; rc = []
        for (r, fw, ft) in st:
            c = s.pusat + s.u * r
            for j in range(s.M): V.append(c + s.w * (s.hw * fw * px[j]) + s.t * (s.ht * ft * py[j]))
            rc.append(c)
        n = len(st); apex = len(V); V.append(s.pusat + s.u * s.r1); rc.append(s.pusat + s.u * s.r1)
        root = len(V); V.append(s.pusat + s.u * s.r0)
        F = []; lab = []
        mt, mu = s.matidx[s.mt], s.matidx[s.mu]
        for i in range(n - 1):
            rm = (st[i][0] + st[i + 1][0]) / 2; L = mu if (s.mulai is not None and rm >= s.mulai) else mt
            for j in range(s.M):
                a0, a1 = i * s.M + j, i * s.M + (j + 1) % s.M; b0, b1 = a0 + s.M, a1 + s.M
                F += [[a0, a1, b1], [a0, b1, b0]]; lab += [L, L]
        for j in range(s.M):
            a0, a1 = (n - 1) * s.M + j, (n - 1) * s.M + (j + 1) % s.M
            F.append([a0, a1, apex]); lab.append(mu if s.mulai is not None else mt)
            F.append([root, (j + 1) % s.M, j]); lab.append(mt)
        V = np.array(V); F = np.array(F, np.int64); lab = np.array(lab)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        ctr = V[F].mean(1); lp = np.clip((ctr - s.pusat) @ s.u, s.r0, s.r1); keluar = ctr - (s.pusat + lp[:, None] * s.u)
        flip = (fn * keluar).sum(1) < 0
        F[flip] = F[flip][:, ::-1]
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        N = np.zeros_like(V)
        for i in range(3): np.add.at(N, F[:, i], fn)
        N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        return V, F, N, lab


def bilah_utama():
    """Daftar Bagian: pusat rotor + 3 bilah (mesh buatan sendiri)."""
    h = Bagian(BAHAN, res=.0012, segitiga=1500); h.perhalus = 0
    h.tambah(silinder(POROS + (0, -.035, 0), POROS + (0, .035, 0), .075, .02), None, 'rangka', k=.01)
    h.tambah(silinder(POROS + (0, .03, 0), POROS + (0, .052, 0), .035, .008), None, 'logam', k=.01)
    out = [h]
    for i in range(3):
        a = 2 * np.pi * i / 3
        u = np.array([np.cos(a), 0, -np.sin(a)]); w = np.array([np.sin(a), 0, np.cos(a)])
        out.append(BilahPlat(BAHAN, POROS + (0, .005, 0), u, w, np.array([0, 1., 0]), .07, RBL, .065, .0095, RBL - .22))
    return out


def bilah_ekor():
    h = Bagian(BAHAN, res=.0012, segitiga=1500); h.perhalus = 0
    h.tambah(silinder(EKOR + (-.01, 0, 0), EKOR + (.03, 0, 0), .028, .008), None, 'rangka', k=.006)
    h.tambah(silinder(EKOR + (.02, 0, 0), EKOR + (.04, 0, 0), .014, .005), None, 'logam', k=.004)
    out = [h]
    for i in range(3):
        a = 2 * np.pi * i / 3
        u = np.array([0, np.cos(a), np.sin(a)]); w = np.array([0, -np.sin(a), np.cos(a)])
        out.append(BilahPlat(BAHAN, EKOR + (.03, 0, 0), u, w, np.array([1., 0, 0]), .02, RBE, .028, .0065, None, M=16))
    return out


def klip(m):
    SK = lambda t: gabung({'akar': (0, 0, 0)})
    # Diam: mesin menyala pelan - bilah utama 1 putaran per 6 dtk, bilah ekor 3 putaran, badan bergetar halus
    def diam(t, D=6.0):
        ang = 2 * np.pi * t / D
        return gabung({'rotor': (0, -ang, 0), 'rotor_ekor': (3 * ang, 0, 0),
                       'akar': (.003 * gel(t, D, 6), 0, .003 * gel(t, D, 9))})
    # Terbang: melayang rendah, bilah berputar cepat, badan sedikit menunduk dan bergoyang lembut
    def terbang(t, D=2.4):
        ang = 2 * np.pi * 4 * t / D
        return gabung({'rotor': (0, -ang, 0), 'rotor_ekor': (6 * ang / 4 * 1.0, 0, 0),
                       'akar': (.05 + .012 * gel(t, D, 1, .6), .0, .02 * gel(t, D, 1, 1.5), .02 * gel(t, D, 1, 2.0), .45 + .04 * gel(t, D, 1), .03 * gel(t, D, 1, .4))})
    # Lepas landas: bilah dipercepat, naik sambil maju, melayang, lalu turun dan mendarat; berakhir persis di pose Diam
    def lepas(t, D=9.0):
        f = float(ss(t / D)); ang = 2 * np.pi * 12 * f
        naik = kunci(t, [(0, 0), (1.5, 0), (4.0, 1.15), (5.4, 1.15), (8.0, 0), (D, 0)])
        maju = kunci(t, [(0, 0), (1.5, 0), (4.0, .45), (5.4, .45), (8.0, 0), (D, 0)])
        tunduk = kunci(t, [(0, 0), (1.5, 0), (3.0, .08), (4.3, .02), (5.6, 0), (6.8, -.05), (8.0, 0), (D, 0)])
        env = float(ss((t - 3.6) / 1.0) * ss((6.4 - t) / 1.0))
        bob = .035 * env * gel(t, 2.2, 1) * 1.0
        goyang = .022 * env * gel(t, 3.0, 1, .5)
        return gabung({'rotor': (0, -ang, 0), 'rotor_ekor': (1.5 * ang, 0, 0),
                       'akar': (tunduk, 0, goyang, 0, naik + bob, maju)})
    return [('Diam', 6.0, diam, True), ('Terbang', 2.4, terbang, True), ('Lepas Landas', 9.0, lepas, False)]


def rakit(m):
    for bg in bilah_utama(): m.pasang(bg, 'rotor')
    for bg in bilah_ekor(): m.pasang(bg, 'rotor_ekor')
    return m


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = rakit(buat())
    print(tulis_glb(os.path.join(out, 'helikopter.glb'), m, klip(m), res=.0065, segitiga=7500, fps=30,
                    info={'nama': 'Helikopter', 'versi': '2.0', 'kategori': 'benda'}))
