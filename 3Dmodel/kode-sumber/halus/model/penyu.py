"""Penyu v2.0 (halus): tempurung kubah hijau zaitun dengan sisik (scute) gelap yang dicat rapi mengikuti
pola sel, perut (plastron) krem, kepala dengan paruh pucat dan bercak di atas kepala, mata hitam berkilau,
sirip depan panjang (dua tulang, lentur saat mengayuh), sirip belakang dan ekor pendek - semua satu
permukaan mulus. Tulang lama tetap: akar, badan, kepala, ekor, sirip_depan_*, sirip_belakang_*
(+ ujung_sirip_depan_*). Klip: Diam, Berenang, Makan.  python3 penyu.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial import cKDTree
from halus import *

BAHAN = {'cangkang': mat('#6b6a2c', .55), 'plat': mat('#3e3d18', .55), 'kulit': mat('#9aa560', .6),
         'bercak': mat('#5f6a30', .6), 'perut': mat('#e8dcae', .65), 'mata': mat('#101010', .2), 'kilau': mat('#ffffff', .3)}
SISI = {'kanan': -1, 'kiri': 1}
CK = ((0, .115, 0), (.18, .08, .25))     # tempurung (pusat, jari-jari)

def sisik():
    """Sisik tempurung: sel Voronoi pada bidang xz dengan titik tersusun seperti penyu (vertebral, kostal, marginal)."""
    p = [(0, .165), (0, .07), (0, -.035), (0, -.135), (0, -.205)]
    for s in (-1, 1):
        p += [(s * .095, .12), (s * .108, .02), (s * .102, -.08), (s * .078, -.165)]
    for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
        p.append((.205 * np.sin(a), .285 * np.cos(a)))
    pts = np.array(p); tree = cKDTree(pts)
    def fn(P):
        d, _ = tree.query(P[:, [0, 2]], k=2)
        v = .0075 - (d[:, 1] - d[:, 0])
        q = (P - np.array(CK[0])) / np.array(CK[1])
        dekat = np.abs(np.sqrt((q * q).sum(1)) - 1) < .06          # hanya di permukaan tempurung
        return np.where((P[:, 1] > .121) & dekat, v, 1.0)
    return daerah(fn, (-.2, .11, -.27), (.2, .21, .27))

def buat():
    m = Model('Penyu', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .12, 0))
    m.tulang('kepala', 'badan', (0, .11, .22)); m.tulang('ekor', 'badan', (0, .1, -.24))
    for sn, s in SISI.items():
        m.tulang('sirip_depan_' + sn, 'badan', (s * .13, .1, .13))
        m.tulang('ujung_sirip_depan_' + sn, 'sirip_depan_' + sn, (s * .24, .1, .1))
        m.tulang('sirip_belakang_' + sn, 'badan', (s * .1, .092, -.19))
    # tempurung + plastron
    m.tambah(elips(*CK), 'badan', 'cangkang', k=.02, lentur=.05)
    m.tambah(elips((0, .092, 0), (.155, .042, .215)), 'badan', 'perut', k=.025, lentur=.05)
    # leher + kepala + moncong
    m.tambah(kapsul((0, .105, .17), (0, .118, .27), .042, .036), 'kepala', 'kulit', k=.025, lentur=.04)
    m.tambah(elips((0, .126, .305), (.043, .038, .056)), 'kepala', 'kulit', k=.02, lentur=.03)
    m.tambah(elips((0, .118, .345), (.028, .024, .03)), 'kepala', 'kulit', k=.02, lentur=.02)
    # sirip depan (dua ruas), sirip belakang, ekor
    for sn, s in SISI.items():
        m.tambah(elips((s * .17, .1, .12), (.075, .022, .042), roty(s * .2)), 'sirip_depan_' + sn, 'kulit', k=.03, lentur=.04)
        m.tambah(elips((s * .33, .1, .055), (.115, .012, .045), roty(s * .38)), 'ujung_sirip_depan_' + sn, 'kulit', k=.03, lentur=.05)
        m.tambah(kapsul((s * .08, .095, -.17), (s * .13, .092, -.21), .028, .02), 'sirip_belakang_' + sn, 'kulit', k=.025, lentur=.03)
        m.tambah(elips((s * .17, .091, -.245), (.068, .011, .042), roty(s * .6)), 'sirip_belakang_' + sn, 'kulit', k=.025, lentur=.04)
    m.tambah(kapsul((0, .1, -.22), (0, .092, -.32), .03, .005), 'ekor', 'kulit', k=.02, lentur=.03)
    # sisik tempurung, bercak kepala & sirip, paruh, mata
    m.cat(sisik(), 'plat')
    rng = np.random.default_rng(3)
    for c, r in (((0, .16, .3), .011), ((.02, .157, .282), .009), ((-.02, .157, .282), .009), ((0, .153, .265), .008),
                 ((.016, .152, .325), .007), ((-.016, .152, .325), .007)):
        m.cat(elips(c, (r, .02, r * 1.15)), 'bercak')
    for s in (-1, 1):
        for i in range(7):
            x = s * (.24 + .03 * i); z = .085 - .028 * i * .8 + rng.uniform(-.012, .012)
            m.cat(elips((x, .12, z), (.011, .03, .009)), 'bercak')
    m.cat(daerah(lambda P: np.maximum(P[:, 1] - .113, .33 - P[:, 2]), (-.05, .08, .3), (.05, .14, .4)), 'perut')
    for s in (-1, 1):
        e = np.array((s * .036, .135, .318))
        m.cat(elips(e, (.01, .011, .012)), 'mata')
        m.cat(elips(e + (s * .006, .004, .004), (.0035, .0035, .0035)), 'kilau')
    m.perhalus = 2
    return m

def diam(t, D=3.0):
    o = {'akar': (0, 0, 0, 0, .006 * gel(t, D), 0), 'badan': (.015 * gel(t, D, 1, 1), 0, 0),
         'kepala': (.06 * gel(t, D), .08 * gel(t, D, 1, .8), 0), 'ekor': (0, .12 * gel(t, D), 0)}
    for sn, s in SISI.items():
        o['sirip_depan_' + sn] = (0, s * .05 * gel(t, D, 1, .5), s * .1 * gel(t, D))
        o['ujung_sirip_depan_' + sn] = (0, 0, s * .08 * gel(t, D, 1, -.8))
        o['sirip_belakang_' + sn] = (0, 0, s * .06 * gel(t, D, 1, 1))
    return o

def berenang(t, D=2.0):
    o = {'akar': (0, 0, 0, 0, .02 * gel(t, D, 1, 1.2), 0), 'badan': (.05 * gel(t, D, 1, 1.6), 0, 0),
         'kepala': (-.05 * gel(t, D, 1, 1.2), 0, 0), 'ekor': (0, .2 * gel(t, D), 0)}
    for sn, s in SISI.items():
        o['sirip_depan_' + sn] = (0, s * .3 * gel(t, D, 1, 1.4), s * (.1 + .6 * gel(t, D)))
        o['ujung_sirip_depan_' + sn] = (0, 0, s * .35 * gel(t, D, 1, -1.0))
        o['sirip_belakang_' + sn] = (0, s * .2 * gel(t, D, 1, .6), s * .3 * gel(t, D, 1, 1))
    return gabung(o)

def makan(t, D=1.4):
    """Kepala menjulur ke depan, menggigit dua kali ke bawah, lalu kembali ke pose Diam."""
    e = amplop(t, D, .35, .45)
    gigit = kunci(t, [(0, 0), (.35, 0), (.5, 1), (.62, .2), (.76, 1), (.92, 0), (D, 0)])
    add = {'kepala': ((.08 + .22 * gigit) * e, 0, 0, 0, -.01 * e, .07 * e), 'badan': (.05 * e, 0, 0)}
    for sn, s in SISI.items(): add['sirip_depan_' + sn] = (0, 0, s * -.12 * e)
    return gabung(diam(0), add)

def klip():
    return [('Diam', 3.0, lambda t: gabung(diam(t)), True), ('Berenang', 2.0, berenang, True), ('Makan', 1.4, makan, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'penyu.glb'), m, klip(), res=.0026, segitiga=4200,
                    info={'nama': 'Penyu', 'versi': '2.0', 'kategori': 'hewan'}))
