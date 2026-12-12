"""Fotografer v2.0 (halus): fotografer perempuan berambut kuncir, kaus krem lengan pendek, rompi hijau zaitun berkantong
(cat, terbuka di depan), celana jin biru, sepatu kets putih, tali kamera merah di leher. Kamera berlensa panjang di tangan kanan,
tangan kiri menopang lensa (lengan dihitung dengan IK agar tangan tepat di kamera). Kantong, kancing, jahitan, tali, wajah = cat.
Tulang: 18 tulang standar. Klip: Diam (siap memotret), Jalan, Memotret (kamera diangkat ke mata, menekan tombol dua kali),
Melihat Hasil (menunduk melihat layar kamera sambil tersenyum).
python3 fotografer.py <folder_keluaran>"""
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


B = bahan({'kulit': '#c98f68', 'rambut': '#2b1b13', 'atas': '#f4efe4', 'bawah': '#3f5f8e', 'sepatu': '#ece7dc', 'sol': '#77705f',
           'rompi': '#6b7b52', 'rompi2': '#556341', 'jahit': '#2c3f66', 'tali': '#d0462f', 'sabuk': '#3a2a1c', 'logam': '#c7ced6',
           'kam': '#2a2d33', 'lensa': '#1b1d21', 'cincin': '#4b5159', 'kaca': '#1f4263', 'kilau': '#d8eefa', 'tombol': '#d0462f',
           'layar': '#16273f', 'kaos': '#ece7dc'},
          {'sepatu': .5, 'rambut': .65, 'logam': .3, 'rompi': .85, 'rompi2': .85, 'kam': .55, 'lensa': .4, 'cincin': .5, 'kaca': .1, 'kilau': .2,
           'tali': .8, 'layar': .2, 'sol': .8})
m = ModelWajah('Fotografer', B)
c = tubuh(m, dict(tinggi_total=1.66, lengan='pendek', bawah='celana', rambut='kuncir', bahu_lebar=.93, perut=.94))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 0; m.perhalus = 2; m.sisi_maks = .055
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k
inv = np.linalg.inv

# bahu: warna kaus menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .06 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- rompi (cat): menutup dada sampai pinggul, terbuka di depan tengah; kantong dada dan kantong bawah
def rompi(Q):
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    celah = np.where(z > 0, .036 * k - np.abs(x), -1.0)
    return np.maximum.reduce([np.abs(x) - .178 * k, .98 * k - y, y - 1.35 * k, celah])
m.cat(daerah(rompi, P(-.3, .9, -.3), P(.3, 1.5, .3)), 'rompi')
m.cat(elips(P(0, 1.445, .075), np.array([.062, .085, .12]) * k), 'kulit')           # leher bulat (kulit)
for s_ in (-1, 1):
    m.cat(kotak(P(s_ * .092, 1.265, .122), np.array([.075, .065, .08]) * k, .008 * k), 'rompi2')              # kantong dada
    m.cat(kotak(P(s_ * .1, 1.11, .122), np.array([.09, .085, .08]) * k, .008 * k), 'rompi2')                  # kantong bawah
# tali kamera merah di leher: pita V dari leher ke dada depan
for s_ in (-1, 1):
    A0 = np.array([s_ * .05, 1.43]) * k; A1 = np.array([s_ * .012, 1.2]) * k
    def tali(Q, A0=A0, A1=A1):
        d = A1 - A0; L = np.linalg.norm(d); u = d / L; nrm = np.array([-u[1], u[0]])
        r = Q[:, [0, 1]] - A0; along = r @ u; lat = r @ nrm
        return np.maximum.reduce([np.abs(lat) - .0125 * k, -along, along - L, .03 * k - Q[:, 2]])
    m.cat(daerah(tali, P(-.2, 1.1, 0), P(.2, 1.5, .3)), 'tali')
# jin: sabuk dan jahitan samping, lipatan ujung kaki, sepatu kets
sabuk(m, c, y=1.03, lebar=.026, bahan='sabuk')
m.cat(kotak((0, 1.03 * k, .1 * k), (.03 * k, .03 * k, .2), .004 * k), 'logam')
m.cat(daerah(lambda Q: np.maximum(Q[:, 1] - .105 * k, .0 - Q[:, 1]), P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .03 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')
kaus_kaki(m, c, .15, 'kaos')
# pengikat kuncir
m.cat(torus(H(0, .014, -.139), .043 * kh, .013 * kh, sumbu((0, -.13, -.05), (0, 0, 1))), 'tali')

# ---- IK: tangan tepat memegang kamera (kamera siap di dada; saat memotret naik ke depan mata)
def sudut_dasar(t, D=3.6): return pose_diam(t, D)
def fk_pose(o): return m.fk(gabung(o, kerangka=c['kerangka']))
def telapak(W, sn):
    b = 'tangan_' + sn; wr, d2 = c['arah_lengan'][sn][2], c['arah_lengan'][sn][4]
    return (W[b] @ inv(m.bind[b]) @ np.append(wr + d2 * .075 * k, 1.0))[:3]
def pose_lengan(o, sn, v):
    o = dict(o)
    o['lengan_atas_' + sn] = (v[0], v[1], v[2]); o['lengan_bawah_' + sn] = (v[3], v[4], 0); o['tangan_' + sn] = (v[5], 0, v[6])
    return o
def ik(sn, target, v0, lain, R_ref=None, w_R=.0, reg=.25):
    def res(v):
        W = fk_pose(pose_lengan(lain, sn, v)); out = [(telapak(W, sn) - target) / .01]
        if R_ref is not None: out.append((W['tangan_' + sn][:3, :3] - R_ref).ravel() * w_R)
        out.append(reg * (np.array(v) - np.array(v0))); return np.concatenate(out)
    v = least_squares(res, v0).x
    return v, fk_pose(pose_lengan(lain, sn, v))

KAM_A = P(0, 1.2, .225)           # pusat badan kamera, pose siap
KAM_B = P(0, 1.615, .205)         # pusat badan kamera, di depan mata
dasar0 = sudut_dasar(0.0)
vkn_A, W_A = ik('kanan', KAM_A + P(-.098, 0, 0), [-.9, 0, .2, -1.2, 0, 0, 0], dasar0)
lain_A = pose_lengan(dasar0, 'kanan', vkn_A)
vkr_A, W_A = ik('kiri', KAM_A + P(.012, -.075, .07), [-.7, 0, -.1, -1.3, 0, 0, 0], lain_A)
Rh_A = W_A['tangan_kanan'][:3, :3].copy()
lain_B0 = pose_lengan(pose_lengan(dasar0, 'kanan', vkn_A), 'kiri', vkr_A)
vkn_B, W_B = ik('kanan', KAM_B + P(-.098, 0, 0), vkn_A, dasar0, R_ref=Rh_A, w_R=2.0)
vkr_B, W_B = ik('kiri', KAM_B + P(.012, -.075, .07), vkr_A, pose_lengan(dasar0, 'kanan', vkn_B))
A_ANGKAT = {'kanan': np.array(vkn_B) - np.array(vkn_A), 'kiri': np.array(vkr_B) - np.array(vkr_A)}
# titik acuan kamera dalam ruang ikat: T = bind * inv(pose siap)
T_cam = m.bind['tangan_kanan'] @ inv(W_A['tangan_kanan'])
T3 = T_cam[:3, :3]
def cp(v): return (T_cam @ np.append(np.asarray(v, float), 1.0))[:3]

# ---- kamera (aksesori kaku di tangan kanan), dibangun di pose siap lalu dipindah ke ruang ikat
cam = Bagian(B, res=.0016, segitiga=7500); cam.perhalus = 2
def Z(dx, dy, dz): return cp(KAM_A + P(dx, dy, dz))
cam.tambah(kotak(Z(0, 0, 0), P(.15, .095, .07), .012 * k, T3), None, 'kam', k=.006)                       # badan
cam.tambah(kotak(Z(0, .062, -.003), P(.052, .032, .05), .009 * k, T3), None, 'kam', k=.006)               # bumbungan pentaprisma
cam.tambah(elips(Z(-.066, -.004, .002), P(.03, .056, .038), T3), None, 'kam', k=.012)                      # genggaman kanan
cam.tambah(silinder(Z(0, 0, .03), Z(0, 0, .052), .05 * k, .004 * k), None, 'cincin', k=.004)              # dudukan lensa
cam.tambah(silinder(Z(0, 0, .05), Z(0, 0, .16), .043 * k, .007 * k), None, 'lensa', k=.004)               # tabung lensa
cam.tambah(silinder(Z(0, 0, .15), Z(0, 0, .19), .052 * k, .008 * k), None, 'lensa', k=.004)               # tudung lensa
cam.tambah(silinder(Z(-.052, .0475, .01), Z(-.052, .062, .01), .011 * k, .003 * k), None, 'tombol', k=.004)  # tombol rana
cam.tambah(silinder(Z(.045, .0475, .01), Z(.045, .056, .01), .012 * k, .003 * k), None, 'cincin', k=.004)   # tombol putar
cam.tambah(kapsul(Z(.0, .09, -.01), Z(.0, .098, -.01), .012 * k, .014 * k), None, 'logam', k=.004)         # sepatu kilat
cam.cat(silinder(Z(0, 0, .088), Z(0, 0, .108), .06 * k, 0), 'cincin')                                      # cincin fokus
cam.cat(silinder(Z(0, 0, .1895), Z(0, 0, .22), .0395 * k, 0), 'kaca')                                      # kaca depan
cam.cat(elips(Z(.014, .014, .2), P(.011, .008, .02), T3), 'kilau')
cam.cat(kotak(Z(0, -.004, -.035), P(.09, .058, .012), .004 * k, T3), 'layar')                              # layar belakang
cam.cat(kotak(Z(-.066, .02, .037), P(.03, .038, .01), .004 * k, T3), 'kam')
m.pasang(cam, 'tangan_kanan')


# ---- klip
def tambah_sudut(d, ekstra):
    d = dict(d)
    for b, v in ekstra.items():
        a = list(d.get(b, (0, 0, 0))) + [0] * 6
        d[b] = tuple(x + y for x, y in zip(a[:6], list(v) + [0] * 6))
    return d

def dasar(t):
    o = sudut_dasar(t, 3.6)
    o = pose_lengan(o, 'kanan', vkn_A); o = pose_lengan(o, 'kiri', vkr_A)
    return tambah_sudut(o, {'lengan_atas_kanan': (.02 * gel(t, 3.6, 1, .6), 0, 0), 'lengan_atas_kiri': (.02 * gel(t, 3.6, 1, 1.2), 0, 0),
                            'kepala': (.03, 0, 0)})
def diam_siap(D=3.6):
    return ('Diam', D, lambda t: gabung(dasar(t), kerangka=c['kerangka']), True)

def kunci_lengan(sn, D, plateau_dari, plateau_sampai, tambahan=None):
    """kunci aksi untuk satu lengan: tiap sumbu bergerak dari pose siap ke pose B (selisih IK), lalu kembali."""
    dl = A_ANGKAT[sn]; out = {}
    peta = {'lengan_atas_' + sn: [('rx', 0), ('ry', 1), ('rz', 2)], 'lengan_bawah_' + sn: [('rx', 3), ('ry', 4)], 'tangan_' + sn: [('rx', 5), ('rz', 6)]}
    for b, ax in peta.items():
        out[b] = {a: [(0, 0), (plateau_dari, dl[i]), (plateau_sampai, dl[i]), (D, 0)] for a, i in ax}
    return out

def memotret(D=6.2):
    t0, t1 = 1.5, D - 1.5
    dk = lambda v: [(0, 0), (t0, v), (t1, v), (D, 0)]
    klik = [(0, 0), (t0, 0), (2.2, 0), (2.4, .22), (2.65, 0), (3.4, 0), (3.6, .22), (3.85, 0), (t1, 0), (D, 0)]
    kunci_b = {}
    kunci_b.update(kunci_lengan('kanan', D, t0, t1)); kunci_b.update(kunci_lengan('kiri', D, t0, t1))
    kunci_b['tangan_kanan']['rx'] = [(t, v) for (t, v) in [(0, 0), (t0, A_ANGKAT['kanan'][5])]] + [(t1, A_ANGKAT['kanan'][5]), (D, 0)]
    kunci_b['badan'] = {'rx': [(0, 0), (t0, -.05), (t1, -.05), (D, 0)]}
    kunci_b['kepala'] = {'rx': [(0, 0), (t0, -.08), (t1, -.08), (D, 0)], 'ry': [(0, 0), (t0, 0), (2.3, .0), (3.5, -.03), (D, 0)]}
    kunci_b['pinggul'] = {'rx': [(0, 0), (t0, .0), (D, 0)]}
    # tekan tombol: gerak kecil tangan kiri-lensa tidak perlu; sentak ringan seluruh kamera (recoil) lewat tangan kanan
    ex = kunci_b['tangan_kanan']['rx']
    kunci_b['tangan_kanan']['rx'] = [(t, v + (dict(klik).get(t, 0) * 0)) for t, v in ex]
    kunci_b['lengan_bawah_kanan']['rx'] = [(t, v) for t, v in kunci_b['lengan_bawah_kanan']['rx']]
    return aksi(c, 'Memotret', D, kunci_b, dasar=dasar, D_dasar=3.6, masuk=1.2, keluar=1.2)

def melihat_hasil(D=5.4):
    dk = lambda v: [(0, 0), (1.0, v), (D - 1.0, v), (D, 0)]
    senyum = [(0, 0), (1.0, 0), (2.0, .0), (2.7, -.12), (3.3, .0), (D - 1.0, 0), (D, 0)]
    jempol = [(0, 0), (1.0, 0)] + [(1.4 + .5 * i, (.08 if i % 2 == 0 else -.05)) for i in range(5)] + [(D - 1.0, 0), (D, 0)]
    return aksi(c, 'Melihat Hasil', D, {
        'kepala': {'rx': [(0, 0), (1.0, .42), (2.0, .42), (2.7, .3), (3.3, .42), (D - 1.0, .42), (D, 0)], 'ry': dk(.0), 'rz': [(0, 0), (1.0, .05), (D - 1.0, .05), (D, 0)]},
        'badan': {'rx': dk(.07)}, 'leher': {'rx': dk(0)} if False else {'rx': dk(.0)},
        'tangan_kiri': {'rx': jempol}, 'lengan_atas_kanan': {'rx': dk(.03)},
    }, dasar=dasar, D_dasar=3.6, masuk=1.0, keluar=1.0)


if __name__ == '__main__':
    klip = [diam_siap(3.6), jalan(c, 1.1), memotret(), melihat_hasil()]
    print(tulis_glb(os.path.join(sys.argv[1], 'fotografer.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=4400, info={'nama': 'Fotografer', 'versi': '2.0', 'kategori': 'profesi'}))
