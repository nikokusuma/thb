"""Becak v2.0 (halus): becak kartun merah-kuning (tanpa merek) dengan kabin penumpang di depan, kap lipat, dan bagian
pengayuh (sadel, setang berbel) di belakang. Kabin, rangka, spatbor, sadel, dan bantal = satu permukaan mulus;
bunga, garis, dan lampu = cat. Bagian bergerak kaku dengan poros: tiga roda berjari-jari, engkol dengan dua pedal,
setang, kap yang membuka di engselnya, dan tuas bel yang bisa dipencet.
Tulang: akar, badan, roda_depan_kanan/kiri, roda_belakang, engkol, pedal_kanan/kiri, stang, bel_tuas, kap.
Klip: Diam, Melaju (roda berputar, pengayuh berputar, becak bergoyang), Membuka Kap, Membunyikan Bel.
python3 becak.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'badan': mat('#d93a2b', .42), 'kuning': mat('#f4b72b', .42), 'kap': mat('#1f8f9a', .5), 'bantal': mat('#2c5fa8', .7),
         'kayu': mat('#a4703f', .6), 'ban': mat('#222327', .85), 'krom': mat('#d3d7dd', .25, .8), 'rantai': mat('#585d64', .45, .5),
         'lampu': mat('#fff3b8', .25), 'putih': mat('#fbf6e8', .5), 'jok': mat('#4e3322', .6), 'hitam': mat('#2a2c32', .6),
         'merah_belakang': mat('#a3201a', .4), 'bel': mat('#f0c63a', .3, .6)}

R = .32                                   # jari-jari semua roda
XD, ZD = .56, .62                         # roda depan (|x|, z)
RB = np.array([0, R, -1.08])              # pusat roda belakang
BB = np.array([0, .30, -.52])             # as engkol
LE = .17                                  # panjang lengan engkol
XR = -.07                                 # sisi rantai (kanan)
STANG_C = np.array([0, 1.0, -.27])        # poros setang
HINGE = np.array([0, 1.06, .30])
RXK = .57                                 # setengah lebar kap          # engsel kap
BELP = np.array([.19, 1.045, -.27])       # pangkal tuas bel


def sayap_busur(cx, cy, cz, Rr, hw, tebal, a0, a1, k=.02):
    """Spatbor: kulit busur di atas roda (sudut dari sumbu +y ke +z), tepi dibulatkan."""
    A0, A1 = np.radians(a0), np.radians(a1)
    def fn(P):
        x = P[:, 0] - cx; y = P[:, 1] - cy; z = P[:, 2] - cz
        r = np.hypot(y, z); phi = np.arctan2(z, y)
        d_ring = np.abs(r - Rr) - tebal
        d_a = np.maximum(phi - A1, A0 - phi) * Rr
        return smax(smax(d_ring, np.abs(x) - hw, k), d_a, k)
    return daerah(fn, (cx - hw - .05, cy - Rr - .05, cz - Rr - .05), (cx + hw + .05, cy + Rr + .05, cz + Rr + .05))


_CACHE = {}
class RodaB(Bagian):
    """Roda yang dibangun sekali di titik asal lalu digeser (hemat waktu: tiga roda sama bentuk)."""
    def __init__(s, geser, gir=False):
        super().__init__(BAHAN, res=.0028, segitiga=1700); s.perhalus = 0
        s.geser = np.asarray(geser, float); s.gir = gir
        c = np.zeros(3)
        Rx = np.stack([[0, 1, 0], [1, 0, 0], [0, 0, 1]], 1)                         # torus bersumbu X
        s.tambah(torus(c, R - .032, .032, Rx), None, 'ban', k=.003)
        s.tambah(torus(c, R - .068, .013, Rx), None, 'krom', k=.004)                 # pelek
        s.tambah(silinder(c - (.062, 0, 0), c + (.062, 0, 0), .026, .008), None, 'krom', k=.004)   # hub + poros
        n = 10
        for i in range(n):
            a = 2 * np.pi * i / n; sx = .02 if i % 2 else -.02
            e = np.array([0, np.cos(a), np.sin(a)])
            s.tambah(kapsul(c + (sx, 0, 0) + e * .022, c + e * (R - .07), .0085), None, 'krom', k=.004)
        if gir:                                                                      # gir belakang (sisi rantai)
            s.tambah(silinder(c + (XR - .005, 0, 0), c + (XR + .005, 0, 0), .045, .003), None, 'rantai', k=.004)
    def mesh(s, res=.0028, segitiga=1700):
        if s.gir not in _CACHE: _CACHE[s.gir] = Bagian.mesh(s, res, segitiga)
        V, F, N, lab = _CACHE[s.gir]
        return V + s.geser, F, N, lab


def roda(c, gir=False):
    return RodaB(c, gir)


def buat():
    m = Model('Becak', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .6, .2))
    for sn, s in (('kanan', -1), ('kiri', 1)):
        m.tulang('roda_depan_' + sn, 'akar', (s * XD, R, ZD))
    m.tulang('roda_belakang', 'akar', tuple(RB))
    m.tulang('engkol', 'badan', tuple(BB))
    m.tulang('pedal_kanan', 'engkol', tuple(BB + (-.09, -LE, 0))); m.tulang('pedal_kiri', 'engkol', tuple(BB + (.09, LE, 0)))
    m.tulang('stang', 'badan', tuple(STANG_C))
    m.tulang('bel_tuas', 'stang', tuple(BELP + (0, .03, -.005)))
    m.tulang('kap', 'badan', tuple(HINGE))
    B = 'badan'
    # ---- kabin penumpang: lantai, dinding samping & depan, sandaran, bantal
    m.tambah(kotak((0, .50, .62), (.94, .10, .92), .04), B, 'kayu', k=.03, lentur=.08)
    for s in (-1, 1):
        m.tambah(kotak((s * .45, .72, .64), (.10, .36, .96), .045), B, 'badan', k=.04, lentur=.08)
        m.tambah(kapsul((s * .45, .91, .16), (s * .45, .91, 1.06), .05), B, 'kuning', k=.035, lentur=.08, prioritas=.004)
    m.tambah(kotak((0, .70, 1.07), (.94, .32, .10), .045), B, 'badan', k=.04, lentur=.08)
    m.tambah(kapsul((-.45, .90, 1.07), (.45, .90, 1.07), .05), B, 'kuning', k=.035, lentur=.08, prioritas=.004)
    m.tambah(kotak((0, .86, .19), (.94, .54, .11), .05, rotx(-.12)), B, 'badan', k=.04, lentur=.08)
    m.tambah(kapsul((-.45, .91, .16), (.45, .91, .16), .05), B, 'kuning', k=.035, lentur=.08, prioritas=.004)
    m.tambah(kotak((0, .64, .66), (.80, .13, .62), .05), B, 'bantal', k=.03, lentur=.06, prioritas=.008)           # jok
    m.tambah(kotak((0, .86, .28), (.80, .40, .10), .05, rotx(-.12)), B, 'bantal', k=.03, lentur=.06, prioritas=.008)  # sandaran
    # as roda depan + penyangga + spatbor
    m.tambah(silinder((-XD, R, ZD), (XD, R, ZD), .032, .01), B, 'krom', k=.02, lentur=.06)
    for s in (-1, 1):
        m.tambah(kapsul((s * .30, R, ZD), (s * .30, .5, ZD), .036), B, 'kuning', k=.03, lentur=.06)
        m.tambah(kapsul((s * .44, .5, ZD - .02), (s * .56, .66, ZD), .04), B, 'kuning', k=.03, lentur=.06)
        m.tambah(sayap_busur(s * XD, R, ZD, R + .05, .08, .014, -62, 72), B, 'kuning', k=.02, lentur=.06)
    m.tambah(elips((0, .76, 1.14), (.075, .075, .05)), B, 'lampu', k=.015, lentur=.05, prioritas=.006)             # lampu depan
    m.tambah(elips((0, .76, 1.12), (.095, .095, .04)), B, 'krom', k=.012, lentur=.05)
    # ---- cat badan: bunga bulat di dinding samping, garis kuning di sisi depan
    def bunga(cx, cy, cz, rp=.044):
        m.cat(elips((cx, cy, cz), (.06, rp * 1.45, rp * 1.45)), 'putih')
        m.cat(elips((cx, cy, cz), (.065, rp * 1.0, rp * 1.0)), 'kuning')
    for s in (-1, 1):
        for zc in (.38, .64, .90):
            bunga(s * .495, .72, zc)
    m.cat(elips((0, .70, 1.125), (.34, .02, .05)), 'kuning')
    m.perhalus = 2

    # ---- rangka pengayuh + sadel + tiang setang tetap + engsel kap (kaku, resolusi halus)
    ST = np.array([0, .86, -.70]); r = .026
    rg = Bagian(BAHAN, res=.003, segitiga=4300); rg.perhalus = 0
    rg.tambah(kapsul((0, .56, .17), ST + (0, -.02, 0), r), None, 'badan', k=.02)                                  # pipa atas
    rg.tambah(kapsul((0, .50, .20), BB, r * 1.1), None, 'badan', k=.02)                                           # pipa bawah
    rg.tambah(kapsul(BB, ST, r), None, 'badan', k=.02)                                                            # pipa sadel
    rg.tambah(silinder(BB + (-.055, 0, 0), BB + (.055, 0, 0), .034, .008), None, 'badan', k=.012)                 # rumah as engkol
    for sx in (-1, 1):
        rg.tambah(kapsul(BB + (sx * .02, 0, 0), RB + (sx * .058, 0, 0), .014), None, 'badan', k=.015)             # garpu bawah
        rg.tambah(kapsul(ST + (sx * .012, -.04, -.01), RB + (sx * .058, 0, 0), .013), None, 'badan', k=.015)      # garpu atas
        rg.tambah(silinder(RB + (sx * .052, 0, 0), RB + (sx * .076, 0, 0), .019, .005), None, 'krom', k=.006)
    rg.tambah(sayap_busur(0, RB[1], RB[2], R + .04, .045, .012, -75, 60, k=.015), None, 'kuning', k=.01)           # spatbor belakang
    rg.tambah(kapsul(RB + (0, R, 0), ST + (0, -.1, -.08), .012), None, 'badan', k=.012)
    rg.tambah(kapsul(ST, ST + (0, .12, -.03), .014), None, 'krom', k=.006)                                        # tiang sadel
    sd = ST + (0, .15, -.035)
    rg.tambah(elips(sd + (0, 0, -.03), (.10, .036, .09)), None, 'jok', k=.03)
    rg.tambah(kapsul(sd + (0, .004, -.02), sd + (0, .01, .16), .032, .024), None, 'jok', k=.03)
    rg.tambah(kapsul((0, .60, .16), STANG_C + (0, -.02, 0), .03), None, 'badan', k=.02)                           # tiang setang
    rg.tambah(silinder(STANG_C + (0, -.05, 0), STANG_C + (0, .005, 0), .036, .006), None, 'krom', k=.01)
    for s in (-1, 1):                                                                                              # tiang engsel kap
        rg.tambah(kapsul((s * .45, .93, .30), (s * (RXK - .005), HINGE[1], HINGE[2]), .026), None, 'krom', k=.012)
    for dy in (1, -1):                                                                                             # rantai
        rg.tambah(kapsul(BB + (XR, dy * .09, 0), RB + (XR, dy * .045, 0), .0055), None, 'rantai', k=.002)
    m.pasang(rg, 'badan')

    # ---- setang + bel (berputar pada poros tegak)
    st = Bagian(BAHAN, res=.0026, segitiga=1500); st.perhalus = 0
    st.tambah(kapsul(STANG_C, STANG_C + (0, .075, -.01), .02), None, 'krom', k=.006)
    hb = STANG_C + (0, .08, -.01)
    st.tambah(kapsul(hb + (-.34, -.03, -.04), hb + (.34, -.03, -.04), .0135), None, 'krom', k=.006)
    for sx in (-1, 1):
        st.tambah(kapsul(hb + (sx * .34, -.03, -.04), hb + (sx * .39, -.07, -.07), .0135), None, 'krom', k=.006)
        st.tambah(kapsul(hb + (sx * .29, -.03, -.04), hb + (sx * .395, -.07, -.075), .02), None, 'hitam', k=.005)
    st.tambah(silinder(hb + (-.05, -.03, -.04), hb + (.05, -.03, -.04), .02, .006), None, 'krom', k=.006)
    st.tambah(elips(BELP + (0, -.012, -.005), (.045, .04, .045)), None, 'bel', k=.006)
    st.tambah(silinder(BELP + (0, -.045, -.005), BELP + (0, -.03, -.005), .05, .004), None, 'bel', k=.004)
    st.tambah(kapsul(BELP + (0, -.045, -.005), BELP + (0, -.075, -.005), .012), None, 'krom', k=.004)
    m.pasang(st, 'stang')
    tuas = Bagian(BAHAN, res=.0016, segitiga=400); tuas.perhalus = 0
    tuas.tambah(kapsul(BELP + (0, .03, -.005), BELP + (-.05, .062, -.005), .0075, .0065), None, 'hitam', k=.003)
    tuas.tambah(kapsul(BELP + (-.05, .062, -.005), BELP + (-.1, .062, -.005), .0095, .01), None, 'hitam', k=.003)
    m.pasang(tuas, 'bel_tuas')

    # ---- engkol (gir depan + dua lengan + as) dan pedal
    e = Bagian(BAHAN, res=.0025, segitiga=2000); e.perhalus = 0
    e.tambah(silinder(BB + (XR - .004, 0, 0), BB + (XR + .004, 0, 0), .095, .002), None, 'rantai', k=.003)
    e.tambah(silinder(BB + (-.092, 0, 0), BB + (.092, 0, 0), .0125, .003), None, 'krom', k=.004)
    e.tambah(kapsul(BB + (-.085, 0, 0), BB + (-.09, -LE, 0), .0115), None, 'krom', k=.005)
    e.tambah(kapsul(BB + (.085, 0, 0), BB + (.09, LE, 0), .0115), None, 'krom', k=.005)
    m.pasang(e, 'engkol')
    for n, sx in (('pedal_kanan', -1), ('pedal_kiri', 1)):
        p = Bagian(BAHAN, res=.0035, segitiga=300); p.perhalus = 0
        c = BB + (sx * .09, sx * LE, 0)
        p.tambah(silinder(c, c + (sx * .045, 0, 0), .0065, .002), None, 'krom', k=.003)
        p.tambah(kotak(c + (sx * .085, 0, 0), (.085, .02, .06), .007), None, 'hitam', k=.003)
        m.pasang(p, n)

    # ---- roda
    for sn, s in (('kanan', -1), ('kiri', 1)):
        m.pasang(roda((s * XD, R, ZD)), 'roda_depan_' + sn)
    m.pasang(roda(RB, gir=True), 'roda_belakang')

    # ---- kap lipat: seperempat kulit elipsoid, berengsel di bagian belakang atas kabin
    ch = HINGE
    rx_, ry_, rz_ = RXK, .56, .88
    def kulit(P):
        q = (P - ch) / np.array([rx_, ry_, rz_])
        dd = (np.linalg.norm(q, axis=1) - 1.0) * min(rx_, ry_, rz_)           # hampir-jarak elipsoid
        d = np.abs(dd) - .016
        return smax(smax(d, ch[1] - P[:, 1], .02), ch[2] - P[:, 2], .02)
    kp = Bagian(BAHAN, res=.0065, segitiga=3000); kp.perhalus = 0
    kp.tambah(daerah(kulit, ch + (-rx_ - .03, -.03, -.03), ch + (rx_ + .03, ry_ + .03, rz_ + .03)), None, 'kap', k=.01)
    for s in (-1, 1):
        kp.tambah(silinder(ch + (s * (rx_ - .012), 0, 0), ch + (s * (rx_ + .035), 0, 0), .022, .006), None, 'krom', k=.006)
    kp.cat(daerah(lambda P: np.where((((P[:, 2] - ch[2]) / .32) % 1.0) < .5, -1.0, 1.0),
                  ch + (-rx_ - .1, -.1, -.1), ch + (rx_ + .1, ry_ + .1, rz_ + .1)), 'putih')
    m.pasang(kp, 'kap')
    return m


# ---------------------------------------------------------------- animasi
D0 = 3.0
def diam_o(t, D=D0):
    return {'badan': (.006 * gel(t, D), 0, .008 * gel(t, D, 1, .8)), 'stang': (0, .04 * gel(t, D, 1, .5), 0)}

def diam_(t, D=D0):
    return gabung(diam_o(t, D))

def melaju_(t, D=5.0):
    ph = 2 * np.pi * t / D
    o = {'badan': (.012 * gel(t, D, 8, .3), .02 * gel(t, D, 2, .4), .012 * gel(t, D, 4, 1.1), 0, .004 * gel(t, D, 8, .9), 0),
         'stang': (0, .16 * np.sin(ph), 0)}
    for n in ('roda_depan_kanan', 'roda_depan_kiri', 'roda_belakang'): o[n] = (2 * np.pi * 4 * t / D, 0, 0)
    th = 2 * np.pi * 2 * t / D
    o['engkol'] = (th, 0, 0); o['pedal_kanan'] = (-th, 0, 0); o['pedal_kiri'] = (-th, 0, 0)
    o['kap'] = (.015 * gel(t, D, 8, 1.4), 0, 0)
    return gabung(o)

D_K = 6.5
def membuka_kap_(t, D=D_K):
    th = kunci(t, [(0, 0), (.7, 0), (2.4, -.9), (4.0, -.9), (5.6, 0), (D, 0)])
    e = ss(t / .7) * ss((D - t) / .7)
    return gabung(diam_o(t * D0 / D), {'kap': (th, 0, 0), 'badan': (-.01 * (th / -.9), 0, 0)})

D_B = 3.6
def bel_(t, D=D_B):
    e = ss(t / .5) * ss((D - t) / .5)
    tekan = (.5 - .5 * np.cos(2 * np.pi * 4 * (t - .5) / 3.0)) if .5 <= t <= 3.5 else 0.0       # 4 pencetan halus
    tek = tekan
    o = {'bel_tuas': (0, 0, .38 * tek), 'stang': (0, .05 * gel(t, D, 4, .2) * e, 0), 'badan': (.004 * gel(t, D, 4) * e, 0, 0)}
    return gabung(diam_o(t * D0 / D), o)

def klip(m=None):
    return [('Diam', D0, diam_, True), ('Melaju', 5.0, melaju_, True), ('Membuka Kap', D_K, membuka_kap_, False), ('Membunyikan Bel', D_B, bel_, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'becak.glb'), m, klip(m), res=.009, segitiga=4600,
                    info={'nama': 'Becak', 'versi': '2.0', 'kategori': 'benda'}))
