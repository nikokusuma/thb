"""Pinguin v2.0 (halus): pinguin gemuk berpunggung hitam, perut putih (cat), mata berlingkar putih, paruh dan kaki oranye
(cat), sirip hitam berbagian dalam putih, ekor pendek. Satu permukaan mulus dari badan, kepala, sirip, kaki, dan paruh.
Tulang: akar, badan, kepala, rahang, ekor, sayap_/ujung_sayap_ (kanan|kiri), paha_/telapak_ (kanan|kiri).
Klip: Diam (bernapas, menoleh), Jalan (berjalan menggoyang), Berkicau (kepala terangkat, paruh membuka, sirip direntangkan),
Mengepak (sirip mengepak sambil berjingkat).
python3 pinguin.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'putih': mat('#f6f5ef', .8), 'hitam': mat('#1f232b', .7), 'paruh': mat('#ec7a2a', .5), 'kaki': mat('#ee8a30', .55),
         'mata': mat('#0e0d0f', .25), 'kilau': mat('#ffffff', .3), 'pipi': mat('#f2a79a', .7)}
SISI = {'kanan': -1, 'kiri': 1}


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (tepi mata dan paruh tetap tajam saat didekati)."""
    pusat = None; radius = .2; lanjut = 1; lain = ()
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
        dekat = np.linalg.norm(C - s.pusat, axis=1) < s.radius
        for c_, r_ in s.lain: dekat |= np.linalg.norm(C - c_, axis=1) < r_
        near &= (L > res * .5) & dekat
        return s._pecah(V, F, N, near)


def buat():
    m = ModelWajah('Pinguin', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .3, 0)); m.tulang('leher', 'badan', (0, .5, .015)); m.tulang('kepala', 'leher', (0, .59, .02))
    m.tulang('rahang', 'kepala', (0, .635, .07)); m.tulang('ekor', 'badan', (0, .14, -.15))
    for sn, s in SISI.items():
        m.tulang('sayap_' + sn, 'badan', (s * .14, .5, 0)); m.tulang('ujung_sayap_' + sn, 'sayap_' + sn, (s * .205, .35, 0))
        m.tulang('paha_' + sn, 'akar', (s * .07, .12, 0)); m.tulang('telapak_' + sn, 'paha_' + sn, (s * .07, .035, .0))

    # ---- badan gemuk berbentuk telur, leher pendek, kepala bulat (semua bahan putih; hitam = cat)
    BD = [elips((0, .31, 0), (.155, .25, .165)), elips((0, .24, .01), (.165, .165, .17)), elips((0, .47, .01), (.12, .14, .115))]
    m.tambah(BD[0], 'badan', 'putih', k=.07, lentur=.12)
    m.tambah(BD[1], 'badan', 'putih', k=.07, lentur=.12)
    m.tambah(BD[2], 'badan', 'putih', k=.06, lentur=.1)
    m.tambah(kapsul((0, .46, .01), (0, .57, .02), .105, .085), 'leher', 'putih', k=.05, lentur=.07)
    HC = np.array([0, .645, .035]); RH = np.array([.082, .085, .09])
    m.tambah(elips(HC, RH), 'kepala', 'putih', k=.04, lentur=.05)
    # paruh: atas ikut kepala, bawah ikut rahang
    m.tambah(kapsul((0, .652, .108), (0, .641, .196), .0195, .005), 'kepala', 'putih', k=.01, lentur=.015, prioritas=.002)
    m.tambah(kapsul((0, .636, .106), (0, .633, .168), .0135, .0045), 'rahang', 'putih', k=.008, lentur=.012, prioritas=.002)
    # ekor pendek
    m.tambah(elips((0, .13, -.165), (.045, .02, .08), rotx(.35)), 'ekor', 'putih', k=.04, lentur=.05)
    # sirip: dua ruas, menggantung dan sedikit terbuka ke luar
    PH = .5
    for sn, s in SISI.items():
        R = rotz(s * PH)
        m.tambah(elips((s * .168, .442, 0), (.021, .095, .052), R), 'sayap_' + sn, 'putih', k=.035, lentur=.04)
        m.tambah(elips((s * .225, .335, 0), (.017, .085, .042), R), 'ujung_sayap_' + sn, 'putih', k=.035, lentur=.04)
    # kaki: tungkai pendek dan telapak berselaput (tiga jari)
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .07, .14, 0), (s * .07, .045, .008), .032, .023), 'paha_' + sn, 'putih', k=.03, lentur=.035)
        x0 = s * .07
        m.tambah(elips((x0, .014, .045), (.04, .011, .05)), 'telapak_' + sn, 'putih', k=.012, lentur=.015)
        for dx in (-.042, 0, .042):
            m.tambah(kapsul((x0, .02, .015), (x0 + dx, .012, .108), .017, .0115), 'telapak_' + sn, 'putih', k=.012, lentur=.015)
    m.kurang(kotak((0, -.2, 0), (6, .4, 6), .001), k=.006)

    # ---- cat: punggung/kepala/sirip hitam (di luar oval perut), sirip bagian dalam putih, paruh dan kaki oranye
    oval = elips((0, .30, .095), (.128, .235, .115))
    m.cat(daerah(lambda P: np.maximum(-oval.d(P), .09 - P[:, 1]), (-.6, 0, -.6), (.6, 1, .6)), 'hitam')
    for sn, s in SISI.items():
        e1 = elips((s * .168, .442, 0), (.0225, .097, .054), rotz(s * PH)); e2 = elips((s * .225, .335, 0), (.0185, .087, .044), rotz(s * PH))
        perp = np.array([s * np.cos(PH), np.sin(PH), 0]); c0 = np.array([s * .2, .39, 0])
        m.cat(daerah(lambda P, e1=e1, e2=e2, perp=perp, c0=c0: np.maximum.reduce([np.minimum(e1.d(P), e2.d(P)), (P - c0) @ perp + .008,
                                                                                .004 - np.min([b.d(P) for b in BD], 0)]),
                     (-.4, .2, -.2), (.4, .6, .2)), 'putih')
    m.cat(kapsul((0, .652, .108), (0, .641, .196), .0225, .0085), 'paruh')
    m.cat(kapsul((0, .636, .106), (0, .633, .168), .016, .0075), 'paruh')
    m.cat(daerah(lambda P: P[:, 1] - .068, (-.5, -.1, -.5), (.5, .2, .5)), 'kaki')
    # wajah: lingkar mata putih, mata hitam, kilau; pipi merah muda tipis
    for s in (-1, 1):
        d = np.array([s * .7, .2, .69]); d /= np.linalg.norm(d); P = HC + RH * d
        m.cat(elips(P, (.03, .03, .03)), 'putih')
        m.cat(elips(P + np.array([s * .004, .001, .005]), (.0175, .0175, .0175)), 'mata')
        dh = d + np.array([-s * .05, .08, .02]); dh /= np.linalg.norm(dh)
        m.cat(elips(HC + RH * dh, (.0058, .0058, .0058)), 'kilau')
    m.perhalus = 2
    m.pusat = HC + np.array([0, -.01, .03]); m.radius = .13
    m.sisi_maks = .03
    m.lain = [(np.array([s * .2, .38, 0]), .11) for s in (-1, 1)]       # sirip: tepi cat putih tetap rapi
    return m

KAKI = ['telapak_kanan', 'telapak_kiri']

def diam_(t, D=3.2):
    o = {'badan': (.012 * gel(t, D), 0, .008 * gel(t, D, 1, 1.0)), 'leher': (.015 * gel(t, D, 2, .4), .15 * gel(t, D, 1, .6), .02 * gel(t, D, 1, 2.0)), 'kepala': (.02 * gel(t, D, 2, .4), .2 * gel(t, D, 1, .6), .025 * gel(t, D, 1, 2.0)),
         'ekor': (.06 * gel(t, D, 2, .5), 0, .08 * gel(t, D, 1, 1.0)), 'rahang': (.01, 0, 0)}
    for sn, s in SISI.items():
        o['sayap_' + sn] = (.03 * gel(t, D, 1, .5), 0, s * (-.1 + .035 * gel(t, D, 1, .2 + (0 if s > 0 else .6))))
        o['ujung_sayap_' + sn] = (0, 0, s * .04 * gel(t, D, 1, -.6 + (0 if s > 0 else .6)))
    return o

def jalan_(t, D=1.0):
    ph = 2 * np.pi * t / D
    o = {'badan': (.05 + .02 * gel(t, D, 2, .8), .1 * np.sin(ph), -.11 * np.cos(ph)), 'leher': (-.02, -.04 * np.sin(ph), .05 * np.cos(ph)), 'kepala': (-.015, -.035 * np.sin(ph), .06 * np.cos(ph)),
         'ekor': (.04 * gel(t, D, 2, 1.5), 0, .18 * np.sin(ph)), 'rahang': (.02, 0, 0)}
    for sn, ph0, s in (('kanan', 0, -1), ('kiri', np.pi, 1)):
        p = ph + ph0; sw = lembut_pos(np.cos(p + .3), .25)
        o['paha_' + sn] = (-.5 * np.sin(p), 0, 0, 0, .012 * sw, 0); o['telapak_' + sn] = (.55 * sw, 0, 0, 0, .014 * sw, 0)
        o['sayap_' + sn] = (.1 * np.sin(p + 1.4), 0, s * (.1 + .22 * lembut_pos(-s * np.cos(ph), .2)))
        o['ujung_sayap_' + sn] = (0, 0, s * .1 * np.cos(ph + (0 if s > 0 else np.pi) - .8))
    return o

def berkicau_(t, D=3.8):
    e = amplop(t, D, 1.0, 1.1)
    buka = (.3 + .06 * gel(t, .38, 1, 0)) * ss((t - 1.0) / .3) * ss((D - 1.3 - t) / .3)
    gtr = .012 * gel(t, .19) * ss((t - 1.0) / .3) * ss((D - 1.3 - t) / .3)
    o = {'badan': (-.14 * e + gtr, 0, 0), 'leher': (-.28 * e, 0, 0), 'kepala': (-.3 * e + gtr, 0, 0), 'rahang': (buka, 0, 0), 'ekor': (-.2 * e, 0, 0)}
    for sn, s in SISI.items():
        o['sayap_' + sn] = (-.2 * e, 0, s * (.7 * e + .06 * gel(t, .38, 1, 0 if s > 0 else 1.2) * e))
        o['ujung_sayap_' + sn] = (0, 0, s * .25 * e)
    return gabung(diam_(t * 3.2 / D, 3.2), o)

def mengepak_(t, D=3.2):
    e = amplop(t, D, .6, .7)
    ph = 2 * np.pi * 4 * t / D
    o = {'badan': (.05 * e * np.sin(ph - 1.0), 0, 0), 'leher': (-.05 * e, 0, 0), 'kepala': (-.07 * e + .06 * e * np.sin(ph - 1.0), 0, 0), 'ekor': (.12 * e * np.sin(ph), 0, 0)}
    for sn, s in SISI.items():
        o['sayap_' + sn] = (0, 0, s * e * (.55 + .6 * np.sin(ph)))
        o['ujung_sayap_' + sn] = (0, 0, s * e * (.12 + .3 * np.sin(ph - .9)))
    return gabung(diam_(t * 3.2 / D, 3.2), o)

def klip():
    return [('Diam', 3.2, lambda t: gabung(diam_(t)), True), ('Jalan', 1.0, lambda t: gabung(jalan_(t)), True),
            ('Berkicau', 3.8, berkicau_, False), ('Mengepak', 3.2, mengepak_, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'pinguin.glb'), m, klip(), res=.0042, segitiga=6500,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Pinguin', 'versi': '2.0', 'kategori': 'hewan'}))
