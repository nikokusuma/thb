"""Penari Tradisional v2.0 (halus): penari perempuan bersanggul berhias melati, ikat kepala emas bermata merah,
kebaya merah dengan tepi leher emas, selendang kuning menjuntai dari bahu, stagen emas, kain batik cokelat bertumpal,
gelang emas, bertelanjang kaki. Kipas merah-emas di tangan kiri. Semua motif/hiasan = cat.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Menari (berulang, 8 dtk: tangan bergantian terangkat, badan meliuk),
Memberi Salam (menyilakan dengan tangan kanan sambil membungkuk).
python3 penari_tradisional.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut, hiasan kepala tetap tajam)."""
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


B = bahan({'kulit': '#c68a62', 'rambut': '#17100e', 'atas': '#b01f35', 'bawah': '#6b3a22', 'sepatu': '#c68a62',
           'emas': '#e3b341', 'batik': '#2c1810', 'selendang': '#f2b632', 'selendang2': '#e0641e', 'melati': '#fbf8ee',
           'permata': '#d9262c', 'kipas': '#c8272d', 'kipas2': '#ecc050', 'kayu': '#7a4a26'},
          {'sepatu': .6, 'rambut': .65, 'emas': .35, 'permata': .3, 'kipas': .5, 'kipas2': .4, 'kayu': .6, 'selendang': .55, 'atas': .55})
m = ModelWajah('Penari Tradisional', B)
c = tubuh(m, dict(tinggi_total=1.6, lengan='panjang', bawah='rok', rok_bawah=.11, rok_lebar=1.0, rambut='sanggul',
                  bahu_lebar=.9, perut=.9, sudut_a=.72))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.lanjut = 1; m.perhalus = 3
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k
yb_ = m.rok['y_bawah']
m.tambah(kerucut_elips(1.0 * k, yb_, (.15 * k, .11 * k), (.218 * k, .165 * k), .03 * k), 'pinggul', 'bawah', k=.05, lentur=.06, prioritas=.016)
m.rok['prim'] = len(m.tambah_list) - 1
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .058 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)   # bahu: warna kebaya menang di dekat leher

# ---- kain batik: bintik emas teratur (koordinat busur), tumpal gelap di bawah bergaris emas
sp_y, sp_s, rd = .15 * k, .2 * k, .03 * k
def bintik(Q):
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    s = np.arctan2(x, z) * .2 * k
    sp = np.pi * .2 * k / 3
    ci = np.round(s / sp); cs = ci * sp
    yo = (ci % 2) * sp_y / 2
    j = np.round((y - .4 * k - yo) / sp_y); cy = .4 * k + yo + j * sp_y
    ok = (cy > .42 * k) & (cy < .93 * k) & (ci != 0)
    return np.where(ok, np.hypot(s - cs, y - cy) - rd, 1.0)
m.cat(daerah(bintik, P(-.4, .3, -.4), P(.4, 1.0, .4)), 'emas')
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - .235 * k) - .09 * k, 0 * Q[:, 0]), P(-.4, .12, -.4), P(.4, .36, .4)), 'batik')           # tumpal
m.cat(daerah(lambda Q: np.abs(Q[:, 1] - .125 * k) - .02 * k, P(-.4, .08, -.4), P(.4, .17, .4)), 'emas')    # tepi bawah
# ---- kebaya: leher V (kulit), lalu dua pita selendang di kiri-kanannya
def v_tepi(Q, a, b):
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    w = (y - 1.3 * k) * .55
    return np.maximum.reduce([np.abs(x) - w - b * k, w + a * k - np.abs(x), 1.3 * k - y, y - 1.455 * k, .02 * k - z])
m.cat(daerah(lambda Q: v_tepi(Q, -1.0, .0), P(-.2, 1.25, 0), P(.2, 1.5, .3)), 'kulit')
m.cat(elips(P(0, 1.47, .08), np.array([.05, .065, .12]) * k), 'kulit')
# ---- selendang kuning menjuntai dari bahu (dua pita depan), ujung jingga
for s_ in (-1, 1):
    m.cat(daerah(lambda Q, s_=s_: np.maximum.reduce([np.abs(Q[:, 0] - s_ * .0875 * k) - .0175 * k, .5 * k - Q[:, 1], Q[:, 1] - 1.45 * k,
                                                     .03 * k - Q[:, 2]]), P(-.3, .45, -.1), P(.3, 1.5, .4)), 'selendang')
    m.cat(daerah(lambda Q, s_=s_: np.maximum.reduce([np.abs(Q[:, 0] - s_ * .0875 * k) - .0175 * k, np.abs(Q[:, 1] - .525 * k) - .022 * k,
                                                     .03 * k - Q[:, 2]]), P(-.3, .45, -.1), P(.3, .6, .4)), 'selendang2')
# ---- stagen emas + permata
sabuk(m, c, y=1.03, lebar=.052, bahan='emas')
m.cat(elips(P(0, 1.03, .1), np.array([.026, .026, .1]) * k), 'permata')
# ---- gelang emas di pergelangan, tepi lengan kebaya
for sn in ('kanan', 'kiri'):
    sh_, el_, wr_, d_, d2_ = c['arah_lengan'][sn]
    m.cat(kapsul(wr_ - d2_ * .075 * k, wr_ - d2_ * .045 * k, .056 * k, .05 * k), 'emas')
# ---- hiasan kepala: ikat kepala emas bermata merah, melati di sanggul, anting emas
def jamang(Q):
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    yb = HC[1] + .09 * kh - .5 * np.maximum(z - HC[2], 0)
    return np.maximum.reduce([np.abs(y - yb) - .0085 * kh, HC[2] + .03 * kh - z, np.abs(x) - .1 * kh])
m.cat(daerah(jamang, H(-.2, -.1, -.1), H(.2, .25, .3)), 'emas')
m.cat(elips(H(0, .082, .104), np.array([.014, .014, .03]) * kh), 'permata')
Bn = H(0, .055, -.135); rr = np.array([.06, .06, .055]) * kh
for ph in range(6):
    a_ = ph * np.pi / 3; th = .95
    pp = Bn + rr * np.array([np.sin(th) * np.cos(a_), np.sin(th) * np.sin(a_), -np.cos(th)])
    m.cat(elips(pp, np.array([.0145, .0145, .0145]) * kh), 'melati')
m.cat(elips(Bn + rr * np.array([0, 0, -1.0]), np.array([.018, .018, .018]) * kh), 'permata')
for s_ in (-1, 1):
    m.cat(elips(H(s_ * .116, -.05, -.01), np.array([.012, .012, .012]) * kh), 'emas')

# ---- kipas merah-emas di tangan kiri (aksesori kaku): bilah tipis berpola rusuk, gagang kayu
def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, zf
wr2, d2L, nL, zfL = kerangka_tangan('kiri')
G = wr2 + d2L * .075 * k
u = d2L * .45 + zfL * .89; u /= np.linalg.norm(u)
nF = nL / np.linalg.norm(nL); wF = np.cross(nF, u); wF /= np.linalg.norm(wF)
AP = G - u * .035 * k               # titik pangkal kipas
TH = np.radians(64.0); RF = .235 * k; RI = .06 * k; TB = .0038 * k
def _kipas(Q):
    q = Q - AP; tt = q @ u; ww = q @ wF; nn = q @ nF
    r = np.hypot(tt, ww)
    return np.maximum.reduce([np.abs(nn) - TB, r - RF, np.abs(ww) * np.cos(TH) - tt * np.sin(TH), RI - r])
kp = Bagian(B, res=.0016, segitiga=800); kp.perhalus = 1
kp.tambah(Bentuk(_kipas, AP - .3 * k, AP + .3 * k), None, 'kipas', k=.001)
kp.tambah(kapsul(G - u * .075 * k, AP + u * .075 * k, .0085 * k, .0075 * k), None, 'kayu', k=.003)
def _cincin(Q):
    q = Q - AP; r = np.hypot(q @ u, q @ wF)
    return np.abs(r - .52 * RF) - .011 * k
kp.cat(daerah(_cincin, AP - .3 * k, AP + .3 * k), 'kipas2')
kp.cat(daerah(lambda Q: RF * .9 - np.hypot((Q - AP) @ u, (Q - AP) @ wF), AP - .3 * k, AP + .3 * k), 'kipas2')   # tepi luar
kp.cat(daerah(lambda Q: np.hypot((Q - AP) @ u, (Q - AP) @ wF) - RI * 1.35, AP - .3 * k, AP + .3 * k), 'kipas2')                               # pangkal
m.pasang(kp, 'tangan_kiri')


# ---- klip
def jalan_rok(D=1.3):
    return ('Jalan', D, lambda t: gabung(pose_jalan(t, D, A=.2), kerangka=c['kerangka']), True)

def menari(D=8.0):
    """Tarian anggun berulang: tangan kanan terangkat dulu (jari melentik), kipas di tangan kiri menyusul; badan meliuk,
    kepala miring, lutut mengayun lembut."""
    def kl(a, b, c_, d_, e):                # kurva periodik 0-2-4-6-8
        return [(0, a), (2, b), (4, c_), (6, d_), (8, e)]
    return aksi(c, 'Menari', D, {
        'lengan_atas_kanan': {'rx': kl(-.35, -.6, -.35, -.4, -.35), 'rz': kl(-.4, -1.15, -.45, -.35, -.4)},
        'lengan_bawah_kanan': {'rx': kl(-.9, -.7, -1.0, -.9, -.9)},
        'tangan_kanan': {'rz': [(0, 0), (1, .3), (2, 0), (3, -.3), (4, 0), (5, .1), (6, 0), (7, -.1), (8, 0)], 'rx': kl(.1, -.15, .1, .1, .1)},
        'lengan_atas_kiri': {'rx': kl(-.35, -.4, -.35, -.6, -.35), 'rz': kl(.4, .35, .4, 1.15, .4)},
        'lengan_bawah_kiri': {'rx': kl(-.9, -.9, -1.0, -.7, -.9)},
        'tangan_kiri': {'rz': [(0, 0), (1, .1), (2, 0), (3, -.1), (4, 0), (5, -.3), (6, 0), (7, .3), (8, 0)], 'rx': kl(.1, .1, .1, -.15, .1)},
        'badan': {'ry': kl(0, .14, 0, -.14, 0), 'rz': kl(0, -.07, 0, .07, 0)},
        'pinggul': {'rz': kl(0, .06, 0, -.06, 0), 'ry': kl(0, -.08, 0, .08, 0)},
        'kepala': {'rz': kl(.03, .1, -.03, -.1, .03), 'ry': kl(0, -.12, 0, .12, 0)},
        'paha_kanan': {'rx': [(0, 0), (1, -.1), (2, 0), (3, -.1), (4, 0), (5, -.1), (6, 0), (7, -.1), (8, 0)]},
        'paha_kiri': {'rx': [(0, 0), (1, -.1), (2, 0), (3, -.1), (4, 0), (5, -.1), (6, 0), (7, -.1), (8, 0)]},
        'betis_kanan': {'rx': [(0, 0), (1, .2), (2, 0), (3, .2), (4, 0), (5, .2), (6, 0), (7, .2), (8, 0)]},
        'betis_kiri': {'rx': [(0, 0), (1, .2), (2, 0), (3, .2), (4, 0), (5, .2), (6, 0), (7, .2), (8, 0)]},
    }, loop=True)

def salam(D=5.0):
    """Memberi salam: tangan kanan menyilakan (telapak terbuka ke atas), badan membungkuk anggun, kipas dipegang di depan perut."""
    def lt(a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]
    bow = [(0, 0), (1.2, 0), (2.1, .2), (3.0, .2), (D - 1.0, 0), (D, 0)]
    return aksi(c, 'Memberi Salam', D, {
        'lengan_atas_kanan': {'rx': lt(1.2, 1.0, -.8), 'rz': lt(1.2, 1.0, -.5)},
        'lengan_bawah_kanan': {'rx': lt(1.2, 1.0, -.9), 'ry': lt(1.2, 1.0, 1.1)},
        'tangan_kanan': {'rx': lt(1.2, 1.0, -.15)},
        'lengan_atas_kiri': {'rx': lt(1.2, 1.0, -.3), 'rz': lt(1.2, 1.0, -.15)},
        'lengan_bawah_kiri': {'rx': lt(1.2, 1.0, -1.0)},
        'badan': {'rx': bow},
        'kepala': {'rx': [(0, 0), (1.2, 0), (2.1, .14), (3.0, .14), (D - 1.0, 0), (D, 0)], 'rz': lt(1.2, 1.0, .08)},
    }, masuk=1.0, keluar=1.0)


if __name__ == '__main__':
    klip = [diam(c, 3.2), jalan_rok(), menari(), salam()]
    print(tulis_glb(os.path.join(sys.argv[1], 'penari_tradisional.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0063, segitiga=3500, info={'nama': 'Penari Tradisional', 'versi': '2.0', 'kategori': 'profesi'}))
