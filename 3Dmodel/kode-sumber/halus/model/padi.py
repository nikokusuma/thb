"""Padi v2.0 (halus): serumpun padi (7 anakan) di atas gundukan tanah sawah. Batang hijau muda yang
menyatu mulus dengan tanah, 2 daun panjang melengkung per batang (pita pipih yang meruncing), dan
malai menunduk berisi bulir padi kuning keemasan yang dilebur ke tangkainya.
Tulang lama tetap: akar, tunas1-7_bawah (batang + daun), tunas1-7_atas (malai).
Klip: Diam, Angin, Dimakan.  python3 padi.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan, kurva_buka, pita_mesh, tabung_mesh, elips_mesh

BAHAN = {'batang': mat('#7fb03a', .6), 'daun': mat('#5c9a2a', .6), 'bulir': mat('#d9b43a', .55),
         'tanah': mat('#5a4a2a', .9)}
BAHAN['daun']['dua_sisi'] = True
RES = .0016
N = 7


def tata():
    rng = np.random.RandomState(7); out = []
    for i in range(N):
        a = 2 * np.pi * i / N + rng.uniform(-.3, .3); rad = .025 + .05 * (i % 2) + .02
        x, z = np.cos(a) * rad, np.sin(a) * rad; lean = (np.cos(a) * .03, np.sin(a) * .03)
        h = .45 + rng.uniform(-.04, .04)
        out.append(dict(a=a, base=np.array([x, .012, z]), top=np.array([x + lean[0], h, z + lean[1]])))
    return out


def buat():
    m = ModelTumbuhan('Padi', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    # gundukan tanah sawah, bawahnya rata di y = 0
    m.tambah(elips((0, .0, 0), (.22, .045, .22)), 'akar', 'tanah', k=.01, lentur=.03)
    m.kurang(kotak((0, -.1, 0), (1, .2, 1), .001), k=.004)
    # batas tanah - batang: garis warna rata mengikuti permukaan gundukan
    m.cat(daerah(lambda P: P[:, 1] - (.045 * np.sqrt(np.clip(1 - (P[:, 0] ** 2 + P[:, 2] ** 2) / .22 ** 2, 0, 1)) + .003),
                 (-.25, -.01, -.25), (.25, .06, .25)), 'tanah')
    for i, T in enumerate(tata()):
        b0, b1 = 'tunas%d_bawah' % (i + 1), 'tunas%d_atas' % (i + 1)
        a, base, top = T['a'], T['base'], T['top']
        m.tulang(b0, 'akar', base); m.tulang(b1, b0, top)
        d = np.array([np.cos(a), 0, np.sin(a)]); s = np.array([-np.sin(a), 0, np.cos(a)])
        # batang: sedikit melengkung, menyatu dengan tanah (pangkal sedikit melebar)
        mid = (base + top) / 2 + d * .006
        m.tambah(kapsul(base - (0, .02, 0), base + (top - base) * .08, .013, .0105), b0, 'batang', k=.012, lentur=.03)
        m.tambah(kapsul(base + (top - base) * .08, mid, .0105, .0088), b0, 'batang', k=0, lentur=.04)
        m.tambah(kapsul(mid, top, .0088, .0068), b0, 'batang', k=0, lentur=.04)
        # dua daun panjang yang melengkung keluar (lembar tipis mulus, bahan dua sisi)
        for k in range(2):
            ang = a + (k * 2 - 1) * .8; dd = np.array([np.cos(ang), 0, np.sin(ang)])
            y0 = .15 + k * .08; p0 = base + (top - base) * ((y0 - base[1]) / (top[1] - base[1]))
            tip = np.array([base[0] + dd[0] * .2, .55 - k * .05, base[2] + dd[2] * .2])
            ax = lambda y: base + (top - base) * ((y - base[1]) / (top[1] - base[1]))
            rs = .0098 - k * .0009                      # jari-jari batang di pangkal daun
            # pelepah menempel di permukaan batang, lalu helai melengkung keluar
            ctrl = [ax(y0) + dd * (rs + .0008), ax(y0 + .035) + dd * (rs + .001), ax(y0 + .075) + dd * .016,
                    p0 + (0, .17, 0) + dd * .06, tip + (0, .03, 0) - dd * .04, tip]
            ss_ = np.array([-np.sin(ang), 0, np.cos(ang)])
            V, F, Nn, u = pita_mesh(ctrl, [.0045, .0052, .0068, .0066, .0045, .0003], ss_, lekuk=-.15, n=10, nx=5)
            m.tambah_mesh(V, F, Nn, 'daun', b0)
        # malai: tangkai naik lalu menunduk (tabung mulus), bulir di sepanjang bagian yang menunduk
        ctrl = [top - (0, .012, 0), top + (0, .12, 0) + d * .03, top + (0, .2, 0) + d * .1, top + (0, .19, 0) + d * .18, top + (0, .11, 0) + d * .23]
        C = kurva_buka(ctrl, 10)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        V, F, Nn, u = tabung_mesh(C, np.interp(L / L[-1], [0, .5, 1], [.0042, .0036, .0028]), na=8)
        wa = ss(np.clip((u * L[-1] - .006) / .05, 0, 1))          # pangkal tangkai lentur ke batang
        m.tambah_mesh(V, F, Nn, 'batang', [b0, b1], np.c_[1 - wa, wa])
        for j in range(10):
            f = .45 + .55 * j / 9; tt = f * L[-1]
            c = np.array([np.interp(tt, L, C[:, q]) for q in range(3)])
            tg = np.array([np.interp(tt + .004, L, C[:, q]) for q in range(3)]) - np.array([np.interp(tt - .004, L, C[:, q]) for q in range(3)])
            tg /= np.linalg.norm(tg)
            sp = np.cross(tg, (0, 1, 0)); sp /= np.linalg.norm(sp) + 1e-9; up = np.cross(sp, tg)
            for sd in ((-1, 1) if j < 9 else (0,)):
                ax_ = tg + sp * .35 * sd - up * .15; ax_ /= np.linalg.norm(ax_)
                s1 = np.cross(up, ax_); s1 /= np.linalg.norm(s1); u1 = np.cross(ax_, s1)
                cc = c + sp * .0068 * sd - up * .003 + ax_ * .009
                V, F, Nn = elips_mesh(cc, (.0052, .0046, .0115), np.stack([s1, u1, ax_], 1), nu=10, nv=8)
                m.tambah_mesh(V, F, Nn, 'bulir', b1)
    m.perhalus = 0
    return m


def klip():
    def diam(t):
        o = {}
        for i in range(N):
            o['tunas%d_bawah' % (i + 1)] = (0, 0, .015 * gel(t, 3, 1, i * .9))
            o['tunas%d_atas' % (i + 1)] = (.02 * gel(t, 3, 1, i * .9 - .6), 0, .02 * gel(t, 3, 1, i * .9 - .8))
        return gabung(o)

    def angin(t):
        o = {}
        for i, T in enumerate(tata()):
            ph = -T['base'][0] * 12            # hembusan merambat dari kanan ke kiri
            o['tunas%d_bawah' % (i + 1)] = (.05 * gel(t, 3, 1, ph + 1), 0, .1 + .1 * gel(t, 3, 1, ph))
            o['tunas%d_atas' % (i + 1)] = (.06 * gel(t, 3, 1, ph + .3), 0, .08 + .1 * gel(t, 3, 1, ph - .8))
        return gabung(o)

    def dimakan(t, D=1.2):
        s = amplop(t, D, .3, .4); o = {}
        for i in range(N):
            o['tunas%d_atas' % (i + 1)] = (.45 * s * gel(t, .3, 1, i), 0, .1 * s * gel(t, .3, 1, i + 1))
            o['tunas%d_bawah' % (i + 1)] = (.05 * s * gel(t, .3, 1, i + .5), 0, .14 * s * gel(t, .25, 1, i))
        return gabung(o)
    return [('Diam', 3.0, diam, True), ('Angin', 3.0, angin, True), ('Dimakan', 1.2, dimakan, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'padi.glb'), m, klip(), res=RES, segitiga=19000,
                    info={'nama': 'Padi', 'versi': '2.0', 'kategori': 'tanaman'}))
