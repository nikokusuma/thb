"""Masinis v2.0 (halus): masinis kereta api laki-laki berkulit sawo matang, topi bulat pipih biru tua berlidah hitam dengan pita kuning dan lencana polos,
kemeja biru berlengan panjang, rompi kerja oranye berleher V dengan dua pita pantul perak (cat), celana biru kelam, sabuk hitam bergesper,
sepatu bot hitam. Bendera semboyan hijau polos bertiang kayu di tangan kanan, peluit perak di tangan kiri.
Saku, pita pantul, papan nama, sabuk, wajah = cat (tanpa lambang resmi).
Tulang: 18 tulang standar. Klip: Diam, Jalan, Memberi Aba-aba (lengan kanan lurus ke depan, bendera tegak digoyang kiri-kanan, badan menoleh),
Meniup Peluit (tangan kiri membawa peluit ke mulut, dada mengembang, bendera tetap dipegang).
python3 masinis.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(_d, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
from orang_umum import *
import fast_simplification as _fs
_simp_asli = _fs.simplify
def _simp(V, F, r, **kw):
    """Penyederhanaan lebih halus (agg rendah): tidak ada segitiga lancip panjang di kain bendera dan topi."""
    return _simp_asli(V, F, r, agg=4, **kw)
_fs.simplify = _simp


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut tetap tajam saat dilihat dari dekat)."""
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
        dekat = np.linalg.norm(C - s.pusat, axis=1) < s.radius
        for p2, r2 in getattr(s, 'zona', []): dekat |= np.linalg.norm(C - p2, axis=1) < r2
        near &= (L > res * .5) & dekat
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#a9714a', 'rambut': '#17120f', 'atas': '#4a78b8', 'bawah': '#222a3c', 'sepatu': '#18181b', 'sol': '#36363b',
           'rompi': '#f2872b', 'rompi2': '#c96a1c', 'perak': '#dfe5ec', 'putih': '#f4f2ea', 'topi': '#1f2d4d', 'topi2': '#14161b',
           'pita': '#e4b93e', 'tiang': '#8a6a46', 'bendera': '#2f9e44', 'logam': '#c9d0d8', 'garis': '#2a477f', 'sabuk': '#18181b', 'kancing': '#d7dde4'},
          {'sepatu': .45, 'rambut': .65, 'perak': .3, 'logam': .28, 'topi': .65, 'topi2': .35, 'tiang': .6, 'bendera': .75, 'sol': .8})
m = ModelWajah('Masinis', B)
c = tubuh(m, dict(tinggi_total=1.76, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=1.06, perut=1.04))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 1; m.perhalus = 3; m.sisi_maks = .06
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k
m.tambah(kapsul(P(-.14, 1.388, -.01), P(.14, 1.388, -.01), .063 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- kerah kemeja + rompi kerja oranye berleher V (cat), pita pantul perak, saku, papan nama
m.cat(elips(P(0, 1.468, .075), np.array([.046, .058, .11]) * k), 'kulit')
def rompi(Q):
    x = np.abs(Q[:, 0]); y = Q[:, 1]
    d = np.maximum.reduce([x - .178 * k, .955 * k - y, y - 1.445 * k])
    v = np.where(Q[:, 2] > .02 * k, np.maximum(x - (y - 1.2 * k) * .46, 1.2 * k - y), 1.0)
    return np.maximum(d, -v)
m.cat(daerah(rompi, P(-.3, .9, -.3), P(.3, 1.5, .3)), 'rompi')
for y0 in (1.17, 1.06):                                                                   # dua pita pantul melingkar
    m.cat(daerah(lambda Q, y0=y0: np.maximum.reduce([np.abs(Q[:, 1] - y0 * k) - .014 * k, np.abs(Q[:, 0]) - .179 * k, -Q[:, 1] * 0 - .0 + (1.445 * k - Q[:, 1]) * 0]),
                 P(-.3, y0 - .05, -.3), P(.3, y0 + .05, .3)), 'perak')
m.cat(kotak(P(.092, 1.25, .13), np.array([.065, .06, .16]) * k, .006 * k), 'rompi2')                        # saku dada
m.cat(kotak(P(-.088, 1.3, .13), np.array([.065, .02, .16]) * k, .004 * k), 'putih')                          # papan nama (tanpa tulisan)
sabuk(m, c, y=.985, lebar=.026, bahan='sabuk')
m.cat(kotak(P(0, .985, .126), np.array([.034, .03, .08]) * k, .004 * k), 'logam')                          # gesper
m.cat(daerah(lambda Q: Q[:, 1] - .24 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .03 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')

# ---- topi masinis (aksesori kaku di kepala): kubah pipih biru tua, lidah hitam, pita kuning, lencana bundar polos
tp = Bagian(B, res=.0018, segitiga=2600); tp.perhalus = 1
_dome = elips(H(0, .078, -.012), np.array([.148, .102, .162]) * kh)
def _kubah(Q):
    zr = (Q[:, 2] - HC[2]) / kh
    tepi = HC[1] + (.052 + .38 * np.minimum(zr, 0)) * kh
    return smax(_dome.d(Q), tepi - Q[:, 1], .004)
tp.tambah(Bentuk(_kubah, _dome.lo, _dome.hi), None, 'topi', k=.008)
tp.tambah(elips(H(0, .058, .152), np.array([.098, .011, .084]) * kh, rotx(.2)), None, 'topi2', k=.006)
tp.cat(daerah(lambda Q: np.abs(Q[:, 1] - (HC[1] + .07 * kh)) - .019 * kh, H(-.3, .04, -.3), H(.3, .11, .3)), 'pita')
tp.cat(elips(H(0, .112, .138), np.array([.026, .022, .03]) * kh), 'logam')
m.pasang(tp, 'kepala')

def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, np.stack([n, d2, zf], 1), zf

# ---- bendera semboyan hijau di tangan kanan: tiang kayu menembus kepalan (sumbu = arah depan tangan), kain hijau polos
wrR, d2R, nR, RR, zfR = kerangka_tangan('kanan')
G = wrR + d2R * .07 * k; u = zfR
bd = Bagian(B, res=.0019, segitiga=1900); bd.perhalus = 1
bd.tambah(kapsul(G - u * .14 * k, G + u * .56 * k, .0105 * k, .0095 * k), None, 'tiang', k=.003)
bd.tambah(elips(G + u * .575 * k, .015 * k), None, 'logam', k=.003)
m.pasang(bd, 'tangan_kanan')
kn = Bagian(B, res=.0017, segitiga=1100); kn.perhalus = 0
kn.tambah(kotak(G + u * .43 * k + d2R * .13 * k, np.array([.007, .27, .19]) * k, .0035 * k, np.stack([nR, d2R, u], 1)), None, 'bendera', k=.0015)
m.pasang(kn, 'tangan_kanan')

# ---- peluit perak di tangan kiri
wrL, d2L, nL, RL, zfL = kerangka_tangan('kiri')
GL = wrL + d2L * .075 * k
pl = Bagian(B, res=.0011, segitiga=900); pl.perhalus = 1
pl.tambah(kapsul(GL, GL + d2L * .07 * k, .0095 * k, .0085 * k), None, 'logam', k=.002)
pl.tambah(kapsul(GL + d2L * .055 * k - zfL * .026 * k, GL + d2L * .055 * k + zfL * .026 * k, .0185 * k), None, 'logam', k=.003)
pl.cat(elips(GL + d2L * .06 * k + nL * .014 * k, np.array([.007, .008, .02]) * k), 'topi2')
m.pasang(pl, 'tangan_kiri')


# ---- klip
def pose_diam_m(t, D=3.6):
    """Diam: tangan kiri agak terbuka, tangan kanan menekuk membawa bendera tegak."""
    o = pose_diam(t, D)
    for sn, s_ in SISI.items():
        a_ = list(o['lengan_atas_' + sn]); a_[2] += s_ * .12; o['lengan_atas_' + sn] = tuple(a_)
    o['lengan_atas_kanan'] = (-.32 + .02 * gel(t, D, 1, .6), 0, .26)
    o['lengan_bawah_kanan'] = (-1.22 - .03 * gel(t, D, 1, .1), 0, 0)
    o['tangan_kanan'] = (.08, 0, 0)
    return o

def pose_jalan_m(t, D=1.1):
    o = pose_jalan(t, D)
    for sn, s_ in SISI.items():
        a_ = list(o['lengan_atas_' + sn]); a_[2] += s_ * .12; o['lengan_atas_' + sn] = tuple(a_)
    ph = 2 * np.pi * t / D
    o['lengan_atas_kanan'] = (-.32 + .05 * np.sin(ph - .25), 0, .26)
    o['lengan_bawah_kanan'] = (-1.22 - .06 * np.sin(ph - .6), 0, 0)
    o['tangan_kanan'] = (.08, 0, 0)
    return o

def lt(D, a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]

def aba_aba(D=7.0):
    """Lengan kanan lurus ke depan (bendera tegak), digoyang kiri-kanan, badan dan kepala menoleh ke arah goyangan."""
    goyang = [(0, 0), (1.5, 0), (2.3, .5), (3.2, -.5), (4.1, .5), (5.0, -.5), (5.7, 0), (D - 1.0, 0), (D, 0)]
    return aksi(c, 'Memberi Aba-aba', D, {
        'lengan_atas_kanan': {'rx': lt(D, 1.5, 1.0, -1.25), 'rz': [(t, v * .55 + (.22 if 0 < t < D - 1.0 else 0)) for t, v in goyang]},
        'lengan_bawah_kanan': {'rx': lt(D, 1.5, 1.0, 1.13)},
        'tangan_kanan': {'rx': lt(D, 1.5, 1.0, -.1)},
        'lengan_atas_kiri': {'rx': lt(D, 1.5, 1.0, -.08)},
        'badan': {'ry': [(t, -v * .22) for t, v in goyang], 'rx': lt(D, 1.5, 1.0, -.03)},
        'kepala': {'ry': [(t, -v * .3) for t, v in goyang]},
    }, masuk=1.2, keluar=1.0, dasar=pose_diam_m, D_dasar=3.6)

def peluit(D=6.0, ua=(-.5, -.6), fb=(-1.5, -.5)):
    """Tangan kiri membawa peluit ke mulut, dada mengembang dan kepala mengangguk tiap tiupan, lalu diturunkan."""
    tiup = [(0, 0), (1.5, 0), (1.9, .06), (2.2, 0), (2.9, .06), (3.2, 0), (3.9, .06), (4.2, 0), (D - 1.2, 0), (D, 0)]
    dada = [(0, 0), (1.5, 0), (1.9, -.05), (2.2, 0), (2.9, -.05), (3.2, 0), (3.9, -.05), (4.2, 0), (D - 1.2, 0), (D, 0)]
    return aksi(c, 'Meniup Peluit', D, {
        'lengan_atas_kiri': {'rx': lt(D, 1.5, 1.2, ua[0]), 'rz': lt(D, 1.5, 1.2, ua[1])},
        'lengan_bawah_kiri': {'rx': lt(D, 1.5, 1.2, fb[0]), 'ry': lt(D, 1.5, 1.2, fb[1])},
        'tangan_kiri': {'rx': lt(D, 1.5, 1.2, .1)},
        'kepala': {'rx': tiup, 'ry': lt(D, 1.5, 1.2, .1)},
        'badan': {'rx': dada},
    }, masuk=1.2, keluar=1.2, dasar=pose_diam_m, D_dasar=3.6)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    res = float(sys.argv[2]) if len(sys.argv) > 2 else .0058
    klip = [('Diam', 3.6, lambda t: gabung(pose_diam_m(t, 3.6), kerangka=c['kerangka']), True),
            ('Jalan', 1.1, lambda t: gabung(pose_jalan_m(t, 1.1), kerangka=c['kerangka']), True), aba_aba(), peluit()]
    print(tulis_glb(os.path.join(out, 'masinis.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=res, segitiga=3300, info={'nama': 'Masinis', 'versi': '2.0', 'kategori': 'profesi'}))
