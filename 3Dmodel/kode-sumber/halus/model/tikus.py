"""Tikus v2.0 (halus): badan bulat cokelat keabu-abuan, perut terang, telinga besar merah muda,
moncong lancip dengan hidung merah muda, kumis tipis, ekor panjang merah muda berantai.
Tulang lama tetap (akar, badan, kepala, ekor1, ekor2, kaki_depan_*, kaki_belakang_*) + ekor3, telapak_*.
Klip: Diam, Jalan, Lari, Makan.  python3 tikus.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'bulu': mat('#8a7968', .8), 'perut': mat('#c9b8a6', .85), 'pink': mat('#e8a0a8', .6),
         'mata': mat('#101010', .25), 'ekor': mat('#d9a3a0', .7), 'kilau': mat('#ffffff', .3),
         'kumis': mat('#e9e2d6', .5)}
SISI = {'kanan': -1, 'kiri': 1}

def buat():
    m = Model('Tikus', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', (0, .075, 0))
    m.tulang('kepala', 'badan', (0, .08, .09))
    ek = [(0, .062, -.13), (0, .05, -.22), (0, .046, -.31), (0, .058, -.42)]
    m.tulang('ekor1', 'badan', ek[0]); m.tulang('ekor2', 'ekor1', ek[1]); m.tulang('ekor3', 'ekor2', ek[2])
    for sn, s in SISI.items():
        m.tulang('kaki_depan_' + sn, 'badan', (s * .04, .06, .07))
        m.tulang('telapak_depan_' + sn, 'kaki_depan_' + sn, (s * .041, .012, .086))
        m.tulang('kaki_belakang_' + sn, 'badan', (s * .045, .06, -.08))
        m.tulang('telapak_belakang_' + sn, 'kaki_belakang_' + sn, (s * .047, .012, -.058))
    # badan: elips dilebur (punggung melengkung, pinggul lebih besar)
    m.tambah(elips((0, .077, -.03), (.058, .058, .11)), 'badan', 'bulu', k=.02, lentur=.04)
    m.tambah(elips((0, .074, .045), (.046, .047, .06)), 'badan', 'bulu', k=.03, lentur=.04)
    for s in (-1, 1):
        m.tambah(elips((s * .036, .058, -.075), (.03, .042, .05)), 'badan', 'bulu', k=.02, lentur=.03)
    # kepala + moncong
    m.tambah(elips((0, .088, .112), (.043, .04, .058)), 'kepala', 'bulu', k=.022, lentur=.03)
    m.tambah(kapsul((0, .085, .14), (0, .076, .2), .028, .011), 'kepala', 'bulu', k=.016, lentur=.02)
    m.tambah(elips((0, .077, .208), (.011, .01, .01)), 'kepala', 'pink', k=.006, lentur=.01)
    # telinga (pipih, sedikit menghadap ke depan-samping)
    for s in (-1, 1):
        R = roty(-s * .35)
        m.tambah(elips((s * .036, .128, .094), (.026, .03, .0065), R), 'kepala', 'bulu', k=.008, lentur=.02)
        m.cat(elips((s * .036 + s * .0015, .128, .094) + R @ np.array([0, 0, .0062]), (.019, .023, .004), R), 'pink')
        e = np.array([s * .0365, .1, .143])
        m.cat(elips(e, (.012, .011, .011)), 'mata')
        m.cat(elips(e + (s * .002, .004, .004), (.006, .004, .004)), 'kilau')
    # kaki
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .04, .062, .068), (s * .041, .013, .084), .015, .009), 'kaki_depan_' + sn, 'bulu', k=.012, lentur=.015)
        m.tambah(elips((s * .041, .0065, .095), (.011, .0065, .017)), 'telapak_depan_' + sn, 'pink', k=.006, lentur=.008)
        m.tambah(kapsul((s * .046, .045, -.078), (s * .047, .013, -.06), .016, .009), 'kaki_belakang_' + sn, 'bulu', k=.012, lentur=.015)
        m.tambah(elips((s * .047, .0065, -.04), (.011, .0065, .026)), 'telapak_belakang_' + sn, 'pink', k=.006, lentur=.008)
    # ekor berantai, makin kecil
    jr = [.011, .0085, .006, .0025]
    for i in range(3):
        m.tambah(kapsul(ek[i], ek[i + 1], jr[i], jr[i + 1]), ['ekor1', 'ekor2', 'ekor3'][i], 'ekor', k=.002, lentur=.03)
    m.kurang(kotak((0, -.05, 0), (1, .1, 1), .001), k=.002)
    # perut terang (cat bawah badan)
    kaki = [kapsul((s * .041, .062, .068), (s * .041, .0, .09), .015) for s in (-1, 1)] + \
           [kapsul((s * .047, .045, -.078), (s * .047, .0, -.05), .016) for s in (-1, 1)]
    m.cat(daerah(lambda P: np.maximum.reduce([P[:, 1] - .05 - .1 * np.maximum(P[:, 2] - .03, 0), np.abs(P[:, 2] + .01) - .125, .016 - P[:, 1],
                                              .006 - np.min([b.d(P) for b in kaki], 0)])), 'perut')
    # kumis: aksesori kaku tipis di kepala
    km = Bagian(BAHAN, res=.0005, segitiga=1600); km.perhalus = 0
    for s in (-1, 1):
        for j in (-1, 0, 1):
            a = np.array([s * .012, .08 + j * .005, .19]); b = np.array([s * .072, .084 + j * .016, .18 - abs(j) * .01])
            km.tambah(kapsul(a, b, .0011, .0006), None, 'kumis', k=.0005)
    m.pasang(km, 'kepala')
    return m

KAKI = ['telapak_depan_kanan', 'telapak_depan_kiri', 'telapak_belakang_kanan', 'telapak_belakang_kiri']

def diam(t, D=2.0):
    return {'badan': (.015 * gel(t, D), 0, 0, 0, .0012 * gel(t, D, 2), 0),
            'kepala': (.06 * gel(t, D, 2, .4), .14 * gel(t, D), .03 * gel(t, D, 1, 1)),
            'ekor1': (.04 * gel(t, D, 1, .5), .14 * gel(t, D), 0), 'ekor2': (0, .2 * gel(t, D, 1, .9), 0),
            'ekor3': (-.05 * gel(t, D, 1, .2), .26 * gel(t, D, 1, 1.4), 0)}

def langkah(t, D, A, fase, angkat=.008):
    """Tiap kaki: ayun depan-belakang (sinus), naik lembut saat mengayun maju, telapak menekuk."""
    o = {}
    for nm, ph0 in fase.items():
        ph = 2 * np.pi * (t / D + ph0)
        sw = lembut_pos(np.cos(ph + .3), .25) / 1.1
        depan = nm.startswith('depan')
        o['kaki_' + nm] = (-A * np.sin(ph), 0, 0, 0, angkat * sw, 0)
        o['telapak_' + nm] = ((.7 if depan else -.5) * sw + .35 * A * np.sin(ph), 0, 0)
    return o

def jalan(t, D=1.0):
    fase = {'depan_kanan': 0, 'belakang_kiri': .02, 'depan_kiri': .5, 'belakang_kanan': .52}   # derap diagonal
    o = langkah(t, D, .42, fase)
    o.update({'badan': (.02 * gel(t, D, 2), .05 * gel(t, D), 0), 'kepala': (-.04 * gel(t, D, 2, .5), -.06 * gel(t, D), 0),
              'ekor1': (.05, .22 * gel(t, D, 1, .5), 0), 'ekor2': (0, .25 * gel(t, D, 1, .1), 0), 'ekor3': (0, .3 * gel(t, D, 1, -.3), 0)})
    return gabung(o)

def lari(t, D=.5):
    fase = {'depan_kanan': 0, 'depan_kiri': .08, 'belakang_kanan': .5, 'belakang_kiri': .58}    # melompat-lompat (bound)
    o = langkah(t, D, .62, fase, .012)
    o.update({'badan': (.12 * gel(t, D, 1, 1.4), 0, 0), 'kepala': (-.1 * gel(t, D, 1, 1.4), 0, 0),
              'ekor1': (.12 + .1 * gel(t, D, 1, .5), .1 * gel(t, D, 1), 0), 'ekor2': (-.05, .14 * gel(t, D, 1, -.4), 0),
              'ekor3': (-.05, .18 * gel(t, D, 1, -1), 0)})
    return gabung(o)

def makan(t, D=2.4):
    """Menunduk, menggerogoti makanan 4 kali (kepala naik-turun kecil), lalu kembali ke pose Diam."""
    e = amplop(t, D, .45, .45)
    gigit = .07 * (0.5 - 0.5 * np.cos(2 * np.pi * 4 * np.clip((t - .45) / (D - .9), 0, 1)))
    add = {'badan': (.18 * e, 0, 0, 0, -.006 * e, 0), 'kepala': ((.35 + gigit) * e, 0, 0),
           'kaki_depan_kanan': (-.35 * e, 0, 0), 'kaki_depan_kiri': (-.35 * e, 0, 0),
           'telapak_depan_kanan': (.3 * e, 0, 0), 'telapak_depan_kiri': (.3 * e, 0, 0),
           'kaki_belakang_kanan': (-.15 * e, 0, 0), 'kaki_belakang_kiri': (-.15 * e, 0, 0)}
    return gabung(diam(t * 2.0 / D), add)

def klip():
    return [('Diam', 2.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.0, jalan, True),
            ('Lari', .5, lari, True), ('Makan', 2.4, makan, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'tikus.glb'), m, klip(), res=.0016, segitiga=9000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Tikus', 'versi': '2.0', 'kategori': 'hewan'}))
