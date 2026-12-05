"""Bayi v2.0 (halus): kepala besar, rambut cokelat tua, kaus kuning, popok putih, tanpa alas kaki.
Klip: Duduk (di lantai), Merangkak, Lambai (sambil duduk), Berdiri (belajar berdiri).
python3 bayi.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from orang_umum import *

B = bahan({'kulit': '#e2ad89', 'rambut': '#382719', 'atas': '#f6d65d', 'bawah': '#f6f6f2', 'sepatu': '#e2ad89',
           'pipi': '#ec8f8a'}, {'bawah': .8, 'rambut': .7, 'sepatu': .6})
m = Model('Bayi', B)
c = tubuh(m, dict(tinggi_total=.75, kepala=1.75, lengan='pendek', bawah='celana_pendek', rambut='pendek',
                  bahu_lebar=1.08, perut=1.3))
k = c['k']
def P(x, y, z): return np.array([x, y, z]) * k
# ---- tubuh montok: perut bulat, popok tebal, paha & lengan gemuk
m.tambah(elips(P(0, 1.15, .015), np.array([.17, .14, .13]) * k), 'badan', 'atas', k=.05, lentur=.08, prioritas=.01)
m.tambah(elips(P(0, .93, -.01), np.array([.175, .125, .135]) * k), 'pinggul', 'bawah', k=.05, lentur=.08, prioritas=.01)
for sn, s in SISI.items():
    hip = P(s * .092, .90, 0); kn = P(s * .098, .49, .005); an = P(s * .1, .09, -.01)
    m.tambah(kapsul(hip + (kn - hip) * .45, kn, .085 * k, .066 * k), 'paha_' + sn, 'kulit', k=.03, lentur=.06)
    m.tambah(kapsul(kn, an + P(0, .08, 0), .064 * k, .05 * k), 'betis_' + sn, 'kulit', k=.03, lentur=.05)
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    m.tambah(kapsul(sh + (el - sh) * .5, el, .058 * k, .052 * k), 'lengan_atas_' + sn, 'kulit', k=.02, lentur=.05)
    m.tambah(kapsul(el, wr, .052 * k, .042 * k), 'lengan_bawah_' + sn, 'kulit', k=.02, lentur=.05)
# lengan pendek & popok tetap jelas batasnya
for sn, s in SISI.items():
    sh, el, wr, d, d2 = c['arah_lengan'][sn]
    m.cat(kapsul(sh - d * .02 * k, sh + (el - sh) * .42, .085 * k), 'atas')
    hip = P(s * .092, .90, 0); kn = P(s * .098, .49, .005); L_ = np.linalg.norm(kn - hip); u_ = (kn - hip) / L_
    def kaki_popok(Q, hip=hip, u_=u_, L_=L_):
        q = Q - hip; t_ = q @ u_; rad = np.linalg.norm(q - np.outer(t_, u_), axis=1)
        return np.maximum.reduce([t_ - .3 * L_, rad - .16 * k, -.3 * L_ - t_])
    m.cat(daerah(kaki_popok, hip - .3 * k, hip + .3 * k), 'bawah')
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 0]) - .2 * k, np.maximum(Q[:, 1] - 1.04 * k, .8 * k - Q[:, 1])),
             (-.3, .7 * k, -.3), (.3, 1.1 * k, .3)), 'bawah')

m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 0]) - .24 * k, np.maximum(Q[:, 1] - 1.3 * k, 1.04 * k - Q[:, 1])),
             (-.3, 1.0 * k, -.3), (.3, 1.35 * k, .3)), 'atas')

KR = c['kerangka']

def _lantai(off, titik, y0=0.0, b=.006):
    """Turunkan/naikkan seluruh tubuh supaya titik terendah (soft-min) tepat di lantai."""
    W = m.fk(off); W0 = m.W0()
    ys = []
    for tl, p, r in titik:
        q = W[tl] @ np.linalg.inv(W0[tl]) @ np.r_[p, 1]
        ys.append(q[1] - r)
    ys = np.array(ys); mn = -b * np.log(np.sum(np.exp(-(ys - ys.min()) / b))) + ys.min()
    off['akar'] = Tm(0, y0 - mn, 0) @ off.get('akar', np.eye(4))
    off['_bebas'] = True
    return off

def _titik_duduk():
    t = []
    for sn, s in SISI.items():
        hip = P(s * .092, .90, 0); kn = P(s * .098, .49, .005); an = P(s * .1, .09, -.01)
        for u in (.3, .6, .9):
            t.append(('paha_' + sn, hip + (kn - hip) * u, (.085 + (.066 - .085) * u) * k))
        t.append(('betis_' + sn, kn + (an - kn) * .5, .056 * k))
        t.append(('kaki_' + sn, P(s * .1, .042, -.07), .03 * k))
    t.append(('pinggul', P(0, .93, -.06), .11 * k))
    return t
T_DUDUK = _titik_duduk()

def pose_duduk(t, D=3.0):
    o = {'badan': (.08 + .03 * gel(t, D), 0, .03 * gel(t, D, 1, .7)), 'pinggul': (-.05, 0, .02 * gel(t, D, 1, .7)),
         'kepala': (-.08 + .05 * gel(t, D, 1, .5), .18 * gel(t, D, 1, 1.2), .04 * gel(t, D, 1, 2))}
    for sn, s in SISI.items():
        o['paha_' + sn] = (-1.42, 0, s * .4)
        o['betis_' + sn] = (.12 + .04 * gel(t, D, 1, s), 0, 0)
        o['kaki_' + sn] = (-.2 + .12 * gel(t, D, 1, s * .8), 0, 0)
        o['lengan_atas_' + sn] = (-.35 + .05 * gel(t, D, 1, s), 0, -s * .3)
        o['lengan_bawah_' + sn] = (-.7 - .08 * gel(t, D, 1, s + .5), 0, 0)
        o['tangan_' + sn] = (.1, 0, -s * .05)
        o['bahu_' + sn] = (0, 0, s * .02 * gel(t, D))
    return o

def duduk_klip(D=3.0):
    return ('Duduk', D, lambda t: _lantai(gabung(pose_duduk(t, D), kerangka=KR), T_DUDUK, -.007), True)

def lambai_klip(D=2.0):
    s = SISI['kanan']; sisi = 'kanan'
    w = [(i * D / 10, (.35 if i % 2 else -.35) if 2 <= i <= 8 else 0) for i in range(11)]
    a = aksi(c, 'Lambai', D, {
        'lengan_atas_' + sisi: {'rz': [(0, 0), (D * .25, s * 1.6), (D * .75, s * 1.6), (D, 0)],
                                'rx': [(0, 0), (D * .25, .1), (D * .75, .1), (D, 0)]},
        'lengan_bawah_' + sisi: {'rz': [(t, (s * 1.0 + v) if 0 < t < D else 0) for t, v in w],
                                 'rx': [(0, 0), (D * .25, .45), (D * .75, .45), (D, 0)]},
        'tangan_' + sisi: {'rz': [(t + .06, v * .7) for t, v in w[:-1]] + [(D, 0)]},
        'kepala': {'rz': [(0, 0), (D * .3, -s * .12), (D * .7, -s * .12), (D, 0)], 'rx': [(0, 0), (D * .4, -.1), (D, 0)]},
        'badan': {'rz': [(0, 0), (D * .3, -s * .05), (D * .7, -s * .05), (D, 0)]},
    }, dasar=pose_duduk, D_dasar=3.0, masuk=.4, keluar=.45)
    nm, D_, fn, lp = a
    return (nm, D_, lambda t: _lantai(fn(t), T_DUDUK, -.007), lp)

def _titik_rangkak():
    t = []
    for sn, s in SISI.items():
        kn = P(s * .098, .49, .005); an = P(s * .1, .09, -.01)
        t.append(('betis_' + sn, kn + P(0, -.02, .03), .064 * k))
        t.append(('betis_' + sn, kn + (an - kn) * .5, .056 * k))
        t.append(('kaki_' + sn, P(s * .1, .02, .14), .02 * k))
        t.append(('kaki_' + sn, P(s * .1, .085, .08), .02 * k)); t.append(('kaki_' + sn, P(s * .1, .06, .15), .02 * k))
        t.append(('kaki_' + sn, P(s * .1, .09, .0), .015 * k))
        sh, el, wr, d, d2 = c['arah_lengan'][sn]
        t.append(('tangan_' + sn, wr + d2 * .11 * k, .02 * k))
        t.append(('tangan_' + sn, wr + d2 * .05 * k, .03 * k))
    return t
T_RANGKAK = _titik_rangkak()

def rangkak_klip(D=1.3):
    def fn(t):
        ph0 = 2 * np.pi * t / D
        o = {'pinggul': (1.32, .06 * np.sin(ph0), .05 * np.sin(ph0)), 'badan': (.05 + .02 * np.cos(2 * ph0), -.08 * np.sin(ph0), 0),
             'kepala': (-1.1 + .05 * np.cos(2 * ph0), .1 * np.sin(ph0), 0)}
        for sn, s in SISI.items():
            ph = ph0 + (0 if sn == 'kanan' else np.pi)
            # lutut kiri bergerak bersama tangan kanan (pola diagonal)
            phl = ph + np.pi
            o['paha_' + sn] = (-1.32 - .22 * np.sin(phl), -s * .05, -s * .05)
            o['betis_' + sn] = (1.38 + .1 * lembut_pos(np.cos(phl), .2), 0, 0)
            o['kaki_' + sn] = (1.35, 0, 0)
            o['lengan_atas_' + sn] = (-1.3 - .28 * np.sin(ph), 0, -s * .46)
            o['lengan_bawah_' + sn] = (-.06 - .35 * lembut_pos(np.cos(ph), .2), 0, 0)
            o['tangan_' + sn] = (.35 + .2 * lembut_pos(np.cos(ph), .2), 0, 0)
            o['bahu_' + sn] = (0, 0, s * .04 * np.sin(ph))
        return _lantai(gabung(o, kerangka=KR), T_RANGKAK)
    return ('Merangkak', D, fn, True)

def berdiri_klip(D=2.0):
    def fn(t):
        o = {'pinggul': (0, .08 * gel(t, D), .05 * gel(t, D, 1, .3)), 'badan': (.06 + .03 * gel(t, D, 2), -.06 * gel(t, D), -.05 * gel(t, D, 1, .3)),
             'kepala': (.02 * gel(t, D, 2, .4), .15 * gel(t, D, 1, .8), .05 * gel(t, D, 1, .6))}
        for sn, s in SISI.items():
            o['paha_' + sn] = (-.12 + .05 * gel(t, D, 1, s), s * .02, s * .12)
            o['betis_' + sn] = (.25 + .06 * gel(t, D, 1, s * 1.2), 0, 0)
            o['kaki_' + sn] = (-.13 - .03 * gel(t, D, 1, s), 0, -s * .1)
            o['lengan_atas_' + sn] = (-.45 + .1 * gel(t, D, 1, s * .9), 0, s * .35 + .1 * gel(t, D, 1, .5))
            o['lengan_bawah_' + sn] = (-.45 - .12 * gel(t, D, 1, s), 0, 0)
            o['tangan_' + sn] = (.1 * gel(t, D, 2, s), 0, 0)
            o['bahu_' + sn] = (0, 0, s * .03 * gel(t, D))
        return gabung(o, kerangka=KR)
    return ('Berdiri', D, fn, True)

if __name__ == '__main__':
    klip = [duduk_klip(), rangkak_klip(), lambai_klip(), berdiri_klip()]
    print(tulis_glb(os.path.join(sys.argv[1], 'bayi.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    segitiga=9000, res=.005, info={'nama': 'Bayi', 'versi': '2.0', 'kategori': 'manusia'}))
