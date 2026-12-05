"""Kura-kura v2.0 (halus): kura-kura darat dengan tempurung kubah hijau, sisik (scute) hijau tua yang dicat
mengikuti pola sel, tepi tempurung cokelat muda, perut (plastron) krem kecokelatan, kulit zaitun pucat,
kaki pendek gemuk dengan cakar, ekor kecil, mata hitam berkilau. Tempurung, kepala, kaki dan ekor
satu permukaan mulus; kepala, kaki dan ekor bisa masuk ke dalam tempurung.
Tulang lama tetap: akar, badan, leher, kepala, ekor, kaki_depan_*/kaki_belakang_*.
Klip: Diam, Jalan, Sembunyi.  python3 kura_kura.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial import cKDTree
from halus import *

BAHAN = {'tempurung': mat('#6b7a3a', .6), 'sisik': mat('#4e5a2a', .6), 'tepi': mat('#a0894f', .65),
         'perut': mat('#d8c385', .7), 'kulit': mat('#9a9a6b', .7), 'cakar': mat('#e9e0c8', .55),
         'mata': mat('#0d0d0d', .2), 'kilau': mat('#ffffff', .3), 'mulut': mat('#4a4630', .7)}
SISI = {'kanan': -1, 'kiri': 1}
KUBAH = ((0, .1, 0), (.175, .128, .225))       # tempurung (pusat, jari-jari)
Y_TEPI = .082

def kubah():
    e = elips(*KUBAH)
    return Bentuk(lambda P: np.maximum(e.d(P), Y_TEPI - P[:, 1]), (-.18, Y_TEPI - .01, -.23), (.18, .23, .23))

def sisik():
    """Sisik tempurung: sel Voronoi (vertebral, kostal, marginal) pada bidang xz; bagian dalam sel lebih gelap."""
    p = [(0, .12), (0, .035), (0, -.05), (0, -.13)]
    for s in (-1, 1):
        p += [(s * .085, .09), (s * .1, .0), (s * .085, -.095)]
    for a in np.linspace(0, 2 * np.pi, 22, endpoint=False):
        p.append((.19 * np.sin(a), .24 * np.cos(a)))
    tree = cKDTree(np.array(p)); kb = kubah()
    def fn(P):
        d, _ = tree.query(P[:, [0, 2]], k=2)
        v = .0085 - (d[:, 1] - d[:, 0])
        return np.where((P[:, 1] > Y_TEPI + .03) & (np.abs(kb.d(P)) < .006), v, 1.0)
    return daerah(fn, (-.19, Y_TEPI, -.24), (.19, .24, .24))

KAKI = {}
for _sn, _s in SISI.items():
    KAKI['depan_' + _sn] = ((_s * .11, .085, .11), (_s * .145, .012, .14))
    KAKI['belakang_' + _sn] = ((_s * .1, .085, -.11), (_s * .13, .012, -.13))

def buat():
    m = Model('Kura-kura', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .125, 0))
    m.tulang('leher', 'badan', (0, .095, .15)); m.tulang('kepala', 'leher', (0, .125, .26))
    m.tulang('ekor', 'badan', (0, .085, -.19))
    for n, (a, b) in KAKI.items():
        m.tulang('kaki_' + n, 'badan', a)
    # tempurung kubah + tepi + plastron
    m.tambah(kubah(), 'badan', 'tempurung', k=.012, lentur=.06)
    m.tambah(elips((0, Y_TEPI + .003, 0), (.186, .02, .238)), 'badan', 'tepi', k=.02, lentur=.06)
    m.tambah(elips((0, .074, 0), (.15, .03, .2)), 'badan', 'perut', k=.02, lentur=.06)
    # leher + kepala
    m.tambah(kapsul((0, .086, .16), (0, .118, .245), .033, .03), 'leher', 'kulit', k=.02, lentur=.022)
    m.tambah(elips((0, .13, .275), (.04, .035, .048)), 'kepala', 'kulit', k=.02, lentur=.03)
    m.tambah(elips((0, .122, .31), (.028, .024, .024)), 'kepala', 'kulit', k=.016, lentur=.02)
    # kaki pendek gemuk + telapak
    for n, (a, b) in KAKI.items():
        a = np.array(a); b = np.array(b)
        m.tambah(kapsul(a + (0, -.005, 0), b + (0, .008, 0), .03, .033), 'kaki_' + n, 'kulit', k=.018, lentur=.03)
        m.tambah(elips(b + (0, .001, .01), (.036, .014, .04)), 'kaki_' + n, 'kulit', k=.014, lentur=.02)
    # ekor
    m.tambah(kapsul((0, .085, -.18), (0, .055, -.262), .02, .004), 'ekor', 'kulit', k=.015, lentur=.03)
    m.kurang(kotak((0, -.2, 0), (3, .4, 3), .001), k=.003)
    # ---- cat
    m.cat(sisik(), 'sisik')
    for n, (a, b) in KAKI.items():
        b = np.array(b); s = np.sign(b[0]); arah = 1 if 'depan' in n else -1
        for i in (-1, 0, 1):
            m.cat(elips(b + (s * .006 + i * .016, .005, arah * .042 + abs(i) * -arah * .006), (.007, .009, .01)), 'cakar')
    for s in (-1, 1):
        e = np.array((s * .028, .142, .3))
        m.cat(elips(e, (.0085, .009, .01)), 'mata')
        m.cat(elips(e + (s * .004, .004, .006), (.003, .003, .003)), 'kilau')
    m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 1] - .117) - .0026, .29 - P[:, 2], np.abs(P[:, 0]) - .03]),
                 (-.05, .1, .28), (.05, .14, .35)), 'mulut')
    m.perhalus = 1
    m.kait_bobot = [tempurung_kaku]
    return m

def tempurung_kaku(m, V, J4, W4):
    """Tempurung keras: titik di permukaan tempurung, tepi dan plastron hanya ikut tulang badan
    (kepala/kaki yang masuk ke dalam tidak menarik atau menyok tempurung)."""
    d = np.min([kubah().d(V), elips((0, Y_TEPI + .003, 0), (.186, .02, .238)).d(V), elips((0, .074, 0), (.15, .03, .2)).d(V)], 0)
    kaku = d < .0035
    lemas = np.clip((d - .0035) / .01, 0, 1)            # peralihan 1 cm supaya kulit di pangkal leher/kaki tetap lentur
    ib = m.names.index('badan')
    J4 = J4.copy(); W4 = W4.copy()
    for i in np.where(lemas < 1)[0]:
        w = W4[i] * lemas[i]
        j = list(J4[i]); ww = list(w)
        if ib in j: ww[j.index(ib)] += 1 - lemas[i]
        else:
            k = int(np.argmin(ww)); j[k] = ib; ww[k] = 1 - lemas[i]
        ww = np.array(ww); J4[i] = j; W4[i] = ww / ww.sum()
    return J4, W4

def diam(t, D=4.0):
    o = {'badan': (.008 * gel(t, D), 0, 0, 0, .002 * gel(t, D, 1, .5), 0),
         'leher': (.04 * gel(t, D, 1, .3), .1 * gel(t, D, 1, 1), 0), 'kepala': (.06 * gel(t, D, 2, .6), .12 * gel(t, D, 1, 1.4), 0),
         'ekor': (0, .15 * gel(t, D), 0)}
    return o

def jalan(t, D=1.6):
    """Langkah diagonal pelan (depan kanan + belakang kiri bersamaan); kaki terangkat lembut ke samping."""
    o = {'badan': (.015 * gel(t, D, 2, .4), .03 * gel(t, D), .02 * gel(t, D, 1, .8)),
         'leher': (.03 * gel(t, D, 2, 1), -.08 * gel(t, D), 0), 'kepala': (.04 * gel(t, D, 2, 1.4), -.06 * gel(t, D, 1, .5), 0),
         'ekor': (0, .25 * gel(t, D, 1, .3), 0)}
    fase = {'depan_kanan': 0, 'belakang_kiri': 0, 'depan_kiri': .5, 'belakang_kanan': .5}
    for n, ph0 in fase.items():
        s = SISI[n.split('_')[1]]; ph = 2 * np.pi * (t / D + ph0)
        naik = lembut_pos(np.cos(ph + .4), .3)
        o['kaki_' + n] = (-.38 * np.sin(ph), 0, s * .28 * naik, 0, .012 * naik, 0)
    return gabung(o)

def sembunyi(t, D=3.5):
    """Kepala, kaki dan ekor ditarik masuk ke tempurung, tempurung turun ke tanah, diam sebentar, lalu keluar lagi."""
    e = ss(t / .9) * ss((D - t) / 1.0)
    add = {'badan': (0, 0, 0, 0, -.045 * e, 0), 'leher': (.05 * e, 0, 0, 0, -.012 * e, -.13 * e), 'kepala': (.1 * e, 0, 0, 0, 0, -.03 * e),
           'ekor': (-.4 * e, 0, 0, 0, .01 * e, .045 * e)}
    for n in KAKI:
        s = SISI[n.split('_')[1]]; arah = 1 if 'depan' in n else -1
        add['kaki_' + n] = (arah * .2 * e, 0, s * .5 * e, -s * .03 * e, .045 * e, -arah * .02 * e)
    diam0 = diam(0)
    return gabung(diam0, add)

def klip():
    return [('Diam', 4.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.6, jalan, True), ('Sembunyi', 3.5, sembunyi, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kura_kura.glb'), m, klip(), res=.0022, segitiga=7000,
                    info={'nama': 'Kura-kura', 'versi': '2.0', 'kategori': 'hewan'}))
