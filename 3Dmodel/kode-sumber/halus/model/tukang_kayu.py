"""Tukang Kayu v2.0 (halus): tukang kayu laki-laki berjenggot tipis, topi pet abu-abu, kemeja merah lengan pendek, celemek kulit cokelat
(bib, tali bahu, kantong - semua cat), celana jins biru, sepatu cokelat, pensil terselip di telinga kanan.
Gergaji tangan (gagang kayu, bilah baja bergigi) di tangan kanan, papan kayu pinus di tangan kiri.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Menggergaji (lima tarikan gergaji melintang papan), Memeriksa Papan (membidik lurus papan).
python3 tukang_kayu.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut, jenggot tetap tajam) tanpa menambah segitiga di badan."""
    pusat = None; radius = .2; lanjut = 2
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl <= s.lanjut: return super()._perhalus_batas(V, F, N, res)
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c in s.cat_list:
            dc = c['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        near &= (L > res * .5) & (np.linalg.norm(C - s.pusat, axis=1) < s.radius)
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#c48a60', 'rambut': '#2a1c14', 'atas': '#b5382b', 'atas2': '#8f2a20', 'bawah': '#34476b', 'sepatu': '#4a3322',
           'celemek': '#a56f3f', 'celemek2': '#7d5129', 'topi': '#434a54', 'topi2': '#2f343c', 'gagang': '#7a4a26', 'baja': '#c9d0d7',
           'gigi': '#7d8791', 'kayu': '#dba96a', 'serat': '#b98349', 'pensil': '#f2c21b', 'grafit': '#2a2a2a', 'karet': '#e58a8a',
           'kancing': '#d8c9a3'},
          {'sepatu': .5, 'rambut': .7, 'kayu': .75, 'serat': .8, 'baja': .6, 'gigi': .6, 'gagang': .55, 'topi': .8, 'topi2': .8,
           'celemek': .75, 'celemek2': .8, 'atas': .85, 'atas2': .85, 'bawah': .85})
m = ModelWajah('Tukang Kayu', B)
c = tubuh(m, dict(tinggi_total=1.74, lengan='pendek', lengan_bahan='atas', bawah='celana', rambut='pendek', bahu_lebar=1.1, perut=1.1))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.lanjut = 1; m.perhalus = 2; m.sisi_maks = .08
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# bahu: warna kemeja menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- celemek kulit (cat): bib dada + rok celemek di depan badan dan paha, tali bahu, tali pinggang, kantong
def celemek(Q):
    x = np.abs(Q[:, 0]); y = Q[:, 1]; z = Q[:, 2]
    dep = .03 * k - z
    bib = np.maximum.reduce([x - .105 * k, y - 1.33 * k, 1.1 * k - y, dep])
    rok = np.maximum.reduce([x - (.172 + .05 * np.clip((1.1 * k - y) / (.3 * k), 0, 1) * 0) * k, y - 1.1 * k, .70 * k - y, dep])
    return np.minimum(bib, rok)
m.cat(daerah(celemek, P(-.3, .6, -.1), P(.3, 1.4, .4)), 'celemek')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(np.abs(Q[:, 0]) - .082 * k) - .016 * k, 1.3 * k - Q[:, 1], Q[:, 1] - 1.46 * k]),
             P(-.3, 1.2, -.3), P(.3, 1.5, .3)), 'celemek')                                               # dua tali bahu melintasi bahu ke punggung
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - 1.1 * k) - .016 * k, np.abs(Q[:, 0]) - .2 * k), P(-.3, 1.0, -.3), P(.3, 1.2, .3)), 'celemek2')  # tali pinggang
m.cat(kotak((0, .90 * k, .14 * k), (.2 * k, .13 * k, .2), .01 * k), 'celemek2')                         # kantong besar di rok celemek
m.cat(kotak((0, .90 * k, .15 * k), (.17 * k, .105 * k, .2), .008 * k), 'celemek')                       # tepi kantong (bingkai)
m.cat(kotak((0, 1.24 * k, .12 * k), (.1 * k, .07 * k, .2), .008 * k), 'celemek2')                       # kantong kecil di bib
m.cat(kotak((0, 1.24 * k, .13 * k), (.082 * k, .052 * k, .2), .006 * k), 'celemek')
# lipatan kerah kemeja: leher bulat kulit
m.cat(elips(P(0, 1.445, .075), np.array([.062, .085, .12]) * k), 'kulit')
# sepatu: dari bawah, sol terang
m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .03 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'karet' if False else 'gagang')

# ---- wajah: alis tebal, kumis dan jenggot tipis (cat)
for s_ in (-1, 1):
    m.cat(elips(H(s_ * .047, .044, .107), np.array([.03, .0075, .04]) * kh), 'rambut')
m.cat(elips(H(0, -.049, .108), np.array([.043, .0085, .03]) * kh), 'rambut')                               # kumis
BG = elips(H(0, -.1, .05), np.array([.102, .052, .092]) * kh)
m.cat(daerah(lambda Q: np.maximum(BG.d(Q), (Q[:, 1] - (HC[1] - .072 * kh))), HC - 1, HC + 1), 'rambut')      # jenggot di dagu & rahang

# ---- topi pet abu-abu (aksesori kaku di kepala): kubah + pinggiran bulat + kilat depan + kancing atas
tp = Bagian(B, res=.0034, segitiga=2600); tp.perhalus = 0
dome = elips(H(0, .072, -.005), np.array([.139, .09, .153]) * kh)
potong = kotak(H(0, -.02, 0), np.array([.6, .1, .8]) * kh, .002)          # bawah kubah dipotong rata di y=+.03
dm = Bentuk(lambda Q: smax(dome.d(Q), (HC[1] + .03 * kh) - Q[:, 1], .01 * kh), dome.lo, dome.hi)
tp.tambah(dm, None, 'topi', k=.004)
tp.tambah(elips(H(0, .036, .128), np.array([.088, .0105, .085]) * kh, rotx(.28)), None, 'topi2', k=.01)            # visor depan
tp.tambah(elips(H(0, .165, -.004), np.array([.0135, .011, .0135]) * kh), None, 'topi2', k=.01)                      # kancing atas
tp.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - .139 * kh, HC[1] + .062 * kh - Q[:, 1], Q[:, 1] - HC[1] - .092 * kh]),
              HC - 1, HC + 1), 'topi2')                                                                              # pita bawah topi
m.pasang(tp, 'kepala')

# ---- pensil terselip di telinga kanan
pn = Bagian(B, res=.0014, segitiga=700); pn.perhalus = 1
pa_, pb_ = H(-.123, .031, -.045), H(-.123, .03, .075)
pn.tambah(kapsul(pa_, pb_, .0058 * kh), None, 'pensil', k=.0015)
pn.tambah(kapsul(pb_, H(-.123, .03, .102), .0058 * kh, .0017 * kh), None, 'kayu', k=.0015)
pn.tambah(kapsul(H(-.123, .03, .0975), H(-.123, .03, .106), .0027 * kh, .0013 * kh), None, 'grafit', k=.001)
pn.tambah(elips(pa_ - np.array([0, 0, .004]) * kh, np.array([.0063, .0063, .007]) * kh), None, 'karet', k=.0015)
m.pasang(pn, 'kepala')

# ---- gergaji tangan di tangan kanan: gagang kayu berlubang (pegangan + dua tiang) + bilah baja meruncing bergigi
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
n_ = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n_, d2); zf *= np.sign(zf[2])
G = wr + d2 * .075 * k
w = zf * .94 - np.array([0, 1, 0]) * .34 - n_ * .02; w /= np.linalg.norm(w)         # gagang menuju depan-bawah (saat lengan turun)
dd = d2 / np.linalg.norm(d2)
w2 = w - (w @ dd) * dd; w2 /= np.linalg.norm(w2)                                   # kerangka bilah ortonormal
n2 = np.cross(dd, w2); n2 *= np.sign(n2 @ n_)
O = G + dd * .115 * k                                                               # tumit bilah
Lb, th = .42 * k, .0108 * k
vt0, vb0 = .06 * k, -.06 * k                                                        # bilah persegi panjang (gergaji punggung)
Rb = np.stack([n2, dd, w2], 1)
gh = Bagian(B, res=.0018, segitiga=1600); gh.perhalus = 0                                                    # gagang gergaji (bagian terpisah agar tidak hilang saat penyederhanaan)
gh.tambah(kapsul(G - w * .062 * k, G + w * .078 * k, .0155 * k), None, 'gagang', k=.003)                       # pegangan
gh.tambah(kapsul(G + w * .078 * k, O + w2 * (.05 * k) + dd * .004 * k, .0135 * k), None, 'gagang', k=.004)     # tiang atas
gh.tambah(kapsul(G - w * .062 * k, O + w2 * (-.05 * k) + dd * .004 * k, .0135 * k), None, 'gagang', k=.004)    # tiang bawah
gh.tambah(elips(O + w2 * .0 * k, np.array([.0115, .026, .062]) * k, Rb), None, 'gagang', k=.004)               # tumit gagang menjepit bilah
m.pasang(gh, 'tangan_kanan')
sg = Bagian(B, res=.0034, segitiga=3400); sg.perhalus = 1
_cr = np.array([O + dd * u_ + w2 * v_ + n2 * t_ for u_ in (0, Lb) for v_ in (vb0, vt0) for t_ in (-th, th)])
sg.tambah(kotak(O + dd * (Lb / 2) + w2 * ((vb0 + vt0) / 2), np.array([2 * th, Lb, vt0 - vb0]), .0102 * k, Rb), None, 'baja', k=.002)
def gigi(Q):
    q = (Q - O) @ Rb
    return np.maximum.reduce([q[:, 2] - vb0 - .026 * k, q[:, 1] - Lb - .02, .012 * k - q[:, 1], np.abs(q[:, 0]) - th - .006 * k])
sg.cat(daerah(gigi, _cr.min(0) - .02, _cr.max(0) + .02), 'gigi')                                          # deretan gigi gergaji
m.pasang(sg, 'tangan_kanan')

# ---- papan kayu di tangan kiri (menggantung dari genggaman, panjang searah lengan)
sh2, el2, wr2, d_, d2_ = c['arah_lengan']['kiri']
nL = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zL = np.cross(nL, d2_); zL *= np.sign(zL[2])
a = d2_ / np.linalg.norm(d2_)
G2 = wr2 + a * .06 * k
RL = np.stack([nL, a, zL], 1)
pc = G2 + a * .235 * k
pp = Bagian(B, res=.0048, segitiga=2600); pp.perhalus = 1
pp.tambah(kotak(pc, np.array([.05, .56, .115]) * k, .0235 * k, RL), None, 'kayu', k=.003)
for s_ in (-1, 1):                                                       # mata kayu (simpul) dan ujung serat tiap sisi
    for dy_, dz_, rr in ((.1, -.02, .026), (-.13, .025, .02)):
        pp.cat(elips(pc + nL * s_ * .0245 * k + a * dy_ * k + zL * dz_ * k, np.array([.012, rr, rr * .55]) * k, RL), 'serat')
m.pasang(pp, 'tangan_kiri')


# ---- klip (sudut lengan dihitung dengan IK: papan tetap di tangan kiri, gergaji lurus sejajar di atas papan)
# tabel IK lengan kanan untuk posisi tangan z (maju-mundur): [z, atas rx,ry,rz, bawah rx,ry,rz, tangan rx,ry,rz]
TAB_GERGAJI = np.array([
    [0.16, 0.1525, 0.2375, 0.8009, -1.49, 0.4, 0.001, -0.1424, 0.157, -0.1611],
    [0.185, 0.0807, 0.1871, 0.808, -1.4289, 0.4, 0.001, -0.1174, 0.1496, -0.1583],
    [0.21, 0.0089, 0.136, 0.811, -1.3605, 0.4, 0.001, -0.0978, 0.1418, -0.1577],
    [0.235, -0.0644, 0.0859, 0.8102, -1.284, 0.4, -0.001, -0.084, 0.1335, -0.1592],
    [0.26, -0.1373, 0.0349, 0.8047, -1.2013, 0.3985, -0.001, -0.0756, 0.1254, -0.1632],
    [0.285, -0.2145, -0.012, 0.7905, -1.1108, 0.3861, -0.001, -0.0718, 0.122, -0.1725],
    [0.31, -0.2947, -0.056, 0.771, -1.0129, 0.3705, -0.001, -0.0737, 0.1188, -0.1847],
    [0.335, -0.3786, -0.0962, 0.7461, -0.9075, 0.3514, -0.001, -0.0816, 0.1159, -0.1994],
    [0.36, -0.4667, -0.1315, 0.7162, -0.7949, 0.3282, -0.001, -0.0956, 0.1136, -0.2163]])

def sudut_gergaji(z):
    return [float(np.interp(z, TAB_GERGAJI[:, 0], TAB_GERGAJI[:, i])) for i in range(1, 10)]

def menggergaji(D=7.0):
    """Lengan kiri menahan papan lurus ke depan; lengan kanan menarik-mendorong gergaji di atas papan lima kali; badan ikut condong."""
    n = 5; t0 = 1.3; per = .9; z0, A = .26, .09
    ts = np.arange(0, D + 1e-6, .075)
    def zt(t):
        if t < t0 or t > t0 + n * per: return z0
        return z0 - A * np.sin(2 * np.pi * (t - t0) / per)           # tarik (mundur) dahulu, lalu dorong
    sd = [sudut_gergaji(zt(t)) for t in ts]
    kr = lambda i: [(float(t), v[i]) for t, v in zip(ts, sd)]
    tetap = lambda v: [(0, v), (D, v)]
    return aksi(c, 'Menggergaji', D, {
        'lengan_atas_kanan': {'rx': kr(0), 'ry': kr(1), 'rz': kr(2)},
        'lengan_bawah_kanan': {'rx': kr(3), 'ry': kr(4)},
        'tangan_kanan': {'rx': kr(6), 'ry': kr(7), 'rz': kr(8)},
        'lengan_atas_kiri': {'rx': tetap(-0.207), 'ry': tetap(0.455), 'rz': tetap(-0.84)},
        'lengan_bawah_kiri': {'rx': tetap(-0.429), 'ry': tetap(0.4)},
        'tangan_kiri': {'rx': tetap(-0.144), 'ry': tetap(0.315), 'rz': tetap(-0.45)},
        'badan': {'rx': tetap(.12), 'ry': tetap(.04)},
        'kepala': {'rx': tetap(.3), 'ry': tetap(-.04)},
        'paha_kanan': {'rx': tetap(.1)}, 'paha_kiri': {'rx': tetap(-.12)},
        'betis_kanan': {'rx': tetap(.1)}, 'betis_kiri': {'rx': tetap(.05)},
    }, masuk=1.2, keluar=1.2)

def memeriksa(D=6.0):
    """Mengangkat papan tegak di depan, menengok sepanjang sisi papan untuk menilai kelurusannya, menggoyangkan kepala, lalu menurunkannya."""
    tetap = lambda v: [(0, v), (D, v)]
    return aksi(c, 'Memeriksa Papan', D, {
        'lengan_atas_kiri': {'rx': tetap(-0.637), 'ry': tetap(0.186), 'rz': tetap(-0.153)},
        'lengan_bawah_kiri': {'rx': tetap(-1.4), 'ry': [(0, 0.365), (2.2, 0.365), (3.0, 0.146), (3.8, 0.365), (D, 0.365)]},
        'tangan_kiri': {'rx': tetap(-0.45), 'ry': tetap(0.223), 'rz': tetap(-0.35)},
        'lengan_atas_kanan': {'rx': tetap(-.18), 'rz': tetap(.06)},
        'lengan_bawah_kanan': {'rx': tetap(-.3)},
        'badan': {'rx': tetap(-.03), 'ry': tetap(.1)},
        'kepala': {'rx': tetap(-.06), 'ry': [(0, .32), (2.3, .34), (3.1, .2), (3.9, .36), (D, .3)], 'rz': tetap(-.1)},
    }, masuk=1.3, keluar=1.3)


if __name__ == '__main__':
    klip = [diam(c, 3.2), jalan(c, 1.05), menggergaji(), memeriksa()]
    print(tulis_glb(os.path.join(sys.argv[1], 'tukang_kayu.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0056, segitiga=8500, info={'nama': 'Tukang Kayu', 'versi': '2.0', 'kategori': 'profesi'}))
