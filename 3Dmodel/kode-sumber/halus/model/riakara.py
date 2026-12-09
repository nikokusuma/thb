"""Riakara v2.0 (halus): penyihir cilik penjaga air (game Defense Earth). Kepala besar, topi daun lebar dengan
pucuk dan tetes air, anting toska, kerah & selempang kuning, tunik toska dengan permata tetes air, sabuk kuning,
celana pendek toska, sepatu kuning, tongkat daun dengan bola air di tangan kanan.
Tubuh = SATU permukaan halus (lentur di leher, bahu, siku, pinggang, lutut); wajah, sabuk, selempang, permata = cat.
Topi dan tongkat = Bagian kaku halus pada tulang 'kepala' dan 'tongkat'.
Tulang (sama dengan model lama, 17): akar, pinggul, badan, kepala, paha/betis/kaki, lengan_atas/lengan_bawah/tangan
x kanan/kiri, tongkat. Klip (nama sama dengan model lama): Diam, Jalan, Lambai, Sihir.
python3 riakara.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from manusia_halus import pose_diam, pose_jalan, SISI

BAHAN = {'kulit': mat('#f2c49c', .6), 'teal': mat('#19a6a0', .55), 'kuning': mat('#ffc938', .45),
         'daun': mat('#4bb94b', .55), 'air': mat('#50b3ff', .2, emis='#103a66'), 'gelap': mat('#1a2830', .55),
         'putih': mat('#ffffff', .3), 'mulut': mat('#9a4740', .6), 'pipi': mat('#f19c8c', .6),
         'daun_tua': mat('#2f8f3a', .6)}

SUDUT = .52                                   # A-pose
m = Model('Riakara', BAHAN); m.perhalus = 1
m.tulang('akar', None, (0, 0, 0))
m.tulang('pinggul', 'akar', (0, .5, 0))
m.tulang('badan', 'pinggul', (0, .56, 0))
m.tulang('kepala', 'badan', (0, .9, 0))
KER = {}; LENGAN = {}
for sn, s in (('kanan', -1), ('kiri', 1)):
    m.tulang('paha_' + sn, 'pinggul', (s * .09, .5, 0))
    m.tulang('betis_' + sn, 'paha_' + sn, (s * .09, .27, .005))
    m.tulang('kaki_' + sn, 'betis_' + sn, (s * .09, .075, -.005))
for sn, s in (('kanan', -1), ('kiri', 1)):
    sh = np.array([s * .195, .845, -.005])
    d = np.array([s * np.sin(SUDUT), -np.cos(SUDUT), 0.0])
    el = sh + d * .185
    d2 = d + np.array([0, 0, .12]); d2 /= np.linalg.norm(d2)
    wr = el + d2 * .165
    m.tulang('lengan_atas_' + sn, 'badan', sh)
    m.tulang('lengan_bawah_' + sn, 'lengan_atas_' + sn, el)
    m.tulang('tangan_' + sn, 'lengan_bawah_' + sn, wr)
    KER['lengan_bawah_' + sn] = kerangka_anggota(d2); KER['tangan_' + sn] = kerangka_anggota(d2)
    LENGAN[sn] = (sh, el, wr, d, d2)
GENGGAM = LENGAN['kanan'][2] + LENGAN['kanan'][4] * .05      # pusat kepalan kanan = poros tongkat
m.tulang('tongkat', 'tangan_kanan', GENGGAM)

# ---------------------------------------------------------------- tubuh (satu permukaan)
HC = np.array([0, 1.075, .0])
m.tambah(elips(HC, (.2, .205, .185)), 'kepala', 'kulit', k=.02, lentur=.03)
m.tambah(elips(HC + (0, -.075, .03), (.15, .11, .15)), 'kepala', 'kulit', k=.06, lentur=.03)      # pipi/dagu
m.tambah(kapsul((0, .83, 0), (0, .95, .01), .068), 'kepala', 'kulit', k=.07, lentur=.05)              # leher
for s in (-1, 1):
    m.tambah(elips(HC + (s * .195, -.01, -.005), (.03, .045, .035)), 'kepala', 'kulit', k=.015, lentur=.02)   # telinga
    m.tambah(elips(HC + (s * .212, -.03, .0), (.026, .036, .036)), 'kepala', 'teal', k=.012, lentur=.02)       # anting
# badan: tunik + kerah
m.tambah(elips((0, .72, 0), (.185, .155, .122)), 'badan', 'teal', k=.04, lentur=.05)
m.tambah(kapsul((-.15, .812, -.005), (.15, .812, -.005), .058), 'badan', 'teal', k=.05, lentur=.035)
m.tambah(elips((0, .615, .0), (.18, .09, .118)), 'badan', 'teal', k=.04, lentur=.07)
m.tambah(elips((0, .52, 0), (.16, .085, .108)), 'pinggul', 'teal', k=.04, lentur=.07)                  # pinggul
# lengan
for sn, s in (('kanan', -1), ('kiri', 1)):
    sh, el, wr, d, d2 = LENGAN[sn]
    m.tambah(kapsul(sh, el, .052, .046), 'lengan_atas_' + sn, 'teal', k=.03, lentur=.045)
    m.tambah(kapsul(el, wr, .04, .034), 'lengan_bawah_' + sn, 'kulit', k=.012, lentur=.04)
    m.tambah(elips(wr + d2 * .045, (.05, .055, .05)), 'tangan_' + sn, 'kulit', k=.02, lentur=.03)       # kepalan
# kaki
for sn, s in (('kanan', -1), ('kiri', 1)):
    x = s * .09
    m.tambah(kapsul((x, .5, 0), (x, .3, .004), .066, .06), 'paha_' + sn, 'teal', k=.04, lentur=.05)
    m.tambah(kapsul((x, .29, .005), (x, .095, -.004), .046, .04), 'betis_' + sn, 'kulit', k=.02, lentur=.045)
    m.tambah(elips((x, .046, .04), (.064, .052, .108)), 'kaki_' + sn, 'kuning', k=.025, lentur=.03)
    m.tambah(elips((x, .09, -.005), (.05, .035, .05)), 'kaki_' + sn, 'kuning', k=.025, lentur=.03)
m.kurang(kotak((0, -.1, 0), (3, .2, 3), .001), k=.006)        # telapak rata

# ---------------------------------------------------------------- cat (tanpa tonjolan)
m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - .565) - .02, np.abs(P[:, 0]) - .2), (-.2, .5, -.3), (.2, .63, .3)), 'kuning')         # sabuk
m.cat(kotak((0, .565, .12), (.046, .04, .06), .012), 'gelap')                                          # gesper
# selempang kuning menggantung dari kerah di dada kanan
m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 0] + .095 + (P[:, 1] - .8) * .12) - .022, P[:, 1] - .87,
                                          .66 - P[:, 1], .02 - P[:, 2]]), (-.2, .6, 0), (0, .9, .3)), 'kuning')
# permata tetes air di dada
def tetes(P, c=np.array([.03, .7, 0.]), r=.036):
    q = P[:, :2] - c[:2]
    bulat = np.hypot(q[:, 0], q[:, 1]) - r
    ujung = np.maximum(np.abs(q[:, 0]) * 1.6 + (q[:, 1] - r * 2.1) * .55, -q[:, 1])
    return np.maximum(np.minimum(bulat, ujung), .05 - P[:, 2])
m.cat(daerah(tetes, (-.05, .62, 0), (.1, .8, .3)), 'air')
m.cat(elips((.02, .715, .14), (.009, .013, .05)), 'putih')
# wajah
for s in (-1, 1):
    e = HC + (s * .068, .02, .17)
    m.cat(elips(e, (.026, .037, .05)), 'gelap')
    m.cat(elips(e + (s * .0 + .008, .014, 0), (.008, .009, .06)), 'putih')
    m.cat(elips(HC + (s * .11, -.04, .15), (.026, .015, .05)), 'pipi')
yM = HC[1] - .06
m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 1] - (yM + 9 * P[:, 0] ** 2)) - .0055, np.abs(P[:, 0]) - .032,
                                          .1 - P[:, 2]]), (-.1, yM - .04, .05), (.1, yM + .04, .3)), 'mulut')

# ---------------------------------------------------------------- kerah kuning (kaku pada badan, menutup pangkal leher)
kerah = Bagian(BAHAN, res=.003, segitiga=3000); kerah.perhalus = 0
kerah.tambah(torus((0, .858, -.005), .114, .042), None, 'kuning', k=.01)
m.pasang(kerah, 'badan')

# ---------------------------------------------------------------- topi daun (kaku pada kepala)
topi = Bagian(BAHAN, res=.0035, segitiga=7500); topi.perhalus = 0
topi.tambah(elips((0, 1.215, -.005), (.178, .105, .175)), None, 'daun', k=.02)
topi.tambah(kerucut_elips(1.21, 1.18, (.325, .315), (.335, .325), .013), None, 'daun', k=.03)
topi.tambah(kapsul((0, 1.3, -.005), (.012, 1.405, -.01), .028, .004), None, 'daun', k=.03)          # pucuk
topi.tambah(elips((.1, 1.315, .035), (.034, .036, .034)), None, 'air', k=.006)                         # tetes air
topi.tambah(kapsul((.1, 1.33, .035), (.1, 1.37, .035), .022, .004), None, 'air', k=.02)
topi.cat(daerah(lambda P: np.abs(P[:, 1] - 1.215) - .012, (-.4, 1.19, -.4), (.4, 1.24, .4)), 'daun_tua')   # pita topi
m.pasang(topi, 'kepala')

# ---------------------------------------------------------------- pose & klip
def pose_dasar(t, D=3.0):
    """Diam: lengan kiri santai, lengan kanan memegang tongkat di samping."""
    o = pose_diam(t, D)
    o['lengan_atas_kanan'] = (-.12 + .02 * gel(t, D, 1, .3), 0, .36)
    o['lengan_bawah_kanan'] = (-1.2 - .02 * gel(t, D, 1, .8), 0, 0)
    o['tangan_kanan'] = (0, 0, 0)
    o['lengan_atas_kiri'] = (o['lengan_atas_kiri'][0], 0, -.36)
    return o

def F(o): return gabung(o, kerangka=KER)

# arah tongkat di bind dihitung dari pose Diam (tegak, ujung atas sedikit ke luar dan ke depan)
W0 = m.W0(); Wd = m.fk(F(pose_dasar(0.0)))
Rw = (Wd['tongkat'] @ inv(W0['tongkat']))[:3, :3]
u_dunia = np.array([-.13, 1, .06]); u_dunia /= np.linalg.norm(u_dunia)
U = Rw.T @ u_dunia; G = GENGGAM
tg = Bagian(BAHAN, res=.003, segitiga=4000); tg.perhalus = 1
bawah, atas = G - U * .56, G + U * .5
tg.tambah(kapsul(bawah, atas, .016, .019), None, 'daun', k=.01)
tg.tambah(elips(bawah + U * .012, (.022, .022, .022)), None, 'daun_tua', k=.01)                    # ujung bawah
Rt = sumbu(U)
tg.tambah(elips(atas - U * .01, (.034, .03, .034), Rt), None, 'daun_tua', k=.02)                   # dudukan
for sd in (-1, 1):                                                                                   # dua daun
    dv = Rt @ np.array([sd * .8, .55, .1]); dv /= np.linalg.norm(dv)
    c = atas + U * .02 + dv * .07
    tg.tambah(elips(c, (.022, .075, .012), sumbu(dv, Rt[:, 2])), None, 'daun', k=.02)
tg.tambah(elips(atas + U * .085, (.058, .062, .058), Rt), None, 'air', k=.015)                      # bola air
tg.tambah(kapsul(atas + U * .12, atas + U * .17, .03, .004), None, 'air', k=.03)
tg.cat(elips(atas + U * .11 + Rt[:, 2] * .045 + Rt[:, 0] * .02, (.014, .02, .03), Rt), 'putih')
m.pasang(tg, 'tongkat')


def diam(D=3.0):
    return ('Diam', D, lambda t: F(pose_dasar(t, D)), True)

def jalan(D=1.0):
    def fn(t):
        o = pose_jalan(t, D, A=.48)
        ph = 2 * np.pi * t / D
        o['lengan_atas_kanan'] = (-.12 + .12 * np.sin(ph - .25), 0, .34)      # tangan bertongkat ayun kecil
        o['lengan_bawah_kanan'] = (-1.2 - .05 * np.sin(ph - .8), 0, 0)
        o['tangan_kanan'] = (-.12 * np.sin(ph - .25), 0, 0)
        o['lengan_atas_kiri'] = (o['lengan_atas_kiri'][0], 0, -.36)
        return F(o)
    return ('Jalan', D, fn, True)

def aksi(nama, D, kunci_tulang, masuk=.45, keluar=.55, D_dasar=3.0):
    ax = {'rx': 0, 'ry': 1, 'rz': 2, 'dx': 3, 'dy': 4, 'dz': 5}
    def fn(t):
        e = amplop(t, D, masuk, keluar); o = pose_dasar(t * D_dasar / D, D_dasar)
        add = {}
        for b, curves in kunci_tulang.items():
            v = [0.0] * 6
            for a_, keys in curves.items(): v[ax[a_]] = e * kunci(t, keys)
            add[b] = tuple(v)
        return gabung(o, add, kerangka=KER)
    return (nama, D, fn, False)

def lambai(D=2.0):
    w = [(i * D / 10, (.3 if i % 2 else -.3) if 2 <= i <= 8 else 0) for i in range(11)]
    return aksi('Lambai', D, {
        'lengan_atas_kiri': {'rz': [(0, 0), (D * .25, 1.42), (D * .75, 1.42), (D, 0)], 'rx': [(0, 0), (D * .25, -.35), (D * .75, -.35), (D, 0)]},
        'lengan_bawah_kiri': {'rz': [(t, (.95 + v) if 0 < t < D else 0) for t, v in w]},
        'tangan_kiri': {'rz': [(t, v * .6) for t, v in w]},
        'kepala': {'rz': [(0, 0), (D * .3, -.09), (D * .7, -.09), (D, 0)], 'rx': [(0, 0), (D * .4, -.05), (D, 0)]},
        'badan': {'rz': [(0, 0), (D * .3, -.04), (D * .7, -.04), (D, 0)]},
    })

def sihir(D=2.2):
    """Mengacungkan tongkat ke depan-atas, memutar bola air, tangan kiri terulur ke depan, lalu kembali."""
    K = lambda *v: [(D * a, b) for a, b in v]
    return aksi('Sihir', D, {
        'lengan_atas_kanan': {'rz': K((0, 0), (.25, -.15), (.45, -.2), (.6, -.15), (.78, -.2), (1, 0)),
                              'rx': K((0, 0), (.25, -.35), (.45, -.7), (.6, -.8), (.78, -.7), (1, 0))},
        'lengan_bawah_kanan': {'rx': K((0, 0), (.25, .3), (.45, .85), (.6, .95), (.78, .85), (1, 0))},
        'tangan_kanan': {'rz': K((0, 0), (.3, .2), (.42, -.2), (.54, .2), (.66, -.18), (.78, 0), (1, 0)),
                         'rx': K((0, 0), (.3, .3), (.42, .55), (.54, .3), (.66, .55), (.78, .4), (1, 0))},
        'lengan_atas_kiri': {'rx': K((0, 0), (.3, -.95), (.75, -1.0), (1, 0)),
                             'rz': K((0, 0), (.3, .35), (.75, .3), (1, 0))},
        'lengan_bawah_kiri': {'rx': K((0, 0), (.3, -.25), (.75, -.2), (1, 0))},
        'badan': {'rx': K((0, 0), (.28, -.08), (.75, -.06), (1, 0)),
                  'ry': K((0, 0), (.3, .1), (.75, .08), (1, 0))},
        'kepala': {'rx': K((0, 0), (.3, -.12), (.75, -.08), (1, 0))},
        'paha_kanan': {'rx': K((0, 0), (.14, -.14), (.3, .0), (.8, .0), (.9, -.1), (1, 0))},
        'betis_kanan': {'rx': K((0, 0), (.14, .26), (.3, .0), (.8, .0), (.9, .18), (1, 0))},
        'paha_kiri': {'rx': K((0, 0), (.14, -.14), (.3, .0), (.8, .0), (.9, -.1), (1, 0))},
        'betis_kiri': {'rx': K((0, 0), (.14, .26), (.3, .0), (.8, .0), (.9, .18), (1, 0))},
    }, masuk=.4, keluar=.5)


if __name__ == '__main__':
    out = os.path.join(sys.argv[1], 'riakara.glb')
    print(tulis_glb(out, m, [diam(), jalan(), lambai(), sihir()], res=.006, segitiga=19000,
                    ground=(['kaki_kanan', 'kaki_kiri'], .075),
                    info={'nama': 'Riakara', 'versi': '2.0', 'kategori': 'karakter'}))
