"""Pemadam kebakaran v2.0 (halus): helm kuning bertepi lebar, jaket merah panjang dengan garis reflektor kuning,
celana biru tua, sepatu bot dan sarung tangan hitam, nosel selang di tangan kanan. Tulang: 18 tulang standar.
Klip: Diam, Jalan, Menyemprot (kedua tangan memegang nosel, menyapu kiri-kanan).
python3 pemadam_kebakaran.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *

B = bahan({'kulit': '#c98f63', 'rambut': '#2a1c16', 'atas': '#c8452e', 'jas': '#c8452e', 'bawah': '#26324d', 'sepatu': '#2a2a2a',
           'helm': '#f2c21c', 'reflektor': '#e9f26a', 'sarung': '#222222', 'nosel': '#8a949c', 'selang': '#5c2a22',
           'logam': '#c9ced4', 'lencana': '#b8860b'},
          {'sepatu': .45, 'helm': .6, 'reflektor': .4, 'nosel': .35, 'logam': .25, 'sarung': .7})
del B['pipi']
m = Model('Pemadam kebakaran', B)
c = tubuh(m, dict(tinggi_total=1.78, jas=True, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=1.04, perut=1.04))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# ---- helm: kubah + tepi lebar (lebih panjang di belakang) + rusuk tengah, menyatu dengan kepala
hl = Bagian(B, res=.0028, segitiga=3200); hl.perhalus = 0
hl.tambah(elips(H(0, .112, -.012), np.array([.14, .112, .15]) * kh), None, 'helm', k=.01)
hl.tambah(elips(H(0, .085, -.035), np.array([.175, .02, .205]) * kh), None, 'helm', k=.03)
hl.kurang(kotak(H(0, -.05, 0), np.array([.5, .2, .5]) * kh, .002), k=.004)                  # bawah helm rata
m.pasang(hl, 'kepala')                       # lencana depan helm

# ---- garis reflektor (cat): dada, perut, ujung jaket, lengan bawah, celana bawah
def pita(y, t=.022, lebar=.21):
    m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - y * k) - t * k, np.abs(Q[:, 0]) - lebar * k),
                 P(-.4, y - .1, -.4), P(.4, y + .1, .4)), 'reflektor')
pita(1.27); pita(1.07); pita(.835, lebar=.24)
for sn, s in SISI.items():
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    pr = wr - d2 * .07 * k
    m.cat(kapsul(pr - d2 * .018 * k, pr + d2 * .018 * k, .07 * k), 'reflektor')                # pita lengan
    m.cat(kapsul(wr - d2 * .006 * k, wr + d2 * .16 * k, .065 * k), 'sarung')                   # sarung tangan
kaus_kaki(m, c, atas=.33, bahan='sepatu')                                                     # sepatu bot tinggi
for y in (1.36, 1.17, .96):                                                                    # kancing jepit jaket
    m.cat(kotak(P(0, y, .13), np.array([.034, .014, .1]) * k, .004 * k), 'logam')

# ---- nosel selang di tangan kanan (aksesori kaku): pegangan searah lengan, moncong ke ujung
sh, el, wr, d, d2 = c['arah_lengan']['kanan']
n_ = np.array([np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n_, d2); zf *= np.sign(zf[2])
g0 = wr + d2 * .035 * k; g1 = wr + d2 * .14 * k
ns = Bagian(B, res=.0024, segitiga=2600); ns.perhalus = 1
ns.tambah(kapsul(g0, g1, .02 * k, .021 * k), None, 'nosel', k=.004)                               # pegangan (di dalam genggaman)
ns.tambah(silinder(g1 - d2 * .005 * k, g1 + d2 * .04 * k, .029 * k, .006 * k), None, 'logam', k=.004)   # cincin pengatur
ns.tambah(kapsul(g1 + d2 * .04 * k, g1 + d2 * .22 * k, .021 * k, .013 * k), None, 'nosel', k=.006)    # laras meruncing
ns.tambah(silinder(g1 + d2 * .2 * k, g1 + d2 * .24 * k, .019 * k, .005 * k), None, 'logam', k=.004)   # cincin moncong
ns.kurang(kapsul(g1 + d2 * .21 * k, g1 + d2 * .27 * k, .008 * k), k=.003)                         # lubang moncong
hm = wr + d2 * .09 * k
jal = [hm, hm - zf * .07 * k - d2 * .01 * k, hm - zf * .13 * k + d2 * .04 * k, hm - zf * .16 * k + d2 * .11 * k]
ns.tambah(silinder(hm - zf * .035 * k, hm - zf * .06 * k, .027 * k, .006 * k), None, 'logam', k=.004)  # kopling
ns.tambah(tabung_jalur(jal[1:], .022 * k), None, 'selang', k=.01)                                # potongan selang
m.pasang(ns, 'tangan_kanan')

def menyemprot(D=4.0):
    """Angkat nosel ke depan dengan dua tangan, kuda-kuda, sapu kiri-kanan, lalu kembali Diam."""
    def lt(a, b, v): return [(0, 0), (a, v), (D - b, v), (D, 0)]
    sapu = [(0, 0), (.8, 0), (1.5, .22), (2.3, -.22), (3.0, .1), (3.4, 0), (D, 0)]
    getar = [(0, 0), (.9, 0)] + [(.9 + .12 * i, (.02 if i % 2 else -.02)) for i in range(1, 21)] + [(3.4, 0), (D, 0)]
    return aksi(c, 'Menyemprot', D, {
        'lengan_atas_kanan': {'rx': lt(.8, .7, -.85), 'rz': lt(.8, .7, .3)},
        'lengan_bawah_kanan': {'rx': [(t, v + w) for (t, v), (_, w) in zip(
            [(0, 0), (.8, -.5)] + [(.9 + .12 * i, -.5) for i in range(1, 21)] + [(3.4, -.5), (D, 0)], getar)]},
        'tangan_kanan': {'rx': lt(.8, .7, .15)},
        'lengan_atas_kiri': {'rx': lt(.85, .7, -.85), 'rz': lt(.85, .7, -.6)},
        'lengan_bawah_kiri': {'rx': lt(.85, .7, -.15), 'ry': lt(.85, .7, .5)},
        'tangan_kiri': {'rx': lt(.85, .7, -.2)},
        'badan': {'ry': sapu, 'rx': lt(.8, .7, .1)},
        'kepala': {'ry': [(t, -.5 * v) for t, v in sapu], 'rx': lt(.8, .7, -.05)},
        'pinggul': {'ry': [(t, .3 * v) for t, v in sapu]},
        'paha_kanan': {'rx': lt(.8, .7, -.35), 'rz': lt(.8, .7, -.05)},
        'betis_kanan': {'rx': lt(.8, .7, .5)},
        'kaki_kanan': {'rx': lt(.8, .7, -.15)},
        'paha_kiri': {'rx': lt(.8, .7, .22), 'rz': lt(.8, .7, .05)},
        'betis_kiri': {'rx': lt(.8, .7, .12)},
        'kaki_kiri': {'rx': lt(.8, .7, -.34)},
    }, masuk=.8, keluar=.7)

if __name__ == '__main__':
    klip = [diam(c, 3.0), jalan(c, 1.05), menyemprot()]
    print(tulis_glb(os.path.join(sys.argv[1], 'pemadam_kebakaran.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0075, segitiga=6500, info={'nama': 'Pemadam kebakaran', 'versi': '2.0', 'kategori': 'profesi'}))
