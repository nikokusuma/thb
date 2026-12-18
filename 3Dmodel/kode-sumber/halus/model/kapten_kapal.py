"""Kapten Kapal v2.0 (halus): kapten kapal laki-laki berjenggot putih, bertopi kapten putih berpelisir hitam, kemeja putih berkancing emas,
dasi dan celana biru tua, strip emas di manset, sabuk dan sepatu hitam. Teropong binokuler di tangan kiri.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Mengintai (teropong diangkat ke mata, kepala menyapu kiri-kanan), Memberi Hormat.
python3 kapten_kapal.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut, kumis tetap tajam)."""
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


B = bahan({'kulit': '#b98156', 'rambut': '#c4c7cc', 'atas': '#f3f4f6', 'bawah': '#1d2c52', 'sepatu': '#1c1917', 'emas': '#d8b03a',
           'topi': '#f7f7f3', 'hitam': '#1b1b1f', 'dasi': '#1d2c52', 'jenggot': '#eceef0', 'sabuk': '#2a2220', 'garis': '#d5d9de',
           'biru': '#1d2c52', 'bino': '#2d3a38', 'lensa': '#7fb8da', 'logam': '#b9c1c9', 'sol': '#3a332e'},
          {'sepatu': .45, 'rambut': .7, 'emas': .35, 'topi': .55, 'hitam': .45, 'bino': .5, 'lensa': .12, 'logam': .3, 'jenggot': .75})


def badan(tanpa_alat=False):
    m = ModelWajah('Kapten Kapal', B)
    c = tubuh(m, dict(tinggi_total=1.74, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=1.08, perut=1.1))
    k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
    m.pusat = HC; m.radius = .2 * k; m.lanjut = 1; m.perhalus = 2; m.sisi_maks = .06
    m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)
    H = lambda x, y, z: HC + np.array([x, y, z]) * kh
    P = lambda x, y, z: np.array([x, y, z]) * k
    # jenggot putih (bentuk) + kumis & alis (cat)
    m.tambah(elips(H(0, -.098, .072), np.array([.072, .052, .062]) * kh), 'kepala', 'jenggot', k=.028, lentur=.03, prioritas=.01)
    for s_ in (-1, 1):
        m.tambah(elips(H(s_ * .068, -.062, .05), np.array([.032, .05, .042]) * kh), 'kepala', 'jenggot', k=.022, lentur=.03, prioritas=.01)
        m.cat(elips(H(s_ * .047, .044, .107), np.array([.032, .009, .04]) * kh), 'jenggot')
    m.cat(elips(H(0, -.04, .106), np.array([.05, .013, .04]) * kh), 'jenggot')
    m.cat(elips(H(0, -.068, .104), np.array([.024, .006, .03]) * kh), 'mulut')
    # kemeja: kancing emas, saku dada, dasi, sabuk
    dasi(m, c, bahan='dasi'); kancing(m, c, [1.13, 1.03, .93], z=.14, bahan='emas')
    for s_ in (-1, 1):
        m.cat(kotak(P(s_ * .085, 1.30, .128), np.array([.06, .06, .08]) * k, .004 * k), 'garis')
        m.cat(kotak(P(s_ * .085, 1.325, .128), np.array([.06, .006, .08]) * k, .001 * k), 'atas')
    sabuk(m, c, y=1.035, lebar=.03, bahan='sabuk')
    m.cat(kotak((0, 1.035 * k, .1 * k), (.036 * k, .034 * k, .2), .004 * k), 'emas')
    m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
    m.cat(daerah(lambda Q: Q[:, 1] - .026 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')
    # strip emas di manset (tiga cincin) dan pundak (dua pita)
    for sn in ('kanan', 'kiri'):
        sh, el, wr, d, d2 = c['arah_lengan'][sn]
        for off in (.025, .045, .065):
            m.cat(daerah(lambda Q, off=off, d2=d2, wr=wr: np.maximum(np.abs((Q - wr) @ d2 + off * k * 1.0 - .0) - .0065 * k * 1.0,
                                                               np.linalg.norm(np.cross(Q - wr, d2), axis=1) - .075 * k), wr - 1, wr + 1), 'emas')
    return m, c



# ---- sudut lengan hasil IK (ua_rx, ua_ry, ua_rz, la_rx, la_ry, tg_rx, tg_ry, tg_rz)
V_DIAM_KIRI = [0.446, -0.151, -0.401, -1.302, 0.0, 0.002, 0.0, 0.132]
V_INTAI_KIRI = [-1.403, -0.577, -0.458, -1.965, 0.527, 0.975, 0.981, 0.826]
V_HORMAT_KANAN = [-1.304, 0.73, -1.027, -1.744, -0.232, 0.434, -0.031, 0.473]
def kamus_lengan(sisi, v):
    return {'lengan_atas_' + sisi: (v[0], v[1], v[2]), 'lengan_bawah_' + sisi: (v[3], v[4], 0), 'tangan_' + sisi: (v[5], v[6], v[7])}


def pasang_alat(m, c):
    k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
    H = lambda x, y, z: HC + np.array([x, y, z]) * kh
    # ---- topi kapten (aksesori kaku di kepala): ban hitam, mahkota putih menggembung, lidah, lencana emas (cat)
    tp = Bagian(B, res=.0022, segitiga=4200); tp.perhalus = 1
    tp.tambah(kerucut_elips(H(0, .094, 0)[1], H(0, .046, 0)[1], (.152 * kh, .17 * kh), (.15 * kh, .168 * kh), .008 * kh, c=(0, HC[2] - .006 * kh)), None, 'hitam', k=.006)
    tp.tambah(elips(H(0, .105, -.006), np.array([.165, .062, .182]) * kh), None, 'topi', k=.012)
    tp.tambah(elips(H(0, .052, .178), np.array([.1, .009, .082]) * kh, rotx(.22)), None, 'hitam', k=.008)
    tp.kurang(elips(H(0, -.02, .0), np.array([.121, .11, .134]) * kh), k=.004)
    tp.cat(daerah(lambda Q: np.abs(Q[:, 1] - H(0, .0925, 0)[1]) - .0035 * kh), 'emas')
    tp.cat(elips(H(0, .07, .178), np.array([.028, .022, .02]) * kh), 'emas')
    tp.cat(elips(H(0, .07, .182), np.array([.012, .01, .02]) * kh), 'biru')
    m.pasang(tp, 'kepala')
    # ---- teropong binokuler: dirancang pada pose Mengintai (di depan mata), lalu dipindah ke kerangka ikat tangan kiri
    Wp = m.fk(gabung(kamus_lengan('kiri', V_INTAI_KIRI), kerangka=c['kerangka'])); W0 = m.W0()
    Mx = W0['tangan_kiri'] @ np.linalg.inv(Wp['tangan_kiri'])
    T = lambda p: Mx[:3, :3] @ np.asarray(p, float) + Mx[:3, 3]
    z0 = HC[2] + .113 * kh + .045; L = .17; yb = HC[1] - .002 * kh
    bn = Bagian(B, res=.0019, segitiga=3600); bn.perhalus = 1
    for s_ in (-1, 1):
        x = s_ * .036 * kh
        p0, p1 = np.array([x, yb, z0]), np.array([x, yb, z0 + L])
        bn.tambah(silinder(T(p0 + (0, 0, .02)), T(p1 - (0, 0, .02)), .029 * kh, .007), None, 'bino', k=.004)
        bn.tambah(silinder(T(p1 - (0, 0, .055)), T(p1), .037 * kh, .008), None, 'bino', k=.004)
        bn.tambah(silinder(T(p0), T(p0 + (0, 0, .036)), .024 * kh, .006), None, 'hitam', k=.004)
        bn.cat(elips(T(p1 + (0, 0, -.001)), np.array([.031, .031, .031]) * kh, Mx[:3, :3]), 'lensa')
    bn.tambah(kapsul(T((-.036 * kh, yb, z0 + .085)), T((.036 * kh, yb, z0 + .085)), .014 * kh), None, 'logam', k=.006)
    bn.tambah(silinder(T((0, yb + .028 * kh, z0 + .06)), T((0, yb + .05 * kh, z0 + .06)), .012 * kh, .004), None, 'logam', k=.004)
    bn.tambah(silinder(T((0, yb - .03 * kh, z0 + .085)), T((0, yb - .005 * kh, z0 + .085)), .014 * kh, .004), None, 'bino', k=.004)
    m.pasang(bn, 'tangan_kiri')


# ---- klip
D_IDLE = 4.0
def pose_siap(t, D=4.0):
    o = pose_diam(t, D); o.update(kamus_lengan('kiri', V_DIAM_KIRI))
    o['lengan_atas_kiri'] = (V_DIAM_KIRI[0] + .02 * gel(t, D, 1, .6), V_DIAM_KIRI[1], V_DIAM_KIRI[2])
    return o

def pose_jalan_k(t, D=1.1):
    o = pose_jalan(t, D); ph = 2 * np.pi * t / D
    o.update(kamus_lengan('kiri', V_DIAM_KIRI))
    o['lengan_atas_kiri'] = (V_DIAM_KIRI[0] + .14 * np.sin(ph - .25), V_DIAM_KIRI[1], V_DIAM_KIRI[2])
    return o

def delta(v_awal, v_akhir):
    return [a - b for a, b in zip(v_akhir, v_awal)]

def mengintai(c, D=7.0):
    d = delta(V_DIAM_KIRI, V_INTAI_KIRI)
    lt = lambda v, a=1.3, b=1.3: [(0, 0), (a, v), (D - b, v), (D, 0)]
    scan = [(0, 0), (2.0, 0), (2.9, .5), (3.8, .5), (4.2, 0), (4.6, -.5), (5.5, -.5), (6.0, 0), (D, 0)]
    return aksi(c, 'Mengintai', D, {
        'lengan_atas_kiri': {'rx': lt(d[0]), 'ry': lt(d[1]), 'rz': lt(d[2])},
        'lengan_bawah_kiri': {'rx': lt(d[3]), 'ry': lt(d[4])},
        'tangan_kiri': {'rx': lt(d[5]), 'ry': lt(d[6]), 'rz': lt(d[7])},
        'badan': {'ry': scan, 'rx': lt(-.03)},
        'kepala': {'rx': lt(.0)},
    }, dasar=pose_siap, D_dasar=4.0, masuk=1.0, keluar=1.0)

def memberi_hormat(c, D=5.0):
    base = [.0, 0, .40, -.16, 0, 0, 0, .04]
    d = delta(base, V_HORMAT_KANAN)
    lt = lambda v, a=1.2, b=1.2: [(0, 0), (a, v), (D - b, v), (D, 0)]
    return aksi(c, 'Memberi Hormat', D, {
        'lengan_atas_kanan': {'rx': lt(d[0]), 'ry': lt(d[1]), 'rz': lt(d[2])},
        'lengan_bawah_kanan': {'rx': lt(d[3]), 'ry': lt(d[4])},
        'tangan_kanan': {'rx': lt(d[5]), 'ry': lt(d[6]), 'rz': lt(d[7])},
        'badan': {'rx': lt(-.025), 'rz': lt(.0)},
        'kepala': {'rx': [(0, 0), (1.2, -.05), (D - 1.2, -.05), (D, 0)]},
    }, dasar=pose_siap, D_dasar=4.0, masuk=1.0, keluar=1.0)


def bangun():
    m, c = badan(); pasang_alat(m, c); return m, c


if __name__ == '__main__':
    m, c = bangun(); kr = c['kerangka']
    klip = [('Diam', 4.0, lambda t: gabung(pose_siap(t, 4.0), kerangka=kr), True),
            ('Jalan', 1.1, lambda t: gabung(pose_jalan_k(t, 1.1), kerangka=kr), True), mengintai(c), memberi_hormat(c)]
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    print(tulis_glb(os.path.join(out, 'kapten_kapal.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Kapten Kapal', 'versi': '2.0', 'kategori': 'profesi'}))
