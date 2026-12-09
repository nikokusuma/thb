"""Rangka manusia v2.0 (halus) - media belajar IPA. Setiap tulang dibuat dari bentuk SDF halus (bayangan mulus,
ujung sendi membulat), dipasang kaku pada tulang rig-nya (Bagian), sehingga klip Urai/Satukan memisahkan bagian
rangka dengan rapi tanpa permukaan yang molor. Rongga mata/hidung dan gigi = CAT (tidak ada tonjolan tempelan);
rongga mata & hidung juga sedikit dicekungkan.
Nama bahan = nama bagian rangka (sama dengan model lama, dipakai sebagai label): tengkorak, rahang_bawah,
tulang_belakang, tulang_rusuk, tulang_dada, tulang_selangka, tulang_belikat, tulang_lengan_atas, hasta_pengumpil,
tulang_tangan, tulang_panggul, tulang_paha, tempurung_lutut, tulang_kering_betis, tulang_kaki, rongga, gigi,
tulang_rawan.
Tulang (19, sama dengan model lama): akar, pinggul, paha/betis/kaki x kanan/kiri, badan, kepala, rahang,
bahu/lengan_atas/lengan_bawah/tangan x kanan/kiri.
Klip (nama sama): Diam, Jalan, Lambai, Bicara, Urai, Satukan.
python3 rangka_manusia.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from manusia_halus import pose_jalan

TUL = '#efe4c8'
BAHAN = {n: mat(TUL, .55) for n in (
    'tengkorak', 'rahang_bawah', 'tulang_belakang', 'tulang_rusuk', 'tulang_dada', 'tulang_selangka', 'tulang_belikat',
    'tulang_lengan_atas', 'hasta_pengumpil', 'tulang_tangan', 'tulang_panggul', 'tulang_paha', 'tempurung_lutut',
    'tulang_kering_betis', 'tulang_kaki')}
BAHAN.update({'rongga': mat('#3a2f27', .8), 'gigi': mat('#fffdf3', .3), 'tulang_rawan': mat('#bcdde6', .45)})
SISI = (('kanan', -1), ('kiri', 1))
A = np.array

# ---------------------------------------------------------------- bantu
def cull(b, m=.012):
    """Bentuk yang hanya dihitung di dekat kotaknya (jauh lebih cepat untuk banyak bentuk kecil)."""
    lo, hi = b.lo - m, b.hi + m
    def fn(P):
        q = np.maximum(lo - P, P - hi); out = np.linalg.norm(np.maximum(q, 0), axis=1) + m
        ins = (q <= 0).all(1)
        if ins.any(): out[ins] = b.fn(P[ins])
        return out
    return Bentuk(fn, b.lo, b.hi)

def jalur(titik, r0, r1=None, k=0.0):
    """Rantai kapsul dengan jari-jari berubah lembut r0 -> r1 (k > 0: sambungan antar ruas dilebur halus)."""
    r1 = r0 if r1 is None else r1; n = len(titik) - 1
    rs = [r0 + (r1 - r0) * i / n for i in range(n + 1)]
    bs = [cull(kapsul(titik[i], titik[i + 1], rs[i], rs[i + 1])) for i in range(n)]
    def fn(P):
        if k <= 0: return np.min([b.d(P) for b in bs], 0)
        u = bs[0].d(P)
        for b in bs[1:]: u = smin(u, b.d(P), k)
        return u
    return Bentuk(fn, np.min([b.lo for b in bs], 0), np.max([b.hi for b in bs], 0))

def pelat(a, b, c, tebal):
    """Pelat segitiga bertepi bulat (tulang belikat)."""
    a, b, c = A(a, float), A(b, float), A(c, float)
    ba, cb, ac = b - a, c - b, a - c; nor = np.cross(ba, ac)
    def fn(P):
        pa, pb, pc = P - a, P - b, P - c
        sg = (np.sign(pa @ np.cross(ba, nor)) + np.sign(pb @ np.cross(cb, nor)) + np.sign(pc @ np.cross(ac, nor)))
        def seg(e, p):
            h = np.clip((p @ e) / (e @ e), 0, 1); return np.sum((np.outer(h, e) - p) ** 2, 1)
        d_e = np.minimum(np.minimum(seg(ba, pa), seg(cb, pb)), seg(ac, pc))
        d_f = (pa @ nor) ** 2 / (nor @ nor)
        return np.sqrt(np.where(sg < 2, d_e, d_f)) - tebal
    lo = np.min([a, b, c], 0) - tebal; hi = np.max([a, b, c], 0) + tebal
    return Bentuk(fn, lo, hi)

def bag(res=.002, seg=1500, ph=0):
    b = Bagian(BAHAN, res=res, segitiga=seg); b.perhalus = ph; return b

def tambah(b, bentuk, bahan, k=.004):
    b.tambah(cull(bentuk), None, bahan, k=k)

def zs(y):
    """Garis tengah ruas tulang belakang (lengkung S)."""
    return kunci(y, [(.97, -.055), (1.03, -.042), (1.12, -.05), (1.28, -.07), (1.40, -.062), (1.47, -.048), (1.54, -.038)])

def ruas(b, y, w, h, d, duri=1.0, rawan_atas=None):
    """Satu ruas tulang belakang: badan ruas + taju duri + taju samping (+ cakram tulang rawan di atasnya)."""
    z = zs(y)
    tambah(b, elips((0, y, z), (w, h, d)), 'tulang_belakang', k=.003)
    tambah(b, kapsul((0, y + h * .3, z - d * .8), (0, y - .016 * duri, z - d - .03 * duri), .0055 * min(1, w / .018), .004), 'tulang_belakang', k=.004)
    for s in (-1, 1):
        tambah(b, kapsul((s * w * .4, y + h * .2, z - d * .7), (s * (w + .012), y + h * .4, z - d - .008), .0048 * min(1, w / .018), .0042), 'tulang_belakang', k=.004)
    if rawan_atas:
        tambah(b, elips((0, y + h + rawan_atas, z), (w * .93, rawan_atas * 1.25, d * .93)), 'tulang_rawan', k=.002)

# ---------------------------------------------------------------- rig
m = Model('Rangka manusia', BAHAN)
J = {}
m.tulang('akar', None, (0, 0, 0))
m.tulang('pinggul', 'akar', (0, .94, 0))
for sn, s in SISI:
    J['pangkal', sn] = A([s * .09, .87, 0]); J['lutut', sn] = A([s * .09, .475, .005]); J['tumit', sn] = A([s * .088, .075, -.005])
    m.tulang('paha_' + sn, 'pinggul', J['pangkal', sn])
    m.tulang('betis_' + sn, 'paha_' + sn, J['lutut', sn])
    m.tulang('kaki_' + sn, 'betis_' + sn, J['tumit', sn])
m.tulang('badan', 'pinggul', (0, 1.09, -.02))
m.tulang('kepala', 'badan', (0, 1.46, -.03))
m.tulang('rahang', 'kepala', (0, 1.555, 0))
for sn, s in SISI:
    J['bahu', sn] = A([s * .185, 1.385, -.01]); J['siku', sn] = A([s * .2, 1.0955, -.01]); J['gelang', sn] = A([s * .212, .848, .02])
    m.tulang('bahu_' + sn, 'badan', (s * .03, 1.39, .06))
    m.tulang('lengan_atas_' + sn, 'bahu_' + sn, J['bahu', sn])
    m.tulang('lengan_bawah_' + sn, 'lengan_atas_' + sn, J['siku', sn])
    m.tulang('tangan_' + sn, 'lengan_bawah_' + sn, J['gelang', sn])

# ---------------------------------------------------------------- panggul (permukaan utama, tulang pinggul)
def P(sh, bahan='tulang_panggul', k=.012):
    m.tambah(cull(sh, .03), 'pinggul', bahan, k=k, lentur=.01)
for s in (-1, 1):
    u = A([s * .59, 0, .81]); n_ = A([.81, 0, -s * .59]); R = np.stack([u, [0, 1, 0], n_], 1)
    P(elips((s * .092, .99, -.018), (.068, .066, .007), R))                                    # sayap tulang usus
    P(kapsul((s * .057, 1.03, -.066), (s * .13, 1.045, .03), .007, .008), k=.012)            # krista (tepi atas)
    P(kapsul((s * .07, .95, -.04), (s * .09, .89, -.002), .016, .019), k=.016)               # badan tulang usus -> mangkuk
    P(elips((s * .088, .874, -.002), (.026, .032, .032)), k=.01)                            # mangkuk sendi panggul
    P(jalur([(s * .09, .87, -.012), (s * .078, .825, -.03), (s * .06, .808, -.022), (s * .035, .815, .03),
             (s * .014, .855, .055), (s * .04, .878, .045), (s * .07, .885, .025), (s * .088, .878, .005)], .0085, .0085), k=.008)
    P(elips((s * .072, .812, -.03), (.012, .01, .014)), k=.008)                             # tulang duduk
    P(kapsul((s * .055, .99, -.07), (s * .045, .96, -.075), .012), k=.012)                  # sendi sakroiliaka
P(elips((0, .945, -.074), (.043, .052, .016), sumbu((0, .96, -.28))), k=.014)              # tulang kelangkang
P(jalur([(0, .9, -.075), (0, .875, -.066), (0, .86, -.052)], .0065, .004), k=.006)           # tulang ekor
for i, y in enumerate((.996, 1.031, 1.066)):                                                 # ruas pinggang bawah
    z = zs(y); w = .024; d = .019; h = .0115
    m.tambah(cull(elips((0, y, z), (w, h, d))), 'pinggul', 'tulang_belakang', k=.003, lentur=.01)
    m.tambah(cull(kapsul((0, y + .003, z - d * .8), (0, y - .01, z - d - .028), .007, .0055)), 'pinggul', 'tulang_belakang', k=.005, lentur=.01)
    for s in (-1, 1):
        m.tambah(cull(kapsul((s * .01, y, z - d * .7), (s * .04, y + .003, z - d - .004), .0055, .0045)), 'pinggul', 'tulang_belakang', k=.004, lentur=.01)
    m.tambah(cull(elips((0, y + h + .0045, z), (w * .93, .0055, d * .93))), 'pinggul', 'tulang_rawan', k=.002, lentur=.01)
m.tambah(cull(elips((0, .978, zs(.978)), (.025, .006, .018))), 'pinggul', 'tulang_rawan', k=.003, lentur=.01)
m.tambah(cull(elips((0, .858, .058), (.007, .02, .009))), 'pinggul', 'tulang_rawan', k=.004, lentur=.01)     # simfisis
for s in (-1, 1):
    m.kurang(elips((s * .095, .871, .001), (.0255, .0255, .0255)), k=.004)                  # cekung sendi panggul
m.perhalus = 0

# ---------------------------------------------------------------- tulang belakang dada (badan)
tb = bag(.0022, 1650)
ys = [1.097 + i * .0255 for i in range(14)]
for i, y in enumerate(ys):
    f = i / 13
    ruas(tb, y, .022 - .006 * f, .0085 - .0015 * f, .017 - .004 * f, duri=1.25, rawan_atas=.0042 if i < 13 else .004)
tambah(tb, elips((0, ys[0] - .0125, zs(ys[0] - .0125)), (.021, .0042, .016)), 'tulang_rawan', k=.002)
m.pasang(tb, 'badan')

# ---------------------------------------------------------------- tulang rusuk + rawan iga + tulang dada
YB = [1.405 - i * .0238 for i in range(12)]
AX = [.06, .085, .1, .112, .121, .127, .131, .132, .13, .124, .112, .098]
AZ = [.062, .074, .082, .088, .092, .094, .095, .095, .093, .089, .082, .074]
TE = [.86, .84, .82, .8, .79, .78, .77, .74, .7, .66, .5, .4]          # ujung tulang rusuk (x pi)
DR = [.025, .045, .06, .07, .078, .085, .09, .09, .088, .085, .07, .05]
YS = [1.395, 1.372, 1.345, 1.318, 1.29, 1.262, 1.232]                  # titik tempel rawan iga di tulang dada
def zst(y): return .072 + .035 * (1.4 - y)                # muka tulang dada (sedikit miring)
for sn, s in SISI:
    rb = bag(.002, 3400)
    ujung = []
    for i in range(12):
        zb = zs(YB[i]) - .03; cz = zb + AZ[i]
        th = np.linspace(.1, TE[i], 12) * np.pi
        pts = [(s * AX[i] * np.sin(a), YB[i] - DR[i] * (a / np.pi) ** 1.5, cz - AZ[i] * np.cos(a)) for a in th]
        pts = [(s * .02, YB[i] + .002, zs(YB[i]) - .02)] + pts
        tambah(rb, jalur(pts, .0058, .005 if i < 10 else .0042), 'tulang_rusuk', k=.002)
        ujung.append(A(pts[-1]))
    for i in range(10):                                                  # rawan iga
        e = ujung[i]
        if i < 7:
            t_ = A([s * .021, YS[i], zst(YS[i]) - .002])
            mid = (e + t_) / 2 + A([s * .012, -.006 if i > 2 else 0, .008])
            tambah(rb, jalur([e, mid, t_], .0048, .0046), 'tulang_rawan', k=.002)
        else:
            tgt = A([s * (.045 + .02 * (i - 7)), YS[6] - .012 * (i - 6), zst(1.22) - .008 - .004 * (i - 7)])
            mid = (e + tgt) / 2 + A([s * .01, -.006, .006])
            tambah(rb, jalur([e, mid, tgt], .0045, .0042), 'tulang_rawan', k=.002)
    m.pasang(rb, 'badan')
sd = bag(.0018, 700)
tambah(sd, elips((0, 1.385, zst(1.385)), (.027, .024, .0085)), 'tulang_dada', k=.006)
tambah(sd, kotak((0, 1.3, zst(1.3)), (.03, .165, .009), .004, sumbu((0, 1, .07))), 'tulang_dada', k=.008)
tambah(sd, elips((0, 1.208, zst(1.208)), (.009, .016, .005)), 'tulang_rawan', k=.004)
m.pasang(sd, 'badan')

# ---------------------------------------------------------------- tengkorak + ruas leher (kepala)
kp = bag(.002, 4000, 1)
kp.tambah(elips((0, 1.632, -.012), (.073, .082, .094)), None, 'tengkorak', k=.02)              # tempurung
kp.tambah(elips((0, 1.57, .045), (.058, .052, .05)), None, 'tengkorak', k=.025)                # muka
kp.tambah(elips((0, 1.533, .062), (.044, .02, .036)), None, 'tengkorak', k=.018)                 # rahang atas
def lengkung(y, dz=0.0):
    return [(-.045, y, .028 + dz), (-.037, y, .064 + dz), (0, y, .085 + dz), (.037, y, .064 + dz), (.045, y, .028 + dz)]
kp.tambah(cull(jalur(lengkung(1.5165, .006), .0075, k=.01)), None, 'tengkorak', k=.012)           # lengkung gigi atas
kp.tambah(elips((0, 1.602, .084), (.05, .009, .011)), None, 'tengkorak', k=.016)                 # alis
kp.tambah(elips((0, 1.585, -.012), (.064, .04, .068)), None, 'tengkorak', k=.02)                # dasar tengkorak (pelipis)
kp.tambah(elips((0, 1.549, -.036), (.022, .007, .017)), None, 'tengkorak', k=.012)               # tonjol sendi atlas
for s in (-1, 1):
    kp.tambah(kapsul((s * .045, 1.565, .07), (s * .066, 1.57, .015), .0095, .007), None, 'tengkorak', k=.01)   # tulang pipi
    kp.tambah(elips((s * .05, 1.545, -.03), (.008, .012, .009)), None, 'tengkorak', k=.01)                     # taju mastoid
    kp.kurang(elips((s * .027, 1.585, .102), (.0165, .0155, .02)), k=.006)                                    # rongga mata
    kp.cat(elips((s * .027, 1.584, .1), (.0168, .0158, .03)), 'rongga')
kp.kurang(elips((0, 1.552, .107), (.008, .012, .012)), k=.004)                                                # rongga hidung
kp.cat(elips((0, 1.552, .1), (.0085, .0125, .03)), 'rongga')
kp.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - 1.513) - .007, .045 - P[:, 2]), (-.06, 1.5, .03), (.06, 1.53, .11)), 'gigi')                                                # gigi atas
m.pasang(kp, 'kepala')
lh = bag(.0016, 900)
for i, y in enumerate([1.465 + i * .0175 for i in range(5)]):
    ruas(lh, y, .0155, .0058, .012, duri=.42, rawan_atas=.003 if i < 4 else None)
m.pasang(lh, 'kepala')

# ---------------------------------------------------------------- rahang bawah
rh = bag(.0016, 2200, 0)
def tepi(dy, dz=0.0):
    sisi = [(.056, 1.552 + dy * .2, -.004 + dz), (.051, 1.5 + dy, .004 + dz), (.046, 1.488 + dy, .03), (.035, 1.486 + dy, .066)]
    return [(-x, y, z) for x, y, z in sisi] + [(0, 1.485 + dy, .086)] + [(x, y, z) for x, y, z in sisi[::-1]]
rh.tambah(cull(jalur(tepi(.012), .0068, k=.008)), None, 'rahang_bawah', k=.008)                     # tepi atas (gigi)
rh.tambah(cull(jalur(tepi(-.004), .0072, k=.008)), None, 'rahang_bawah', k=.022)                    # tepi bawah
for s in (-1, 1):
    rh.tambah(cull(kapsul((s * .054, 1.548, .012), (s * .05, 1.505, .016), .006, .007)), None, 'rahang_bawah', k=.008)   # cabang depan
    rh.tambah(cull(kapsul((s * .05, 1.505, .02), (s * .047, 1.53, .03), .005, .0035)), None, 'rahang_bawah', k=.006)      # taju koronoid
    rh.tambah(cull(elips((s * .056, 1.556, -.004), (.008, .006, .007))), None, 'rahang_bawah', k=.004)                     # kepala sendi
rh.tambah(cull(elips((0, 1.487, .086), (.016, .012, .009))), None, 'rahang_bawah', k=.01)                                  # dagu
rh.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - 1.5035) - .0045, .04 - P[:, 2]), (-.06, 1.49, .03), (.06, 1.52, .11)), 'gigi')
m.pasang(rh, 'rahang')

# ---------------------------------------------------------------- bahu: selangka + belikat
for sn, s in SISI:
    bh = bag(.0018, 1300)
    tambah(bh, jalur([(s * .024, 1.418, .074), (s * .06, 1.43, .07), (s * .1, 1.428, .045), (s * .14, 1.43, .012),
                      (s * .168, 1.425, -.01)], .0058, .0052), 'tulang_selangka', k=.003)
    a_, b_, c_ = A([s * .158, 1.39, -.045]), A([s * .072, 1.398, -.098]), A([s * .088, 1.255, -.092])
    tambah(bh, pelat(a_, b_, c_, .0035), 'tulang_belikat', k=.006)
    tambah(bh, kapsul(a_ + (0, -.035, -.004), c_, .005, .0045), 'tulang_belikat', k=.008)        # tepi luar tebal
    tambah(bh, jalur([(s * .075, 1.37, -.103), (s * .12, 1.387, -.088), (s * .165, 1.415, -.045), (s * .17, 1.422, -.02)],
                     .0045, .006), 'tulang_belikat', k=.005)                                      # taju belikat + akromion
    tambah(bh, elips((s * .162, 1.388, -.036), (.008, .014, .01)), 'tulang_belikat', k=.006)       # mangkuk sendi bahu
    tambah(bh, kapsul((s * .15, 1.4, -.03), (s * .158, 1.405, .0), .004, .0035), 'tulang_belikat', k=.004)   # taju paruh gagak
    m.pasang(bh, 'bahu_' + sn)

# ---------------------------------------------------------------- lengan
for sn, s in SISI:
    la = bag(.0018, 1100)
    tambah(la, elips((s * .184, 1.388, -.012), (.02, .021, .021)), 'tulang_lengan_atas', k=.006)
    tambah(la, elips((s * .199, 1.385, .0), (.01, .014, .011)), 'tulang_lengan_atas', k=.008)
    tambah(la, kapsul((s * .19, 1.37, -.012), (s * .2, 1.13, -.013), .0105, .0095), 'tulang_lengan_atas', k=.01)
    tambah(la, elips((s * .2, 1.113, -.014), (.026, .011, .011)), 'tulang_lengan_atas', k=.01)
    tambah(la, elips((s * .2, 1.106, -.006), (.017, .01, .012)), 'tulang_lengan_atas', k=.006)
    m.pasang(la, 'lengan_atas_' + sn)

    lb = bag(.0016, 1100)
    tambah(lb, elips((s * .2, 1.098, -.026), (.0095, .014, .009)), 'hasta_pengumpil', k=.006)        # siku (olekranon)
    tambah(lb, kapsul((s * .2, 1.092, -.02), (s * .207, .868, .006), .0085, .0055), 'hasta_pengumpil', k=.006)   # hasta
    tambah(lb, elips((s * .207, .862, .006), (.0075, .0075, .0075)), 'hasta_pengumpil', k=.004)
    tambah(lb, silinder((s * .212, 1.088, .002), (s * .212, 1.078, .002), .0085, .003), 'hasta_pengumpil', k=.003)  # kepala pengumpil
    tambah(lb, kapsul((s * .212, 1.078, .003), (s * .217, .868, .03), .0062, .0085), 'hasta_pengumpil', k=.006)  # pengumpil
    tambah(lb, elips((s * .216, .862, .03), (.0105, .009, .014)), 'hasta_pengumpil', k=.006)
    m.pasang(lb, 'lengan_bawah_' + sn)

    tg = bag(.0012, 1450)
    for r_, (dz, dy) in enumerate([(.0, 0), (.012, 0), (.024, 0), (.036, 0), (.006, -.014), (.018, -.015), (.03, -.015)]):
        tambah(tg, elips((s * .213, .838 + dy, .006 + dz), (.0085, .0075, .0068)), 'tulang_tangan', k=.003)   # tulang pergelangan
    tambah(tg, elips((s * .214, .826, .042), (.0075, .007, .007)), 'tulang_tangan', k=.003)
    jari = [(.04, .043, (.038, .024, .018)), (.028, .028, (.042, .027, .019)), (.016, .014, (.04, .025, .018)), (.005, .0, (.032, .02, .016))]
    for j_, (z0, z1, Ls) in enumerate(jari):
        a0 = A([s * .213, .818, z0 * .9 + .003]); a1 = A([s * .212, .758, z1 * 1.05 + .0])
        tambah(tg, kapsul(a0, a1, .0042, .0047), 'tulang_tangan', k=.002)                         # tulang telapak
        p = a1 + A([0, -.0035, 0]); ang = .1
        for L_, rr in zip(Ls, (.0042, .0037, .0032)):
            L_ *= .9; ang += .22
            dv = A([-s * np.sin(ang), -np.cos(ang), 0])
            q = p + dv * L_
            tambah(tg, kapsul(p, q, rr * 1.08, rr * .9), 'tulang_tangan', k=.0015)                # ruas jari
            p = q + dv * .0045
    t0 = A([s * .213, .826, .046]); t1 = A([s * .206, .792, .062])
    tambah(tg, kapsul(t0, t1, .0048, .0046), 'tulang_tangan', k=.002)                             # ibu jari
    t2 = t1 + A([-s * .001, -.0045, .002]); t3 = t2 + A([-s * .004, -.027, .006])
    tambah(tg, kapsul(t2, t3, .0045, .004), 'tulang_tangan', k=.0015)
    t4 = t3 + A([-s * .001, -.0045, .001]); t5 = t4 + A([-s * .004, -.02, .002])
    tambah(tg, kapsul(t4, t5, .0039, .0033), 'tulang_tangan', k=.0015)
    m.pasang(tg, 'tangan_' + sn)

# ---------------------------------------------------------------- tungkai
for sn, s in SISI:
    ph = bag(.002, 1700)
    tambah(ph, elips((s * .088, .871, .001), (.0215, .0215, .0215)), 'tulang_paha', k=.006)          # kepala tulang paha
    tambah(ph, kapsul((s * .095, .868, .0), (s * .122, .848, -.002), .012, .014), 'tulang_paha', k=.008)   # leher
    tambah(ph, elips((s * .132, .86, -.006), (.015, .02, .017)), 'tulang_paha', k=.01)               # trokanter besar
    tambah(ph, elips((s * .113, .812, -.01), (.009, .01, .009)), 'tulang_paha', k=.008)              # trokanter kecil
    tambah(ph, jalur([(s * .126, .845, -.003), (s * .116, .7, .006), (s * .098, .53, .0)], .0145, .0135), 'tulang_paha', k=.012)
    tambah(ph, elips((s * .092, .515, -.002), (.03, .03, .021)), 'tulang_paha', k=.012)
    for dx in (-.0185, .0185):
        tambah(ph, elips((s * .09 + dx, .495, -.004), (.0155, .019, .024)), 'tulang_paha', k=.008)  # kondilus
    m.pasang(ph, 'paha_' + sn)

    bt = bag(.0018, 1800)
    tambah(bt, elips((s * .09, .462, .001), (.036, .0105, .027)), 'tulang_kering_betis', k=.008)    # dataran tulang kering
    tambah(bt, kapsul((s * .09, .45, .003), (s * .086, .11, -.002), .0165, .0115), 'tulang_kering_betis', k=.012)
    tambah(bt, elips((s * .09, .425, .02), (.009, .012, .008)), 'tulang_kering_betis', k=.008)
    tambah(bt, elips((s * .085, .098, -.002), (.02, .017, .018)), 'tulang_kering_betis', k=.01)
    tambah(bt, elips((s * .066, .086, .0), (.0085, .014, .011)), 'tulang_kering_betis', k=.008)     # mata kaki dalam
    tambah(bt, elips((s * .119, .452, -.013), (.0105, .011, .0105)), 'tulang_kering_betis', k=.006)  # kepala betis
    tambah(bt, kapsul((s * .119, .445, -.013), (s * .113, .1, -.013), .0072, .0068), 'tulang_kering_betis', k=.006)
    tambah(bt, elips((s * .113, .083, -.013), (.0095, .016, .011)), 'tulang_kering_betis', k=.006)   # mata kaki luar
    tambah(bt, elips((s * .09, .499, .043), (.0165, .02, .0085)), 'tempurung_lutut', k=.004)         # tempurung lutut
    m.pasang(bt, 'betis_' + sn)

    kk = bag(.0016, 1250)
    tambah(kk, elips((s * .088, .061, -.002), (.0155, .0145, .022)), 'tulang_kaki', k=.006)            # talus
    tambah(kk, elips((s * .089, .031, -.044), (.017, .022, .03), sumbu((0, 1, -.5))), 'tulang_kaki', k=.01)   # tumit
    tambah(kk, elips((s * .085, .042, .028), (.027, .016, .022)), 'tulang_kaki', k=.01)              # tulang tarsal
    tambah(kk, elips((s * .078, .036, .052), (.03, .013, .012)), 'tulang_kaki', k=.008)
    for t_ in range(5):
        x0 = s * (.088 - .024 + .0125 * t_) * 1.0
        x0 = s * .088 - s * (.024 - .0125 * t_)
        r_ = (.0068, .0052, .0049, .0046, .0045)[t_]
        a0 = A([x0, .036, .056 - .004 * t_]); a1 = A([x0 + s * .003 * t_, .014, .118 - .008 * t_ - .002 * t_ * t_])
        tambah(kk, kapsul(a0, a1, r_, r_ * .9), 'tulang_kaki', k=.002)                              # tulang telapak kaki
        p = a1 + A([0, -.001, .004]); Ls = (.026, .022) if t_ == 0 else (.02, .011, .009)
        for L_ in Ls:
            L_ *= (1 - .08 * t_)
            q = p + A([0, -.0035, L_])
            tambah(kk, kapsul(p, q, r_ * .82, r_ * .7), 'tulang_kaki', k=.0015)
            p = q + A([0, -.0008, .0035])
    m.pasang(kk, 'kaki_' + sn)


# ---------------------------------------------------------------- klip
def pose_diam(t, D=3.0):
    o = {'badan': (.012 * gel(t, D, 1, .5), 0, 0), 'pinggul': (0, 0, .008 * gel(t, D, 1, .4)),
         'kepala': (-.018 * (1 - np.cos(2 * np.pi * t / D)) / 2 + .01 * gel(t, D, 2, .3), .07 * gel(t, D), 0),
         'rahang': (.015 * (1 - np.cos(2 * np.pi * t / D)) / 2, 0, 0)}
    for sn, s in SISI:
        o['bahu_' + sn] = (0, 0, s * .01 * gel(t, D))
        o['lengan_atas_' + sn] = (.045 * gel(t, D, 1, s * .7), 0, s * .02)
        o['lengan_bawah_' + sn] = (-.08 - .03 * gel(t, D, 1, s * .7 - .5), 0, 0)
        o['tangan_' + sn] = (0, 0, -s * .03 * gel(t, D, 1, 1))
    return o

def diam(D=3.0):
    return ('Diam', D, lambda t: gabung(pose_diam(t, D)), True)

def jalan(D=1.15):
    def fn(t):
        o = pose_jalan(t, D, A=.38); ph0 = 2 * np.pi * t / D
        o['kepala'] = (.02 + .015 * np.cos(2 * ph0 + .5), -.05 * np.sin(ph0), 0)
        o['rahang'] = (.04 * (1 + np.cos(2 * ph0 - .8)) / 2, 0, 0)
        for sn, s in SISI:
            ph = ph0 + (0 if sn == 'kanan' else np.pi)
            o['lengan_atas_' + sn] = (.34 * np.sin(ph - .25), 0, s * .02)
            o['lengan_bawah_' + sn] = (-.17 - .14 * lembut_pos(-np.sin(ph - .6), .2), 0, 0)
            o['tangan_' + sn] = (.08 * np.sin(ph - .8), 0, 0)
        return gabung(o)
    return ('Jalan', D, fn, True)

AX_ = {'rx': 0, 'ry': 1, 'rz': 2, 'dx': 3, 'dy': 4, 'dz': 5}
def aksi(nama, D, kunci_tulang, masuk=.45, keluar=.5):
    def fn(t):
        e = amplop(t, D, masuk, keluar); o = pose_diam(t * 3.0 / D, 3.0)
        add = {}
        for b, curves in kunci_tulang.items():
            v = [0.0] * 6
            for a_, keys in curves.items(): v[AX_[a_]] = e * kunci(t, keys)
            add[b] = tuple(v)
        return gabung(o, add)
    return (nama, D, fn, False)

def lambai(D=2.0):
    w = [(i * D / 10, (.35 if i % 2 else -.35) if 2 <= i <= 8 else 0) for i in range(11)]
    return aksi('Lambai', D, {
        'lengan_atas_kanan': {'rz': [(0, 0), (D * .25, -2.35), (D * .75, -2.35), (D, 0)], 'rx': [(0, 0), (D * .25, -.2), (D * .75, -.2), (D, 0)]},
        'lengan_bawah_kanan': {'rz': [(t, (-.35 + v) if 0 < t < D else 0) for t, v in w], 'rx': [(0, 0), (D * .25, .1), (D * .75, .1), (D, 0)]},
        'tangan_kanan': {'rz': [(t, v * .45) for t, v in w]},
        'kepala': {'rz': [(0, 0), (D * .3, .09), (D * .7, .09), (D, 0)], 'rx': [(0, 0), (D * .4, -.05), (D, 0)]},
        'rahang': {'rx': [(0, 0), (D * .35, .12), (D * .65, .08), (D, 0)]},
        'badan': {'rz': [(0, 0), (D * .3, .03), (D * .7, .03), (D, 0)]},
        'bahu_kanan': {'rz': [(0, 0), (D * .25, -.08), (D * .75, -.08), (D, 0)]},
    })

def bicara(D=4.0):
    def fn(t):
        o = pose_diam(t, D)
        u = 2 * np.pi * t / D
        suku = (1 - np.cos(u * 7)) / 2 * (.65 + .35 * np.sin(u * 2 + .7) ** 2)      # 7 suku kata, besar-kecil
        o['rahang'] = (.17 * suku * (1 - .25 * (1 - np.cos(u * 2)) / 2), 0, 0)
        o['kepala'] = (.025 * np.sin(u * 2) - .01, .09 * np.sin(u), .02 * np.sin(u + .6))
        o['badan'] = (.01 * np.sin(u * 2 + .4), .03 * np.sin(u - .3), 0)
        o['lengan_atas_kanan'] = (-.12 * (1 - np.cos(u)) / 2 + .03 * np.sin(u * 2), 0, -.03)
        o['lengan_bawah_kanan'] = (-.08 - .55 * (1 - np.cos(u)) / 2, 0, 0)
        o['tangan_kanan'] = (0, -.25 * (1 - np.cos(u)) / 2, .06 * np.sin(u * 3))
        return gabung(o)
    return ('Bicara', D, fn, True)

# Urai: bagian rangka bergeser menjauh (dalam meter, sumbu dunia) dengan urutan bertahap.
URAI = {'kepala': ((0, .16, 0), 0, .62), 'rahang': ((0, -.05, .05), .3, .9), 'badan': ((0, .09, 0), .05, .65),
        'bahu_kanan': ((-.09, .02, 0), .2, .7), 'bahu_kiri': ((.09, .02, 0), .2, .7),
        'lengan_atas_kanan': ((-.08, 0, 0), .35, .85), 'lengan_atas_kiri': ((.08, 0, 0), .35, .85),
        'lengan_bawah_kanan': ((-.03, -.06, 0), .45, 1), 'lengan_bawah_kiri': ((.03, -.06, 0), .45, 1),
        'tangan_kanan': ((0, -.07, 0), .45, 1), 'tangan_kiri': ((0, -.07, 0), .45, 1),
        'paha_kanan': ((-.06, -.06, 0), .1, .7), 'paha_kiri': ((.06, -.06, 0), .1, .7),
        'betis_kanan': ((0, -.08, 0), .35, .9), 'betis_kiri': ((0, -.08, 0), .35, .9),
        'kaki_kanan': ((0, -.06, .02), .4, 1), 'kaki_kiri': ((0, -.06, .02), .4, 1)}
def urai_pose(u):
    """u = 0 (utuh) .. 1 (terurai); setiap bagian bergerak lembut dalam selang waktunya sendiri."""
    o = {}
    for b, (d, a, z) in URAI.items():
        e = ss((u - a) / (z - a))
        o[b] = (0, 0, 0, d[0] * e, d[1] * e, d[2] * e)
    return o

def urai(D=3.0):
    return ('Urai', D, lambda t: gabung(pose_diam(t * 0, 3.0), urai_pose(t / D)), False)

def satukan(D=3.0):
    return ('Satukan', D, lambda t: gabung(pose_diam(t * 0, 3.0), urai_pose(1 - t / D)), False)


if __name__ == '__main__':
    out = os.path.join(sys.argv[1] if len(sys.argv) > 1 else '.', 'rangka_manusia.glb')
    print(tulis_glb(out, m, [diam(), jalan(), lambai(), bicara(), urai(), satukan()], res=.0025, segitiga=3000,
                    ground=(['kaki_kanan', 'kaki_kiri'], .075),
                    info={'nama': 'Rangka manusia', 'versi': '2.0', 'kategori': 'pelajaran'}))
