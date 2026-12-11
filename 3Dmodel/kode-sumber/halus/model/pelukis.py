"""Pelukis v2.0 (halus): pelukis perempuan berambut sebahu, baret merah, kaus krem berlengan pendek, overall kuning mustar
(dada bertali, saku, kancing) bercipratan cat warna-warni (cat), sepatu kets putih. Palet kayu berbintik cat di tangan kiri,
kuas bertinta biru di tangan kanan. Kancing, saku, cipratan cat, wajah = cat.
Tulang: 18 tulang standar. Klip: Diam (siap melukis), Jalan, Melukis (sapuan kuas di depan sambil memandang), Mencampur (mengaduk cat di palet).
python3 pelukis.py <folder_keluaran>"""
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


B = bahan({'kulit': '#d9a07a', 'rambut': '#5a3320', 'atas': '#f6efe3', 'bawah': '#d49a2a', 'bawah2': '#a8741c', 'sepatu': '#f0ece2',
           'sol': '#8a6a4a', 'beret': '#c8372d', 'beret2': '#8f2420', 'kancing': '#f7e7a8', 'jahit': '#8a5a14',
           'p_merah': '#d8342c', 'p_kuning': '#f2c230', 'p_biru': '#2f63c9', 'p_hijau': '#3a9a4e', 'p_putih': '#fbfaf3', 'p_jingga': '#ea7a22',
           'kayu': '#c89a5e', 'gagang': '#b97a3a', 'logam': '#c2c9d0'},
          {'sepatu': .5, 'rambut': .65, 'logam': .3, 'beret': .85, 'beret2': .85, 'kayu': .55, 'gagang': .5, 'sol': .8,
           'p_merah': .45, 'p_kuning': .45, 'p_biru': .45, 'p_hijau': .45, 'p_putih': .45, 'p_jingga': .45})
m = ModelWajah('Pelukis', B)
c = tubuh(m, dict(tinggi_total=1.62, lengan='pendek', bawah='celana', rambut='sebahu', bahu_lebar=.93, perut=.94))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 0; m.perhalus = 2; m.sisi_maks = .055
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# bahu: warna kaus menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .06 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- overall (semua cat): dada (bib), dua tali pundak depan-belakang, ikat pinggang belakang, saku dada, kancing, lipatan ujung kaki
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - .088 * k, 1.03 * k - Q[:, 1], Q[:, 1] - 1.27 * k, .02 * k - Q[:, 2]]),
             P(-.2, .95, 0), P(.2, 1.35, .3)), 'bawah')                                                  # dada overall
for s_ in (-1, 1):
    m.cat(daerah(lambda Q, s_=s_: np.maximum.reduce([np.abs(Q[:, 0] - s_ * .075 * k) - .02 * k, 1.03 * k - Q[:, 1], Q[:, 1] - 1.47 * k]),
                 P(s_ * .075 - .1, 1.0, -.3), P(s_ * .075 + .1, 1.5, .3)), 'bawah')                      # tali pundak (menutup bahu)
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - .16 * k, np.abs(Q[:, 1] - 1.05 * k) - .035 * k, Q[:, 2] - .0]),
             P(-.3, .95, -.3), P(.3, 1.15, .05)), 'bawah')                                               # pinggang belakang
m.cat(kotak(P(0, 1.17, .12), np.array([.105, .074, .08]) * k, .006 * k), 'bawah2')                         # saku dada
for s_ in (-1, 1):
    m.cat(elips(P(s_ * .075, 1.245, .115), np.array([.0125, .0125, .06]) * k), 'kancing')                  # kancing tali
m.cat(elips(P(0, 1.445, .075), np.array([.062, .085, .12]) * k), 'kulit')                                  # leher bulat
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 1] - .235 * k) - .022 * k]), P(-.4, .1, -.4), P(.4, .4, .4)), 'bawah2')   # lipatan ujung kaki
m.cat(daerah(lambda Q: np.maximum(Q[:, 1] - .13 * k, .0 - Q[:, 1]), P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .03 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')

# ---- cipratan cat: bercak bulat di dada, paha, bahu, kaus
def bercak(x, y, z, r, mt, rz=.05):
    m.cat(elips(P(x, y, z), np.array([r, r * .85, rz]) * k), mt)
for (x, y, z, r, mt) in [(-.06, 1.15, .1, .026, 'p_merah'), (.1, .98, .1, .026, 'p_hijau'),
                         (-.11, .83, .075, .03, 'p_biru'), (.1, .7, .08, .028, 'p_merah'),
                         (-.1, .56, .07, .026, 'p_hijau'), (-.08, .72, .08, .024, 'p_kuning'), (.09, .45, .08, .025, 'p_jingga')]:
    bercak(x, y, z, r, mt)
m.cat(elips(P(.085, 1.0, -.1), np.array([.03, .03, .05]) * k), 'p_jingga')

# ---- baret merah (aksesori kaku di kepala): kubah pipih miring ke kiri, pita tepi, tangkai kecil di atas
br = Bagian(B, res=.0021, segitiga=2200); br.perhalus = 0
R_b = rotz(-.2) @ rotx(.12)
br.tambah(elips(H(.02, .09, -.012), np.array([.158, .088, .166]) * kh, R_b), None, 'beret', k=.012)
br.tambah(elips(H(.0, .03, -.01), np.array([.134, .042, .142]) * kh), None, 'beret2', k=.006, prioritas=.002)      # pita tepi bawah
br.tambah(kapsul(H(.02, .176, -.004), H(.026, .2, -.004), .011 * kh, .008 * kh), None, 'beret2', k=.006)         # tangkai
m.pasang(br, 'kepala')

# ---- kerangka tangan (sumbu: n = sisi telapak, d2 = sepanjang lengan bawah, zf = ke depan)
def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, np.stack([n, d2, zf], 1), zf

# ---- palet kayu di tangan kiri: pelat lonjong tipis bercak cat warna-warni
wr2, d2L, n2, R2, zf2 = kerangka_tangan('kiri')
nrm = zf2 * .9 - n2 * .3; nrm /= np.linalg.norm(nrm)
ax_ = d2L - (d2L @ nrm) * nrm; ax_ /= np.linalg.norm(ax_)
th_ = np.cross(nrm, ax_); th_ /= np.linalg.norm(th_)
Rp = np.stack([nrm, ax_, th_], 1)
pc2 = wr2 + d2L * .13 * k - n2 * .035 * k + zf2 * .02 * k
pl = Bagian(B, res=.0026, segitiga=900); pl.perhalus = 0
pl.tambah(elips(pc2, np.array([.0075, .13, .105]) * k, Rp), None, 'kayu', k=.002)
warna_p = ['p_merah', 'p_kuning', 'p_biru', 'p_hijau', 'p_putih', 'p_jingga']
pos_p = [(.08, -.03), (.09, .04), (.03, .075), (-.03, .07), (-.075, .03), (-.04, -.065)]
for (du, dv), mt in zip(pos_p, warna_p):
    pl.cat(elips(pc2 + Rp @ np.array([0, du, dv]) * k, np.array([.03, .02, .02]) * k, Rp), mt)             # bintik cat (dua sisi)
m.pasang(pl, 'tangan_kiri')

# ---- kuas di tangan kanan: gagang kayu panjang, selubung logam, bulu kuas biru; menembus kepalan
wr, d2, n_, R, zf = kerangka_tangan('kanan')
G = wr + d2 * .075 * k
w = zf * .94 + d2 * .3; w /= np.linalg.norm(w)
ks = Bagian(B, res=.0013, segitiga=700); ks.perhalus = 0
ks.tambah(kapsul(G - w * .075 * k, G + w * .2 * k, .0062 * k, .0058 * k), None, 'gagang', k=.002)
ks.tambah(kapsul(G + w * .2 * k, G + w * .245 * k, .0088 * k, .0088 * k), None, 'logam', k=.002)
ks.tambah(kapsul(G + w * .245 * k, G + w * .3 * k, .0094 * k, .0016 * k), None, 'p_biru', k=.002)
m.pasang(ks, 'tangan_kanan')


# ---- klip
def tambah_sudut(d, ekstra):
    d = dict(d)
    for b, v in ekstra.items():
        a = list(d.get(b, (0, 0, 0))) + [0] * 6
        d[b] = tuple(x + y for x, y in zip(a[:6], list(v) + [0] * 6))
    return d

SIAP = {'lengan_atas_kiri': (-.32, 0, -.1), 'lengan_bawah_kiri': (-.9, 0, 0), 'lengan_atas_kanan': (-.2, 0, .15), 'lengan_bawah_kanan': (-.6, 0, 0)}
def dasar(t): return tambah_sudut(pose_diam(t, 3.6), SIAP)

def diam_siap(D=3.6):
    return ('Diam', D, lambda t: gabung(dasar(t), kerangka=c['kerangka']), True)

def melukis(D=6.4):
    """Sapuan kuas di depan dengan tangan kanan sambil sesekali mundur memandang; tangan kiri menahan palet."""
    pdk = lambda v: [(0, 0), (1.1, v), (D - 1.1, v), (D, 0)]
    sapu = [(0, 0), (1.1, 0)] + [(1.4 + .55 * i, (.32 if i % 2 == 0 else -.28)) for i in range(7)] + [(D - 1.1, 0), (D, 0)]
    sapu_siku = [(0, 0), (1.1, 0)] + [(1.4 + .55 * i, (.1 if i % 2 == 0 else -.08)) for i in range(7)] + [(D - 1.1, 0), (D, 0)]
    return aksi(c, 'Melukis', D, {
        'lengan_atas_kanan': {'rx': pdk(-.7), 'rz': pdk(.05)},
        'lengan_bawah_kanan': {'rx': sapu_siku},
        'tangan_kanan': {'rx': sapu, 'rz': pdk(0)},
        'lengan_atas_kiri': {'rx': pdk(-.1)},
        'badan': {'rx': [(0, 0), (1.1, .06), (3.0, .1), (4.4, -.03), (D - 1.1, .05), (D, 0)]},
        'kepala': {'rx': [(0, 0), (1.1, -.05), (2.2, -.16), (3.4, .05), (4.4, -.14), (D - 1.1, -.04), (D, 0)],
                   'ry': [(0, 0), (1.1, 0), (2.4, .1), (3.6, -.08), (D - 1.1, 0), (D, 0)]},
    }, dasar=dasar, D_dasar=3.6, masuk=1.0, keluar=1.0)

def mencampur(D=5.2):
    """Kuas diaduk melingkar di atas palet sambil menunduk, lalu mencelup dan mengangkat kuas."""
    pdk = lambda v: [(0, 0), (1.0, v), (D - 1.0, v), (D, 0)]
    putar = [(0, 0), (1.0, 0)] + [(1.3 + .5 * i, (.25 if i % 2 == 0 else -.2)) for i in range(6)] + [(D - 1.0, 0), (D, 0)]
    return aksi(c, 'Mencampur', D, {
        'lengan_atas_kanan': {'rx': pdk(-.35), 'rz': pdk(.3), 'ry': pdk(.9)},
        'lengan_bawah_kanan': {'rx': pdk(-.3), 'rz': [(0, 0), (1.0, 0), (1.3, .0)] + [(1.3 + .5 * i, (.06 if i % 2 == 0 else -.06)) for i in range(1, 7)] + [(D - 1.0, 0), (D, 0)]},
        'tangan_kanan': {'rx': putar, 'rz': pdk(0)},
        'lengan_atas_kiri': {'rx': pdk(-.08)},
        'badan': {'rx': pdk(.08)},
        'kepala': {'rx': pdk(.22), 'ry': [(0, 0), (1.0, .0), (2.5, .1), (3.8, -.05), (D - 1.0, 0), (D, 0)]},
    }, dasar=dasar, D_dasar=3.6, masuk=1.0, keluar=1.0)


if __name__ == '__main__':
    klip = [diam_siap(3.6), jalan(c, 1.1), melukis(), mencampur()]
    print(tulis_glb(os.path.join(sys.argv[1], 'pelukis.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Pelukis', 'versi': '2.0', 'kategori': 'profesi'}))
