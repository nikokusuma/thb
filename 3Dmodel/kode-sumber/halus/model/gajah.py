"""Gajah v2.0 (halus): badan besar abu-abu, kepala berkubah, telinga lebar pipih (bagian dalam merah muda),
belalai panjang berantai yang lentur, gading melengkung, kaki tiang dengan kuku krem, ekor berjumbai.
Tulang lama tetap (akar, pinggul, badan, leher, kepala, belalai_1-3, telinga_*, ekor, paha_*, betis_*)
+ belalai_4, ekor2, kaki_*. Klip: Diam, Jalan, Menyemprot.
Alamat file lama .gltf: tulis GLB lalu halus.glb_ke_gltf(). python3 gajah.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'kulit': mat('#8b898e', .85), 'telinga_dalam': mat('#b9959b', .8), 'gading': mat('#f2ead6', .45),
         'mata': mat('#1a1414', .3), 'kuku': mat('#d9d0bd', .6), 'kilau': mat('#ffffff', .3),
         'gelap': mat('#5e5b61', .85), 'mulut': mat('#8a5a60', .7)}

KAKI_TITIK = {}
for _sn, _s in SISI.items():
    KAKI_TITIK['depan_' + _sn] = [(_s * .42, 1.35, .72), (_s * .42, .72, .74), (_s * .42, .26, .72), (_s * .42, 0, .74)]
    KAKI_TITIK['belakang_' + _sn] = [(_s * .42, 1.35, -.78), (_s * .42, .72, -.84), (_s * .42, .26, -.82), (_s * .42, 0, -.8)]
BELALAI = [(0, 1.85, 1.72), (0, 1.3, 1.9), (0, .85, 1.95), (0, .5, 1.97), (0, .3, 2.0)]

def buat():
    m = Model('Gajah', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, 1.55, -.7))
    m.tulang('badan', 'pinggul', (0, 1.6, .45))
    m.tulang('leher', 'badan', (0, 1.95, 1.05))
    m.tulang('kepala', 'leher', (0, 2.05, 1.35))
    for i in range(4):
        m.tulang('belalai_%d' % (i + 1), 'kepala' if i == 0 else 'belalai_%d' % i, BELALAI[i])
    m.tulang('telinga_kanan', 'kepala', (-.36, 2.2, 1.22)); m.tulang('telinga_kiri', 'kepala', (.36, 2.2, 1.22))
    m.tulang('ekor', 'pinggul', (0, 1.75, -1.25)); m.tulang('ekor2', 'ekor', (0, 1.3, -1.36))
    # badan: dada & perut besar, pinggul, punggung melengkung
    m.tambah(elips((0, 1.68, .3), (.74, .78, .82)), 'badan', 'kulit', k=.3, lentur=.45)
    m.tambah(elips((0, 1.62, -.62), (.7, .74, .72)), 'pinggul', 'kulit', k=.3, lentur=.45)
    m.tambah(kapsul((0, 1.8, .85), (0, 2.0, 1.3), .5, .42), 'leher', 'kulit', k=.2, lentur=.3)
    # kepala berkubah + pangkal belalai
    m.tambah(elips((0, 2.12, 1.45), (.44, .46, .42)), 'kepala', 'kulit', k=.12, lentur=.2)
    m.tambah(elips((0, 2.36, 1.48), (.32, .2, .28)), 'kepala', 'kulit', k=.12, lentur=.15)          # dahi kembar
    m.tambah(elips((0, 1.92, 1.68), (.26, .3, .22)), 'kepala', 'kulit', k=.12, lentur=.12)
    # belalai berantai, makin kecil, ujung sedikit melebar
    jr = [.2, .15, .115, .085, .075]
    for i in range(4):
        m.tambah(kapsul(BELALAI[i], BELALAI[i + 1], jr[i], jr[i + 1]), 'belalai_%d' % (i + 1), 'kulit', k=.06 if i else .12, lentur=.14)
    m.tambah(elips((0, .3, 2.0), (.085, .05, .085)), 'belalai_4', 'kulit', k=.04, lentur=.06)
    # gading: aksesori kaku pada kepala (tidak ikut melentur bersama belalai), pangkalnya masuk ke pipi
    gd = Bagian(BAHAN, res=.005, segitiga=2400)
    for s in (-1, 1):
        g = [np.array(p) for p in [(s * .19, 1.8, 1.6), (s * .23, 1.55, 1.84), (s * .2, 1.48, 2.06)]]
        gd.tambah(kapsul(g[0], g[1], .065, .052), None, 'gading', k=.03)
        gd.tambah(kapsul(g[1], g[2], .052, .018), None, 'gading', k=.03)
    m.pasang(gd, 'kepala')
    # telinga: daun lebar pipih di sisi kepala
    for sn, s in SISI.items():
        R = roty(s * .55) @ rotz(-s * .12)
        c = np.array([s * .62, 1.9, 1.12])
        m.tambah(elips(c, (.36, .5, .045), R), 'telinga_' + sn, 'kulit', k=.08, lentur=.12)
        m.cat(elips(c + R @ np.array([s * .02, -.01, .04]), (.29, .42, .03), R), 'telinga_dalam')
    # ekor + jumbai
    m.tambah(kapsul((0, 1.75, -1.25), (0, 1.3, -1.36), .05, .035), 'ekor', 'kulit', k=.08, lentur=.1)
    m.tambah(kapsul((0, 1.3, -1.36), (0, 1.0, -1.38), .035, .025), 'ekor2', 'kulit', k=.03, lentur=.08)
    m.tambah(elips((0, .95, -1.38), (.045, .1, .045)), 'ekor2', 'mata', k=.03, lentur=.05)
    # kaki tiang
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, KAKI_TITIK['depan_' + sn], [.27, .22, .2, .21], 'badan', 'kulit', 'kulit', (.23, .1, .23), k_lebur=.08)
        kaki_hewan(m, 'belakang', sn, KAKI_TITIK['belakang_' + sn], [.28, .22, .2, .21], 'pinggul', 'kulit', 'kulit', (.23, .1, .23), k_lebur=.08)
    m.kurang(kotak((0, -.3, 0), (6, .6, 6), .001), k=.01)
    # ---- cat
    for n, t in KAKI_TITIK.items():   # kuku krem di depan telapak
        p = np.array(t[3])
        for a in (-.55, 0, .55):
            q = p + np.array([np.sin(a) * .23, .055, .058 + np.cos(a) * .2])
            m.cat(elips(q, (.06, .05, .05)), 'kuku')
    m.cat(daerah(lambda P: P[:, 1] - .012), 'gelap')                        # telapak bawah
    m.cat(daerah(lambda P: np.maximum(P[:, 1] - .34, np.abs(P[:, 2] - 1.99) - .12) + np.where(np.abs(P[:, 0]) < .12, 0, 1)), 'gelap')  # ujung belalai
    m.cat(elips((0, 1.62, 1.74), (.11, .05, .08)), 'mulut')
    for s in (-1, 1):
        e = np.array([s * .335, 2.13, 1.68])
        m.cat(elips(e, (.04, .035, .04)), 'mata')
        m.cat(elips(e + (s * .005, .012, .02), (.012, .009, .009)), 'kilau')
        m.cat(elips(e + (0, .055, -.01), (.05, .012, .05)), 'gelap')       # kerut alis
    m.perhalus = 1
    return m

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']

def diam(t, D=4.0):
    return {'badan': (.008 * gel(t, D), 0, 0), 'kepala': (.03 * gel(t, D, 1, .5), .04 * gel(t, D, 1, 1.2), 0),
            'belalai_1': (.08 * gel(t, D, 1, .2), 0, .06 * gel(t, D, 1, 1)), 'belalai_2': (.1 * gel(t, D, 1, .7), 0, .1 * gel(t, D, 1, 1.5)),
            'belalai_3': (.12 * gel(t, D, 1, 1.2), 0, .14 * gel(t, D, 1, 2)), 'belalai_4': (.15 * gel(t, D, 1, 1.7), 0, .18 * gel(t, D, 1, 2.5)),
            'telinga_kanan': (0, -.18 * gel(t, D, 2), 0), 'telinga_kiri': (0, .18 * gel(t, D, 2, .4), 0),
            'ekor': (.05 * gel(t, D, 2), 0, .2 * gel(t, D)), 'ekor2': (0, 0, .25 * gel(t, D, 1, .8))}

def jalan(t, D=2.0):
    kk = ['depan_kanan', 'depan_kiri', 'belakang_kanan', 'belakang_kiri']
    o = pose_jalan4(t, D, kk, .24, 'langkah', angkat=.7)
    ext = {'badan': (.01 * gel(t, D, 2), .02 * gel(t, D), .015 * gel(t, D)), 'pinggul': (0, -.02 * gel(t, D), .015 * gel(t, D, 1, .5)),
           'kepala': (.03 * gel(t, D, 2, 1), .04 * gel(t, D), 0),
           'belalai_1': (.08 * gel(t, D, 1, .5), 0, .08 * gel(t, D, 1)), 'belalai_2': (.1 * gel(t, D, 1, 1), 0, .1 * gel(t, D, 1, .5)),
           'belalai_3': (.12 * gel(t, D, 1, 1.5), 0, .14 * gel(t, D, 1, 1)), 'belalai_4': (.14 * gel(t, D, 1, 2), 0, .18 * gel(t, D, 1, 1.5)),
           'telinga_kanan': (0, -.12 * gel(t, D, 2), 0), 'telinga_kiri': (0, .12 * gel(t, D, 2), 0),
           'ekor': (.05, 0, .25 * gel(t, D)), 'ekor2': (0, 0, .3 * gel(t, D, 1, -.7))}
    return gabung(o, ext)

def menyemprot(t, D=3.0):
    """Belalai diangkat melengkung ke depan, menyemprot (getaran kecil), lalu kembali ke pose Diam."""
    e = amplop(t, D, .8, .8)
    sem = ss((t - .9) / .2) * ss((D - .8 - t) / .2)
    get = .04 * np.sin(2 * np.pi * 6 * t) * sem
    add = {'kepala': (-.18 * e, 0, 0), 'leher': (-.05 * e, 0, 0),
           'belalai_1': (-.9 * e, 0, 0), 'belalai_2': (-.55 * e + get, 0, 0), 'belalai_3': (-.35 * e - get, 0, 0),
           'belalai_4': (-.5 * e + 1.5 * get, 0, 0),
           'telinga_kanan': (0, -.35 * e, 0), 'telinga_kiri': (0, .35 * e, 0), 'ekor': (-.3 * e, 0, 0)}
    return gabung(diam(t * 4.0 / D), add)

def klip():
    return [('Diam', 4.0, lambda t: gabung(diam(t)), True), ('Jalan', 2.0, jalan, True), ('Menyemprot', 3.0, menyemprot, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'gajah.glb'), m, klip(), res=.008, segitiga=30000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Gajah', 'versi': '2.0', 'kategori': 'hewan'}))
