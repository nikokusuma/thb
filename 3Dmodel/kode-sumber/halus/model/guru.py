"""Guru v2.0 (halus): guru perempuan berkacamata, rambut disanggul, blus biru tua bermotif bintik emas (cat),
sabuk emas, rok panjang cokelat tua, sepatu pantofel. Buku di tangan kiri, penunjuk (tongkat kayu) di tangan kanan.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Mengajar (menunjuk papan tulis sambil memegang buku), Lambai.
python3 guru.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (garis kacamata, mulut, mata tetap tajam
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

B = bahan({'kulit': '#d9a07a', 'rambut': '#1c1513', 'atas': '#2a5a8c', 'bawah': '#4a3426', 'sepatu': '#3a2820',
           'emas': '#e0b23a', 'bingkai': '#2b2b30', 'kayu': '#a8723c', 'karet': '#2b2b30', 'buku': '#2e8b57',
           'label': '#f4f1e6', 'kertas': '#fbfaf3', 'sabuk': '#e0b23a'},
          {'sepatu': .4, 'rambut': .65, 'emas': .4, 'kayu': .6})
m = ModelWajah('Guru', B)
c = tubuh(m, dict(tinggi_total=1.62, lengan='pendek', bawah='rok', rok_bawah=.5, rok_lebar=1.04, rambut='sanggul',
                  bahu_lebar=.92, perut=.94))
yb_ = m.rok['y_bawah']
m.tambah(kerucut_elips(1.05 * c['k'], yb_, (.152 * c['k'], .106 * c['k']), (.25 * c['k'], .19 * c['k']), .03 * c['k']),
         'pinggul', 'bawah', k=.008, lentur=.06, prioritas=.016)
m.rok['prim'] = len(m.tambah_list) - 1            # rok yang lebih lebar ini yang ikut paha
m.perhalus = 3
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * c['k'], np.array([.14, 1.388, -.01]) * c['k'], .058 * c['k']), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)   # bahu: warna blus menang di dekat leher
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

m.tambah(elips(H(0, .085, -.15), np.array([.075, .072, .066]) * kh), 'kepala', 'rambut', k=.03, lentur=.02)   # sanggul besar

# ---- blus: leher bulat (cat kulit), sabuk emas, bintik emas teratur (cat; pusat bintik harus di dalam badan)
m.cat(elips(P(0, 1.44, .075), np.array([.07, .1, .12]) * k), 'kulit')
sabuk(m, c, y=1.045, lebar=.03, bahan='sabuk')
sp = .05 * k; rd = .0125 * k
def bintik(Q):
    x, y = Q[:, 0], Q[:, 1]
    j = np.round((y - 1.12 * k) / sp)                                    # baris
    cy = 1.12 * k + j * sp
    cx = (np.round((x - (j % 2) * sp / 2) / sp)) * sp + (j % 2) * sp / 2     # kolom berselang-seling
    ok = (np.abs(cx) < .125 * k) & (cy > 1.1 * k) & (cy < 1.31 * k)
    return np.where(ok, np.hypot(x - cx, y - cy) - rd, 1.0)
m.cat(daerah(bintik, P(-.2, 1.05, -.2), P(.2, 1.4, .2)), 'emas')
m.cat(kotak(P(-.085, 1.285, .124), P(.04, .026, .08), .002 * k), 'label')   # papan nama di dada

# ---- kacamata (cat): dua lingkar + jembatan + gagang ke telinga
bw = .0042 * kh
def kacamata(Q):
    ds = []
    for s_ in (-1, 1):
        e = H(s_ * .042, .003, .113)
        rho = np.hypot(Q[:, 0] - e[0], Q[:, 1] - e[1])
        ds.append(np.abs(rho - .031 * kh) - bw)
    jemb = np.maximum(np.abs(Q[:, 0]) - .012 * kh, np.abs(Q[:, 1] - (HC[1] + .016 * kh)) - bw)
    temp = np.maximum(.071 * kh - np.abs(Q[:, 0]), np.abs(Q[:, 1] - (HC[1] + .004 * kh)) - bw)
    d = np.minimum.reduce(ds + [jemb, temp])
    return np.maximum(d, np.where(Q[:, 2] > HC[2] - .012 * kh, -1.0, 1.0))
m.cat(daerah(kacamata, H(-.2, -.1, -.1), H(.2, .1, .3)), 'bingkai')

# ---- penunjuk di tangan kanan (aksesori kaku): tongkat kayu ramping, ujung karet
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
n_ = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n_, d2); zf *= np.sign(zf[2])
G = wr + d2 * .075 * k
u = zf * .9 + d2 * .42; u /= np.linalg.norm(u)
pn = Bagian(B, res=.0022, segitiga=900); pn.perhalus = 0
pn.tambah(kapsul(G - u * .07 * k, G + u * .5 * k, .0085 * k, .0065 * k), None, 'kayu', k=.003)
pn.tambah(kapsul(G + u * .5 * k, G + u * .53 * k, .0065 * k, .0075 * k), None, 'karet', k=.002)
pn.tambah(elips(G - u * .075 * k, .0095 * k), None, 'karet', k=.002)
pn.cat(daerah(lambda Q: np.abs((Q - G) @ u - .18 * k) - .006 * k, G - .8, G + .8), 'emas')       # cincin hias
m.pasang(pn, 'tangan_kanan')

# ---- buku di tangan kiri (aksesori kaku)
sh2, el2, wr2, d_, d2_ = c['arah_lengan']['kiri']
nL = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zL = np.cross(nL, d2_); zL *= np.sign(zL[2])
RL = np.stack([nL, d2_, zL], 1)
pc = wr2 + d2_ * .14 * k
bk = Bagian(B, res=.0032, segitiga=1200); bk.perhalus = 1
bk.tambah(kotak(pc, np.array([.034, .21, .155]) * k, .004 * k, RL), None, 'buku', k=.002)
bk.cat(kotak(pc + zL * .0065 * k, np.array([.024, .216, .160]) * k, .001 * k, RL), 'kertas')            # tepi halaman
bk.cat(kotak(pc - nL * .017 * k + d2_ * .015 * k, np.array([.004, .105, .09]) * k, .001 * k, RL), 'label')   # label sampul
bk.cat(kotak(pc - zL * .068 * k, np.array([.04, .214, .012]) * k, .001 * k, RL), 'emas')                # punggung buku
m.pasang(bk, 'tangan_kiri')

# ---- klip
def mengajar(D=5.0):
    """Tangan kanan menunjuk papan tulis (ujung penunjuk mengetuk tiga kali), tangan kiri memegang buku di dada,
    kepala menoleh ke papan lalu ke kelas."""
    def lt(a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]
    ketuk = [(0, 0), (1.1, .55)] + [(1.1 + .32 * i, .55 + (-.16 if i % 2 else .06)) for i in range(1, 8)] + [(D - 1.1, .55), (D, 0)]
    return aksi(c, 'Mengajar', D, {
        'lengan_atas_kanan': {'rx': lt(1.1, 1.0, -1.0), 'rz': lt(1.1, 1.0, -.3)},
        'lengan_bawah_kanan': {'rx': lt(1.1, 1.0, -.35)},
        'tangan_kanan': {'rx': ketuk},
        'lengan_atas_kiri': {'rx': lt(1.0, .9, -.38), 'rz': lt(1.0, .9, -.22)},
        'lengan_bawah_kiri': {'rx': lt(1.0, .9, -1.15), 'ry': lt(1.0, .9, .7)},
        'tangan_kiri': {'ry': lt(1.0, .9, .35), 'rx': lt(1.0, .9, .25)},
        'kepala': {'ry': [(0, 0), (1.1, -.32), (2.9, -.32), (3.5, .22), (D - .9, .22), (D, 0)], 'rx': [(0, 0), (1.1, -.08), (D - .9, -.04), (D, 0)]},
        'badan': {'ry': [(0, 0), (1.1, -.1), (2.9, -.1), (3.5, .06), (D - .9, .06), (D, 0)]},
    }, masuk=1.0, keluar=1.0)

if __name__ == '__main__':
    def jalan_rok(D=1.15):      # langkah lebih pendek untuk rok
        return ('Jalan', D, lambda t: gabung(pose_jalan(t, D, A=.33), kerangka=c['kerangka']), True)
    klip = [diam(c, 3.2), jalan_rok(), mengajar(), lambai(c, 2.6)]
    print(tulis_glb(os.path.join(sys.argv[1], 'guru.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Guru', 'versi': '2.0', 'kategori': 'profesi'}))
