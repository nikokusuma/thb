"""Pedagang Sayur v2.0 (halus): pedagang sayur keliling laki-laki berkulit sawo matang, rambut hitam pendek, kumis tipis,
kaus polo tosca dengan saku dada (cat), handuk merah kecil di bahu kiri, celana panjang biru keabuan, sabuk cokelat, sandal cokelat.
Memikul pikulan bambu di bahu kanan (tangan kanan menggenggam pikulan); di ujung depan keranjang tomat dan wortel,
di ujung belakang keranjang kol, terong dan bayam. Keranjang bergoyang lembut (tulang sendiri) saat berjalan.
Tulang: 18 tulang standar + 2 tulang keranjang. Klip: Diam, Jalan, Menawarkan Dagangan (tangan kiri di samping mulut, memanggil), Melambai.
python3 pedagang_sayur.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(_d, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut, kumis tetap tajam saat dilihat dari dekat)."""
    pusat = None; radius = .2; lanjut = 2
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl <= s.lanjut: return super()._perhalus_batas(V, F, N, res)
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c_ in s.cat_list:
            dc = c_['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c_['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        near &= (L > res * .5) & (np.linalg.norm(C - s.pusat, axis=1) < s.radius)
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#a9714a', 'rambut': '#1b1511', 'atas': '#2e93a1', 'bawah': '#46526a', 'sepatu': '#7a5535', 'sol': '#4a3320',
           'saku': '#257a87', 'garis': '#f4f1e6', 'sabuk': '#4c3220', 'emas': '#e0b640', 'handuk': '#d8473b',
           'bambu': '#c9a45a', 'bambu2': '#8a6a30', 'tali': '#e3d3a4', 'keranjang': '#d2a55c', 'keranjang2': '#9c6b2f',
           'tomat': '#d9352c', 'wortel': '#ef7d1f', 'daun': '#3f9d47', 'kol': '#a6d478', 'terong': '#5b2d70', 'bayam': '#2f8a3c'},
          {'sepatu': .55, 'rambut': .65, 'emas': .4, 'bambu': .5, 'tali': .8, 'keranjang': .85, 'keranjang2': .85,
           'tomat': .35, 'terong': .3, 'wortel': .5, 'kol': .6})
m = ModelWajah('Pedagang Sayur', B)
c = tubuh(m, dict(tinggi_total=1.68, lengan='pendek', bawah='celana', rambut='pendek', bahu_lebar=1.0, perut=1.06))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.perhalus = 2; m.lanjut = 1
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# ---- kumis tipis, saku dada, handuk di bahu kiri, sabuk, sol sandal
m.cat(elips(H(0, -.044, .106), np.array([.032, .0075, .04]) * kh), 'rambut')
m.cat(kotak(P(.09, 1.30, .125), np.array([.07, .075, .08]) * k, .004 * k), 'saku')
m.cat(kotak(P(.09, 1.3375, .125), np.array([.07, .008, .08]) * k, .002 * k), 'garis')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0] - .135 * k) - .042 * k, Q[:, 1] - 1.47 * k, 1.17 * k - Q[:, 1]]),
             P(.05, 1.1, -.3), P(.22, 1.55, .3)), 'handuk')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0] - .135 * k) - .006 * k, Q[:, 1] - 1.47 * k, 1.175 * k - Q[:, 1]]),
             P(.05, 1.1, -.3), P(.22, 1.55, .3)), 'garis')
sabuk(m, c, y=1.03, lebar=.03, bahan='sabuk')
m.cat(kotak(P(0, 1.03, .126), np.array([.034, .03, .08]) * k, .004 * k), 'emas')
m.cat(daerah(lambda Q: Q[:, 1] - .03 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')

# ---- pikulan bambu di bahu kanan (sejajar sumbu Z), melengkung sedikit karena beban
XP = -.17 * k; YP = 1.466 * k; LZ = .74; DR = .045
def yp(z): return YP - DR * (z / LZ) ** 2
pts = [np.array([XP, yp(z), z]) for z in np.linspace(-LZ, LZ, 25)]
pk = Bagian(B, res=.0018, segitiga=2200); pk.perhalus = 0
pk.tambah(tabung_jalur(pts, .0205), None, 'bambu', k=.004)
for sg in (-1, 1):
    pk.tambah(elips(np.array([XP, yp(sg * LZ), sg * (LZ + .006)]), (.027, .027, .03)), None, 'bambu2', k=.006)
for z0 in (-.5, -.25, .25, .5):
    pk.cat(daerah(lambda Q, z0=z0: np.abs(Q[:, 2] - z0) - .006, (XP - .1, 0, z0 - .1), (XP + .1, 2, z0 + .1)), 'bambu2')
m.pasang(pk, 'badan')

# ---- dua keranjang yang menggantung: tulang sendiri (poros di ujung pikulan) agar bisa bergoyang
TALI_P = .40; RIM_R = .205; TINGGI = .15
def keranjang(sg, isi):
    zc = sg * LZ; hub = np.array([XP, yp(zc) - .012, zc]); y_r = hub[1] - TALI_P
    nama = 'keranjang_depan' if sg > 0 else 'keranjang_belakang'
    m.tulang(nama, 'badan', tuple(hub))
    tl = Bagian(B, res=.0022, segitiga=1900); tl.perhalus = 0
    tl.tambah(elips(hub, (.016, .014, .016)), None, 'tali', k=.004)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        tl.tambah(kapsul(hub, np.array([XP + dx * (RIM_R - .012), y_r + .004, zc + dz * (RIM_R - .012)]), .0058), None, 'tali', k=.004)
    m.pasang(tl, nama)
    ks = Bagian(B, res=.003, segitiga=5000); ks.perhalus = 0                                     # wadah anyaman: bibir cokelat tua, badan satu bahan (permukaan mulus)
    ks.tambah(kerucut_elips(y_r, y_r - TINGGI, (RIM_R, RIM_R), (.15, .15), .012, c=(XP, zc)), None, 'keranjang', k=.006)
    ks.tambah(torus(np.array([XP, y_r, zc]), RIM_R, .014), None, 'keranjang2', k=.004)           # bibir keranjang
    m.pasang(ks, nama)
    kr = Bagian(B, res=.0035, segitiga=2400); kr.perhalus = 0
    isi(kr, XP, y_r, zc)
    m.pasang(kr, nama)

def isi_depan(kr, x0, y_r, zc):
    # tomat di sisi -x (menjauh dari bahu), seikat wortel di sisi +x
    for (dx, dz, dy) in ((-.13, -.07, .033), (-.07, -.115, .033), (-.12, .05, .033), (-.06, .0, .037), (-.04, .105, .033), (-.16, .0, .03),
                         (-.1, -.04, .075), (-.1, .06, .072), (-.05, -.075, .07)):
        p = np.array([x0 + dx, y_r + dy, zc + dz]); kr.tambah(elips(p, (.042, .037, .042)), None, 'tomat', k=.004)
        kr.tambah(elips(p + np.array([0, .033, 0]), (.016, .008, .016)), None, 'daun', k=.004)   # kelopak hijau kecil
    # wortel sejajar sumbu Z, pangkal berdaun mengarah ke luar (+z)
    for (dx, dy) in ((.02, .024), (.065, .024), (.11, .024), (.043, .064), (.088, .064)):
        a = np.array([x0 + dx, y_r + dy, zc + .06]); b = np.array([x0 + dx, y_r + dy - .008, zc - .16])
        kr.tambah(kapsul(a, b, .022, .007), None, 'wortel', k=.004)
        lf = a + np.array([0, .008, .085]); kr.tambah(kapsul(a + np.array([0, 0, .01]), lf, .015, .008), None, 'daun', k=.006)
        kr.tambah(elips(lf + np.array([0, .004, .03]), (.016, .012, .035)), None, 'daun', k=.01)

def isi_belakang(kr, x0, y_r, zc):
    for (dx, dz) in ((-.075, -.06), (.085, -.04)):                  # dua kol bulat
        kr.tambah(elips(np.array([x0 + dx, y_r + .05, zc + dz]), (.08, .07, .08)), None, 'kol', k=.006)
    # tiga terong rebah, pangkal berkelopak hijau
    for (x1, z1, x2, z2, dy) in ((.0, .10, .05, -.12, .055), (.07, .12, .12, -.1, .035), (.12, .11, .16, -.1, .06)):
        a = np.array([x0 + x1, y_r + dy, zc + z1]); b = np.array([x0 + x2, y_r + dy, zc + z2])
        kr.tambah(kapsul(a, b, .031, .016), None, 'terong', k=.004)
        kr.tambah(elips(a + (a - b) / np.linalg.norm(a - b) * .004, (.027, .02, .027)), None, 'daun', k=.006)
    # seikat bayam di tepi keranjang
    for (dx, dz, rz) in ((-.1, .1, -.5), (-.04, .125, -.15), (.03, .13, .2)):
        p = np.array([x0 + dx, y_r + .03, zc + dz]); kr.tambah(elips(p, (.03, .018, .07), np.array(rotz(rz))), None, 'bayam', k=.012)

keranjang(+1, isi_depan)
keranjang(-1, isi_belakang)

# ---- klip
P_KANAN = dict(lengan_atas_kanan=(-.679, .088, .46), lengan_bawah_kanan=(-1.782, .109, 0), tangan_kanan=(-.538, .136, -.087))
P_KIRI = dict(lengan_atas_kiri=(-1.24, -.407, -.66), lengan_bawah_kiri=(-2.087, .234, 0), tangan_kiri=(-.201, .157, .364))

def goyang(o, t, D, jalan=False):
    """Keranjang menggantung bergoyang lembut mengikuti langkah/napas."""
    if jalan:
        ph = 2 * np.pi * t / D
        for nm, s_ in (('keranjang_depan', 1), ('keranjang_belakang', -1)):
            o[nm] = (.05 * np.sin(2 * ph + .5 + (0 if s_ > 0 else .5)), 0, .035 * np.sin(ph + .4 + (0 if s_ > 0 else np.pi * .5)), 0, .011 * np.cos(2 * ph + .4), 0)
    else:
        o['keranjang_depan'] = (.012 * gel(t, D, 1, .3), 0, .01 * gel(t, D, 1, 1.4))
        o['keranjang_belakang'] = (-.012 * gel(t, D, 1, .3), 0, .01 * gel(t, D, 1, 2.2))
    return o

def pose_siap(t, D=3.6):
    o = pose_diam(t, D); o.update(P_KANAN)
    o['lengan_atas_kanan'] = (P_KANAN['lengan_atas_kanan'][0] + .006 * gel(t, D, 1, .3), .088, .46)
    return goyang(o, t, D)

def pose_jalan_s(t, D=1.2):
    o = pose_jalan(t, D, A=.34)
    ph = 2 * np.pi * t / D
    o['badan'] = (.04 + .012 * np.cos(2 * ph), -.07 * np.sin(ph), -.015 * np.cos(2 * ph))     # badan tidak banyak memutar: pikulan stabil
    o.update(P_KANAN)
    o['lengan_atas_kiri'] = (.3 * np.sin(ph - .25), 0, -.34 + .03)
    return goyang(o, t, D, jalan=True)

D_T = 4.4
def menawarkan():
    D = D_T
    b = pose_siap(0.0, 3.6)
    add = lambda nm, i, v: v - b[nm][i]
    ua, la, ta = P_KIRI['lengan_atas_kiri'], P_KIRI['lengan_bawah_kiri'], P_KIRI['tangan_kiri']
    def lt(v, a=1.0, b_=1.0): return [(0, 0), (a, v), (D - b_, v), (D, 0)]
    kk = {
        'lengan_atas_kiri': {'rx': lt(add('lengan_atas_kiri', 0, ua[0]), 1.2, 1.2), 'ry': lt(ua[1], 1.2, 1.2), 'rz': lt(add('lengan_atas_kiri', 2, ua[2]), 1.2, 1.2)},
        'lengan_bawah_kiri': {'rx': lt(add('lengan_bawah_kiri', 0, la[0]), 1.2, 1.2), 'ry': lt(la[1], 1.2, 1.2)},
        'tangan_kiri': {'rx': lt(ta[0], 1.3, 1.2), 'ry': lt(ta[1], 1.3, 1.2), 'rz': lt(add('tangan_kiri', 2, ta[2]), 1.3, 1.2)},
        'kepala': {'rx': [(0, 0), (1.3, -.1), (1.8, -.3), (2.15, -.14), (2.6, -.3), (3.0, -.14), (3.4, -.1), (D, 0)]},
        'badan': {'rx': [(0, 0), (1.3, -.03), (1.8, -.07), (2.15, -.03), (2.6, -.07), (3.0, -.03), (3.4, -.03), (D, 0)]},
    }
    return aksi(c, 'Menawarkan Dagangan', D, kk, dasar=pose_siap, D_dasar=3.6, masuk=.9, keluar=.9)

D_L = 3.4
def melambai():
    D = D_L
    b = pose_siap(0.0, 3.6)['lengan_atas_kiri']
    w = [(i * D / 10, (.32 if i % 2 else -.32) if 2 <= i <= 8 else 0) for i in range(11)]
    kk = {
        'lengan_atas_kiri': {'rz': [(0, 0), (D * .25, 1.5), (D * .75, 1.5), (D, 0)], 'rx': [(0, 0), (D * .25, -.25), (D * .75, -.25), (D, 0)]},
        'lengan_bawah_kiri': {'rz': [(t, (1.3 + v) if 0 < t < D else 0) for t, v in w]},
        'tangan_kiri': {'rz': [(t + .08, v * .6) for t, v in w[:-1]] + [(D, 0)]},
        'kepala': {'rz': [(0, 0), (D * .3, -.08), (D * .7, -.08), (D, 0)], 'rx': [(0, 0), (D * .4, -.05), (D, 0)]},
    }
    return aksi(c, 'Melambai', D, kk, dasar=pose_siap, D_dasar=3.6, masuk=.45, keluar=.55)

if __name__ == '__main__':
    kr = c['kerangka']
    klip = [('Diam', 3.6, lambda t: gabung(pose_siap(t, 3.6), kerangka=kr), True),
            ('Jalan', 1.2, lambda t: gabung(pose_jalan_s(t, 1.2), kerangka=kr), True), menawarkan(), melambai()]
    print(tulis_glb(os.path.join(sys.argv[1], 'pedagang_sayur.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0058, segitiga=5200, info={'nama': 'Pedagang Sayur', 'versi': '2.0', 'kategori': 'profesi'}))
