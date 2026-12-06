"""Bunga v2.0 (halus): bunga merah muda bertangkai hijau dengan dua daun.
Tangkai, kelopak hijau (sepal) dan putik kuning adalah satu permukaan mulus yang melentur di
tulang batang; 10 mahkota bunga (dua warna merah muda bergantian) berupa lembar tipis dua sisi
yang meruncing dan sedikit mangkuk, masing-masing bertumpu pada tulangnya sendiri di tepi putik
(berengsel di pangkalnya, jadi bisa menguncup dan mekar). Kepala bunga menunduk ke depan (+Z).
Tulang lama tetap: akar, batang_1, batang_2, kepala_bunga, kelopak_1-10, daun_kanan, daun_kiri.
Klip: Diam, Angin, Mekar.  python3 bunga.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan, kurva_buka, pita_mesh

BAHAN = {'batang': mat('#4f8f3a', .6), 'daun': mat('#58a83e', .55), 'kelopak': mat('#ff6fa6', .45),
         'kelopak_dalam': mat('#ff9cc4', .45), 'putik': mat('#ffd23a', .6), 'kelopak_hijau': mat('#3d7a2c', .6)}
for _b in ('daun', 'kelopak', 'kelopak_dalam'): BAHAN[_b]['dua_sisi'] = True
NK = 10
HC = np.array([0, .4, .03])            # pusat kepala bunga
RH = rotx(np.radians(30))              # kepala menunduk 30 derajat ke depan
NA = RH @ np.array([0, 1, 0])          # sumbu kepala bunga
R_ENGSEL = .017                        # jari-jari engsel mahkota (tepi putik)


def arah_kelopak(i):
    a = 2 * np.pi * i / NK + np.pi / 2           # kelopak_1 menghadap depan
    r = RH @ np.array([np.cos(a), 0, np.sin(a)])
    return r, np.cross(r, NA)                     # arah keluar, sumbu engsel


def buat():
    m = ModelTumbuhan('Bunga', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('batang_1', 'akar', (0, 0, 0))
    m.tulang('batang_2', 'batang_1', (0, .2, 0))
    m.tulang('kepala_bunga', 'batang_2', tuple(HC))
    for i in range(NK):
        r, _ = arah_kelopak(i)
        m.tulang('kelopak_%d' % (i + 1), 'kepala_bunga', tuple(HC + r * R_ENGSEL + NA * .002))
    m.tulang('daun_kanan', 'batang_1', (0, .1, 0))
    m.tulang('daun_kiri', 'batang_1', (0, .15, 0))

    # tangkai: kurva lembut yang sedikit condong ke depan, menyatu dengan kelopak hijau
    top = HC - NA * .012
    P = kurva_buka([(0, -.01, 0), (0, .1, 0), (.002, .2, .004), (0, .31, .014), tuple(top)], 6)
    for j in range(len(P) - 1):
        y = (P[j][1] + P[j + 1][1]) / 2
        tl = 'batang_1' if y < .2 else ('batang_2' if y < .38 else 'kepala_bunga')
        r0 = .0058 - .0012 * P[j][1] / .4; r1 = .0058 - .0012 * P[j + 1][1] / .4
        m.tambah(kapsul(P[j], P[j + 1], r0, r1), tl, 'batang', k=0, lentur=.035)
    m.kurang(kotak((0, -.1, 0), (1, .2, 1), .001), k=.002)
    # kelopak hijau (sepal) berbentuk mangkuk di bawah kepala bunga
    m.tambah(elips(HC - NA * .007, (.017, .011, .017), RH), 'kepala_bunga', 'kelopak_hijau', k=.008, lentur=.01)
    # putik: cakram kuning yang sedikit cembung, dilebur ke kelopak hijau
    m.tambah(elips(HC + NA * .002, (.02, .0075, .02), RH), 'kepala_bunga', 'putik', k=.004, lentur=.01, prioritas=.002)

    # mahkota bunga: lembar tipis meruncing, sedikit mangkuk, berengsel di tepi putik
    for i in range(NK):
        r, ax = arah_kelopak(i); b = 'kelopak_%d' % (i + 1)
        up = NA * (.0016 if i % 2 else 0)        # kelopak berselang sedikit lebih tinggi (tidak saling tembus)
        base = HC + up
        ctrl = [base + r * .011, base + r * .024 + NA * .002, base + r * .045 + NA * .007,
                base + r * .064 + NA * .011, base + r * .074 + NA * .014]
        V, F, Nn, u = pita_mesh(ctrl, [.004, .0095, .0118, .0085, .0006], ax, lekuk=-.18, n=10, nx=7)
        m.tambah_mesh(V, F, Nn, 'kelopak' if i % 2 == 0 else 'kelopak_dalam', b)

    # daun: lembar meruncing yang melengkung ke atas, pangkal menempel di tangkai
    for b, y0, sx in (('daun_kanan', .1, -1), ('daun_kiri', .15, 1)):
        o = np.array([sx, 0, .15]); o /= np.linalg.norm(o); c = np.array([0, y0, 0])
        ctrl = [c + o * .002, c + o * .012 + (0, .004, 0), c + o * .038 + (0, .016, 0), c + o * .066 + (0, .036, 0), c + o * .084 + (0, .06, 0)]
        side = np.cross(o, (0, 1, 0)); side /= np.linalg.norm(side)
        V, F, Nn, u = pita_mesh(ctrl, [.0018, .0075, .0125, .009, .0006], side, lekuk=.25, n=10, nx=7)
        m.tambah_mesh(V, F, Nn, 'daun', b)
    m.perhalus = 0
    return m


def kuncup(f):
    """Offset mahkota: f = 0 mekar penuh, 1 menguncup (dilipat ke atas di engselnya)."""
    out = {}
    for i in range(NK):
        _, ax = arah_kelopak(i)
        out['kelopak_%d' % (i + 1)] = AA(ax, np.radians(68) * f)
    return out


def klip():
    def diam(t, D=3.0):
        o = {'batang_2': (.03 * gel(t, D, 1), 0, .018 * gel(t, D, 1, .8)),
             'kepala_bunga': (.04 * gel(t, D, 1, .5), 0, 0),
             'daun_kanan': (0, 0, .08 * gel(t, D, 1)), 'daun_kiri': (0, 0, -.07 * gel(t, D, 1, .6))}
        return gabung(o)

    def angin(t, D=1.5):
        o = {'batang_1': (0, 0, -.05 + .045 * gel(t, D, 1, .3)),
             'batang_2': (.02 * gel(t, D, 1, 1.5), 0, -.09 + .06 * gel(t, D, 1, -.4)),
             'kepala_bunga': (.03 * gel(t, D, 1, 1), .06 * gel(t, D, 1, -1), .07 * gel(t, D, 1, -1.3)),
             'daun_kanan': (0, 0, .12 * gel(t, D, 1, -.8)), 'daun_kiri': (0, 0, .1 * gel(t, D, 1, -1.6))}
        out = gabung(o)
        for i in range(NK):                       # mahkota bergetar halus tertiup angin
            _, ax = arah_kelopak(i)
            out['kelopak_%d' % (i + 1)] = AA(ax, .07 * gel(t, D, 2, i * .9))
        return out

    def mekar(t, D=3.0):
        f = 1 - ss(t / 2.4)                       # menguncup -> mekar, berhenti lembut di pose Diam
        o = {'kepala_bunga': (np.radians(19) * f, 0, 0), 'batang_2': (-.03 * f, 0, 0)}
        out = gabung(o); out.update(kuncup(f))
        return out
    return [('Diam', 3.0, diam, True), ('Angin', 1.5, angin, True), ('Mekar', 3.0, mekar, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'bunga.glb'), m, klip(), res=.0011, segitiga=7000,
                    info={'nama': 'Bunga', 'versi': '2.0', 'kategori': 'tanaman'}))
