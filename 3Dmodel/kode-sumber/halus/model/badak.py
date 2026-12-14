"""Badak v2.0 (halus): badak putih kekar berkulit abu-abu dengan punuk di bahu, kepala panjang menunduk berbibir lebar kotak,
dua tanduk (besar di moncong, kecil di dahi), telinga tabung kecil, kaki pendek tebal berkuku tiga, ekor kecil berjumbai.
Badan, leher, kepala, tanduk, telinga, kaki, ekor = satu permukaan mulus; lipatan kulit, mata, lubang hidung dan perut terang dicat.
Tulang: akar, pinggul, badan, leher, leher2, kepala, rahang, telinga_*, ekor, ekor2, paha_/betis_/kaki_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (bernapas, telinga dan ekor bergerak), Jalan, Merumput (kepala turun, bibir mengunyah), Mengendus (kepala naik, mengendus udara).
python3 badak.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'kulit': mat('#8f9196', .8), 'perut': mat('#a9aaae', .8), 'lipat': mat('#7c7e84', .85), 'kuku': mat('#4a4547', .55),
         'tanduk': mat('#d9cfb8', .5), 'tanduk2': mat('#b5aa92', .55), 'mata': mat('#15110f', .25), 'kilau': mat('#ffffff', .3),
         'hidung': mat('#4e4b4d', .6), 'bibir': mat('#7a7c81', .7), 'dalam': mat('#c79c98', .7), 'jumbai': mat('#4d4a4c', .8)}


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, hidung, tanduk tetap tajam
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
        for (pc, pr) in getattr(s, 'perhalus_area', []):           # bentuk kecil (tanduk, telinga): bagi rata supaya lingkarnya bulat
            near |= (L > res * .4) & (np.linalg.norm(C - pc, axis=1) < pr)
        return s._pecah(V, F, N, near)

def buat():
    m = ModelWajah('Badak', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .95, -.55))
    m.tulang('badan', 'pinggul', (0, .95, .3))
    LEHER = [(0, 1.2, .86), (0, 1.1, 1.12), (0, .98, 1.34)]
    m.tulang('leher', 'badan', LEHER[0]); m.tulang('leher2', 'leher', LEHER[1]); m.tulang('kepala', 'leher2', LEHER[2])
    m.tulang('rahang', 'kepala', (0, .74, 1.78))
    m.tulang('telinga_kanan', 'kepala', (-.16, 1.2, 1.46)); m.tulang('telinga_kiri', 'kepala', (.16, 1.2, 1.46))
    m.tulang('ekor', 'pinggul', (0, 1.2, -1.04)); m.tulang('ekor2', 'ekor', (0, .86, -1.12))
    # ---- badan: dada, perut tong, pantat, punuk bahu
    m.tambah(elips((0, .94, .52), (.5, .46, .56)), 'badan', 'kulit', k=.14, lentur=.24)
    m.tambah(elips((0, .9, -.05), (.55, .46, .82)), 'badan', 'kulit', k=.16, lentur=.3)
    m.tambah(elips((0, .94, -.6), (.48, .43, .46)), 'pinggul', 'kulit', k=.16, lentur=.24)
    m.tambah(elips((0, 1.36, .58), (.27, .16, .32)), 'badan', 'kulit', k=.14, lentur=.18)
    # ---- leher tebal
    jr = [.32, .29, .26]
    for i, nm in enumerate(['leher', 'leher2']):
        m.tambah(kapsul(LEHER[i], LEHER[i + 1], jr[i], jr[i + 1]), nm, 'kulit', k=.08, lentur=.2)
    # ---- kepala panjang menunduk
    hd = np.array([0, -.42, .91]); hd /= np.linalg.norm(hd); R = sumbu(hd, (0, 1, 0))
    hc = np.array([0, 1.0, 1.5])
    def Hk(x, y, z): return hc + R[:, 0] * x + R[:, 1] * y + R[:, 2] * z
    m.tambah(elips(hc, (.2, .32, .22), R), 'kepala', 'kulit', k=.07, lentur=.12)
    m.tambah(elips(Hk(0, .24, -.03), (.17, .2, .17), R), 'kepala', 'kulit', k=.08, lentur=.1)
    m.tambah(elips(Hk(0, .43, -.03), (.2, .13, .13), R), 'kepala', 'kulit', k=.05, lentur=.07)           # bibir atas lebar kotak
    m.tambah(kapsul(Hk(0, .2, -.14), Hk(0, .44, -.12), .11, .1), 'rahang', 'kulit', k=.05, lentur=.08)     # rahang bawah
    for s in (-1, 1):
        m.tambah(elips(Hk(s * .13, .02, -.06), (.1, .16, .13), R), 'kepala', 'kulit', k=.06, lentur=.08)    # pipi
    # tanduk: besar di moncong, kecil di dahi
    d1 = np.array([0, .74, .67]); d1 /= np.linalg.norm(d1); b1 = Hk(0, .35, .1)
    m.tambah(kapsul(b1, b1 + d1 * .44, .092, .028), 'kepala', 'tanduk', k=.035, lentur=.05, prioritas=.01)
    d2 = np.array([0, .93, -.2]); d2 /= np.linalg.norm(d2); b2 = Hk(0, .06, .17)
    m.tambah(kapsul(b2, b2 + d2 * .2, .065, .026), 'kepala', 'tanduk', k=.03, lentur=.04, prioritas=.01)
    # telinga tabung kecil
    for sn, s_ in SISI.items():
        c = np.array([s_ * .15, 1.27, 1.42])
        m.tambah(elips(c, (.05, .055, .125), rotz(-s_ * .35)), 'telinga_' + sn, 'kulit', k=.035, lentur=.05)
        m.cat(elips(c + (0, .014, .0) + (-s_ * .004, 0, .012), (.028, .04, .09), rotz(-s_ * .35)), 'dalam')
    # ---- ekor kecil berjumbai
    m.tambah(kapsul((0, 1.2, -1.04), (0, .86, -1.12), .05, .035), 'ekor', 'kulit', k=.08, lentur=.09)
    m.tambah(kapsul((0, .86, -1.12), (0, .62, -1.13), .035, .028), 'ekor2', 'kulit', k=.02, lentur=.07)
    m.tambah(elips((0, .52, -1.13), (.055, .14, .055)), 'ekor2', 'jumbai', k=.03, lentur=.05)
    # ---- kaki pendek tebal
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, [(s * .3, .92, .52), (s * .29, .56, .54), (s * .29, .26, .52), (s * .29, 0, .55)],
                   [.22, .17, .14, .13], 'badan', 'kulit', 'kuku', (.1, .075, .1), k_lebur=.06)
        kaki_hewan(m, 'belakang', sn, [(s * .31, .92, -.56), (s * .3, .58, -.5), (s * .3, .3, -.6), (s * .3, 0, -.57)],
                   [.24, .18, .14, .13], 'pinggul', 'kulit', 'kuku', (.1, .075, .1), k_lebur=.06)
    m.kurang(kotak((0, -.2, 0), (6, .4, 6), .001), k=.012)
    # ---- cat: lipatan kulit, kuku, wajah
    def lipat(z0, lebar, kemiringan, y0=.5, y1=1.36):
        def f(P):
            u = P[:, 2] - (z0 + kemiringan * (P[:, 1] - 1.0) ** 2 * np.sign(P[:, 1] - 1.0 + 1e-9) * 0)
            return np.maximum.reduce([np.abs(u + .08 * np.sin((P[:, 1] - .5) * 4.2)) - lebar, y0 - P[:, 1], P[:, 1] - y1, .0 - P[:, 1] * 0])
        return daerah(f, (-1, y0 - .1, z0 - .3), (1, y1 + .1, z0 + .3))
    m.cat(lipat(.3, .02, 0), 'lipat')       # lipatan bahu
    m.cat(lipat(-.32, .018, 0, .55, 1.3), 'lipat')    # lipatan pinggang
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 2] - 1.02 - .3 * (P[:, 1] - 1.0)) - .018, (P[:, 1] - 1.25)), (-1, .6, .8), (1, 1.3, 1.3)), 'lipat')   # lipatan leher
    m.cat(daerah(lambda P: P[:, 1] - .09, (-1, -.1, -1.4), (1, .2, 1.4)), 'kuku')
    for s in (-1, 1):
        e = Hk(s * .185, .1, .085)
        m.cat(elips(e, (.026, .032, .03), R), 'mata')
        m.cat(elips(e + R @ np.array([s * .012, .012, .012]), (.01, .01, .01), R), 'kilau')
        m.cat(elips(Hk(s * .075, .55, .04), (.02, .025, .03), R), 'hidung')
    m.cat(daerah(lambda P: np.maximum(np.abs((P - Hk(0, .51, -.07)) @ R[:, 2]) - .0045, np.abs((P - Hk(0, .51, -.07)) @ R[:, 0]) - .15) +
                 np.where((P - hc) @ R[:, 1] > .38, 0, 1), (-1, .5, 1.5), (1, 1.4, 2.4)), 'hidung')      # garis bibir
    m.perhalus_area = [(b1 + d1 * .22, .3), (b2 + d2 * .1, .17), (np.array([.15, 1.3, 1.42]), .17), (np.array([-.15, 1.3, 1.42]), .17)]
    m.perhalus = 3; m.pusat = hc + np.array([0, .0, .1]); m.radius = .5; m.sisi_maks = None
    return m

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']
def diam(t, D=4.0):
    return {'badan': (.012 * gel(t, D), 0, 0), 'pinggul': (0, 0, .008 * gel(t, D, 1, .6)),
            'leher': (.025 * gel(t, D, 1, .4), .03 * gel(t, D, 1, 1), 0), 'leher2': (.02 * gel(t, D, 1, .8), .04 * gel(t, D, 1, 1.3), 0),
            'kepala': (.03 * gel(t, D, 2, .3), .06 * gel(t, D, 1, 1.6), .02 * gel(t, D, 1, .9)),
            'rahang': (.03 + .025 * gel(t, D, 4, 0.0), 0, 0),
            'ekor': (.04 * gel(t, D, 2), 0, .2 * gel(t, D, 1)), 'ekor2': (.07 * gel(t, D, 2, .8), 0, .28 * gel(t, D, 1, .9)),
            'telinga_kanan': (.05 * gel(t, D, 1), 0, .12 * gel(t, D, 2, .5)), 'telinga_kiri': (.05 * gel(t, D, 1, 1.4), 0, -.12 * gel(t, D, 2, 1.7))}
def jalan(t, D=2.0):
    o = pose_jalan4(t, D, kaki_list(m_), .24, 'langkah', 1.0)
    ext = {'badan': (.012 * gel(t, D, 2), 0, .025 * gel(t, D)), 'pinggul': (0, .035 * gel(t, D), .015 * gel(t, D, 1, .5)),
           'leher': (.05 * gel(t, D, 2, 1), .05 * gel(t, D), 0), 'leher2': (.04 * gel(t, D, 2, .6), .05 * gel(t, D, 1, .3), 0),
           'kepala': (-.03 * gel(t, D, 2, .2), .03 * gel(t, D, 1, .6), 0), 'rahang': (.03, 0, 0),
           'ekor': (.05, 0, .25 * gel(t, D)), 'ekor2': (.05, 0, .3 * gel(t, D, 1, -.7)),
           'telinga_kanan': (.04 * gel(t, D, 2), 0, .06 * gel(t, D, 2, .4)), 'telinga_kiri': (.04 * gel(t, D, 2, .5), 0, -.06 * gel(t, D, 2, 1.1))}
    return gabung(o, ext)
def merumput(t, D=6.0):
    e = amplop(t, D, 1.4, 1.2); ee = amplop(t, D, .8, .8)
    kunyah = .17 * lembut_pos(gel(t, .6, 1, -np.pi / 2) * .5 + .5, .1) * ss((t - 1.7) / .4) * ss((D - 1.4 - t) / .4)
    gigit = .05 * np.sin(2 * np.pi * (t - 1.5) / 1.6) * ss((t - 1.5) / .3) * ss((D - 1.5 - t) / .3)
    add = {'badan': (.04 * e, 0, 0), 'leher': (.34 * e + gigit, 0, 0), 'leher2': (.3 * e, 0, 0), 'kepala': (.28 * e, 0, 0),
           'rahang': (kunyah, 0, 0),
           'paha_depan_kanan': (-.25 * e, 0, 0), 'betis_depan_kanan': (.26 * e, 0, 0), 'kaki_depan_kanan': (-.05 * e, 0, 0),
           'ekor': (.04 * e, 0, .3 * gel(t, 2.4) * ee), 'ekor2': (.05 * e, 0, .35 * gel(t, 2.4, 1, -.8) * ee),
           'telinga_kanan': (.1 * e, 0, .15 * gel(t, 3, 1, 0) * e), 'telinga_kiri': (.1 * e, 0, -.15 * gel(t, 3, 1, 1.2) * e)}
    return gabung(diam(t * 4.0 / D), add)
def mengendus(t, D=4.6):
    e = amplop(t, D, .9, .9)
    endus = .05 * gel(t, .5) * ss((t - 1.0) / .3) * ss((D - 1.0 - t) / .3)
    add = {'badan': (-.03 * e, 0, 0), 'leher': (-.22 * e + endus, 0, 0), 'leher2': (-.2 * e, 0, 0), 'kepala': (-.3 * e + endus, .25 * kunci(t, [(0, 0), (1.2, 0), (2.0, 1), (3.0, -1), (3.7, 0), (D, 0)]) * e, 0),
           'rahang': (.05 * e * (.5 + .5 * gel(t, .5)), 0, 0), 'ekor': (-.2 * e, 0, .3 * gel(t, 1.8) * e), 'ekor2': (-.05 * e, 0, .3 * gel(t, 1.8, 1, -.6) * e),
           'telinga_kanan': (-.15 * e, 0, .2 * e), 'telinga_kiri': (-.15 * e, 0, -.2 * e)}
    return gabung(diam(t * 4.0 / D), add)

def klip():
    return [('Diam', 4.0, lambda t: gabung(diam(t)), True), ('Jalan', 2.0, jalan, True),
            ('Merumput', 6.0, merumput, False), ('Mengendus', 4.6, mengendus, False)]

m_ = None
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = m_ = buat()
    print(tulis_glb(os.path.join(out, 'badak.glb'), m, klip(), res=.0065, segitiga=11000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Badak', 'versi': '2.0', 'kategori': 'hewan'}))
