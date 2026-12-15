"""Pustakawan v2.0 (halus): pustakawan perempuan berambut panjang cokelat tua, kacamata berbingkai marun, kardigan kuning mustar
berlengan panjang dengan blus krem berleher V (cat), rok hijau tua sebetis, sabuk cokelat bergesper emas, sepatu datar cokelat.
Tali kartu pengenal merah dan kartu putih di dada = cat. Tumpukan tiga buku (biru, merah, hijau) di tangan kiri, satu buku jingga di tangan kanan.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Menata Buku (meraih rak tinggi sambil mendongak), Membaca (menekuk siku, memandang buku, membalik halaman).
python3 pustakawan.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(_d, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (garis kacamata, mata, mulut tetap tajam saat dilihat dari dekat)."""
    pusat = None; radius = .2; lanjut = 2
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl <= s.lanjut: return super()._perhalus_batas(V, F, N, res)
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c_ in s.cat_list:
            dc = c_['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c_['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        near &= (L > res * .5) & (np.linalg.norm(C - s.pusat, axis=1) < s.radius)
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#c98b63', 'rambut': '#3b2416', 'atas': '#d9a53a', 'bawah': '#2e5c4f', 'sepatu': '#6b4a35', 'sol': '#3d2c20',
           'kaos': '#f4efe3', 'bingkai': '#7b2d3b', 'tali': '#c4372f', 'kartu': '#fbfaf3', 'kancing': '#7a4e14', 'garis': '#b8862b',
           'sabuk': '#5b3a24', 'emas': '#e6bf4a', 'buku1': '#2f6db5', 'buku2': '#c8433b', 'buku3': '#3f9a5b', 'buku4': '#e68a2e',
           'kertas': '#fbf8ee', 'label': '#f4efe3'},
          {'sepatu': .5, 'rambut': .65, 'emas': .4, 'kertas': .8})
m = ModelWajah('Pustakawan', B)
c = tubuh(m, dict(tinggi_total=1.63, lengan='panjang', bawah='rok', rok_bawah=.5, rok_lebar=1.0, rambut='panjang', bahu_lebar=.92, perut=.95))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.perhalus = 2; m.lanjut = 1
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k
m.tambah_list[m.rok['prim']]['b'] = kerucut_elips(1.05 * k, .5 * k, (.17 * k, .112 * k), (.2 * k, .15 * k), .014 * k)   # pinggul rok sedikit lebih lebar: paha tidak menembus
m.tambah(kapsul(P(-.14, 1.388, -.01), P(.14, 1.388, -.01), .058 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)   # bahu: warna kardigan menang di leher

# ---- blus krem berleher V (cat) dengan kulit di dalam V, kancing kardigan, sabuk
def vleher(y0, y1, lebar):
    return daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - y0 * k) * lebar, y0 * k - Q[:, 1], Q[:, 1] - y1 * k, .02 * k - Q[:, 2]]),
                  P(-.25, y0 - .05, 0), P(.25, y1 + .05, .3))
m.cat(vleher(1.185, 1.47, .5), 'kaos')
m.cat(vleher(1.33, 1.47, .6), 'kulit')
m.cat(elips(P(0, 1.45, .06), np.array([.055, .07, .11]) * k), 'kulit')
m.cat(kotak(P(0, 1.1, .131), np.array([.006, .15, .08]) * k, .002 * k), 'garis')                      # belahan kardigan
for y in (1.085, 1.045):
    m.cat(elips(P(.0, y, .131), np.array([.0095, .0095, .06]) * k), 'kancing')
sabuk(m, c, y=1.03, lebar=.026, bahan='sabuk')
m.cat(kotak(P(0, 1.03, .124), np.array([.034, .03, .08]) * k, .004 * k), 'emas')                       # gesper

# ---- tali kartu pengenal + kartu (cat, tanpa tulisan)
def tali(Q):
    ds = []
    for s_ in (-1, 1):
        a = np.array([s_ * .05 * k, 1.455 * k]); b = np.array([s_ * .012 * k, 1.205 * k])
        ab = b - a; t = np.clip(((Q[:, :2] - a) @ ab) / (ab @ ab), 0, 1)
        ds.append(np.linalg.norm(Q[:, :2] - (a + t[:, None] * ab), axis=1) - .0075 * k)
    return np.where(Q[:, 2] > .035 * k, np.minimum(*ds), 1.0)
m.cat(daerah(tali, P(-.2, 1.1, 0), P(.2, 1.5, .3)), 'tali')
m.cat(kotak(P(0, 1.168, .13), np.array([.056, .076, .08]) * k, .005 * k), 'kartu')
m.cat(kotak(P(-.012, 1.178, .131), np.array([.022, .03, .08]) * k, .003 * k), 'bingkai')                # foto kecil
for i in range(2):
    m.cat(kotak(P(.014, 1.175 - .017 * i, .131), np.array([.022, .006, .08]) * k, .001 * k), 'garis')
# ---- kaus kaki tidak ada; sepatu datar cokelat
m.cat(daerah(lambda Q: Q[:, 1] - .15 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .028 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')

# ---- kacamata (cat): dua lingkar + jembatan + gagang ke telinga
bw = .0042 * kh
def kacamata(Q):
    ds = []
    for s_ in (-1, 1):
        e = H(s_ * .042, .003, .113)
        ds.append(np.abs(np.hypot(Q[:, 0] - e[0], Q[:, 1] - e[1]) - .031 * kh) - bw)
    jemb = np.maximum(np.abs(Q[:, 0]) - .012 * kh, np.abs(Q[:, 1] - (HC[1] + .016 * kh)) - bw)
    temp = np.maximum(.071 * kh - np.abs(Q[:, 0]), np.abs(Q[:, 1] - (HC[1] + .004 * kh)) - bw)
    d = np.minimum.reduce(ds + [jemb, temp])
    return np.maximum(d, np.where(Q[:, 2] > HC[2] - .012 * kh, -1.0, 1.0))
m.cat(daerah(kacamata, H(-.2, -.1, -.1), H(.2, .1, .3)), 'bingkai')

# ---- bingkai kerangka tangan
def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, np.stack([n, d2, zf], 1), zf

def buku(wr, d2, n, R, zf, warna, tebal=.034, pjg=.21, lbr=.155, geser=0.0, geser_d=.14, label=False, seg=1100):
    """Satu buku = satu Bagian sendiri (cat halaman, punggung, label hanya mengenai bukunya)."""
    bg = Bagian(B, res=.0032, segitiga=seg); bg.perhalus = 1
    pc = wr + d2 * geser_d * k - n * geser * k
    bg.tambah(kotak(pc, np.array([tebal, pjg, lbr]) * k, .004 * k, R), None, warna, k=.002)
    bg.cat(kotak(pc + zf * .0065 * k, np.array([tebal - .008, pjg + .006, lbr + .004]) * k, .001 * k, R), 'kertas')
    return bg

# tumpukan tiga buku di tangan kiri
wrL, d2L, nL, RL, zfL = kerangka_tangan('kiri')
for i, (wb, tb) in enumerate((('buku1', .036), ('buku2', .032), ('buku3', .034))):
    m.pasang(buku(wrL, d2L, nL, RL, zfL, wb, tebal=tb, geser=.035 * (i - .5), lbr=.155 - .006 * i, pjg=.21 - .008 * i, label=(i == 2)), 'tangan_kiri')
# satu buku jingga di tangan kanan
wrR, d2R, nR, RR, zfR = kerangka_tangan('kanan')
m.pasang(buku(wrR, d2R, nR, RR, zfR, 'buku4', tebal=.03, lbr=.15, pjg=.2, label=True), 'tangan_kanan')

# ---- klip
def pose_diam_p(t, D=3.4):
    """Pose diam dengan lengan sedikit lebih terbuka supaya tangan dan buku tidak menembus rok."""
    o = pose_diam(t, D)
    for sn, s_ in SISI.items():
        a_ = list(o['lengan_atas_' + sn]); a_[2] += s_ * .13; o['lengan_atas_' + sn] = tuple(a_)
    return o

def pose_jalan_p(t, D=1.15):
    o = pose_jalan(t, D, A=.33)
    for sn, s_ in SISI.items():
        a_ = list(o['lengan_atas_' + sn]); a_[2] += s_ * .12; o['lengan_atas_' + sn] = tuple(a_)
    return o

def lt(D, a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]

def menata_buku(D=6.5):
    """Tangan kanan membawa buku ke rak tinggi: lengan terangkat, buku didorong masuk dua kali, kepala mendongak."""
    dorong = [(0, 0), (1.5, 0), (2.4, 0), (2.9, .22), (3.4, 0), (3.9, .22), (4.4, 0), (D - 1.4, 0), (D, 0)]
    return aksi(c, 'Menata Buku', D, {
        'lengan_atas_kanan': {'rx': lt(D, 1.5, 1.4, -2.4), 'rz': lt(D, 1.5, 1.4, .1)},
        'lengan_bawah_kanan': {'rx': [(0, 0), (1.5, -.22), (2.4, -.22), (2.9, .0), (3.4, -.22), (3.9, .0), (4.4, -.22), (D - 1.4, -.22), (D, 0)]},
        'tangan_kanan': {'rx': [(0, 0), (1.5, -.2), (D - 1.4, -.2), (D, 0)]},
        'lengan_atas_kiri': {'rx': lt(D, 1.5, 1.4, -.1), 'rz': lt(D, 1.5, 1.4, -.14)},
        'lengan_bawah_kiri': {'rx': lt(D, 1.5, 1.4, -.45)},
        'kepala': {'rx': lt(D, 1.5, 1.4, -.3), 'ry': [(0, 0), (1.5, -.05), (D - 1.4, -.05), (D, 0)]},
        'badan': {'rx': lt(D, 1.5, 1.4, -.07)},
    }, masuk=1.2, keluar=1.2, dasar=pose_diam_p, D_dasar=3.4)

def membaca(D=7.0):
    """Siku kanan menekuk, buku dibawa ke depan dada, kepala menunduk menelusuri baris, lalu membalik halaman."""
    baris = [(0, 0), (1.5, -.07)] + [(1.5 + .55 * i, (.07 if i % 2 else -.07)) for i in range(1, 6)] + [(D - 1.4, 0), (D, 0)]
    balik = [(0, 0), (1.5, 0), (4.4, 0), (4.8, .4), (5.2, -.08), (5.6, 0), (D - 1.4, 0), (D, 0)]
    return aksi(c, 'Membaca', D, {
        'lengan_atas_kanan': {'rx': lt(D, 1.5, 1.4, -0.5), 'rz': lt(D, 1.5, 1.4, 0.75)},
        'lengan_bawah_kanan': {'rx': lt(D, 1.5, 1.4, -1.1), 'ry': lt(D, 1.5, 1.4, 0.6)},
        'tangan_kanan': {'rx': lt(D, 1.5, 1.4, .55), 'rz': balik},
        'lengan_atas_kiri': {'rx': lt(D, 1.5, 1.4, -.08)},
        'kepala': {'rx': lt(D, 1.5, 1.4, .36), 'ry': baris},
        'badan': {'rx': lt(D, 1.5, 1.4, .05)},
    }, masuk=1.2, keluar=1.2, dasar=pose_diam_p, D_dasar=3.4)

if __name__ == '__main__':
    def jalan_rok(D=1.15):
        return ('Jalan', D, lambda t: gabung(pose_jalan_p(t, D), kerangka=c['kerangka']), True)
    def diam_p(D=3.4):
        return ('Diam', D, lambda t: gabung(pose_diam_p(t, D), kerangka=c['kerangka']), True)
    klip = [diam_p(3.4), jalan_rok(), menata_buku(), membaca()]
    print(tulis_glb(os.path.join(sys.argv[1], 'pustakawan.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Pustakawan', 'versi': '2.0', 'kategori': 'profesi'}))
