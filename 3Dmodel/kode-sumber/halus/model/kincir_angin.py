"""Kincir Angin v2.0 (halus): kincir angin bata gaya Belanda. Alas batu segi delapan, menara bata segi delapan
yang meruncing (pita batu = cat), ambang jendela, lubang pintu & jendela melengkung: satu permukaan mulus dengan
tepi membulat. Pintu kayu berengsel (tulang 'pintu', engsel terlihat) membuka ke luar. Topi (tulang 'atap'):
atap segi delapan, cincin putar kayu di atas menara, poros angin dengan bantalan. Baling-baling (tulang 'baling'):
hub, 4 lengan kayu, layar kain dengan kisi kayu.
Tulang (sama dengan model lama): akar, menara, pintu, atap, baling.
Klip (nama sama dengan model lama): Diam (topi & baling bergoyang pelan), Berputar (baling 1 putaran / 4 d),
Buka (pintu membuka lalu menutup).
python3 kincir_angin.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from bentuk_putar import Bubut, Superelips, Segi8, Kawat, Lempeng, garis_lengkung

BAHAN = {'bata': mat('#b55038', .8), 'atap': mat('#3f384b', .7), 'kayu': mat('#996938', .75),
         'layar': mat('#f3e8c8', .85), 'batu': mat('#8e8e95', .85), 'gelap': mat('#271919', .9),
         'kaca': mat('#7eb6e6', .2, .1)}

Y0, Y1 = .45, 4.0             # menara
A0, A1 = 1.42, .95            # apotema menara bawah/atas
YH = 4.4; ZH = 1.25           # sumbu baling
NK = np.array([[np.sin(k * np.pi / 4), np.cos(k * np.pi / 4)] for k in range(8)])   # normal sisi (satu sisi ke +Z)


def segi8(P, a, k=.05):
    """Jarak eksak (2D, bidang XZ) ke segi delapan apotema a dengan sudut membulat jari-jari k (satu sisi ke +Z)."""
    kx, ky, kz = -0.9238795325, 0.3826834323, 0.4142135623
    r = np.maximum(np.asarray(a, float) - k, 0)
    x = np.abs(P[:, 0]); y = np.abs(P[:, 2])
    w = np.minimum(kx * x + ky * y, 0); x = x - 2 * w * kx; y = y - 2 * w * ky
    w = np.minimum(-kx * x + ky * y, 0); x = x + 2 * w * kx; y = y - 2 * w * ky
    x = x - np.clip(x, -kz * r, kz * r); y = y - r
    return np.hypot(x, y) * np.sign(y) - k


def apot(y): return A0 + (A1 - A0) * np.clip((y - Y0) / (Y1 - Y0), 0, 1)
def muka(y): return apot(y)   # z sisi depan pada ketinggian y


def lengkung(x0, y0, y1, r):
    """Profil pintu/jendela melengkung (2D: x, y): persegi x<=r, y0..y1 + setengah lingkaran di atas."""
    def d(x, y):
        kotak_ = np.maximum(np.abs(x - x0) - r, np.maximum(y0 - y, y - y1))
        busur = np.maximum(np.hypot(x - x0, y - y1) - r, y1 - y)
        return np.minimum(kotak_, busur)
    return d


PINTU = lengkung(0, Y0, 1.45, .37); Z_PINTU = 1.18
JENDELA = lengkung(0, 2.48, 2.82, .2); Z_JENDELA = 1.0


AL = np.arctan((A0 - A1) / (Y1 - Y0))                      # kemiringan dinding menara
EX = np.array([1., 0, 0]); UP = np.array([0, np.cos(AL), -np.sin(AL)]); NR = np.array([0, np.sin(AL), np.cos(AL)])
RF = np.stack([EX, UP, NR], 1)                             # kerangka dinding depan (x, naik, keluar)


def di_dinding(O, fn, lo, hi):
    """Bentuk SDF fn(x, v, w) dalam kerangka dinding depan yang miring, berpusat di O."""
    O = np.asarray(O, float)
    def f(P):
        q = (P - O) @ RF
        return fn(q[:, 0], q[:, 1], q[:, 2])
    c = [O + RF @ np.array([x, v, w]) for x in (lo[0], hi[0]) for v in (lo[1], hi[1]) for w in (lo[2], hi[2])]
    return daerah(f, np.min(c, 0) - .02, np.max(c, 0) + .02)


def busur2(r, h):
    """Profil 2D (x, v) lengkung: lebar 2r, sisi tegak setinggi h, atap setengah lingkaran."""
    def d(x, v):
        return np.minimum(np.maximum(np.abs(x) - r, np.maximum(-v, v - h)), np.maximum(np.hypot(x, v - h) - r, (h - .1) - v))
    return d


def buat():
    m = Model('Kincir Angin', BAHAN)
    O_P = np.array([0, Y0, A0])                              # kaki pintu di dinding
    ENG = O_P + EX * -.355 + NR * .05                         # sumbu engsel pintu
    m.tulang('akar', None, (0, 0, 0)); m.tulang('menara', 'akar', (0, 0, 0))
    m.tulang('pintu', 'menara', tuple(ENG))
    m.tulang('atap', 'menara', (0, Y1, 0)); m.tulang('baling', 'atap', (0, YH, ZH))
    # ---- tangga batu depan (SDF, menyatu halus)
    m.tambah(kotak((0, .1, 1.72), (1.0, .2, .4), .05), 'akar', 'batu', k=.04, lentur=.2)
    m.tambah(kotak((0, .32, 1.6), (.9, .2, .2), .04), 'akar', 'batu', k=.03, lentur=.2)
    m.perhalus = 1
    # ---- alas batu segi delapan
    re = .05
    pr = [(0, 0, 0, 'batu'), (1, 0, 0, 'batu')]
    pr += [(1, -re * (1 - np.cos(f)), Y0 - re + re * np.sin(f), 'batu') for f in np.linspace(0, np.pi / 2, 6)]
    pr += [(.5, -re * .5, Y0, 'batu'), (0, 0, Y0, 'batu')]
    m.pasang(Segi8(BAHAN, pr, lambda y: 1.62, rc=.07), 'akar')
    # ---- menara bata meruncing dengan pita batu bawah & atas (sedikit menonjol)
    pr = [(1, 0, .40, 'batu'), (1, .025, .425, 'batu'), (1, .025, .60, 'batu'), (1, 0, .625, 'bata')]
    pr += [(1, 0, y, 'bata') for y in np.linspace(.9, 3.6, 4)]
    pr += [(1, 0, 3.80, 'batu'), (1, .03, 3.83, 'batu'), (1, .03, 3.97, 'batu'), (1, .015, 3.995, 'batu'),
           (.6, 0, 4.0, 'batu'), (0, 0, 4.0, 'batu')]
    m.pasang(Segi8(BAHAN, pr, apot, rc=.07, n_sisi=6), 'menara')
    # ---- pintu: ruang gelap, kusen kayu (pipa melengkung), daun pintu berengsel (semua di bidang dinding miring)
    def dunia(O, P2, w): return np.array([O + RF @ np.array([x, v, w]) for x, v in P2])
    m.pasang(Lempeng(BAHAN, 'gelap', garis_lengkung(.40, 1.0), O_P, RF, .005, .004), 'menara')
    ks = Kawat(BAHAN, 'kayu', .03, sisi=14)
    ks.tambah_jalur(dunia(O_P, garis_lengkung(.41, 1.0, n_busur=40, bawah=False), 0.0))
    m.pasang(ks, 'menara')
    m.pasang(Lempeng(BAHAN, 'kayu', garis_lengkung(.344, .98, n_busur=32), O_P + UP * .02, RF, .032, .016), 'pintu')
    for vg in (.25, 1.05):                                                                       # pelat engsel besi
        m.pasang(Superelips(BAHAN, 'gelap', O_P + RF @ np.array([-.24, vg, .05]), (.12, .025, .004), e=.2, R=RF, nu=20, nv=8), 'pintu')
        m.pasang(Bubut(BAHAN, [(0, -.07, 'gelap'), (.02, -.068, 'gelap'), (.023, -.06, 'gelap'), (.023, .06, 'gelap'),
                               (.02, .068, 'gelap'), (0, .07, 'gelap')], c=ENG + UP * vg, sumbu=UP, sisi=16), 'pintu')
    m.pasang(Superelips(BAHAN, 'gelap', O_P + RF @ np.array([.25, .62, .056]), (.03, .03, .012), e=1, R=RF, nu=16, nv=10), 'pintu')   # gagang
    # ---- jendela: kaca, kusen pipa, palang silang, ambang
    O_J = np.array([0, 2.45, apot(2.45)])
    m.pasang(Lempeng(BAHAN, 'kaca', garis_lengkung(.22, .38), O_J, RF, .004, .004), 'menara')
    kj = Kawat(BAHAN, 'kayu', .028, sisi=12)
    kj.tambah_jalur(dunia(O_J, garis_lengkung(.245, .38, n_busur=32, r_sudut=.03), 0.0), tutup=True)
    m.pasang(kj, 'menara')
    for c_, h_ in (((0, .31, .012), (.011, .31, .008)), ((0, .3, .012), (.225, .011, .008))):
        m.pasang(Superelips(BAHAN, 'kayu', O_J + RF @ np.array(c_), h_, e=.25, R=RF, nu=16, nv=8), 'menara')
    m.pasang(Superelips(BAHAN, 'kayu', O_J + RF @ np.array([0, -.045, .04]), (.32, .028, .075), e=.2, R=RF, nu=24, nv=10), 'menara')

    # ---- topi: cincin putar, atap segi delapan, poros + bantalan
    m.pasang(Bubut(BAHAN, [(.9, 3.93, 'kayu'), (1.06, 3.93, 'kayu'), (1.085, 3.945, 'kayu'), (1.095, 4.0, 'kayu'),
                           (1.085, 4.055, 'kayu'), (1.06, 4.07, 'kayu'), (.9, 4.07, 'kayu')], sisi=72), 'atap')
    A_at = lambda y: 1.12 * (5.3 - y) / 1.25
    pr = [(0, 0, 4.05, 'atap'), (.7, 0, 4.05, 'atap'), (1, -.02, 4.05, 'atap'), (1, -.005, 4.06, 'atap'), (1, 0, 4.075, 'atap')]
    pr += [(1, 0, y, 'atap') for y in np.linspace(4.2, 5.18, 4)] + [(.5, 0, 5.24, 'atap'), (0, 0, 5.27, 'atap')]
    m.pasang(Segi8(BAHAN, pr, A_at, rc=.03, n_sisi=4, n_sudut=5), 'atap')
    m.pasang(Bubut(BAHAN, [(0, 5.2, 'kayu'), (.03, 5.21, 'kayu'), (.03, 5.27, 'kayu')] +
                   [(.08 * np.sin(f), 5.33 - .08 * np.cos(f), 'kayu') for f in np.linspace(.4, np.pi, 10)], sisi=20), 'atap')
    m.pasang(Bubut(BAHAN, [(0, .2, 'kayu'), (.1, .2, 'kayu'), (.1, .74, 'kayu'), (.17, .75, 'kayu'), (.18, .78, 'kayu'),
                           (.18, .86, 'kayu'), (.17, .89, 'kayu'), (.1, .9, 'kayu'), (.1, 1.21, 'kayu'), (0, 1.21, 'kayu')],
                   c=(0, YH, 0), sumbu=(0, 0, 1), sisi=28), 'atap')

    # ---- baling-baling: hub, 4 lengan, layar + kisi
    m.pasang(Bubut(BAHAN, [(0, 1.18, 'kayu'), (.2, 1.18, 'kayu'), (.23, 1.21, 'kayu'), (.23, 1.36, 'kayu'),
                           (.2, 1.41, 'kayu'), (.12, 1.45, 'kayu'), (0, 1.465, 'kayu')],
                   c=(0, YH, 0), sumbu=(0, 0, 1), sisi=32), 'baling')
    H = np.array([0, YH, 0]); ez = np.array([0, 0, 1.])
    for i in range(4):
        a = np.pi / 2 * i
        u = np.array([np.cos(a), np.sin(a), 0]); v = np.cross(ez, u)
        R = np.stack([u, v, ez], 1)
        def blok(c_u, c_v, z, h, bahan, e=.12):
            m.pasang(Superelips(BAHAN, bahan, H + u * c_u + v * c_v + ez * z, h, e=e, R=R, nu=20, nv=10), 'baling')
        blok(1.72, 0, 1.30, (1.7, .06, .05), 'kayu')                                   # lengan
        blok(2.1, .45, 1.295, (1.15, .375, .012), 'layar', e=.08)                       # kain layar
        blok(2.1, .845, 1.31, (1.15, .025, .03), 'kayu')                                # rel luar
        for k in range(6):                                                              # kisi melintang
            blok(.98 + k * .45, .44, 1.32, (.022, .39, .02), 'kayu')
    return m


def klip(m=None):
    def diam(t):       # topi bergoyang pelan, baling bergoyang kecil (angin lemah)
        return gabung({'atap': (0, .04 * np.sin(2 * np.pi * t / 4), 0),
                       'baling': (0, 0, .06 * (1 - np.cos(2 * np.pi * t / 4)))})
    def putar(t):      # 1 putaran / 4 detik, searah jarum jam dari depan
        return gabung({'baling': (0, 0, -2 * np.pi * t / 4)})
    def buka(t):       # pintu membuka keluar, berhenti sejenak, lalu menutup lembut
        return gabung({'pintu': (0, -1.5 * amplop(t, 3.0, 1.1, 1.1), 0)}, kerangka={'pintu': RF})   # engsel miring ikut dinding
    return [('Diam', 4.0, diam, True), ('Berputar', 4.0, putar, True), ('Buka', 3.0, buka, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kincir_angin.glb'), m, klip(m), res=.008, segitiga=5000,
                    info={'nama': 'Kincir angin', 'versi': '2.0', 'kategori': 'benda'}))
