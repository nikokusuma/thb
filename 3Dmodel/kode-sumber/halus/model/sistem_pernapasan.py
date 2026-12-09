"""Sistem pernapasan v2.0 (halus) - media belajar IPA.
Saluran napas (rongga hidung - faring - laring - trakea bercincin - bronkus) = satu permukaan SDF halus.
Paru-paru = 5 lobus halus (3 kanan, 2 kiri) yang dipisah celah fisura rapi, masing-masing pada tulang lobusnya
(klip Buka/Tutup memisahkannya). Bronkiolus bercabang lembut dengan gugus alveolus di ujungnya, diafragma kubah ganda,
tubuh transparan, dan butir oksigen / karbon dioksida yang muncul-hilang dengan skala halus.
Nama bahan = nama bagian (label aplikasi Belajar 3D), nama tulang dan klip sama dengan model lama (v1.4.0):
Bernapas, Aliran_Udara, Buka, Tutup.
python3 sistem_pernapasan.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

A = np.array
BAHAN = {
    'paru_kanan_atas': mat('#f4a3ae', .5, a=.62), 'paru_kanan_tengah': mat('#ee8f9c', .5, a=.62),
    'paru_kanan_bawah': mat('#e67a8a', .5, a=.62), 'paru_kiri_atas': mat('#f4a3ae', .5, a=.62),
    'paru_kiri_bawah': mat('#e67a8a', .5, a=.62), 'tubuh': mat('#f6c7a8', .6, a=.13),
    'rongga_hidung': mat('#e46f7f', .5, a=.55), 'faring': mat('#de6577', .5, a=.55), 'laring': mat('#cfd8dc', .45, a=.6),
    'trakea': mat('#dfe6ea', .45, a=.55), 'bronkus': mat('#c9d6dd', .45, a=.6), 'bronkiolus': mat('#9fb9c7', .5),
    'alveolus': mat('#d94f6b', .45), 'diafragma': mat('#b4533b', .6), 'oksigen': mat('#0a5cff', .35),
    'karbon_dioksida': mat('#7e22ce', .35)}
SISI = (('kanan', -1), ('kiri', 1))
POS_PARU = {'kanan': A([-.05, .325, 0.]), 'kiri': A([.055, .32, 0.])}
POS_BUTIR = A([0, .68, .11])
NB = 10

# ---------------------------------------------------------------- bantu
def cull(b, m=.012):
    """Bentuk yang hanya dihitung di dekat kotaknya (cepat untuk banyak bentuk kecil)."""
    lo, hi = b.lo - m, b.hi + m
    def fn(P):
        q = np.maximum(lo - P, P - hi); out = np.linalg.norm(np.maximum(q, 0), axis=1) + m
        ins = (q <= 0).all(1)
        if ins.any(): out[ins] = b.fn(P[ins])
        return out
    return Bentuk(fn, b.lo, b.hi)

def jalur(titik, r0, r1=None, k=0.0):
    """Rantai kapsul dengan jari-jari berubah lembut r0 -> r1 (k > 0: sambungan dilebur halus)."""
    r1 = r0 if r1 is None else r1; n = len(titik) - 1
    rs = [r0 + (r1 - r0) * i / n for i in range(n + 1)]
    bs = [cull(kapsul(titik[i], titik[i + 1], rs[i], rs[i + 1])) for i in range(n)]
    def fn(P):
        u = bs[0].d(P)
        for b in bs[1:]: u = smin(u, b.d(P), k) if k > 0 else np.minimum(u, b.d(P))
        return u
    return Bentuk(fn, np.min([b.lo for b in bs], 0), np.max([b.hi for b in bs], 0))

def potong(b, fn_luar, k=.004):
    """Irisan halus: bentuk b dibatasi daerah fn_luar(P) <= 0."""
    return Bentuk(lambda P: smax(b.d(P), fn_luar(P), k), b.lo, b.hi)

def kubah():
    """Diafragma: dua kubah (kanan sedikit lebih tinggi) yang dilebur, alas datar."""
    a = elips((-.055, .141, -.005), (.112, .06, .102)); b = elips((.058, .137, -.005), (.108, .056, .1))
    bawah = elips((0, .075, -.005), (.24, .072, .16))                  # alas cekung (bukan bidang datar)
    return Bentuk(lambda P: smax(smin(a.d(P), b.d(P), .03), -bawah.d(P), .01), (-.17, .12, -.11), (.17, .21, .1))

KUBAH = kubah()

def paru(s):
    """SDF satu paru-paru: puncak meruncing, sisi tengah rata, alas cekung mengikuti diafragma."""
    cx = s * .097
    e1 = elips((cx, .262, -.004), (.047, .086, .078)); e2 = elips((cx + s * .002, .335, -.012), (.036, .078, .056))
    tengah = .051 if s < 0 else .051
    takik = elips((.045, .245, .048), (.034, .05, .04))
    def fn(P):
        u = smin(e1.d(P), e2.d(P), .045)
        u = smax(u, tengah - s * P[:, 0], .012)                        # sisi tengah (mediastinum) rata
        u = smax(u, -(KUBAH.d(P) - .006), .012)                         # alas cekung di atas diafragma
        if s > 0: u = smax(u, -takik.d(P), .012)                        # takik jantung paru kiri
        return u
    return Bentuk(fn, (cx - .05, .17, -.09), (cx + .05, .42, .08))

def bidang(n, p0):
    n = A(n, float); n /= np.linalg.norm(n); p0 = A(p0, float)
    return lambda P: (P - p0) @ n

CELAH = .0016
FIS_MIRING = {'kanan': bidang((0, .78, .62), (0, .29, 0)), 'kiri': bidang((0, .78, .62), (0, .285, 0))}
FIS_DATAR = bidang((0, 1, 0), (0, .30, 0))

def lobus(sn, nama):
    s = dict(SISI)[sn]; P0 = paru(s); mi = FIS_MIRING[sn]
    if nama == 'bawah': luar = lambda P: mi(P) + CELAH
    elif sn == 'kiri':  luar = lambda P: CELAH - mi(P)
    elif nama == 'atas': luar = lambda P: np.maximum(CELAH - mi(P), CELAH - FIS_DATAR(P))
    else:               luar = lambda P: np.maximum(CELAH - mi(P), FIS_DATAR(P) + CELAH)
    return potong(P0, luar, .0035)

# ---------------------------------------------------------------- pohon bronkiolus
UJUNG = {}     # sisi -> daftar (jalur titik dari hilus, titik ujung)
def pohon(sn):
    s = dict(SISI)[sn]; rng = np.random.default_rng(7 if s < 0 else 11)
    P0 = paru(s)
    hilus = A([s * .062, .318, .002]) if s < 0 else A([s * .06, .305, 0.])
    tabung, gugus, ujung = [], [], []
    def dalam(p): return P0.d(p[None])[0]
    def cabang(p, arah, L, r, lvl, jejak):
        arah = arah / np.linalg.norm(arah)
        pusat = A([s * .098, .29, -.006])
        for _ in range(10):                                  # belokkan ke tengah paru bila hampir keluar
            q = p + arah * L
            if dalam(q) < -.009: break
            ke = pusat - p; ke /= np.linalg.norm(ke)
            arah = arah * .65 + ke * .35; arah /= np.linalg.norm(arah); L *= .93
        tabung.append(cull(kapsul(p, q, r, r * .82), .006))
        if lvl == 0:
            ujung.append((jejak + [q], q))
            c = q + arah * .005
            gugus.append(cull(elips(c, (.0045, .0045, .0045)), .006))
            for k in range(6):                              # gugus alveolus (anggur)
                a = 2 * np.pi * k / 6 + rng.uniform(-.3, .3)
                b1 = np.cross(arah, (0, 0, 1) if abs(arah[2]) < .9 else (1, 0, 0)); b1 /= np.linalg.norm(b1)
                b2 = np.cross(arah, b1)
                cc = c + (np.cos(a) * b1 + np.sin(a) * b2) * .0054 + arah * rng.uniform(-.002, .0025)
                gugus.append(cull(elips(cc, (.0037, .0037, .0037)), .006))
            return
        sumbu_ = np.cross(arah, (0, 0, 1)); sumbu_ = sumbu_ / (np.linalg.norm(sumbu_) + 1e-9)
        for sgn in (-1, 1):
            ang = sgn * rng.uniform(.5, .75); tw = rng.uniform(0, np.pi) if lvl < 3 else rng.uniform(-.6, .6)
            ax = AA(arah, tw)[:3, :3] @ sumbu_
            d2 = AA(ax, ang)[:3, :3] @ arah
            cabang(q, d2, L * .74, r * .8, lvl - 1, jejak + [q])
    utama = ([(-.3, 1, .05), (-1, -.1, .6), (-.5, -.8, -.45), (-.6, -.5, .35)] if s < 0 else [(.3, 1, .05), (.6, -.6, -.5), (.7, -.4, .25)])
    for a in utama:
        a = A(a, float); a[0] = abs(a[0]) * s
        cabang(hilus, a, .036, .0046, 3, [hilus])
    UJUNG[sn] = ujung
    return tabung, gugus

# ---------------------------------------------------------------- model
m = Model('Sistem pernapasan', BAHAN)
m.tulang('akar', None, (0, 0, 0))
m.tulang('dada', 'akar', (0, .25, 0))
m.tulang('saluran', 'akar', (0, .5, 0))
m.tulang('diafragma', 'akar', (0, .155, 0))
m.tulang('paru_kanan', 'akar', POS_PARU['kanan']); m.tulang('paru_kiri', 'akar', POS_PARU['kiri'])
for n in ('atas', 'tengah', 'bawah'): m.tulang('paru_kanan_' + n, 'paru_kanan', POS_PARU['kanan'])
for n in ('atas', 'bawah'): m.tulang('paru_kiri_' + n, 'paru_kiri', POS_PARU['kiri'])
BUTIR = ['oksigen_%02d' % (i + 1) for i in range(NB)] + ['karbon_dioksida_%02d' % (i + 1) for i in range(NB)]
for n in BUTIR: m.tulang(n, 'akar', POS_BUTIR)
m.skala_awal = {n: .001 for n in BUTIR}

# saluran napas: satu permukaan halus
def zt(y): return .003 + .005 * (.51 - y) / .145                     # trakea sedikit condong ke depan di bawah
m.tambah(jalur([(0, .683, .104), (0, .698, .075), (0, .702, .035), (0, .696, -.004), (0, .684, -.028), (0, .664, -.04)], .0115, .0135, .008),
         'saluran', 'rongga_hidung', k=.006, lentur=.01)
m.tambah(elips((0, .696, .03), (.0135, .019, .042)), 'saluran', 'rongga_hidung', k=.008, lentur=.01)
m.tambah(kapsul((0, .664, -.04), (0, .58, -.031), .0155, .015), 'saluran', 'faring', k=.006, lentur=.01)
m.tambah(kapsul((0, .58, -.022), (0, .51, zt(.51)), .019, .0152), 'saluran', 'laring', k=.008, lentur=.01)
m.tambah(elips((0, .553, -.002), (.0175, .019, .013)), 'saluran', 'laring', k=.006, lentur=.01)      # jakun
m.tambah(kapsul((0, .51, zt(.51)), (0, .366, zt(.366)), .0142), 'saluran', 'trakea', k=.004, lentur=.01)
Rx = np.eye(3)
for y in np.arange(.378, .502, .0105):                                 # cincin tulang rawan
    m.tambah(cull(torus((0, y, zt(y)), .0142, .0022)), 'saluran', 'trakea', k=.0025, lentur=.01)
C = A([0, .362, zt(.362)])
m.tambah(jalur([C, (-.032, .344, .005), (-.066, .317, .002)], .0118, .0094, .004), 'saluran', 'bronkus', k=.005, lentur=.01)
m.tambah(jalur([C, (.03, .348, .005), (.062, .304, .0)], .0112, .0088, .004), 'saluran', 'bronkus', k=.005, lentur=.01)

def bag(res, seg, ph=1):
    b = Bagian(BAHAN, res=res, segitiga=seg); b.perhalus = ph; return b

# tubuh transparan (dada ikut mengembang)
tb = bag(.0045, 1600, 0)
tb.tambah(kerucut_elips(.5, 0, (.166, .098), (.137, .093), .03, c=(0, -.005)), None, 'tubuh', k=.03)
tb.tambah(kapsul((-.135, .487, -.004), (.135, .487, -.004), .052), None, 'tubuh', k=.04)
tb.tambah(kapsul((0, .5, -.006), (0, .665, -.006), .05), None, 'tubuh', k=.03)
tb.tambah(elips((0, .735, 0), (.082, .091, .092)), None, 'tubuh', k=.03)
for s in (-1, 1): tb.tambah(elips((s * .083, .728, -.006), (.012, .022, .014)), None, 'tubuh', k=.01)
tb.tambah(elips((0, .7, .087), (.011, .021, .018)), None, 'tubuh', k=.012)
m.pasang(tb, 'dada')

# lobus paru-paru
for sn, s in SISI:
    for nama in (('atas', 'tengah', 'bawah') if s < 0 else ('atas', 'bawah')):
        b = bag(.0024, 1500, 0); b.tambah(lobus(sn, nama), None, 'paru_%s_%s' % (sn, nama), k=.004)
        m.pasang(b, 'paru_%s_%s' % (sn, nama))
    tab, gug = pohon(sn)
    b = bag(.0014, 4000, 1)
    for t_ in tab: b.tambah(t_, None, 'bronkiolus', k=.003)
    for g_ in gug: b.tambah(g_, None, 'alveolus', k=.0015)
    m.pasang(b, 'paru_' + sn)

df = bag(.0022, 2400, 0); df.tambah(KUBAH, None, 'diafragma', k=.01); m.pasang(df, 'diafragma')

for n in BUTIR:
    b = bag(.0012, 240, 0); b.tambah(elips(POS_BUTIR, .0072), None, 'oksigen' if n.startswith('oks') else 'karbon_dioksida', k=.001)
    m.pasang(b, n)

# ---------------------------------------------------------------- klip
def napas(b):
    o = gabung({'diafragma': (0, 0, 0, 0, -.022 * b, 0)})
    return skala_tulang(o, {'dada': (1 + .022 * b, 1, 1 + .04 * b), 'paru_kanan': (1 + .07 * b, 1 + .1 * b, 1 + .06 * b),
                            'paru_kiri': (1 + .07 * b, 1 + .1 * b, 1 + .06 * b), 'diafragma': (1, 1 - .45 * b, 1)})

def tarik(t, D): return (1 - np.cos(2 * np.pi * t / D)) / 2           # 0 -> 1 (tarik napas) -> 0, loop mulus

def sembunyi(o, kecuali=()):
    return skala_tulang(o, {n: .001 for n in BUTIR if n not in kecuali})

def bernapas(D=4.0):
    return ('Bernapas', D, lambda t: sembunyi(napas(tarik(t, D))), True)

JALAN_ATAS = [POS_BUTIR, (0, .69, .095), (0, .699, .07), (0, .702, .035), (0, .696, -.004), (0, .684, -.028), (0, .66, -.038),
              (0, .61, -.033), (0, .56, -.016), (0, .51, zt(.51)), (0, .44, zt(.44)), (0, .372, zt(.372))]
def jalur_butir(sn, i):
    s = dict(SISI)[sn]
    br = [(s * .031, .346, .005), (s * .064, .312, .001)]
    jj, q = UJUNG[sn][i % len(UJUNG[sn])]
    return [A(p, float) for p in JALAN_ATAS] + [A(p, float) for p in br] + [A(p, float) for p in jj[1:]]

def kurva(titik):
    """Kurva Catmull-Rom berparameter panjang busur 0..1."""
    T = np.array(titik); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))]; L /= L[-1]
    keys = [list(zip(L, T[:, k])) for k in range(3)]
    return lambda u: A([kunci(float(np.clip(u, 0, 1)), keys[k]) for k in range(3)])

KURVA = {}
for i in range(NB):
    KURVA['oksigen_%02d' % (i + 1)] = kurva(jalur_butir('kanan' if i % 2 == 0 else 'kiri', i // 2 * 3 + (i % 2)))
    KURVA['karbon_dioksida_%02d' % (i + 1)] = kurva(jalur_butir('kiri' if i % 2 == 0 else 'kanan', i // 2 * 3 + 1 + (i % 2))[::-1] + [A((0, .676, .135))])

def aliran(D=6.0, lama=1.35):
    jad = {('oksigen_%02d' % (i + 1)): .12 + i * .17 for i in range(NB)}
    jad.update({('karbon_dioksida_%02d' % (i + 1)): 3.05 + i * .16 for i in range(NB)})
    def fn(t):
        o = napas(tarik(t, D)); tampil = []
        for n, t0 in jad.items():
            tau = (t - t0) / lama
            if 0 < tau:
                u = min(tau, 1); u = .5 * u + .5 * ss(u)                                   # mulai & berhenti lembut
                p = KURVA[n](u) - POS_BUTIR
                o[n] = O(0, 0, 0, tuple(p))
                sk = .001 + .999 * ss(tau / .12) * ss((1 - tau) / .16) if tau < 1 else .001
                skala_tulang(o, {n: sk}); tampil.append(n)
        return sembunyi(o, tampil)
    return ('Aliran_Udara', D, fn, True)

BUKA = {'paru_kanan_atas': (-.06, .045, .03), 'paru_kanan_tengah': (-.07, -.005, .07), 'paru_kanan_bawah': (-.06, -.04, -.05),
        'paru_kiri_atas': (.065, .045, .045), 'paru_kiri_bawah': (.065, -.04, -.05)}
def buka_pose(u):
    e = ss(u); return sembunyi(gabung({k: (0, 0, 0, v[0] * e, v[1] * e, v[2] * e) for k, v in BUKA.items()}))

def buka(D=2.5): return ('Buka', D, lambda t: buka_pose(t / D), False)
def tutup(D=2.5): return ('Tutup', D, lambda t: buka_pose(1 - t / D), False)


if __name__ == '__main__':
    out = os.path.join(sys.argv[1] if len(sys.argv) > 1 else '.', 'sistem_pernapasan.glb')
    print(tulis_glb(out, m, [bernapas(), aliran(), buka(), tutup()], res=.0015, segitiga=6500, fps=24,
                    info={'nama': 'Sistem pernapasan', 'versi': '2.0', 'kategori': 'pelajaran'}))
