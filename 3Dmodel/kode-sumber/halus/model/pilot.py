"""Pilot v2.0 (halus): pilot laki-laki berkulit sawo matang, topi pilot biru tua berlidah hitam dengan pita dan lencana polos, jas biru tua
berkancing emas, kemeja putih berdasi hitam, tiga garis emas di pundak dan di ujung lengan, celana biru tua, sepatu hitam,
koper pilot cokelat bergagang di tangan kiri. Kancing, dasi, garis emas, saku, wajah = cat (tanpa lambang resmi).
Tulang: 18 tulang standar. Klip: Diam, Jalan, Hormat (tangan kanan memberi hormat ke topi), Pesawat Tangan (tangan kanan meluncurkan
pesawat khayalan, badan mengikuti).
python3 pilot.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut tetap tajam saat dilihat dari dekat)."""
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


class BagianRata(Bagian):
    """Bagian yang segitiganya dibagi merata (sisi) sebelum warna dipotong: bidang datar tidak 'berbantal' dan batas cat rapi."""
    def __init__(s, *a, sisi=None, **k):
        Bagian.__init__(s, *a, **k); s.sisi_rata = sisi
    def _perhalus_batas(s, V, F, N, res=.008):
        V, F, N = Model._perhalus_batas(s, V, F, N, res)
        for _ in range(6 if s.sisi_rata else 0):
            Lm = np.max([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 0)
            mk = Lm > s.sisi_rata
            if not mk.any(): break
            V, F, N = s._pecah(V, F, N, mk)
        return V, F, N


B = bahan({'kulit': '#c98b62', 'rambut': '#1a1411', 'atas': '#27427c', 'bawah': '#141b30', 'sepatu': '#17161a', 'sol': '#2f2f35',
           'kemeja': '#f4f6f8', 'dasi': '#15171d', 'emas': '#e1b13a', 'topi': '#1d2e55', 'topi2': '#15161b', 'pita': '#e1b13a',
           'koper': '#4a3426', 'koper2': '#6a4c37', 'logam': '#c7ced6', 'gagang': '#2c231d', 'sticker': '#4aa3d8', 'sticker2': '#f3b13a', 'garis': '#2f4678'},
          {'sepatu': .4, 'rambut': .65, 'emas': .35, 'logam': .3, 'topi': .65, 'topi2': .35, 'koper': .55, 'koper2': .5, 'kemeja': .7, 'sol': .8})
m = ModelWajah('Pilot', B)
c = tubuh(m, dict(tinggi_total=1.78, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=1.06, perut=1.0))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 1; m.perhalus = 3; m.sisi_maks = .06
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# bahu: warna jas menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- kemeja putih berdasi di dalam jas (cat): V jas terbuka, dasi hitam, kancing emas, saku
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - 1.16 * k) * .42, 1.16 * k - Q[:, 1], Q[:, 1] - 1.45 * k, .02 * k - Q[:, 2]]),
             P(-.2, 1.1, 0), P(.2, 1.5, .3)), 'kemeja')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (.012 * k + (1.42 * k - Q[:, 1]) * .05), 1.2 * k + np.abs(Q[:, 0]) * 1.2 - Q[:, 1], Q[:, 1] - 1.42 * k, .02 * k - Q[:, 2]]),
             P(-.1, 1.1, 0), P(.1, 1.5, .4)), 'dasi')
for y in (1.17, 1.09, 1.01):
    m.cat(elips((.052 * k, y * k, .125 * k), (.01 * k, .01 * k, .06)), 'emas')
    m.cat(elips((-.052 * k, y * k, .125 * k), (.01 * k, .01 * k, .06)), 'emas')
m.cat(kotak((0, 1.11 * k, .14 * k), (.006 * k, .28 * k, .1), .002 * k), 'garis')          # belahan jas
m.cat(daerah(lambda Q: np.maximum.reduce([.9 * k - Q[:, 1], Q[:, 1] - 1.05 * k, np.abs(Q[:, 0]) - .2 * k]), P(-.3, .8, -.3), P(.3, 1.1, .3)), 'atas')
# ---- garis emas: tiga di pundak (kiri-kanan) dan tiga melingkar di ujung lengan
for s_ in (-1, 1):
    for j in (-1, 0, 1):
        m.cat(kotak((s_ * .165 * k * 1.06, 1.435 * k, (-.01 + j * .03) * k), (.085 * k, .04 * k, .013 * k), .002 * k, roty(-s_ * .12)), 'emas')
for sn in ('kanan', 'kiri'):
    sh_, el_, wr_, d_, d2_ = c['arah_lengan'][sn]
    for tb in (.05, .078, .106):
        cb = wr_ - d2_ * tb * k
        def pita(Q, cb=cb, d2_=d2_):
            u = (Q - cb) @ d2_; rad = np.linalg.norm(np.cross(Q - cb, d2_), axis=1)
            return np.maximum(np.abs(u) - .0075 * k, rad - .075 * k)
        m.cat(daerah(pita, cb - .3, cb + .3), 'emas')
# ---- sepatu hitam
m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .028 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')
# ---- topi pilot (aksesori kaku di kepala): kubah biru tua, lidah hitam, pita hitam, lencana bundar polos
tp = Bagian(B, res=.0018, segitiga=2600); tp.perhalus = 1
_dome = elips(H(0, .082, -.02), np.array([.142, .118, .165]) * kh)
def _kubah(Q):
    zr = (Q[:, 2] - HC[2]) / kh
    tepi = HC[1] + (.056 + .42 * np.minimum(zr, 0)) * kh
    return smax(_dome.d(Q), tepi - Q[:, 1], .004)
tp.tambah(Bentuk(_kubah, _dome.lo, _dome.hi), None, 'topi', k=.008)
tp.tambah(elips(H(0, .064, .152), np.array([.1, .012, .088]) * kh, rotx(.22)), None, 'topi2', k=.006)      # lidah hitam
tp.cat(daerah(lambda Q: np.abs(Q[:, 1] - (HC[1] + .074 * kh)) - .017 * kh, H(-.3, .04, -.3), H(.3, .11, .3)), 'topi2')    # pita hitam
tp.cat(elips(H(0, .109, .141), np.array([.026, .022, .03]) * kh), 'pita')                                # lencana bundar polos
m.pasang(tp, 'kepala')

# ---- koper pilot di tangan kiri (aksesori kaku): kotak cokelat, pinggiran, kunci emas, gagang
def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, np.stack([n, d2, zf], 1), zf
wr2, a, nL, RL, zL = kerangka_tangan('kiri')
G2 = wr2 + a * .07 * k
Rm = G2 + a * .1 * k
pc = Rm + a * .09 * k
bx = BagianRata(B, res=.002, segitiga=1500, sisi=.022); bx.perhalus = 1
bx.tambah(kotak(pc, np.array([.1, .18, .28]) * k, .02 * k, RL), None, 'koper', k=.004)
bx.cat(kotak(pc - nL * .05 * k, np.array([.008, .1, .17]) * k, .001 * k, RL), 'sticker')              # stiker di sisi luar
for s_ in (-1, 1):
    bx.cat(kotak(pc + zL * s_ * .13 * k + a * .0, np.array([.04, .034, .014]) * k, .002 * k, RL), 'emas')     # kunci emas
gh = Bagian(B, res=.0019, segitiga=800); gh.perhalus = 0
th = np.linspace(0, np.pi, 15)
bail = [Rm + zL * .07 * k * np.cos(t) - a * .1 * k * np.sin(t) for t in th]
gh.tambah(tabung_jalur(bail, .0095 * k), None, 'gagang', k=.002)
m.pasang(bx, 'tangan_kiri'); m.pasang(gh, 'tangan_kiri')


# ---- klip
def hormat(D=5.0):
    """Tangan kanan memberi hormat ke lidah topi, badan tegak, lalu diturunkan."""
    def lt(a_, b_, v): return [(0, 0), (a_, v), (D - b_, v), (D, 0)]
    return aksi(c, 'Hormat', D, {
        'lengan_atas_kanan': {'rx': lt(1.2, 1.1, -1.3), 'rz': lt(1.2, 1.1, -1.45)},
        'lengan_bawah_kanan': {'rx': lt(1.2, 1.1, -1.9)},
        'tangan_kanan': {'rx': lt(1.2, 1.1, .1)},
        'lengan_atas_kiri': {'rz': lt(1.2, 1.1, -.06)},
        'badan': {'rx': lt(1.2, 1.1, -.04)},
        'kepala': {'rx': lt(1.2, 1.1, -.06)},
    }, masuk=1.0, keluar=1.0)

def pesawat(D=6.0):
    """Tangan kanan terbuka diluncurkan ke depan-atas seperti pesawat lepas landas, badan dan kepala mengikuti, lalu kembali."""
    arc = lambda v0, v1, v2: [(0, 0), (.9, v0), (1.9, v0), (3.0, v1), (4.2, v2), (D - .9, v2), (D, 0)]
    return aksi(c, 'Pesawat Tangan', D, {
        'lengan_atas_kanan': {'rx': arc(-.85, -1.25, -1.6), 'rz': arc(.5, .6, .75)},
        'lengan_bawah_kanan': {'rx': arc(-.55, -.3, -.1)},
        'tangan_kanan': {'rx': arc(0, -.25, -.4), 'rz': arc(.0, -.3, -.5), 'ry': arc(0, .2, .35)},
        'lengan_atas_kiri': {'rz': [(0, 0), (.9, -.06), (D - .9, -.06), (D, 0)]},
        'badan': {'rx': arc(.02, -.04, -.1), 'ry': arc(-.1, -.2, -.28)},
        'kepala': {'rx': arc(0, -.12, -.2), 'ry': arc(.12, .28, .38)},
    }, masuk=.9, keluar=.9)


if __name__ == '__main__':
    klip = [diam(c, 3.6), jalan(c, 1.1), hormat(), pesawat()]
    print(tulis_glb(os.path.join(sys.argv[1], 'pilot.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0072, segitiga=2000, info={'nama': 'Pilot', 'versi': '2.0', 'kategori': 'profesi'}))
