"""Montir v2.0 (halus): montir laki-laki berkumis, topi baseball merah, pakaian kerja (overall) biru berpita kuning pantul (cat),
sarung tangan oranye, sepatu bot hitam, bantalan lutut, noda oli. Kunci inggris (dua ujung) di tangan kanan, kotak perkakas merah di tangan kiri.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Memperbaiki (memutar baut dengan kunci), Memeriksa (membungkuk memeriksa lalu mengetuk).
python3 montir.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (kumis, mata, mulut tetap tajam
    saat dilihat dari dekat) tanpa menambah segitiga di badan."""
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


B = bahan({'kulit': '#c48a5f', 'rambut': '#1b1411', 'atas': '#2f5ea6', 'bawah': '#28528f', 'sepatu': '#24262b', 'kaos': '#d9dde2',
           'kuning': '#f2c81c', 'topi': '#cf3b2c', 'topi2': '#a82c20', 'sarung': '#ee8a1f', 'sabuk': '#3a2a1e', 'logam': '#c2c9d0',
           'baja': '#9aa4ae', 'karet': '#2a2d33', 'kotak': '#d23a2f', 'kotak2': '#9e271f', 'kumis': '#1d1511', 'lutut': '#3b4350',
           'noda': '#4b4038', 'jahit': '#22457d', 'sol': '#8c8f96', 'label': '#f4f1e6'},
          {'sepatu': .5, 'rambut': .65, 'baja': .28, 'logam': .3, 'karet': .75, 'kotak': .4, 'kotak2': .45, 'topi': .65, 'topi2': .7,
           'sarung': .6, 'kuning': .5, 'noda': .9})
m = ModelWajah('Montir', B)
c = tubuh(m, dict(tinggi_total=1.74, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=1.08, perut=1.08))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 0; m.perhalus = 2; m.sisi_maks = .055
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# bahu: warna pakaian menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- pakaian kerja: kerah V (kaus abu terang) + leher bulat, ritsleting, saku dada, papan nama, sabuk, bantalan lutut, sepatu bot
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - 1.31 * k) * .6, 1.31 * k - Q[:, 1], Q[:, 1] - 1.45 * k, .02 * k - Q[:, 2]]),
             P(-.2, 1.1, 0), P(.2, 1.5, .3)), 'kaos')
m.cat(elips(P(0, 1.445, .075), np.array([.062, .085, .12]) * k), 'kulit')
sabuk(m, c, y=1.035, lebar=.032, bahan='sabuk')
m.cat(kotak((0, 1.035 * k, .1 * k), (.042 * k, .038 * k, .2), .004 * k), 'logam')                  # gesper
m.cat(kotak(P(.088, 1.3, .125), np.array([.07, .07, .08]) * k, .006 * k), 'jahit')                  # saku dada
for s_ in (-1, 1):
    m.cat(elips(P(s_ * .098, .49, .067), np.array([.05, .062, .03]) * k), 'lutut')                   # bantalan lutut
for (x, y, z, r) in ((.11, .66, .08, .022), (-.1, .78, .09, .02)):
    m.cat(elips(P(x, y, z), np.array([r * 1.5, r, .03]) * k), 'noda')                                # noda oli
m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .028 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')

# pita pantul kuning: di lengan atas, pinggang dan betis (cat melingkar)
for sn in ('kanan', 'kiri'):
    sh_, el_, wr_, d_, d2_ = c['arah_lengan'][sn]
    a0 = sh_ + (el_ - sh_) * .45; a1 = sh_ + (el_ - sh_) * .6
    m.cat(kapsul(a0, a1, .068 * k), 'kuning')
    m.cat(kapsul(wr_ - d2_ * .028 * k, wr_ + d2_ * .13 * k, .062 * k), 'sarung')                   # sarung tangan oranye
    s_ = SISI[sn]
    m.cat(daerah(lambda Q, s_=s_: np.maximum(np.abs(Q[:, 1] - .3 * k) - .027 * k, np.abs(Q[:, 0] - s_ * .099 * k) - .1 * k), P(-.3, .25, -.3), P(.3, .35, .3)), 'kuning')
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - 1.2 * k) - .026 * k, np.abs(Q[:, 0]) - .2 * k), P(-.4, 1.1, -.4), P(.4, 1.3, .4)), 'kuning')   # pita dada

# kumis & alis tebal & noda oli di pipi (cat)
for s_ in (-1, 1):
    m.cat(elips(H(s_ * .021, -.038, .11), np.array([.024, .0085, .04]) * kh), 'kumis')
    m.cat(elips(H(s_ * .047, .044, .107), np.array([.03, .0075, .04]) * kh), 'rambut')
m.cat(elips(H(-.075, -.012, .09), np.array([.016, .009, .04]) * kh), 'noda')

# ---- topi baseball (aksesori kaku di kepala): kubah merah, lidah di depan, kancing, pita rendah
tp = Bagian(B, res=.0021, segitiga=3200); tp.perhalus = 0
_dome = elips(H(0, .078, -.024), np.array([.138, .116, .162]) * kh)
def _kubah(Q):
    zr = (Q[:, 2] - HC[2]) / kh
    tepi = HC[1] + (.055 + .42 * np.minimum(zr, 0)) * kh
    return smax(_dome.d(Q), tepi - Q[:, 1], .004)
tp.tambah(Bentuk(_kubah, _dome.lo, _dome.hi), None, 'topi', k=.008)
tp.tambah(elips(H(0, .062, .15), np.array([.098, .012, .086]) * kh, rotx(.2)), None, 'topi2', k=.006)
tp.tambah(elips(H(0, .183, -.012), np.array([.012, .008, .012]) * kh), None, 'topi2', k=.004)
m.pasang(tp, 'kepala')

# ---- kunci inggris di tangan kanan: gagang pipih, kepala terbuka (C) dan kepala cincin di ujung belakang
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
n_ = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n_, d2); zf *= np.sign(zf[2])
G = wr + d2 * .075 * k
w = zf * .94 - np.array([0, 1, 0]) * .34 - n_ * .02; w /= np.linalg.norm(w)
n2 = n_ - (n_ @ w) * w; n2 /= np.linalg.norm(n2)
h2 = np.cross(n2, w); h2 /= np.linalg.norm(h2)
Rw = np.stack([n2, w, h2], 1)
T = G + w * .29 * k
kn = Bagian(B, res=.0022, segitiga=1700); kn.perhalus = 0
kn.tambah(kotak(G + w * .1 * k, np.array([.014, .34, .03]) * k, .005 * k, Rw), None, 'baja', k=.003)
kn.tambah(silinder(T - n2 * .0075 * k, T + n2 * .0075 * k, .052 * k, .005 * k), None, 'baja', k=.004)
kn.kurang(kotak(T + w * .052 * k, np.array([.05, .07, .034]) * k, .002 * k, Rw), k=.002)
B0 = G - w * .085 * k
kn.tambah(silinder(B0 - n2 * .0075 * k, B0 + n2 * .0075 * k, .034 * k, .004 * k), None, 'baja', k=.004)
kn.kurang(silinder(B0 - n2 * .03 * k, B0 + n2 * .03 * k, .016 * k, .001), k=.002)
kn.cat(daerah(lambda Q: np.maximum(np.abs((Q - G) @ w - .015 * k) - .07 * k, np.linalg.norm(np.cross(Q - G, w), axis=1) - .045 * k), G - 1, G + 1), 'karet')   # genggaman karet
kn.cat(kotak(T + n2 * .0076 * k, np.array([.002, .09, .09]) * k, .001, Rw), 'logam')
m.pasang(kn, 'tangan_kanan')

# ---- kotak perkakas merah di tangan kiri (menggantung dari pegangan; digeser ke luar agar tidak menembus paha)
sh2, el2, wr2, dL, d2L = c['arah_lengan']['kiri']
nL = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zL = np.cross(nL, d2L); zL *= np.sign(zL[2])
a = d2L / np.linalg.norm(d2L)
G2 = wr2 + a * .06 * k
out = -nL * .05 * k
Bt = G2 + a * .1 * k + out                           # tengah sisi atas kotak
RB = np.stack([nL, a, zL], 1)
tb = Bagian(B, res=.003, segitiga=1500); tb.perhalus = 0
cbx = Bt + a * .075 * k
tb.tambah(kotak(cbx, np.array([.1, .15, .27]) * k, .012 * k, RB), None, 'kotak', k=.004)
tb.cat(daerah(lambda Q: np.abs((Q - cbx) @ a + .004 * k) - .005 * k, cbx - 1, cbx + 1), 'kotak2')      # garis tutup
for s_ in (-1, 1):
    tb.cat(kotak(cbx + zL * s_ * .06 * k + a * .005 * k, np.array([.108, .03, .02]) * k, .002, RB), 'logam')   # pengunci
th = np.linspace(0, np.pi, 15)
gagang = [Bt + a * .006 * k + zL * (-.1 * k * np.cos(t_)) + (G2 - Bt) * np.sin(t_) + out * 0 for t_ in th]
gb = Bagian(B, res=.0019, segitiga=700); gb.perhalus = 0
gb.tambah(tabung_jalur(gagang, .0085 * k), None, 'logam', k=.002)
m.pasang(tb, 'tangan_kiri'); m.pasang(gb, 'tangan_kiri')


# ---- klip
def memperbaiki(D=6.6):
    """Membungkuk sedikit, tangan kanan memutar baut dengan kunci (bolak-balik), tangan kiri menahan."""
    rat = [(0, 0), (1.3, 0)] + [(1.5 + .62 * i, (.6 if i % 2 == 0 else -.6)) for i in range(7)] + [(D - .9, 0), (D, 0)]
    pdk = lambda v: [(0, 0), (1.0, v), (D - 1.0, v), (D, 0)]
    return aksi(c, 'Memperbaiki', D, {
        'lengan_atas_kanan': {'rx': pdk(-.62), 'rz': pdk(.16)},
        'lengan_bawah_kanan': {'rx': pdk(-.85)},
        'tangan_kanan': {'ry': rat, 'rx': pdk(.15)},
        'lengan_atas_kiri': {'rx': pdk(-.12), 'rz': pdk(.3)},
        'lengan_bawah_kiri': {'rx': pdk(-.2)},
        'badan': {'rx': pdk(.24)}, 'kepala': {'rx': pdk(.16), 'ry': [(0, 0), (1.3, .0), (2.4, .12), (4.0, -.1), (D - 1.0, 0), (D, 0)]},
        'paha_kiri': {'rx': pdk(-.28)}, 'paha_kanan': {'rx': pdk(-.34)},
        'betis_kiri': {'rx': pdk(.45)}, 'betis_kanan': {'rx': pdk(.55)},
        'kaki_kiri': {'rx': pdk(-.17)}, 'kaki_kanan': {'rx': pdk(-.2)},
    }, masuk=1.0, keluar=1.0)

def memeriksa(D=6.4):
    """Membungkuk dalam, menoleh kiri-kanan memeriksa, lalu mengetuk tiga kali dengan kunci."""
    pdk = lambda v: [(0, 0), (1.1, v), (D - 1.1, v), (D, 0)]
    ketuk = [(0, 0), (1.1, -.55)] + [(2.9 + .5 * i, (-.55 if i % 2 == 0 else -.98)) for i in range(6)] + [(D - 1.1, -.55), (D, 0)]
    return aksi(c, 'Memeriksa', D, {
        'badan': {'rx': pdk(.5)},
        'kepala': {'rx': pdk(-.42), 'ry': [(0, 0), (1.1, 0), (1.8, .42), (2.5, -.42), (3.1, 0), (D - 1.1, 0), (D, 0)]},
        'paha_kiri': {'rx': pdk(-.5)}, 'paha_kanan': {'rx': pdk(-.5)},
        'betis_kiri': {'rx': pdk(.85)}, 'betis_kanan': {'rx': pdk(.85)},
        'kaki_kiri': {'rx': pdk(-.35)}, 'kaki_kanan': {'rx': pdk(-.35)},
        'lengan_atas_kanan': {'rx': pdk(-.5), 'rz': pdk(.12)},
        'lengan_bawah_kanan': {'rx': ketuk},
        'tangan_kanan': {'rx': pdk(.1)},
        'lengan_atas_kiri': {'rx': pdk(-.1), 'rz': pdk(.34)},
        'lengan_bawah_kiri': {'rx': pdk(-.25)},
    }, masuk=1.0, keluar=1.0)


if __name__ == '__main__':
    klip = [diam(c, 3.4), jalan(c, 1.05), memperbaiki(), memeriksa()]
    print(tulis_glb(os.path.join(sys.argv[1], 'montir.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Montir', 'versi': '2.0', 'kategori': 'profesi'}))
