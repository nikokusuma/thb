"""Tukang Pos v2.0 (halus): tukang pos laki-laki berseragam kemeja biru muda lengan pendek dan celana biru tua, topi pet biru tua
berpita kuning dengan lencana bulat, tas kurir jingga yang disandang miring di pinggang belakang (tali = cat), surat bertanda
perangko di tangan kanan dan seikat surat di tangan kiri. Kancing, saku, papan nama, pundak, sabuk, kaus kaki, wajah = cat.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Menyerahkan (menyodorkan surat sambil mengangguk), Memilah (memilah surat di dada).
python3 tukang_pos.py <folder_keluaran>"""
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
        for c in s.cat_list:
            dc = c['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        near &= (L > res * .5) & (np.linalg.norm(C - s.pusat, axis=1) < s.radius)
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#b97a52', 'rambut': '#17110e', 'atas': '#6aa0d6', 'bawah': '#25375f', 'sepatu': '#24262b', 'kaos': '#eef0f2',
           'topi': '#25375f', 'topi2': '#1a2848', 'pita': '#f2c230', 'tas': '#d98a2e', 'tas2': '#a8601c', 'tali': '#8a4f1b',
           'kertas': '#fbfaf3', 'perangko': '#d9433a', 'kancing': '#f4f1e6', 'sabuk': '#2b2018', 'logam': '#c2c9d0',
           'bahu': '#25375f', 'sol': '#8c8f96', 'nama': '#f4f1e6', 'tali2': '#c9892e'},
          {'sepatu': .5, 'rambut': .65, 'logam': .3, 'topi': .65, 'topi2': .7, 'tas': .8, 'tas2': .8, 'tali': .8, 'pita': .5})
m = ModelWajah('Tukang Pos', B)
c = tubuh(m, dict(tinggi_total=1.74, lengan='pendek', bawah='celana', rambut='pendek', bahu_lebar=1.05, perut=1.0))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 0; m.perhalus = 2; m.sisi_maks = .055
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# bahu: warna seragam menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- seragam (semua cat): kerah V kaus putih, kancing, dua saku dada, papan nama, pundak, sabuk, kaus kaki, sepatu
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - 1.33 * k) * .55, 1.33 * k - Q[:, 1], Q[:, 1] - 1.45 * k, .02 * k - Q[:, 2]]),
             P(-.2, 1.1, 0), P(.2, 1.5, .3)), 'kaos')
m.cat(elips(P(0, 1.445, .075), np.array([.062, .085, .12]) * k), 'kulit')
sabuk(m, c, y=1.035, lebar=.03, bahan='sabuk')
m.cat(kotak((0, 1.035 * k, .1 * k), (.04 * k, .036 * k, .2), .004 * k), 'logam')                   # gesper
kancing(m, c, (1.23, 1.12), x=0, z=.14, r=.0095, bahan='kancing')
for s_ in (-1, 1):
    m.cat(kotak(P(s_ * .09, 1.285, .125), np.array([.07, .064, .08]) * k, .006 * k), 'bahu')        # saku dada (kain biru tua)
kaus_kaki(m, c, .3, 'kaos')
m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .028 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')
# tali tas: pita miring dari bahu kanan ke pinggul kiri (depan dan belakang)
A0 = np.array([-.1, 1.4]) * k; A1 = np.array([.17, 1.02]) * k
def tali(Q):
    ab = A1 - A0; t_ = np.clip(((Q[:, [0, 1]] - A0) @ ab) / (ab @ ab), 0, 1)
    d = np.linalg.norm(Q[:, [0, 1]] - (A0 + t_[:, None] * ab), axis=1)
    return np.maximum(d - .0185 * k, np.abs(Q[:, 0]) - .19 * k)
m.cat(daerah(tali, P(-.25, .95, -.3), P(.25, 1.45, .3)), 'tali')

# ---- topi pet (aksesori kaku di kepala): kubah biru tua, lidah di depan, pita kuning, lencana bulat
tp = Bagian(B, res=.0021, segitiga=2600); tp.perhalus = 0
_dome = elips(H(0, .078, -.024), np.array([.138, .116, .162]) * kh)
def _kubah(Q):
    zr = (Q[:, 2] - HC[2]) / kh
    tepi = HC[1] + (.055 + .42 * np.minimum(zr, 0)) * kh
    return smax(_dome.d(Q), tepi - Q[:, 1], .004)
tp.tambah(Bentuk(_kubah, _dome.lo, _dome.hi), None, 'topi', k=.008)
tp.tambah(elips(H(0, .062, .15), np.array([.098, .012, .086]) * kh, rotx(.2)), None, 'topi2', k=.006)
tp.cat(daerah(lambda Q: np.abs(Q[:, 1] - (HC[1] + .074 * kh)) - .016 * kh, H(-.3, .04, -.3), H(.3, .11, .3)), 'pita')     # pita topi
tp.cat(elips(H(0, .108, .142), np.array([.03, .026, .03]) * kh), 'pita')                          # lencana bulat
tp.cat(elips(H(0, .108, .147), np.array([.017, .014, .03]) * kh), 'topi2')
m.pasang(tp, 'kepala')

# ---- tas kurir: kotak jingga di pinggang belakang, tutup berpita, gesper (cat)
bag_c = P(.06, .93, -.145)
tg = Bagian(B, res=.0034, segitiga=1300); tg.perhalus = 0
tg.tambah(kotak(bag_c, np.array([.3, .25, .1]) * k, .02 * k), None, 'tas', k=.004)
tg.tambah(kotak(bag_c + P(0, .07, -.003), np.array([.31, .115, .106]) * k, .018 * k), None, 'tas2', k=.004, prioritas=.004)   # tutup
tg.cat(kotak(bag_c + P(0, .03, -.056), np.array([.05, .036, .012]) * k, .004 * k), 'logam')                                  # gesper
tg.cat(kotak(bag_c + P(.1, -.01, -.052), np.array([.075, .07, .01]) * k, .004 * k), 'tas2')                                  # saku tempel
m.pasang(tg, 'badan')

# ---- surat di tangan kanan (amplop bertanda perangko) dan seikat surat di tangan kiri
def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, np.stack([n, d2, zf], 1), zf
wr, d2, n, R, zf = kerangka_tangan('kanan')
pc = wr + d2 * .06 * k + zf * .095 * k + n * .0 * k
sr = Bagian(B, res=.0026, segitiga=500); sr.perhalus = 0
sr.tambah(kotak(pc, np.array([.0065, .105, .17]) * k, .002 * k, R), None, 'kertas', k=.002)
sr.cat(kotak(pc + R @ np.array([-.002, .03, .062]) * k, np.array([.02, .034, .03]) * k, .002 * k, R), 'perangko')               # perangko
for i in range(3):
    sr.cat(kotak(pc + R @ np.array([-.002, -.01 - .022 * i, -.02]) * k, np.array([.02, .006, .09 - .015 * (i == 2)]) * k, .001, R), 'garis')   # alamat
m.pasang(sr, 'tangan_kanan')
wr2, d2L, n2, R2, zf2 = kerangka_tangan('kiri')
pc2 = wr2 + d2L * .06 * k + zf2 * .09 * k
sb = Bagian(B, res=.0028, segitiga=600); sb.perhalus = 0
sb.tambah(kotak(pc2, np.array([.028, .105, .16]) * k, .004 * k, R2), None, 'kertas', k=.002)
sb.cat(kotak(pc2 + R2 @ np.array([0, .0, .0]) * k, np.array([.04, .03, .2]) * k, .001, R2), 'tali2')                              # tali pengikat
sb.cat(kotak(pc2 + R2 @ np.array([-.012, .03, .0]) * k, np.array([.012, .02, .14]) * k, .001, R2), 'perangko')
m.pasang(sb, 'tangan_kiri')


# ---- klip
def menyerahkan(D=5.6):
    """Menyodorkan surat ke depan dengan tangan kanan sambil mengangguk, tangan kiri memegang seikat surat."""
    pdk = lambda v: [(0, 0), (1.1, v), (D - 1.1, v), (D, 0)]
    return aksi(c, 'Menyerahkan', D, {
        'lengan_atas_kanan': {'rx': pdk(-1.15), 'rz': pdk(.12)},
        'lengan_bawah_kanan': {'rx': [(0, 0), (1.1, -.25), (2.4, -.15), (3.2, -.3), (D - 1.1, -.25), (D, 0)]},
        'tangan_kanan': {'rx': pdk(.15), 'rz': [(0, 0), (1.1, 0), (1.9, .12), (2.6, -.1), (D - 1.1, 0), (D, 0)]},
        'lengan_atas_kiri': {'rx': pdk(-.22), 'rz': pdk(.12)},
        'lengan_bawah_kiri': {'rx': pdk(-.4)},
        'badan': {'rx': [(0, 0), (1.1, .1), (2.2, .16), (3.0, .1), (D - 1.1, .1), (D, 0)]},
        'kepala': {'rx': [(0, 0), (1.1, .08), (1.8, .26), (2.4, .02), (3.0, .26), (3.6, .05), (D - 1.1, .06), (D, 0)]},
    }, masuk=1.0, keluar=1.0)

def memilah(D=6.4):
    """Seikat surat dipegang di depan dada dengan tangan kiri; tangan kanan membalik surat satu per satu."""
    pdk = lambda v: [(0, 0), (1.1, v), (D - 1.1, v), (D, 0)]
    balik = [(0, 0), (1.1, 0)] + [(1.4 + .6 * i, (.4 if i % 2 == 0 else -.1)) for i in range(7)] + [(D - 1.1, 0), (D, 0)]
    return aksi(c, 'Memilah', D, {
        'lengan_atas_kiri': {'rx': pdk(-.5), 'rz': pdk(-.08)},
        'lengan_bawah_kiri': {'rx': pdk(-1.0)},
        'tangan_kiri': {'rx': pdk(.2)},
        'lengan_atas_kanan': {'rx': pdk(-.55), 'rz': pdk(.1)},
        'lengan_bawah_kanan': {'rx': pdk(-.95)},
        'tangan_kanan': {'rx': balik},
        'badan': {'rx': pdk(.08)},
        'kepala': {'rx': pdk(.22), 'ry': [(0, 0), (1.1, 0), (2.2, -.12), (3.6, .12), (5.0, -.08), (D - 1.1, 0), (D, 0)]},
    }, masuk=1.0, keluar=1.0)


if __name__ == '__main__':
    klip = [diam(c, 3.6), jalan(c, 1.1), menyerahkan(), memilah()]
    print(tulis_glb(os.path.join(sys.argv[1], 'tukang_pos.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Tukang Pos', 'versi': '2.0', 'kategori': 'profesi'}))
