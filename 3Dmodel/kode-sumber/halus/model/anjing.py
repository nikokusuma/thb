"""Anjing v2.0 (halus): anjing cokelat keemasan dengan dada, moncong dan telapak krem, telinga cokelat tua
yang terkulai (bertulang sendiri, ikut bergoyang), hidung hitam, alis gelap, kalung merah dengan liontin emas.
Badan, leher, kepala, kaki dan ekor satu permukaan mulus; mata, alis, dada dan moncong dicat.
Tulang lama tetap: akar, pinggul, badan, leher, kepala, rahang, telinga_kanan/kiri, ekor_1..3,
paha_*, betis_*, kaki_* (depan/belakang, kanan/kiri). Klip: Diam, Jalan, Lari, Duduk, Menggonggong.
python3 anjing.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'bulu': mat('#c98b4a', .75), 'dada': mat('#f0d9b5', .8), 'telinga': mat('#7e4f24', .8),
         'hidung': mat('#161616', .45), 'alis': mat('#5a3516', .8), 'mata': mat('#121212', .25),
         'kilau': mat('#ffffff', .3), 'lidah': mat('#d9606f', .55), 'kalung': mat('#c0262d', .5),
         'tag': mat('#e8c04a', .35, .6), 'kaki': mat('#f0d9b5', .8)}

KAKI_TITIK = {}
for _sn, _s in SISI.items():
    KAKI_TITIK['depan_' + _sn] = [(_s * .098, .49, .235), (_s * .098, .28, .205), (_s * .098, .075, .225), (_s * .098, 0, .25)]
    KAKI_TITIK['belakang_' + _sn] = [(_s * .098, .49, -.275), (_s * .098, .29, -.2), (_s * .098, .145, -.335), (_s * .098, 0, -.31)]
EKOR = [(0, .585, -.46), (0, .655, -.55), (0, .73, -.61), (0, .81, -.65)]
Y_MULUT = .742
LEHER = ((0, .6, .26), (0, .75, .4))

def buat():
    m = Model('Anjing', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .53, -.27))
    m.tulang('badan', 'pinggul', (0, .54, 0))
    m.tulang('leher', 'badan', (0, .6, .3))
    m.tulang('kepala', 'leher', (0, .76, .41))
    m.tulang('rahang', 'kepala', (0, Y_MULUT, .46))
    for sn, s in SISI.items():
        m.tulang('telinga_' + sn, 'kepala', (s * .066, .845, .415))
    m.tulang('ekor_1', 'pinggul', EKOR[0]); m.tulang('ekor_2', 'ekor_1', EKOR[1]); m.tulang('ekor_3', 'ekor_2', EKOR[2])
    # badan: dada dalam, pinggang ramping, pinggul
    m.tambah(elips((0, .56, .17), (.14, .16, .21)), 'badan', 'bulu', k=.07, lentur=.14)
    m.tambah(elips((0, .565, -.06), (.124, .128, .23)), 'badan', 'bulu', k=.08, lentur=.16)
    m.tambah(elips((0, .565, -.3), (.13, .135, .17)), 'pinggul', 'bulu', k=.07, lentur=.13)
    m.tambah(kapsul(LEHER[0], LEHER[1], .09, .072), 'leher', 'bulu', k=.05, lentur=.09)
    # kepala: tengkorak bulat, moncong, rahang bawah dipisah celah mulut
    m.tambah(elips((0, .8, .43), (.083, .082, .088)), 'kepala', 'bulu', k=.035, lentur=.05)
    m.tambah(kapsul((0, .788, .48), (0, .782, .565), .046, .04), 'kepala', 'bulu', k=.035, lentur=.04)
    m.tambah(kapsul((0, .716, .47), (0, .722, .548), .03, .021), 'rahang', 'dada', k=.014, lentur=.012)
    m.kurang(kotak((0, Y_MULUT, .6), (.2, .009, .16), .004), k=.004)
    # telinga terkulai (bertulang sendiri) - pipih, sedikit miring ke luar
    for sn, s in SISI.items():
        m.tambah(elips((s * .088, .79, .415), (.016, .068, .042), rotz(s * .2)), 'telinga_' + sn, 'telinga', k=.014, lentur=.02, prioritas=.004)
    # kalung + liontin
    a = np.arctan2(LEHER[1][2] - LEHER[0][2], LEHER[1][1] - LEHER[0][1])
    kl = Bagian(BAHAN, res=.0016, segitiga=2600); kl.perhalus = 0
    kl.tambah(torus((0, .655, .315), .086, .015, rotx(a)), None, 'kalung', k=.002)
    kl.tambah(elips((0, .558, .398), (.021, .024, .007), rotx(a)), None, 'tag', k=.004)
    m.pasang(kl, 'leher')
    # ekor berantai, meruncing
    jr = [.03, .024, .018, .012]
    for i, nm in enumerate(['ekor_1', 'ekor_2', 'ekor_3']):
        m.tambah(kapsul(EKOR[i], EKOR[i + 1], jr[i], jr[i + 1]), nm, 'bulu', k=.02 if i else .045, lentur=.05)
    # kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, KAKI_TITIK['depan_' + sn], [.066, .046, .036, .032], 'badan', 'bulu', 'kaki', (.036, .026, .046), k_lebur=.03)
        kaki_hewan(m, 'belakang', sn, KAKI_TITIK['belakang_' + sn], [.088, .052, .037, .032], 'pinggul', 'bulu', 'kaki', (.036, .026, .046), k_lebur=.03)
    m.kurang(kotak((0, -.2, 0), (3, .4, 3), .001), k=.004)
    # ---- cat
    # dada krem (bercak bulat di depan dada, batas lengkung)
    m.cat(daerah(lambda P: np.maximum(np.linalg.norm((P - (0, .5, .33)) * (1, .9, 1.4), axis=1) - .115, .25 - P[:, 2])), 'dada')
    # moncong krem: bagian depan & bawah moncong
    def moncong(P):
        return np.maximum(.49 - P[:, 2], P[:, 1] - (.772 + .5 * (P[:, 2] - .49)))
    m.cat(daerah(moncong, (-.1, .68, .44), (.1, .84, .64)), 'dada')
    # telapak krem
    for n, t in KAKI_TITIK.items():
        m.cat(elips(np.array(t[3]) + (0, .01, .01), (.05, .035, .06)), 'kaki')
    # hidung
    m.cat(elips((0, .795, .6), (.03, .022, .03)), 'hidung')
    m.cat(kapsul((0, .782, .603), (0, .764, .6), .004), 'hidung')
    # mulut & lidah di celah
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - Y_MULUT) - .0047, .5 - P[:, 2])), 'lidah')
    # mata, kilau, alis
    for s in (-1, 1):
        e = np.array([s * .046, .825, .5])
        m.cat(elips(e, (.016, .017, .02)), 'mata')
        m.cat(elips(e + (s * .002, .007, .014), (.0035, .0035, .004)), 'kilau')
        m.cat(kapsul(e + (-s * .012, .025, .0), e + (s * .016, .03, -.012), .0055), 'alis')
    m.perhalus = 2
    return m

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']

def diam(t, D=3.0):
    return {'badan': (.012 * gel(t, D), 0, 0), 'leher': (.02 * gel(t, D, 1, .5), .05 * gel(t, D, 1, 1), 0),
            'kepala': (.04 * gel(t, D, 2, .3), .12 * gel(t, D, 1, .5), .03 * gel(t, D, 1, 1)), 'rahang': (.012 + .008 * gel(t, D, 2), 0, 0),
            'telinga_kanan': (.05 * gel(t, D, 2, .9), 0, -.04 * gel(t, D, 1, .4)), 'telinga_kiri': (.05 * gel(t, D, 2, 1.2), 0, .04 * gel(t, D, 1, .4)),
            'ekor_1': (0, 0, .25 * gel(t, D, 2)), 'ekor_2': (0, 0, .3 * gel(t, D, 2, -.6)), 'ekor_3': (0, 0, .35 * gel(t, D, 2, -1.2))}

def derap(t, D, A, fase, angkat=1.0, tekuk=1.0):
    o = {}
    for nm, ph0 in fase.items():
        ph = 2 * np.pi * (t / D + ph0)
        sw = lembut_pos(np.cos(ph + .3), .25)
        o['paha_' + nm] = (-A * np.sin(ph), 0, 0)
        if nm.startswith('depan'):
            o['betis_' + nm] = (-.3 * sw * tekuk, 0, 0); o['kaki_' + nm] = (1.0 * sw * angkat, 0, 0)
        else:
            o['betis_' + nm] = (.5 * sw * tekuk, 0, 0); o['kaki_' + nm] = (-.6 * sw * angkat, 0, 0)
    return o

def telinga(t, D, a, ph=0.0, k=1):
    return {'telinga_kanan': (a * gel(t, D, k, ph), 0, -.5 * a * gel(t, D, k, ph + .5)),
            'telinga_kiri': (a * gel(t, D, k, ph + .3), 0, .5 * a * gel(t, D, k, ph + .8))}

def jalan(t, D=1.0):
    o = derap(t, D, .34, {'belakang_kiri': 0, 'depan_kiri': .25, 'belakang_kanan': .5, 'depan_kanan': .75}, .9, .8)
    ext = {'badan': (.01 * gel(t, D, 2), .03 * gel(t, D), .02 * gel(t, D)), 'pinggul': (0, -.03 * gel(t, D), .02 * gel(t, D, 1, .5)),
           'kepala': (.05 * gel(t, D, 2, 1), -.04 * gel(t, D), 0), 'leher': (.03 * gel(t, D, 2, .6), 0, 0), 'rahang': (.04, 0, 0),
           'ekor_1': (0, 0, .3 * gel(t, D, 2)), 'ekor_2': (0, 0, .35 * gel(t, D, 2, -.7)), 'ekor_3': (0, 0, .4 * gel(t, D, 2, -1.4))}
    return gabung(o, ext, telinga(t, D, .12, 1.5, 2))

def lari(t, D=.55):
    o = derap(t, D, .8, {'belakang_kiri': 0, 'belakang_kanan': .08, 'depan_kiri': .45, 'depan_kanan': .53}, 1.0, 1.2)
    ext = {'pinggul': (.1 * gel(t, D, 1, .2), 0, 0), 'badan': (.08 * gel(t, D, 1, 1.4), 0, 0),
           'leher': (.06 * gel(t, D, 1, 2.2), 0, 0), 'kepala': (-.1 * gel(t, D, 1, 2.6), 0, 0), 'rahang': (.2, 0, 0),
           'ekor_1': (-.35 + .1 * gel(t, D, 1, .8), 0, 0), 'ekor_2': (.15 * gel(t, D, 1, .2), 0, 0), 'ekor_3': (.2 * gel(t, D, 1, -.4), 0, 0)}
    tl = telinga(t, D, .25, 2.4)
    for k in tl: tl[k] = (tl[k][0] - .35, tl[k][1], tl[k][2])
    return gabung(o, ext, tl)

def duduk(t, D=3.0):
    """Duduk tegak: pinggul turun, kaki belakang terlipat, kaki depan lurus; bernapas & ekor menyapu (loop)."""
    o = {'pinggul': (-.62, 0, 0), 'badan': (-.18 + .01 * gel(t, D), 0, 0),
         'leher': (.32 + .02 * gel(t, D, 1, .5), .05 * gel(t, D, 1, 1), 0), 'kepala': (.45 + .04 * gel(t, D, 2, .3), .14 * gel(t, D, 1, .5), .04 * gel(t, D, 1, 1)),
         'rahang': (.05 + .03 * gel(t, D, 2), 0, 0),
         'ekor_1': (1.1, .3 * gel(t, D, 2), 0), 'ekor_2': (.35, .25 * gel(t, D, 2, -.7), 0), 'ekor_3': (.2, .25 * gel(t, D, 2, -1.4), 0)}
    for sn in ('kanan', 'kiri'):
        o['paha_depan_' + sn] = (.8, 0, 0); o['betis_depan_' + sn] = (0, 0, 0); o['kaki_depan_' + sn] = (0, 0, 0)
        o['paha_belakang_' + sn] = (-.5, 0, 0); o['betis_belakang_' + sn] = (1.4, 0, 0); o['kaki_belakang_' + sn] = (-1.5, 0, 0)
    return gabung(o, telinga(t, D, .05, .9, 2))

def menggonggong(t, D=1.2):
    """Dua kali menggonggong: kepala menyentak ke depan, rahang membuka, lalu kembali ke pose Diam."""
    e = amplop(t, D, .2, .3)
    g = kunci(t, [(0, 0), (.18, 0), (.3, 1), (.45, .1), (.58, 1), (.74, 0), (D, 0)])
    add = {'badan': (-.03 * e, 0, 0), 'leher': (-.12 * e + .08 * g, 0, 0), 'kepala': (-.2 * e + .12 * g, 0, 0),
           'rahang': (.55 * g, 0, 0), 'telinga_kanan': (-.25 * g, 0, 0), 'telinga_kiri': (-.25 * g, 0, 0),
           'paha_depan_kanan': (-.06 * e, 0, 0), 'paha_depan_kiri': (-.06 * e, 0, 0),
           'betis_depan_kanan': (.06 * e, 0, 0), 'betis_depan_kiri': (.06 * e, 0, 0),
           'ekor_1': (-.15 * e, 0, .25 * gel(t, D, 2) * e)}
    return gabung(diam(0), add)

def klip():
    return [('Diam', 3.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.0, jalan, True), ('Lari', .55, lari, True),
            ('Duduk', 3.0, duduk, True), ('Menggonggong', 1.2, menggonggong, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'anjing.glb'), m, klip(), res=.003, segitiga=15000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Anjing', 'versi': '2.0', 'kategori': 'hewan'}))
