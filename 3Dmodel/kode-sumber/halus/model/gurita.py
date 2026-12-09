"""Gurita v2.0 (halus): gurita jingga dengan kepala bulat berbintik, dua mata besar, senyum kecil dan delapan lengan berantai
yang ujungnya melengkung ke atas dengan bulatan penghisap pucat. Kepala, selaput dasar dan lengan satu permukaan mulus.
Mata, senyum, bintik, penghisap berupa cat (tanpa tonjolan tempelan).
Tulang: akar, badan, mantel, a0_1..a7_4 (delapan lengan x empat ruas, a0 = depan-kiri, a6 = kanan terangkat saat melambai).
Klip: Diam (bernapas, lengan meliuk pelan), Merayap (lengan bergantian melangkah di dasar laut), Berenang (denyut semprot, lengan merapat),
Melambai (satu lengan kanan terangkat dan melambai).
python3 gurita.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
import numpy as np
from scipy.spatial import cKDTree
from halus import *

BAHAN = {'kulit': mat('#e4603a', .5), 'bintik': mat('#c23d25', .55), 'terang': mat('#fbdcbd', .5), 'putih': mat('#fff7e6', .35),
         'iris': mat('#f2b73f', .35), 'mata': mat('#120c0c', .2), 'kilau': mat('#ffffff', .25), 'mulut': mat('#8a2415', .6)}


class ModelLokal(Model):
    """Pemecahan segitiga ekstra HANYA di zona kecil (mata, senyum, bintik, penghisap) supaya batas cat tetap tajam
    tanpa menambah segitiga di lengan dan badan yang polos."""
    zona = []
    def _perhalus_batas(s, V, F, N, res=.008):
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c in s.cat_list:
            dc = c['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        dz = np.zeros(len(F), bool)
        for (pc, rz) in s.zona: dz |= np.linalg.norm(C - pc, axis=1) < rz
        near &= (L > res * .45) & dz
        return s._pecah(V, F, N, near)


def bintik(pts, rads):
    """Banyak bulatan cat sekaligus: jarak ke bulatan terdekat (negatif = dicat)."""
    pts = np.asarray(pts, float); rads = np.asarray(rads, float)
    tree = cKDTree(pts)
    def fn(P):
        d, i = tree.query(P); return d - rads[i]
    return daerah(fn, pts.min(0) - .1, pts.max(0) + .1)


m = ModelLokal('Gurita', BAHAN)
m.tulang('akar', None, (0, 0, 0))
m.tulang('badan', 'akar', (0, .3, 0))
m.tulang('mantel', 'badan', (0, .5, -.05))

# ---- delapan lengan: titik tengah P0..P4 (jari-jari makin kecil, ujung melengkung ke atas)
NA = 8
TH = np.radians(22.5 + 45 * np.arange(NA))
CURL = [.10, .30, .22, .34, .26, .30, .20, .11]
SWIRL = [1, -1, 1, 1, -1, 1, -1, -1]
RA = [.085, .066, .05, .034, .013]
def titik_lengan(i):
    u = np.array([np.sin(TH[i]), 0, np.cos(TH[i])]); tg = np.array([np.cos(TH[i]), 0, -np.sin(TH[i])]); c = CURL[i]
    pts = []
    for r, y0 in zip([.12, .31, .52, .71, .87], [.2, .1, None, None, None]):
        y = y0 if y0 is not None else .058 + c * ((r - .34) / .55) ** 2
        pts.append(u * r + tg * SWIRL[i] * .17 * ((r - .12) / .75) ** 1.6 + np.array([0, y, 0]))
    return pts
LENGAN = [titik_lengan(i) for i in range(NA)]
KER = {}
for i in range(NA):
    P = LENGAN[i]
    for j in range(4):
        nm = 'a%d_%d' % (i, j + 1)
        m.tulang(nm, 'badan' if j == 0 else 'a%d_%d' % (i, j), tuple(P[j]))
        KER[nm] = np.stack([[np.cos(TH[i]), 0, -np.sin(TH[i])], [0, 1, 0], [np.sin(TH[i]), 0, np.cos(TH[i])]], 1)

# ---- kepala dan selaput dasar (lengan bertemu di sini)
m.tambah(elips((0, .52, -.05), (.27, .3, .28)), 'mantel', 'kulit', k=.1, lentur=.12)                  # mantel (kepala atas)
m.tambah(elips((0, .35, .03), (.25, .17, .25)), 'badan', 'kulit', k=.14, lentur=.12)                    # kepala bawah
m.tambah(elips((0, .2, 0), (.2, .075, .2)), 'badan', 'kulit', k=.13, lentur=.1)                     # selaput dasar
EYE = {}
for s in (-1, 1):
    E = np.array([s * .155, .45, .17]); d = np.array([s * .55, .1, .83]); d /= np.linalg.norm(d)
    EYE[s] = (E, d)
    m.tambah(elips(E, (.076, .076, .076)), 'badan', 'kulit', k=.04, lentur=.05)                        # tonjolan mata
for i in range(NA):
    P = LENGAN[i]
    for j in range(4):
        m.tambah(kapsul(P[j], P[j + 1], RA[j], RA[j + 1]), 'a%d_%d' % (i, j + 1), 'kulit', k=.03 if j else .05, lentur=.085 if j < 3 else .07)
m.kurang(kotak((0, -.2, 0), (6, .4, 6), .001), k=.01)

# ---- cat: bintik mantel, penghisap di ujung lengan, mata, senyum
rng = np.random.default_rng(11)
Cm, Rm = np.array([0, .52, -.05]), np.array([.27, .3, .28])
sp, sr = [], []
tries = 0
while len(sp) < 15 and tries < 4000:
    tries += 1
    v = rng.normal(size=3); v /= np.linalg.norm(v)
    if v[1] < .1 or v[2] > .55: continue                       # hanya atas, samping, belakang (bukan wajah)
    p = Cm + Rm * v; r = rng.uniform(.017, .034)
    if all(np.linalg.norm(p - q) > r + rr + .035 for q, rr in zip(sp, sr)):
        sp.append(p + v * 0.0); sr.append(r)
m.cat(bintik(sp, sr), 'bintik')
sc, sw = [], []
for i in range(NA):
    P = LENGAN[i]
    for (a, b, f, r) in ((2, 3, .5, .016), (3, 3, 0, .015), (3, 4, .5, .012), (3, 4, .88, .0085)):
        pc = P[a] + (P[b] - P[a]) * f if a != b else P[a]
        ra = np.interp(a + (b - a) * f, range(5), RA)
        sc.append(pc + np.array([0, .8 * ra, 0])); sw.append(r)
m.cat(bintik(sc, sw), 'terang')
for s in (-1, 1):
    E, d = EYE[s]; R = sumbu(d, (0, 1, 0)); up = R[:, 2]
    m.cat(elips(E + d * .03, (.063, .05, .063), R), 'putih')
    m.cat(elips(E + d * .045, (.044, .045, .044), R), 'iris')
    m.cat(elips(E + d * .062, (.031, .03, .012), R), 'mata')
    d2 = d + up * .3; d2 /= np.linalg.norm(d2)
    m.cat(elips(E + d2 * .074, (.0075, .0075, .0075)), 'kilau')
# senyum kecil di bawah di antara mata
def pada(x, y):
    zs = np.linspace(.5, .05, 450)
    d = m.sdf(np.stack([np.full_like(zs, x), np.full_like(zs, y), zs], 1))
    z = zs[int(np.argmax(d < 0))]
    return np.array([x, y, z - .003])
sm = [pada(x, .305 + .03 * (x / .07) ** 2) for x in np.linspace(-.07, .07, 9)]
m.cat(tabung_jalur(sm, .0095), 'mulut')

m.zona = [(EYE[-1][0], .13), (EYE[1][0], .13), (np.array([0, .31, .25]), .12), (np.array([0, .55, -.05]), .36)]
m.zona += [(c, .045) for c in sc]
m.perhalus = 2; m.sisi_maks = None


# ---- klip
def lengan_kunci(fn):
    """fn(i, j) -> (rx, ry, rz) untuk ruas j (1..4) lengan i; mengembalikan kamus offset mentah."""
    return {'a%d_%d' % (i, j): fn(i, j) for i in range(NA) for j in range(1, 5)}

def diam(t, D=5.0):
    def f(i, j):
        ph = -.9 * j + .8 * i
        return (-(.10 + .06 * j) * (.55 + .45 * gel(t, D, 1, ph)), .07 * j * gel(t, D, 1, ph + 1.3), 0)
    o = lengan_kunci(f)
    o['badan'] = (.012 * gel(t, D, 1, .5), 0, 0, 0, .008 * gel(t, D, 2, 0), 0)
    o['mantel'] = (.04 * gel(t, D, 1, 1.0), .03 * gel(t, D, 1, 2.0), .03 * gel(t, D, 1, .2))
    return o

def merayap(t, D=2.0):
    def f(i, j):
        tp = 2 * np.pi * (t / D + i / 8.0)
        angkat = lembut_pos(np.sin(tp - .15 * j), .25)
        return (-(.3 if j == 1 else .17) * angkat, .22 * np.sin(TH[i]) * np.cos(tp - .15 * j) * (1.0 if j > 1 else .5), 0)
    o = lengan_kunci(f)
    o['badan'] = (.07 + .02 * gel(t, D, 2, 1), .04 * gel(t, D), .03 * gel(t, D, 2), 0, .012 * gel(t, D, 2, .5), 0)
    o['mantel'] = (.1 + .05 * gel(t, D, 2, 2.2), .06 * gel(t, D, 1, 1), .05 * gel(t, D, 1, .5))
    return gabung(o, kerangka=KER)

def denyut(t, D, tunda=0.0):
    return kunci(t - tunda, [(0, 0), (.55, 1), (D, 0)], loop=D)

def berenang(t, D=1.8):
    p0 = denyut(t, D)
    def f(i, j):
        p = denyut(t, D, .07 * j)
        return ((.3 + .06 * j) + .16 * p, .05 * j * gel(t, D, 1, i * .8) * p, 0)
    o = lengan_kunci(f)
    o['akar'] = (.72 + .06 * p0, 0, 0, 0, .5 + .1 * p0, .0)
    o['mantel'] = (-.12 * p0, 0, 0)
    return gabung(o, kerangka=KER)

def melambai(t, D=4.5):
    e = amplop(t, D, .9, .9); ee = ss((t - .8) / .4) * ss((D - 1.0 - t) / .4)
    LIFT = {1: .32, 2: .5, 3: .5, 4: .4}
    def f(i, j):
        return (-LIFT[j] * e + .3 * gel(t, .9, 1, -.9 * j) * ee, .05 * gel(t, .9, 1, -.9 * j + 1.5) * ee, 0) if i == 6 else (0, 0, 0)
    o = lengan_kunci(f)
    d = gabung(diam(t * 5.0 / D), kerangka=KER)
    out = gabung(o, kerangka=KER)
    extra = gabung({'badan': (0, 0, -.06 * e), 'mantel': (0, .1 * e, .08 * e)})
    return gabung_mat(d, out, extra)

def gabung_mat(*ds):
    """Kalikan beberapa kamus offset-matriks (urutan: yang pertama paling luar)."""
    hasil = {}
    for dd in ds:
        for k, M in dd.items(): hasil[k] = hasil[k] @ M if k in hasil else M
    return hasil

def klip():
    return [('Diam', 5.0, lambda t: gabung(diam(t), kerangka=KER), True), ('Merayap', 2.0, merayap, True),
            ('Berenang', 1.8, berenang, True), ('Melambai', 4.5, melambai, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    print(tulis_glb(os.path.join(out, 'gurita.glb'), m, klip(), res=.0065, segitiga=19000,
                    info={'nama': 'Gurita', 'versi': '2.0', 'kategori': 'hewan'}))
