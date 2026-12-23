"""Apoteker v2.0 (halus): apoteker perempuan, jas laboratorium putih panjang di atas blus hijau, celana biru tua, sepatu cokelat, rambut
disanggul, kacamata bulat berbingkai ungu tua (cat), tanda nama (cat). Di tangan kiri ia memegang lumpang keramik (mangkuk, kaki bulat,
pita hijau), di tangan kanan alu kayu berkepala keramik yang bertumpu di dasar lumpang. Posisi tangan dihitung dengan IK agar genggaman
pas di sisi lumpang dan di batang alu pada semua klip.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Meracik Obat (alu diputar menumbuk di lumpang), Menyajikan Obat (lumpang disodorkan ke depan).
python3 apoteker.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *
from scipy.optimize import least_squares


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, kacamata, tanda nama tetap tajam) tanpa menambah segitiga di badan."""
    pusat = None; radius = .2; lanjut = 2; zona = (); pilih = None; pilih2 = None; pilih3 = None
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl <= s.lanjut: return super()._perhalus_batas(V, F, N, res)
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        if s._lvl == s.lanjut + 1:
            for c_ in s.cat_list:
                dc = c_['b'].d(C); near |= np.abs(dc) < L * .7
                dv = c_['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
                near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
            dz = np.linalg.norm(C - s.pusat, axis=1) < s.radius
            for pz, rz_ in s.zona: dz |= np.linalg.norm(C - pz, axis=1) < rz_
            near &= (L > res * .5) & dz
        if s.pilih is not None: near |= s.pilih(C) & (L > .016)
        if s.pilih2 is not None: near |= s.pilih2(C) & (L > .013)
        if s.pilih3 is not None: near |= s.pilih3(C) & (L > .0095)
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#d29a73', 'rambut': '#2c1b14', 'atas': '#f5f6f3', 'blus': '#2f9e7a', 'bawah': '#2f4558', 'sepatu': '#5a3b2b',
           'garis': '#c5cdc9', 'tag': '#bfe6d6', 'bingkai': '#4a2f44', 'lumpang': '#dcd5c5', 'lumpang2': '#9c9483', 'serbuk': '#f1e7c6',
           'kayu': '#b07a46', 'hias': '#2f9e7a'},
          {'sepatu': .5, 'rambut': .7, 'atas': .65, 'lumpang': .35, 'lumpang2': .6, 'serbuk': .9, 'kayu': .55, 'bingkai': .4})
m = ModelWajah('Apoteker', B)
c = tubuh(m, dict(tinggi_total=1.62, lengan='panjang', bawah='celana', rambut='sanggul', bahu_lebar=.93, perut=.93))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.lanjut = 1; m.perhalus = 3; m.sisi_maks = .07
m.pilih = lambda C: ((np.abs(C[:, 1] - .79 * k) < .05 * k) & (np.linalg.norm(C[:, [0, 2]], axis=1) < .27 * k))   # tepi bawah jas: dipecah lebih halus agar rapi
m.pilih2 = lambda C: (np.linalg.norm(C - HC, axis=1) < .15 * k)                                                   # kepala: permukaan lebih halus
m.zona = [(np.array([0, .85, 0]) * k, .3 * k), (np.array([0, 1.2, .06]) * k, .22 * k)]
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# ---- jas laboratorium: badan & lengan putih dari tubuh(); bagian bawah (rok jas) dibuat sendiri, sedikit melebar agar tepi bawah
#      bebas dari paha (tepi rapi, tanpa gerigi), ikut paha kiri/kanan lewat bobot_rok
m.tambah(elips(P(0, .97, 0), np.array([.162, .116, .106]) * k), 'pinggul', 'atas', k=.05, lentur=.08, prioritas=.02)
m.tambah(kerucut_elips(1.06 * k, .79 * k, (.145 * k, .098 * k), (.212 * k, .142 * k), .02 * k), 'pinggul', 'atas', k=.012, lentur=.06, prioritas=.012)
m.rok = dict(prim=len(m.tambah_list) - 1, y_atas=.92 * k, y_bawah=.79 * k)
m.kait_bobot = [bobot_rok]

# ---- detail jas (semua CAT): kerah V blus hijau, leher, belahan, kancing, saku, tanda nama
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - 1.19 * k) * .55, 1.19 * k - Q[:, 1],
                                          Q[:, 1] - 1.45 * k, .02 * k - Q[:, 2]]), P(-.2, 1.1, 0), P(.2, 1.5, .3)), 'blus')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - 1.34 * k) * .75, 1.34 * k - Q[:, 1],
                                          Q[:, 1] - 1.45 * k, .02 * k - Q[:, 2]]), P(-.2, 1.3, 0), P(.2, 1.5, .3)), 'kulit')
m.cat(kotak(P(.012, 1.0, .14), np.array([.008, .38, .1]) * k), 'garis')                                       # belahan jas
for y in (1.15, 1.05, .95):
    m.cat(elips(P(.03, y, .14), np.array([.0115, .0115, .06]) * k), 'garis')                                    # kancing
m.cat(kotak(P(.085, 1.2, .13), np.array([.07, .009, .08]) * k), 'garis')                                   # saku dada
for s_ in (-1, 1):
    m.cat(kotak(P(s_ * .1, .93, .14), np.array([.075, .013, .1]) * k), 'garis')                               # saku bawah
m.cat(kotak(P(.1, 1.3, .12), np.array([.085, .05, .1]) * k, .01 * k), 'tag')                                      # tanda nama
m.cat(kotak(P(.1, 1.283, .12), np.array([.062, .009, .1]) * k), 'hias')

# ---- kacamata bulat (cat): dua lingkar, jembatan hidung, tangkai ke telinga
for s_ in (-1, 1):
    e = H(s_ * .046, .004, .115)
    m.cat(daerah(lambda Q, e=e: np.maximum(np.abs(np.hypot(Q[:, 0] - e[0], Q[:, 1] - e[1]) - .038 * kh) - .0052 * kh, .06 * kh - (Q[:, 2] - HC[2])),
                 HC - .3, HC + .3), 'bingkai')
    m.cat(daerah(lambda Q, s_=s_: np.maximum.reduce([np.abs(Q[:, 1] - (HC[1] + .012 * kh)) - .0046 * kh, .084 * kh - np.abs(Q[:, 0]),
                                                      np.abs(Q[:, 0]) - .119 * kh, (Q[:, 2] - HC[2]) - .1 * kh, -(Q[:, 2] - HC[2]) - .005 * kh,
                                                      -s_ * Q[:, 0]]), HC - .3, HC + .3), 'bingkai')
m.cat(kotak(H(0, .01, .118), np.array([.007, .0042, .02]) * kh), 'bingkai')                                   # jembatan hidung

# ---- IK: posisi tangan saat memegang lumpang (kiri) dan alu (kanan), semua dalam koordinat dunia pose pegang
W0 = m.W0(); iW0 = {n: np.linalg.inv(W0[n]) for n in m.names}
def fk(off):
    W = {}
    for n in m.names:
        p = m.parent[n]
        w = W0[n] if p is None else W[p] @ iW0[p] @ W0[n]
        W[n] = w @ off[n] if n in off else w
    return W
BASE = pose_diam(0.0, 4.0)
def W_dari(arm):
    p = dict(BASE); p.update(arm)
    return fk(gabung(p, kerangka=c['kerangka']))
INFO = {}
for sn, s in SISI.items():
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    n = np.array([-s * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2])
    INFO[sn] = dict(pc=wr + d2 * .075 * k, n=n, zf=zf)
m.pilih3 = lambda C: (np.linalg.norm(C - INFO['kanan']['pc'], axis=1) < .075 * k) | (np.linalg.norm(C - INFO['kiri']['pc'], axis=1) < .075 * k)   # tangan: halus
def arm_dict(sn, x):
    return {'lengan_atas_' + sn: (x[0], x[1], x[2]), 'lengan_bawah_' + sn: (x[3], x[4], 0.0), 'tangan_' + sn: (x[5], x[6], x[7])}
def dunia(W, sn, pb):
    M = W['tangan_' + sn] @ iW0['tangan_' + sn]; return M[:3, :3] @ pb + M[:3, 3]
def vek(W, sn, vb):
    M = W['tangan_' + sn] @ iW0['tangan_' + sn]; return M[:3, :3] @ vb
LB = np.array([-2.3, -1.3, -1.7, -2.7, -1.7, -1.1, -1.1, -1.1]); UB = np.array([.9, 1.3, 1.7, 0.0, 1.7, 1.1, 1.1, 1.1])
REST = {'kanan': np.array([-.55, .1, .3, -1.5, 0, 0, 0, 0.]), 'kiri': np.array([-.55, -.1, -.3, -1.5, 0, 0, 0, 0.])}
def ik(sn, titik_b, target, ori=None, x0=None, ref=None, w_ori=.4, reg=.06, w_ref=0.0):
    """titik_b: titik pada kerangka tangan (bind); target: posisi dunia; ori = [(vektor_bind, vektor_dunia)]"""
    X_REST = REST[sn]; ref = X_REST if ref is None else ref
    def res(x):
        W = W_dari(arm_dict(sn, x))
        r = [10 * (dunia(W, sn, tb) - tg) for tb, tg in zip(titik_b, target)]
        for vb, vt in (ori or []): r.append(w_ori * (vek(W, sn, vb) - vt))
        r.append(reg * (x - X_REST)); r.append(w_ref * (x - ref))
        return np.concatenate(r)
    sol = least_squares(res, X_REST if x0 is None else x0, bounds=(LB, UB))
    W = W_dari(arm_dict(sn, sol.x))
    err = max(np.linalg.norm(dunia(W, sn, tb) - tg) for tb, tg in zip(titik_b, target))
    return sol.x, err

ZC = .31; BRY = 1.05                      # sumbu lumpang/alu: x = 0, z = ZC; bibir lumpang pada y = BRY
O_ = np.array([0, BRY, ZC])
UP = np.array([0, 1., 0]); KIRI_N = np.array([-1., 0, 0]); KANAN_N = np.array([1., 0, 0])
hand_L = O_ + np.array([.085, -.028, 0]); hand_R = O_ + np.array([0, .09, 0])
xL, eL = ik('kiri', [INFO['kiri']['pc']], [hand_L], [(INFO['kiri']['n'], KIRI_N), (INFO['kiri']['zf'], UP)])
xR, eR = ik('kanan', [INFO['kanan']['pc']], [hand_R], [(INFO['kanan']['n'], KANAN_N), (INFO['kanan']['zf'], UP)])
print('IK pegang: galat kiri %.4f kanan %.4f m' % (eL, eR))
HOLD = {}; HOLD.update(arm_dict('kiri', xL)); HOLD.update(arm_dict('kanan', xR))
WH = W_dari(HOLD)
def M_tangan(sn): return WH['tangan_' + sn] @ iW0['tangan_' + sn]          # bind -> dunia (pose pegang)

def bind_bentuk(shape, sn):
    """Bentuk yang didefinisikan di koordinat dunia pose pegang -> koordinat bind tulang tangan."""
    M = M_tangan(sn); R_, t_ = M[:3, :3], M[:3, 3]; iM = np.linalg.inv(M)
    lo, hi = shape.lo, shape.hi
    cr = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    cb = (iM[:3, :3] @ cr.T).T + iM[:3, 3]
    return Bentuk(lambda Q: shape.d(Q @ R_.T + t_), cb.min(0) - .003, cb.max(0) + .003)

# ---- lumpang (tangan kiri): mangkuk keramik, dinding tebal, kaki bulat, pita hijau, serbuk obat di dasar
outer = elips(O_, np.array([.072, .064, .072])); inner = elips(O_ + np.array([0, .002, 0]), np.array([.058, .052, .058]))
bowl = Bentuk(lambda Q: smax(smax(outer.d(Q), Q[:, 1] - O_[1], .003), -inner.d(Q), .004), O_ - .08, O_ + .08)
foot = silinder(O_ + np.array([0, -.075, 0]), O_ + np.array([0, -.054, 0]), .033, .007)
mt = Bagian(B, res=.0022, segitiga=3600); mt.perhalus = 0
mt.tambah(bind_bentuk(bowl, 'kiri'), None, 'lumpang', k=.003)
mt.tambah(bind_bentuk(foot, 'kiri'), None, 'lumpang', k=.012)
cav = elips(O_ + np.array([0, .002, 0]), np.array([.0605, .0545, .0605]))
mt.cat(bind_bentuk(Bentuk(lambda Q: np.maximum(cav.d(Q), Q[:, 1] - O_[1] - .001), O_ - .08, O_ + .08), 'kiri'), 'lumpang2')
mt.cat(bind_bentuk(Bentuk(lambda Q: np.maximum(cav.d(Q), Q[:, 1] - (O_[1] - .026)), O_ - .08, O_ + .08), 'kiri'), 'serbuk')
mt.cat(bind_bentuk(Bentuk(lambda Q: np.abs(Q[:, 1] - (O_[1] - .03)) - .0095, O_ - .09, O_ + .09), 'kiri'), 'hias')
m.pasang(mt, 'tangan_kiri')

# ---- alu (tangan kanan): kepala keramik, batang kayu, kenop kecil
kepala_a = elips(O_ + np.array([0, -.016, 0]), np.array([.03, .033, .03]))
batang = kapsul(O_ + np.array([0, -.016, 0]), O_ + np.array([0, .14, 0]), .0165, .0115)
kenop = elips(O_ + np.array([0, .148, 0]), np.array([.0175, .0175, .0175]))
al = Bagian(B, res=.0018, segitiga=1400); al.perhalus = 1
al.tambah(bind_bentuk(batang, 'kanan'), None, 'kayu', k=.003)
al.tambah(bind_bentuk(kepala_a, 'kanan'), None, 'lumpang', k=.012)
al.tambah(bind_bentuk(kenop, 'kanan'), None, 'kayu', k=.006)
al.cat(bind_bentuk(Bentuk(lambda Q: np.abs(Q[:, 1] - (O_[1] + .028)) - .0055, O_ - .06, O_ + .06), 'kanan'), 'hias')
m.pasang(al, 'tangan_kanan')

# ---- klip
def dasar_pegang(t, D=4.0):
    o = pose_diam(t, D)
    for b, v in HOLD.items(): o[b] = v
    return o

def diam_p(D=4.0):
    return ('Diam', D, lambda t: gabung(dasar_pegang(t, D), kerangka=c['kerangka']), True)

def jalan_p(D=1.1):
    def fn(t):
        p = pose_jalan(t, D)
        for b, v in HOLD.items(): p[b] = v
        p['badan'] = (p['badan'][0], p['badan'][1] * .5, p['badan'][2] * .5)
        return gabung(p, kerangka=c['kerangka'])
    return ('Jalan', D, fn, True)

# titik alu (dunia, pose pegang) yang dipakai untuk mengatur gerak
S_KEPALA, S_UJUNG = -.016, .148
tb_R = [np.linalg.inv(M_tangan('kanan'))[:3, :3] @ (O_ + np.array([0, s_, 0])) + np.linalg.inv(M_tangan('kanan'))[:3, 3] for s_ in (S_KEPALA, S_UJUNG)]
tb_L = INFO['kiri']['pc']

def kunci_dari(daftar, sn_pre='kanan'):
    """daftar = [(t, x_lengan(8))] -> kamus kurva kunci selisih dari pose pegang."""
    h = xR if sn_pre == 'kanan' else xL
    out = {}
    names = [('lengan_atas_' + sn_pre, ('rx', 'ry', 'rz'), (0, 1, 2)), ('lengan_bawah_' + sn_pre, ('rx', 'ry'), (3, 4)), ('tangan_' + sn_pre, ('rx', 'ry', 'rz'), (5, 6, 7))]
    for bone, ax, idx in names:
        out[bone] = {a: [(t, float(x[i] - h[i])) for t, x in daftar] for a, i in zip(ax, idx)}
    return out

def meracik(D=7.0):
    """Alu diputar menumbuk di lumpang: pangkal alu bergerak di dasar, ujungnya melingkar (empat putaran), kepala menunduk."""
    ts = np.arange(1.0, 6.0001, 1 / 12); sample = [(0, xR)]; x_prev = xR
    th = .27; pivot = O_
    for t in ts:
        ph = 2 * np.pi * (t - 1.0) / 1.0
        amp = ss(np.clip((t - 1.0) / .5, 0, 1)) * ss(np.clip((6.0 - t) / .5, 0, 1))
        a = np.array([np.sin(th * amp) * np.cos(ph), np.cos(th * amp), np.sin(th * amp) * np.sin(ph)])
        tg = [pivot + a * S_KEPALA, pivot + a * S_UJUNG]
        x, e = ik('kanan', tb_R, tg, [(INFO['kanan']['n'], KANAN_N + 0 * a)], x0=x_prev, ref=x_prev, w_ori=.08, reg=.02, w_ref=.04)
        sample.append((t, x)); x_prev = x
    sample.append((D, xR))
    kd = kunci_dari(sample, 'kanan')
    kd['kepala'] = {'rx': [(0, 0), (1.0, .3), (6.0, .3), (D, 0)], 'ry': [(0, 0), (1.5, -.08), (3.5, .08), (5.5, -.08), (D, 0)]}
    kd['badan'] = {'rx': [(0, 0), (1.0, .07), (6.0, .07), (D, 0)]}
    return aksi(c, 'Meracik Obat', D, kd, dasar=dasar_pegang, masuk=1.0, keluar=1.0)

def menyajikan(D=6.0):
    """Lumpang dan alu disodorkan ke depan (menunjukkan obat yang selesai diracik), kepala terangkat tersenyum, lalu kembali."""
    geser = lambda f: np.array([0, .05, .13]) * f
    ts = np.arange(1.0, 5.0001, 1 / 6); sL = [(0, xL)]; sR = [(0, xR)]; pl, pr = xL, xR
    for t in ts:
        f = ss(np.clip((t - 1.0) / 1.0, 0, 1)) * ss(np.clip((5.0 - t) / 1.0, 0, 1))
        g = geser(f)
        xl_, el_ = ik('kiri', [tb_L], [hand_L + g], [(INFO['kiri']['n'], KIRI_N), (INFO['kiri']['zf'], UP)], x0=pl, ref=pl, w_ref=.04)
        xr_, er_ = ik('kanan', tb_R, [O_ + g + np.array([0, S_KEPALA, 0]), O_ + g + np.array([0, S_UJUNG, 0])],
                      [(INFO['kanan']['n'], KANAN_N), (INFO['kanan']['zf'], UP)], x0=pr, ref=pr, w_ref=.04)
        sL.append((t, xl_)); sR.append((t, xr_)); pl, pr = xl_, xr_
    sL.append((D, xL)); sR.append((D, xR))
    kd = kunci_dari(sL, 'kiri'); kd.update(kunci_dari(sR, 'kanan'))
    kd['kepala'] = {'rx': [(0, 0), (1.2, -.12), (4.8, -.12), (D, 0)], 'ry': [(0, 0), (2.0, .12), (4.0, -.1), (D, 0)]}
    kd['badan'] = {'rx': [(0, 0), (1.5, .06), (4.5, .06), (D, 0)]}
    return aksi(c, 'Menyajikan Obat', D, kd, dasar=dasar_pegang, masuk=1.0, keluar=1.0)

if __name__ == '__main__':
    klip = [diam_p(), jalan_p(), meracik(), menyajikan()]
    print(tulis_glb(os.path.join(sys.argv[1], 'apoteker.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0052, segitiga=4800, info={'nama': 'Apoteker', 'versi': '2.0', 'kategori': 'profesi'}))
