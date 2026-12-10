"""Sistem pencernaan v2.0 (halus) - media belajar IPA.
Kerongkongan + lambung = satu permukaan SDF halus yang dibobot lentur ke 10 tulang kerongkongan dan tulang lambung,
sehingga gerak peristaltik (kerongkongan menggembung mengikuti makanan) dan lambung mengaduk tampak mulus.
Mulut (langit-langit, gigi atas, kelenjar ludah) dan rahang (lidah, gigi bawah), hati + kantong empedu, pankreas,
usus halus berkelok dua lapis, dan usus besar berhaustra (+ usus buntu, rektum, anus) dibuat dari bentuk SDF halus
pada tulangnya masing-masing (klip Buka/Tutup menggeser organ dengan rapi). Makanan muncul, berjalan dari mulut sampai
anus, dan hilang dengan skala halus.
Nama bahan = nama bagian (label aplikasi Belajar 3D), nama tulang dan klip sama dengan model lama (v1.4.0):
Aliran_Makanan, Gerak_Lambung, Buka, Tutup.
python3 sistem_pencernaan.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *

A = np.array
BAHAN = {
    'tubuh': mat('#f6c7a8', .6, a=.13), 'rongga_mulut': mat('#c94a5a', .5), 'lidah': mat('#e0707e', .45),
    'gigi': mat('#fffdf3', .3), 'kelenjar_ludah': mat('#e9b44c', .5), 'kerongkongan': mat('#e48b86', .5, a=.7),
    'lambung': mat('#ef8f7b', .45, a=.78), 'hati': mat('#8e2f2a', .4), 'kantong_empedu': mat('#4f9a3c', .4),
    'pankreas': mat('#ecc067', .55), 'usus_halus': mat('#f3b39b', .45, a=.86), 'usus_besar': mat('#c88a55', .5, a=.86),
    'usus_buntu': mat('#d79b63', .5), 'rektum': mat('#b7714a', .5, a=.86), 'anus': mat('#7a3e2c', .5),
    'makanan': mat('#7c4a1e', .6)}

POS_K = [A(p) for p in [(0.0, .7615364387678437, -.017260706235912845), (0.0, .7437978963185573, -.027518407212622092),
                        (0.0, .7055860255447032, -.03303906836964687), (0.0, .66, -.035),
                        (-.00036814425244177304, .5914725770097671, -.04003305785123967),
                        (.0003343350864012021, .5294590533433509, -.04249511645379415),
                        (.0028061607813673938, .45756574004507894, -.04188504883546206),
                        (.012912847483095418, .4100015026296018, -.03218181818181818), (.03, .37, -.015),
                        (.041136, .34897599999999995, -.005519999999999999)]]
KER = ['kerongkongan_%02d' % (i + 1) for i in range(10)]
POS_MAKANAN = A([0, .775, .06])

# ---------------------------------------------------------------- bantu
def cull(b, m=.012):
    lo, hi = b.lo - m, b.hi + m
    def fn(P):
        q = np.maximum(lo - P, P - hi); out = np.linalg.norm(np.maximum(q, 0), axis=1) + m
        ins = (q <= 0).all(1)
        if ins.any(): out[ins] = b.fn(P[ins])
        return out
    return Bentuk(fn, b.lo, b.hi)

def rantai(titik, jari, k=0.0):
    """Pipa halus melalui titik-titik dengan jari-jari per titik (kapsul berurutan, sambungan dilebur k)."""
    mg = max(.01, k + .006)       # batas hitung > jari-jari leburan, supaya permukaan tidak sobek
    bs = [cull(kapsul(titik[i], titik[i + 1], jari[i], jari[i + 1]), mg) for i in range(len(titik) - 1)]
    def fn(P):
        u = bs[0].d(P)
        for b in bs[1:]: u = smin(u, b.d(P), k) if k > 0 else np.minimum(u, b.d(P))
        return u
    return Bentuk(fn, np.min([b.lo for b in bs], 0) - k / 2, np.max([b.hi for b in bs], 0) + k / 2)   # leburan menggembung

def potong(b, fn_luar, k=.003):
    return Bentuk(lambda P: smax(b.d(P), fn_luar(P), k), b.lo, b.hi)

def halus_jalur(titik, n=8):
    """Perhalus garis patah dengan Catmull-Rom (n titik per ruas)."""
    T = [A(p, float) for p in titik]; T = [T[0]] + T + [T[-1]]; out = []
    for i in range(1, len(T) - 2):
        p0, p1, p2, p3 = T[i - 1], T[i], T[i + 1], T[i + 2]
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(T[-2]); return np.array(out)

def panjang(P): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]

# ---------------------------------------------------------------- jalur organ
KER_JALUR = halus_jalur([(0, .776, -.01)] + [tuple(p) for p in POS_K] + [(.05, .338, .0), (.06, .325, .006)], 6)
LAMBUNG = [((.088, .338, .01), .036), ((.1, .3, .016), .042), ((.104, .265, .02), .042), ((.085, .232, .022), .034),
           ((.05, .218, .022), .026), ((.018, .218, .021), .019), ((-.006, .222, .02), .014)]

def usus_halus_jalur():
    t = [(-.006, .222, .02), (-.03, .226, .015), (-.054, .21, .006), (-.058, .186, .0), (-.038, .172, -.004),
         (-.005, .174, -.005), (.03, .178, -.002), (.055, .165, .006)]                        # duodenum (huruf C)
    def baris(y, z, x0, x1, i, n=11):
        for u in np.linspace(0, 1, n)[1:]:
            e = ss(u / .2) * ss((1 - u) / .2)                                    # kelok lembut, lurus di ujung
            t.append((x0 + (x1 - x0) * u, y + .0045 * e * np.sin(u * 2 * np.pi * 2 + i), z + .004 * e * np.sin(u * 2 * np.pi * 1.5 + i * 2)))
    def putar(x, y, z, arah_y, sisi):                                            # belokan setengah lingkaran
        for a in np.linspace(np.pi / 2, -np.pi / 2, 9)[1:-1]:
            t.append((x + sisi * .014 * np.cos(a), y - arah_y * (.014 - .014 * np.sin(a)), z))
    rows_b = [.146, .118, .09, .062]; z_b = .012                                  # lapisan belakang
    t.append((.062, .146, z_b))
    for i, y in enumerate(rows_b):
        x0, x1 = (.062, -.062) if i % 2 == 0 else (-.062, .062)
        baris(y, z_b, x0, x1, i)
        if i < len(rows_b) - 1: putar(x1, y, z_b, 1, 1 if x1 > 0 else -1)
    t.append((.076, .054, .026))
    rows_f = [.076, .104, .132]; z_f = .04                                        # lapisan depan
    t.append((.058, .076, z_f))
    for i, y in enumerate(rows_f):
        x0, x1 = (.058, -.05) if i % 2 == 0 else (-.05, .058)
        baris(y, z_f, x0, x1, i * 1.7)
        if i < len(rows_f) - 1: putar(x1, y, z_f, -1, 1 if x1 > 0 else -1)
    t += [(-.064, .142, .046), (-.079, .122, .052), (-.085, .092, .052), (-.087, .068, .044), (-.093, .05, .031)]   # ileum
    return halus_jalur(t, 5)

UH = usus_halus_jalur()
R_UH = .0094

UB_TITIK = [(-.098, .032, .024), (-.104, .05, .028), (-.11, .09, .03), (-.112, .14, .032), (-.104, .175, .042),
            (-.07, .182, .056), (-.03, .176, .061), (.01, .174, .061), (.05, .176, .06), (.09, .183, .054), (.112, .182, .036),
            (.12, .15, .028), (.12, .1, .024), (.116, .065, .022), (.094, .032, .03), (.055, .032, .028), (.025, .035, .01),
            (.006, .035, -.022), (.0, .018, -.042), (0, .0, -.047), (0, -.008, -.047)]
UB = halus_jalur(UB_TITIK, 6)
S_UB = panjang(UB)

def jari_ub(s, P):
    """Jari-jari usus besar sepanjang jalur: sekum besar, kolon berhaustra lembut, rektum, anus."""
    L = S_UB[-1]; r = np.full(len(s), .0175)
    r = np.where(s < .03, .0175 + .0045 * (1 - s / .03), r)
    hau = 1 + .07 * np.sin(2 * np.pi * s / .024) ** 2                        # haustra (kantong-kantong usus besar)
    ujung = L - s
    r = r * np.where((s > .02) & (ujung > .07), hau, 1)
    r = np.where(ujung < .07, .0155, r)
    r = np.where(ujung < .022, .0155 - .0045 * ss((.022 - ujung) / .02), r)
    return r

# ---------------------------------------------------------------- model
m = Model('Sistem pencernaan', BAHAN)
m.tulang('akar', None, (0, 0, 0))
m.tulang('tubuh', 'akar', (0, .3, 0))
m.tulang('mulut', 'akar', (0, .775, .03))
m.tulang('rahang', 'mulut', (0, .77, 0))
for n, p in zip(KER, POS_K): m.tulang(n, 'akar', p)
m.tulang('lambung', 'akar', (.06, .27, .02))
m.tulang('hati', 'akar', (-.02, .3, 0))
m.tulang('pankreas', 'akar', (.03, .22, -.02))
m.tulang('usus_halus', 'akar', (0, .11, .02))
m.tulang('usus_besar', 'akar', (0, .13, 0))
m.tulang('makanan', 'akar', POS_MAKANAN)
m.skala_awal = {'makanan': .001}

# kerongkongan + lambung: satu permukaan halus
R_KER = .0075
KER_BENTUK = rantai(KER_JALUR, [R_KER] * len(KER_JALUR))
m.tambah(KER_BENTUK, 'kerongkongan_05', 'kerongkongan', k=.003, lentur=.01)
LAMBUNG_BENTUK = rantai([p for p, r in LAMBUNG], [r for p, r in LAMBUNG], .03)
m.tambah(LAMBUNG_BENTUK, 'lambung', 'lambung', k=.012, lentur=.01)

S_KER = panjang(KER_JALUR)
def proyeksi(P, jalur, S):
    """Parameter panjang busur titik terdekat pada jalur, dan jaraknya."""
    a, b = jalur[:-1], jalur[1:]; ab = b - a; L2 = np.maximum((ab * ab).sum(1), 1e-12)
    best_d = np.full(len(P), 1e9); best_s = np.zeros(len(P))
    for i in range(len(a)):
        u = np.clip(((P - a[i]) @ ab[i]) / L2[i], 0, 1)
        d = np.linalg.norm(P - (a[i] + np.outer(u, ab[i])), axis=1)
        mk = d < best_d; best_d[mk] = d[mk]; best_s[mk] = S[i] + u[mk] * np.sqrt(L2[i])
    return best_s, best_d
S_TUL = proyeksi(np.array(POS_K), KER_JALUR, S_KER)[0]

def bobot_kerongkongan(model, V, J4, W4):
    """Bobot lentur sepanjang kerongkongan (tulang bersaudara) + peralihan bertahap ke lambung."""
    idx = {n: i for i, n in enumerate(model.names)}
    s, _ = proyeksi(V, KER_JALUR, S_KER)
    W = np.exp(-((s[:, None] - S_TUL[None]) / .03) ** 2); W /= W.sum(1, keepdims=True)
    d_e = KER_BENTUK.d(V); d_s = LAMBUNG_BENTUK.d(V)
    wl = np.maximum(ss((s - S_TUL[7]) / (S_KER[-1] - S_TUL[7])) ** 1.5, ss((d_e - d_s) / .012 + .5))
    full = np.hstack([W * (1 - wl)[:, None], wl[:, None]])
    ids = np.array([idx[n] for n in KER] + [idx['lambung']])
    top = np.argsort(-full, 1)[:, :4]
    w4 = np.take_along_axis(full, top, 1); w4[w4 < .01] = 0; w4 /= w4.sum(1, keepdims=True)
    return ids[top].astype(np.uint8), w4
m.kait_bobot = [bobot_kerongkongan]

def bag(res, seg, ph=1):
    b = Bagian(BAHAN, res=res, segitiga=seg); b.perhalus = ph; return b

# tubuh transparan
tb = bag(.0048, 1800, 0)
tb.tambah(kerucut_elips(.585, -.02, (.163, .1), (.135, .095), .03, c=(0, -.005)), None, 'tubuh', k=.03)
tb.tambah(kapsul((-.135, .572, -.004), (.135, .572, -.004), .05), None, 'tubuh', k=.04)
tb.tambah(kapsul((0, .58, -.006), (0, .78, -.006), .047), None, 'tubuh', k=.03)
tb.tambah(elips((0, .858, 0), (.088, .09, .095)), None, 'tubuh', k=.03)
tb.tambah(elips((0, .792, .03), (.06, .04, .063)), None, 'tubuh', k=.035)
for s in (-1, 1): tb.tambah(elips((s * .088, .85, -.006), (.012, .022, .014)), None, 'tubuh', k=.01)
tb.tambah(elips((0, .83, .094), (.011, .021, .018)), None, 'tubuh', k=.012)
m.pasang(tb, 'tubuh')

# mulut (langit-langit + gigi atas + kelenjar ludah) dan rahang (dasar mulut + lidah + gigi bawah)
def lengkung_gigi(y, tinggi, n=8):
    out = []
    for th in np.linspace(-1.35, 1.35, n):
        c = A([.029 * np.sin(th), y, .036 + .044 * np.cos(th)])
        R = AA((0, 1, 0), th)[:3, :3]
        out.append(kotak(c, (.0085 if abs(th) < .5 else .0095, tinggi, .0062), .0029, R))
    return out
mu = bag(.001, 3000, 1)
mu.tambah(potong(elips((0, .791, .034), (.036, .012, .05)), lambda P: .7835 - P[:, 1], .003), None, 'rongga_mulut', k=.003)
for s in (-1, 1):
    mu.tambah(elips((s * .064, .79, -.008), (.011, .021, .016)), None, 'kelenjar_ludah', k=.004)      # parotis
    mu.tambah(elips((s * .036, .756, .02), (.012, .008, .014)), None, 'kelenjar_ludah', k=.004)       # rahang bawah
    mu.tambah(elips((s * .016, .7605, .048), (.007, .0045, .012)), None, 'kelenjar_ludah', k=.003)    # bawah lidah
m.pasang(mu, 'mulut')
for tl, y, h in (('mulut', .781, .0075), ('rahang', .7695, .0068)):      # gigi: bagian sendiri yang lebih rapat
    gg = bag(.0006, 2600, 0)
    for g in lengkung_gigi(y, h): gg.tambah(g, None, 'gigi', k=.0008)
    m.pasang(gg, tl)
ra = bag(.001, 2400, 1)
ra.tambah(potong(elips((0, .761, .034), (.034, .009, .048)), lambda P: P[:, 1] - .7665, .003), None, 'rongga_mulut', k=.003)
ra.tambah(elips((0, .766, .028), (.021, .0065, .039)), None, 'lidah', k=.004)
m.pasang(ra, 'rahang')

# hati + kantong empedu
ht = bag(.0022, 3200, 1)
_h1 = elips((-.083, .288, .002), (.072, .05, .06)); _h2 = elips((-.01, .302, .018), (.052, .027, .044))
_h3 = elips((.022, .307, .022), (.019, .013, .027))
def _hati(P):          # baji: kubah atas membulat, alas miring rata (lobus kanan tebal, lobus kiri tipis)
    u = smin(smin(_h1.d(P), _h2.d(P), .035), _h3.d(P), .02)
    return smax(u, (.246 + (P[:, 0] + .13) * .26) - P[:, 1], .012)
ht.tambah(Bentuk(_hati, (-.16, .23, -.06), (.045, .34, .065)), None, 'hati', k=.03)
ht.tambah(rantai([A((-.066, .214, .056)), A((-.07, .232, .05)), A((-.064, .245, .04))], [.0085, .0105, .006], .006), None, 'kantong_empedu', k=.004)
ht.tambah(rantai([A((-.064, .245, .04)), A((-.052, .247, .028)), A((-.04, .238, .018))], [.0035, .003, .003], .003), None, 'kantong_empedu', k=.003)
m.pasang(ht, 'hati')

# pankreas (di belakang lambung, kepalanya di lengkung duodenum)
pk = bag(.0016, 1800, 1)
pk.tambah(rantai([A((-.032, .2, -.016)), A((-.005, .214, -.028)), A((.035, .226, -.033)), A((.075, .24, -.033)), A((.105, .252, -.028))],
                 [.017, .014, .0125, .0105, .008], .012), None, 'pankreas', k=.01)
m.pasang(pk, 'pankreas')

# usus halus
uh = bag(.0014, 11000, 0)
uh.tambah(rantai(UH, [R_UH] * len(UH)), None, 'usus_halus', k=.004)
m.pasang(uh, 'usus_halus')

# usus besar (+ usus buntu, rektum, anus)
rb = jari_ub(S_UB, UB)
ub = bag(.0017, 6500, 1)
i_rek = int(np.argmax(S_UB[-1] - S_UB < .075)); i_anus = int(np.argmax(S_UB[-1] - S_UB < .017))
for a_, b_, nm in ((0, i_rek, 'usus_besar'), (i_rek, i_anus, 'rektum'), (i_anus, len(UB) - 1, 'anus')):
    ub.tambah(rantai(UB[a_:b_ + 1], rb[a_:b_ + 1], .003), None, nm, k=.004)
ub.tambah(rantai([A((-.096, .028, .026)), A((-.094, .016, .03)), A((-.098, .01, .036)), A((-.104, .014, .038))],
                 [.0055, .0048, .0045, .004], .004), None, 'usus_buntu', k=.004)
m.pasang(ub, 'usus_besar')

mk = bag(.0009, 400, 0); mk.tambah(elips(POS_MAKANAN, .0088), None, 'makanan', k=.001); m.pasang(mk, 'makanan')

RES, SEG = .0016, 5000

# ---------------------------------------------------------------- klip
def jalur_waktu(seg):
    """seg = [(t0, t1, titik)] -> kunci (waktu, posisi) sebanding panjang busur dalam tiap ruas."""
    keys = []
    for t0, t1, P in seg:
        P = np.atleast_2d(np.array(P, float)); S = panjang(P); S = S / S[-1] if S[-1] > 0 else np.linspace(0, 1, len(P))
        for s, p in zip(S, P):
            t = t0 + (t1 - t0) * s
            if keys and t <= keys[-1][0] + 1e-6: continue
            keys.append((t, p))
    return keys

LAM_ADUK = [(.06, .328, .006), (.092, .3, .02), (.106, .262, .024), (.086, .238, .026), (.092, .275, .02), (.105, .25, .024),
            (.08, .236, .024), (.05, .22, .022)]
UH_D = UH[::2]
JALAN = jalur_waktu([
    (0, .4, [POS_MAKANAN]), (1.6, 1.6001, [POS_MAKANAN]), (1.7, 1.7001, [POS_MAKANAN]),
    (1.7, 2.05, [POS_MAKANAN, (0, .779, .03), (0, .777, .0), KER_JALUR[0]]),
    (2.05, 3.4, KER_JALUR),
    (3.4, 6.0, LAM_ADUK),
    (6.0, 10.4, np.vstack([[(.018, .218, .021)], UH])),
    (10.4, 13.9, np.vstack([[(-.096, .045, .026)], UB[np.argmax(S_UB > .015):np.argmax(S_UB > S_UB[-1] - .03)]])),
    (13.9, 14.7, UB[np.argmax(S_UB > S_UB[-1] - .03):]),
    (14.7, 15.0, [UB[-1], UB[-1] + A((0, -.022, -.004))])])
KT = [k[0] for k in JALAN]; KP = np.array([k[1] for k in JALAN])
def posisi_makanan(t):
    i = int(np.clip(np.searchsorted(KT, t) - 1, 0, len(KT) - 2))
    lo, hi = max(0, i - 3), min(len(KT), i + 5)
    keys = list(zip(KT[lo:hi], KP[lo:hi]))
    return A([kunci(t, [(a, b[c]) for a, b in keys]) for c in range(3)])

def skala_makanan(t):
    s = .001 + .999 * ss(t / .4)
    s *= 1 + .1 * ss((t - 3.5) / .6) * (1 - ss((t - 5.6) / .5))           # bolus di lambung sedikit mengembang
    s *= 1 + .55 * ss((t - 10.4) / 1.5)                                   # sisa makanan memadat di usus besar
    s *= 1 - .999 * ss((t - 14.55) / .42)                                 # keluar lewat anus lalu hilang
    return max(s, .001)

def aduk(t, D=2.8):
    w = 4 * np.pi * t / D
    return (1 + .07 * np.sin(w), 1 + .055 * np.sin(w - 2.1), 1 + .042 * np.sin(w + 2.1))

def gerak_lambung(D=2.8):
    return ('Gerak_Lambung', D, lambda t: skala_tulang(gabung({}), {'lambung': aduk(t, D), 'makanan': .001}), True)

def aliran(D=15.0):
    def fn(t):
        o = gabung({'rahang': (.09 * (1 - np.cos(2 * np.pi * 3 * (t - .35) / 1.4)) / 2 * (.35 < t < 1.75), 0, 0)})
        p = posisi_makanan(t)
        o['makanan'] = O(0, 0, 0, tuple(p - POS_MAKANAN))
        sk = {'makanan': skala_makanan(t)}
        env = ss((t - 1.8) / .3) * (1 - ss((t - 3.4) / .3))
        for n, q in zip(KER, POS_K):
            a = .8 * np.exp(-(np.linalg.norm(p - q) / .034) ** 2) * env
            sk[n] = (1 + a, 1 + .15 * a, 1 + a)
        e = ss((t - 3.35) / .5) * (1 - ss((t - 5.7) / .5))
        sk['lambung'] = tuple(1 + (v - 1) * e for v in aduk(t - 3.35))
        return skala_tulang(o, sk)
    return ('Aliran_Makanan', D, fn, True)

def buka_pose(u):
    e = ss(u)
    o = gabung({'lambung': (0, 0, 0, .03 * e, .015 * e, .07 * e), 'usus_halus': (0, 0, 0, 0, -.015 * e, .15 * e),
                'usus_besar': (0, 0, 0, 0, 0, .03 * e)})
    o['hati'] = Tm(-.07 * e, .07 * e, .1 * e) @ AA((.123, .022, -.173), .43 * e)
    return skala_tulang(o, {'makanan': .001})

def buka(D=2.5): return ('Buka', D, lambda t: buka_pose(t / D), False)
def tutup(D=2.5): return ('Tutup', D, lambda t: buka_pose(1 - t / D), False)


def urutkan_transparan(path, bahan=('kerongkongan', 'lambung', 'usus_halus', 'usus_besar', 'rektum')):
    """Urutkan segitiga bahan transparan dari belakang (z kecil) ke depan, supaya lapisan usus yang
    bertumpuk tidak tampak berbintik saat dilihat dari depan (three.js tidak mengurutkan per segitiga)."""
    import json, struct
    b = bytearray(open(path, 'rb').read()); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); off = 20 + L + 8
    def view(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return a, off + v.get('byteOffset', 0) + a.get('byteOffset', 0)
    for pr in j['meshes'][0]['primitives']:
        if j['materials'][pr['material']]['name'] not in bahan: continue
        a, o = view(pr['attributes']['POSITION']); P = np.frombuffer(bytes(b[o:o + 12 * a['count']]), np.float32).reshape(-1, 3)
        a, o = view(pr['indices']); dt = np.uint16 if a['componentType'] == 5123 else np.uint32
        I = np.frombuffer(bytes(b[o:o + a['count'] * np.dtype(dt).itemsize]), dt).reshape(-1, 3)
        I = I[np.argsort(P[I].mean(1)[:, 2], kind='stable')]
        b[o:o + I.nbytes] = I.astype(dt).tobytes()
    open(path, 'wb').write(bytes(b))

if __name__ == '__main__':
    def jarak_min(P, r, lompat=6):
        from scipy.spatial import cKDTree
        tr = cKDTree(P); pr = tr.query_pairs(2 * r + .001, output_type='ndarray')
        pr = pr[np.abs(pr[:, 0] - pr[:, 1]) > lompat]
        return len(pr)
    print('usus halus: pasangan terlalu dekat =', jarak_min(UH, R_UH, 12), 'panjang %.2f m' % panjang(UH)[-1])
    out = os.path.join(sys.argv[1] if len(sys.argv) > 1 else '.', 'sistem_pencernaan.glb')
    print(tulis_glb(out, m, [aliran(), gerak_lambung(), buka(), tutup()], res=RES, segitiga=SEG, fps=24,
                    info={'nama': 'Sistem pencernaan', 'versi': '2.0', 'kategori': 'pelajaran'}))
    urutkan_transparan(out)
