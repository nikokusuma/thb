"""Ular v2.0 (halus): satu badan panjang mulus hijau zaitun dengan belang gelap melintang di punggung (cat),
perut kuning pucat, kepala pipih sedikit lebih lebar dari leher, mata kuning berpupil tegak, rahang bawah
terpisah (mulut bisa membuka), lidah merah bercabang yang menjulur.
Tulang lama tetap: akar, badan_d1-d5 (ke arah kepala), kepala, rahang, ekor_1-6 (+ lidah).
Klip: Diam, Melata, Menyerang.  python3 ular.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'kulit': mat('#5f7d2c', .5), 'pola': mat('#2b3a12', .5), 'perut': mat('#e5d9a0', .6),
         'mata': mat('#f2c230', .3), 'pupil': mat('#050505', .25), 'lidah': mat('#d02030', .45),
         'mulut': mat('#7a3a36', .6), 'hidung': mat('#1a2408', .5)}
N = 13
ZS = [.42 - .07 * i for i in range(N)]                 # 0 = leher ... 12 = ujung ekor
RS = [.025, .031, .035, .038, .04, .04, .039, .037, .033, .028, .021, .014, .008]
Z_UJUNG, R_UJUNG = -.49, .0018
NAMA = {0: 'kepala', 6: 'akar'}
for i in range(1, 6): NAMA[i] = 'badan_d%d' % (6 - i)
for i in range(7, N): NAMA[i] = 'ekor_%d' % (i - 6)

def buat():
    m = Model('Ular', BAHAN)
    p = lambda i: (0, RS[i], ZS[i])
    m.tulang('akar', None, p(6))
    for i in range(5, 0, -1): m.tulang(NAMA[i], NAMA[i + 1], p(i))
    m.tulang('kepala', 'badan_d5', (0, .027, .42))
    m.tulang('rahang', 'kepala', (0, .019, .44))
    m.tulang('lidah', 'rahang', (0, .021, .46))
    for i in range(7, N): m.tulang(NAMA[i], NAMA[i - 1], p(i))
    # badan: rantai kapsul yang dilebur (bagian dari sendi i menjauhi akar milik tulang i)
    for i in range(6, 0, -1):
        m.tambah(kapsul(p(i), p(i - 1), RS[i], RS[i - 1]), NAMA[i], 'kulit', k=.012, lentur=.045)
    for i in range(6, N - 1):
        m.tambah(kapsul(p(i), p(i + 1), RS[i], RS[i + 1]), NAMA[i], 'kulit', k=.012, lentur=.045)
    m.tambah(kapsul(p(N - 1), (0, .006, Z_UJUNG), RS[N - 1], R_UJUNG), NAMA[N - 1], 'kulit', k=.006, lentur=.03)
    # kepala pipih + moncong; rahang bawah terpisah celah mulut
    m.tambah(elips((0, .029, .448), (.031, .02, .042)), 'kepala', 'kulit', k=.016, lentur=.02)
    m.tambah(kapsul((0, .028, .465), (0, .025, .5), .019, .0105), 'kepala', 'kulit', k=.012, lentur=.015)
    for s in (-1, 1):
        m.tambah(elips((s * .023, .034, .462), (.01, .009, .011)), 'kepala', 'kulit', k=.007, lentur=.01)
    m.tambah(kapsul((0, .0155, .44), (0, .0155, .5), .0145, .008), 'rahang', 'perut', k=.01, lentur=.012)
    m.kurang(kotak((0, .0205, .49), (.09, .0032, .072), .0012), k=.0014)
    m.kurang(kotak((0, -.05, 0), (1, .1036, 1.4), .001), k=.003)          # perut sedikit rata di tanah
    # perut terang & belang punggung (cat)
    zq = ZS[::-1] ; yq = RS[::-1]
    def tengah(P):
        z = np.clip(P[:, 2], ZS[-1], ZS[0]); return np.interp(z, zq, yq), np.interp(z, zq, yq)
    def perut(P):
        yc, r = tengah(P)
        return np.maximum(P[:, 1] - (yc - .42 * r), P[:, 2] - .43)
    m.cat(daerah(perut), 'perut')
    def belang(P):
        yc, r = tengah(P)
        u = (P[:, 2] - .035) / .07
        v = np.abs(u - np.round(u)) * .07 - .0075
        return np.maximum.reduce([v, (yc - .3 * r) - P[:, 1], P[:, 2] - .4, -.45 - P[:, 2]])
    m.cat(daerah(belang), 'pola')
    m.cat(elips((0, .05, .44), (.016, .012, .022)), 'pola')                    # bercak di atas kepala
    for s in (-1, 1):
        e = np.array([s * .0322, .036, .463])
        m.cat(elips(e, (.008, .0085, .0095)), 'mata')
        m.cat(elips(e + (s * .002, 0, .001), (.006, .0065, .0019)), 'pupil')
        m.cat(elips((s * .006, .031, .507), (.0022, .002, .0022)), 'hidung')
    m.cat(kapsul((0, .0205, .456), (0, .0205, .53), .0026), 'mulut')
    # lidah bercabang (kaku, tersimpan di dalam mulut, menjulur saat beraksi)
    ld = Bagian(BAHAN, res=.0006, segitiga=1200); ld.perhalus = 0
    ld.tambah(kapsul((0, .0205, .458), (0, .0205, .494), .0024, .0018), None, 'lidah', k=.001)
    for s in (-1, 1):
        ld.tambah(kapsul((0, .0205, .493), (s * .0045, .0205, .503), .0015, .001), None, 'lidah', k=.001)
    m.pasang(ld, 'lidah')
    m.perhalus = 1
    asli = m.normal
    def normal_aman(P, eps=6e-4):
        # titik tepat di tengah celah mulut yang tipis bisa bergradien 0 -> pakai beda yang lebih lebar
        n = asli(P, eps); bad = ~np.isfinite(n).all(1) | (np.abs(np.linalg.norm(n, axis=1) - 1) > 1e-3)
        if bad.any(): n[bad] = asli(P[bad], eps * 4)
        bad = ~np.isfinite(n).all(1) | (np.abs(np.linalg.norm(n, axis=1) - 1) > 1e-3)
        n[bad] = (0, 1, 0)
        return n
    m.normal = normal_aman
    return m

def julur(t, t0, D=.45, jauh=.05):
    u = np.clip((t - t0) / D, 0, 1)
    return jauh * np.sin(np.pi * ss(u)) ** 2

def liuk(t, D, A, k=1, c=.85, A_akar=True):
    """Gelombang lengkung yang merambat dari kepala ke ekor (sisi tubuh tetap di tanah)."""
    w = 2 * np.pi * k * t / D
    amp = [.12, .16, .2, .22, .23, .24, .24, .25, .26, .27, .28, .3, .3]
    o = {}; ang_maju = 0; ang_ekor = 0; seg = []
    for i in range(N):
        th = A * amp[i] * np.sin(w - c * i)
        if i == 6: continue
        if i < 6: o[NAMA[i]] = (0, th, 0)
        else: o[NAMA[i]] = (0, -th, 0)
    # arah tiap ruas relatif akar -> akar diputar supaya sumbu rata-rata tetap lurus
    for i in range(5, -1, -1): ang_maju += o[NAMA[i]][1]; seg.append(ang_maju)
    for i in range(7, N): ang_ekor += o[NAMA[i]][1]; seg.append(ang_ekor)
    seg += [0, 0]
    o['akar'] = (0, -np.mean(seg) if A_akar else 0, 0)
    return o

def diam(t, D=3.0):
    o = liuk(t, D, .18)
    jl = julur(t, .9) + julur(t, 1.45, .4, .045)
    o['kepala'] = (-.04 * (1 - np.cos(2 * np.pi * t / D)) / 2, o['kepala'][1], 0)
    o['rahang'] = (.12 * jl / .05, 0, 0)
    o['lidah'] = (-.1 * jl / .05, 0, 0, 0, 0, jl)
    return gabung(o)

def melata(t, D=3.0):
    o = liuk(t, D, 2.0, k=2)
    jl = julur(t, 1.0, .4, .04)
    o['rahang'] = (.08 * jl / .04, 0, 0); o['lidah'] = (0, 0, 0, 0, 0, jl)
    return gabung(o)

def menyerang(t, D=2.4):
    """Bagian depan terangkat membentuk huruf S (ancang-ancang), mematuk cepat ke depan dengan mulut
    terbuka, lalu kembali ke pose Diam."""
    r = kunci(t, [(0, 0), (.8, 1), (1.0, 1), (1.15, .35), (1.4, .3), (2.15, 0), (D, 0)])
    s = kunci(t, [(0, 0), (1.0, 0), (1.14, 1), (1.36, 1), (1.95, 0), (D, 0)])
    add = {'akar': (0, 0, 0, 0, 0, -.03 * r + .13 * s),
           'badan_d1': (-.22 * r - .05 * s, 0, 0), 'badan_d2': (-.5 * r - .1 * s, 0, 0),
           'badan_d3': (-.25 * r + .05 * s, 0, 0), 'badan_d4': (.45 * r + .08 * s, 0, 0),
           'badan_d5': (.38 * r + .05 * s, 0, 0), 'kepala': (.14 * r - .25 * s, 0, 0),
           'rahang': (.85 * s, 0, 0), 'lidah': (-.4 * s, 0, 0),
           'ekor_1': (0, .3 * r, 0), 'ekor_2': (0, .35 * r, 0), 'ekor_3': (0, .4 * r, 0),
           'ekor_4': (0, .4 * r, 0), 'ekor_5': (0, .3 * r, 0)}
    base = liuk(0, 3.0, .18)
    base['kepala'] = (0, base['kepala'][1], 0)
    return gabung(base, add)

def klip():
    return [('Diam', 3.0, diam, True), ('Melata', 3.0, melata, True), ('Menyerang', 2.4, menyerang, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'ular.glb'), m, klip(), res=.0015, segitiga=6000,
                    info={'nama': 'Ular', 'versi': '2.0', 'kategori': 'hewan'}))
