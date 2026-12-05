"""Petani v2.0 (halus): caping, rambut disanggul, baju hijau berkancing, sabuk cokelat, celemek kain cokelat,
celana cokelat tua, gembor (penyiram) merah di tangan kanan. Tulang: 18 tulang standar.
Klip: Diam, Jalan, Menyiram (gembor diangkat lalu dimiringkan, menyiram dua kali).
Alamat file .gltf: tulis GLB lalu ubah dengan halus.glb_ke_gltf().
python3 petani.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *

B = bahan({'kulit': '#c68a5f', 'rambut': '#22160d', 'atas': '#408f4d', 'bawah': '#493b2a', 'sepatu': '#2a2622',
           'caping': '#e8c46a', 'anyaman': '#c9a24c', 'tali': '#7a5a2e', 'kancing': '#5a3a22', 'sabuk': '#5b3a22',
           'celemek': '#6a492e', 'gembor': '#e0533d', 'gembor2': '#b93a2a', 'mawar': '#c9ced4'},
          {'sepatu': .5, 'rambut': .7, 'caping': .8, 'anyaman': .8, 'gembor': .4, 'gembor2': .45, 'mawar': .3})
del B['pipi']
m = Model('Petani', B)
c = tubuh(m, dict(tinggi_total=1.64, lengan='panjang', bawah='celana', rambut='sanggul', bahu_lebar=.93, perut=.96))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# ---- caping (aksesori kaku di kepala): kerucut lebar polos, sisi bawah lebih gelap, tali dagu dicat di pipi
ya, yb = H(0, .275, 0)[1], H(0, .075, 0)[1]
cp = Bagian(B, res=.0028, segitiga=2600); cp.perhalus = 2
cp.tambah(kerucut_elips(ya, yb, (.012 * kh, .012 * kh), (.32 * kh, .32 * kh), .012 * kh, c=(0, HC[2] - .01 * kh)), None, 'caping', k=.01)
cp.tambah(elips(H(0, .27, -.01), .03 * kh), None, 'caping', k=.03)                                   # puncak bulat
cp.cat(daerah(lambda Q: (Q[:, 1] - (yb + .012 * kh)), H(-.5, -.1, -.5), H(.5, .4, .5)), 'anyaman')    # sisi bawah
m.pasang(cp, 'kepala')
for s_ in (-1, 1):   # tali caping di pipi (cat)
    m.cat(daerah(lambda Q, s_=s_: np.maximum.reduce([np.abs(Q[:, 2] - (HC[2] + .03 * kh) - (Q[:, 1] - HC[1]) * .1) - .006 * kh,
                                                    s_ * (HC[0] - Q[:, 0]) + .07 * kh, Q[:, 1] - H(0, .08, 0)[1], H(0, -.1, 0)[1] - Q[:, 1]]),
                 H(-.3, -.2, -.3), H(.3, .2, .3)), 'tali')

# ---- baju: kancing + kerah; sabuk cokelat
kancing(m, c, (1.36, 1.27, 1.18, 1.09), x=0.0, z=.122, r=.0085, bahan='kancing')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - .004 * k, Q[:, 1] - 1.41 * k, 1.04 * k - Q[:, 1], .05 * k - Q[:, 2]]),
             P(-.1, 1.0, 0), P(.1, 1.45, .3)), 'kancing')
sabuk(m, c, y=1.035, lebar=.034, bahan='sabuk')

# ---- celemek kain cokelat (cangkang melengkung di depan, ujung bawah ikut paha)
y_atas, y_bawah = 1.02 * k, .72 * k
_ke = kerucut_elips(y_atas, y_bawah, (.15 * k, .097 * k), (.19 * k, .14 * k), .006 * k)
m.tambah(daerah(lambda Q: np.maximum(np.abs(_ke.d(Q)) - .015 * k, .03 * k - Q[:, 2]),
                (-.25 * k, y_bawah - .02, 0), (.25 * k, y_atas + .02, .2 * k)), 'pinggul', 'celemek', k=.01, lentur=.06, prioritas=.004)
prim_celemek = len(m.tambah_list) - 1

def bobot_celemek(mm, V, J4, W4):
    D = np.stack([q['b'].d(V) for q in mm.tambah_list]); own = np.argmin(D, 0) == prim_celemek
    bidx = {n: i for i, n in enumerate(mm.names)}
    f = ss((y_atas - .03 * k - V[:, 1]) / (y_atas - y_bawah - .06 * k)) * .95
    for sn, s in SISI.items():
        w = f / (1 + np.exp(-(s * V[:, 0]) / .03))
        for i in np.where(own & (w > .01))[0]:
            ws = {kk: vv * (1 - w[i]) for kk, vv in zip(J4[i].tolist(), W4[i].tolist())}
            pj = bidx['paha_' + sn]; ws[pj] = ws.get(pj, 0) + w[i]
            items = sorted(ws.items(), key=lambda x: -x[1])[:4]; tot = sum(v for _, v in items)
            J4[i] = [kk for kk, _ in items] + [0] * (4 - len(items)); W4[i] = [v / tot for _, v in items] + [0] * (4 - len(items))
    return J4, W4
m.kait_bobot = [bobot_celemek]

# ---- gembor merah di tangan kanan: pegangan atas di genggaman, badan menggantung, cerat ke depan
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
n_ = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n_, d2); zf *= np.sign(zf[2])
G = wr + d2 * .075 * k                                    # pusat genggaman
T = G + d2 * .085 * k                                     # tutup atas badan gembor
Bt = T + d2 * .2 * k                                      # dasar badan
gb = Bagian(B, res=.0026, segitiga=3600); gb.perhalus = 1
gb.tambah(silinder(T - d2 * .005 * k, Bt, .062 * k, .012 * k), None, 'gembor', k=.006)            # badan
gb.tambah(tabung_jalur([T + zf * .045 * k, G + zf * .045 * k, G - zf * .045 * k, T - zf * .045 * k], .011 * k), None, 'gembor2', k=.012)  # pegangan
sp0 = T + d2 * .15 * k + zf * .045 * k
sp1 = G + d2 * .02 * k + zf * .3 * k
gb.tambah(kapsul(sp0, sp1, .016 * k, .01 * k), None, 'gembor', k=.02)                              # cerat
ru = (sp1 - sp0) / np.linalg.norm(sp1 - sp0)
gb.tambah(silinder(sp1 - ru * .01 * k, sp1 + ru * .03 * k, .026 * k, .008 * k), None, 'mawar', k=.008)   # kepala pancuran
for i in range(2):
    gb.cat(daerah(lambda Q, i=i: np.abs((Q - T) @ d2 - (.05 + .1 * i) * k) - .006 * k, T - .3, T + .3), 'gembor2')   # cincin hias
m.pasang(gb, 'tangan_kanan')

def menyiram(D=4.2):
    """Gembor diangkat ke depan, dimiringkan (cerat menunduk) dua kali sambil menunduk melihat tanaman."""
    def lt(a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]
    miring = [(0, 0), (.9, .9), (1.4, 1.9), (2.0, 1.9), (2.3, 1.3), (2.6, 1.9), (3.2, 1.9), (3.6, .9), (D, 0)]
    return aksi(c, 'Menyiram', D, {
        'lengan_atas_kanan': {'rx': lt(.9, .7, -.45), 'rz': lt(.9, .7, .1)},
        'lengan_bawah_kanan': {'rx': lt(.9, .7, -1.0)},
        'tangan_kanan': {'rx': miring},
        'lengan_atas_kiri': {'rx': lt(1.0, .7, -.1), 'rz': lt(1.0, .7, .1)},
        'lengan_bawah_kiri': {'rx': lt(1.0, .7, -.5)},
        'badan': {'rx': lt(.9, .7, .14)},
        'kepala': {'rx': lt(.9, .7, .28)},
        'paha_kanan': {'rx': lt(.9, .7, -.2)},
        'betis_kanan': {'rx': lt(.9, .7, .25)},
        'kaki_kanan': {'rx': lt(.9, .7, -.05)},
        'paha_kiri': {'rx': lt(.9, .7, .12)},
        'kaki_kiri': {'rx': lt(.9, .7, -.12)},
    }, masuk=.8, keluar=.7)

if __name__ == '__main__':
    klip = [diam(c, 3.0), jalan(c, 1.05), menyiram()]
    print(tulis_glb(os.path.join(sys.argv[1], 'petani.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0072, segitiga=8500, info={'nama': 'Petani', 'versi': '2.0', 'kategori': 'profesi'}))
