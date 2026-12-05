"""Nelayan v2.0 (halus): nelayan laki-laki berkumis, topi bucket krem berpita biru, kaus belang biru-putih,
celana hijau zaitun digulung, sepatu bot kuning, tali pinggang. Joran pancing (dua ruas yang melentur, tali menjuntai
dengan pelampung merah-putih) di tangan kanan, ember berisi ikan di tangan kiri.
Tulang: 18 tulang standar + joran, joran2, tali. Klip: Diam, Jalan, Memancing (lempar, tunggu, ikan menyambar, tarik), Lambai.
python3 nelayan.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *

class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (kumis, mata, pita topi tetap tajam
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

B = bahan({'kulit': '#b9784e', 'rambut': '#1d1612', 'atas': '#f3f1ea', 'bawah': '#6c7a4e', 'sepatu': '#e6b52a',
           'garis': '#25456f', 'topi': '#eee4c6', 'pita': '#25456f', 'tali': '#8a6a3c', 'kumis': '#241a14',
           'kayu': '#9b6a38', 'gabus': '#d8b27a', 'senar': '#d9dde2', 'merah': '#e0392f', 'putih2': '#f6f6f2',
           'logam': '#aeb6bf', 'ember': '#3f7fb5', 'ember2': '#2d628f', 'dalam': '#1b3550', 'ikan': '#9eb6c9', 'ikan2': '#e9eef2', 'sirip': '#e08a3c'},
          {'sepatu': .35, 'rambut': .7, 'kayu': .5, 'ember': .4, 'ember2': .45, 'ikan': .3, 'logam': .3, 'senar': .4})
del B['pipi']
m = ModelWajah('Nelayan', B)
c = tubuh(m, dict(tinggi_total=1.68, lengan='pendek', bawah='celana', rambut='pendek', bahu_lebar=1.04, perut=1.05))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .098 * k; m.lanjut = 0; m.perhalus = 2; m.sisi_maks = .04
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)   # bahu: warna kaus menang di dekat leher

# ---- topi bucket (aksesori kaku di kepala): mahkota bulat + pinggiran miring ke bawah, pita biru (cat)
tp = Bagian(B, res=.0042, segitiga=1000); tp.perhalus = 1
tp.tambah(silinder(H(0, .075, -.01), H(0, .19, -.012), .128 * kh, .03 * kh), None, 'topi', k=.012)
tp.tambah(kerucut_elips(H(0, .118, 0)[1], H(0, .072, 0)[1], (.13 * kh, .135 * kh), (.215 * kh, .22 * kh), .012 * kh, c=(0, HC[2] - .012 * kh)), None, 'topi', k=.01)
tp.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - H(0, .122, 0)[1]) - .016 * kh, -(np.hypot(Q[:, 0], Q[:, 2] - HC[2] + .011 * kh) - .124 * kh)),
              HC - .5, HC + .5), 'pita')
m.pasang(tp, 'kepala')
# ---- kumis (cat)
for s_ in (-1, 1):
    m.cat(elips(H(s_ * .021, -.038, .11), np.array([.024, .0085, .04]) * kh), 'kumis')
# ---- kaus belang (cat bidang rata): torso + lengan baju; tali pinggang; celana digulung; sepatu bot
sp = .104 * k; lb = .046 * k
def belang(Q):
    ph = (Q[:, 1] / sp) % 1.0
    return np.abs(ph - .5) * sp - lb / 2
sh, el, wr, d, d2 = c['arah_lengan']['kanan']; shL, elL, wrL, dL, d2L = c['arah_lengan']['kiri']
def baju(Q):
    torso = np.maximum.reduce([np.abs(Q[:, 0]) - .2 * k, 1.04 * k - Q[:, 1], Q[:, 1] - 1.43 * k])
    lengan = []
    for (s_, e_, w_) in ((sh, el, wr), (shL, elL, wrL)):
        mid = s_ + (e_ - s_) * .55
        lengan.append(kapsul(s_, mid, .066 * k, .056 * k).d(Q))
    return np.minimum.reduce([torso] + lengan)
m.cat(daerah(lambda Q: np.maximum(belang(Q), baju(Q) + .004 * k), P(-.5, .9, -.5), P(.5, 1.5, .5)), 'garis')
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - 1.035 * k) - .016 * k, np.abs(Q[:, 0]) - .2 * k), P(-.4, 1.0, -.4), P(.4, 1.08, .4)), 'tali')   # tali pinggang
# leher bundar (cat kulit)
m.cat(elips(P(0, 1.445, .075), np.array([.062, .085, .12]) * k), 'kulit')
# celana digulung: betis ke bawah kulit, sepatu bot kuning dari bawah
m.cat(daerah(lambda Q: np.maximum(Q[:, 1] - .55 * k, -(Q[:, 1] - .17 * k)) + np.where(np.abs(Q[:, 0]) > .02, 0, 1), P(-.4, .1, -.4), P(.4, .7, .4)), 'kulit')
m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - .55 * k) - .014 * k, np.abs(Q[:, 0]) - .02), P(-.4, .4, -.4), P(.4, .7, .4)), 'bawah')   # lipatan gulungan

# ---- joran pancing: tangan kanan memegang gagang gabus; dua ruas (joran, joran2) melentur; tali + pelampung
n_ = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n_, d2); zf *= np.sign(zf[2])
G = wr + d2 * .075 * k
u = zf * .8 + np.array([0, 1, 0]) * .6 - n_ * .05; u /= np.linalg.norm(u)
T1 = G + u * .62                      # sambungan ruas
T2 = G + u * 1.2                     # ujung joran
m.tulang('joran', 'tangan_kanan', G); m.tulang('joran2', 'joran', T1); m.tulang('tali', 'joran2', T2)
r1 = Bagian(B, res=.0024, segitiga=1500); r1.perhalus = 0
r1.tambah(kapsul(G - u * .2 * k, G + u * .16 * k, .0155 * k, .0155 * k), None, 'gabus', k=.002)
r1.tambah(kapsul(G + u * .16 * k, T1, .0105 * k, .0075 * k), None, 'kayu', k=.002)
r1.tambah(silinder(G + u * .17 * k - n_ * .018 * k, G + u * .17 * k - n_ * .06 * k, .018 * k, .004 * k), None, 'logam', k=.002)   # kumparan
r1.tambah(kapsul(G + u * .17 * k - n_ * .06 * k - zf * .02 * k, G + u * .17 * k - n_ * .06 * k + zf * .02 * k, .006 * k), None, 'kayu', k=.002)
m.pasang(r1, 'joran')
r2 = Bagian(B, res=.002, segitiga=1200); r2.perhalus = 0
r2.tambah(kapsul(T1, T2, .0075 * k, .0048 * k), None, 'kayu', k=.001)
r2.tambah(elips(T2, .0065 * k), None, 'logam', k=.001)
m.pasang(r2, 'joran2')
Lt = .55                              # panjang tali menjuntai (m)
r3 = Bagian(B, res=.0018, segitiga=900); r3.perhalus = 0
r3.tambah(kapsul(T2, T2 + np.array([0, -Lt, 0]), .0026, .0026), None, 'senar', k=.001)
fl = T2 + np.array([0, -.3, 0])
r3.tambah(elips(fl + np.array([0, .014, 0]), (.015, .02, .015)), None, 'merah', k=.003)
r3.tambah(elips(fl - np.array([0, .014, 0]), (.015, .02, .015)), None, 'putih2', k=.003)
r3.tambah(torus(T2 + np.array([0, -Lt - .008, 0]), .009, .0024, rotx(np.pi / 2)), None, 'logam', k=.001)
m.pasang(r3, 'tali')

# ---- ember berisi ikan di tangan kiri (aksesori kaku mengikuti arah lengan)
nL = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zL = np.cross(nL, d2L); zL *= np.sign(zL[2])
a = d2L / np.linalg.norm(d2L)
G2 = wrL + a * .07 * k
Rm = G2 + a * .17 * k
eb = Bagian(B, res=.0028, segitiga=4800); eb.perhalus = 0
eb.tambah(silinder(Rm, Rm + a * .22 * k, .104 * k, .014 * k), None, 'ember', k=.003)
eb.cat(daerah(lambda Q: np.maximum(np.abs(np.linalg.norm(np.cross(Q - Rm, a), axis=1)) - .084 * k, (Q - Rm) @ a - .004 * k), Rm - 1, Rm + 1), 'dalam')   # mulut ember (gelap)
eb.cat(daerah(lambda Q: np.abs((Q - Rm) @ a - .028 * k) - .012 * k, Rm - 1, Rm + 1), 'ember2')                  # pita ember
th = np.linspace(0, np.pi, 17)
bail = [Rm + zL * .1 * k * np.cos(t) - a * .17 * k * np.sin(t) for t in th]
m.pasang(eb, 'tangan_kiri')
hd_ = Bagian(B, res=.0019, segitiga=700); hd_.perhalus = 0
hd_.tambah(tabung_jalur(bail, .0085 * k), None, 'logam', k=.002)
m.pasang(hd_, 'tangan_kiri')
ik = Bagian(B, res=.0026, segitiga=1100); ik.perhalus = 1
Rik = np.stack([nL, a, zL], 1); cf = Rm + a * .035 * k
ik.tambah(elips(cf, np.array([.032, .115, .05]) * k, Rik), None, 'ikan', k=.003)
ik.tambah(elips(cf + a * .11 * k, np.array([.008, .045, .05]) * k, Rik), None, 'sirip', k=.003)         # ekor (di dalam ember)
ik.tambah(elips(cf - a * .02 * k - nL * .0 * k - zL * .045 * k, np.array([.006, .03, .022]) * k, Rik), None, 'sirip', k=.004)   # sirip punggung
ik.cat(elips(cf + zL * .03 * k - a * .0 * k, np.array([.04, .1, .026]) * k, Rik), 'ikan2')               # perut terang
for s_ in (-1, 1):
    e = cf - a * .08 * k + nL * s_ * .026 * k + zL * .012 * k
    ik.cat(elips(e, np.array([.01, .014, .014]) * k, Rik), 'rambut')
    ik.cat(elips(e + nL * s_ * .004 * k, np.array([.005, .005, .005]) * k, Rik), 'putih2')
m.pasang(ik, 'tangan_kiri')

# ---- klip
def tali_vertikal(off):
    """Tali dan pelampung menjuntai lurus ke bawah (pendulum): putaran induk dibatalkan."""
    W = m.fk(off); W0 = m.W0()
    A = W['joran2'] @ inv(W0['joran2'])
    M = np.eye(4); M[:3, :3] = A[:3, :3].T
    off = dict(off); off['tali'] = M
    return off

def memancing(D=6.4):
    """Lempar (ayun ke belakang lalu sentak ke depan), menunggu sambil menatap pelampung, ikan menyambar, joran ditarik."""
    kn = {}
    def tk(b, ax, keys): kn.setdefault(b, {})[ax] = [(0, 0)] + keys + [(D, 0)]
    # lengan kanan (joran)
    tk('lengan_atas_kanan', 'rx', [(.5, .35), (1.15, .85), (1.5, -.95), (2.0, -.8), (3.9, -.8), (4.15, -.78), (4.45, -1.35), (5.0, -1.0), (D - .6, 0)])
    tk('lengan_atas_kanan', 'rz', [(.5, -.2), (1.15, -.3), (1.5, -.3), (4.2, -.3), (D - .6, 0)])
    tk('lengan_bawah_kanan', 'rx', [(.5, -.7), (1.15, -1.35), (1.5, -.5), (2.0, -.55), (3.9, -.55), (4.15, -.65), (4.45, -.35), (5.0, -.5), (D - .6, 0)])
    tk('tangan_kanan', 'rx', [(.5, .2), (1.15, .75), (1.5, -.55), (1.75, .25), (2.0, 0), (3.9, 0), (4.0, .12), (4.12, -.1), (4.25, .14), (4.45, -.4), (5.0, -.15), (D - .6, 0)])
    # tangan kiri menahan ember di sisi, sedikit terayun
    tk('lengan_atas_kiri', 'rx', [(1.15, .1), (1.5, -.12), (2.0, -.05), (4.4, -.08), (D - .6, 0)])
    tk('lengan_bawah_kiri', 'rx', [(1.15, -.1), (1.5, -.3), (2.0, -.2), (4.4, -.25), (D - .6, 0)])
    # badan & kepala mengikuti
    tk('badan', 'rx', [(1.15, -.1), (1.5, .12), (2.0, .06), (4.1, .06), (4.45, -.12), (5.0, -.06), (D - .6, 0)])
    tk('kepala', 'rx', [(1.15, -.12), (1.5, .08), (2.3, .28), (3.9, .3), (4.15, .38), (4.5, -.05), (D - .6, 0)])
    tk('paha_kiri', 'rx', [(1.5, -.1), (2.0, -.12), (4.4, -.18), (D - .6, 0)]); tk('paha_kanan', 'rx', [(1.5, .12), (2.0, .1), (4.4, .22), (D - .6, 0)])
    tk('betis_kanan', 'rx', [(1.5, .06), (4.4, .2), (D - .6, 0)]); tk('betis_kiri', 'rx', [(1.5, .0), (4.4, .1), (D - .6, 0)])
    # joran melentur: ruas ujung tertinggal saat sentak, bergetar saat ikan menyambar
    tk('joran2', 'rx', [(.5, -.04), (1.15, -.14), (1.4, .1), (1.5, .28), (1.75, -.12), (2.0, 0), (3.9, 0), (4.0, .1), (4.12, -.07), (4.25, .12), (4.45, .26), (5.0, .1), (D - .6, 0)])
    base = aksi(c, 'Memancing', D, kn, masuk=.6, keluar=.6)
    fn0 = base[2]
    return ('Memancing', D, lambda t: tali_vertikal(fn0(t)), False)

def dgn_tali(klipp):
    nm, D, fn, lp = klipp
    return (nm, D, lambda t: tali_vertikal(fn(t)), lp)

if __name__ == '__main__':
    klip = [dgn_tali(diam(c, 3.0)), dgn_tali(jalan(c, 1.05)), memancing(), dgn_tali(lambai(c, 2.6))]
    print(tulis_glb(os.path.join(sys.argv[1], 'nelayan.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=3600, info={'nama': 'Nelayan', 'versi': '2.0', 'kategori': 'profesi'}))
