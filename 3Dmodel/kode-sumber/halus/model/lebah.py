"""Lebah v2.0 (halus): lebah madu - kepala hitam dengan mata besar mengilap, dada jingga-cokelat
berbulu, perut kuning bergaris hitam dengan sengat kecil, semuanya satu permukaan mulus (garis & mata
dicat). 6 kaki hitam, sungut menyiku, 2 pasang sayap bening berurat (lembar tipis dua sisi).
Tulang lama tetap: akar, badan, kepala, perut, sayap_kanan, sayap_kiri.
Klip: Hinggap (sayap terlipat di atas perut, kepala menoleh, perut berdenyut), Terbang (sayap
berdengung cepat, melayang naik-turun).  python3 lebah.py <folder_keluaran>
Memakai SayapDatar dari kupu_kupu.py (sayap lembar datar dengan batas cat rapi)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from halus import *
from kupu_kupu import SayapDatar, kurva, halus_kecil, garis2

BAHAN = {'bulu': mat('#b8650c', .8), 'kuning': mat('#f2b70a', .55), 'hitam': mat('#1b1a18', .6),
         'mata': mat('#0c0c0c', .18), 'kilau': mat('#ffffff', .3),
         'sayap': mat('#cfe3f0', .25, a=.6), 'urat': mat('#8d7b5e', .5, a=.75)}
for _b in ('sayap', 'urat'): BAHAN[_b]['dua_sisi'] = True
SISI = {'kanan': -1, 'kiri': 1}

# garis tepi sayap kiri (x positif), relatif dunia; kanan dicerminkan
DEPAN = [(.0032, .0042), (.009, .0052), (.0155, .0047), (.0205, .0030), (.0222, .0008), (.0195, -.0013),
         (.0125, -.0019), (.0065, -.0006), (.0034, .0016)]
BELAKANG = [(.0042, -.0004), (.0092, -.0012), (.0138, -.0024), (.0156, -.0043), (.0128, -.0059),
            (.0078, -.0054), (.0047, -.0030)]
URAT_DEPAN = [((.0035, .0035), (.0185, .0028)), ((.0038, .0025), (.016, -.0012)), ((.008, .0038), (.013, .0004)),
              ((.013, .0004), (.0195, .0010)), ((.006, .0005), (.012, -.0016))]
URAT_BELAKANG = [((.0045, -.0010), (.0145, -.0035)), ((.0075, -.0018), (.0100, -.0052))]


def buat():
    m = halus_kecil(Model('Lebah', BAHAN))
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', (0, .012, .002))
    m.tulang('kepala', 'badan', (0, .013, .008))
    m.tulang('perut', 'badan', (0, .012, -.003))
    for sn, s in SISI.items():
        m.tulang('sayap_' + sn, 'badan', (s * .004, .016, .003))
    # dada berbulu, pinggang ramping, perut bulat telur, kepala
    m.tambah(elips((0, .0122, .002), (.0052, .0051, .0057)), 'badan', 'bulu', k=.001, lentur=.003)
    m.tambah(elips((0, .0117, -.0118), (.0058, .0054, .0092), rotx(-.12)), 'perut', 'kuning', k=.0016, lentur=.003)
    m.tambah(kapsul((0, .0112, -.0195), (0, .0105, -.0222), .0011, .0002), 'perut', 'hitam', k=.0008, lentur=.002)   # sengat
    m.tambah(elips((0, .0126, .0098), (.0046, .0043, .0031)), 'kepala', 'hitam', k=.0012, lentur=.002)
    m.tambah(elips((0, .0108, .0118), (.0024, .0022, .0018)), 'kepala', 'hitam', k=.001, lentur=.002)     # mulut
    # 6 kaki: paha keluar, betis turun ke tanah (kaki belakang lebih panjang)
    for s in (-1, 1):
        for z0, dz, rr in ((.0055, .005, .00055), (.002, .0, .00058), (-.0012, -.006, .00064)):
            a = np.array((s * .0024, .0078, z0)); b = np.array((s * .0075, .0062, z0 + dz * .45)); c = np.array((s * .0098, .0, z0 + dz))
            m.tambah(kapsul(a, b, rr, rr * .85), 'badan', 'hitam', k=.0004, lentur=.002)
            m.tambah(kapsul(b, c - (0, -rr * .7, 0), rr * .85, rr * .72), 'badan', 'hitam', k=.00015, lentur=.002)
    # garis hitam perut & ujung perut (cat), mata besar mengilap
    for z in (-.0063, -.0103, -.0143):
        m.cat(daerah(lambda P, z=z: np.abs(P[:, 2] - z + .06 * (P[:, 1] - .012)) - .00125,
                     (-.008, .004, z - .003), (.008, .02, z + .003)), 'hitam')
    m.cat(daerah(lambda P: P[:, 2] + .0182 + .06 * (P[:, 1] - .012), (-.008, .004, -.025), (.008, .02, -.015)), 'hitam')
    for s in (-1, 1):
        e = np.array((s * .0036, .0134, .0102))
        m.cat(elips(e, (.0018, .0029, .0022), rotz(s * .2)), 'mata')
        m.cat(elips(e + (s * .0011, .0012, .0012), (.0006, .0006, .0006)), 'kilau')
    m.perhalus = 1
    # sungut menyiku (bagian kaku pada kepala)
    for s in (-1, 1):
        an = halus_kecil(Bagian(BAHAN, res=.00011, segitiga=1400)); an.perhalus = 0
        a = np.array((s * .0012, .0145, .0124)); b = np.array((s * .0028, .0185, .0138)); c = np.array((s * .0042, .0192, .0185))
        an.tambah(kapsul(a, b, .00036, .00032), None, 'hitam', k=.0003)
        an.tambah(kapsul(b, c, .00032, .00030), None, 'hitam', k=.0004)
        m.pasang(an, 'kepala')
    # sayap bening berurat: sayap depan & belakang pada tulang sayap sisi itu
    for sn, s in SISI.items():
        for garis, urat, y0 in ((DEPAN, URAT_DEPAN, .0166), (BELAKANG, URAT_BELAKANG, .0162)):
            poli = kurva([(s * x, z) for x, z in garis], 24)
            if s < 0: poli = poli[::-1]
            sy = SayapDatar(BAHAN, poli, y0, h=.0006)
            for (x0, z0), (x1, z1) in urat:
                sy.cat(kapsul((s * x0, y0, z0), (s * x1, y0, z1), .00012, .0001), 'urat')
                sy.ekstra.append(garis2((s * x0, z0), (s * x1, z1), .00012, .0001, sy.h))
            m.pasang(sy, 'sayap_' + sn)
    return m


def hinggap(t, D=3.0):
    toleh = kunci(t, [(0, 0), (.6, 0), (1.0, .22), (1.5, .22), (1.9, -.18), (2.4, -.18), (2.8, 0), (D, 0)], loop=D)
    o = {'kepala': (.04 * gel(t, D, 1, .7), toleh, 0),
         'perut': (.05 * gel(t, D, 3), 0, 0, 0, .00015 * gel(t, D, 3), 0),
         'badan': (.015 * gel(t, D, 1), 0, 0)}
    for sn, s in SISI.items():   # sayap terlipat ke belakang di atas perut, kiri sedikit di atas kanan
        o['sayap_' + sn] = (.05 + .015 * gel(t, D, 1), s * 1.22, s * .03, 0, .0006 if s > 0 else .0002, 0)
    return gabung(o)


def terbang(t, D=.4):
    ph = 2 * np.pi * 3 * t / D                      # dengung: 3 kepak per 0,4 detik
    u = .35 + .6 * np.sin(ph)
    o = {'akar': (0, 0, 0, 0, .04 + .003 * np.sin(2 * np.pi * t / D), 0),
         'badan': (-.15 + .02 * np.sin(2 * np.pi * t / D + 1), 0, 0),
         'perut': (.1 + .05 * np.sin(2 * np.pi * t / D), 0, 0),
         'kepala': (.05, 0, 0)}
    for sn, s in SISI.items():
        o['sayap_' + sn] = (0, -s * .15 * np.cos(ph), s * u)
    g = gabung(o); g['_bebas'] = True
    return g


def klip():
    return [('Hinggap', 3.0, hinggap, True), ('Terbang', .4, terbang, True)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'lebah.glb'), m, klip(), res=.00017, segitiga=9000,
                    info={'nama': 'Lebah', 'versi': '2.0', 'kategori': 'hewan'}))
