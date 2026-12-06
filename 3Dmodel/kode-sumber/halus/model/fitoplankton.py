"""Fitoplankton v2.0 (halus): 8 sel fitoplankton bulat (hijau, hijau muda, kuning) yang melayang.
Tiap sel adalah satu permukaan mulus: bola sel dengan duri-duri halus yang dilebur rapi ke
permukaannya (tanpa celah atau sambungan patah). Dinding sel sedikit tembus pandang sehingga inti
sel hijau tua terlihat samar di dalamnya. Setiap sel punya tulangnya sendiri.
Tulang lama tetap: akar, sel1 - sel8.
Klip: Diam, Melayang, Dimakan.  python3 fitoplankton.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from tumbuhan_halus import ModelTumbuhan, elips_mesh

BAHAN = {'sel': mat('#4fc060', .3, emis='#0f4a1a', a=.85), 'sel2': mat('#9ae070', .3, emis='#2a5a14', a=.85),
         'inti': mat('#1f7a30', .5), 'duri': mat('#7ad070', .4), 'kuning': mat('#d8d84a', .3, emis='#4a4a10', a=.85)}
SEL = [(0, .3, 0, .09, 'sel'), (.18, .38, .06, .06, 'sel2'), (-.17, .4, -.05, .065, 'kuning'), (.08, .15, -.15, .05, 'sel2'),
       (-.12, .16, .14, .055, 'sel'), (.02, .52, -.1, .045, 'kuning'), (.25, .22, -.12, .04, 'sel'), (-.26, .28, .1, .04, 'sel2')]


def buat():
    m = ModelTumbuhan('Fitoplankton', BAHAN)
    m.tulang('akar', None, (0, .3, 0))
    for i, (x, y, z, rr, bh) in enumerate(SEL):
        b = 'sel%d' % (i + 1); c = np.array([x, y, z])
        m.tulang(b, 'akar', (x, y, z))
        m.tambah(elips(c, (rr, rr, rr)), b, bh, k=.004, lentur=.01)
        rng = np.random.RandomState(i * 17)
        dirs = []
        for k in range(10):
            v = np.random.RandomState(i * 17 + k).normal(size=3); v /= np.linalg.norm(v)
            if any(v @ w > .85 for w in dirs): continue      # jangan terlalu berdekatan
            dirs.append(v)
            # duri meruncing, pangkalnya dilebur mulus ke dinding sel
            m.tambah(kapsul(c + v * rr * .8, c + v * rr * 1.6, max(rr * .11, .0042), .0022), b, 'duri', k=.006, lentur=.01)
        # inti sel (terlihat samar menembus dinding sel)
        Ve, Fe, Ne = elips_mesh(c + np.array([.15, 0, .1]) * rr, (rr * .42, rr * .38, rr * .4), nu=36, nv=26)
        m.tambah_mesh(Ve, Fe, Ne, 'inti', b)
    m.perhalus = 0
    return m


def klip():
    n = len(SEL)

    def diam(t, D=4.0):
        return gabung({'sel%d' % (i + 1): (0, .1 * gel(t, D, 1, i * 1.7), 0, 0, .012 * gel(t, D, 1, i * .9), 0) for i in range(n)})

    def melayang(t, D=4.0):
        o = {'sel%d' % (i + 1): (.15 * gel(t, D, 1, i * 2.1), .5 * gel(t, D, 1, i), 0,
                                 .03 * gel(t, D, 1, i * 1.3), .03 * gel(t, D, 1, i * .9 + 1), .03 * gel(t, D, 1, i * .7 + 2))
             for i in range(n)}
        o['akar'] = (0, .6 * gel(t, D, 1), 0)
        return gabung(o)

    def dimakan(t, D=1.0):
        s = amplop(t, D, .25, .4)
        return gabung({'sel%d' % (i + 1): (0, .4 * s * gel(t, .5, 1, i), 0,
                                           .05 * s * gel(t, .5, 1, i), .02 * s * gel(t, .25, 1, i * 2), .05 * s * gel(t, .5, 1, i + 1))
                       for i in range(n)})
    return [('Diam', 4.0, diam, True), ('Melayang', 4.0, melayang, True), ('Dimakan', 1.0, dimakan, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'fitoplankton.glb'), m, klip(), res=.0018, segitiga=16000,
                    info={'nama': 'Fitoplankton', 'versi': '2.0', 'kategori': 'tanaman'}))
