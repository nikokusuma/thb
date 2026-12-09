"""Tukang Bangunan v2.0 (halus): tukang bangunan laki-laki, helm proyek kuning, rompi oranye berpita pantul perak (cat) di atas kaus abu-abu,
celana jins biru bersabuk, sepatu bot cokelat. Palu (gagang kayu, kepala baja) di tangan kanan, batu bata merah di tangan kiri.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Memalu (empat pukulan), Mengangkat (membungkuk, mengangkat bata ke bahu, menurunkan).
python3 tukang_bangunan.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut tetap tajam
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


B = bahan({'kulit': '#b07448', 'rambut': '#1a130f', 'atas': '#f07a1f', 'bawah': '#3d5f93', 'sepatu': '#6a4528', 'kaos': '#8794a2',
           'pantul': '#e4e8ea', 'helm': '#f4c40f', 'helm2': '#d9a800', 'sabuk': '#3a2a1e', 'logam': '#b9c1c9', 'baja': '#8d97a2', 'kayu': '#b5803f',
           'karet': '#2a2d33', 'bata': '#b9533a', 'bata2': '#9c4330', 'sol': '#d8b98a', 'jahit': '#2c4570'},
          {'sepatu': .45, 'rambut': .65, 'kayu': .55, 'baja': .3, 'logam': .3, 'helm': .35, 'helm2': .4, 'bata': .85, 'bata2': .9, 'karet': .7})
m = ModelWajah('Tukang Bangunan', B)
c = tubuh(m, dict(tinggi_total=1.72, lengan='pendek', lengan_bahan='kaos', bawah='celana', rambut='pendek', bahu_lebar=1.1, perut=1.06))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.lanjut = 1; m.perhalus = 2; m.sisi_maks = .06
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# bahu: warna rompi menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- rompi oranye: pita pantul perak (cat bidang rata) melingkar pinggang & dada, dua pita tegak di dada dan punggung
def pita_pantul(Q):
    ho = lambda yc, w: np.maximum(np.abs(Q[:, 1] - yc * k) - w * k / 2, np.abs(Q[:, 0]) - .2 * k)
    ve = lambda w: np.maximum.reduce([np.abs(np.abs(Q[:, 0]) - .082 * k) - w * k / 2, 1.07 * k - Q[:, 1], Q[:, 1] - 1.43 * k])
    return np.minimum.reduce([ho(1.075, .038), ho(1.2, .038), ve(.036)])
m.cat(daerah(pita_pantul, P(-.3, 1.0, -.3), P(.3, 1.5, .3)), 'pantul')
# leher V (kaus abu-abu) lalu leher bulat kulit
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - 1.32 * k) * .62, 1.32 * k - Q[:, 1], Q[:, 1] - 1.45 * k, .02 * k - Q[:, 2]]),
             P(-.2, 1.1, 0), P(.2, 1.5, .3)), 'kaos')
m.cat(elips(P(0, 1.445, .075), np.array([.062, .085, .12]) * k), 'kulit')
# sabuk kulit + gesper
sabuk(m, c, y=1.035, lebar=.032, bahan='sabuk')
m.cat(kotak((0, 1.035 * k, .1 * k), (.04 * k, .036 * k, .2), .004 * k), 'logam')
# sepatu bot: dari bawah, sol terang
m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .028 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')

# ---- helm proyek (aksesori kaku di kepala): kubah kuning + pinggiran + rusuk atas
hl = Bagian(B, res=.0022, segitiga=4500); hl.perhalus = 0
hl.tambah(elips(H(0, .078, -.005), np.array([.138, .106, .15]) * kh), None, 'helm', k=.008)
hl.tambah(kerucut_elips(H(0, .066, 0)[1], H(0, .036, 0)[1], (.152 * kh, .178 * kh), (.158 * kh, .184 * kh), .012 * kh, c=(0, HC[2] + .025 * kh)), None, 'helm', k=.022)
hl.kurang(elips(H(0, -.03, -.0), np.array([.123, .1, .136]) * kh), k=.004)
m.pasang(hl, 'kepala')
# alis tebal
for s_ in (-1, 1):
    m.cat(elips(H(s_ * .047, .044, .107), np.array([.03, .0075, .04]) * kh), 'rambut')

# ---- palu di tangan kanan
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
n_ = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n_, d2); zf *= np.sign(zf[2])
G = wr + d2 * .075 * k
w = zf * .94 - np.array([0, 1, 0]) * .34 - n_ * .02; w /= np.linalg.norm(w)         # gagang menuju depan-bawah (saat lengan turun)
hd = np.array([0, -w[2], w[1]]); hd /= np.linalg.norm(hd)                              # sumbu kepala palu (muka pukul = sisi yang memimpin ayunan)
Rh = sumbu(hd, w)
T = G + w * .27 * k
pl = Bagian(B, res=.0019, segitiga=1500); pl.perhalus = 1
pl.tambah(kapsul(G - w * .055 * k, G + w * .27 * k, .0135 * k, .0115 * k), None, 'kayu', k=.003)
pl.tambah(elips(G - w * .058 * k, np.array([.0165, .012, .0165]) * k, sumbu(w, n_)), None, 'karet', k=.003)
pl.tambah(kotak(T, np.array([.04, .11, .04]) * k, .009 * k, Rh), None, 'baja', k=.004)
pl.tambah(kapsul(T + hd * .045 * k, T + hd * .075 * k, .019 * k, .022 * k), None, 'baja', k=.004)    # muka pukul
pl.tambah(kapsul(T - hd * .04 * k, T - hd * .105 * k, .016 * k, .0055 * k), None, 'baja', k=.004)    # cakar
pl.cat(daerah(lambda Q: np.maximum(np.abs((Q - G) @ w - .025 * k) - .062 * k, np.linalg.norm(np.cross(Q - G, w), axis=1) - .03 * k), G - 1, G + 1), 'karet')   # lilitan genggaman
pl.cat(kotak(T + hd * .0755 * k, np.array([.05, .004, .05]) * k, .001 * k, Rh), 'logam')            # muka pukul mengilap
m.pasang(pl, 'tangan_kanan')

# ---- batu bata di tangan kiri (menggantung dari genggaman)
sh2, el2, wr2, d_, d2_ = c['arah_lengan']['kiri']
nL = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zL = np.cross(nL, d2_); zL *= np.sign(zL[2])
a = d2_ / np.linalg.norm(d2_)
G2 = wr2 + a * .06 * k
RL = np.stack([nL, a, zL], 1)
pc = G2 + a * .075 * k
bt = Bagian(B, res=.0024, segitiga=1200); bt.perhalus = 1
bt.tambah(kotak(pc, np.array([.062, .205, .098]) * k, .008 * k, RL), None, 'bata', k=.003)
for s_ in (-1, 1):                                              # dua lubang bata di sisi lebar (cat gelap, bentuk kapsul)
    for dy in (-.045, .045):
        bt.cat(elips(pc + nL * s_ * .031 * k + a * dy * k, np.array([.012, .02, .032]) * k, RL), 'bata2')
m.pasang(bt, 'tangan_kiri')


# ---- klip
def memalu(D=6.0):
    """Empat pukulan palu: angkat tinggi, ayunkan ke bawah, pergelangan menyentak; badan ikut condong."""
    n = 4; t0 = 1.0; per = .95
    atas_ = lambda a_, b_: [(0, 0)] + sum([[(t0 + per * i, a_), (t0 + per * i + .42, b_)] for i in range(n)], []) + [(t0 + per * n, a_), (D, 0)]
    return aksi(c, 'Memalu', D, {
        'lengan_atas_kanan': {'rx': atas_(-1.45, -.62), 'rz': [(0, 0), (1.0, .14), (D - 1.0, .14), (D, 0)]},
        'lengan_bawah_kanan': {'rx': atas_(-1.05, -.32)},
        'tangan_kanan': {'rx': atas_(-.1, .45)},
        'lengan_atas_kiri': {'rx': [(0, 0), (1.0, -.12), (D - 1.0, -.12), (D, 0)]},
        'lengan_bawah_kiri': {'rx': [(0, 0), (1.0, -.3), (D - 1.0, -.3), (D, 0)]},
        'badan': {'rx': atas_(-.04, .13), 'ry': [(0, 0), (1.0, -.1), (D - 1.0, -.1), (D, 0)]},
        'kepala': {'rx': atas_(.06, .16)},
        'paha_kiri': {'rx': [(0, 0), (1.0, -.08), (D - 1.0, -.08), (D, 0)]}, 'paha_kanan': {'rx': [(0, 0), (1.0, .06), (D - 1.0, .06), (D, 0)]},
    }, masuk=1.0, keluar=1.0)

def mengangkat(D=6.0):
    """Membungkuk dengan lutut ditekuk, mengangkat bata dengan tangan kiri ke bahu, menahan, lalu menurunkannya."""
    ts = [(0, 0), (1.2, 1), (1.9, 1), (3.0, 0), (3.9, 0), (D, 0)]
    bungkuk = [(0, 0), (1.2, 1), (1.9, 1), (3.0, 0), (D, 0)]
    naik = [(0, 0), (1.9, 0), (3.0, 1), (4.0, 1), (D - .4, 0), (D, 0)]
    return aksi(c, 'Mengangkat', D, {
        'badan': {'rx': [(0, 0), (1.2, .45), (1.9, .45), (3.0, .05), (4.0, .05), (D, 0)]},
        'kepala': {'rx': [(0, 0), (1.2, -.2), (1.9, -.2), (3.0, .0), (D, 0)]},
        'paha_kiri': {'rx': [(0, 0), (1.2, -.7), (1.9, -.7), (3.0, 0), (D, 0)]}, 'paha_kanan': {'rx': [(0, 0), (1.2, -.7), (1.9, -.7), (3.0, 0), (D, 0)]},
        'betis_kiri': {'rx': [(0, 0), (1.2, 1.05), (1.9, 1.05), (3.0, 0), (D, 0)]}, 'betis_kanan': {'rx': [(0, 0), (1.2, 1.05), (1.9, 1.05), (3.0, 0), (D, 0)]},
        'kaki_kiri': {'rx': [(0, 0), (1.2, -.35), (1.9, -.35), (3.0, 0), (D, 0)]}, 'kaki_kanan': {'rx': [(0, 0), (1.2, -.35), (1.9, -.35), (3.0, 0), (D, 0)]},
        'lengan_atas_kiri': {'rx': [(0, 0), (1.2, -.6), (1.9, -.55), (3.0, -.7), (4.0, -.7), (D, 0)], 'rz': [(0, 0), (1.9, 0), (3.0, -.05), (4.0, -.05), (D, 0)]},
        'lengan_bawah_kiri': {'rx': [(0, 0), (1.2, -.2), (1.9, -.2), (3.0, -1.3), (4.0, -1.3), (D, 0)]},
        'lengan_atas_kanan': {'rx': [(0, 0), (1.2, -.5), (1.9, -.45), (3.0, -.2), (4.0, -.2), (D, 0)]},
        'lengan_bawah_kanan': {'rx': [(0, 0), (1.2, -.3), (1.9, -.3), (3.0, -.5), (4.0, -.5), (D, 0)]},
    }, masuk=.8, keluar=1.0)


if __name__ == '__main__':
    klip = [diam(c, 3.2), jalan(c, 1.05), memalu(), mengangkat()]
    print(tulis_glb(os.path.join(sys.argv[1], 'tukang_bangunan.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Tukang Bangunan', 'versi': '2.0', 'kategori': 'profesi'}))
