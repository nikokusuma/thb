"""Ayunan v2.0 (halus): ayunan taman. Rangka huruf A merah (empat kaki, palang silang), palang atas biru
dengan bola ujung, dan bantalan kaki hitam dilebur menjadi satu permukaan mulus. Bagian yang berayun kaku pada
tulang 'ayunan' (porosnya = sumbu palang atas): dua cincin gantungan yang melingkari palang (engsel terlihat),
dua rantai dari mata rantai yang saling mengait, baut mata, dan tempat duduk kuning.
Tulang (sama dengan model lama): akar, ayunan.
Klip (nama sama dengan model lama): Diam (bergoyang pelan), Berayun (ayunan maju-mundur).
python3 ayunan.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from bentuk_putar import Kawat, Bubut, Superelips

BAHAN = {'rangka': mat('#e84b3f', .45), 'palang': mat('#307ed6', .4), 'rantai': mat('#b8bdc8', .3, .75),
         'kursi': mat('#ffc530', .5), 'kaki': mat('#383f4b', .8)}

YP = 2.0                     # tinggi sumbu palang atas (poros ayunan)
XK = .95                     # letak rangka A kiri/kanan
XR = .27                     # letak rantai
R_PALANG = .055
Y_KURSI = .46


def buat():
    m = Model('Ayunan', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('ayunan', 'akar', (0, YP, 0))
    # ---- rangka: satu permukaan mulus
    for sx in (-1, 1):
        x = sx * XK; top = np.array([x, YP + .01, 0])
        for sz in (-1, 1):
            kaki = np.array([x, .045, sz * .65])
            m.tambah(kapsul(top, kaki, .042, .047), 'akar', 'rangka', k=.04, lentur=.1)
            m.tambah(kotak((x, .03, sz * .665), (.13, .06, .13), .025), 'akar', 'kaki', k=.03, lentur=.1)
        m.tambah(kapsul((x, .75, -.42), (x, .75, .42), .028), 'akar', 'rangka', k=.035, lentur=.1)       # palang silang
    m.kurang(kotak((0, -.2, 0), (3, .4, 3), .001), k=.004)
    m.perhalus = 1
    # palang atas + bola sambungan: benda putar mulus (sumbu X); ujung kaki masuk ke bola
    RB = .08
    def r_h(h):
        rs = max(np.sqrt(max(RB ** 2 - (abs(h) - XK) ** 2, 0)), 0)
        return -smin(-R_PALANG, -rs, .025) if abs(h) <= XK else rs
    ph = np.linspace(np.pi, np.pi / 2, 16)
    hs = list(-XK + RB * np.cos(ph)) + list(np.linspace(-XK, XK, 161)[1:-1]) + list(XK - RB * np.cos(ph[::-1]))
    prof = [(np.sqrt(max(RB ** 2 - (abs(h) - XK) ** 2, 0)) if abs(h) >= XK else r_h(h), h, 'palang') for h in hs]
    m.pasang(Bubut(BAHAN, prof, c=(0, YP, 0), sumbu=(1, 0, 0), sisi=40), 'akar')

    # ---- bagian berayun
    tali = Kawat(BAHAN, 'rantai', .0075, sisi=6)
    besar = Kawat(BAHAN, 'rantai', .011, sisi=10)
    a, b = .042, .019                          # setengah panjang / setengah lebar garis tengah mata rantai
    def mata(c, depan):
        """Mata rantai lonjong (garis tengah) di bidang Y-(X atau Z)."""
        e = np.array([1, 0, 0]) if depan else np.array([0, 0, 1])
        t = np.linspace(0, 2 * np.pi, 25)
        pts = []
        for s in t:      # stadion: dua setengah lingkaran + sisi lurus
            if np.cos(s) >= 0: pts.append(np.array(c) + e * b * np.sin(s) + np.array([0, 1, 0]) * ((a - b) + b * np.cos(s)))
            else: pts.append(np.array(c) + e * b * np.sin(s) + np.array([0, 1, 0]) * (-(a - b) + b * np.cos(s)))
        return np.array(pts)
    A = np.linspace(0, 2 * np.pi, 49)
    y_eye = Y_KURSI + .04 + .028
    for sx in (-1, 1):
        x = sx * XR
        rg = .072                                 # cincin gantungan melingkari palang (sumbu X)
        besar.tambah_jalur(np.stack([np.full_like(A, x), YP + rg * np.cos(A), rg * np.sin(A)], 1), tutup=True)
        y0 = YP - rg - .011 + .0075 + .004        # ujung atas mata rantai pertama di dalam cincin
        y1 = y_eye + .022 - .006                  # ujung bawah mata rantai terakhir di dalam baut mata
        L = y0 - y1; n = int(round((L - 2 * a) / (2 * a - .022))) + 1
        pitch = (L - 2 * a) / (n - 1)
        for i in range(n):
            yc = y0 - a - i * pitch
            tali.tambah_jalur(mata((x, yc, 0), i % 2 == 0), tutup=True)
        # baut mata di atas tempat duduk
        dep = (n - 1) % 2 == 0
        e = np.array([0, 0, 1]) if dep else np.array([1, 0, 0])
        tali.tambah_jalur(np.array([(x, y_eye, 0) + e * .022 * np.sin(s) + np.array([0, .022, 0]) * np.cos(s) for s in A]), tutup=True)
    m.pasang(tali, 'ayunan'); m.pasang(besar, 'ayunan')
    k = Bagian(BAHAN, res=.002, segitiga=1200); k.perhalus = 0
    m.pasang(Superelips(BAHAN, 'kursi', (0, Y_KURSI, 0), (.31, .03, .125), e=.22, nu=96, nv=40), 'ayunan')   # tempat duduk
    for sx in (-1, 1):
        x = sx * XR
        k.tambah(silinder((x, Y_KURSI + .02, 0), (x, y_eye - .02, 0), .009, .003), None, 'rantai', k=.004)       # batang baut
        k.tambah(silinder((x, Y_KURSI + .024, 0), (x, Y_KURSI + .034, 0), .022, .004), None, 'rantai', k=.004)   # ring baut
    m.pasang(k, 'ayunan')
    return m


def klip(m=None):
    def diam(t):     # bergoyang pelan oleh angin
        return gabung({'ayunan': (.06 * np.sin(2 * np.pi * t / 3), 0, 0)})
    def ayun(t):     # bandul: sinus murni, awal = akhir
        return gabung({'ayunan': (.6 * np.sin(2 * np.pi * t / 2.4), 0, 0)})
    return [('Diam', 3.0, diam, True), ('Berayun', 2.4, ayun, True)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'ayunan.glb'), m, klip(m), res=.006, segitiga=16000,
                    info={'nama': 'Ayunan', 'versi': '2.0', 'kategori': 'benda'}))
