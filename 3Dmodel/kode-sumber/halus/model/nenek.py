"""Nenek v2.0 (halus): rambut putih bersanggul, kacamata, kebaya ungu muda berkancing emas,
kain batik cokelat panjang bergaris emas, sandal cokelat. Sedikit bungkuk.
python3 nenek.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *

B = bahan({'kulit': '#c48961', 'rambut': '#dcd8d2', 'atas': '#baa4d6', 'bawah': '#794b27', 'sepatu': '#593827',
           'motif': '#d5a338', 'aksen': '#3a2a20', 'kancing': '#d8a438'},
          {'sepatu': .45, 'rambut': .75, 'aksen': .4, 'kancing': .35})
del B['pipi']
m = Model('Nenek', B)
c = tubuh(m, dict(tinggi_total=1.50, lengan='panjang', bawah='rok', rok_bawah=.15, rok_lebar=1.0,
                  rambut='sanggul', bahu_lebar=.92, perut=1.0))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k

def H(x, y, z): return HC + np.array([x, y, z]) * kh

# ---- sanggul lebih jelas
m.tambah(elips(H(0, .04, -.15), np.array([.072, .066, .06]) * kh), 'kepala', 'rambut', k=.02, lentur=.02)
# ---- kacamata (cat)
ey = H(0, .003, 0)[1]
def kacamata(P):
    x = P[:, 0] / kh; y = (P[:, 1] - ey) / kh; z = (P[:, 2] - HC[2]) / kh
    ring = np.minimum(np.abs(np.hypot(x - .042, y) - .029), np.abs(np.hypot(x + .042, y) - .029)) - .0045
    jemb = np.maximum(np.abs(x) - .013, np.abs(y - .006) - .0035)
    depan = np.minimum(ring, jemb) + np.where(z > .06, 0, 1)
    gagang = np.maximum.reduce([np.abs(y - .01) - .0038, .07 - np.abs(x), z - .085, -.01 - z])
    return np.minimum(depan, gagang) * kh
m.cat(daerah(kacamata, HC - .2 * kh, HC + .2 * kh), 'aksen')
# ---- kebaya: kancing emas di depan + garis tepi
kancing(m, c, (1.36, 1.27, 1.18, 1.09), x=.0, z=.13, r=.0095)
m.cat(daerah(lambda P: np.maximum.reduce([np.abs(np.abs(P[:, 0]) - (1.43 * k - P[:, 1]) * .2) - .006 * k,
                                          1.04 * k - P[:, 1], P[:, 1] - 1.43 * k, .03 * k - P[:, 2]]),
             (-.2, .9 * k, 0), (.2, 1.5 * k, .3)), 'motif')
# ---- kain batik: selendang pinggang + garis emas di bawah
def garis(y0, w):
    return daerah(lambda P: np.maximum(np.abs(P[:, 1] - y0 * k) - w * k, np.hypot(P[:, 0], P[:, 2]) - .3 * k),
                  (-.4, (y0 - w - .02) * k, -.4), (.4, (y0 + w + .02) * k, .4))
# pinggul: tonjolan paha di sisi pinggul ikut warna kain
for s_ in (-1, 1):
    m.cat(kapsul(np.array([s_ * .092, .93, 0]) * k, np.array([s_ * .095, .70, .002]) * k, .095 * k, .085 * k), 'bawah')
for y0, w in ((.985, .018),):
    m.cat(garis(y0, w), 'motif')
# tepi bawah kain (pinggiran) bergaris emas
m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 1] - .172 * k) - .04 * k, .8 - np.hypot(P[:, 0] / (.2 * k), P[:, 2] / (.15 * k))]),
             (-.4, .1 * k, -.4), (.4, .25 * k, .4)), 'motif')
# titik-titik motif pada kain
sp = .085 * k
def titik(P):
    a = np.arctan2(P[:, 0], P[:, 2]) * .17 * k / sp; v = P[:, 1] / sp
    row = np.floor(v); uu = a + .5 * (row % 2)
    d = (np.hypot(uu - np.floor(uu) - .5, v - row - .5) - .13) * sp
    return np.maximum.reduce([d, P[:, 1] - .9 * k, .4 * k - P[:, 1], np.hypot(P[:, 0], P[:, 2]) - .3 * k])


def bobot_kain(m, V, J4, W4):
    """Kain panjang: bagian atas ikut pinggul, makin ke bawah ikut paha, di bawah lutut ikut betis."""
    r = m.rok; D = np.stack([q['b'].d(V) for q in m.tambah_list]); own = (D[r['prim']] - D.min(0)) < .025 * k
    bidx = {n: i for i, n in enumerate(m.names)}
    g = ss((r['y_atas'] - V[:, 1]) / (r['y_atas'] - .6 * k)) * .92
    bb = ss((.58 * k - V[:, 1]) / (.16 * k)); g = g + (1 - g) * bb
    for sn, s_ in SISI.items():
        side = 1 / (1 + np.exp(-(s_ * V[:, 0]) / .02))
        for i in np.where(own & (g * side > .005))[0]:
            w = g[i] * side[i]
            ws = {kk: vv * (1 - w) for kk, vv in zip(J4[i].tolist(), W4[i].tolist())}
            for bn, ww in (('paha_' + sn, w * (1 - bb[i])), ('betis_' + sn, w * bb[i])):
                ws[bidx[bn]] = ws.get(bidx[bn], 0) + ww
            items = sorted(ws.items(), key=lambda x: -x[1])[:4]; tot = sum(v for _, v in items)
            J4[i] = [kk for kk, _ in items] + [0] * (4 - len(items))
            W4[i] = [v / tot for _, v in items] + [0] * (4 - len(items))
    return J4, W4
m.kait_bobot = [bobot_kain]



def bungkuk(o):
    o = dict(o)
    for b, v in (('badan', (.17, 0, 0)), ('kepala', (-.13, 0, 0)), ('pinggul', (.02, 0, 0))):
        o[b] = tuple(a + b_ for a, b_ in zip(list(o.get(b, (0, 0, 0))) + [0] * 3, list(v) + [0] * 3))
    return o

def tangan_depan(o, sn):
    """Tangan saling menggenggam di depan perut (kebiasaan orang tua)."""
    s = SISI[sn]
    o['lengan_atas_' + sn] = (-.18, 0, -s * .62)
    o['lengan_bawah_' + sn] = (-1.05, s * .55, 0)
    o['tangan_' + sn] = (.1, 0, -s * .1)
    return o

def p_diam(t, D=3.0):
    o = bungkuk(pose_diam(t, D))
    for sn in SISI: o = tangan_depan(o, sn)
    return o

def p_jalan(t, D=1.5):
    o = pose_jalan(t, D, A=.26)
    for sn in SISI:
        rx, ry, rz = o['lengan_atas_' + sn][:3]; o['lengan_atas_' + sn] = (rx * .6, ry, rz)
    o['badan'] = (o['badan'][0] * .6, o['badan'][1] * .6, o['badan'][2])
    return bungkuk(o)

def klip_lambai(D=2.4):
    """Lambai: dari pose Diam (tangan di depan) - lengan kanan naik melambai lalu kembali."""
    s = -1
    w = [(i * D / 10, (.3 if i % 2 else -.3) if 2 <= i <= 8 else 0) for i in range(11)]
    def fn(t):
        e = amplop(t, D, .55, .6)
        o = p_diam(t * 3.0 / D)
        # target lambai (dari pose santai A-pose)
        tgt = {'lengan_atas_kanan': (-.3, 0, -1.05), 'lengan_bawah_kanan': (-.1, 0, s * 1.25 + kunci(t, w)),
               'tangan_kanan': (0, 0, .6 * kunci(t + .08, w)), 'kepala': (-.13, 0, .07), 'badan': (.17, 0, .03),
               'lengan_atas_kiri': (-.12, 0, -.5), 'lengan_bawah_kiri': (-.3, 0, 0), 'tangan_kiri': (0, 0, -.04)}
        for b, v in tgt.items():
            a = list(o.get(b, (0, 0, 0))) + [0] * 3
            o[b] = tuple(a[i] * (1 - e) + (list(v) + [0] * 3)[i] * e for i in range(6))
        return gabung(o, kerangka=c['kerangka'])
    return ('Lambai', D, fn, False)

def p_duduk(t, D=3.0):
    turun = -(0.90 - 0.52) * k
    o = {'akar': (0, 0, 0, 0, turun, 0), 'badan': (.13 - .015 * gel(t, D), 0, 0), 'pinggul': (0, 0, 0),
         'kepala': (-.08 + .03 * gel(t, D, 1, .5), .07 * gel(t, D, 1, 1.2), 0)}
    for sn, s in SISI.items():
        o['paha_' + sn] = (-1.5, -s * .04, 0); o['betis_' + sn] = (1.5, 0, 0); o['kaki_' + sn] = (0, 0, 0)
        o['lengan_atas_' + sn] = (-.22 + .02 * gel(t, D, 1, s), 0, -s * .46)
        o['lengan_bawah_' + sn] = (-.8, 0, 0); o['tangan_' + sn] = (.15, 0, 0)
        o['bahu_' + sn] = (0, 0, s * .012 * gel(t, D))
    return o

def duduk_klip(D=3.0):
    def fn(t):
        off = gabung(p_duduk(t, D), kerangka=c['kerangka']); off['_bebas'] = True; return off
    return ('Duduk', D, fn, True)

if __name__ == '__main__':
    klip = [('Diam', 3.0, lambda t: gabung(p_diam(t), kerangka=c['kerangka']), True),
            ('Jalan', 1.5, lambda t: gabung(p_jalan(t), kerangka=c['kerangka']), True),
            klip_lambai(), duduk_klip()]
    print(tulis_glb(os.path.join(sys.argv[1], 'nenek.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    segitiga=6000, info={'nama': 'Nenek', 'versi': '2.0', 'kategori': 'manusia'}))
