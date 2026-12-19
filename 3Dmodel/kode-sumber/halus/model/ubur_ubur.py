"""Ubur-ubur v2.0 (halus): ubur-ubur merah muda berwajah ramah. Lonceng berongga (kubah dengan bibir tepi tergulung) dan empat lengan mulut
yang tebal serta dua belas tentakel berantai, semuanya satu permukaan mulus. Mata, pipi, senyum, bintik, dan pita tepi lonceng berupa cat
(tanpa tonjolan tempelan).
Tulang: akar, lonceng (berdenyut: skala), l0_1..l3_3 (lengan mulut), t0_1..t11_3 (tentakel).
Klip: Diam (melayang, denyut pelan, tentakel meliuk), Berenang (denyut semprot kuat, naik lalu hanyut turun), Berputar (berputar satu kali sambil naik dan tentakel mengembang).
python3 ubur_ubur.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    if os.path.isdir(_p): sys.path.insert(0, _p)
import numpy as np
from scipy.spatial import cKDTree
from halus import *

BAHAN = {'kulit': mat('#f6a6d6', .5), 'tepi': mat('#e0699f', .5), 'terang': mat('#ffd9ee', .5), 'bintik': mat('#fff0f8', .5),
         'lengan': mat('#ffc4e2', .5), 'putih': mat('#ffffff', .35), 'mata': mat('#241822', .2), 'kilau': mat('#ffffff', .25),
         'pipi': mat('#ff9cbd', .6), 'mulut': mat('#a93a62', .6)}


class ModelLokal(Model):
    """Pemecahan segitiga ekstra HANYA di zona kecil (mata, senyum, bintik, pita tepi) supaya batas cat tetap tajam
    tanpa menambah segitiga di tentakel dan badan yang polos."""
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
    pts = np.asarray(pts, float); rads = np.asarray(rads, float)
    tree = cKDTree(pts)
    def fn(P):
        d, i = tree.query(P); return d - rads[i]
    return daerah(fn, pts.min(0) - .1, pts.max(0) + .1)

def cangkang(c_luar, r_luar, y_potong, c_dalam, r_dalam, k):
    """Kubah dengan dasar rata di y_potong dan cekungan di bawahnya (tebal dinding selalu cukup, tanpa ujung setajam pisau)."""
    o = elips(c_luar, r_luar); d = elips(c_dalam, r_dalam)
    return Bentuk(lambda P: smax(smax(o.d(P), y_potong - P[:, 1], k), -d.d(P), k), o.lo, o.hi)


m = ModelLokal('Ubur-ubur', BAHAN)
m.tulang('akar', None, (0, 0, 0))
YB = .62                                                  # poros lonceng (tinggi bibir tepi)
m.tulang('lonceng', 'akar', (0, YB, 0))

# ---- lengan mulut (4) dan tentakel (12): titik tengah rantai
NL, NT = 4, 10
THL = np.radians(45 + 90 * np.arange(NL))
THT = np.radians(18 + 36 * np.arange(NT))
RL = [.05, .044, .036, .026]
RT = [.022, .018, .0145, .0095]
def pts_lengan(i):
    u = np.array([np.sin(THL[i]), 0, np.cos(THL[i])]); tg = np.array([np.cos(THL[i]), 0, -np.sin(THL[i])])
    rs = [.04, .1, .12, .105]; ys = [.86, .6, .4, .22]
    return [u * r + tg * (.025 if i % 2 else -.025) * k + np.array([0, y, 0]) for k, (r, y) in enumerate(zip(rs, ys))]
def pts_tentakel(i):
    u = np.array([np.sin(THT[i]), 0, np.cos(THT[i])]); tg = np.array([np.cos(THT[i]), 0, -np.sin(THT[i])])
    sw = 1 if i % 2 else -1; var = .06 * np.sin(i * 1.7)
    rs = [.275, .33, .345, .32]; ys = [.55, .42, .25, .09 + var * .4]
    return [u * r + tg * sw * .03 * (k / 4.0) ** 1.5 + np.array([0, y, 0]) for k, (r, y) in enumerate(zip(rs, ys))]
LENGAN = [pts_lengan(i) for i in range(NL)]
TENT = [pts_tentakel(i) for i in range(NT)]
KER = {}
for pref, N_, TH_, PP in (('l', NL, THL, LENGAN), ('t', NT, THT, TENT)):
    for i in range(N_):
        for j in range(3):
            nm = '%s%d_%d' % (pref, i, j + 1)
            m.tulang(nm, 'lonceng' if j == 0 else '%s%d_%d' % (pref, i, j), tuple(PP[i][j]))
            KER[nm] = np.stack([[np.cos(TH_[i]), 0, -np.sin(TH_[i])], [0, 1, 0], [np.sin(TH_[i]), 0, np.cos(TH_[i])]], 1)

# ---- lonceng: kubah berongga + bibir tepi tergulung
RO = np.array([.4, .27, .4]); CO = np.array([0, .74, 0])
RD = np.array([.235, .15, .235]); CD = np.array([0, .62, 0])
m.tambah(cangkang(CO, RO, .545, CD, RD, .025), 'lonceng', 'kulit', k=.03, lentur=.1)
m.tambah(torus((0, .565, 0), .272, .046), 'lonceng', 'kulit', k=.03, lentur=.08)
def spline(P, n=4):
    """Kurva Catmull-Rom melalui titik P; n sampel per ruas -> daftar (titik, u 0..1)."""
    P = [np.asarray(p, float) for p in P]; ext = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for s_ in range(len(P) - 1):
        p0, p1, p2, p3 = ext[s_], ext[s_ + 1], ext[s_ + 2], ext[s_ + 3]
        for q in range(n + (1 if s_ == len(P) - 2 else 0)):
            u = q / n
            out.append((.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3), (s_ + u) / (len(P) - 1)))
    return out
def rantai_bentuk(pref, i, P, R, bahan, k_awal, k_sambung, lentur):
    """Satu bentuk per tulang: gabungan tepat (min) dari kapsul-kapsul kurva, tanpa tonjolan di sambungan."""
    sp_ = spline(P, 4); nb = len(P) - 1
    kel = {}
    for q in range(len(sp_) - 1):
        (a, ua), (b, ub) = sp_[q], sp_[q + 1]
        ra = np.interp(ua * nb, range(len(R)), R); rb = np.interp(ub * nb, range(len(R)), R)
        j = min(int((ua + ub) / 2 * nb), nb - 1)
        kel.setdefault(j, []).append(kapsul(a, b, ra, rb))
    for j, caps in kel.items():
        def fn(X, caps=caps): return np.min([c.d(X) for c in caps], 0)
        bt = Bentuk(fn, np.min([c.lo for c in caps], 0), np.max([c.hi for c in caps], 0))
        m.tambah(bt, '%s%d_%d' % (pref, i, j + 1), bahan, k=k_awal if j == 0 else k_sambung, lentur=lentur)
for i in range(NL): rantai_bentuk('l', i, LENGAN[i], RL, 'lengan', .04, .005, .06)
for i in range(NT): rantai_bentuk('t', i, TENT[i], RT, 'kulit', .03, .004, .045)

# ---- cat: bintik, pita tepi, mata, pipi, senyum
rng = np.random.default_rng(5)
sp, sr = [], []
tries = 0
while len(sp) < 16 and tries < 6000:
    tries += 1
    v = rng.normal(size=3); v /= np.linalg.norm(v)
    if v[1] < .25 or v[2] > .5: continue
    p = CO + RO * v; r = rng.uniform(.022, .04)
    if all(np.linalg.norm(p - q) > r + rr + .04 for q, rr in zip(sp, sr)):
        sp.append(p); sr.append(r)
m.cat(bintik(sp, sr), 'bintik')
EYE = {}
for s in (-1, 1):
    E = np.array([s * .13, .83, .31]); n = np.array([s * .35, .1, .93]); n /= np.linalg.norm(n)
    for _ in range(12):
        d = m.sdf(E[None])[0]; E = E - m.normal(E[None])[0] * d
    n = m.normal(E[None])[0]; EYE[s] = (E, n)
    R = sumbu(n, (0, 1, 0)); up = R[:, 2]
    m.cat(elips(E, (.048, .062, .05), R), 'putih')
    m.cat(elips(E + n * .008, (.036, .048, .04), R), 'mata')
    d2 = n + up * .35 + np.array([-s * .25, 0, 0]); d2 /= np.linalg.norm(d2)
    m.cat(elips(E + d2 * .02, (.012, .012, .02)), 'kilau')
    Pk = np.array([s * .2, .74, .29])
    for _ in range(12):
        d = m.sdf(Pk[None])[0]; Pk = Pk - m.normal(Pk[None])[0] * d
    m.cat(elips(Pk, (.03, .019, .03), sumbu(m.normal(Pk[None])[0], (0, 1, 0))), 'pipi')
def pada(x, y):
    zs = np.linspace(.6, .05, 500)
    d = m.sdf(np.stack([np.full_like(zs, x), np.full_like(zs, y), zs], 1))
    z = zs[int(np.argmax(d < 0))]
    return np.array([x, y, z - .004])
sm = [pada(x, .715 + .035 * (x / .06) ** 2) for x in np.linspace(-.06, .06, 9)]
m.cat(tabung_jalur(sm, .0085), 'mulut')

m.zona = [(EYE[-1][0], .12), (EYE[1][0], .12), (np.array([0, .7, .36]), .13), (np.array([-.2, .74, .29]), .07), (np.array([.2, .74, .29]), .07)]
m.zona += [(p, r + .03) for p, r in zip(sp, sr)]
m.perhalus = 2; m.sisi_maks = None


# ---- klip
def pulsa(t, D, tunda=0.0, puncak=.35):
    """Denyut lonceng 0..1: mengerut cepat (puncak*D) lalu mengembang pelan, periodik."""
    return kunci(t - tunda, [(0, 0), (puncak * D, 1), (D, 0)], loop=D)

def skala_lonceng(p, amp):
    return {'lonceng': (1 - amp * p, 1 + .85 * amp * p, 1 - amp * p)}

def rantai(t, D, p_tunda, amp, melambai=1.0, flare=0.0, kuat=0.0):
    """Offset sudut tentakel/lengan: meliuk berantai + terseret denyut. flare > 0: mengembang keluar."""
    o = {}
    for pref, N_, TH_ in (('l', NL, THL), ('t', NT, THT)):
        for i in range(N_):
            for j in range(1, 4):
                nm = '%s%d_%d' % (pref, i, j)
                ph = -1.0 * j + (1.7 * i if pref == 't' else 2.3 * i)
                lag = p_tunda(.06 * j)
                ay = amp * melambai * (.4 + .12 * j)
                o[nm] = (-(flare * (.3 if pref == 'l' else 1.0) * (.09 + .04 * j)) + (.05 + .035 * j) * kuat * (lag - .35) * -1.0 + ay * gel(t, D, 1, ph) * .5,
                         .05 * j * melambai * gel(t, D, 1, ph + 1.1) * (.6 if pref == 't' else 1.0), ay * .5 * gel(t, D, 1, ph + 2.1))
    return o

def klip():
    D0 = 4.0
    def diam(t):
        p = .5 + .5 * gel(t, D0, 1, -np.pi / 2)
        o = rantai(t, D0, lambda tu: .5 + .5 * gel(t - tu, D0, 1, -np.pi / 2), .1, 1.0)
        o['akar'] = (0, .03 * gel(t, D0, 1, .6), 0, 0, .02 * (1 + gel(t, D0, 1, -np.pi / 2)), 0)
        off = gabung(o, kerangka=KER)
        return skala_tulang(off, skala_lonceng(p, .05))
    D1 = 2.2
    def berenang(t):
        p = pulsa(t, D1, 0, .33)
        o = rantai(t, D1, lambda tu: pulsa(t, D1, tu, .33), .06, .5, 0.0, 1.0)
        for nm in list(o):
            a = o[nm]; o[nm] = (a[0] + .08 * (nm[0] == 't') * p, a[1], a[2])
        o['akar'] = (.04 * (pulsa(t, D1, .12) - .4), 0, 0, 0, .13 * kunci(t, [(0, 0), (.75, 1), (D1, 0)], loop=D1), 0)
        o['lonceng'] = (-.03 * p, 0, 0)
        off = gabung(o, kerangka=KER)
        return skala_tulang(off, skala_lonceng(p, .16))
    D2 = 5.5
    def putar(t):
        e = amplop(t, D2, .9, .9)
        base = diam(t * D0 / D2)
        o = rantai(t, D2, lambda tu: .5 + .5 * gel(t - tu, 1.1, 1, 0), .06, .5, 1.0 * e, 0.0)
        for nm in list(o): o[nm] = tuple(e * v for v in o[nm])
        ry = 2 * np.pi * ss(t / D2)
        o['akar'] = (0, ry, 0, 0, .14 * e, 0)
        p = .5 + .5 * gel(t, 1.1, 1, -np.pi / 2)
        off = gabung(o, kerangka=KER)
        off = skala_tulang(off, skala_lonceng(p * e, .1))
        out = {}
        for k in set(base) | set(off):
            out[k] = (off[k] if k in off else np.eye(4)) @ (base[k] if k in base else np.eye(4)) if k != 'akar' else (off['akar'] @ base['akar'])
        return out
    return [('Diam', D0, diam, True), ('Berenang', D1, berenang, True), ('Berputar', D2, putar, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    print(tulis_glb(os.path.join(out, 'ubur_ubur.glb'), m, klip(), res=.005, segitiga=15000,
                    info={'nama': 'Ubur-ubur', 'versi': '2.0', 'kategori': 'hewan'}))
