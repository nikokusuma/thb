"""Singa v2.0 (halus): badan kucing besar berwarna keemasan, perut & moncong krem, surai cokelat tebal
bergelombang di sekeliling kepala, hidung gelap, mata kuning, telinga bulat, ekor berjumbai.
Rahang bawah terpisah oleh celah mulut (mulut membuka saat mengaum).
Tulang lama tetap (akar, pinggul, badan, leher, kepala, rahang, ekor1, ekor2, paha_*, betis_*)
+ ekor3, kaki_* (telapak). Klip: Diam, Jalan, Lari, Mengaum, Menerkam.
python3 singa.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'bulu': mat('#d49a4c', .75), 'perut': mat('#ecd09a', .8), 'surai': mat('#6b3a16', .85),
         'surai2': mat('#8a4e1e', .85), 'hidung': mat('#3a1c1c', .55), 'mata': mat('#e8b020', .3),
         'pupil': mat('#050505', .3), 'gigi': mat('#f4f0e4', .45), 'mulut': mat('#8e3d45', .6),
         'cakar': mat('#e8c890', .65), 'kilau': mat('#ffffff', .3)}

KAKI_TITIK = {}
for _sn, _s in SISI.items():
    KAKI_TITIK['depan_' + _sn] = [(_s * .14, .64, .3), (_s * .14, .36, .33), (_s * .14, .1, .31), (_s * .14, 0, .34)]
    KAKI_TITIK['belakang_' + _sn] = [(_s * .15, .7, -.36), (_s * .15, .4, -.26), (_s * .15, .17, -.42), (_s * .15, 0, -.38)]
EKOR = [(0, .8, -.6), (0, .62, -.78), (0, .4, -.86), (0, .22, -.86)]
Y_MULUT = .826

def buat():
    m = Model('Singa', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .72, -.28))
    m.tulang('badan', 'pinggul', (0, .78, .2))
    m.tulang('leher', 'badan', (0, .84, .4))
    m.tulang('kepala', 'leher', (0, .92, .6))
    m.tulang('rahang', 'kepala', (0, Y_MULUT, .72))
    m.tulang('ekor1', 'pinggul', EKOR[0]); m.tulang('ekor2', 'ekor1', EKOR[1]); m.tulang('ekor3', 'ekor2', EKOR[2])
    # badan: dada dalam, pinggang ramping, pinggul
    m.tambah(elips((0, .78, .2), (.22, .26, .34)), 'badan', 'bulu', k=.1, lentur=.18)
    m.tambah(elips((0, .75, -.04), (.19, .22, .32)), 'badan', 'bulu', k=.12, lentur=.2)
    m.tambah(elips((0, .76, -.32), (.2, .23, .3)), 'pinggul', 'bulu', k=.1, lentur=.18)
    m.tambah(kapsul((0, .8, .32), (0, .9, .55), .15, .13), 'leher', 'bulu', k=.06, lentur=.12)
    # kepala: tengkorak bulat, moncong lebar, rahang bawah dipisah celah mulut
    m.tambah(elips((0, .93, .67), (.125, .12, .12)), 'kepala', 'bulu', k=.04, lentur=.06)
    m.tambah(elips((0, .875, .79), (.088, .068, .08)), 'kepala', 'perut', k=.045, lentur=.04)
    m.tambah(kapsul((0, .925, .7), (0, .895, .82), .05, .04), 'kepala', 'bulu', k=.04, lentur=.04)        # batang hidung
    for s in (-1, 1):
        m.tambah(elips((s * .045, .862, .82), (.045, .04, .045)), 'kepala', 'perut', k=.03, lentur=.03)   # pipi kumis
        R = rotz(-s * .3)
        m.tambah(elips((s * .085, 1.035, .63), (.042, .04, .02), R), 'kepala', 'bulu', k=.025, lentur=.04)  # telinga
        m.cat(elips((s * .085, 1.035, .645), (.026, .024, .012), R), 'perut')
    m.tambah(kapsul((0, .808, .73), (0, .806, .83), .045, .036), 'rahang', 'perut', k=.02, lentur=.012)
    m.kurang(kotak((0, Y_MULUT, .83), (.22, .007, .2), .0025), k=.003)
    # surai: cincin bergelombang di belakang wajah + menutup tengkuk dan dada atas
    surai = [elips((0, .9, .56), (.21, .22, .13))]
    m.tambah(surai[0], 'kepala', 'surai', k=.05, lentur=.12, prioritas=.01)
    for i in range(12):
        a = 2 * np.pi * i / 12
        c = (np.cos(a) * .19, .9 + np.sin(a) * .19, .57 - .02 * np.cos(2 * a))
        surai.append(elips(c, (.08, .08, .1)))
        m.tambah(surai[-1], 'kepala', 'surai', k=.035, lentur=.12, prioritas=.012)
    m.tambah(elips((0, .9, .44), (.2, .22, .14)), 'leher', 'surai', k=.08, lentur=.14, prioritas=.01)
    m.tambah(elips((0, .74, .46), (.15, .16, .12)), 'leher', 'surai', k=.08, lentur=.14, prioritas=.01)
    # ekor berantai + jumbai
    jr = [.032, .024, .02, .018]
    for i, nm in enumerate(['ekor1', 'ekor2', 'ekor3']):
        m.tambah(kapsul(EKOR[i], EKOR[i + 1], jr[i], jr[i + 1]), nm, 'bulu', k=.02 if i else .05, lentur=.07)
    m.tambah(elips((0, .17, -.86), (.045, .09, .045)), 'ekor3', 'surai', k=.03, lentur=.04)
    # kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, KAKI_TITIK['depan_' + sn], [.1, .065, .05, .046], 'badan', 'bulu', 'bulu', (.062, .042, .075), k_lebur=.04)
        kaki_hewan(m, 'belakang', sn, KAKI_TITIK['belakang_' + sn], [.12, .07, .05, .046], 'pinggul', 'bulu', 'bulu', (.062, .042, .075), k_lebur=.04)
    m.kurang(kotak((0, -.2, 0), (3, .4, 3), .001), k=.005)
    # ---- cat
    # perut & bagian dalam kaki lebih terang
    m.cat(daerah(lambda P: np.maximum.reduce([P[:, 1] - .6 + .05 * np.cos(P[:, 2] * 4), np.abs(P[:, 2] + .05) - .24, .44 - P[:, 1], np.abs(P[:, 0]) - .1])), 'perut')
    # surai dua warna: gumpalan luar lebih terang, batasnya lengkung halus
    def surai_luar(P):
        dm = np.min([b.d(P) for b in surai], 0)
        rad = np.linalg.norm((P[:, :2] - (0, .9)) * (1, .95), axis=1)
        return np.maximum(.235 - rad + .012 * np.sin(np.arctan2(P[:, 1] - .9, P[:, 0]) * 12), dm - .03)
    m.cat(daerah(surai_luar), 'surai2')
    # telapak (jari) krem
    for n, t in KAKI_TITIK.items():
        p = np.array(t[3])
        m.cat(elips(p + (0, .012, .085), (.06, .03, .035)), 'cakar')
    # wajah
    m.cat(elips((0, .905, .868), (.04, .026, .03)), 'hidung')
    m.cat(kapsul((0, .89, .875), (0, .872, .877), .006), 'hidung')
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - Y_MULUT) - .0045, .74 - P[:, 2])), 'mulut')
    m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 1] - Y_MULUT) - .0055, np.abs(P[:, 1] - Y_MULUT) * -1 + .0035,
                                              .855 - P[:, 2]])), 'gigi')
    for s in (-1, 1):
        e = np.array([s * .062, .955, .775])
        m.cat(elips(e, (.024, .019, .02)), 'mata')
        m.cat(elips(e + (s * .002, 0, .012), (.0055, .015, .01)), 'pupil')
        m.cat(elips(e + (s * .006, .007, .015), (.006, .004, .004)), 'kilau')
    m.perhalus = 1
    return m

def m_surai(P):
    return (np.linalg.norm((P - (0, .9, .56)) * (1, 1, .9), axis=1) < .33) & (P[:, 2] < .66)

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']

def diam(t, D=3.0):
    return {'badan': (.012 * gel(t, D), 0, 0), 'leher': (.02 * gel(t, D, 1, .5), .05 * gel(t, D, 1, 1), 0),
            'kepala': (.04 * gel(t, D, 2, .3), .15 * gel(t, D, 1, .5), .02 * gel(t, D, 1, 1)), 'rahang': (.02 + .01 * gel(t, D, 2), 0, 0),
            'ekor1': (.05 * gel(t, D, 2), 0, .12 * gel(t, D)), 'ekor2': (.05 * gel(t, D, 2, .4), 0, .2 * gel(t, D, 1, .9)),
            'ekor3': (.1 * gel(t, D, 2, .8), 0, .3 * gel(t, D, 1, 1.6))}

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

def jalan(t, D=1.4):
    o = derap(t, D, .32, {'belakang_kiri': 0, 'depan_kiri': .25, 'belakang_kanan': .5, 'depan_kanan': .75}, .9, .8)
    ext = {'badan': (.01 * gel(t, D, 2), .03 * gel(t, D), .02 * gel(t, D)), 'pinggul': (0, -.03 * gel(t, D), .02 * gel(t, D, 1, .5)),
           'kepala': (.05 * gel(t, D, 2, 1), -.04 * gel(t, D), 0), 'leher': (.03 * gel(t, D, 2, .6), 0, 0),
           'ekor1': (.1, 0, .2 * gel(t, D)), 'ekor2': (.05, 0, .3 * gel(t, D, 1, -.7)), 'ekor3': (.1, 0, .35 * gel(t, D, 1, -1.4))}
    return gabung(o, ext)

def lari(t, D=.7):
    o = derap(t, D, .75, {'belakang_kiri': 0, 'belakang_kanan': .08, 'depan_kiri': .45, 'depan_kanan': .53}, 1.0, 1.2)
    ext = {'pinggul': (.1 * gel(t, D, 1, .2), 0, 0), 'badan': (.08 * gel(t, D, 1, 1.4), 0, 0),
           'leher': (.06 * gel(t, D, 1, 2.2), 0, 0), 'kepala': (-.1 * gel(t, D, 1, 2.6), 0, 0),
           'ekor1': (-.4 + .1 * gel(t, D, 1, .8), 0, 0), 'ekor2': (.15 * gel(t, D, 1, .2), 0, 0), 'ekor3': (.25 * gel(t, D, 1, -.4), 0, 0)}
    return gabung(o, ext)

def mengaum(t, D=2.4):
    e = amplop(t, D, .45, .55)
    aum = ss((t - .35) / .3) * ss((D - .5 - t) / .35)
    get = .03 * np.sin(2 * np.pi * 7 * t) * aum
    add = {'badan': (-.06 * e, 0, 0, 0, .01 * e, 0), 'leher': (-.25 * e, 0, 0), 'kepala': (-.3 * e + get, 0, 0),
           'rahang': (.55 * aum, 0, 0), 'ekor1': (-.2 * e, 0, 0), 'ekor2': (.2 * e, 0, 0),
           'paha_depan_kanan': (-.12 * e, 0, 0), 'paha_depan_kiri': (-.12 * e, 0, 0),
           'betis_depan_kanan': (.1 * e, 0, 0), 'betis_depan_kiri': (.1 * e, 0, 0)}
    return gabung(diam(t * 3.0 / D), add)

def menerkam(t, D=1.6):
    """Merunduk (ancang-ancang), melompat dengan kaki depan menjulur, mendarat, kembali ke pose Diam."""
    c = ss(t / .45) * ss((.75 - t) / .22)                       # merunduk
    j = ss((t - .5) / .22) * ss((1.22 - t) / .25)               # menjulur di udara
    h = .38 * np.sin(np.pi * np.clip((t - .62) / .58, 0, 1)) ** 1.5
    r = ss((t - 1.1) / .15) * ss((D - t) / .3)                 # mendarat, sedikit menekuk
    add = {'badan': (.08 * c - .22 * j + .05 * r, 0, 0), 'pinggul': (-.06 * c + .12 * j, 0, 0),
           'leher': (.15 * c + .1 * j, 0, 0), 'kepala': (-.1 * c - .15 * j, 0, 0), 'rahang': (.4 * j, 0, 0),
           'ekor1': (-.1 * c - .4 * j, 0, 0), 'ekor2': (.2 * j, 0, 0), 'ekor3': (.2 * j, 0, 0)}
    for sn in ('kanan', 'kiri'):
        add['paha_depan_' + sn] = (.45 * c - 1.25 * j + .2 * r, 0, 0)
        add['betis_depan_' + sn] = (-.8 * c + .3 * j - .3 * r, 0, 0)
        add['kaki_depan_' + sn] = (.35 * c + .2 * j + .1 * r, 0, 0)
        add['paha_belakang_' + sn] = (-.55 * c + .9 * j - .2 * r, 0, 0)
        add['betis_belakang_' + sn] = (.9 * c - .2 * j + .3 * r, 0, 0)
        add['kaki_belakang_' + sn] = (-.35 * c + .5 * j - .1 * r, 0, 0)
    o = gabung(diam(t * 3.0 / D), add); o['_angkat'] = h
    return o

def klip():
    return [('Diam', 3.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.4, jalan, True), ('Lari', .7, lari, True),
            ('Mengaum', 2.4, mengaum, False), ('Menerkam', 1.6, menerkam, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'singa.glb'), m, klip(), res=.004, segitiga=23000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Singa', 'versi': '2.0', 'kategori': 'hewan'}))
