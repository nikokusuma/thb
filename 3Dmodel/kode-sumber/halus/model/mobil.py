"""Mobil v2.0 (halus): mobil hatchback biru bergaya kartun (tanpa merek). Bodi bawah dan kabin satu permukaan mulus
(sudut membulat, lekuk roda), lampu, gril, pelat, dan lis roda berupa cat; kaca berupa panel tipis yang mengikuti lengkung bodi. Bagian bergerak kaku dengan poros/engsel:
empat roda (ban + pelek + dop), roda depan berbelok pada tulang kemudi, dan dua pintu depan (engsel di tepi depan,
membuka keluar, mengisi ceruk pintu di bodi sehingga rata saat tertutup).
Tulang (sama dengan model lama): akar, badan, pintu_kanan, pintu_kiri, kemudi_depan_kanan > roda_depan_kanan,
roda_belakang_kanan, kemudi_depan_kiri > roda_depan_kiri, roda_belakang_kiri.
Klip (nama sama dengan model lama): Diam, Jalan, Belok_Kiri, Belok_Kanan, Buka_Pintu.
python3 mobil.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from halus import *
import bus_sekolah
from bus_sekolah import ModelBus      # pemecahan tepi cat yang rapi untuk bidang lebar
bus_sekolah.AGG = 2                   # penyederhanaan lembut: bentuk bodi tetap mulus
import fast_simplification as _fs
_simp_bus = _fs.simplify
def _simp_ulang(V, F, r, **k):
    """Penyederhanaan lembut (agg rendah) diulang sampai target tercapai: bentuk tetap mulus, file tetap ringan."""
    target = max(int(len(F) * (1 - r)), 4)
    for i in range(6):
        if len(F) <= target * 1.05: break
        bus_sekolah.AGG = AGG_AWAL if i == 0 else AGG_LANJUT
        V, F = _simp_bus(np.ascontiguousarray(V, np.float32), np.ascontiguousarray(F, np.int32), 1 - target / len(F), **k)
    bus_sekolah.AGG = 2
    return V, F
AGG_AWAL, AGG_LANJUT = 2, 2

class BagianKaca(Bagian):
    """Panel kaca: bidang hampir datar, boleh disederhanakan lebih kuat (agg 5)."""
    def mesh(s, *a, **k):
        global AGG_AWAL, AGG_LANJUT
        AGG_AWAL, AGG_LANJUT = 3, 4
        try: return super().mesh(*a, **k)
        finally: AGG_AWAL, AGG_LANJUT = 2, 2
_fs.simplify = _simp_ulang

BAHAN = {'cat': mat('#2e80d1', .38), 'kaca': mat('#1b2732', .12, .15), 'ban': mat('#1c1c1f', .85),
         'velg': mat('#c8cbd1', .3, .7), 'krom': mat('#dadce1', .25, .8), 'plastik': mat('#2a2c30', .6),
         'lampu': mat('#fff7da', .25), 'lampu_belakang': mat('#e1252e', .35), 'plat': mat('#17171a', .5),
         'putih': mat('#f2f2ee', .5), 'gelap': mat('#141518', .85), 'interior': mat('#3b3e45', .7), 'amber': mat('#f59a1c', .4)}

RODA_Y, RODA_R, RODA_X, LEBAR_RODA = .32, .32, .78, .22
Z_DEPAN, Z_BELAKANG = 1.22, -1.18
HX = .86                                   # setengah lebar bodi bawah
ENGSEL_Z, ENGSEL_Y = .80, .60


# ---------------------------------------------------------------- bentuk prisma membulat (profil samping di bidang ZY)
def sd_poli(Q, pts):
    """Jarak bertanda ke poligon 2D (Q: n x 2 titik (z, y))."""
    v = np.asarray(pts, float); d = np.full(len(Q), np.inf); s = np.ones(len(Q))
    j = len(v) - 1
    for i in range(len(v)):
        e = v[j] - v[i]; w = Q - v[i]
        h = np.clip((w @ e) / (e @ e), 0, 1)
        b = w - h[:, None] * e; d = np.minimum(d, (b * b).sum(1))
        c1 = Q[:, 1] >= v[i, 1]; c2 = Q[:, 1] < v[j, 1]; c3 = e[0] * w[:, 1] > e[1] * w[:, 0]
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3); s = np.where(flip, -s, s); j = i
    return s * np.sqrt(d)

def ciut(pts, r):
    """Poligon cembung (urutan berlawanan jarum jam) diciutkan r ke dalam."""
    v = np.asarray(pts, float); n = len(v); L = []
    for i in range(n):
        a, b = v[i], v[(i + 1) % n]; e = (b - a) / np.linalg.norm(b - a); nin = np.array([-e[1], e[0]])
        L.append((a + nin * r, e))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = L[i - 1], L[i]
        A = np.array([d1, -d2]).T; t = np.linalg.solve(A, p2 - p1); out.append(p1 + d1 * t[0])
    return np.array(out)

def prisma(pts, hx, r, taper=0.0, y0=0.0):
    """Prisma membulat: profil ZY (cembung), lebar |x| <= hx - taper*(y-y0), semua tepi dibulatkan r."""
    inn = ciut(pts, r); P2 = np.asarray(pts, float)
    def fn(P):
        d2 = sd_poli(P[:, [2, 1]], inn)
        dx = np.abs(P[:, 0]) - (hx - taper * (P[:, 1] - y0) - r)
        q = np.stack([np.maximum(d2, 0), np.maximum(dx, 0)], 1)
        return np.linalg.norm(q, axis=1) + np.minimum(np.maximum(d2, dx), 0) - r
    lo = (-hx - .05, P2[:, 1].min() - .05, P2[:, 0].min() - .05); hi = (hx + .05, P2[:, 1].max() + .05, P2[:, 0].max() + .05)
    return daerah(fn, lo, hi)

def profil(pts, r=0.0):
    """Daerah 2D (profil ZY) tanpa batas X, sudut dibulatkan r."""
    inn = ciut(pts, r) if r > 0 else np.asarray(pts, float)
    return lambda P: sd_poli(P[:, [2, 1]], inn) - r

BAWAH = [(-2.0, .28), (2.03, .28), (2.04, .70), (1.80, .87), (.50, .93), (-2.02, .94)]
KABIN = [(-1.98, .85), (1.05, .85), (.12, 1.46), (-1.86, 1.46)]
KX0, KTAPER = .82, .12 / .61
PINTU = [(-.30, .36), (.80, .36), (.80, .975), (.198, 1.37), (-.30, 1.37)]
JENDELA_PINTU = [(-.25, .99), (.72, .99), (.21, 1.33), (-.25, 1.33)]

bawah = prisma(BAWAH, HX, .12)
kabin = prisma(KABIN, KX0, .08, KTAPER, .85)
K_KABIN = .045
def S_bodi(P): return smin(bawah.d(P), kabin.d(P), K_KABIN)
f_pintu = profil(PINTU, .025)
f_pintu_lebar = profil(PINTU, .025)
def sisi(P, s): return .3 - s * P[:, 0]            # < 0 hanya di sisi s (s = -1 kanan, +1 kiri)


def buat_roda(cx, cz):
    b = Bagian(BAHAN, res=.007, segitiga=1500); b.perhalus = 0
    c = np.array([cx, RODA_Y, cz]); h = LEBAR_RODA / 2; sx = np.sign(cx)
    ax = lambda w0, w1: (c + (sx * w0, 0, 0), c + (sx * w1, 0, 0))
    b.tambah(silinder(*ax(-h, h), RODA_R, .07), None, 'ban', k=.004)
    b.tambah(silinder(*ax(-h + .02, h + .006), .19, .015), None, 'velg', k=.006)
    b.tambah(silinder(*ax(0, h + .022), .06, .018), None, 'krom', k=.006)          # dop + poros
    for i in range(5):                                                                 # lubang pelek (cat, ikut berputar)
        a = 2 * np.pi * i / 5
        q = c + np.array([0, .125 * np.cos(a), .125 * np.sin(a)])
        b.cat(elips(q, (.3, .042, .042)), 'plastik')
    return b


def buat_pintu(s):
    """Pintu kaku: kulit bodi setebal 3 cm di daerah pintu, kaca jendela panel tipis, gagang dicat, engsel di tepi depan."""
    b = Bagian(BAHAN, res=.004, segitiga=5000); b.perhalus = 0
    def fn(P):
        return np.maximum(smax(f_pintu(P) + .004, np.abs(S_bodi(P) + .019) - .016, .008), sisi(P, s))
    kotak_p = ((min(0, s) * 1.0, .3, -.4), (max(0, s) * 1.0, 1.45, .9))
    b.tambah(daerah(fn, *kotak_p), None, 'cat', k=.002)
    fj = profil(JENDELA_PINTU, .03)                                                    # kaca: panel tipis menempel rata
    b.tambah(daerah(lambda P: np.maximum(smax(fj(P), np.abs(S_bodi(P) + .011) - .019, .004), sisi(P, s)), *kotak_p), None, 'kaca', k=.0015)
    b.cat(kotak((s * .84, .80, -.12), (.1, .025, .11), .012), 'krom')                 # gagang pintu
    b.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - .37) - .012, sisi(P, s))), 'plastik')   # lis bawah
    for y in (.52, .80):                                                               # engsel (2 buah)
        hy = np.array([s * (HX - .012), y, ENGSEL_Z - .012])
        b.tambah(silinder(hy - (0, .035, 0), hy + (0, .035, 0), .011, .003), None, 'plastik', k=.004)
    return b


def buat():
    m = ModelBus('Mobil', BAHAN); m.pra = .12
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .6, 0))
    m.tulang('pintu_kanan', 'badan', (-HX, ENGSEL_Y, ENGSEL_Z)); m.tulang('pintu_kiri', 'badan', (HX, ENGSEL_Y, ENGSEL_Z))
    m.tulang('kemudi_depan_kanan', 'akar', (-RODA_X, RODA_Y, Z_DEPAN)); m.tulang('roda_depan_kanan', 'kemudi_depan_kanan', (-RODA_X, RODA_Y, Z_DEPAN))
    m.tulang('roda_belakang_kanan', 'akar', (-RODA_X, RODA_Y, Z_BELAKANG))
    m.tulang('kemudi_depan_kiri', 'akar', (RODA_X, RODA_Y, Z_DEPAN)); m.tulang('roda_depan_kiri', 'kemudi_depan_kiri', (RODA_X, RODA_Y, Z_DEPAN))
    m.tulang('roda_belakang_kiri', 'akar', (RODA_X, RODA_Y, Z_BELAKANG))

    # ---- bodi: bagian bawah + kabin, bemper, spion (satu permukaan)
    m.tambah(bawah, 'badan', 'cat', k=.03, lentur=.1)
    m.tambah(kabin, 'badan', 'cat', k=K_KABIN, lentur=.1)
    m.tambah(kotak((0, .36, 2.03), (1.74, .17, .14), .07), 'badan', 'plastik', k=.02, lentur=.05, prioritas=.004)
    m.tambah(kotak((0, .36, -2.01), (1.74, .17, .14), .07), 'badan', 'plastik', k=.02, lentur=.05, prioritas=.004)
    for s in (-1, 1):
        m.tambah(kapsul((s * .78, .97, .93), (s * .9, 1.0, .90), .016), 'badan', 'cat', k=.015, lentur=.03)
        m.tambah(elips((s * .93, 1.01, .89), (.035, .055, .075)), 'badan', 'cat', k=.015, lentur=.03)
    # lekuk roda
    for x, z in ((-RODA_X, Z_DEPAN), (RODA_X, Z_DEPAN), (-RODA_X, Z_BELAKANG), (RODA_X, Z_BELAKANG)):
        s = np.sign(x)
        m.kurang(silinder((s * .42, RODA_Y, z), (s * 1.2, RODA_Y, z), .40, .02), k=.03)
    # ceruk pintu (pintu kaku mengisinya)
    for s in (-1, 1):
        def ceruk(P, s=s): return np.maximum.reduce([f_pintu(P), -(S_bodi(P) + .036), sisi(P, s)])
        m.kurang(daerah(ceruk, (min(0, s) * 1.0, .3, -.4), (max(0, s) * 1.0, 1.45, .9)), k=.004)
    m.kurang(kotak((0, -.4, 0), (4, .8, 5), .001), k=.004)

    # ---- cat bodi
    for x, z in ((-RODA_X, Z_DEPAN), (RODA_X, Z_DEPAN), (-RODA_X, Z_BELAKANG), (RODA_X, Z_BELAKANG)):
        s = np.sign(x)
        m.cat(silinder((s * .74, RODA_Y, z), (s * 1.2, RODA_Y, z), .45, .005), 'plastik')   # lis roda
        m.cat(silinder((s * .3, RODA_Y, z), (s * 1.2, RODA_Y, z), .405, .005), 'gelap')       # rumah roda
    for s in (-1, 1):
        m.cat(elips((s * .58, .70, 2.0), (.17, .075, .16)), 'lampu')                     # lampu depan
        m.cat(elips((s * .82, .64, 1.95), (.06, .05, .12)), 'amber')            # sein (merah-oranye kecil)
        m.cat(elips((s * .64, .80, -2.02), (.13, .085, .12)), 'lampu_belakang')          # lampu belakang
    m.cat(kotak((0, .56, 2.05), (.8, .12, .12), .04), 'plastik')                         # gril
    for z, y in ((2.1, .36), (-2.04, .60)):                                              # pelat nomor (bingkai putih)
        m.cat(kotak((0, y, z), (.38, .12, .14), .012), 'putih')
        m.cat(kotak((0, y, z), (.35, .093, .16), .008), 'plat')
    m.perhalus = 1

    # ---- kaca: panel tipis yang mengikuti lengkung bodi (Bagian kaku di badan; tepinya tajam, bidang kaca ringan)
    hxk = lambda P: KX0 - KTAPER * (P[:, 1] - .85)
    fq = profil(ciut(KABIN, .075), .03)
    def kulit(P): return np.abs(S_bodi(P) + .011) - .019
    g = BagianKaca(BAHAN, res=.009, segitiga=3000); g.perhalus = 0
    # kaca depan & belakang: sudut membulat (jarak bulat ke batas atas/bawah/samping)
    def kaca_db(P, r=.035):
        u = np.abs(P[:, 0]) - (hxk(P) - .1 - r); v = np.abs(P[:, 1] - 1.18) - (.19 - r)
        q = np.stack([np.maximum(u, 0), np.maximum(v, 0)], 1)
        return smax(np.linalg.norm(q, axis=1) + np.minimum(np.maximum(u, v), 0) - r, kulit(P), .004)
    g.tambah(daerah(kaca_db, (-.8, .95, -2.1), (.8, 1.42, 1.1)), None, 'kaca', k=.0015)
    g.tambah(daerah(lambda P: np.maximum(smax(np.maximum.reduce([fq(P), .99 - P[:, 1], P[:, 2] + .40]), kulit(P), .004), .45 - np.abs(P[:, 0])),
                    (-.9, .95, -2.1), (.9, 1.42, -.3)), None, 'kaca', k=.0015)
    m.pasang(g, 'badan')

    # ---- bagian bergerak (kaku)
    m.pasang(buat_roda(-RODA_X, Z_DEPAN), 'roda_depan_kanan'); m.pasang(buat_roda(RODA_X, Z_DEPAN), 'roda_depan_kiri')
    m.pasang(buat_roda(-RODA_X, Z_BELAKANG), 'roda_belakang_kanan'); m.pasang(buat_roda(RODA_X, Z_BELAKANG), 'roda_belakang_kiri')
    m.pasang(buat_pintu(-1), 'pintu_kanan'); m.pasang(buat_pintu(1), 'pintu_kiri')
    return m


# ---------------------------------------------------------------- animasi
RODA = ['roda_depan_kanan', 'roda_depan_kiri', 'roda_belakang_kanan', 'roda_belakang_kiri']

def getar(t, D, a=.003):
    """Mesin menyala: bodi naik turun dan bergoyang sangat halus (loop D)."""
    return {'badan': (a * .25 * gel(t, D, 6, .7), 0, a * .3 * gel(t, D, 5, 1.3), 0, a * gel(t, D, 2), 0)}

def putar(t, D, putaran):
    return {n: (2 * np.pi * putaran * t / D, 0, 0) for n in RODA}

def diam_(t, D=2.0):
    return gabung(getar(t, D))

def jalan_(t, D=1.0):
    o = {'badan': (.0035 * gel(t, D, 1, .8), 0, .002 * gel(t, D, 2, .3), 0, .007 * gel(t, D, 2), 0)}
    return gabung(o, putar(t, D, 2))

def belok(arah):
    def f(t, D=1.0):
        o = {'badan': (.0035 * gel(t, D, 1, .8), 0, arah * np.radians(2.0), 0, .006 * gel(t, D, 2), 0),
             'kemudi_depan_kanan': (0, arah * np.radians(24), 0), 'kemudi_depan_kiri': (0, arah * np.radians(24), 0)}
        return gabung(o, putar(t, D, 2))
    return f

def buka_pintu_(t, D=3.0):
    a = np.radians(63) * kunci(t, [(0, 0), (.15, 0), (.6, .72), (1.0, 1.03), (1.2, 1.0), (1.95, 1.0), (2.55, .18), (2.75, -.01), (2.9, 0), (D, 0)])
    goyang = .006 * ss((t - 2.72) / .06) * (1 - ss((t - 2.78) / .2))            # bodi bergetar kecil saat pintu menutup
    o = {'pintu_kanan': (0, a, 0), 'pintu_kiri': (0, -a, 0), 'badan': (0, 0, goyang * .5, 0, -goyang * .3, 0)}
    return gabung(o, getar(t, D))

def klip(m=None):
    return [('Diam', 2.0, diam_, True), ('Jalan', 1.0, jalan_, True), ('Belok_Kiri', 1.0, belok(1), True),
            ('Belok_Kanan', 1.0, belok(-1), True), ('Buka_Pintu', 3.0, buka_pintu_, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'mobil.glb'), m, klip(m), res=.014, segitiga=12000,
                    info={'nama': 'Mobil', 'versi': '2.0', 'kategori': 'benda'}))
