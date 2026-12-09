"""Perawat v2.0 (halus): perawat perempuan berambut dikuncir, topi perawat putih berlambang plus hijau, seragam merah muda
berkerah V putih (cat), celana putih, sepatu putih. Termometer digital di tangan kanan, kotak P3K putih bertanda plus hijau
di tangan kiri.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Memeriksa (mengukur suhu, menatap layar, mengangguk), Lambai.
python3 perawat.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut, lambang topi tetap tajam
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


B = bahan({'kulit': '#c98a62', 'rambut': '#2a1a14', 'atas': '#f2a2bb', 'bawah': '#f4f6f8', 'sepatu': '#f1f2f4',
           'putih2': '#ffffff', 'hijau': '#2e9b5a', 'garis': '#e07f9f', 'abu': '#c3cbd3', 'saku': '#e68aa9', 'topi': '#fbfbfd', 'logam': '#b9c1c9',
           'termo': '#eaf0f3', 'layar': '#a8e6b4', 'angka': '#2c5a3d', 'merah': '#e0524b', 'kotak': '#f7f8fa', 'gagang': '#8c96a0'},
          {'sepatu': .35, 'rambut': .65, 'termo': .35, 'kotak': .45, 'logam': .3})
m = ModelWajah('Perawat', B)
c = tubuh(m, dict(tinggi_total=1.6, lengan='pendek', bawah='celana', rambut='kuncir', bahu_lebar=.92, perut=.92))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.perhalus = 2; m.sisi_maks = .05
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# bahu: warna seragam menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .058 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- seragam (semua cat): kerah V putih berpinggir, leher V kulit, saku, papan nama, kancing, pita lengan
def vleher(Q, apex, lebar):
    return np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - apex * k) * lebar, apex * k - Q[:, 1], Q[:, 1] - 1.45 * k, .02 * k - Q[:, 2]])
m.cat(daerah(lambda Q: vleher(Q, 1.31, 1.0), P(-.2, 1.1, 0), P(.2, 1.5, .3)), 'putih2')     # kerah putih
m.cat(daerah(lambda Q: vleher(Q, 1.345, .62), P(-.2, 1.1, 0), P(.2, 1.5, .3)), 'kulit')      # leher V
m.cat(kotak((.095 * k, 1.1 * k, .1 * k), (.075 * k, .07 * k, .2), .006 * k), 'saku')                  # saku dada kiri (tambalan)
m.cat(kotak((-.095 * k, 1.2 * k, .1 * k), (.08 * k, .04 * k, .2), .006 * k), 'putih2')                # papan nama
m.cat(kotak((-.095 * k, 1.2 * k, .1 * k), (.05 * k, .012 * k, .2), .002 * k), 'hijau')
for y in (1.2, 1.1, 1.0):                                                                    # kancing tengah
    m.cat(elips((0, y * k, .115 * k), (.011 * k, .011 * k, .06)), 'putih2')
# pita putih di ujung lengan pendek
for sn in ('kanan', 'kiri'):
    sh_, el_, wr_, d_, d2_ = c['arah_lengan'][sn]
    mid_ = sh_ + (el_ - sh_) * .55
    def pita(Q, sh_=sh_, el_=el_, mid_=mid_):
        u = (el_ - sh_) / np.linalg.norm(el_ - sh_); t = (Q - mid_) @ u
        rad = np.linalg.norm(np.cross(Q - mid_, u), axis=1)
        return np.maximum(np.abs(t + .016 * k) - .009 * k, rad - .09 * k)
    m.cat(daerah(pita, mid_ - .3, mid_ + .3), 'putih2')

# ---- topi perawat (aksesori kaku di kepala): pita rata miring ke depan, lambang plus hijau di depan
Rc = rotx(.34)
cc = H(0, .15, .05)
tp = Bagian(B, res=.0024, segitiga=3200); tp.perhalus = 2
tp.tambah(kotak(cc, np.array([.23, .05, .14]) * kh, .02 * kh, Rc), None, 'topi', k=.006)
tp.tambah(kotak(cc + Rc[:, 1] * .024 * kh - Rc[:, 2] * .012 * kh, np.array([.19, .035, .1]) * kh, .016 * kh, Rc), None, 'topi', k=.006)
fc = cc + Rc[:, 2] * .07 * kh
tp.cat(kotak(fc, np.array([.034, .0105, .02]) * kh, .0015 * kh, Rc), 'hijau')
tp.cat(kotak(fc, np.array([.0105, .034, .02]) * kh, .0015 * kh, Rc), 'hijau')
m.pasang(tp, 'kepala')
# ---- termometer digital di tangan kanan (aksesori kaku)
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
n_ = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n_, d2); zf *= np.sign(zf[2])
G = wr + d2 * .075 * k
u = zf * .9 + np.array([0, 1, 0]) * .3 - n_ * .05; u /= np.linalg.norm(u)
Rt = sumbu(u, n_)         # sumbu y = u
tm = Bagian(B, res=.0016, segitiga=1600); tm.perhalus = 2
tm.tambah(kapsul(G - u * .08 * k, G + u * .15 * k, .0135 * k, .012 * k), None, 'termo', k=.002)
tm.tambah(kapsul(G + u * .15 * k, G + u * .2 * k, .012 * k, .0045 * k), None, 'logam', k=.002)       # ujung sensor
tm.tambah(elips(G - u * .082 * k, .0135 * k), None, 'termo', k=.002)
zn = np.cross(u, n_); zn /= np.linalg.norm(zn)                                    # sisi layar menghadap pemakai (-n_ ke tubuh): pakai n_
lay = G + u * .035 * k
tm.cat(kotak(lay + zn * 0.0 + (-n_) * .0115 * k, np.array([.022, .06, .02]) * k, .003 * k, np.stack([zn, u, -n_], 1)), 'layar')
tm.cat(kotak(lay + (-n_) * .0125 * k, np.array([.009, .036, .006]) * k, .001 * k, np.stack([zn, u, -n_], 1)), 'angka')
m.pasang(tm, 'tangan_kanan')

# ---- kotak P3K di tangan kiri (aksesori kaku): kotak putih bertanda plus hijau, gagang di atas
sh2, el2, wr2, d_, d2_ = c['arah_lengan']['kiri']
nL = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zL = np.cross(nL, d2_); zL *= np.sign(zL[2])
a = d2_ / np.linalg.norm(d2_)
G2 = wr2 + a * .07 * k
Rm = G2 + a * .1 * k              # sisi atas kotak
pc = Rm + a * .082 * k            # pusat kotak
RL = np.stack([nL, a, zL], 1)
bx = Bagian(B, res=.0024, segitiga=3200); bx.perhalus = 2
bx.tambah(kotak(pc, np.array([.085, .165, .25]) * k, .012 * k, RL), None, 'kotak', k=.003)
bx.cat(kotak(pc - nL * .0425 * k, np.array([.012, .075, .022]) * k, .001 * k, RL), 'hijau')      # plus hijau (sisi luar kiri)
bx.cat(kotak(pc - nL * .0425 * k, np.array([.012, .022, .075]) * k, .001 * k, RL), 'hijau')
bx.cat(kotak(pc + nL * .0425 * k, np.array([.012, .075, .022]) * k, .001 * k, RL), 'hijau')      # plus hijau (sisi dalam)
bx.cat(kotak(pc + nL * .0425 * k, np.array([.012, .022, .075]) * k, .001 * k, RL), 'hijau')
for s_ in (-1, 1):
    bx.cat(kotak(pc + zL * s_ * .125 * k + a * .02 * k, np.array([.03, .018, .012]) * k, .002 * k, RL), 'logam')   # kunci jepit
m.pasang(bx, 'tangan_kiri')
gh = Bagian(B, res=.0019, segitiga=700); gh.perhalus = 0
th = np.linspace(0, np.pi, 15)
bail = [Rm + zL * .075 * k * np.cos(t) - a * .1 * k * np.sin(t) for t in th]
gh.tambah(tabung_jalur(bail, .0085 * k), None, 'gagang', k=.002)
m.pasang(gh, 'tangan_kiri')


# ---- klip
def memeriksa(D=6.0):
    """Tangan kanan mengangkat termometer ke depan (mengukur suhu), berbunyi bip kecil, ditarik dan dibaca; kepala menatap, mengangguk."""
    def lt(a_, b_, v): return [(0, 0), (a_, v), (D - b_, v), (D, 0)]
    bip = [(0, 0), (1.3, 0), (2.0, 0), (2.25, .035), (2.55, -.035), (2.85, .035), (3.15, 0)] + [(3.6, 0), (D - 1.0, 0), (D, 0)]
    return aksi(c, 'Memeriksa', D, {
        'lengan_atas_kanan': {'rx': [(0, 0), (1.3, -1.05), (3.15, -1.05), (3.9, -.55), (4.6, -.5), (D, 0)],
                              'rz': [(0, 0), (1.3, .2), (3.15, .2), (3.9, .15), (4.6, .15), (D, 0)]},
        'lengan_bawah_kanan': {'rx': [(0, 0), (1.3, -1.25), (3.0, -1.25), (3.9, -1.5), (4.6, -1.5), (D, 0)]},
        'tangan_kanan': {'rx': bip, 'ry': [(0, 0), (1.3, .1), (3.0, .1), (3.9, -.25), (4.6, -.25), (D, 0)]},
        'lengan_atas_kiri': {'rx': lt(1.2, 1.0, -.1), 'rz': lt(1.2, 1.0, -.05)},
        'lengan_bawah_kiri': {'rx': lt(1.2, 1.0, -.22)},
        'kepala': {'rx': [(0, 0), (1.3, .06), (3.0, .08), (3.4, .3), (3.8, .12), (4.3, .3), (4.6, .22), (D, 0)],
                   'ry': [(0, 0), (1.3, -.12), (3.0, -.12), (3.9, -.22), (4.6, -.22), (D, 0)]},
        'badan': {'rx': lt(1.3, 1.0, .05), 'ry': [(0, 0), (1.3, -.08), (3.0, -.08), (3.9, -.12), (4.6, -.12), (D, 0)]},
    }, masuk=1.0, keluar=1.0)


if __name__ == '__main__':
    klip = [diam(c, 3.2), jalan(c, 1.1), memeriksa(), lambai(c, 2.6)]
    print(tulis_glb(os.path.join(sys.argv[1], 'perawat.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Perawat', 'versi': '2.0', 'kategori': 'profesi'}))
