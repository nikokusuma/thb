"""Satpam v2.0 (halus): petugas keamanan laki-laki bertubuh tegap, topi biru tua berlidah hitam, seragam kemeja biru tua lengan pendek
dengan pundak emas polos, dua saku dada bertutup, papan nama polos, celana biru kelam, sabuk hitam bergesper, sepatu bot hitam.
Senter hitam-perak di tangan kanan, radio genggam (HT) di tangan kiri. Saku, kancing, pundak, papan nama, sabuk, wajah = cat.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Menyorot (senter menyapu kiri-kanan, kepala ikut menoleh),
Berbicara di Radio (tangan kiri membawa radio ke dekat mulut, mengangguk kecil).
python3 satpam.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(_d, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
from orang_umum import *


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
        near &= (L > res * .5) & (np.linalg.norm(C - s.pusat, axis=1) < s.radius)
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#8a5a3c', 'rambut': '#17120f', 'atas': '#294b88', 'bawah': '#1f2736', 'sepatu': '#18181b', 'sol': '#36363b',
           'saku': '#1f3b70', 'garis': '#14264b', 'kancing': '#e2bd4c', 'emas': '#d9b246', 'sabuk': '#141417', 'logam': '#a9b3bf',
           'topi': '#223c70', 'topi2': '#17161a', 'pita': '#d9b246', 'putih': '#f4f2ea', 'karet': '#1c1c20', 'senter': '#2a2c31',
           'lampu': '#fff2a8', 'radio': '#33363d', 'layar': '#8fd6a2', 'tombol': '#d8483d', 'grille': '#1a1b1f'},
          {'sepatu': .45, 'rambut': .65, 'logam': .3, 'emas': .4, 'topi': .6, 'topi2': .35, 'senter': .4, 'sol': .8, 'lampu': .2, 'radio': .5})
m = ModelWajah('Satpam', B)
c = tubuh(m, dict(tinggi_total=1.72, lengan='pendek', bawah='celana', rambut='pendek', bahu_lebar=1.1, perut=1.12))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 1; m.perhalus = 3; m.sisi_maks = .06
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k
m.tambah(kapsul(P(-.14, 1.388, -.01), P(.14, 1.388, -.01), .064 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)   # bahu: warna kemeja menang di leher

# ---- kerah terbuka kecil (kulit), belahan kancing, dua saku dada bertutup, papan nama polos, pundak emas
m.cat(elips(P(0, 1.47, .08), np.array([.048, .06, .12]) * k), 'kulit')
for y in (1.34, 1.265, 1.19, 1.115, 1.04):
    m.cat(elips(P(0, y, .13), np.array([.0125, .0125, .06]) * k), 'kancing')
for s_ in (-1, 1):                                                                                      # saku dada bertutup + kancing
    m.cat(kotak(P(s_ * .082, 1.25, .13), np.array([.085, .075, .16]) * k, .006 * k), 'saku')
    m.cat(elips(P(s_ * .082, 1.222, .13), np.array([.0105, .0105, .06]) * k), 'kancing')
    m.cat(kotak(P(s_ * .155, 1.43, -.01), np.array([.07, .085, .13]) * k, .006 * k), 'emas')                # pundak emas polos
m.cat(kotak(P(-.082, 1.315, .13), np.array([.075, .022, .16]) * k, .004 * k), 'putih')                  # papan nama (tanpa tulisan)
# ---- sabuk hitam bergesper, bot hitam
sabuk(m, c, y=.99, lebar=.036, bahan='sabuk')
m.cat(kotak(P(0, .99, .13), np.array([.075, .066, .16]) * k, .006 * k), 'logam')
m.cat(daerah(lambda Q: Q[:, 1] - .24 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .03 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')

# ---- topi biru tua berlidah hitam, pita emas, lencana polos (tanpa lambang)
tp = Bagian(B, res=.0021, segitiga=2600); tp.perhalus = 0
_dome = elips(H(0, .082, -.02), np.array([.142, .118, .165]) * kh)
def _kubah(Q):
    zr = (Q[:, 2] - HC[2]) / kh
    tepi = HC[1] + (.056 + .42 * np.minimum(zr, 0)) * kh
    return smax(_dome.d(Q), tepi - Q[:, 1], .004)
tp.tambah(Bentuk(_kubah, _dome.lo, _dome.hi), None, 'topi', k=.008)
tp.tambah(elips(H(0, .064, .152), np.array([.1, .012, .088]) * kh, rotx(.22)), None, 'topi2', k=.006)      # lidah hitam
tp.cat(daerah(lambda Q: np.abs(Q[:, 1] - (HC[1] + .074 * kh)) - .013 * kh, H(-.3, .04, -.3), H(.3, .11, .3)), 'pita')     # pita emas
tp.cat(elips(H(0, .113, .141), np.array([.026, .022, .03]) * kh), 'logam')                             # lencana polos
m.pasang(tp, 'kepala')

# ---- kerangka tangan
def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, np.stack([n, d2, zf], 1), zf

# ---- senter di tangan kanan: gagang karet, badan hitam, kepala perak, lensa kuning pucat
wrR, d2R, nR, RR, zfR = kerangka_tangan('kanan')
G = wrR + d2R * .075 * k
u = zfR * .78 + d2R * .62; u /= np.linalg.norm(u)
sn_ = Bagian(B, res=.0018, segitiga=1700); sn_.perhalus = 1
sn_.tambah(kapsul(G - u * .075 * k, G + u * .115 * k, .0165 * k, .0165 * k), None, 'senter', k=.003)
sn_.tambah(kapsul(G + u * .1 * k, G + u * .185 * k, .0215 * k, .0295 * k), None, 'logam', k=.003)       # kepala melebar
sn_.tambah(elips(G - u * .075 * k, .0165 * k), None, 'senter', k=.003)
t_ = lambda Q: (Q - G) @ u
sn_.cat(daerah(lambda Q: np.maximum(np.abs(t_(Q) + .005 * k) - .055 * k, 0.0), G - 1.0, G + 1.0), 'karet')     # genggaman karet
sn_.cat(daerah(lambda Q: .178 * k - t_(Q), G - 1.0, G + 1.0), 'lampu')       # lensa di ujung
m.pasang(sn_, 'tangan_kanan')

# ---- radio genggam (HT) di tangan kiri: badan abu gelap, antena pendek, kisi pengeras suara, layar kecil, tombol merah
wrL, d2L, nL, RL, zfL = kerangka_tangan('kiri')
pc = wrL + d2L * .175 * k
ra = Bagian(B, res=.0016, segitiga=1700); ra.perhalus = 1
ra.tambah(kotak(pc, np.array([.034, .125, .056]) * k, .007 * k, RL), None, 'radio', k=.003)
ra.tambah(kapsul(pc - d2L * .062 * k + zfL * .02 * k, pc - d2L * .135 * k + zfL * .022 * k, .0105 * k, .0085 * k), None, 'senter', k=.002)   # antena
fr = -nL                                                    # muka radio menghadap keluar dari badan
ra.cat(kotak(pc + fr * .017 * k + d2L * .04 * k, np.array([.008, .036, .04]) * k, .001 * k, RL), 'grille')                 # kisi suara
ra.cat(kotak(pc + fr * .017 * k + d2L * .005 * k, np.array([.008, .024, .034]) * k, .001 * k, RL), 'layar')                  # layar
ra.cat(kotak(pc + fr * .017 * k - d2L * .03 * k + zfL * .017 * k, np.array([.008, .018, .02]) * k, .001 * k, RL), 'tombol')  # tombol
m.pasang(ra, 'tangan_kiri')


# ---- klip
def pose_diam_p(t, D=3.6):
    """Pose diam dengan lengan agak terbuka supaya senter dan radio tidak menembus paha."""
    o = pose_diam(t, D)
    for sn, s_ in SISI.items():
        a_ = list(o['lengan_atas_' + sn]); a_[2] += s_ * .12; o['lengan_atas_' + sn] = tuple(a_)
    return o

def pose_jalan_p(t, D=1.1):
    o = pose_jalan(t, D)
    for sn, s_ in SISI.items():
        a_ = list(o['lengan_atas_' + sn]); a_[2] += s_ * .12; o['lengan_atas_' + sn] = tuple(a_)
    return o

def lt(D, a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]

def menyorot(D=7.0):
    """Lengan kanan terangkat ke depan, senter menyapu kiri-kanan dua kali, badan dan kepala ikut menoleh."""
    sapu = [(0, 0), (1.3, 0), (2.0, .5), (2.9, -.5), (3.8, .5), (4.7, -.5), (5.4, 0), (D - 1.0, 0), (D, 0)]
    return aksi(c, 'Menyorot', D, {
        'lengan_atas_kanan': {'rx': lt(D, 1.3, 1.0, -.55), 'rz': lt(D, 1.3, 1.0, .35)},
        'lengan_bawah_kanan': {'rx': lt(D, 1.3, 1.0, -.5)},
        'tangan_kanan': {'rx': lt(D, 1.3, 1.0, 0.0)},
        'lengan_atas_kiri': {'rx': lt(D, 1.3, 1.0, -.1)},
        'badan': {'ry': [(t, v * .55) for t, v in sapu]},
        'kepala': {'ry': [(t, v * .6) for t, v in sapu], 'rx': lt(D, 1.3, 1.0, .1)},
    }, masuk=1.2, keluar=1.0, dasar=pose_diam_p, D_dasar=3.6)

def radio(D=6.5, ua=(-.5, -.6), fb=(-1.5, -.5)):
    """Tangan kiri membawa radio ke dekat mulut, kepala menoleh sedikit dan mengangguk saat bicara."""
    bicara = [(0, 0), (1.5, 0)] + [(1.5 + .6 * i, (.05 if i % 2 else -.02)) for i in range(1, 8)] + [(D - 1.2, 0), (D, 0)]
    tangan = [(0, 0), (1.5, 0)] + [(1.5 + .6 * i, (.06 if i % 2 else -.03)) for i in range(1, 8)] + [(D - 1.2, 0), (D, 0)]
    return aksi(c, 'Berbicara di Radio', D, {
        'lengan_atas_kiri': {'rx': lt(D, 1.5, 1.2, ua[0]), 'rz': lt(D, 1.5, 1.2, ua[1])},
        'lengan_bawah_kiri': {'rx': lt(D, 1.5, 1.2, fb[0]), 'ry': lt(D, 1.5, 1.2, fb[1])},
        'tangan_kiri': {'rx': tangan},
        'kepala': {'rx': bicara, 'ry': lt(D, 1.5, 1.2, .12)},
        'badan': {'ry': lt(D, 1.5, 1.2, .05)},
    }, masuk=1.2, keluar=1.0, dasar=pose_diam_p, D_dasar=3.6)

if __name__ == '__main__':
    def diam_p(D=3.6):
        return ('Diam', D, lambda t: gabung(pose_diam_p(t, D), kerangka=c['kerangka']), True)
    def jalan_p(D=1.1):
        return ('Jalan', D, lambda t: gabung(pose_jalan_p(t, D), kerangka=c['kerangka']), True)
    klip = [diam_p(3.6), jalan_p(), menyorot(), radio()]
    print(tulis_glb(os.path.join(sys.argv[1], 'satpam.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5000, info={'nama': 'Satpam', 'versi': '2.0', 'kategori': 'profesi'}))
