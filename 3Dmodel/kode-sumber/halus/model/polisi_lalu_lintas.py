"""Polisi Lalu Lintas v2.0 (halus): polisi lalu lintas laki-laki berkumis tipis, topi putih berlidah hitam, kemeja khaki lengan pendek,
rompi pemantul cahaya jingga bergaris perak, celana cokelat tua, sarung tangan putih, sepatu hitam, peluit bertali di dada,
tongkat lalu lintas merah-putih di tangan kiri. Sabuk, saku, kancing, garis pemantul, tali peluit, kumis, wajah = cat.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Memberi Aba-aba (tangan kanan menyetop lalu melambai "jalan", tongkat terangkat),
Hormat (tangan kanan memberi hormat ke topi sambil menegakkan badan).
python3 polisi_lalu_lintas.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut, kumis tetap tajam saat dilihat dari dekat)."""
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


B = bahan({'kulit': '#b07a55', 'rambut': '#15110f', 'atas': '#c4a96f', 'bawah': '#4a3a2b', 'sepatu': '#1b1a1d', 'sol': '#3a3a3f',
           'rompi': '#ff7a1c', 'perak': '#dfe5ea', 'sabuk': '#17161a', 'logam': '#c7ced6', 'kancing': '#8c7440', 'garis': '#a88f58',
           'sarung': '#f6f6f2', 'sarung2': '#cfcfca', 'topi': '#f3f1ea', 'topi2': '#17161a', 'pita': '#b8923a', 'tali': '#f2efe6',
           'merah': '#e03a32', 'putih': '#f6f4ee', 'karet': '#1d1d21', 'kaos': '#f1eee4'},
          {'sepatu': .4, 'rambut': .65, 'logam': .3, 'perak': .3, 'rompi': .75, 'sarung': .7, 'topi': .55, 'topi2': .35, 'merah': .45, 'putih': .45,
           'sol': .8})
m = ModelWajah('Polisi Lalu Lintas', B)
c = tubuh(m, dict(tinggi_total=1.76, lengan='pendek', bawah='celana', rambut='pendek', bahu_lebar=1.06, perut=1.0))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 1; m.perhalus = 3; m.sisi_maks = .06
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# bahu: warna kemeja menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- kemeja khaki, leher kulit
# ---- rompi pemantul jingga: menutup dada-punggung sampai pinggul, bukaan leher, garis perak (dada, perut, tali bahu)
def rompi(Q):
    x, y = Q[:, 0], Q[:, 1]
    return np.maximum.reduce([np.abs(x) - .182 * k, .985 * k - y, y - 1.40 * k, (y - 1.2 * k) * .6 - np.abs(x)])
m.cat(daerah(rompi, P(-.3, .9, -.3), P(.3, 1.5, .3)), 'rompi')
m.cat(elips(P(0, 1.47, .08), np.array([.05, .065, .12]) * k), 'kulit')
for y0 in (1.1, 1.235):       # garis perak melingkar
    m.cat(daerah(lambda Q, y0=y0: np.maximum(np.abs(Q[:, 1] - y0 * k) - .02 * k, np.abs(Q[:, 0]) - .19 * k), P(-.3, y0 - .1, -.3), P(.3, y0 + .1, .3)), 'perak')
for s_ in (-1, 1):            # garis perak tegak dari bahu ke pinggul
    m.cat(daerah(lambda Q, s_=s_: np.maximum.reduce([np.abs(Q[:, 0] - s_ * .082 * k) - .0165 * k, 1.01 * k - Q[:, 1], Q[:, 1] - 1.4 * k]),
                 P(-.3, .9, -.3), P(.3, 1.5, .3)), 'perak')
# ---- sabuk hitam bergesper di bawah rompi, saku celana dari garis
sabuk(m, c, y=.975, lebar=.036, bahan='sabuk')
m.cat(kotak((0, .975 * k, .1 * k), (.04 * k, .036 * k, .2), .004 * k), 'logam')
# ---- sepatu hitam, kaus kaki
m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .028 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')
# ---- sarung tangan putih (cat di tangan sampai pergelangan)
for sn in ('kanan', 'kiri'):
    sh_, el_, wr_, d_, d2_ = c['arah_lengan'][sn]
    m.cat(kapsul(wr_ + d2_ * .0 * k, wr_ + d2_ * .17 * k, .062 * k, .058 * k), 'sarung')
    m.cat(kapsul(wr_ - d2_ * .03 * k, wr_ + d2_ * .0 * k, .05 * k, .05 * k), 'sarung2')           # manset sarung
# ---- wajah: kumis tipis
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - .03 * kh, np.abs(Q[:, 1] - (HC[1] - .043 * kh)) - .0085 * kh,
                                          (HC[2] + .09 * kh) - Q[:, 2]]), H(-.1, -.07, 0), H(.1, -.02, .3)), 'rambut')

# ---- topi putih berlidah hitam (aksesori kaku di kepala)
tp = Bagian(B, res=.0021, segitiga=2600); tp.perhalus = 0
_dome = elips(H(0, .082, -.02), np.array([.142, .118, .165]) * kh)
def _kubah(Q):
    zr = (Q[:, 2] - HC[2]) / kh
    tepi = HC[1] + (.056 + .42 * np.minimum(zr, 0)) * kh
    return smax(_dome.d(Q), tepi - Q[:, 1], .004)
tp.tambah(Bentuk(_kubah, _dome.lo, _dome.hi), None, 'topi', k=.008)
tp.tambah(elips(H(0, .064, .152), np.array([.1, .012, .088]) * kh, rotx(.22)), None, 'topi2', k=.006)      # lidah hitam
tp.cat(daerah(lambda Q: np.abs(Q[:, 1] - (HC[1] + .074 * kh)) - .017 * kh, H(-.3, .04, -.3), H(.3, .11, .3)), 'topi2')    # pita hitam
tp.cat(elips(H(0, .113, .141), np.array([.024, .02, .03]) * kh), 'pita')                                # emblem polos (tanpa lambang)
m.pasang(tp, 'kepala')

# ---- peluit logam di dada (aksesori kaku)
pw = np.array([[.088, 1.19, .17]]) * k
for _ in range(12):
    dd = m.sdf(pw); pw = pw - m.normal(pw) * (dd - .008 * k)[:, None]
pw = pw[0]
nrm = m.normal(pw[None])[0]
wh = Bagian(B, res=.0011, segitiga=1200); wh.perhalus = 1
ax = np.cross(nrm, (0, 1, 0)); ax /= np.linalg.norm(ax)
wh.tambah(kapsul(pw - ax * .016 * k, pw + ax * .018 * k, .0085 * k, .0085 * k), None, 'logam', k=.002)
wh.tambah(elips(pw + ax * .012 * k + nrm * .002, np.array([.012, .012, .012]) * k), None, 'logam', k=.002)
wh.tambah(kapsul(pw - ax * .016 * k, pw - ax * .028 * k + (0, .006 * k, 0), .0075 * k, .005 * k), None, 'logam', k=.002)
wh.cat(elips(pw + nrm * .007 * k + ax * .008 * k, np.array([.004, .004, .004]) * k), 'sabuk')                    # lubang tiup
m.pasang(wh, 'badan')

# ---- tongkat lalu lintas merah-putih di tangan kiri (aksesori kaku): gagang karet, batang belang
def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, np.stack([n, d2, zf], 1), zf
wr2, d2L, nL, RL, zfL = kerangka_tangan('kiri')
G = wr2 + d2L * .075 * k
u = zfL * .8 + d2L * .6; u /= np.linalg.norm(u)
panjang = .5 * k
bt = Bagian(B, res=.0019, segitiga=1500); bt.perhalus = 1
bt.tambah(kapsul(G - u * .1 * k, G + u * panjang, .0125 * k, .0125 * k), None, 'putih', k=.003)
bt.tambah(elips(G - u * .1 * k, .0135 * k), None, 'karet', k=.003)
bt.tambah(elips(G + u * panjang, .0125 * k), None, 'merah', k=.003)
t0, t1 = .06 * k, panjang
def belang(Q):
    t = (Q - G) @ u; ph = ((t - t0) / (.07 * k)) % 1.0
    return np.maximum.reduce([np.abs(ph - .5) - .25, t0 - t, t - t1 - .02])
bt.cat(daerah(belang, G - 1.0, G + 1.0), 'merah')
bt.cat(daerah(lambda Q: np.maximum((Q - G) @ u - .055 * k, -((Q - G) @ u + .11 * k)), G - 1.0, G + 1.0), 'karet')           # gagang
m.pasang(bt, 'tangan_kiri')


# ---- klip
def aba_aba(D=7.0):
    """Tangan kanan terangkat menyetop (telapak ke depan), lalu melambai mengajak 'jalan'; tongkat di tangan kiri ikut terangkat."""
    def lt(a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]
    lambai = [(0, 0), (1.0, 0), (2.4, 0)] + [(2.8 + .55 * i, (-.85 if i % 2 == 0 else -.05)) for i in range(6)] + [(D - 1.0, -.05), (D, 0)]
    stop_to_go = [(0, 0), (1.0, 1.5), (2.4, 1.5), (3.0, 1.2), (D - 1.0, 1.2), (D, 0)]
    return aksi(c, 'Memberi Aba-aba', D, {
        'lengan_atas_kanan': {'rx': [(0, 0), (1.0, -1.45), (2.4, -1.45), (3.0, -1.1), (D - 1.0, -1.1), (D, 0)], 'rz': lt(1.0, 1.0, .12)},
        'lengan_bawah_kanan': {'rx': [(0, 0), (1.0, -.12), (2.4, -.12)] + [(t, v) for t, v in lambai[3:]], 'ry': stop_to_go},
        'tangan_kanan': {'rx': lt(1.0, 1.0, -.1)},
        'lengan_atas_kiri': {'rx': lt(1.1, 1.0, -.12), 'rz': lt(1.1, 1.0, -.03)},
        'lengan_bawah_kiri': {'rx': lt(1.1, 1.0, -.18)},
        'badan': {'ry': [(0, 0), (1.0, -.12), (2.4, -.12), (3.2, .05), (D - 1.0, .05), (D, 0)]},
        'kepala': {'ry': [(0, 0), (1.0, .2), (2.4, .2), (3.2, -.12), (D - 1.0, -.1), (D, 0)]},
    }, masuk=1.0, keluar=1.0)

def hormat(D=5.0):
    """Tangan kanan memberi hormat ke lidah topi, badan tegak, lalu diturunkan."""
    def lt(a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]
    return aksi(c, 'Hormat', D, {
        'lengan_atas_kanan': {'rx': lt(1.2, 1.1, -1.3), 'rz': lt(1.2, 1.1, -1.45)},
        'lengan_bawah_kanan': {'rx': lt(1.2, 1.1, -1.9)},
        'tangan_kanan': {'rx': lt(1.2, 1.1, .1)},
        'lengan_atas_kiri': {'rz': lt(1.2, 1.1, -.12)},
        'badan': {'rx': lt(1.2, 1.1, -.04)},
        'kepala': {'rx': lt(1.2, 1.1, -.06)},
    }, masuk=1.0, keluar=1.0)


if __name__ == '__main__':
    klip = [diam(c, 3.6), jalan(c, 1.1), aba_aba(), hormat()]
    print(tulis_glb(os.path.join(sys.argv[1], 'polisi_lalu_lintas.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=4200, info={'nama': 'Polisi Lalu Lintas', 'versi': '2.0', 'kategori': 'profesi'}))
