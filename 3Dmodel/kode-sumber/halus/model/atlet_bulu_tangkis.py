"""Atlet Bulu Tangkis v2.0 (halus): pemain bulu tangkis perempuan berkulit sawo matang, rambut hitam dikuncir, ikat kepala putih,
kaus olahraga oranye berleher V dengan garis putih di sisi badan, celana pendek biru tua dengan lis putih, kaus kaki putih dan sepatu
putih berpijak hijau limau (semuanya cat di atas satu permukaan tubuh yang mulus). Pita pergelangan putih di kedua tangan.
Raket di tangan kanan (gagang berpegangan hijau, tangkai, bingkai oval, senar) = bagian kaku yang ikut tulang tangan kanan.
Tulang: 18 tulang standar. Klip: Diam (siaga memegang raket), Jalan, Smes (mundur, melompat, memukul dari atas, mendarat), Bersorak (angkat raket dan melompat dua kali).
python3 atlet_bulu_tangkis.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(_d, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut, ikat kepala tetap tajam saat dilihat dari dekat)."""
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


B = bahan({'kulit': '#c28459', 'rambut': '#1f1612', 'atas': '#f2742a', 'bawah': '#24365e', 'sepatu': '#f6f6f2', 'sol': '#a8d83a',
           'kaos': '#f6f6f2', 'garis': '#fbfaf5', 'grip': '#a8d83a', 'rangka': '#262b34', 'senar': '#f3eec6', 'pita': '#fbfaf5'},
          {'sepatu': .5, 'rambut': .65, 'rangka': .35, 'senar': .5, 'grip': .6})
m = ModelWajah('Atlet Bulu Tangkis', B)
c = tubuh(m, dict(tinggi_total=1.66, lengan='pendek', bawah='celana_pendek', rambut='kuncir', bahu_lebar=.93, perut=.92))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.perhalus = 2; m.lanjut = 1
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# ---- kaus olahraga: leher V putih, garis samping putih
def vleher(y0, y1, lebar):
    return daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - y0 * k) * lebar, y0 * k - Q[:, 1], Q[:, 1] - y1 * k, .02 * k - Q[:, 2]]),
                  P(-.25, y0 - .05, 0), P(.25, y1 + .05, .3))
m.cat(vleher(1.285, 1.47, .62), 'garis')
m.cat(vleher(1.33, 1.47, .5), 'kulit')
m.cat(elips(P(0, 1.45, .06), np.array([.055, .07, .11]) * k), 'kulit')
for s_ in (-1, 1):   # garis putih di sisi badan
    m.cat(daerah(lambda Q, s_=s_: np.maximum.reduce([np.abs(s_ * Q[:, 0] - .15 * k) - .012 * k, Q[:, 1] - 1.36 * k, 1.0 * k - Q[:, 1]]), P(-.25, .95, -.2), P(.25, 1.4, .2)), 'garis')
# ---- celana pendek: sampai pertengahan paha, lis putih di ujungnya
yh = .629 * k
for sn, s_ in SISI.items():
    m.cat(daerah(lambda Q, s_=s_: np.maximum.reduce([yh - Q[:, 1], Q[:, 1] - .99 * k, np.abs(Q[:, 0] - s_ * .095 * k) - .1 * k]),
                 P(s_ * .095 - .1, .55, -.2), P(s_ * .095 + .1, 1.0, .2)), 'bawah')
    m.cat(daerah(lambda Q, s_=s_: np.maximum.reduce([np.abs(Q[:, 1] - yh - .012 * k) - .012 * k, np.abs(Q[:, 0] - s_ * .095 * k) - .1 * k]),
                 P(s_ * .095 - .1, .55, -.2), P(s_ * .095 + .1, .7, .2)), 'garis')
sabuk(m, c, y=1.03, lebar=.02, bahan='garis')
kaus_kaki(m, c, atas=.3, bahan='kaos')
m.cat(daerah(lambda Q: Q[:, 1] - .03 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')
# ---- pita pergelangan tangan
for sn in ('kanan', 'kiri'):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    m.cat(kapsul(wr - d2 * .05 * k, wr - d2 * .012 * k, .05 * k), 'pita')
# ---- ikat kepala putih (cat melingkar di dahi dan samping kepala)
yb = HC[1] + .062 * kh
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 1] - yb) - .0135 * kh, (HC[2] - .085 * kh) - Q[:, 2],
                                          .6 - np.sqrt(((Q[:, 0] - HC[0]) / (.125 * kh)) ** 2 + ((Q[:, 2] - HC[2]) / (.13 * kh)) ** 2)]),
             H(-.2, .03, -.2), H(.2, .1, .25)), 'pita')


# ---- raket di tangan kanan
def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, np.stack([n, d2, zf], 1), zf

wr, d2, n, R, zf = kerangka_tangan('kanan')
rk = Bagian(B, res=.0014, segitiga=3600); rk.perhalus = 0
rk.tambah(kapsul(wr - d2 * .035 * k, wr + d2 * .19 * k, .0165 * k), None, 'grip', k=.004)                        # gagang
rk.tambah(elips(wr - d2 * .038 * k, (.019 * k, .019 * k, .019 * k)), None, 'rangka', k=.003)                     # ujung gagang
rk.tambah(kapsul(wr + d2 * .18 * k, wr + d2 * .43 * k, .0075 * k, .0056 * k), None, 'rangka', k=.004)           # tangkai
pc = wr + d2 * .62 * k; AY, AZ = .175 * k, .125 * k
ring = [pc + d2 * AY * np.cos(a) + zf * AZ * np.sin(a) for a in np.linspace(0, 2 * np.pi, 33)]
rk.tambah(tabung_jalur(ring, .0074 * k), None, 'rangka', k=.004)                                                  # bingkai oval
for sg in (-1, 1):                                                                                                # sambungan tangkai ke bingkai
    a = np.pi + sg * .75
    rk.tambah(kapsul(wr + d2 * .43 * k, pc + d2 * AY * np.cos(a) + zf * AZ * np.sin(a), .0058 * k), None, 'rangka', k=.004)
for zz in (-.085, -.043, 0, .043, .085):                                                                          # senar tegak
    hl = AY * np.sqrt(1 - (zz * k / AZ) ** 2)
    rk.tambah(kapsul(pc + zf * zz * k - d2 * hl, pc + zf * zz * k + d2 * hl, .0028 * k), None, 'senar', k=.002)
for dd in (-.125, -.083, -.042, 0, .042, .083, .125):                                                             # senar mendatar
    hw = AZ * np.sqrt(1 - (dd * k / AY) ** 2)
    rk.tambah(kapsul(pc + d2 * dd * k - zf * hw, pc + d2 * dd * k + zf * hw, .0028 * k), None, 'senar', k=.002)
m.pasang(rk, 'tangan_kanan')


# ---- klip
def pose_siap(t, D=3.4):
    """Siaga: raket dipegang di depan dada (siku kanan menekuk), tangan kiri santai sedikit terbuka."""
    o = pose_diam(t, D)
    o['lengan_atas_kanan'] = (-.42 + .03 * gel(t, D, 1, .6), 0, .44)
    o['lengan_bawah_kanan'] = (-1.15 + .04 * gel(t, D, 1, .1), 0, .75)
    o['tangan_kanan'] = (.12, 0, 0)
    a = list(o['lengan_atas_kiri']); a[2] += .1; o['lengan_atas_kiri'] = tuple(a)
    return o

def pose_jalan_s(t, D=1.15):
    o = pose_jalan(t, D, A=.36)
    ph = 2 * np.pi * t / D
    o['lengan_atas_kanan'] = (-.42 + .05 * np.sin(ph), 0, .44)
    o['lengan_bawah_kanan'] = (-1.15 + .05 * np.sin(ph + .6), 0, .75)
    o['tangan_kanan'] = (.12, 0, 0)
    return o

def tahan(D, mulai, selesai, v, jeda=.45):
    """Kurva: naik ke v pada 'mulai', tertahan sampai 'selesai', kembali ke 0 pada akhir (D)."""
    return [(0, 0), (mulai, v), (selesai, v), (D, 0)]

D_S = 3.4
def smes():
    D = D_S
    j = [(0, 0), (.55, 0), (1.0, 1), (1.25, -.12), (1.85, -.12), (2.1, .75), (2.45, 0), (D, 0)]       # jongkok -> melompat -> mendarat
    kk = {
        'lengan_atas_kanan': {'rx': [(0, 0), (.6, -1.0), (1.15, -2.45), (1.55, -2.1), (2.0, -.55), (2.65, 0), (D, 0)], 'rz': [(0, 0), (1.15, -.5), (1.55, -.4), (2.0, -.2), (2.65, 0), (D, 0)]},
        'lengan_bawah_kanan': {'rx': [(0, 0), (.6, -.15), (1.15, .35), (1.55, 1.0), (2.0, .65), (2.65, 0), (D, 0)], 'rz': [(0, 0), (.6, -.5), (1.15, -.75), (2.0, -.5), (2.65, 0), (D, 0)]},
        'tangan_kanan': {'rx': [(0, 0), (1.15, -.2), (1.55, .45), (2.0, .15), (2.65, 0), (D, 0)]},
        'lengan_atas_kiri': {'rx': [(0, 0), (.6, -1.2), (1.15, -2.1), (1.55, -1.9), (2.0, -.6), (2.65, 0), (D, 0)], 'rz': [(0, 0), (1.15, .55), (2.0, .35), (D, 0)]},
        'lengan_bawah_kiri': {'rx': [(0, 0), (1.15, -.3), (2.0, -.5), (D, 0)]},
        'badan': {'rx': [(0, 0), (.6, -.05), (1.15, -.2), (1.55, .03), (2.0, .2), (2.65, 0), (D, 0)],
                  'ry': [(0, 0), (.6, -.2), (1.15, -.5), (1.55, .3), (2.0, .5), (2.65, 0), (D, 0)]},
        'kepala': {'rx': [(0, 0), (1.15, -.3), (1.55, -.2), (2.1, .1), (D, 0)]},
    }
    for sn in ('kanan', 'kiri'):
        kk['paha_' + sn] = {'rx': [(t_, -.5 * v) if v >= 0 else (t_, .1 * v) for t_, v in j]}
        kk['betis_' + sn] = {'rx': [(t_, (1.0 * v if v >= 0 else .6 * -v)) for t_, v in j]}
        kk['kaki_' + sn] = {'rx': [(t_, -.5 * v if v >= 0 else .15 * v) for t_, v in j]}
    nama, Dd, fn, loop = aksi(c, 'Smes', D, kk, dasar=pose_siap, D_dasar=3.4, masuk=.5, keluar=.5)
    def f(t):
        o = fn(t)
        o['_angkat'] = float(.24 * np.sin(np.pi * np.clip((t - 1.0) / .95, 0, 1)) ** 1.2)
        return o
    return (nama, D, f, False)

D_C = 4.2
def bersorak():
    D = D_C
    lompat1 = lambda t: .17 * np.sin(np.pi * np.clip((t - 1.1) / .8, 0, 1)) ** 1.2 + .17 * np.sin(np.pi * np.clip((t - 2.2) / .8, 0, 1)) ** 1.2
    j = [(0, 0), (.9, 0), (1.1, .5), (1.4, -.1), (1.95, -.1), (2.2, .5), (2.5, -.1), (3.05, -.05), (3.4, 0), (D, 0)]
    kk = {
        'lengan_atas_kanan': {'rx': [(0, 0), (.9, -2.2), (D - .9, -2.2), (D, 0)], 'rz': [(0, 0), (.9, -.75), (D - .9, -.75), (D, 0)]},
        'lengan_bawah_kanan': {'rx': [(0, 0), (.9, .7), (D - .9, .7), (D, 0)], 'rz': [(0, 0), (.9, -.75), (D - .9, -.75), (D, 0)]},
        'lengan_atas_kiri': {'rx': [(0, 0), (.9, -2.4), (D - .9, -2.4), (D, 0)], 'rz': [(0, 0), (.9, .85), (D - .9, .85), (D, 0)]},
        'lengan_bawah_kiri': {'rx': [(0, 0), (.9, -.3), (D - .9, -.3), (D, 0)]},
        'kepala': {'rx': [(0, 0), (.9, -.3), (D - .9, -.3), (D, 0)]},
        'badan': {'rx': [(0, 0), (.9, -.1), (D - .9, -.1), (D, 0)]},
    }
    for sn in ('kanan', 'kiri'):
        kk['paha_' + sn] = {'rx': [(t_, -.4 * v if v >= 0 else .1 * v) for t_, v in j]}
        kk['betis_' + sn] = {'rx': [(t_, .8 * v if v >= 0 else .5 * -v) for t_, v in j]}
        kk['kaki_' + sn] = {'rx': [(t_, -.4 * v if v >= 0 else .12 * v) for t_, v in j]}
    nama, Dd, fn, loop = aksi(c, 'Bersorak', D, kk, dasar=pose_siap, D_dasar=3.4, masuk=.6, keluar=.6)
    def f(t):
        o = fn(t); o['_angkat'] = float(lompat1(t)); return o
    return (nama, D, f, False)

if __name__ == '__main__':
    kr = c['kerangka']
    klip = [('Diam', 3.4, lambda t: gabung(pose_siap(t, 3.4), kerangka=kr), True),
            ('Jalan', 1.15, lambda t: gabung(pose_jalan_s(t, 1.15), kerangka=kr), True), smes(), bersorak()]
    print(tulis_glb(os.path.join(sys.argv[1], 'atlet_bulu_tangkis.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Atlet Bulu Tangkis', 'versi': '2.0', 'kategori': 'profesi'}))
