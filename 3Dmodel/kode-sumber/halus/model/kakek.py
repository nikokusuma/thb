"""Kakek v2.0 (halus): peci hitam, kacamata, kumis putih, kemeja batik cokelat, celana abu tua, tongkat kayu.
Sedikit bungkuk. Tulang: 18 tulang standar + 'tongkat' (anak tangan_kanan).
python3 kakek.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *
from numpy.linalg import inv

B = bahan({'kulit': '#a86c45', 'rambut': '#d4d1cb', 'atas': '#6c3f27', 'bawah': '#4b4b50', 'sepatu': '#382719',
           'motif': '#d8a438', 'peci': '#161616', 'aksen': '#141414', 'kayu': '#794b27', 'karet': '#2a2420'},
          {'sepatu': .4, 'rambut': .75, 'peci': .55, 'kayu': .55, 'aksen': .4})
del B['pipi']
m = Model('Kakek', B)
c = tubuh(m, dict(tinggi_total=1.62, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=.96, perut=1.02))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k

def H(x, y, z): return HC + np.array([x, y, z]) * kh

# ---- peci hitam (menyatu dengan kepala, tepi tegas)
m.tambah(silinder(H(0, .055, -.022), H(0, .155, -.03), .127 * kh, .012 * kh), 'kepala', 'peci', k=.004, lentur=.02, prioritas=.004)
# ---- kacamata (cat): dua lingkaran + jembatan + gagang
def kacamata(m, H, kh, bahan='aksen'):
    ey = H(0, .003, 0)[1]
    def fn(P):
        x = P[:, 0] / kh; y = (P[:, 1] - ey) / kh; z = (P[:, 2] - HC[2]) / kh
        ring = np.minimum(np.abs(np.hypot(x - .042, y) - .03), np.abs(np.hypot(x + .042, y) - .03)) - .0045
        jemb = np.maximum(np.abs(x) - .013, np.abs(y - .006) - .004)
        depan = np.minimum(ring, jemb) + np.where(z > .06, 0, 1)
        gagang = np.maximum.reduce([np.abs(y - .01) - .0042, .07 - np.abs(x), z - .085, -.01 - z])
        return np.minimum(depan, gagang) * kh
    m.cat(daerah(fn, HC - .2 * kh, HC + .2 * kh), bahan)
kacamata(m, H, kh)
# ---- kumis putih
m.cat(daerah(lambda P: np.maximum(np.abs((P[:, 1] - H(0, -.036, 0)[1]) / kh + 9 * (P[:, 0] / kh) ** 2) - .0075,
                                  np.abs(P[:, 0] / kh) - .034) * kh + np.where(P[:, 2] > H(0, 0, .08)[2], 0, 1),
             HC - .2 * kh, HC + .2 * kh), 'rambut')
# ---- motif batik (belah ketupat emas) di badan kemeja
sp = .062 * k
def batik(P):
    x, y = P[:, 0], P[:, 1]
    u = x / sp; v = y / sp
    row = np.floor(v); uu = u + .5 * (row % 2)
    du = np.abs(uu - np.floor(uu) - .5); dv = np.abs(v - row - .5)
    d = (du + dv * 1.25 - .2) * sp
    mask = np.maximum.reduce([np.abs(x) - .15 * k, y - 1.39 * k, 1.075 * k - y])
    return np.maximum(d, mask)
m.cat(daerah(batik, (-.3, .9 * k, -.3), (.3, 1.45 * k, .3)), 'motif')
kancing(m, c, (1.33, 1.22, 1.11), x=.0, z=.13, bahan='motif')

# ---- tulang tongkat & bentuk tongkat (pose ikat: tegak lurus, pegangan di telapak kanan)
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
G = wr + d2 * .07 * k
m.tulang('tongkat', 'tangan_kanan', G)
W0 = m.W0()
MIRING = rotx(-.10) @ rotz(-.05)            # ujung tongkat sedikit ke depan & ke luar

def bungkuk(o):
    o = dict(o)
    for b, v in (('badan', (.2, 0, 0)), ('kepala', (-.15, 0, 0)), ('pinggul', (.03, 0, 0))):
        o[b] = tuple(a + b_ for a, b_ in zip(list(o.get(b, (0, 0, 0))) + [0] * 3, list(v) + [0] * 3))
    return o

def lengan_tongkat(o, ayun=0.0):
    rx, ry, rz = o['lengan_atas_kanan'][:3]
    o['lengan_atas_kanan'] = (-.32 + ayun, ry, rz - .12)
    o['lengan_bawah_kanan'] = (-.42, 0, 0)
    o['tangan_kanan'] = (.25, 0, 0)
    return o

def p_diam(t, D=3.0):
    return lengan_tongkat(bungkuk(pose_diam(t, D)))

def p_jalan(t, D=1.45):
    o = pose_jalan(t, D, A=.3)
    ph = 2 * np.pi * t / D
    o['badan'] = (o['badan'][0] * .6, o['badan'][1] * .6, o['badan'][2])
    return lengan_tongkat(bungkuk(o), .1 * np.sin(ph - .25))

def lambai_kiri(D=2.4):
    s = SISI['kiri']; sisi = 'kiri'
    w = [(i * D / 10, (.3 if i % 2 else -.3) if 2 <= i <= 8 else 0) for i in range(11)]
    return aksi(c, 'Lambai', D, {
        'lengan_atas_' + sisi: {'rz': [(0, 0), (D * .25, s * 1.45), (D * .75, s * 1.45), (D, 0)],
                                'rx': [(0, 0), (D * .25, -.3), (D * .75, -.3), (D, 0)]},
        'lengan_bawah_' + sisi: {'rz': [(t, (s * 1.25 + v) if 0 < t < D else 0) for t, v in w]},
        'tangan_' + sisi: {'rz': [(t + .08, v * .6) for t, v in w[:-1]] + [(D, 0)]},
        'kepala': {'rz': [(0, 0), (D * .3, -s * .07), (D * .7, -s * .07), (D, 0)]},
        'badan': {'rz': [(0, 0), (D * .3, -s * .03), (D * .7, -s * .03), (D, 0)]},
    }, dasar=p_diam, D_dasar=3.0, masuk=.5, keluar=.6)

def p_duduk(t, D=3.0):
    turun = -(0.90 - 0.52) * k
    o = {'akar': (0, 0, 0, 0, turun, 0), 'badan': (.16 - .015 * gel(t, D), 0, 0), 'pinggul': (0, 0, 0),
         'kepala': (-.1 + .03 * gel(t, D, 1, .5), .07 * gel(t, D, 1, 1.2), 0)}
    for sn, s in SISI.items():
        o['paha_' + sn] = (-1.5, -s * .06, 0); o['betis_' + sn] = (1.5, 0, 0); o['kaki_' + sn] = (0, 0, 0)
        o['lengan_atas_' + sn] = (-.2 + .02 * gel(t, D, 1, s), 0, -s * .46)
        o['lengan_bawah_' + sn] = (-.8, 0, 0); o['tangan_' + sn] = (.15, 0, 0)
        o['bahu_' + sn] = (0, 0, s * .012 * gel(t, D))
    o['lengan_atas_kanan'] = (-.45 + .02 * gel(t, D, 1, -1), 0, .3)
    o['lengan_bawah_kanan'] = (-.75, 0, 0); o['tangan_kanan'] = (.35, 0, 0)
    return o

def geser_tanah(W, bebas):
    if bebas: return 0.0
    hs = np.array([W[f][1, 3] for f in ('kaki_kanan', 'kaki_kiri')]); b = .012
    mm = -b * np.log(np.sum(np.exp(-(hs - hs.min()) / b))) + hs.min()
    return c['y_kaki'] - mm

def titik_pegangan(off):
    W = m.fk({kk: v for kk, v in off.items() if kk != 'tongkat'})
    return W, W['tongkat'][:3, 3]

def buat_klip(nama, D, pose, bebas=False, L=None):
    def fn(t):
        off = gabung(pose(t), kerangka=c['kerangka'])
        W, pg = titik_pegangan(off)
        s = geser_tanah(W, bebas)
        geser = 0.0
        if bebas:   # duduk: tongkat meluncur di genggaman sampai ujungnya menyentuh lantai
            geser = L * MIRING[1, 1] - pg[1] + .004
        Wd = np.eye(4); Wd[:3, :3] = MIRING; Wd[:3, 3] = pg + np.array([0, geser, 0])
        Wp = W['tangan_kanan'] @ inv(W0['tangan_kanan']) @ W0['tongkat']
        off['tongkat'] = inv(Wp) @ Wd
        if bebas: off['_bebas'] = True
        return off
    return (nama, D, fn, True), fn

# panjang tongkat: ujung tepat menyentuh lantai di titik terendah pegangan (Diam, Jalan, Lambai)
_pre = [buat_klip('Diam', 3.0, p_diam)[1], buat_klip('Jalan', 1.45, p_jalan)[1]]
low = 9.0
for fn_, D_ in zip(_pre, (3.0, 1.45)):
    for t in np.linspace(0, D_, 60):
        off = fn_(t); W, pg = titik_pegangan(off); low = min(low, pg[1] + geser_tanah(W, False))
lam = lambai_kiri()
for t in np.linspace(0, lam[1], 60):
    off = lam[2](t); W, pg = titik_pegangan(off); low = min(low, pg[1] + geser_tanah(W, False))
L = (low - .002) / MIRING[1, 1]

def lambai_tongkat():
    nm, D, f, lp = lam
    def fn(t):
        off = f(t); W, pg = titik_pegangan(off)
        Wd = np.eye(4); Wd[:3, :3] = MIRING; Wd[:3, 3] = pg
        off['tongkat'] = inv(W['tangan_kanan'] @ inv(W0['tangan_kanan']) @ W0['tongkat']) @ Wd
        return off
    return (nm, D, fn, lp)

tg = Bagian(B, res=.0028, segitiga=2600); tg.perhalus = 1
r = .0125 * k
tg.tambah(kapsul(G + np.array([0, -.03 * k, 0]), G + np.array([0, .045 * k, 0]), r * 1.05), None, 'kayu', k=.006)
tg.tambah(elips(G + np.array([0, .05 * k, 0]), np.array([.022, .019, .022]) * k), None, 'kayu', k=.008)   # kepala tongkat bulat
tg.tambah(kapsul(G + np.array([0, -.03 * k, 0]), G - np.array([0, L - .03, 0]), r, r * .9), None, 'kayu', k=.006)
tg.tambah(kapsul(G - np.array([0, L - .04, 0]), G - np.array([0, L - r * 1.05, 0]), r * 1.15), None, 'karet', k=.003)
m.pasang(tg, 'tongkat')

if __name__ == '__main__':
    klip = [buat_klip('Diam', 3.0, p_diam)[0], buat_klip('Jalan', 1.45, p_jalan)[0], lambai_tongkat(),
            buat_klip('Duduk', 3.0, p_duduk, bebas=True, L=L)[0]]
    print('panjang tongkat', round(L, 3))
    print(tulis_glb(os.path.join(sys.argv[1], 'kakek.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    segitiga=10000, info={'nama': 'Kakek', 'versi': '2.0', 'kategori': 'manusia'}))
