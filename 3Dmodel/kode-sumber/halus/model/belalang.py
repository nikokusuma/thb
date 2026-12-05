"""Belalang v2.0 (halus): badan hijau (kepala, dada, perut beruas dicat) satu permukaan mulus, mata hitam
besar (cat), sungut panjang, sayap tipis hijau muda, 4 kaki depan/tengah ramping dan sepasang kaki
belakang dengan paha besar bergaris. Tulang lama tetap semua nama (akar, badan, kepala, antena_*,
sayap_*, kaki_depan_*, kaki_tengah_*, paha_belakang_*, betis_belakang_*).
Klip: Diam, Jalan, Melompat.  python3 belalang.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'hijau': mat('#6fb530', .5), 'hijau2': mat('#4b8919', .55), 'sayap': mat('#aac861', .5),
         'urat': mat('#7f9e3c', .55), 'mata': mat('#141410', .25), 'kilau': mat('#ffffff', .3),
         'perut': mat('#d6e189', .6), 'kaki': mat('#79c030', .5), 'mulut': mat('#5a5a22', .6)}
SISI = {'kanan': -1, 'kiri': 1}

def buat():
    m = Model('Belalang', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', (0, .06, 0))
    m.tulang('kepala', 'badan', (0, .07, .08))
    for sn, s in SISI.items():
        m.tulang('antena_' + sn, 'kepala', (s * .01, .095, .105))
        m.tulang('sayap_' + sn, 'badan', (s * .014, .084, .03))
        m.tulang('kaki_depan_' + sn, 'badan', (s * .016, .046, .055))
        m.tulang('kaki_tengah_' + sn, 'badan', (s * .019, .044, .012))
        m.tulang('paha_belakang_' + sn, 'badan', (s * .02, .052, -.028))
        m.tulang('betis_belakang_' + sn, 'paha_belakang_' + sn, (s * .04, .1, -.085))
    # badan: dada (pronotum seperti pelana), perut panjang meruncing, kepala tegak
    m.tambah(elips((0, .062, .03), (.022, .026, .046)), 'badan', 'hijau', k=.008, lentur=.02)
    m.tambah(kapsul((0, .062, -.01), (0, .066, -.17), .021, .008), 'badan', 'hijau2', k=.012, lentur=.03)
    m.tambah(elips((0, .074, .096), (.019, .026, .026)), 'kepala', 'hijau', k=.01, lentur=.015)
    m.tambah(elips((0, .057, .114), (.014, .016, .016)), 'kepala', 'hijau', k=.008, lentur=.012)
    for s in (-1, 1):
        m.tambah(elips((s * .016, .084, .102), (.009, .012, .01)), 'kepala', 'hijau', k=.004, lentur=.01)   # tonjolan mata
    # kaki depan & tengah (paha + betis menekuk, satu tulang per kaki)
    for sn, s in SISI.items():
        for nm, a, b, c in (('depan', (s * .016, .046, .055), (s * .036, .034, .07), (s * .042, .002, .08)),
                            ('tengah', (s * .019, .044, .012), (s * .044, .03, .012), (s * .054, .002, .0))):
            m.tambah(kapsul(a, b, .0045, .0035), 'kaki_%s_%s' % (nm, sn), 'kaki', k=.003, lentur=.008)
            m.tambah(kapsul(b, c, .0032, .0025), 'kaki_%s_%s' % (nm, sn), 'kaki', k=.0015, lentur=.006)
        # kaki belakang: paha besar naik ke lutut, betis ramping turun ke belakang
        h, kn, ft = np.array((s * .02, .052, -.028)), np.array((s * .04, .1, -.085)), np.array((s * .045, .003, -.15))
        m.tambah(kapsul(h, h + (kn - h) * .45, .006, .0115), 'paha_belakang_' + sn, 'hijau', k=.004, lentur=.01)
        m.tambah(kapsul(h + (kn - h) * .45, kn, .0115, .005), 'paha_belakang_' + sn, 'hijau', k=.004, lentur=.01)
        m.tambah(kapsul(kn, ft, .0042, .0028), 'betis_belakang_' + sn, 'kaki', k=.0025, lentur=.008)
        m.tambah(elips(ft + (0, .0005, .006), (.0035, .0025, .009)), 'betis_belakang_' + sn, 'kaki', k=.002, lentur=.006)
        # garis gelap miring di paha (cat)
        d = (kn - h) / np.linalg.norm(kn - h)
        for i in range(4):
            c = h + (kn - h) * (.35 + .13 * i)
            m.cat(kotak(c + (s * .009, 0, 0), (.03, .0024, .03), .0008, sumbu(d)), 'hijau2')
    m.kurang(kotak((0, -.05, 0), (.5, .1, .5), .001), k=.001)
    # perut terang di bawah, garis ruas perut
    tb = [elips((0, .062, .03), (.022, .026, .046)), kapsul((0, .062, -.01), (0, .066, -.17), .021, .008)]
    m.cat(daerah(lambda P: np.maximum.reduce([P[:, 1] - .052, P[:, 2] - .05, np.min([b.d(P) for b in tb], 0) - .0015])), 'perut')
    for i in range(7):
        z = -.02 - .02 * i
        m.cat(daerah(lambda P, z=z: np.maximum(np.abs(P[:, 2] - z) - .0012, -(P[:, 2] - .0)), (-.05, .02, z - .01), (.05, .1, z + .01)), 'urat')
    # mata besar hitam + kilau, mulut
    for s in (-1, 1):
        e = np.array([s * .022, .086, .104])
        m.cat(elips(e, (.0075, .011, .0095)), 'mata')
        m.cat(elips(e + (s * .002, .004, .004), (.003, .003, .003)), 'kilau')
    m.cat(elips((0, .046, .124), (.009, .005, .008)), 'mulut')
    # sungut & sayap: bagian kaku tipis pada tulangnya
    for sn, s in SISI.items():
        an = Bagian(BAHAN, res=.0005, segitiga=900); an.perhalus = 0
        a = np.array((s * .01, .093, .108)); b = np.array((s * .022, .128, .14)); c = np.array((s * .034, .148, .162))
        an.tambah(kapsul(a, b, .0016, .0012), None, 'hijau2', k=.001)
        an.tambah(kapsul(b, c, .0012, .0008), None, 'hijau2', k=.001)
        m.pasang(an, 'antena_' + sn)
        sy = Bagian(BAHAN, res=.0008, segitiga=1400); sy.perhalus = 1
        R = roty(-s * .05) @ rotx(-.06)
        sy.tambah(elips((s * .02, .088, -.062), (.015, .0028, .1), R), None, 'sayap', k=.001)
        for j in (-1, 1):
            sy.cat(kapsul((s * (.02 + j * .006), .088, .02), (s * (.02 + j * .004), .088, -.15), .0011), 'urat')
        m.pasang(sy, 'sayap_' + sn)
    m.perhalus = 1
    return m

def diam(t, D=2.5):
    return {'antena_kanan': (.15 * gel(t, D, 2), 0, .08 * gel(t, D, 1, .5)), 'antena_kiri': (.15 * gel(t, D, 2, 1), 0, -.08 * gel(t, D, 1, 1.5)),
            'badan': (.015 * gel(t, D), 0, 0, 0, .0008 * gel(t, D, 2), 0), 'kepala': (.04 * gel(t, D, 1, 2), .06 * gel(t, D, 1, .3), 0),
            'sayap_kanan': (0, 0, -.02 * gel(t, D, 2)), 'sayap_kiri': (0, 0, .02 * gel(t, D, 2))}

def jalan(t, D=1.0):
    """Jalan tripod: depan & belakang satu sisi bersama tengah sisi lain."""
    o = {}
    for sn, p in (('kanan', 0), ('kiri', .5)):
        q = .5 - p; s = SISI[sn]
        for nm, ph0 in (('depan', p), ('tengah', q)):
            ph = 2 * np.pi * (t / D + ph0)
            naik = lembut_pos(np.cos(ph + .3), .25) / 1.1
            o['kaki_%s_%s' % (nm, sn)] = (-.35 * np.sin(ph) - .25 * naik, 0, s * .12 * naik)
        ph = 2 * np.pi * (t / D + p)
        naik = lembut_pos(np.cos(ph + .3), .25) / 1.1
        o['paha_belakang_' + sn] = (.12 * np.sin(ph) + .15 * naik, 0, 0)
        o['betis_belakang_' + sn] = (-.18 * np.sin(ph) - .2 * naik, 0, 0)
    o.update({'antena_kanan': (.2 * gel(t, D, 2), 0, 0), 'antena_kiri': (.2 * gel(t, D, 2, 1), 0, 0),
              'badan': (.02 * gel(t, D, 2), .03 * gel(t, D), 0), 'kepala': (0, -.04 * gel(t, D), 0),
              'akar': (0, 0, 0, 0, .0015 * (1 + gel(t, D, 2, 1.5)), 0)})
    return gabung(o)

def melompat(t, D=1.6):
    """Jongkok -> kaki belakang menolak -> melayang dengan sayap mengepak -> mendarat (loop mulus)."""
    jong = kunci(t, [(0, 0), (.4, 1), (.52, 0), (1.2, 0), (1.36, .5), (1.5, 0), (D, 0)])
    tolak = kunci(t, [(0, 0), (.42, 0), (.56, 1), (.7, .7), (1.05, .2), (1.25, 0), (D, 0)])
    u = np.clip((t - .5) / .74, 0, 1); h = .2 * np.sin(np.pi * u) ** 1.3
    terbang = ss((t - .52) / .1) * ss((1.2 - t) / .12)
    kep = terbang * (.75 + .25 * np.sin(2 * np.pi * t / .25))
    o = {'akar': (0, 0, 0, 0, h - .012 * jong, 0), 'badan': (-.12 * tolak + .06 * jong, 0, 0)}
    for sn, s in SISI.items():
        o['paha_belakang_' + sn] = (.3 * jong - .55 * tolak, 0, 0)
        o['betis_belakang_' + sn] = (-.35 * jong + .75 * tolak, 0, 0)
        o['kaki_depan_' + sn] = (-.35 * terbang + .15 * jong, 0, 0)
        o['kaki_tengah_' + sn] = (.25 * terbang + .1 * jong, 0, 0)
        o['sayap_' + sn] = (-.15 * terbang, 0, s * 1.0 * kep)
        o['antena_' + sn] = (.3 * terbang, 0, 0)
    return gabung(o)

def klip():
    return [('Diam', 2.5, lambda t: gabung(diam(t)), True), ('Jalan', 1.0, jalan, True), ('Melompat', 1.6, melompat, True)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'belalang.glb'), m, klip(), res=.0011, segitiga=7000,
                    info={'nama': 'Belalang', 'versi': '2.0', 'kategori': 'hewan'}))
