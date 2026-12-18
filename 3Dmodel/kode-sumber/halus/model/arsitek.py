"""Arsitek v2.0 (halus): arsitek perempuan berkacamata bulat (cat), helm proyek putih bergaris biru, rambut sebahu, blus krem berlengan panjang
dengan rompi abu-abu (cat), celana panjang abu kebiruan, sepatu cokelat. Maket rumah mini (alas kayu berumput, rumah berpintu dan berjendela,
atap pelana merah, pohon kecil) di telapak tangan kiri, dan gulungan denah biru di tangan kanan sebagai penunjuk.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Memamerkan Maket (maket diulurkan, gulungan menunjuk atapnya), Mengamati Maket (maket diangkat ke depan wajah).
python3 arsitek.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, kacamata, mulut tetap tajam)."""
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


B = bahan({'kulit': '#c98f68', 'rambut': '#2b1d15', 'atas': '#f3ece0', 'bawah': '#3b4658', 'sepatu': '#8a5a3a', 'rompi': '#5a5f6b',
           'sol': '#d9c3a0', 'helm': '#f6f7f9', 'helm2': '#2a6fbf', 'kacamata': '#23262e', 'garis': '#d7d1c4', 'kancing': '#b8bcc4',
           'tembok': '#f2dfb8', 'atap': '#b8452f', 'atap2': '#8f3624', 'kayu': '#c9a26b', 'rumput': '#58a64a', 'pintu': '#7b4a2b',
           'kaca': '#8cc4e8', 'batang': '#7b5233', 'daun': '#3f9a4e', 'kertas': '#2f67b4', 'tutup': '#f4f4ee', 'pita': '#e4b83a', 'denah': '#a9ccf0'},
          {'sepatu': .5, 'rambut': .65, 'helm': .35, 'helm2': .4, 'kacamata': .4, 'atap': .6, 'kaca': .2, 'kayu': .6, 'rumput': .85, 'kertas': .6,
           'tutup': .5, 'pita': .4, 'daun': .8})


def badan():
    m = ModelWajah('Arsitek', B)
    c = tubuh(m, dict(tinggi_total=1.65, lengan='panjang', bawah='celana', rambut='sebahu', bahu_lebar=.92, perut=.94))
    k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
    m.pusat = HC; m.radius = .17 * k; m.lanjut = 1; m.perhalus = 2; m.sisi_maks = .06
    H = lambda x, y, z: HC + np.array([x, y, z]) * kh
    P = lambda x, y, z: np.array([x, y, z]) * k
    # rompi abu-abu (cat): badan depan dan belakang, leher V, pinggir lengan
    def rompi(Q):
        v = (Q[:, 2] > 0) & (Q[:, 1] > 1.2 * k) & (np.abs(Q[:, 0]) < (Q[:, 1] - 1.2 * k) * .55)
        return np.maximum.reduce([np.abs(Q[:, 0]) - .152 * k, 1.0 * k - Q[:, 1], Q[:, 1] - 1.4 * k, np.where(v, 1.0, -1.0)])
    m.cat(daerah(rompi, P(-.3, .95, -.3), P(.3, 1.45, .3)), 'rompi')
    for y in (1.17, 1.08):
        m.cat(elips(P(0, y, .125), np.array([.01, .01, .06]) * k), 'kancing')
    m.cat(kotak(P(.09, 1.06, .122), np.array([.07, .006, .08]) * k, .001 * k), 'garis')
    m.cat(kotak(P(-.09, 1.06, .122), np.array([.07, .006, .08]) * k, .001 * k), 'garis')
    sabuk(m, c, y=1.03, lebar=.024, bahan='sepatu')
    m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
    m.cat(daerah(lambda Q: Q[:, 1] - .026 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')
    # kacamata bulat: cincin, jembatan hidung, dan gagang digambar pada sudut pandang dari pusat kepala (mengikuti lengkung wajah)
    def sudut(Q):
        u = (Q - HC) / np.maximum(np.linalg.norm(Q - HC, axis=1, keepdims=True), 1e-9)
        return np.arctan2(u[:, 0], u[:, 2]), np.arcsin(np.clip(u[:, 1], -1, 1))
    az_e, el_e = np.arctan2(.042, .113), np.arcsin(.003 / np.hypot(.042, .113))
    def kaca(Q):
        az, el = sudut(Q); d = np.full(len(Q), 9.0)
        for s_ in (-1, 1):
            r = np.hypot(az - s_ * az_e, el - el_e)
            d = np.minimum(d, (np.abs(r - .31) - .03) * .12 * kh)
        d = np.minimum(d, np.maximum(np.abs(el - .05) - .016, np.abs(az) - .075) * .12 * kh)            # jembatan
        d = np.minimum(d, np.maximum.reduce([np.abs(el - .03) - .018, np.abs(az) - 1.4, .62 - np.abs(az)]) * .12 * kh)   # gagang
        return np.where(Q[:, 2] - HC[2] > -.02 * kh, d, 1.0)
    m.cat(daerah(kaca, H(-.2, -.2, -.2), H(.2, .2, .2)), 'kacamata')
    return m, c



# ---- sudut lengan hasil IK (ua_rx, ua_ry, ua_rz, la_rx, la_ry, tg_rx, tg_ry, tg_rz)
V_L_DIAM = [-0.013, -0.488, -0.285, -1.109, 0.913, -0.339, 0.875, -0.092]
V_L_TUNJUK = [-0.322, -0.626, -0.198, -1.24, 1.149, -0.578, 0.687, 0.445]
V_L_AMATI = [-0.329, -0.638, -0.14, -1.58, 1.067, -0.573, 0.616, 0.497]
V_R_DIAM = [0.414, 0.53, 0.052, -1.089, 0.0, 0.006, -0.002, -0.402]
V_R_TUNJUK = [-0.144, 0.459, -0.226, -1.573, 0.01, -0.214, -0.089, 0.473]
def kamus_lengan(sisi, v):
    return {'lengan_atas_' + sisi: (v[0], v[1], v[2]), 'lengan_bawah_' + sisi: (v[3], v[4], 0), 'tangan_' + sisi: (v[5], v[6], v[7])}


def pasang_alat(m, c):
    k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
    H = lambda x, y, z: HC + np.array([x, y, z]) * kh
    W0 = m.W0(); inv_ = np.linalg.inv
    # ---- helm proyek putih (aksesori kaku di kepala): kubah + pinggiran + rusuk biru di tengah
    hl = Bagian(B, res=.0022, segitiga=4500); hl.perhalus = 1
    hl.tambah(elips(H(0, .078, -.005), np.array([.138, .106, .15]) * kh), None, 'helm', k=.008)
    hl.tambah(kerucut_elips(H(0, .066, 0)[1], H(0, .036, 0)[1], (.152 * kh, .178 * kh), (.158 * kh, .184 * kh), .012 * kh, c=(0, HC[2] + .025 * kh)), None, 'helm', k=.022)
    hl.kurang(elips(H(0, -.03, 0), np.array([.123, .1, .136]) * kh), k=.004)
    hl.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 0]) - .016 * kh, H(0, .08, 0)[1] - Q[:, 1])), 'helm2')
    m.pasang(hl, 'kepala')
    # ---- maket: dirancang pada pose Diam (telapak kiri menghadap atas), dipindah ke kerangka ikat tangan kiri
    sh_, el_, wr_, d_, d2_ = c['arah_lengan']['kiri']
    Wp = m.fk(gabung(kamus_lengan('kiri', V_L_DIAM), kerangka=c['kerangka']))
    Mx = W0['tangan_kiri'] @ inv_(Wp['tangan_kiri']); M3 = Mx[:3, :3]
    T = lambda p: M3 @ np.asarray(p, float) + Mx[:3, 3]
    Rp = Wp['tangan_kiri'][:3, :3]; fj = Rp @ d2_
    P0 = Wp['tangan_kiri'][:3, 3] + fj * .075 * k
    C = P0 + np.array([0, .0, .0]) + np.array([-.005, .012, .035])
    mk = Bagian(B, res=.0022, segitiga=5200); mk.perhalus = 1
    mk.tambah(kotak(T(C), (.25, .024, .2), .007, M3), None, 'kayu', k=.003)
    ytop = C[1] + .012
    inv3 = np.linalg.inv(M3)
    lokal = lambda Q: (Q - Mx[:3, 3]) @ inv3.T                               # koordinat ikat -> koordinat dunia pada pose Diam
    mk.cat(daerah(lambda Q: (lambda L: np.maximum.reduce([(ytop - .006) - L[:, 1], L[:, 1] - (ytop + .003), np.abs(L[:, 0] - C[0]) - .115, np.abs(L[:, 2] - C[2]) - .09]))(lokal(Q))), 'rumput')
    hx = C[0] - .035; hz = C[2] - .005
    wy = ytop + .045
    mk.tambah(kotak(T((hx, wy, hz)), (.115, .09, .1), .004, M3), None, 'tembok', k=.002)
    for sg in (-1, 1):                                                         # atap pelana dua bidang
        ctr = np.array([hx + sg * .034, wy + .045 + .029 + .004, hz])
        mk.tambah(kotak(T(ctr), (.088, .011, .125), .004, M3 @ rotz(-sg * .62)), None, 'atap', k=.002)
    mk.tambah(kapsul(T((hx, wy + .045 + .062, hz - .062)), T((hx, wy + .045 + .062, hz + .062)), .008), None, 'atap2', k=.003)
    mk.tambah(kotak(T((hx + .035, wy + .095, hz - .02)), (.022, .05, .022), .002, M3), None, 'tembok', k=.002)  # cerobong
    mk.tambah(kotak(T((hx + .035, wy + .122, hz - .02)), (.027, .008, .027), .002, M3), None, 'atap2', k=.002)
    # pintu & jendela (cat) pada dinding depan
    zf = hz + .05
    def kotak_dunia(cx, cy, cz, sx, sy, sz):
        return kotak(T((cx, cy, cz)), (sx, sy, sz), .001, M3)
    mk.cat(kotak_dunia(hx - .02, wy - .012, zf, .028, .058, .02), 'pintu')
    mk.cat(kotak_dunia(hx + .03, wy + .0, zf, .026, .026, .02), 'kaca')
    for sg in (-1, 1):
        mk.cat(kotak_dunia(hx + sg * .0575, wy + .0, hz, .02, .026, .026), 'kaca')
    # pohon kecil
    tx, tz = C[0] + .085, C[2] + .045
    mk.tambah(kapsul(T((tx, ytop, tz)), T((tx, ytop + .04, tz)), .008, .006), None, 'batang', k=.003)
    mk.tambah(elips(T((tx, ytop + .068, tz)), (.03, .032, .03)), None, 'daun', k=.006)
    m.pasang(mk, 'tangan_kiri')
    # ---- gulungan denah: dirancang pada pose Menunjuk (tangan kanan), dipindah ke kerangka ikat tangan kanan
    sh2, el2, wr2, d_2, d2_2 = c['arah_lengan']['kanan']
    Wq = m.fk(gabung(kamus_lengan('kanan', V_R_TUNJUK), kerangka=c['kerangka']))
    My = W0['tangan_kanan'] @ inv_(Wq['tangan_kanan']); N3 = My[:3, :3]
    U = lambda p: N3 @ np.asarray(p, float) + My[:3, 3]
    fr = Wq['tangan_kanan'][:3, :3] @ d2_2; fr = fr / np.linalg.norm(fr)
    PR = Wq['tangan_kanan'][:3, 3] + fr * .075 * k
    a0, a1 = PR - fr * .2, PR + fr * .2
    gl = Bagian(B, res=.0019, segitiga=2600); gl.perhalus = 1
    gl.tambah(silinder(U(a0), U(a1), .026, .008), None, 'kertas', k=.003)
    gl.tambah(silinder(U(a0), U(a0 + fr * .018), .029, .005), None, 'tutup', k=.003)
    gl.tambah(silinder(U(a1 - fr * .018), U(a1), .029, .005), None, 'tutup', k=.003)
    invN = np.linalg.inv(N3)
    lokalR = lambda Q: (Q - My[:3, 3]) @ invN.T
    for off in (.07, .33):                                                   # dua pita kuning melingkar
        gl.cat(daerah(lambda Q, off=off: np.abs((lokalR(Q) - a0) @ fr - off) - .007), 'pita')
    m.pasang(gl, 'tangan_kanan')


# ---- klip
def pose_siap(t, D=4.0):
    o = pose_diam(t, D); o.update(kamus_lengan('kiri', V_L_DIAM)); o.update(kamus_lengan('kanan', V_R_DIAM))
    o['lengan_atas_kiri'] = (V_L_DIAM[0] + .012 * gel(t, D, 1, .6), V_L_DIAM[1], V_L_DIAM[2])
    o['lengan_atas_kanan'] = (V_R_DIAM[0] + .02 * gel(t, D, 1, 1.2), V_R_DIAM[1], V_R_DIAM[2])
    return o

def pose_jalan_a(t, D=1.15):
    o = pose_jalan(t, D); ph = 2 * np.pi * t / D
    o.update(kamus_lengan('kiri', V_L_DIAM)); o.update(kamus_lengan('kanan', V_R_DIAM))
    o['lengan_atas_kiri'] = (V_L_DIAM[0] + .03 * np.sin(2 * ph), V_L_DIAM[1], V_L_DIAM[2])
    o['lengan_atas_kanan'] = (V_R_DIAM[0] + .1 * np.sin(ph - .25), V_R_DIAM[1], V_R_DIAM[2])
    return o

def delta(a, b):
    return [y - x for x, y in zip(a, b)]

def lt(v, D, a=1.3, b=1.3):
    return [(0, 0), (a, v), (D - b, v), (D, 0)]

def memamerkan(c, D=7.0):
    dl, dr = delta(V_L_DIAM, V_L_TUNJUK), delta(V_R_DIAM, V_R_TUNJUK)
    return aksi(c, 'Memamerkan Maket', D, {
        'lengan_atas_kiri': {'rx': lt(dl[0], D), 'ry': lt(dl[1], D), 'rz': lt(dl[2], D)},
        'lengan_bawah_kiri': {'rx': lt(dl[3], D), 'ry': lt(dl[4], D)},
        'tangan_kiri': {'rx': lt(dl[5], D), 'ry': lt(dl[6], D), 'rz': lt(dl[7], D)},
        'lengan_atas_kanan': {'rx': lt(dr[0], D), 'ry': lt(dr[1], D), 'rz': lt(dr[2], D)},
        'lengan_bawah_kanan': {'rx': [(0, 0), (1.3, dr[3]), (1.8, dr[3] - .08), (2.4, dr[3]), (3.0, dr[3] - .08), (3.6, dr[3]), (4.2, dr[3] - .08), (4.8, dr[3]), (D - 1.3, dr[3]), (D, 0)],
                               'ry': lt(dr[4], D)},
        'tangan_kanan': {'rx': lt(dr[5], D), 'ry': lt(dr[6], D), 'rz': lt(dr[7], D)},
        'kepala': {'ry': lt(.3, D), 'rx': lt(.08, D)},
        'badan': {'ry': lt(.1, D)},
    }, dasar=pose_siap, D_dasar=4.0, masuk=1.0, keluar=1.0)

def mengamati(c, D=7.0):
    dl = delta(V_L_DIAM, V_L_AMATI)
    putar = [(0, 0), (1.6, 0), (2.4, .35), (3.2, -.3), (4.0, .3), (4.8, -.25), (5.4, 0), (D, 0)]
    return aksi(c, 'Mengamati Maket', D, {
        'lengan_atas_kiri': {'rx': lt(dl[0], D), 'ry': lt(dl[1], D), 'rz': lt(dl[2], D)},
        'lengan_bawah_kiri': {'rx': lt(dl[3], D), 'ry': lt(dl[4], D)},
        'tangan_kiri': {'rx': lt(dl[5], D), 'ry': lt(dl[6], D), 'rz': lt(dl[7], D)},
        'kepala': {'rx': lt(.22, D), 'rz': [(0, 0), (1.6, 0), (2.4, .1), (3.2, -.1), (4.0, .1), (4.8, -.08), (5.4, 0), (D, 0)]},
        'badan': {'rx': lt(.05, D)},
    }, dasar=pose_siap, D_dasar=4.0, masuk=1.0, keluar=1.0)


def bangun():
    m, c = badan(); pasang_alat(m, c); return m, c


if __name__ == '__main__':
    m, c = bangun(); kr = c['kerangka']
    klip = [('Diam', 4.0, lambda t: gabung(pose_siap(t, 4.0), kerangka=kr), True),
            ('Jalan', 1.15, lambda t: gabung(pose_jalan_a(t, 1.15), kerangka=kr), True), memamerkan(c), mengamati(c)]
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    print(tulis_glb(os.path.join(out, 'arsitek.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Arsitek', 'versi': '2.0', 'kategori': 'profesi'}))
