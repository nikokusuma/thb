"""Beruang Madu v2.0 (halus): beruang madu (beruang terkecil, asli Sumatra dan Kalimantan) berbulu hitam legam dengan moncong cokelat muda,
bercak dada berbentuk bulan sabit kuning keemasan, telinga bulat kecil dan cakar panjang yang pucat. Badan, kepala, moncong, leher, kaki
dan ekor satu permukaan mulus; mata, hidung, mulut, bercak dada dan cakar berupa cat (tanpa tonjolan tempelan).
Rahang bawah terpisah oleh celah mulut (membuka saat mengendus).
Tulang: akar, pinggul, badan, leher, kepala, rahang, ekor1-2, paha_/betis_/kaki_ x depan/belakang x kanan/kiri.
Klip: Diam, Jalan, Mengendus (kepala turun, hidung bergoyang mengendus tanah, lalu menegakkan kepala).
python3 beruang_madu.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if os.path.isdir(_p) and _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *
from hewan_halus import *

BAHAN = {'bulu': mat('#231d1b', .82), 'moncong': mat('#dcb47c', .75), 'dada': mat('#f0b23c', .75), 'hidung': mat('#0f0d0d', .35),
         'mata': mat('#4a2a18', .3), 'pupil': mat('#050404', .3), 'kilau': mat('#ffffff', .3), 'mulut': mat('#5a2a2e', .6),
         'cakar': mat('#efe3c6', .6), 'telinga': mat('#8a6a4c', .8)}

KAKI_TITIK = {}
for _sn, _s in SISI.items():
    KAKI_TITIK['depan_' + _sn] = [(_s * .17, .42, .27), (_s * .17, .23, .31), (_s * .17, .09, .3), (_s * .17, 0, .36)]
    KAKI_TITIK['belakang_' + _sn] = [(_s * .18, .45, -.3), (_s * .18, .26, -.34), (_s * .18, .09, -.37), (_s * .18, 0, -.3)]
EKOR = [(0, .6, -.5), (0, .57, -.6), (0, .5, -.66)]
Y_MULUT = .6

class ModelLokal(Model):
    """Pemecahan segitiga ekstra HANYA di zona kecil (wajah, bercak dada) supaya batas cat tajam tanpa memboroskan segitiga."""
    zona = []
    def _perhalus_batas(s, V, F, N, res=.008):
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c in s.cat_list:
            dc = c['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        dz = np.zeros(len(F), bool)
        for (pc, rz) in s.zona: dz |= np.linalg.norm(C - pc, axis=1) < rz
        near &= (L > res * .45) & dz
        return s._pecah(V, F, N, near)

def buat():
    m = ModelLokal('Beruang Madu', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .52, -.3))
    m.tulang('badan', 'pinggul', (0, .58, .08))
    m.tulang('leher', 'badan', (0, .62, .36))
    m.tulang('kepala', 'leher', (0, .66, .55))
    m.tulang('rahang', 'kepala', (0, Y_MULUT, .72))
    m.tulang('ekor1', 'pinggul', EKOR[0]); m.tulang('ekor2', 'ekor1', EKOR[1])
    # badan: dada dalam, bahu tegap, pinggul bulat
    m.tambah(elips((0, .55, .06), (.27, .3, .46)), 'badan', 'bulu', k=.1, lentur=.18)
    m.tambah(elips((0, .6, .28), (.24, .27, .24)), 'badan', 'bulu', k=.1, lentur=.16)
    m.tambah(elips((0, .54, -.26), (.26, .28, .3)), 'pinggul', 'bulu', k=.1, lentur=.18)
    m.tambah(kapsul((0, .6, .3), (0, .66, .52), .2, .155), 'leher', 'bulu', k=.06, lentur=.12)
    # kepala: bulat lebar, moncong memanjang, telinga bulat kecil
    m.tambah(elips((0, .67, .62), (.175, .165, .17)), 'kepala', 'bulu', k=.04, lentur=.06)
    m.tambah(kapsul((0, .64, .72), (0, .6, .84), .088, .064), 'kepala', 'bulu', k=.05, lentur=.04)
    for s in (-1, 1):
        m.tambah(elips((s * .125, .81, .56), (.058, .058, .034), rotz(-s * .35)), 'kepala', 'bulu', k=.03, lentur=.04)
        m.cat(elips((s * .125, .807, .578), (.036, .036, .02), rotz(-s * .35)), 'telinga')
    m.tambah(kapsul((0, .585, .73), (0, .585, .83), .052, .04), 'rahang', 'bulu', k=.02, lentur=.012)
    m.kurang(kotak((0, Y_MULUT, .84), (.22, .007, .2), .0025), k=.003)
    # ekor pendek
    m.tambah(kapsul(EKOR[0], EKOR[1], .055, .045), 'ekor1', 'bulu', k=.05, lentur=.07)
    m.tambah(kapsul(EKOR[1], EKOR[2], .045, .03), 'ekor2', 'bulu', k=.02, lentur=.06)
    # kaki
    for sn, s in SISI.items():
        kaki_hewan(m, 'depan', sn, KAKI_TITIK['depan_' + sn], [.12, .09, .076, .07], 'badan', 'bulu', 'bulu', (.075, .045, .095), k_lebur=.05)
        kaki_hewan(m, 'belakang', sn, KAKI_TITIK['belakang_' + sn], [.135, .095, .078, .07], 'pinggul', 'bulu', 'bulu', (.072, .045, .09), k_lebur=.05)
    m.kurang(kotak((0, -.2, 0), (3, .4, 3), .001), k=.005)
    # ---- cat
    m.cat(elips((0, .62, .86), (.13, .11, .12)), 'moncong')                              # moncong cokelat muda (ujung depan)
    def pada(x, y):
        zs = np.linspace(.95, .15, 600)
        d = m.sdf(np.stack([np.full_like(zs, x), np.full_like(zs, y), zs], 1))
        z = zs[int(np.argmax(d < 0))]
        return np.array([x, y, z - .004])
    bs = [pada(x, .37 + .13 * (x / .11) ** 2) for x in np.linspace(-.11, .11, 15)]
    m.cat(tabung_jalur(bs, .021), 'dada')                                                  # bulan sabit dada
    m.cat(elips(bs[0], .021), 'dada'); m.cat(elips(bs[-1], .021), 'dada')
    for s in (-1, 1):
        e = np.array([s * .082, .72, .765])
        m.cat(elips(e, (.03, .03, .03)), 'mata')
        m.cat(elips(e + (s * .003, -.002, .01), (.02, .021, .024)), 'pupil')
        m.cat(elips(e + (s * .009, .011, .017), (.0085, .0085, .012)), 'kilau')
    m.cat(elips((0, .634, .885), (.05, .042, .04)), 'hidung')                              # hidung hitam
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - Y_MULUT) - .0042, .74 - P[:, 2])), 'mulut')
    for n, t in KAKI_TITIK.items():                                                      # cakar pucat di ujung telapak
        p = np.array(t[3]); dep = n.startswith('depan')
        m.cat(elips(p + (0, .02, .105 if dep else .098), (.058, .02, .03 if dep else .024)), 'cakar')
    m.zona = [(np.array([0, .68, .76]), .2), (np.array([0, .43, .47]), .17)]
    m.perhalus = 2
    return m

KAKI = ['kaki_depan_kanan', 'kaki_depan_kiri', 'kaki_belakang_kanan', 'kaki_belakang_kiri']

def diam(t, D=3.2):
    return {'badan': (.014 * gel(t, D), 0, 0), 'leher': (.02 * gel(t, D, 1, .5), .05 * gel(t, D, 1, 1), 0),
            'kepala': (.035 * gel(t, D, 2, .3), .14 * gel(t, D, 1, .5), .02 * gel(t, D, 1, 1)), 'rahang': (.012 + .008 * gel(t, D, 2), 0, 0),
            'ekor1': (.04 * gel(t, D, 2), 0, .1 * gel(t, D)), 'ekor2': (.05 * gel(t, D, 2, .4), 0, .15 * gel(t, D, 1, .9))}

def jalan(t, D=1.5):
    kk = kaki_list(m_ref[0])
    o = pose_jalan4(t, D, kk, .3, 'langkah', .9)
    ext = {'badan': (.012 * gel(t, D, 2), .035 * gel(t, D), .025 * gel(t, D)), 'pinggul': (0, -.035 * gel(t, D), .025 * gel(t, D, 1, .5)),
           'kepala': (.05 * gel(t, D, 2, 1), -.05 * gel(t, D), 0), 'leher': (.07 + .03 * gel(t, D, 2, .6), .03 * gel(t, D, 1, .8), 0),
           'ekor1': (.05, 0, .12 * gel(t, D)), 'ekor2': (.05, 0, .18 * gel(t, D, 1, -.7))}
    return gabung(o, ext)

def mengendus(t, D=5.0):
    e = amplop(t, D, 1.1, 1.1)
    snf = ss((t - 1.1) / .4) * ss((D - 1.3 - t) / .4)
    kn = lambda hz, ph=0: np.sin(2 * np.pi * hz * t + ph)
    add = {'badan': (.07 * e, 0, 0), 'leher': ((.5 + .05 * kn(1.6, .4) * snf) * e, .2 * kn(.8) * snf * e, 0),
           'kepala': ((.35 + .06 * kn(1.6, 1.0) * snf) * e, .3 * kn(.8, .5) * snf * e, 0),
           'rahang': (.05 * (.5 + .5 * kn(4.0)) * snf, 0, 0),
           'paha_depan_kanan': (-.1 * e, 0, 0), 'paha_depan_kiri': (-.1 * e, 0, 0),
           'betis_depan_kanan': (.14 * e, 0, 0), 'betis_depan_kiri': (.14 * e, 0, 0),
           'ekor1': (.05 * e, 0, .25 * kn(1.2) * snf), 'ekor2': (0, 0, .35 * kn(1.2, -.7) * snf)}
    return gabung(diam(t * 3.2 / D), add)

m_ref = [None]
def klip():
    return [('Diam', 3.2, lambda t: gabung(diam(t)), True), ('Jalan', 1.5, jalan, True), ('Mengendus', 5.0, mengendus, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat(); m_ref[0] = m
    print(tulis_glb(os.path.join(out, 'beruang_madu.glb'), m, klip(), res=.0045, segitiga=22000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Beruang Madu', 'versi': '2.0', 'kategori': 'hewan'}))
