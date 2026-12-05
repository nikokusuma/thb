"""Kadal v2.0 (halus): badan hijau zaitun memanjang dengan belang gelap di punggung (cat), perut kuning
pucat, kepala lancip dengan mata kuning berpupil tegak, rahang bawah terpisah (mulut bisa membuka),
lidah merah bercabang yang menjulur, kaki merentang ke samping, ekor panjang berantai.
Tulang lama tetap (akar, badan, kepala, rahang, ekor1-3, kaki_depan_*, kaki_belakang_*) + betis_*, telapak_*, lidah.
Klip: Diam, Jalan, Lari, Menyergap.  python3 kadal.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'kulit': mat('#7a8f3a', .6), 'pola': mat('#3d4a1c', .6), 'perut': mat('#e0d08a', .65),
         'mata': mat('#e8b020', .3), 'pupil': mat('#050505', .25), 'lidah': mat('#c83040', .45),
         'mulut': mat('#9a4a4a', .6), 'kuku': mat('#4a5226', .5)}
SISI = {'kanan': -1, 'kiri': 1}
EK = [(0, .062, -.1), (0, .052, -.22), (0, .04, -.34), (0, .028, -.5)]

def buat():
    m = Model('Kadal', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', (0, .07, 0))
    m.tulang('kepala', 'badan', (0, .075, .1))
    m.tulang('rahang', 'kepala', (0, .062, .13))
    m.tulang('lidah', 'rahang', (0, .062, .15))
    m.tulang('ekor1', 'badan', EK[0]); m.tulang('ekor2', 'ekor1', EK[1]); m.tulang('ekor3', 'ekor2', EK[2])
    for sn, s in SISI.items():
        for nm, z in (('depan', .07), ('belakang', -.07)):
            m.tulang('kaki_%s_%s' % (nm, sn), 'badan', (s * .045, .062, z))
            m.tulang('betis_%s_%s' % (nm, sn), 'kaki_%s_%s' % (nm, sn), (s * .092, .052, z))
            m.tulang('telapak_%s_%s' % (nm, sn), 'betis_%s_%s' % (nm, sn), (s * .1, .01, z + .01))
    # badan memanjang (pipih sedikit), bahu & pinggul
    m.tambah(elips((0, .068, -.005), (.048, .036, .125)), 'badan', 'kulit', k=.02, lentur=.04)
    m.tambah(elips((0, .068, .075), (.036, .032, .05)), 'badan', 'kulit', k=.025, lentur=.03)
    # kepala: tengkorak + moncong (rahang atas) dan rahang bawah terpisah oleh celah mulut
    m.tambah(elips((0, .077, .128), (.034, .028, .045)), 'kepala', 'kulit', k=.02, lentur=.025)
    m.tambah(kapsul((0, .072, .15), (0, .066, .212), .024, .008), 'kepala', 'kulit', k=.014, lentur=.015)
    m.tambah(kapsul((0, .056, .135), (0, .058, .205), .022, .007), 'rahang', 'perut', k=.012, lentur=.012)
    for s in (-1, 1):
        m.tambah(elips((s * .024, .088, .128), (.012, .011, .014)), 'kepala', 'kulit', k=.008, lentur=.01)   # tonjolan mata
    m.kurang(kapsul((0, .0615, .158), (0, .062, .24), .0018), k=.0015)
    m.kurang(kotak((0, .0615, .2), (.08, .0034, .085), .0012), k=.0015)
    # kaki merentang
    for sn, s in SISI.items():
        for nm, z in (('depan', .07), ('belakang', -.07)):
            r0 = .016 if nm == 'depan' else .018
            m.tambah(kapsul((s * .04, .062, z), (s * .092, .052, z), r0, .011), 'kaki_%s_%s' % (nm, sn), 'kulit', k=.012, lentur=.015)
            m.tambah(kapsul((s * .092, .052, z), (s * .1, .012, z + .01), .011, .0085), 'betis_%s_%s' % (nm, sn), 'kulit', k=.006, lentur=.012)
            f = np.array([s * .102, .005, z + .026])
            m.tambah(elips(f, (.014, .005, .022)), 'telapak_%s_%s' % (nm, sn), 'kulit', k=.006, lentur=.008)
            for j in (-1, 0, 1):   # jari-jari pendek
                a = f + (s * .004 * j, 0, .01); b = a + (s * .012 * j, 0, .016)
                m.tambah(kapsul(a, b, .0035, .0025), 'telapak_%s_%s' % (nm, sn), 'kulit', k=.003, lentur=.008)
    # ekor berantai
    jr = [.03, .022, .013, .002]
    for i in range(3):
        m.tambah(kapsul(EK[i], EK[i + 1], jr[i], jr[i + 1]), ['ekor1', 'ekor2', 'ekor3'][i], 'kulit', k=.004, lentur=.05)
    m.kurang(kotak((0, -.05, 0), (1, .1, 1.5), .001), k=.002)
    # perut terang (sisi bawah badan & ekor, bukan kaki)
    kaki = []
    for s in (-1, 1):
        for z in (.07, -.07):
            kaki += [kapsul((s * .04, .062, z), (s * .092, .052, z), .019), kapsul((s * .092, .052, z), (s * .102, .0, z + .03), .016)]
    zs = [.1, -.1, -.22, -.34, -.5]; yc = [.068, .062, .052, .04, .028]; rc = [.036, .03, .022, .013, .002]
    def tengah(P):
        z = P[:, 2]; return np.interp(-z, [-q for q in zs], yc), np.interp(-z, [-q for q in zs], rc)
    def perut(P):
        y0, r = tengah(P)
        thr = np.where(P[:, 2] > .1, .052 + .024 * np.clip((P[:, 2] - .1) / .08, 0, 1), y0 - .45 * r)
        return np.maximum.reduce([P[:, 1] - thr, .012 - P[:, 1], .006 - np.min([b.d(P) for b in kaki], 0), P[:, 2] - .125])
    m.cat(daerah(perut), 'perut')
    # belang gelap di punggung & ekor (batas lembut, bukan potongan kasar)
    def belang(P):
        y0, r = tengah(P)
        u = (P[:, 2] + .5 * np.abs(P[:, 0])) / .055
        v = np.abs(u - np.round(u)) * .055 - .011
        return np.maximum.reduce([v, (y0 + .1 * r) - P[:, 1], P[:, 2] - .09, -.44 - P[:, 2]])
    m.cat(daerah(belang), 'pola')
    # mata kuning + pupil tegak, mulut gelap di dalam celah
    for s in (-1, 1):
        e = np.array([s * .0345, .089, .13])
        m.cat(elips(e, (.008, .009, .011)), 'mata')
        m.cat(elips(e + (s * .002, 0, .002), (.006, .0065, .0022)), 'pupil')
    m.cat(kapsul((0, .0615, .16), (0, .062, .25), .0032), 'mulut')
    # lidah bercabang: aksesori kaku pada tulang lidah (tersimpan di dalam mulut, menjulur saat beraksi)
    ld = Bagian(BAHAN, res=.0006, segitiga=1200); ld.perhalus = 0
    ld.tambah(kapsul((0, .061, .15), (0, .061, .2), .0028, .0022), None, 'lidah', k=.001)
    for s in (-1, 1):
        ld.tambah(kapsul((0, .061, .199), (s * .005, .061, .212), .0018, .0012), None, 'lidah', k=.001)
    m.pasang(ld, 'lidah')
    m.perhalus = 1
    return m

KAKI = ['telapak_%s_%s' % (n, s) for n in ('depan', 'belakang') for s in ('kanan', 'kiri')]

def julur(t, t0, D=.5, jauh=.055):
    """lidah menjulur lalu masuk lagi (0 -> jauh -> 0, mulus)."""
    u = np.clip((t - t0) / D, 0, 1)
    return jauh * np.sin(np.pi * ss(u)) ** 2

def diam(t, D=2.4):
    jl = julur(t, .9)
    return {'badan': (.012 * gel(t, D), .02 * gel(t, D, 1, 1), 0, 0, .001 * gel(t, D, 2), 0),
            'kepala': (-.03 * gel(t, D, 1, .5), .06 * gel(t, D, 1, 2), 0),
            'rahang': (.08 * jl / .055, 0, 0), 'lidah': (0, 0, 0, 0, 0, jl),
            'ekor1': (0, .08 * gel(t, D), 0), 'ekor2': (0, .12 * gel(t, D, 1, .8), 0), 'ekor3': (0, .16 * gel(t, D, 1, 1.6), 0)}

def melangkah(t, D, A, L, liuk):
    o = {}
    fase = {('depan', 'kanan'): 0, ('belakang', 'kiri'): 0, ('depan', 'kiri'): .5, ('belakang', 'kanan'): .5}
    for (nm, sn), ph0 in fase.items():
        s = SISI[sn]; ph = 2 * np.pi * (t / D + ph0)
        naik = lembut_pos(np.cos(ph + .25), .25) / 1.1
        o['kaki_%s_%s' % (nm, sn)] = (0, -s * A * np.sin(ph), s * L * naik)
        o['betis_%s_%s' % (nm, sn)] = (0, 0, -s * .5 * L * naik)
        o['telapak_%s_%s' % (nm, sn)] = (0, s * .5 * A * np.sin(ph), 0)
    ph = 2 * np.pi * t / D
    o.update({'badan': (0, liuk * np.sin(ph), 0), 'kepala': (0, -liuk * 1.1 * np.sin(ph), 0),
              'ekor1': (0, -liuk * 1.2 * np.sin(ph - .6), 0), 'ekor2': (0, liuk * 1.4 * np.sin(ph - 1.4), 0),
              'ekor3': (0, liuk * 1.6 * np.sin(ph - 2.2), 0)})
    return o

def jalan(t, D=1.0): return gabung(melangkah(t, D, .5, .35, .14))
def lari(t, D=.5):
    o = melangkah(t, D, .7, .45, .2); o['badan'] = (0, o['badan'][1], 0, 0, .003 * gel(t, D, 2), 0)
    return gabung(o)

def menyergap(t, D=1.6):
    """Mundur sedikit (ancang-ancang), menerjang ke depan dengan mulut terbuka, lalu kembali ke pose Diam."""
    e = amplop(t, D, .1, .1)
    siap = kunci(t, [(0, 0), (.45, 1), (.62, 0), (D, 0)])
    serang = kunci(t, [(0, 0), (.45, 0), (.68, 1), (.9, 1), (1.35, 0), (D, 0)])
    add = {'akar': (0, 0, 0, 0, 0, -.025 * siap + .1 * serang),
           'badan': (.06 * siap - .08 * serang, 0, 0), 'kepala': (.05 * siap - .14 * serang, 0, 0),
           'rahang': (.6 * serang, 0, 0), 'lidah': (-.5 * serang, 0, 0, 0, .004 * serang, .045 * serang),
           'ekor1': (-.06 * siap + .05 * serang, 0, 0), 'ekor2': (.05 * serang, 0, 0)}
    for sn, s in SISI.items():
        add['kaki_depan_' + sn] = (0, -s * (-.3 * siap + .5 * serang), 0)
        add['kaki_belakang_' + sn] = (0, -s * (.25 * siap - .35 * serang), 0)
    return gabung(diam(t * 2.4 / D * 0), skala(add, e))

def klip():
    return [('Diam', 2.4, lambda t: gabung(diam(t)), True), ('Jalan', 1.0, jalan, True),
            ('Lari', .5, lari, True), ('Menyergap', 1.6, menyergap, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kadal.glb'), m, klip(), res=.0016, segitiga=6000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Kadal', 'versi': '2.0', 'kategori': 'hewan'}))
