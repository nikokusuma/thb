"""Jungkat-jungkit v2.0 (halus): jungkat-jungkit taman bermain. Papan kayu kuning berpita oranye dengan dua dudukan merah
dan dua pegangan, bertumpu pada poros logam di dua rangka A biru. Ban karet setengah terkubur di kedua ujung sebagai penahan.
Papan = bagian kaku pada tulang 'papan' (engsel di poros). Pita, belang dan warna = cat.
Tulang: akar, papan.
Klip: Diam (papan bergoyang tipis), Berayun (naik-turun bergantian, ujung bertumpu di ban), Menyeimbangkan (papan diayun
satu kali lalu goyangan mereda dan berhenti datar).
python3 jungkat_jungkit.py <folder_keluaran>"""
import sys, os
sys.path.insert(0, '/home/claude/thb/3Dmodel/kode-sumber/halus')
import numpy as np
from halus import *

BAHAN = {'biru': mat('#2f6fd1', .5), 'kayu': mat('#e9b24a', .65), 'oranye': mat('#e8742a', .6), 'merah': mat('#d94a3d', .55),
         'logam': mat('#b9c2cc', .3, .85), 'karet': mat('#2a2b30', .85), 'abu': mat('#8d97a3', .6), 'putih': mat('#f6f4ee', .6)}

PIV = np.array([0, .52, 0])           # poros engsel
TEBAL = .07
Y_PAPAN = .575                         # tinggi pusat papan (di atas poros)
SUDUT_MAKS = .26                       # papan miring maksimum (rad)
XB = 1.12                              # letak ban penahan (|x|)


def y_bawah(x, th):
    """tinggi permukaan bawah papan pada jarak x dari tengah saat papan miring th (ujung +x turun bila th<0)"""
    yl = Y_PAPAN - TEBAL / 2 - PIV[1]
    return PIV[1] + x * np.sin(th) + yl * np.cos(th)


def buat():
    m = Model('Jungkat-jungkit', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('papan', 'akar', tuple(PIV))
    Rz = np.stack([[1, 0, 0], [0, 0, 1], [0, 1, 0]], 1)            # cincin di bidang XY
    # ---- rangka A (dua buah, di z = +-.2): kaki miring dari pelari ke poros, palang silang
    for zz in (-.2, .2):
        for s in (-1, 1):
            m.tambah(kapsul((s * .42, .04, zz), (s * .035, .5, zz), .033, .03), 'akar', 'biru', k=.03, lentur=.02)
        m.tambah(kapsul((-.275, .2, zz), (.275, .2, zz), .02), 'akar', 'biru', k=.02, lentur=.02)
        m.tambah(elips((0, .52, zz), (.07, .07, .03)), 'akar', 'biru', k=.03, lentur=.02)          # pelat dudukan poros
    # pelari (kaki dasar) memanjang di z, dua buah, saling disambung palang rendah
    for s in (-1, 1):
        m.tambah(kapsul((s * .42, .04, -.34), (s * .42, .04, .34), .04), 'akar', 'abu', k=.03, lentur=.02)
        m.tambah(kapsul((s * .42, .04, -.2), (s * .42, .04, .2), .042), 'akar', 'biru', k=.03, lentur=.02)
    m.tambah(kapsul((-.42, .05, 0), (.42, .05, 0), .02), 'akar', 'biru', k=.02, lentur=.02)
    # poros logam menembus rangka + tutup ujung
    m.tambah(silinder((0, .52, -.27), (0, .52, .27), .033, .006), 'akar', 'logam', k=.008, lentur=.02)
    for s in (-1, 1):
        m.tambah(silinder((0, .52, s * .232), (0, .52, s * .285), .052, .012), 'akar', 'logam', k=.01, lentur=.02)
    # ban penahan setengah terkubur di bawah ujung papan
    ytop = y_bawah(XB, -SUDUT_MAKS) - .003
    rb, rk = .13, .043
    for s in (-1, 1):
        m.tambah(torus((s * XB, ytop - rb - rk, 0), rb, rk, Rz), 'akar', 'karet', k=.01, lentur=.02)
    m.kurang(kotak((0, -.3, 0), (6, .6, 6), .001), k=.006)
    # cat: pita putih di kaki rangka (dekat pelari)
    for zz in (-.2, .2):
        for s in (-1, 1):
            m.cat(daerah(lambda P, s=s, zz=zz: np.maximum.reduce([np.abs(P[:, 2] - zz) - .07, np.abs(P[:, 0] - s * .335) - .035, P[:, 1] - .2]),
                         (-.6, 0, -.4), (.6, .3, .4)), 'putih')
    m.perhalus = 1
    return m


def bagian_papan():
    """Papan + dudukan + pita + hub (satu Bagian agar sambungan dudukan-papan melebur halus)."""
    b = Bagian(BAHAN, res=.0046, segitiga=4200); b.perhalus = 1
    b.tambah(kotak((0, Y_PAPAN, 0), (2.4, TEBAL, .27), .032), None, 'kayu', k=.01)
    for s in (-1, 1):                                                           # dudukan karet merah di tiap ujung
        b.tambah(kotak((s * .86, Y_PAPAN + TEBAL / 2 + .005, 0), (.36, .03, .22), .014), None, 'merah', k=.012)
    b.tambah(silinder((0, PIV[1], -.145), (0, PIV[1], .145), .062, .012), None, 'logam', k=.012)     # hub di poros
    b.tambah(kotak((0, PIV[1] + .035, 0), (.2, .08, .26), .02), None, 'logam', k=.014)                # penjepit papan
    # pita oranye di tiap ujung & pita tipis di sisi (cat)
    for s in (-1, 1):
        b.cat(kotak((s * 1.13, Y_PAPAN, 0), (.14, .2, .5), 0), 'oranye')
        b.cat(kotak((s * .6, Y_PAPAN, 0), (.05, .2, .5), 0), 'oranye')
    b.cat(kotak((0, Y_PAPAN, 0), (.22, .2, .5), 0), 'abu')
    return b


def bagian_pegangan(s):
    """Pegangan U terbalik di sisi x = s*.5 (menghadap pemain)."""
    b = Bagian(BAHAN, res=.0026, segitiga=1000); b.perhalus = 1
    x = s * .5; y0 = Y_PAPAN + TEBAL / 2 - .01; yt = y0 + .3; z = .1; rr = .06; r = .0165
    jal = [(x, y0, -z), (x, yt - rr, -z)]
    for a in np.linspace(0, np.pi / 2, 7)[1:]:
        jal.append((x, yt - rr + rr * np.sin(a), -z + rr - rr * np.cos(a)))
    for a in np.linspace(np.pi / 2, 0, 7)[:-1]:
        jal.append((x, yt - rr + rr * np.sin(a), z - rr + rr * np.cos(a)))
    jal += [(x, yt - rr, z), (x, y0, z)]
    b.tambah(tabung_jalur(jal, r), None, 'logam', k=.004)
    b.tambah(kapsul((x, yt, -.07), (x, yt, .07), r * 1.35), None, 'merah', k=.003)                  # grip karet
    for zz in (-z, z):
        b.tambah(silinder((x, y0 - .006, zz), (x, y0 + .022, zz), .032, .006), None, 'logam', k=.006)     # dudukan kaki pegangan
    return b


def buat_semua():
    m = buat()
    m.pasang(bagian_papan(), 'papan')
    for s in (-1, 1):
        m.pasang(bagian_pegangan(s), 'papan')
    return m


# ---- klip
def sudut_diam(t, D=4.0):
    return .012 * gel(t, D)

def sudut_ayun(t, D=4.0):
    return -SUDUT_MAKS * np.tanh(1.7 * np.sin(2 * np.pi * t / D)) / np.tanh(1.7)

def sudut_seimbang(t, D=4.6):
    return kunci(t, [(0, 0), (.8, .2), (1.65, -.14), (2.35, .09), (2.95, -.05), (3.5, .024), (4.0, 0), (D, 0)])

def klip(m):
    return [('Diam', 4.0, lambda t: gabung({'papan': (0, 0, sudut_diam(t))}), True),
            ('Berayun', 4.0, lambda t: gabung({'papan': (0, 0, sudut_ayun(t))}), True),
            ('Menyeimbangkan', 4.6, lambda t: gabung({'papan': (0, 0, sudut_seimbang(t))}), False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat_semua()
    print(tulis_glb(os.path.join(out, 'jungkat_jungkit.glb'), m, klip(m), res=.0075, segitiga=3600, fps=30,
                    info={'nama': 'Jungkat-jungkit', 'versi': '2.0', 'kategori': 'benda'}))
