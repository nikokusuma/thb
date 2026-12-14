"""Flamingo v2.0 (halus): flamingo merah muda berleher panjang melengkung seperti huruf S, paruh tebal membengkok ke bawah
(pangkal merah muda pucat, ujung hitam), mata kuning, kaki sangat panjang yang menekuk ke belakang di pergelangan,
kaki berselaput. Badan, leher, kepala, paruh, ekor dan kaki = satu permukaan mulus; mata dan ujung paruh dicat.
Sayap terlipat di punggung (aksesori bertulang): bilah depan merah muda, bulu terbang hitam.
Tulang: akar, badan, leher1-3, kepala, paruh_bawah, ekor, sayap_*, paha_*, betis_*, telapak_*.
Klip: Diam, Jalan (leher mengangguk), Mengepak (sayap membentang dan mengepak), Berdiri Satu Kaki (satu kaki ditekuk, leher melengkung ke punggung).
python3 flamingo.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'pink': mat('#f2808f', .8), 'pink_tua': mat('#e6677c', .8), 'pink_pucat': mat('#f7b6bd', .75), 'paruh': mat('#f0b9bd', .55),
         'hitam': mat('#2a2427', .6), 'kaki': mat('#e86d82', .65), 'mata': mat('#15110f', .25), 'kuning': mat('#f6d54a', .4),
         'kilau': mat('#ffffff', .3), 'sayap_hitam': mat('#2e2629', .7)}
SISI = {'kanan': -1, 'kiri': 1}
N = [np.array(p) for p in ((0, .9, .26), (0, 1.02, .4), (0, 1.16, .33), (0, 1.27, .4))]   # pangkal leher .. kepala
HC = np.array((0, 1.33, .46))
SH = {'kanan': np.array((-.11, .91, .13)), 'kiri': np.array((.11, .91, .13))}
HIP = {sn: np.array((s * .075, .62, .03)) for sn, s in SISI.items()}
JT = {sn: np.array((s * .075, .34, -.045)) for sn, s in SISI.items()}
FT = {sn: np.array((s * .075, .05, .0)) for sn, s in SISI.items()}

def buat():
    m = Model('Flamingo', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .78, 0))
    m.tulang('leher1', 'badan', tuple(N[0])); m.tulang('leher2', 'leher1', tuple(N[1])); m.tulang('leher3', 'leher2', tuple(N[2]))
    m.tulang('kepala', 'leher3', tuple(N[3])); m.tulang('paruh_bawah', 'kepala', tuple(HC + (0, -.03, .1)))
    m.tulang('ekor', 'badan', (0, .8, -.3))
    for sn in SISI:
        m.tulang('sayap_' + sn, 'badan', tuple(SH[sn]))
        m.tulang('paha_' + sn, 'badan', tuple(HIP[sn])); m.tulang('betis_' + sn, 'paha_' + sn, tuple(JT[sn])); m.tulang('telapak_' + sn, 'betis_' + sn, tuple(FT[sn]))
    # badan telur + dada + pantat
    m.tambah(elips((0, .78, -.03), (.17, .18, .34)), 'badan', 'pink', k=.08, lentur=.12)
    m.tambah(elips((0, .81, .2), (.145, .16, .2)), 'badan', 'pink', k=.08, lentur=.1)
    m.tambah(elips((0, .78, -.26), (.1, .1, .16)), 'badan', 'pink', k=.07, lentur=.1)
    # leher S (rantai kapsul)
    jr = [.052, .037, .03, .03, .034]
    pts = [np.array((0, .86, .22))] + N[:3] + [N[3]]
    for i, nm in enumerate(['leher1', 'leher2', 'leher3', 'kepala']):
        m.tambah(kapsul(pts[i], pts[i + 1], jr[i], jr[i + 1]), nm, 'pink', k=.035, lentur=.07)
    # kepala + paruh membengkok
    m.tambah(elips(HC, (.052, .05, .068)), 'kepala', 'pink', k=.03, lentur=.04)
    pb = HC + np.array((0, -.012, .045))
    m.tambah(kapsul(pb, pb + (0, -.004, .075), .034, .03), 'kepala', 'paruh', k=.015, lentur=.025, prioritas=.004)
    m.tambah(kapsul(pb + (0, -.004, .075), pb + (0, -.07, .125), .03, .015), 'kepala', 'paruh', k=.015, lentur=.025, prioritas=.004)
    m.tambah(kapsul(pb + (0, -.034, .004), pb + (0, -.04, .08), .022, .018), 'paruh_bawah', 'paruh', k=.012, lentur=.02, prioritas=.004)
    m.tambah(kapsul(pb + (0, -.04, .08), pb + (0, -.075, .122), .018, .011), 'paruh_bawah', 'paruh', k=.012, lentur=.02, prioritas=.004)
    # ekor pendek
    m.tambah(elips((0, .78, -.4), (.075, .04, .14), rotx(.12)), 'ekor', 'pink', k=.06, lentur=.08)
    # kaki panjang menekuk ke belakang di pergelangan + kaki berselaput
    for sn, s in SISI.items():
        m.tambah(kapsul(HIP[sn], JT[sn], .026, .014), 'paha_' + sn, 'kaki', k=.03, lentur=.05)
        m.tambah(kapsul(JT[sn], FT[sn], .014, .011), 'betis_' + sn, 'kaki', k=.015, lentur=.04)
        m.tambah(elips(JT[sn], .021), 'betis_' + sn, 'kaki', k=.01, lentur=.03)
        for dx in (-.045, 0, .045):
            tip = FT[sn] + np.array((dx * 1.0, -.036, .11 - .015 * abs(dx) / .045))
            m.tambah(kapsul(FT[sn] + (0, -.02, 0), tip, .011, .0085), 'telapak_' + sn, 'kaki', k=.01, lentur=.02)
        m.tambah(kapsul(FT[sn] + (0, -.02, 0), FT[sn] + (0, -.036, -.045), .009, .007), 'telapak_' + sn, 'kaki', k=.01, lentur=.02)
        m.tambah(elips(FT[sn] + (0, -.036, .06), (.05, .007, .05)), 'telapak_' + sn, 'pink_tua', k=.006, lentur=.02)
    m.kurang(kotak((0, -.05, 0), (3, .1, 3), .001), k=.004)
    # cat: dada terang, mata kuning, ujung paruh hitam, bagian bawah paruh
    m.cat(elips((0, .84, .36), (.07, .1, .1)), 'pink_pucat')
    for s in (-1, 1):
        e = HC + np.array((s * .047, .014, .03))
        m.cat(elips(e, (.017, .018, .03)), 'kuning'); m.cat(elips(e + (s * .004, 0, .004), (.0085, .009, .032)), 'mata')
        m.cat(elips(e + (s * .006, .007, .008), (.0035, .0035, .034)), 'kilau')
    tipc = pb + np.array((0, -.07, .125))
    m.cat(daerah(lambda P: np.linalg.norm(P - tipc, axis=1) - .036, tipc - .1, tipc + .1), 'hitam')
    m.perhalus = 3
    return m

def buat_sayap(sn):
    s = SISI[sn]
    sh = SH[sn]
    w = Bagian(BAHAN, res=.004, segitiga=2400); w.perhalus = 1
    Rw = rotz(-s * .38)
    c1 = sh + np.array((s * .045, -.035, -.17))
    w.tambah(elips(c1, (.06, .019, .17), Rw), None, 'pink', k=.012)
    c2 = sh + np.array((s * .05, -.045, -.38))
    w.tambah(elips(c2, (.056, .014, .15), Rw), None, 'sayap_hitam', k=.01, prioritas=.002)
    w.tambah(elips(sh + np.array((s * .01, -.02, -.02)), (.05, .03, .06)), None, 'pink', k=.015)
    w.cat(elips(c1 + (0, .006, 0), (.03, .02, .1), Rw), 'pink_tua')
    return w

def tubuh_final():
    m = buat()
    for sn in SISI: m.pasang(buat_sayap(sn), 'sayap_' + sn)
    return m

KAKI = ['telapak_kanan', 'telapak_kiri']
def M4(R):
    M = np.eye(4); M[:3, :3] = R; return M
def sayap(o, spread=0.0, flap=0.0, lipat=0.0):
    for sn, s in SISI.items():
        o['sayap_' + sn] = M4(rotz(s * flap) @ roty(-s * spread) @ rotx(lipat))
    return o

def diam(t, D=4.0):
    o = ({'badan': (.012 * gel(t, D), 0, 0),
                'leher1': (.05 * gel(t, D, 1, .4), .05 * gel(t, D, 1, 1.0), 0), 'leher2': (.06 * gel(t, D, 1, .8), .06 * gel(t, D, 1, 1.4), 0),
                'leher3': (.05 * gel(t, D, 1, 1.2), .06 * gel(t, D, 1, 1.8), 0), 'kepala': (.06 * gel(t, D, 2, .3), .12 * gel(t, D, 1, 2.2), .04 * gel(t, D)),
                'paruh_bawah': (.02 + .015 * gel(t, D, 3), 0, 0), 'ekor': (.03 * gel(t, D, 2), .04 * gel(t, D), 0)})
    return o
def diam_klip(t): return sayap(gabung(diam(t)), 0, 0)

def jalan(t, D=2.0):
    o = {}
    ph = 2 * np.pi * t / D
    for sn, ph0 in (('kanan', 0), ('kiri', np.pi)):
        p = ph + ph0
        up = lembut_pos(np.cos(p + .3), .25)
        o['paha_' + sn] = (-.34 * np.sin(p), 0, 0)
        o['betis_' + sn] = (.1 + .95 * up, 0, 0)
        o['telapak_' + sn] = (.34 * np.sin(p) - .1 - .55 * up, 0, 0)
    o.update({'badan': (.03 + .015 * np.sin(2 * ph), .05 * np.sin(ph), .06 * np.sin(ph)),
              'leher1': (-.14 * np.sin(2 * ph + .5), -.03 * np.sin(ph), 0), 'leher2': (.2 * np.sin(2 * ph + .1), 0, 0),
              'leher3': (-.2 * np.sin(2 * ph - .3), 0, 0), 'kepala': (.14 * np.sin(2 * ph - .6), 0, 0),
              'ekor': (.04 * np.sin(2 * ph + 1), .12 * np.sin(ph + .4), 0)})
    return sayap(gabung(o), 0, 0)

def mengepak(t, D=1.2):
    ph = 2 * np.pi * t / D
    e = amplop(t, D, .0001, .0001) if False else 1.0
    flap = .65 * np.sin(ph) + .12
    spread = 1.25 + .06 * np.sin(ph - .6)
    o = gabung({'badan': (-.1 + .05 * np.sin(ph - 1), 0, 0), 'leher1': (.45, 0, 0), 'leher2': (.3, 0, 0), 'leher3': (.2, 0, 0), 'kepala': (.05 + .04 * np.sin(ph), 0, 0),
                'ekor': (.2 + .1 * np.sin(ph - .7), 0, 0),
                'paha_kanan': (1.15, 0, .0), 'paha_kiri': (1.15, 0, 0), 'betis_kanan': (-.35 + .08 * np.sin(ph - 1), 0, 0), 'betis_kiri': (-.35 + .08 * np.sin(ph - 1), 0, 0), 'telapak_kanan': (-.5, 0, 0), 'telapak_kiri': (-.5, 0, 0)})
    o = sayap(o, spread, flap)
    o['_bebas'] = True; o['_angkat'] = .25 + .09 * np.sin(ph - .9)
    return o

def satu_kaki(t, D=7.0):
    e = amplop(t, D, 1.4, 1.4)
    kunyah = ss((t - 2.4) / .8) * ss((D - 2.4 - t) / .8)
    sw = kunci(t, [(0, 0), (2.8, 0), (3.2, 1), (3.6, -.5), (4.0, 1), (4.4, -.4), (4.8, 0), (D, 0)])
    add = {'paha_kiri': (-.5 * e, 0, 0), 'betis_kiri': (2.5 * e, 0, 0), 'telapak_kiri': (-1.0 * e, 0, 0),
           'badan': (.04 * e, 0, -.05 * e), 'leher1': (-.4 * kunyah, 0, -.1 * kunyah), 'leher2': (-.95 * kunyah, 0, -.2 * kunyah),
           'leher3': (-1.05 * kunyah, 0, -.15 * kunyah), 'kepala': (-.95 * kunyah + .06 * sw * kunyah, 0, -.1 * kunyah), 'paruh_bawah': (.1 * kunyah * (.5 + .5 * sw), 0, 0)}
    return sayap(gabung(diam(t * 4.0 / D), add), 0, 0)

def klip():
    return [('Diam', 4.0, diam_klip, True), ('Jalan', 2.0, jalan, True), ('Mengepak', 1.2, mengepak, True),
            ('Berdiri Satu Kaki', 7.0, satu_kaki, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = tubuh_final()
    print(tulis_glb(os.path.join(out, 'flamingo.glb'), m, klip(), res=.0045, segitiga=11000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Flamingo', 'versi': '2.0', 'kategori': 'hewan'}))
