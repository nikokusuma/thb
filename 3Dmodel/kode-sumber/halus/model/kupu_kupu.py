"""Kupu-kupu v2.0 (halus): kupu-kupu raja (monarch) - badan hitam (kepala, dada, perut meruncing)
satu permukaan mulus dengan bintik putih dicat, mata besar, 6 kaki ramping, sungut berujung gada,
dan 4 sayap tipis jingga bertepi hitam dengan urat hitam dan bintik putih (semua cat, rata).
Tulang lama tetap: akar, badan, sayap_atas_kanan/kiri, sayap_bawah_kanan/kiri.
Klip: Hinggap (sayap terlipat ke atas lalu membuka-menutup pelan), Terbang (mengepak, melayang naik-turun).
python3 kupu_kupu.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

BAHAN = {'badan': mat('#2b2420', .55), 'sayap': mat('#f08a24', .55), 'tepi': mat('#1c1a18', .6),
         'titik': mat('#f7f1e6', .5), 'sayap_tepi': mat('#1c1a18', .6), 'sayap_titik': mat('#f7f1e6', .5), 'mata': mat('#0d0c0b', .25), 'kilau': mat('#ffffff', .3),
         'kaki': mat('#2a2522', .6)}
for _b in ('sayap', 'sayap_tepi', 'sayap_titik'): BAHAN[_b]['dua_sisi'] = True
SISI = {'kanan': -1, 'kiri': 1}
EPS = 1e-4          # model kecil: normal dihitung dengan langkah kecil


def halus_kecil(obj):
    obj.normal = lambda P, eps=EPS: Model.normal(obj, P, eps)
    return obj


def kurva(titik, n=40):
    """Catmull-Rom tertutup melalui titik kontrol 2D -> poligon rapat (garis tepi mulus)."""
    P = np.asarray(titik, float); out = []
    for i in range(len(P)):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for u in np.linspace(0, 1, n, endpoint=False):
            u2, u3 = u * u, u * u * u
            out.append(.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    return np.array(out)


def jarak2d(Q, poli):
    """Jarak bertanda titik Q (N,2) ke poligon (negatif di dalam)."""
    A = poli; B = np.roll(poli, -1, 0); AB = B - A
    d = np.full(len(Q), np.inf); dalam = np.zeros(len(Q), bool)
    for i in range(0, len(A), 64):
        a, ab = A[i:i + 64], AB[i:i + 64]
        w = Q[:, None, :] - a[None]
        h = np.clip((w * ab[None]).sum(2) / (ab * ab).sum(1)[None], 0, 1)
        d = np.minimum(d, np.linalg.norm(w - h[..., None] * ab[None], axis=2).min(1))
        ya, yb = a[None, :, 1], (a + ab)[None, :, 1]
        sil = ((ya > Q[:, None, 1]) != (yb > Q[:, None, 1]))
        xs = a[None, :, 0] + (Q[:, None, 1] - ya) / np.where(yb - ya == 0, 1e-12, yb - ya) * ab[None, :, 0]
        dalam ^= (sil & (Q[:, None, 0] < xs)).sum(1) % 2 == 1
    return np.where(dalam, -d, d)


class SayapDatar(Bagian):
    """Sayap tipis: satu lembar datar dua sisi (bukan marching cubes), segitiga rata dari
    triangulasi Delaunay di dalam garis tepi; batas cat dipotong rapi (_potong_warna)."""
    def __init__(s, mats, poli, y0, h=.0011):
        super().__init__(mats); s.poli, s.y0, s.h = poli, y0, h; s.ekstra = []
        lo, hi = poli.min(0), poli.max(0)
        s.tambah(kotak(((lo[0] + hi[0]) / 2, y0, (lo[1] + hi[1]) / 2), (hi[0] - lo[0] + .01, .004, hi[1] - lo[1] + .01), .0005), None, 'sayap', k=.0001)
    def mesh(s, res=None, segitiga=None):
        from scipy.spatial import Delaunay
        poli, h = s.poli, s.h
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([poli, poli[:1]]), axis=0), axis=1))]
        tt = np.arange(0, L[-1], h * .8)
        P = np.vstack([poli, poli[:1]])
        tepi = np.stack([np.interp(tt, L, P[:, 0]), np.interp(tt, L, P[:, 1])], 1)
        lo, hi = poli.min(0), poli.max(0)
        hg = h * 2.6      # bidang datar: di tengah segitiga boleh besar, detail dari titik batas
        xs = np.arange(lo[0], hi[0], hg); zs = np.arange(lo[1], hi[1], hg * .866)
        G = np.array([(x + (hg / 2 if j % 2 else 0), z) for j, z in enumerate(zs) for x in xs])
        G = G[jarak2d(G, poli) < -hg * .45]
        # titik halus otomatis di sepanjang semua batas cat (grid rapat, ambil yang labelnya beda tetangga)
        hf = h * 1.0
        fx = np.arange(lo[0], hi[0], hf); fz = np.arange(lo[1], hi[1], hf)
        FX, FZ = np.meshgrid(fx, fz, indexing='ij')
        Lb = s.label(np.c_[FX.ravel(), np.full(FX.size, s.y0), FZ.ravel()]).reshape(FX.shape)
        bd = np.zeros_like(Lb, bool)
        for ax in (0, 1):
            d = np.diff(Lb, axis=ax) != 0
            sl0 = [slice(None)] * 2; sl1 = [slice(None)] * 2; sl0[ax] = slice(0, -1); sl1[ax] = slice(1, None)
            bd[tuple(sl0)] |= d
        s.ekstra = s.ekstra + [np.c_[FX[bd], FZ[bd]]]
        if s.ekstra:   # titik tambahan di batas cat (bintik, urat, pita) -> garis batas rapi
            X = np.vstack(s.ekstra); X = X[jarak2d(X, poli) < -h * .2]
            from scipy.spatial import cKDTree
            X = X[np.unique(np.round(X / (h * .15)).astype(np.int64), axis=0, return_index=True)[1]]
            G = G[cKDTree(X).query(G)[0] > hg * .4]
            G = np.vstack([G, X])
        Q = np.vstack([tepi, G]); tri = Delaunay(Q).simplices
        C = Q[tri].mean(1); tri = tri[jarak2d(C, poli) < 0]
        V = np.c_[Q[:, 0], np.full(len(Q), s.y0), Q[:, 1]]
        F = tri.copy()
        n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        F[n[:, 1] < 0] = F[n[:, 1] < 0][:, ::-1]
        N = np.tile([0., 1., 0.], (len(V), 1))
        V, F, N = s._potong_warna(V, F, N)
        return V, F, N, s.label(V[F].mean(1))


def cincin(c, r, h):
    n = max(8, int(2 * np.pi * r / (h * .55)))
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)]


def garis2(a, b, ra, rb, h):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d /= L
    nrm = np.array((-d[1], d[0])); u = np.linspace(0, 1, max(3, int(L / (h * .8))))[:, None]
    r = ra + (rb - ra) * u; c = a + (b - a) * u
    return np.vstack([c + nrm * r, c - nrm * r, cincin(b, rb, h)])


def geser_dalam(poli, jarak, h):
    t = np.roll(poli, -1, 0) - np.roll(poli, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.c_[-t[:, 1], t[:, 0]]
    if jarak2d(poli[:1] + n[:1] * jarak, poli)[0] > 0: n = -n
    return poli + n * jarak


def daerah2d(poli, lebar=0.0):
    """Daerah cat: di dalam poli (atau pita selebar 'lebar' di tepinya)."""
    if lebar:
        return daerah(lambda P: np.maximum(jarak2d(P[:, [0, 2]], poli), -jarak2d(P[:, [0, 2]], poli) - lebar))
    return daerah(lambda P: jarak2d(P[:, [0, 2]], poli))


Y_SAYAP = .0135
# garis tepi sayap kiri (x positif); sayap kanan dicerminkan
DEPAN = [(.0015, .0055), (.012, .013), (.03, .021), (.048, .029), (.0575, .029), (.056, .02),
         (.047, .004), (.034, -.004), (.018, -.004), (.006, -.001), (.0015, .001)]
BELAKANG = [(.0015, -.0005), (.014, -.001), (.032, -.004), (.047, -.012), (.05, -.022), (.043, -.032),
            (.03, -.037), (.017, -.036), (.008, -.027), (.003, -.014), (.0012, -.006)]
URAT_DEPAN = [((.004, .002), (.05, .025)), ((.006, .0), (.054, .016)), ((.01, -.001), (.046, .006)),
              ((.014, .0), (.034, -.002)), ((.02, .006), (.05, .026)), ((.007, .002), (.021, .0))]
URAT_BELAKANG = [((.004, -.003), (.045, -.014)), ((.004, -.004), (.046, -.025)), ((.004, -.005), (.037, -.033)),
                 ((.004, -.006), (.025, -.035)), ((.004, -.007), (.013, -.031)), ((.02, -.012), (.033, -.022))]


def buat():
    m = halus_kecil(Model('Kupu-kupu', BAHAN))
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', (0, .012, 0))
    for sn, s in SISI.items():
        m.tulang('sayap_atas_' + sn, 'badan', (s * .003, Y_SAYAP, .004))
        m.tulang('sayap_bawah_' + sn, 'badan', (s * .003, Y_SAYAP, -.002))
    # badan: dada berbulu, perut panjang meruncing, kepala bulat
    m.tambah(elips((0, .0125, .0035), (.0033, .0031, .0058)), 'badan', 'badan', k=.0012, lentur=.004)
    m.tambah(kapsul((0, .0122, -.002), (0, .0116, -.026), .0027, .0011), 'badan', 'badan', k=.0015, lentur=.004)
    m.tambah(elips((0, .0128, .0105), (.0027, .0026, .0025)), 'badan', 'badan', k=.0012, lentur=.003)
    for s in (-1, 1):
        m.tambah(elips((s * .0018, .0131, .0112), (.0014, .0016, .0015)), 'badan', 'badan', k=.0006, lentur=.002)
    # 6 kaki ramping: paha keluar-turun, betis ke tanah
    for s in (-1, 1):
        for z0, dz in ((.0075, .006), (.0035, .0005), (-.0002, -.006)):
            a = np.array((s * .0016, .0098, z0)); b = np.array((s * .0075, .0075, z0 + dz * .5)); c = np.array((s * .0105, .0003, z0 + dz))
            m.tambah(kapsul(a, b, .00055, .00045), 'badan', 'kaki', k=.0005, lentur=.002)
            m.tambah(kapsul(b, c, .00045, .00035), 'badan', 'kaki', k=.0003, lentur=.002)
    # bintik putih di dada & kepala (cat), mata hitam mengilap
    for s in (-1, 1):
        for p in ((.0022, .0142, .0075), (.003, .0128, .006), (.0014, .0153, .0045), (.0028, .0115, .0003)):
            m.cat(elips((s * p[0], p[1], p[2]), (.0006, .0006, .0006)), 'titik')
        e = np.array((s * .0026, .0133, .0118))
        m.cat(elips(e, (.0012, .0014, .0013)), 'mata')
        m.cat(elips(e + (s * .0005, .0006, .0006), (.00035, .00035, .00035)), 'kilau')
    m.perhalus = 1
    # sungut berujung gada (bagian kaku pada badan)
    for s in (-1, 1):
        an = halus_kecil(Bagian(BAHAN, res=.00012, segitiga=1600)); an.perhalus = 0
        a = np.array((s * .0009, .0147, .0118)); b = np.array((s * .0032, .0205, .0225)); c = np.array((s * .0052, .0255, .0335))
        an.tambah(kapsul(a, b, .0003, .00026), None, 'tepi', k=.0002)
        an.tambah(kapsul(b, c, .00026, .00024), None, 'tepi', k=.0002)
        an.tambah(elips(c + (s * .0002, .0003, .0007), (.0006, .0006, .0012), sumbu(c - b, (0, 1, 0))), None, 'tepi', k=.0004)
        m.pasang(an, 'badan')
    # sayap: pelat tipis dengan tepi hitam, urat hitam dan bintik putih dicat
    for sn, s in SISI.items():
        for nama, garis, urat, dy in (('atas', DEPAN, URAT_DEPAN, .00045), ('bawah', BELAKANG, URAT_BELAKANG, -.00015)):
            poli = kurva([(s * x, z) for x, z in garis], 24)
            if s < 0: poli = poli[::-1]
            y0 = Y_SAYAP + dy
            sy = SayapDatar(BAHAN, poli, y0)
            for (x0, z0), (x1, z1) in urat:
                dd = np.array((x1 - x0, z1 - z0)); x1, z1 = np.array((x1, z1)) + dd / np.linalg.norm(dd) * .006   # ujung urat masuk ke pita hitam
                sy.cat(kapsul((s * x0, y0, z0), (s * x1, y0, z1), .00045, .0003), 'sayap_tepi')
                sy.ekstra.append(garis2((s * x0, z0), (s * x1, z1), .00045, .0003, sy.h))
            sy.cat(daerah2d(poli, .0034), 'sayap_tepi')
            # bintik putih dua baris di pita tepi
            for (x, z) in poli[::max(1, len(poli) // 18)]:
                c2 = np.array((x, z)); dalam = c2 - np.array((s * .012, .006 if nama == 'atas' else -.015))
                dalam = dalam / np.linalg.norm(dalam)
                if abs(x) < .012: continue
                for j, r in ((.0013, .0007), (.0026, .00055)):
                    p = c2 - dalam * j
                    sy.cat(elips((p[0], y0, p[1]), (r, .002, r)), 'sayap_titik')
                    sy.ekstra.append(cincin(p, r, sy.h))
            if nama == 'atas':   # ujung sayap depan hitam dengan bintik jingga-putih
                sy.cat(daerah(lambda P, s=s, poli=poli: np.maximum(jarak2d(P[:, [0, 2]], poli),
                                                                   np.hypot(P[:, 0] - s * .057, P[:, 2] - .026) - .011)), 'sayap_tepi')
                for (x, z, r) in ((.05, .022, .0011), (.046, .025, .0009), (.053, .017, .0008), (.044, .019, .0007)):
                    sy.cat(elips((s * x, y0, z), (r, .002, r)), 'sayap_titik')
                    sy.ekstra.append(cincin((s * x, z), r, sy.h))
            m.pasang(sy, 'sayap_%s_%s' % (nama, sn))
    return m


def sayap(u):
    """u = sudut angkat sayap (rad, positif = ke atas) -> offset keempat sayap."""
    o = {}
    for sn, s in SISI.items():
        o['sayap_atas_' + sn] = (0, 0, s * u)
        o['sayap_bawah_' + sn] = (0, 0, s * u)
    return o


def hinggap(t, D=4.0):
    u = kunci(t, [(0, 1.42), (.9, 1.42), (1.9, .38), (2.5, .42), (3.3, 1.42), (D, 1.42)], loop=D)
    o = sayap(u)
    o['badan'] = (.02 * gel(t, D, 1), 0, 0)
    return gabung(o)


def terbang(t, D=.4):
    ph = 2 * np.pi * t / D
    u = .5 + .78 * np.sin(ph)                      # kepak: atas-bawah
    o = sayap(u)
    o['badan'] = (-.2 + .05 * np.sin(ph + 1.2), 0, 0)
    o['akar'] = (0, 0, 0, 0, .06 + .005 * np.sin(ph - 1.6), 0)
    g = gabung(o); g['_bebas'] = True
    return g


def klip():
    return [('Hinggap', 4.0, hinggap, True), ('Terbang', .4, terbang, True)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kupu_kupu.glb'), m, klip(), res=.00028, segitiga=3500,
                    info={'nama': 'Kupu-kupu', 'versi': '2.0', 'kategori': 'hewan'}))
