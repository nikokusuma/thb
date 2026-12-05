"""Koki v2.0 (halus): topi koki putih, baju koki putih berkancing emas, syal leher merah, celemek merah,
celana abu gelap, wajan berisi sayur di tangan kanan. Tulang: 18 tulang standar.
Klip: Diam, Jalan, Memasak (wajan diayun, sayur melompat), Lambai (tangan kiri).
python3 koki.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *

B = bahan({'kulit': '#c68a5f', 'rambut': '#22160d', 'atas': '#f7f5ef', 'bawah': '#3b4049', 'sepatu': '#2a2a2e',
           'topi': '#ffffff', 'celemek': '#e3473d', 'syal': '#c93a3a', 'emas': '#c9a226', 'garis2': '#d7d3c8',
           'wajan': '#4a4f57', 'logam': '#b8bec6', 'gagang': '#2a1f1a', 'sayur': '#5cbf49', 'wortel': '#f08a22'},
          {'sepatu': .4, 'rambut': .7, 'wajan': .35, 'logam': .3, 'emas': .35})
del B['pipi']
m = Model('Koki', B)
c = tubuh(m, dict(tinggi_total=1.66, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=.98))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# ---- topi koki: pita tegak + mahkota mengembang (menyatu dengan kepala, satu permukaan)
m.tambah(silinder(H(0, .045, -.02), H(0, .215, -.028), .126 * kh, .02 * kh), 'kepala', 'topi', k=.006, lentur=.02, prioritas=.004)
m.tambah(elips(H(0, .245, -.03), np.array([.15, .075, .15]) * kh), 'kepala', 'topi', k=.05, lentur=.02, prioritas=.004)
for a in range(5):   # gelembung lembut di mahkota topi
    ang = a * 2 * np.pi / 5 + .3
    m.tambah(elips(H(.075 * np.cos(ang), .255, -.03 + .075 * np.sin(ang)), np.array([.07, .06, .07]) * kh), 'kepala', 'topi', k=.04, lentur=.02, prioritas=.004)
m.cat(daerah(lambda Q: np.abs(Q[:, 1] - H(0, .2, 0)[1]) - .004 * kh, HC - .4, HC + .4), 'garis2')   # lipatan pita topi

# ---- syal leher merah + simpul (cat)
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - 1.445 * k) - .022 * k, np.hypot(Q[:, 0], Q[:, 2] + .005 * k) - .09 * k),
             P(-.2, 1.38, -.2), P(.2, 1.5, .2)), 'syal')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - (.035 * k - (1.43 * k - Q[:, 1]) * .45), Q[:, 1] - 1.43 * k,
                                          1.37 * k - Q[:, 1], .03 * k - Q[:, 2]]), P(-.1, 1.3, 0), P(.1, 1.45, .3)), 'syal')

# ---- celemek: kutang (cat di dada) + tali leher + sabuk + kain depan (bentuk tipis, ikut paha)
def kutang(Q):
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    w = .1 * k + (1.25 * k - y) * .12
    return np.maximum.reduce([np.abs(x) - w, y - 1.25 * k, 1.0 * k - y, .02 * k - z])
m.cat(daerah(kutang, P(-.3, .9, 0), P(.3, 1.3, .3)), 'celemek')
for s in (-1, 1):   # tali ke leher
    m.cat(daerah(lambda Q, s=s: np.maximum.reduce([np.abs(Q[:, 0] - s * (.09 * k - (Q[:, 1] - 1.25 * k) * .45)) - .011 * k,
                                                   Q[:, 1] - 1.42 * k, 1.24 * k - Q[:, 1], -.01 * k - Q[:, 2]]), P(-.3, 1.2, -.1), P(.3, 1.45, .3)), 'celemek')
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - 1.0 * k) - .02 * k, np.abs(Q[:, 0]) - .175 * k), P(-.4, .95, -.4), P(.4, 1.05, .4)), 'celemek')       # sabuk tali
y_atas, y_bawah = 1.0 * k, .69 * k
_ke = kerucut_elips(y_atas, y_bawah, (.15 * k, .097 * k), (.2 * k, .145 * k), .006 * k)
_celemek = daerah(lambda Q: np.maximum(np.abs(_ke.d(Q)) - .011 * k, .035 * k - Q[:, 2]),
                  (-.25 * k, y_bawah - .02, 0), (.25 * k, y_atas + .02, .2 * k))
m.tambah(_celemek, 'pinggul', 'celemek', k=.01, lentur=.06, prioritas=.02)
prim_celemek = len(m.tambah_list) - 1

def bobot_celemek(mm, V, J4, W4):
    """Bagian bawah celemek ikut paha kiri/kanan sepenuhnya -> paha tidak menembus kain."""
    t = mm.tambah_list[prim_celemek]
    D = np.stack([q['b'].d(V) for q in mm.tambah_list]); own = np.argmin(D, 0) == prim_celemek
    bidx = {n: i for i, n in enumerate(mm.names)}
    f = ss((y_atas - .03 * k - V[:, 1]) / (y_atas - y_bawah - .06 * k)) * .95
    for sn, s in SISI.items():
        side = 1 / (1 + np.exp(-(s * V[:, 0]) / .03))
        w = f * side
        for i in np.where(own & (w > .01))[0]:
            ws = {kk: vv * (1 - w[i]) for kk, vv in zip(J4[i].tolist(), W4[i].tolist())}
            pj = bidx['paha_' + sn]; ws[pj] = ws.get(pj, 0) + w[i]
            items = sorted(ws.items(), key=lambda x: -x[1])[:4]; tot = sum(v for _, v in items)
            J4[i] = [kk for kk, _ in items] + [0] * (4 - len(items)); W4[i] = [v / tot for _, v in items] + [0] * (4 - len(items))
    return J4, W4
m.kait_bobot = [bobot_celemek]

# ---- baju koki: kancing emas dua baris + garis belahan
for x in (-.06, .06):
    kancing(m, c, (1.36, 1.29), x=x, z=.125, r=.009, bahan='emas')
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0] - (.03 * k - (Q[:, 1] - 1.25 * k) * .5)) - .003 * k,
                                          Q[:, 1] - 1.41 * k, 1.25 * k - Q[:, 1], .02 * k - Q[:, 2]]), P(-.2, 1.2, 0), P(.2, 1.45, .3)), 'garis2')

# ---- wajan di tangan kanan (aksesori kaku): gagang searah lengan, wajan menggantung di sisi paha
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
n = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])     # telapak kanan menghadap badan (+x)
zf = np.cross(n, d2); zf *= np.sign(zf[2])
R = np.stack([n, d2, zf], 1)                                       # x = normal wajan, y = sepanjang gagang
g0 = wr + d2 * .03 * k; g1 = wr + d2 * .24 * k
pc = wr + d2 * .37 * k
wj = Bagian(B, res=.0026, segitiga=3200); wj.perhalus = 1
wj.tambah(kapsul(g0, g1, .014 * k, .016 * k), None, 'gagang', k=.004)
wj.tambah(kapsul(g1 - d2 * .01 * k, pc - d2 * .1 * k, .011 * k), None, 'logam', k=.006)
# mangkuk wajan: cakram dengan bibir; rongga menghadap ke luar (-x lokal)
u = n
wj.tambah(silinder(pc + u * .006 * k, pc - u * .03 * k, .13 * k, .012 * k), None, 'wajan', k=.004)
wj.kurang(silinder(pc - u * .012 * k, pc - u * .06 * k, .115 * k, .01 * k), k=.006)
wj.tambah(elips(pc - u * .013 * k + d2 * .03 * k + zf * .02 * k, np.array([.008, .045, .03]) * k, R), None, 'sayur', k=.008)
wj.tambah(elips(pc - u * .013 * k - d2 * .04 * k - zf * .03 * k, np.array([.008, .035, .028]) * k, R), None, 'sayur', k=.008)
wj.tambah(elips(pc - u * .013 * k - d2 * .01 * k + zf * .055 * k, np.array([.008, .028, .02]) * k, R), None, 'wortel', k=.008)
wj.tambah(elips(pc - u * .013 * k + d2 * .06 * k - zf * .045 * k, np.array([.008, .022, .022]) * k, R), None, 'wortel', k=.008)
m.pasang(wj, 'tangan_kanan')

# ---- klip
def memasak(D=3.2):
    """Wajan diangkat ke depan (telapak menghadap bawah), diayun dua kali; tangan kiri menabur bumbu."""
    def lt(a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]
    ay = [(0, 0), (.75, 0), (1.05, -.35), (1.25, .2), (1.5, 0), (1.85, 0), (2.15, -.35), (2.35, .2), (2.6, 0), (D, 0)]
    ab = [(0, 0), (.75, 0), (1.05, .08), (1.25, -.12), (1.5, 0), (1.85, 0), (2.15, .08), (2.35, -.12), (2.6, 0), (D, 0)]
    tb = [(0, 0), (.9, 0)] + [(.9 + .16 * i, (.18 if i % 2 else -.05)) for i in range(1, 11)] + [(D - .4, 0), (D, 0)]
    return aksi(c, 'Memasak', D, {
        'lengan_atas_kanan': {'rx': lt(.7, .7, -.6), 'rz': lt(.7, .7, .08)},
        'lengan_bawah_kanan': {'rx': [(t, v + w) for (t, v), (_, w) in zip(
            [(0, 0), (.7, -1.05), (1.05, -1.05), (1.25, -1.05), (1.5, -1.05), (1.85, -1.05), (2.15, -1.05), (2.35, -1.05), (2.6, -1.05), (D, 0)], ab)],
            'ry': lt(.7, .7, -1.35)},
        'tangan_kanan': {'rx': ay},
        'lengan_atas_kiri': {'rx': lt(.8, .7, -.3), 'rz': lt(.8, .7, .1)},
        'lengan_bawah_kiri': {'rx': lt(.8, .7, -1.25), 'ry': lt(.8, .7, .2)},
        'tangan_kiri': {'rx': tb},
        'kepala': {'rx': lt(.8, .7, .3), 'ry': lt(.8, .7, -.08)},
        'badan': {'rx': lt(.8, .7, .06)},
    }, masuk=.7, keluar=.7)

if __name__ == '__main__':
    klip = [diam(c, 3.0), jalan(c, 1.05), memasak(), lambai(c, 2.4, sisi='kiri')]
    print(tulis_glb(os.path.join(sys.argv[1], 'koki.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0068, segitiga=10000, info={'nama': 'Koki', 'versi': '2.0', 'kategori': 'profesi'}))
