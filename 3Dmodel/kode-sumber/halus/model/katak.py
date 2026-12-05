"""Katak v2.0 (halus): katak hijau duduk, kepala lebar pipih, mata menonjol kuning berpupil hitam,
tenggorokan & perut kuning pucat, rahang bawah terpisah (mulut membuka), lidah merah muda menjulur,
lengan depan tegak, kaki belakang terlipat dengan telapak berselaput.
Tulang lama tetap (akar, badan, kepala, rahang, lengan_*, paha_*, betis_*) + tangan_*, kaki_*, lidah.
Klip: Diam, Melompat, Makan.  python3 katak.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'kulit': mat('#5da838', .55), 'gelap': mat('#3f7f25', .6), 'perut': mat('#ece6a6', .7),
         'mata': mat('#f2d438', .3), 'hitam': mat('#0a0a0a', .25), 'mulut': mat('#e17989', .55),
         'kilau': mat('#ffffff', .3)}
SISI = {'kanan': -1, 'kiri': 1}

def buat():
    m = Model('Katak', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', (0, .036, -.01))
    m.tulang('kepala', 'badan', (0, .046, .03))
    m.tulang('rahang', 'kepala', (0, .038, .025))
    m.tulang('lidah', 'kepala', (0, .039, .03))
    for sn, s in SISI.items():
        m.tulang('lengan_' + sn, 'badan', (s * .024, .024, .03))
        m.tulang('tangan_' + sn, 'lengan_' + sn, (s * .03, .005, .046))
        m.tulang('paha_' + sn, 'badan', (s * .026, .022, -.038))
        m.tulang('betis_' + sn, 'paha_' + sn, (s * .053, .014, -.004))
        m.tulang('kaki_' + sn, 'betis_' + sn, (s * .043, .006, -.05))
    # badan agak menanjak ke depan (posisi duduk)
    m.tambah(elips((0, .036, -.014), (.038, .026, .044), rotx(-.35)), 'badan', 'kulit', k=.012, lentur=.025)
    # kepala lebar pipih + rahang bawah, dipisah celah mulut
    kp = elips((0, .049, .043), (.04, .021, .034))
    m.tambah(Bentuk(lambda P: smax(kp.d(P), .0405 - P[:, 1], .003), kp.lo, kp.hi), 'kepala', 'kulit', k=.016, lentur=.02)
    m.tambah(Bentuk(lambda P: smax(kp.d(P) + .0015, P[:, 1] - .0405, .003), kp.lo, kp.hi), 'rahang', 'perut', k=.006, lentur=.006)
    for s in (-1, 1):
        m.tambah(elips((s * .023, .064, .038), (.0125, .012, .0125)), 'kepala', 'kulit', k=.007, lentur=.01)   # tonjolan mata
    m.kurang(elips((0, .0405, .068), (.047, .0022, .042)), k=.001)
    # lengan depan
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .025, .028, .028), (s * .03, .006, .045), .0072, .0048), 'lengan_' + sn, 'kulit', k=.005, lentur=.008)
        h = np.array([s * .032, .0028, .053])
        m.tambah(elips(h, (.008, .0028, .007)), 'tangan_' + sn, 'kulit', k=.003, lentur=.006)
        for j in (-1, 0, 1):
            a = h + (s * .002 * j, 0, .003); b = a + (s * .007 * j, 0, .007 - abs(j) * .002)
            m.tambah(kapsul(a, b, .0022, .0026), 'tangan_' + sn, 'kulit', k=.0015, lentur=.005)
        # kaki belakang terlipat: paha tebal, betis kembali ke belakang, telapak berselaput
        m.tambah(kapsul((s * .024, .024, -.04), (s * .053, .016, -.004), .0125, .0085), 'paha_' + sn, 'kulit', k=.008, lentur=.01)
        m.tambah(kapsul((s * .056, .009, -.004), (s * .046, .0065, -.05), .0068, .0052), 'betis_' + sn, 'kulit', k=.002, lentur=.008)
        f = np.array([s * .056, .0026, -.042])
        Rf = roty(s * .6)
        m.tambah(elips(f, (.009, .0026, .015), Rf), 'kaki_' + sn, 'kulit', k=.003, lentur=.006)
        for j in (-1, 0, 1):
            d = Rf @ np.array([s * .006 * j, 0, 1.0]); d /= np.linalg.norm(d)
            a = f + Rf @ np.array([0, 0, .008]); b = a + d * .012
            m.tambah(kapsul(a, b, .0024, .0028), 'kaki_' + sn, 'kulit', k=.003, lentur=.006)
    m.kurang(kotak((0, -.05, 0), (.5, .1, .5), .001), k=.0012)
    # perut & tenggorokan terang
    tubuh = [elips((0, .036, -.014), (.038, .026, .044), rotx(-.35))]
    m.cat(daerah(lambda P: np.maximum.reduce([P[:, 1] - (.026 + .1 * np.clip(P[:, 2] + .02, 0, .05)),
                                              tubuh[0].d(P) - .006, -(P[:, 1] - .012)])), 'perut')
    # bintik gelap di punggung (cat)
    rng = np.random.default_rng(3)
    for c, r in [((-.012, .06, -.012), .007), ((.014, .058, -.022), .006), ((0, .052, -.045), .006),
                 ((-.024, .045, -.04), .005), ((.026, .047, -.004), .005), ((-.004, .064, .008), .004)]:
        m.cat(elips(c, (r, r * 1.5, r * 1.2)), 'gelap')
    for s in (-1, 1):
        m.cat(elips((s * .045, .022, -.02), (.008, .006, .01)), 'gelap')
        m.cat(kapsul((s * .04, .02, -.025), (s * .052, .02, -.008), .003), 'gelap')
    # mata kuning + pupil hitam + kilau, lubang hidung
    for s in (-1, 1):
        e = np.array([s * .023, .064, .038])
        m.cat(elips(e + (s * .006, .004, .004), (.011, .009, .011)), 'mata')
        m.cat(elips(e + (s * .009, .006, .006), (.006, .005, .0065)), 'hitam')
        m.cat(elips(e + (s * .01, .0095, .0085), (.0022, .0022, .0022)), 'kilau')
        m.cat(elips((s * .007, .058, .074), (.0016, .0012, .0016)), 'hitam')
    m.cat(elips((0, .0383, .064), (.036, .0012, .03)), 'mulut')
    # lidah: aksesori kaku pada tulang lidah, tersimpan di dalam mulut
    ld = Bagian(BAHAN, res=.0005, segitiga=900); ld.perhalus = 0
    ld.tambah(kapsul((0, .0395, -.004), (0, .0395, .058), .0018, .0022), None, 'mulut', k=.001)
    ld.tambah(elips((0, .0395, .06), (.0038, .0019, .0038)), None, 'mulut', k=.002)
    m.pasang(ld, 'lidah')
    m.perhalus = 1
    return m

TUMPU = ['tangan_kanan', 'tangan_kiri', 'kaki_kanan', 'kaki_kiri']

def diam(t, D=2.0):
    napas = gel(t, D, 2)
    return {'badan': (.02 * gel(t, D), 0, 0, 0, .0006 * napas, 0), 'kepala': (-.02 * gel(t, D, 1, .6), .04 * gel(t, D, 1, 1.2), 0),
            'rahang': (.04 * (napas * .5 + .5) * 0 + .015 * napas, 0, 0)}

def melompat(t, D=1.2):
    """Jongkok -> tolakan kaki belakang -> melayang -> mendarat -> kembali duduk (loop mulus)."""
    jong = kunci(t, [(0, 0), (.22, 1), (.36, 0), (.9, 0), (1.0, .6), (1.12, 0), (D, 0)])
    tolak = kunci(t, [(0, 0), (.22, 0), (.36, 1), (.5, .8), (.8, .2), (.95, 0), (D, 0)])
    ang = .065 * np.sin(np.pi * np.clip((t - .33) / .58, 0, 1)) ** 1.5
    o = {'badan': (-.25 * tolak + .05 * jong, 0, 0, 0, -.004 * jong, 0), 'kepala': (.12 * tolak, 0, 0)}
    for sn, s in SISI.items():
        o['paha_' + sn] = (.85 * tolak - .1 * jong, 0, s * .25 * tolak)
        o['betis_' + sn] = (-1.5 * tolak, 0, 0)
        o['kaki_' + sn] = (.9 * tolak, 0, 0)
        o['lengan_' + sn] = (-.5 * tolak + .15 * jong, 0, 0)
        o['tangan_' + sn] = (.45 * tolak, 0, 0)
    o = gabung(o); o['_angkat'] = float(ang)
    return o

def makan(t, D=1.6):
    """Mulut membuka, lidah menjulur menangkap serangga, kembali, menelan."""
    e = amplop(t, D, .25, .3)
    buka = kunci(t, [(0, 0), (.3, 1), (.75, 1), (.95, 0), (D, 0)])
    jl = kunci(t, [(0, 0), (.35, 0), (.5, 1), (.62, 1), (.82, 0), (D, 0)])
    telan = kunci(t, [(0, 0), (1.0, 0), (1.18, 1), (1.4, 0), (D, 0)])
    add = {'kepala': (-.12 * e - .05 * buka, 0, 0), 'rahang': (.5 * buka, 0, 0),
           'lidah': (.12 * jl, 0, 0, 0, -.004 * jl, .065 * jl), 'badan': (-.04 * e, 0, 0, 0, -.002 * telan, 0)}
    return gabung(diam(0), add)

def klip():
    return [('Diam', 2.0, lambda t: gabung(diam(t)), True), ('Melompat', 1.2, melompat, True), ('Makan', 1.6, makan, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'katak.glb'), m, klip(), res=.0009, segitiga=7000,
                    ground=(TUMPU, m.bind['tangan_kanan'][1, 3]), info={'nama': 'Katak', 'versi': '2.0', 'kategori': 'hewan'}))
