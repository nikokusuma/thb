"""Ilmuwan v2.0 (halus): ilmuwati perempuan berkulit sawo muda, rambut hitam disanggul, kacamata pelindung oranye didorong ke dahi, jas lab putih
berkancing dengan blus ungu, celana abu kebiruan, sepatu kets kuning. Tangan kanan memegang labu Erlenmeyer berisi cairan hijau, tangan kiri
memegang kaca pembesar. Kancing, saku, pena, papan nama, tali kacamata, wajah = cat. Tulang: 18 tulang standar.
Klip: Diam, Jalan, Mengamati (kaca pembesar dibawa ke depan mata), Mengocok Labu (labu diputar kecil sambil diamati).
python3 ilmuwan.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(_d, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
from orang_umum import *
import fast_simplification as _fs
_simp_asli = _fs.simplify
def _simp(V, F, r, **kw):
    """Penyederhanaan lebih halus (agg rendah): tidak ada segitiga lancip panjang di kain bendera dan topi."""
    return _simp_asli(V, F, r, agg=4, **kw)
_fs.simplify = _simp


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut tetap tajam saat dilihat dari dekat)."""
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
        dekat = np.linalg.norm(C - s.pusat, axis=1) < s.radius
        for p2, r2 in getattr(s, 'zona', []): dekat |= np.linalg.norm(C - p2, axis=1) < r2
        near &= (L > res * .5) & dekat
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#c98d62', 'rambut': '#14100e', 'atas': '#7a4fa6', 'bawah': '#3b4150', 'sepatu': '#f2c23c', 'sol': '#f4f1e8',
           'jas': '#f5f7f9', 'garis': '#c3ccd6', 'biru': '#2f6fd1', 'tali': '#1f9ba8', 'bingkai': '#f08a2c', 'logam': '#c9d0d8',
           'papan': '#2a9d8f', 'kancing': '#c3ccd6', 'cairan': '#3fc95a'},
          {'sepatu': .5, 'rambut': .65, 'logam': .28, 'bingkai': .45, 'jas': .7, 'cairan': .25})
B['kaca'] = mat('#d4eff8', .06, 0, None, .3)
m = ModelWajah('Ilmuwan', B)
c = tubuh(m, dict(tinggi_total=1.64, jas=True, lengan='panjang', bawah='celana', rambut='sanggul', bahu_lebar=.93, perut=.94))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .1 * k; m.lanjut = 1; m.zona = [(np.array([0, 1.43, .09]) * k, .075 * k)] + [(np.array([0, y, .13]) * k, .03 * k) for y in (1.12, 1.03, .94)]; m.perhalus = 3; m.sisi_maks = .06
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

m.tambah(elips(H(0, .155, -.115), np.array([.062, .06, .058]) * kh), 'kepala', 'rambut', k=.03, lentur=.02)   # sanggul tinggi di atas tali kacamata

# ---- detail jas lab (semua cat): leher V blus ungu, belahan, kancing, saku, papan nama, pena
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - 1.19 * k) * .55, 1.19 * k - Q[:, 1],
                                          Q[:, 1] - 1.45 * k, .02 * k - Q[:, 2]]), (-.2, 1.1, 0), (.2, 1.5, .3)), 'atas')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (Q[:, 1] - 1.34 * k) * .75, 1.34 * k - Q[:, 1],
                                          Q[:, 1] - 1.45 * k, .02 * k - Q[:, 2]]), (-.2, 1.3, 0), (.2, 1.5, .3)), 'kulit')
for y in (1.12, 1.03, .94):
    m.cat(elips((.0, y * k, .14 * k), (.0125 * k, .0125 * k, .06)), 'kancing')                 # kancing
m.cat(kotak((.085 * k, 1.28 * k, .13 * k), (.07 * k, .008 * k, .08)), 'garis')               # saku dada
m.cat(kotak((.087 * k, 1.325 * k, .13 * k), (.0105 * k, .07 * k, .08)), 'biru')              # pena di saku
m.cat(kotak((-.092 * k, 1.325 * k, .13 * k), (.05 * k, .02 * k, .1)), 'papan')               # papan nama (tanpa tulisan)
m.cat(daerah(lambda Q: Q[:, 1] - .03 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')            # sol sepatu
# tali kacamata melingkar di kepala
m.cat(daerah(lambda Q: np.abs(Q[:, 1] - (HC[1] + .097 * kh)) - .013 * kh, H(-.3, .06, -.3), H(.3, .14, .3)), 'tali')

# ---- kacamata pelindung didorong ke dahi (aksesori kaku di kepala): dua bingkai bulat oranye, kaca bening, jembatan
nG = np.array([0, np.sin(.45), np.cos(.45)])
kg = Bagian(B, res=.0013, segitiga=2600); kg.perhalus = 1
for s_ in (-1, 1):
    cg = H(s_ * .05, .10, .09) + nG * .008 * kh
    kg.tambah(torus(cg, .037 * kh, .0072 * kh, sumbu(nG)), None, 'bingkai', k=.002)
    kg.tambah(elips(cg, np.array([.0345, .0345, .0035]) * kh, np.stack([[1, 0, 0], np.cross(nG, [1, 0, 0]), nG], 1)), None, 'kaca', k=.001)
kg.tambah(kapsul(H(-.045, .10, .09) + nG * .008 * kh, H(.045, .10, .09) + nG * .008 * kh, .0055 * kh), None, 'bingkai', k=.002)
m.pasang(kg, 'kepala')

def kerangka_tangan(sn):
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    s_ = SISI[sn]
    n = np.array([-s_ * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
    return wr, d2, n, np.stack([n, d2, zf], 1), zf

# ---- labu Erlenmeyer di tangan kanan: leher dipegang, badan menggantung; kaca bening + cairan hijau di dalam
wrR, d2R, nR, RR, zfR = kerangka_tangan('kanan')
G = wrR + d2R * .07 * k; u = zfR
fl = Bagian(B, res=.0016, segitiga=2200); fl.perhalus = 1
fl.tambah(kapsul(G - u * .14 * k, G - u * .02 * k, .062 * k, .017 * k), None, 'kaca', k=.004)
fl.tambah(kapsul(G - u * .03 * k, G + u * .072 * k, .017 * k, .0165 * k), None, 'kaca', k=.003)
fl.tambah(torus(G + u * .075 * k, .0205 * k, .0042 * k, sumbu(u)), None, 'kaca', k=.002)
m.pasang(fl, 'tangan_kanan')
cr = Bagian(B, res=.0013, segitiga=1400); cr.perhalus = 1
cr.tambah(kapsul(G - u * .135 * k, G - u * .098 * k, .053 * k, .041 * k), None, 'cairan', k=.004)
m.pasang(cr, 'tangan_kanan')

# ---- kaca pembesar di tangan kiri: gagang dipegang, cincin perak + kaca bening di atasnya
wrL, d2L, nL, RL, zfL = kerangka_tangan('kiri')
GL = wrL + d2L * .07 * k; uL = zfL
CL = GL + uL * .205 * k
kp = Bagian(B, res=.0012, segitiga=2400); kp.perhalus = 1
kp.tambah(kapsul(GL - uL * .05 * k, GL + uL * .125 * k, .0155 * k, .0125 * k), None, 'papan', k=.003)
kp.tambah(kapsul(GL + uL * .11 * k, CL - uL * .05 * k, .0125 * k, .0115 * k), None, 'logam', k=.003)
kp.tambah(torus(CL, .058 * k, .0078 * k, sumbu(d2L)), None, 'logam', k=.002)
kp.tambah(elips(CL, np.array([.053, .053, .0035]) * k, np.stack([nL, zfL, d2L], 1)), None, 'kaca', k=.001)
m.pasang(kp, 'tangan_kiri')

# ---- klip
def pose_diam_i(t, D=3.6):
    """Diam: dua lengan menekuk, labu di kanan dan kaca pembesar di kiri dibawa di depan dada."""
    o = pose_diam(t, D)
    o['lengan_atas_kanan'] = (-.32 + .02 * gel(t, D, 1, .6), 0, .26)
    o['lengan_bawah_kanan'] = (-1.22 - .03 * gel(t, D, 1, .1), 0, 0)
    o['tangan_kanan'] = (.08, 0, 0)
    o['lengan_atas_kiri'] = (-.32 + .02 * gel(t, D, 1, .1), 0, -.26)
    o['lengan_bawah_kiri'] = (-1.22 - .03 * gel(t, D, 1, .6), 0, 0)
    o['tangan_kiri'] = (.08, 0, 0)
    return o

def pose_jalan_i(t, D=1.1):
    o = pose_jalan(t, D)
    ph = 2 * np.pi * t / D
    o['lengan_atas_kanan'] = (-.32 + .05 * np.sin(ph - .25), 0, .26)
    o['lengan_bawah_kanan'] = (-1.22 - .06 * np.sin(ph - .6), 0, 0)
    o['tangan_kanan'] = (.08, 0, 0)
    o['lengan_atas_kiri'] = (-.32 + .05 * np.sin(ph + np.pi - .25), 0, -.26)
    o['lengan_bawah_kiri'] = (-1.22 - .06 * np.sin(ph + np.pi - .6), 0, 0)
    o['tangan_kiri'] = (.08, 0, 0)
    return o

def lt(D, a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]

def mengamati(D=6.0, ua=(-.62, -.34), fb=(-.28, -.5), hd=(.12, -.15)):
    """Lengan kiri naik membawa kaca pembesar ke depan mata, digeser pelan kiri-kanan sambil kepala mengangguk mengamati."""
    geser = [(0, 0), (1.6, 0), (2.4, .07), (3.3, -.07), (4.2, .05), (D - 1.2, 0), (D, 0)]
    return aksi(c, 'Mengamati', D, {
        'lengan_atas_kiri': {'rx': lt(D, 1.6, 1.2, ua[0]), 'rz': [(t, ua[1] * (1 if 0 < t < D else 0) * min(1, t / 1.6, (D - t) / 1.2) + v) for t, v in geser]},
        'lengan_bawah_kiri': {'rx': lt(D, 1.6, 1.2, fb[0]), 'ry': lt(D, 1.6, 1.2, fb[1])},
        'kepala': {'rx': lt(D, 1.6, 1.2, hd[0]), 'ry': lt(D, 1.6, 1.2, hd[1])},
        'badan': {'rx': lt(D, 1.6, 1.2, .05)},
    }, masuk=1.3, keluar=1.1, dasar=pose_diam_i, D_dasar=3.6)

def mengocok(D=6.0):
    """Lengan kanan mengangkat labu, diputar kecil melingkar (3 putaran) sambil kepala menunduk mengamati cairan, lalu diturunkan."""
    ts = np.arange(0, D + 1e-6, .2)
    def env(t): return float(ss(min(1, max(0, (t - 1.5) / .5))) * ss(min(1, max(0, (D - 1.2 - t) / .5))))
    w = 2 * np.pi * 3 / (D - 3.2)
    cx = [(float(t), .11 * env(t) * np.sin(w * (t - 1.5))) for t in ts]
    cz = [(float(t), .11 * env(t) * np.cos(w * (t - 1.5)) - .11 * env(t)) for t in ts]
    return aksi(c, 'Mengocok Labu', D, {
        'lengan_atas_kanan': {'rx': lt(D, 1.5, 1.2, -.3)},
        'lengan_bawah_kanan': {'rx': cx, 'rz': cz},
        'tangan_kanan': {'rx': [(t, v * .6) for t, v in cx]},
        'kepala': {'rx': lt(D, 1.5, 1.2, .2), 'ry': lt(D, 1.5, 1.2, .12)},
        'badan': {'rx': lt(D, 1.5, 1.2, .04)},
    }, masuk=1.3, keluar=1.1, dasar=pose_diam_i, D_dasar=3.6)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    res = float(sys.argv[2]) if len(sys.argv) > 2 else .0058
    klip = [('Diam', 3.6, lambda t: gabung(pose_diam_i(t, 3.6), kerangka=c['kerangka']), True),
            ('Jalan', 1.1, lambda t: gabung(pose_jalan_i(t, 1.1), kerangka=c['kerangka']), True), mengamati(), mengocok()]
    print(tulis_glb(os.path.join(out, 'ilmuwan.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=res, segitiga=3300, info={'nama': 'Ilmuwan', 'versi': '2.0', 'kategori': 'profesi'}))
