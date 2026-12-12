"""Petugas Kebersihan v2.0 (halus): petugas kebersihan laki-laki, topi jingga berpelindung, kemeja hijau lengan panjang berpita pantul perak (cat),
celana abu tua, bot karet hitam, sarung tangan karet kuning (cat). Sapu lidi bergagang bambu (ruas bambu, kepala lidi berlajur, tali pengikat)
di tangan kanan; tangan kiri ikut memegang gagang saat menyapu (lengan dihitung dengan IK agar tangan tepat di gagang).
Tulang: 18 tulang standar. Klip: Diam (bersandar pada sapu), Jalan (menenteng sapu), Menyapu (badan condong, menyapu kiri-kanan, sapu terangkat
saat ditarik kembali), Melambai (menyapa dengan tangan kiri).
python3 petugas_kebersihan.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *
from scipy.optimize import least_squares


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut tetap tajam saat dilihat dari dekat)."""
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


class Tabung(Bagian):
    """Pipa mulus mengikuti jalur titik (gagang bambu): cincin teratur, normal analitik, tutup ujung."""
    def __init__(s, mats, jalur, radius, bahan, sisi=16, tutup=True):
        super().__init__(mats)
        s.jalur = np.asarray(jalur, float); s.radius = np.broadcast_to(np.asarray(radius, float), (len(s.jalur),)).copy()
        s.bahan, s.sisi, s.tutup = bahan, sisi, tutup
    def mesh(s, res=None, segitiga=None):
        P = s.jalur; n = len(P); S = s.sisi
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        up = np.array([1., 0, 0]) if abs(T[0, 0]) < .9 else np.array([0, 0, 1.])
        Nn = np.cross(T[0], up); Nn /= np.linalg.norm(Nn); frames = []
        for i in range(n):
            Nn = Nn - (Nn @ T[i]) * T[i]; Nn /= np.linalg.norm(Nn); frames.append((Nn.copy(), np.cross(T[i], Nn)))
        th = 2 * np.pi * np.arange(S) / S
        V = []; Nr = []
        for i in range(n):
            a, b = frames[i]
            for j in range(S):
                d = np.cos(th[j]) * a + np.sin(th[j]) * b
                V.append(P[i] + d * s.radius[i]); Nr.append(d)
        F = []
        for i in range(n - 1):
            for j in range(S):
                a0, a1 = i * S + j, i * S + (j + 1) % S; b0, b1 = a0 + S, a1 + S
                F += [[a0, b0, b1], [a0, b1, a1]]
        if s.tutup:
            for end, idx0, sg in ((0, 0, -1), (1, (n - 1) * S, 1)):
                c = len(V); V.append(P[0] if end == 0 else P[-1]); Nr.append(sg * T[0 if end == 0 else -1])
                base = len(V)
                for j in range(S):
                    V.append(V[idx0 + j]); Nr.append(sg * T[0 if end == 0 else -1])
                for j in range(S):
                    a, b = base + j, base + (j + 1) % S
                    F.append([c, b, a] if sg > 0 else [c, a, b])
        V = np.array(V); Nr = np.array(Nr); F = np.array(F, np.int64)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if ((fn * Nr[F[:, 0]]).sum(1) < 0).mean() > .5: F = F[:, ::-1].copy()
        return V, F, Nr, np.full(len(F), s.matidx[s.bahan])


class Kepala_lidi(Bagian):
    """Kepala sapu lidi: benda putar (profil jari-jari r(s)) dengan lajur lidi bergantian dan pita tali; normal analitik."""
    def __init__(s, mats, G, u, profil, label_seg, k, sisi=48):
        super().__init__(mats)
        s.G, s.u, s.profil, s.label_seg, s.k, s.sisi = np.asarray(G, float), np.asarray(u, float), profil, label_seg, k, sisi
    def mesh(s, res=None, segitiga=None):
        u = s.u / np.linalg.norm(s.u); tmp = np.array([1., 0, 0]) if abs(u[0]) < .9 else np.array([0, 0, 1.])
        e1 = np.cross(u, tmp); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1)
        pr = np.asarray(s.profil, float) * s.k; n = len(pr); S = s.sisi
        ds, dr = np.gradient(pr[:, 0]), np.gradient(pr[:, 1])
        nr = ds; ns = -dr; nn = np.hypot(nr, ns); nr, ns = nr / nn, ns / nn
        th = 2 * np.pi * np.arange(S) / S
        V = []; Nr = []
        for i in range(n):
            for j in range(S):
                d = np.cos(th[j]) * e1 + np.sin(th[j]) * e2
                V.append(s.G + u * pr[i, 0] + d * pr[i, 1]); Nr.append(d * nr[i] + u * ns[i])
        F = []; lab = []
        for i in range(n - 1):
            base = s.label_seg[i]
            for j in range(S):
                a0, a1 = i * S + j, i * S + (j + 1) % S; b0, b1 = a0 + S, a1 + S
                nm = base if base not in ('lidi', 'lidi2') else (('lidi2' if (j // 2) % 2 == 0 else 'lidi') if base == 'lidi' else 'lidi2')
                F += [[a0, a1, b1], [a0, b1, b0]]; lab += [s.matidx[nm]] * 2
        V = np.array(V); Nr = np.array(Nr); F = np.array(F, np.int64)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if ((fn * Nr[F[:, 0]]).sum(1) < 0).mean() > .5: F = F[:, ::-1].copy()
        return V, F, Nr, np.array(lab)


B = bahan({'kulit': '#946243', 'rambut': '#1b140f', 'atas': '#2f8a63', 'atas2': '#276f50', 'bawah': '#38414f', 'sepatu': '#25282d', 'sol': '#8f8a7a',
           'pantul': '#e3e8ea', 'topi': '#ee7a2a', 'topi2': '#c25a18', 'sabuk': '#2b2a28', 'logam': '#bdc4cb', 'sarung': '#f0c32e',
           'bambu': '#c9a45c', 'ruas': '#9a7a3c', 'lidi': '#cfae72', 'lidi2': '#a67f45', 'tali': '#6a4a2a'},
          {'sepatu': .5, 'rambut': .65, 'atas': .85, 'atas2': .85, 'topi': .6, 'topi2': .65, 'sarung': .45, 'bambu': .5, 'ruas': .55,
           'lidi': .85, 'lidi2': .85, 'tali': .85, 'pantul': .35, 'sol': .8, 'logam': .3})
m = ModelWajah('Petugas Kebersihan', B)
c = tubuh(m, dict(tinggi_total=1.66, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=1.04, perut=1.1))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .15 * k; m.lanjut = 1; m.perhalus = 2; m.sisi_maks = .06
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k
inv = np.linalg.inv
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)

# bahu: warna kemeja menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- kemeja: pita pantul perak melingkar dada dan perut, pita di lengan atas (cat bidang rata), kantong dada
def pita_badan(Q):
    ho = lambda yc, w: np.maximum(np.abs(Q[:, 1] - yc * k) - w * k / 2, np.abs(Q[:, 0]) - .2 * k)
    return np.minimum(ho(1.2, .04), ho(1.055, .04))
m.cat(daerah(pita_badan, P(-.3, 1.0, -.3), P(.3, 1.3, .3)), 'pantul')
for sn in ('kanan', 'kiri'):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    def pita_lengan(Q, sh=sh, d=d):
        p = Q - sh; al = p @ d; rad = np.linalg.norm(p - np.outer(al, d), axis=1)
        return np.maximum(np.abs(al - .17 * k) - .02 * k, rad - .08 * k)
    m.cat(daerah(pita_lengan, sh - P(.2, .3, .2), sh + P(.2, .1, .2)), 'pantul')
m.cat(elips(P(0, 1.458, .075), np.array([.056, .062, .12]) * k), 'kulit')                       # leher bulat (kulit)
m.cat(kotak(P(.092, 1.275, .122), np.array([.07, .07, .08]) * k, .008 * k), 'atas2')            # kantong dada
sabuk(m, c, y=1.01, lebar=.03, bahan='sabuk')
m.cat(kotak((0, 1.01 * k, .1 * k), (.036 * k, .033 * k, .2), .004 * k), 'logam')
# bot karet hitam (sampai betis), sol terang; sarung tangan karet kuning
m.cat(daerah(lambda Q: Q[:, 1] - .23 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .03 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')
for sn in ('kanan', 'kiri'):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    m.cat(kapsul(wr - d2 * .012 * k, wr + d2 * .125 * k, .058 * k), 'sarung')
# alis tebal
for s_ in (-1, 1):
    m.cat(elips(H(s_ * .047, .044, .107), np.array([.03, .0075, .04]) * kh), 'rambut')

# ---- topi jingga berpelindung (aksesori kaku di kepala): kubah + pelindung depan + kancing atas
tp = Bagian(B, res=.0013, segitiga=9000); tp.perhalus = 0
tp.tambah(elips(H(0, .062, -.03), np.array([.134, .125, .165]) * kh), None, 'topi', k=.008)
tp.tambah(elips(H(0, .082, .15), np.array([.086, .0105, .078]) * kh, rotx(.22)), None, 'topi2', k=.012)
tp.tambah(elips(H(0, .185, -.03), np.array([.0125, .011, .0125]) * kh), None, 'topi2', k=.008)
tp.kurang(kotak(H(0, .062 - .5, 0), (1.0 * kh, 1.0 * kh, 1.0 * kh), .002), k=.004)
m.pasang(tp, 'kepala')

# ---- sapu lidi: dibangun di pose Diam (dunia) lalu dipindah ke ruang ikat tangan kanan
G_N = P(-.235, .012, .205)              # pusat dasar kepala sapu
U_N = unit([.035, 1.0, -.075])          # arah gagang (dari dasar ke ujung atas)
S_R, S_L, S_TOP = .98 * k, 1.18 * k, 1.24 * k      # letak genggaman kanan, kiri, ujung gagang (sepanjang gagang dari dasar)

SISI_ = SISI
def zf_ikat(sn):
    s = SISI_[sn]; a = c['sudut_a']; d2 = c['arah_lengan'][sn][4]
    n = np.array([-s * np.cos(a), -np.sin(a), 0.0]); zf = np.cross(n, d2)
    return zf * (np.sign(zf[2]) if zf[2] != 0 else 1)
def fk_pose(o): return m.fk(gabung(o, kerangka=c['kerangka']))
def telapak(W, sn):
    b = 'tangan_' + sn; wr, d2 = c['arah_lengan'][sn][2], c['arah_lengan'][sn][4]
    return (W[b] @ inv(m.bind[b]) @ np.append(wr + d2 * .075 * k, 1.0))[:3]
def sumbu_gen(W, sn): return W['tangan_' + sn][:3, :3] @ zf_ikat(sn)
def pose_lengan(o, sn, v):
    o = dict(o)
    o['lengan_atas_' + sn] = (v[0], v[1], v[2]); o['lengan_bawah_' + sn] = (v[3], v[4], 0); o['tangan_' + sn] = (v[5], 0, v[6])
    return o
def vec_dari(o, sn):
    ua, lb, h = o['lengan_atas_' + sn], o['lengan_bawah_' + sn], o['tangan_' + sn]
    return np.array([ua[0], ua[1], ua[2], lb[0], lb[1], h[0], h[2]], float)
def tambah_sudut(d, ekstra):
    d = dict(d)
    for b, v in ekstra.items():
        a = list(d.get(b, (0, 0, 0))) + [0] * 6
        d[b] = tuple(x + y for x, y in zip(a[:6], list(v) + [0] * 6))
    return d

def ik_genggam(sn, pos_target, arah, lain, v0, reg=.15):
    """Tangan sn: telapak tepat di pos_target, sumbu genggam sejajar 'arah' (dicoba dua tanda, ambil yang lebih baik)."""
    best = None
    for sg in (-1, 1):
        def res(v):
            W = fk_pose(pose_lengan(lain, sn, v))
            return np.concatenate([(telapak(W, sn) - pos_target) / .01, (sumbu_gen(W, sn) - sg * arah) * 8, reg * (np.array(v) - np.array(v0))])
        r = least_squares(res, v0, max_nfev=80)
        if best is None or r.cost < best[0].cost: best = (r, sg)
    return best[0].x, best[1], best[0].cost

dasar0 = pose_diam(0.0, 3.6)
v_kiri_istirahat = vec_dari(dasar0, 'kiri')
# Diam: tangan kanan memegang gagang pada S_R
vR_D, sg_R, cost_R = ik_genggam('kanan', G_N + U_N * S_R, U_N, dasar0, [-.9, 0, .2, -1.2, 0, 0, 0])
W_D = fk_pose(pose_lengan(dasar0, 'kanan', vR_D)); Wh0 = W_D['tangan_kanan']
T_b = m.bind['tangan_kanan'] @ inv(Wh0)
def cp(v): return (T_b @ np.append(np.asarray(v, float), 1.0))[:3]
def cd(v): return T_b[:3, :3] @ np.asarray(v, float)

def sapu_nyata(W):
    M = W['tangan_kanan'] @ inv(Wh0)
    return (M @ np.append(G_N, 1))[:3], M[:3, :3] @ U_N

def ik_sapu(foot_t, u_t, lain, v0s, reg=.03):
    """Banyak titik awal -> ambil solusi terbaik."""
    best = None
    for v0 in v0s:
        def res(v):
            W = fk_pose(pose_lengan(lain, 'kanan', v)); f, u = sapu_nyata(W)
            return np.concatenate([(f - foot_t) / .005, (u - u_t) * 20, reg * (np.array(v) - np.array(v0))])
        r = least_squares(res, v0, max_nfev=120)
        if best is None or r.cost < best.cost: best = r
    W = fk_pose(pose_lengan(lain, 'kanan', best.x)); f, u = sapu_nyata(W)
    return best.x, np.linalg.norm(f - foot_t), np.linalg.norm(u - u_t)


# ---- sapu (bind): gagang bambu + ruas, kepala lidi (benda putar), pita tali
Gb, ub = cp(G_N), cd(U_N)
R_G = .0135 * k
gagang = Tabung(B, [Gb + ub * s * k for s in np.linspace(.3, S_TOP / k, 8)], R_G, 'bambu', sisi=14)
gagang._res, gagang._segitiga = .002, 800
m.pasang(gagang, 'tangan_kanan')
for sr in (.5, .72, 1.08, 1.21):
    rg = Tabung(B, [Gb + ub * (sr - .012) * k, Gb + ub * (sr + .012) * k], R_G * 1.2, 'ruas', sisi=14)
    rg._res, rg._segitiga = .002, 200
    m.pasang(rg, 'tangan_kanan')
# profil: (s, r) dalam satuan k; pita tali pada s .308-.372 (jari-jari sedikit lebih besar)
profil = [(0, 0), (0, .08), (.004, .112), (.013, .128), (.06, .126), (.12, .113), (.2, .092), (.28, .068),
          (.308, .060), (.314, .0665), (.366, .0545), (.372, .048), (.40, .0435), (.44, .0385), (.47, .0345), (.4725, .03), (.4725, .012)]
lab_seg = ['lidi2'] * 3 + ['lidi'] * 5 + ['tali'] * 3 + ['lidi'] * 5
assert len(lab_seg) == len(profil) - 1
kep = Kepala_lidi(B, Gb, ub, profil, lab_seg, k)
kep._res, kep._segitiga = .002, 2000
m.pasang(kep, 'tangan_kanan')


# ---- klip
vR_D = np.array(vR_D)
def dasar(t):
    o = pose_diam(t, 3.6)
    o = pose_lengan(o, 'kanan', vR_D)
    return tambah_sudut(o, {'lengan_atas_kanan': (.015 * gel(t, 3.6, 1, .6), 0, 0), 'kepala': (.02, 0, 0)})
def diam_sapu(D=3.6):
    return ('Diam', D, lambda t: gabung(dasar(t), kerangka=c['kerangka']), True)

# Jalan: sapu ditenteng, dasar sapu terangkat; lengan kanan diam, lengan kiri mengayun
vR_C, _, _ = ik_genggam('kanan', G_N + P(0, .12, 0) + U_N * S_R, U_N, dasar0, vR_D)
def jalan_sapu(D=1.1):
    return ('Jalan', D, lambda t: gabung(pose_lengan(pose_jalan(t, D), 'kanan', vR_C), kerangka=c['kerangka']), True)

# Menyapu: sapu diayun kiri-kanan di lantai; dua tangan di gagang
PHI0, A_S, LEAN, KAP = -.12, .5, .40, .6
R_S = .66 * k
def target_sapu(phi, lift):
    foot = np.array([np.sin(phi) * .66, .056 + lift, np.cos(phi) * .66]) * k
    u = unit([-.45 * np.sin(phi), 1.0, -.45 * np.cos(phi)])
    return foot, u
def badan_sapu(phi):
    return {'badan': (LEAN, KAP * phi, 0), 'kepala': (-.12, .4 * phi, 0)}
def solusi_sapu(phi, lift, v0Rs, v0L):
    lain = tambah_sudut(dasar0, badan_sapu(phi))
    foot, u = target_sapu(phi, lift)
    vR, ef, eu = ik_sapu(foot, u, lain, v0Rs)
    W = fk_pose(pose_lengan(lain, 'kanan', vR)); f, ua = sapu_nyata(W)
    vL, sg, cost = ik_genggam('kiri', f + ua * S_L, ua, lain, v0L)
    WL = fk_pose(pose_lengan(pose_lengan(lain, 'kanan', vR), 'kiri', vL))
    eL = np.linalg.norm(telapak(WL, 'kiri') - (f + ua * S_L))
    return vR, vL, ef, eu, eL

N_PER, DT, T0, N_SIKLUS = 8, .3, 1.4, 3
def hitung_sapu():
    uniq = []; vR, vL = vR_D, v_kiri_istirahat
    for i in range(N_PER):
        w = 2 * np.pi * i / N_PER
        phi = PHI0 + A_S * np.sin(w); lift = .035 * (1 - np.cos(w)) / 2
        cand = [vR, vR_D, vR_C] + ([uniq[0][2]] if uniq else [])
        vR, vL, ef, eu, eL = solusi_sapu(phi, lift, cand, vL)
        uniq.append((phi, lift, vR.copy(), vL.copy(), ef, eu, eL))
    # putaran kedua: tiap sampel dicoba ulang dengan tetangga sebagai titik awal (kelancaran antar kunci)
    for it in range(2):
        for i in range(N_PER):
            phi, lift = uniq[i][0], uniq[i][1]
            cand = [uniq[i][2], uniq[(i - 1) % N_PER][2], uniq[(i + 1) % N_PER][2]]
            vR, vL, ef, eu, eL = solusi_sapu(phi, lift, cand, uniq[(i - 1) % N_PER][3] if False else uniq[i][3])
            if ef + eu * .3 <= uniq[i][4] + uniq[i][5] * .3: uniq[i] = (phi, lift, vR.copy(), vL.copy(), ef, eu, eL)
    hasil = []
    for i in range(N_PER * N_SIKLUS + 1):
        u_ = uniq[i % N_PER]
        hasil.append((T0 + i * DT, u_[0], u_[2], u_[3], u_[4], u_[5], u_[6]))
    return hasil

def menyapu():
    hs = hitung_sapu(); D = hs[-1][0] + T0
    ks = lambda f, d0=0.0: [(0, 0)] + [(h[0], f(h)) for h in hs] + [(D, 0)]
    kb = {}
    for sn, idx in (('kanan', 2), ('kiri', 3)):
        base = vR_D if sn == 'kanan' else v_kiri_istirahat
        peta = {'lengan_atas_' + sn: [('rx', 0), ('ry', 1), ('rz', 2)], 'lengan_bawah_' + sn: [('rx', 3), ('ry', 4)], 'tangan_' + sn: [('rx', 5), ('rz', 6)]}
        for b, ax in peta.items():
            kb[b] = {a: ks(lambda h, i=i, idx=idx, base=base: h[idx][i] - base[i]) for a, i in ax}
    kb['badan'] = {'rx': ks(lambda h: LEAN), 'ry': ks(lambda h: KAP * h[1])}
    kb['kepala'] = {'rx': ks(lambda h: -.12), 'ry': ks(lambda h: .4 * h[1])}
    return aksi(c, 'Menyapu', D, kb, dasar=dasar, D_dasar=3.6, masuk=T0 - .05, keluar=T0 - .05), hs

def melambai(D=3.2):
    s = SISI['kiri']
    w = [(i * D / 10, (.32 if i % 2 else -.32) if 2 <= i <= 8 else 0) for i in range(11)]
    return aksi(c, 'Melambai', D, {
        'lengan_atas_kiri': {'rz': [(0, 0), (D * .25, s * 1.5), (D * .75, s * 1.5), (D, 0)], 'rx': [(0, 0), (D * .25, -.25), (D * .75, -.25), (D, 0)]},
        'lengan_bawah_kiri': {'rz': [(t, (s * 1.3 + v) if 0 < t < D else 0) for t, v in w]},
        'tangan_kiri': {'rz': [(t + .08, v * .6) for t, v in w[:-1]] + [(D, 0)]},
        'kepala': {'rz': [(0, 0), (D * .3, -s * .08), (D * .7, -s * .08), (D, 0)], 'rx': [(0, 0), (D * .4, -.05), (D, 0)]},
        'badan': {'rz': [(0, 0), (D * .3, -s * .03), (D * .7, -s * .03), (D, 0)]},
    }, dasar=dasar, D_dasar=3.6, masuk=.45, keluar=.55)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'uji':
        print('vR_D', np.round(vR_D, 3), 'sg', sg_R, 'cost', cost_R)
        W = fk_pose(pose_lengan(dasar0, 'kanan', vR_D)); f, u = sapu_nyata(W); print('Diam foot err', np.linalg.norm(f - G_N), 'axis err', np.linalg.norm(u - U_N))
        print('vR_C', np.round(vR_C, 3)); W = fk_pose(pose_lengan(dasar0, 'kanan', vR_C)); f, u = sapu_nyata(W)
        print('carry foot', np.round(f / k, 3), 'u', np.round(u, 3))
        kl, hs = menyapu()
        for h in hs[:9]: print('t %.2f phi %.2f err foot %.4f axis %.4f kiri %.4f' % (h[0], h[1], h[4], h[5], h[6]))
        print('maks err', max(h[4] for h in hs), max(h[5] for h in hs), max(h[6] for h in hs))
        sys.exit()
    kl, hs = menyapu()
    klip = [diam_sapu(3.6), jalan_sapu(1.1), kl, melambai()]
    print(tulis_glb(os.path.join(sys.argv[1], 'petugas_kebersihan.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0054, segitiga=5400, info={'nama': 'Petugas Kebersihan', 'versi': '2.0', 'kategori': 'profesi'}))
