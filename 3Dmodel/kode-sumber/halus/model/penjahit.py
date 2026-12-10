"""Penjahit v2.0 (halus): penjahit perempuan berambut dikuncir, blus oranye-kuning bermanset krem, celemek krem berkantong (cat),
rok panjang hijau tua berpita motif di ujung, sepatu pantofel. Gunting kain (dua bilah, bilah atas membuka-menutup) di tangan kanan,
sepotong kain bertitik krem menggantung dari tangan kiri (selalu menjuntai lurus ke bawah), bantalan jarum di pergelangan kiri, pita ukur kuning di leher.
Tulang: 18 tulang standar + gunting_b (bilah atas), kain. Klip: Diam, Jalan, Menggunting (kain dipotong empat kali), Memamerkan (mengangkat kain).
python3 penjahit.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut tetap tajam
    saat dilihat dari dekat) tanpa menambah segitiga di badan."""
    pusat = None; radius = .2; lanjut = 2
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl <= s.lanjut: return super()._perhalus_batas(V, F, N, res)
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c in s.cat_list:
            dc = c['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        near &= (L > res * .5) & (np.linalg.norm(C - s.pusat, axis=1) < s.radius)
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#e3b08a', 'rambut': '#2c1a12', 'atas': '#e08a2b', 'atas2': '#fbefd2', 'bawah': '#1f5c5a', 'sepatu': '#4a2a22',
           'celemek': '#f6ecd6', 'celemek2': '#d9c9a4', 'motif': '#f2d78a', 'motif2': '#c4883a', 'kain': '#2f8fa8', 'titik': '#fbf4e0',
           'gagang': '#d73a30', 'baja': '#b4bcc6', 'logam': '#8f98a3', 'pita': '#f4c92c', 'tanda': '#2b2b30', 'bantal': '#c9362e', 'bantal2': '#8e2620',
           'ikat': '#d73a30'},
          {'sepatu': .4, 'rambut': .65, 'baja': .25, 'logam': .35, 'gagang': .45, 'bantal': .8, 'kain': .85, 'pita': .55, 'celemek': .8, 'celemek2': .85})
m = ModelWajah('Penjahit', B)
c = tubuh(m, dict(tinggi_total=1.6, lengan='pendek', bawah='rok', rok_bawah=.42, rok_lebar=1.04, rambut='kuncir', bahu_lebar=.93, perut=.95))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
yb_ = m.rok['y_bawah']
ROK = kerucut_elips(1.05 * k, yb_, (.152 * k, .106 * k), (.25 * k, .19 * k), .03 * k)
m.tambah(ROK, 'pinggul', 'bawah', k=.008, lentur=.06, prioritas=.016)
m.rok['prim'] = len(m.tambah_list) - 1            # rok yang lebih lebar ini yang ikut paha
for _t in m.tambah_list:                            # prioritas warna rok kecil: tidak ada cincin rok di kaki bawah ujung rok
    if _t['pr'] in (.012, .016): _t['pr'] = .004
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 0; m.perhalus = 2; m.sisi_maks = .055
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .058 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# ---- blus: leher bulat (cat kulit), kerah krem, manset lengan krem
m.cat(elips(P(0, 1.44, .075), np.array([.07, .1, .12]) * k), 'kulit')
for sn in ('kanan', 'kiri'):
    sh_, el_, wr_, d_, d2_ = c['arah_lengan'][sn]
    m.cat(kapsul(sh_ + (el_ - sh_) * .5, sh_ + (el_ - sh_) * .64, .066 * k), 'atas2')       # manset lengan pendek
# ---- celemek krem: bagian dada sempit, bagian pinggang ke bawah lebar; tali pinggang, kantong besar (hanya sisi depan)
def celemek(Q):
    depan = .018 * k - Q[:, 2]                                                           # z > .018k
    bawah_ = np.maximum.reduce([np.abs(Q[:, 0]) - .13 * k, yb_ - .05 * k - Q[:, 1], Q[:, 1] - 1.05 * k, depan])
    dada = np.maximum.reduce([np.abs(Q[:, 0]) - .078 * k, 1.03 * k - Q[:, 1], Q[:, 1] - 1.3 * k, depan])
    return np.minimum(np.maximum(bawah_, ROK.d(Q) - .005 * k), dada)
m.cat(daerah(celemek, P(-.3, .1, -.1), P(.3, 1.4, .4)), 'celemek')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 1] - 1.045 * k) - .02 * k, np.abs(Q[:, 0]) - .2 * k]), P(-.4, 1.0, -.4), P(.4, 1.09, .4)), 'celemek2')   # tali pinggang
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - .085 * k, np.abs(Q[:, 1] - .78 * k) - .06 * k, .06 * k - Q[:, 2]]), P(-.2, .6, 0), P(.2, .95, .4)), 'celemek2')   # kantong
# ---- ujung rok: pita motif krem dan garis tipis
m.cat(daerah(lambda Q: np.maximum.reduce([Q[:, 1] - (yb_ + .1 * k), ROK.d(Q) - .005 * k, (yb_ + .004 * k) - Q[:, 1]]), P(-.4, 0, -.4), P(.4, 1.0, .4)), 'motif')
# ---- kaki di bawah ujung rok: kulit (tanpa sisa warna rok)
m.cat(daerah(lambda Q: np.maximum(Q[:, 1] - (yb_ - .003 * k), .2 * k - Q[:, 1]), P(-.4, -.1, -.4), P(.4, 1.0, .4)), 'kulit')
# ---- sepatu
m.cat(daerah(lambda Q: Q[:, 1] - .05 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
# ---- ikat rambut (kuncir): cincin merah di pangkal
m.cat(elips(H(0, .045, -.13), np.array([.05, .04, .045]) * kh), 'ikat')
# ---- gunting kain di tangan kanan
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
n_ = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n_, d2); zf *= np.sign(zf[2])
G = wr + d2 * .075 * k
w = zf * .94 - np.array([0, 1, 0]) * .34 - n_ * .02; w /= np.linalg.norm(w)
n2 = n_ - (n_ @ w) * w; n2 /= np.linalg.norm(n2)
h2 = np.cross(n2, w); h2 /= np.linalg.norm(h2)
Rb = np.stack([n2, w, h2], 1)
Rt = sumbu(n2, w)                                       # cincin gagang: sumbu = n2
Pv = G + w * .07 * k                                     # poros gunting
m.tulang('gunting_b', 'tangan_kanan', Pv)
def bilah(sg):
    b = Bagian(B, res=.0016, segitiga=1100); b.perhalus = 0
    o = n2 * sg * .0032 * k
    b.tambah(elips(Pv + w * .15 * k + o, np.array([.0034, .16, .0165]) * k, Rb), None, 'baja', k=.002)       # bilah
    RR = Pv - w * .09 * k + h2 * (.035 * k if sg < 0 else -.035 * k) + o
    b.tambah(kapsul(Pv + o, RR, .0095 * k, .0085 * k), None, 'gagang', k=.003)                              # gagang
    b.tambah(torus(RR - w * .024 * k, .025 * k, .0068 * k, Rt), None, 'gagang', k=.003)                          # cincin jari
    b.tambah(silinder(Pv + o - n2 * .004 * k, Pv + o + n2 * .004 * k, .0095 * k, .002 * k), None, 'logam', k=.002)    # baut poros
    return b
m.pasang(bilah(-1), 'tangan_kanan')
m.pasang(bilah(1), 'gunting_b')

# ---- kain di tangan kiri: menjuntai dari genggaman, bidang YZ; tulang 'kain' dibuat selalu tegak
sh2, el2, wr2, dL, d2L = c['arah_lengan']['kiri']
nL = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zL = np.cross(nL, d2L); zL *= np.sign(zL[2])
aL = d2L / np.linalg.norm(d2L)
G2 = wr2 + aL * .06 * k
m.tulang('kain', 'tangan_kiri', G2)
kc = G2 + np.array([.05, -.17, 0]) * k
class KainPlat(Bagian):
    """Kain = plat datar bergaris dengan mesh buatan sendiri (garis tajam, hanya puluhan segitiga)."""
    def __init__(s, mats, pusat, tebal, tinggi, lebar, baris):
        super().__init__(mats); s.pusat, s.tebal, s.tinggi, s.lebar, s.baris = pusat, tebal, tinggi, lebar, baris
        s.idx = {k: i for i, k in enumerate(mats)}
    def mesh(s, res=None, segitiga=None):
        V = []; F = []; N = []; lab = []
        def quad(p, n, mt):
            b = len(V); V.extend(p); N.extend([n] * 4)
            a = np.cross(p[1] - p[0], p[2] - p[0]); tri = [(0, 1, 2), (0, 2, 3)] if a @ n > 0 else [(0, 2, 1), (0, 3, 2)]
            for t in tri: F.append([b + t[0], b + t[1], b + t[2]]); lab.append(s.idx[mt])
        cx, cy, cz = s.pusat; hx, hz = s.tebal / 2, s.lebar / 2
        ys = [cy + s.tinggi / 2]; mats_ = []
        for (h, mt) in s.baris: ys.append(ys[-1] - h); mats_.append(mt)
        for sg in (-1, 1):                                              # muka depan (+x) dan belakang (-x)
            for i, mt in enumerate(mats_):
                x = cx + sg * hx; n = np.array([sg, 0., 0.])
                quad([np.array([x, ys[i], cz - hz]), np.array([x, ys[i], cz + hz]), np.array([x, ys[i + 1], cz + hz]), np.array([x, ys[i + 1], cz - hz])], n, mt)
        yt, yb = ys[0], ys[-1]
        quad([np.array([cx - hx, yt, cz - hz]), np.array([cx + hx, yt, cz - hz]), np.array([cx + hx, yt, cz + hz]), np.array([cx - hx, yt, cz + hz])], np.array([0., 1, 0]), mats_[0])
        quad([np.array([cx - hx, yb, cz - hz]), np.array([cx + hx, yb, cz - hz]), np.array([cx + hx, yb, cz + hz]), np.array([cx - hx, yb, cz + hz])], np.array([0., -1, 0]), mats_[-1])
        for sg in (-1, 1):                                              # tepi depan/belakang (z)
            for i, mt in enumerate(mats_):
                z = cz + sg * hz; n = np.array([0., 0, sg])
                quad([np.array([cx - hx, ys[i], z]), np.array([cx + hx, ys[i], z]), np.array([cx + hx, ys[i + 1], z]), np.array([cx - hx, ys[i + 1], z])], n, mt)
        return np.array(V), np.array(F, np.int64), np.array(N), np.array(lab)

baris = [(.03 * k, 'celemek2')]
for i in range(3): baris += [(.046 * k, 'kain'), (.046 * k, 'titik')]
baris += [(.046 * k, 'kain')]
kb = KainPlat(B, kc, .012 * k, sum(h for h, _ in baris), .26 * k, baris)
m.pasang(kb, 'kain')

# ---- bantalan jarum di pergelangan kiri
bj = Bagian(B, res=.0022, segitiga=900); bj.perhalus = 0
cb = wr2 - aL * .012 * k - nL * .034 * k
bj.tambah(elips(cb, np.array([.026, .02, .03]) * k, np.stack([nL, aL, zL], 1)), None, 'bantal', k=.004)
bj.tambah(torus(wr2 - aL * .012 * k, .05 * k, .0065 * k, sumbu(aL, nL)), None, 'bantal2', k=.003)
bj.cat(daerah(lambda Q: np.abs((Q - cb) @ zL) - .003 * k, cb - 1, cb + 1), 'bantal2')
m.pasang(bj, 'tangan_kiri')

# ---- pita ukur kuning di leher: dua helai menjuntai di dada (kaki pita menempel ke permukaan)
jal = np.array([(.1, 1.47, .0), (.07, 1.47, -.06), (0, 1.47, -.085), (-.07, 1.47, -.06), (-.1, 1.47, .0), (-.1, 1.43, .08), (-.085, 1.35, .12),
                (-.085, 1.22, .135), (-.085, 1.1, .14)]) * k
jal2 = np.array([(.1, 1.47, .0), (.1, 1.43, .08), (.085, 1.35, .12), (.085, 1.2, .14), (.085, 1.07, .15)]) * k
pt = Bagian(B, res=.0016, segitiga=1800); pt.perhalus = 0
for pth in (jal, jal2):
    pp = pth.copy()
    for _ in range(14):
        dd = m.sdf(pp); pp = pp - m.normal(pp) * (dd - (.0085 * k + .003 * k))[:, None]
    pt.tambah(tabung_jalur(list(pp), .0085 * k), None, 'pita', k=.003)
    pt.tambah(elips(pp[-1] + np.array([0, -.012, 0]) * k, np.array([.012, .02, .008]) * k), None, 'gagang', k=.003)
m.pasang(pt, 'badan')


# ---- klip
def tegak(off):
    """Kain selalu menjuntai lurus ke bawah (pendulum), sedikit berayun; putaran tangan kiri dibatalkan."""
    W = m.fk(off); W0 = m.W0()
    A = W['tangan_kiri'] @ inv(W0['tangan_kiri'])
    M = np.eye(4); M[:3, :3] = A[:3, :3].T
    off = dict(off); off['kain'] = M
    return off

def dgn_kain(klipp, ayun=lambda t: 0.0, muter=lambda t: 0.0):
    nm, D, fn, lp = klipp
    def f(t):
        off = dict(fn(t)); W = m.fk(off); W0 = m.W0()
        A = W['tangan_kiri'] @ inv(W0['tangan_kiri'])
        M = np.eye(4); M[:3, :3] = A[:3, :3].T @ roty(muter(t)) @ rotz(ayun(t)) @ rotx(.5 * ayun(t))
        off['kain'] = M
        return off
    return (nm, D, f, lp)

def dgn_gunting(klipp, buka=lambda t: 0.1):
    nm, D, fn, lp = klipp
    def f(t):
        off = dict(fn(t)); off['gunting_b'] = AA(n2, buka(t)); return off
    return (nm, D, f, lp)

def menggunting(D=6.6):
    pdk = lambda v: [(0, 0), (1.0, v), (D - 1.0, v), (D, 0)]
    pot = lambda a_, b_: [(0, 0), (1.0, a_)] + [(1.5 + .9 * i + (.3 if j else 0), (b_ if j else a_)) for i in range(4) for j in (0, 1)] + [(D - 1.0, a_), (D, 0)]
    base = aksi(c, 'Menggunting', D, {
        'lengan_atas_kiri': {'rx': pdk(-.78), 'rz': pdk(-.42)},
        'lengan_bawah_kiri': {'rx': pdk(-.9)},
        'lengan_atas_kanan': {'rx': pdk(-.3), 'rz': pdk(.5)},
        'lengan_bawah_kanan': {'rx': pot(-.3, -.45)},
        'tangan_kanan': {'rx': pdk(.1)},
        'badan': {'rx': pdk(.14)}, 'kepala': {'rx': pdk(.16), 'ry': [(0, 0), (1.0, 0), (2.5, .1), (4.5, -.08), (D - 1.0, 0), (D, 0)]},
    }, masuk=1.0, keluar=1.0)
    nm, D_, fn, lp = base
    def buka(t):
        e = amplop(t, D, 1.0, 1.0)
        return .1 + e * kunci(t, [(0, 0), (1.2, 0)] + sum([[(1.5 + .9 * i, .55), (1.5 + .9 * i + .45, -.1)] for i in range(4)], []) + [(D - 1.0, 0), (D, 0)])
    return dgn_gunting(dgn_kain(base, lambda t: .03 * gel(t, D / 4), lambda t: 1.3 * amplop(t, D, 1.0, 1.0)), buka)

def memamerkan(D=6.0):
    pdk = lambda v: [(0, 0), (1.2, v), (D - 1.2, v), (D, 0)]
    base = aksi(c, 'Memamerkan', D, {
        'lengan_atas_kiri': {'rx': pdk(-1.0), 'rz': pdk(.4)},
        'lengan_bawah_kiri': {'rx': pdk(-.9)},
        'lengan_atas_kanan': {'rx': pdk(-.2), 'rz': pdk(.15)},
        'lengan_bawah_kanan': {'rx': pdk(-.5)},
        'badan': {'rx': pdk(-.04), 'rz': pdk(-.05)},
        'kepala': {'ry': [(0, 0), (1.2, -.22), (2.6, -.22), (3.4, .1), (D - 1.2, .1), (D, 0)], 'rz': pdk(.08)},
    }, masuk=1.2, keluar=1.2)
    return dgn_gunting(dgn_kain(base, lambda t: amplop(t, D, 1.2, 1.2) * .1 * gel(t, 1.5), lambda t: 1.45 * amplop(t, D, 1.2, 1.2)))

if __name__ == '__main__':
    klip = [dgn_gunting(dgn_kain(diam(c, 3.4), lambda t: .03 * gel(t, 3.4))), dgn_gunting(dgn_kain(jalan(c, 1.05), lambda t: .06 * gel(t, 1.05))),
            menggunting(), memamerkan()]
    print(tulis_glb(os.path.join(sys.argv[1], 'penjahit.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Penjahit', 'versi': '2.0', 'kategori': 'profesi'}))
