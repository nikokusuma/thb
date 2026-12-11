"""Kepiting v2.0 (halus): kepiting merah bergaya kartun. Karapas pipih melebar, mata bertangkai, dua capit besar
(jari bawah tetap, jari atas bisa menjepit), delapan kaki jalan beruas tiga yang menyatu mulus dengan badan. Bintik
karapas, ujung capit krem, mulut tersenyum, dan kilau mata berupa cat.
Tulang: akar, badan, mata_kanan/kiri, lengan_/siku_/tangan_/jari_ x (kanan|kiri), paha_/betis_/kaki_ k1..k4 x (kanan|kiri).
Klip: Diam (bernapas, mata dan capit bergerak pelan), Jalan (berjalan menyamping), Menjepit (capit terangkat, menjepit tiga kali).
python3 kepiting.py <folder_keluaran>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, '/home/claude/thb/3Dmodel/kode-sumber/halus')
import numpy as np
from halus import *
from hewan_halus import kaki_hewan, SISI

K = 1.6        # skala dari satuan rancangan
BAHAN = {'merah': mat('#d9472f', .5), 'merah2': mat('#a8301c', .55), 'jingga': mat('#ec6b3c', .5), 'krem': mat('#f7dfb8', .55),
         'mata': mat('#14100f', .25), 'kilau': mat('#ffffff', .3), 'mulut': mat('#7a2316', .6), 'kuku': mat('#8c2a18', .5)}

def Pk(*a): return np.array(a, float) * K
def kap(a, b, ra, rb=None): return kapsul(Pk(*a), Pk(*b), ra * K, (ra if rb is None else rb) * K)
def eli(c, r, R=None): return elips(Pk(*c), np.array(r, float) * K, R)
def dae(fn, lo, hi):
    """daerah dalam satuan rancangan: fn(u) dengan u = titik / K."""
    return daerah(lambda P: fn(P / K) * K, Pk(*lo), Pk(*hi))

LEG_Z = [.05, .018, -.014, -.046]          # posisi pangkal kaki (depan -> belakang)
LEG_DZ = [.035, .014, -.012, -.04]         # kaki mengipas: depan ke depan, belakang ke belakang
S0 = (.085, .068, .062); E0 = (.168, .084, .122); W0 = (.2, .076, .185)     # bahu, siku, pergelangan capit (sisi kiri, +X)
PIV = (.205, .092, .262)                                                  # engsel jari atas
TIP_T = (.176, .064, .358)                                                # ujung jari bawah (tetap)
TIP_A = (.18, .118, .345)                                                 # ujung jari atas pada pose ikat (terbuka)

def buat():
    m = Model('Kepiting', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', Pk(0, .07, 0))
    for sn, s in SISI.items():
        m.tulang('mata_' + sn, 'badan', Pk(s * .03, .1, .07))
        m.tulang('lengan_' + sn, 'badan', Pk(s * S0[0], S0[1], S0[2])); m.tulang('siku_' + sn, 'lengan_' + sn, Pk(s * E0[0], E0[1], E0[2]))
        m.tulang('tangan_' + sn, 'siku_' + sn, Pk(s * W0[0], W0[1], W0[2])); m.tulang('jari_' + sn, 'tangan_' + sn, Pk(s * PIV[0], PIV[1], PIV[2]))
    # karapas pipih melebar
    m.tambah(eli((0, .072, 0), (.115, .052, .085)), 'badan', 'merah', k=.02, lentur=.05)
    m.tambah(eli((0, .056, .03), (.1, .04, .074)), 'badan', 'merah', k=.02, lentur=.05)
    m.tambah(eli((0, .062, -.02), (.11, .044, .08)), 'badan', 'merah', k=.02, lentur=.05)
    m.tambah(eli((0, .05, 0), (.09, .03, .07)), 'badan', 'jingga', k=.02, lentur=.05)
    # tangkai mata + bola mata
    for sn, s in SISI.items():
        m.tambah(kap((s * .03, .1, .07), (s * .038, .13, .092), .0085, .0075), 'mata_' + sn, 'merah', k=.008, lentur=.02)
        m.tambah(eli((s * .039, .136, .097), (.0155, .0155, .0155)), 'mata_' + sn, 'merah', k=.006, lentur=.02)
    # capit: lengan atas, lengan bawah, telapak + jari bawah tetap, jari atas (bertulang sendiri)
    for sn, s in SISI.items():
        S = (s * S0[0], S0[1], S0[2]); E = (s * E0[0], E0[1], E0[2]); W = (s * W0[0], W0[1], W0[2]); P = (s * PIV[0], PIV[1], PIV[2])
        T1 = (s * TIP_T[0], TIP_T[1], TIP_T[2]); T2 = (s * TIP_A[0], TIP_A[1], TIP_A[2])
        m.tambah(kap(S, E, .024, .021), 'lengan_' + sn, 'merah', k=.014, lentur=.04)
        m.tambah(kap(E, W, .021, .026), 'siku_' + sn, 'merah', k=.014, lentur=.04)
        m.tambah(eli((s * .2, .076, .232), (.042, .034, .054)), 'tangan_' + sn, 'merah', k=.012, lentur=.03)
        m.tambah(kap((s * .196, .062, .252), T1, .021, .0065), 'tangan_' + sn, 'merah', k=.008, lentur=.03)
        m.tambah(kap(P, T2, .019, .0065), 'jari_' + sn, 'merah', k=.008, lentur=.02)
        m.cat(eli((T1[0], T1[1], T1[2] - .0), (.014, .014, .02)), 'krem')            # ujung jari tetap
        m.cat(eli((T2[0], T2[1], T2[2] - .0), (.014, .014, .02)), 'krem')            # ujung jari atas
    # kaki jalan: 4 pasang, tiga ruas
    for sn, s in SISI.items():
        for i in range(4):
            z = LEG_Z[i]; dz = LEG_DZ[i]
            tt = [(s * .09, .062, z), (s * .165, .118, z + dz * .5), (s * .222, .078, z + dz * .85), (s * .252, 0, z + dz)]
            kaki_hewan(m, 'k%d' % (i + 1), sn, [Pk(*p) for p in tt], [.011 * K, .0095 * K, .0075 * K, .0045 * K], 'badan', 'jingga', 'kuku',
                       (.0055 * K, .008 * K, .0055 * K), k_lebur=.005)
    m.kurang(kotak((0, -.2, 0), (4, .4, 4), .001), k=.003)
    # cat: bintik karapas, mulut, mata
    for (x, y, z, r) in [(-.04, .113, .012, .013), (.04, .113, .012, .013), (0, .12, -.025, .015), (-.07, .098, -.04, .011), (.07, .098, -.04, .011),
                         (0, .117, .035, .01), (-.075, .098, .012, .009), (.075, .098, .012, .009)]:
        m.cat(eli((x, y, z), (r, .02, r)), 'merah2')
    m.cat(dae(lambda u: np.where(u[:, 2] > .075, np.maximum(np.abs(u[:, 1] - (.042 + 7 * u[:, 0] ** 2)) - .0032, np.abs(u[:, 0]) - .034), 1.0),
              (-.06, .02, .06), (.06, .1, .15)), 'mulut')
    for sn, s in SISI.items():
        e = np.array((s * .039, .136, .097)) * K
        m.cat(elips(e + Pk(s * .001, .002, .009), np.array([.0125, .0125, .0095]) * K), 'mata')
        m.cat(elips(e + Pk(s * .004, .007, .016), np.array([.0042, .0042, .0042]) * K), 'kilau')
    m.perhalus = 2
    return m

KAKI = ['kaki_k%d_%s' % (i + 1, sn) for sn in SISI for i in range(4)]
LEG_PH = {('kanan', 1): 0, ('kanan', 2): .5, ('kanan', 3): 0, ('kanan', 4): .5, ('kiri', 1): .5, ('kiri', 2): 0, ('kiri', 3): .5, ('kiri', 4): 0}
CLOSE = .55      # sudut jari atas saat menutup sempurna

def klip(m):
    def capit(t, D, c0=.3, ca=.08, ph=0.0):
        o = {}
        for sn, s in SISI.items():
            o['lengan_' + sn] = (-.1 + .035 * gel(t, D, 1, ph + s), s * -.08 + .03 * gel(t, D, 2, ph), s * .05)
            o['siku_' + sn] = (-.12 + .05 * gel(t, D, 1, ph + 1 + s), 0, 0)
            o['jari_' + sn] = (c0 + ca * gel(t, D, 2, ph + 2 + s), 0, 0)
            o['mata_' + sn] = (.1 * gel(t, D, 2, ph + 1.3 * s), 0, s * (.1 + .08 * gel(t, D, 1, ph + s)))
        return o
    def diam(t, D=3.0):
        o = capit(t, D)
        o['badan'] = (.012 * gel(t, D), 0, .01 * gel(t, D, 1, .8), 0, .002 * gel(t, D, 2), 0)
        for sn, s in SISI.items():
            for i in range(4):
                th = 2 * np.pi * t / D + i
                o['paha_k%d_%s' % (i + 1, sn)] = (0, 0, s * .015 * gel(t, D, 1, i))
                o['betis_k%d_%s' % (i + 1, sn)] = (0, 0, s * .02 * gel(t, D, 1, i + .6))
        return o
    def jalan(t, D=1.2):
        o = capit(t, D, .35, .1)
        o['badan'] = (.01 * gel(t, D, 2), 0, .028 * gel(t, D, 1, .3), 0, 0, 0)
        for sn, s in SISI.items():
            for i in range(1, 5):
                th = 2 * np.pi * (t / D + LEG_PH[(sn, i)])
                sw = lembut_pos(np.sin(th), .3)
                o['paha_k%d_%s' % (i, sn)] = (0, .05 * np.cos(th) * (1 if i < 3 else -1), s * (.14 * sw - .05 * np.cos(th)))
                o['betis_k%d_%s' % (i, sn)] = (0, 0, s * (.5 * sw - .2 * np.cos(th)))
                o['kaki_k%d_%s' % (i, sn)] = (0, 0, s * (.2 * sw - .1 * np.cos(th)))
        return gabung(o)
    D3 = 5.0
    def menjepit(t, D=D3):
        e = amplop(t, D, .9, .9)
        snaps = kunci(t, [(0, 0), (1.3, 0), (1.55, 1), (1.8, 0), (2.05, 1), (2.3, 0), (2.55, 1), (2.8, 0), (D, 0)])
        add = {'badan': (-.05 * e, 0, 0, 0, .01 * e, 0)}
        for sn, s in SISI.items():
            add['lengan_' + sn] = (-.45 * e, s * -.1 * e, s * .1 * e)
            add['siku_' + sn] = (-.5 * e, 0, 0)
            add['jari_' + sn] = (e * (-.2 + (CLOSE - .1) * snaps), 0, 0)
            add['mata_' + sn] = (-.2 * e, 0, s * .15 * e)
            for i in range(4):
                add['betis_k%d_%s' % (i + 1, sn)] = (0, 0, s * .06 * e)
        return gabung(diam(t * 3.0 / D), add)
    return [('Diam', 3.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.2, jalan, True), ('Menjepit', D3, menjepit, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kepiting.glb'), m, klip(m), res=.0034, segitiga=12000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Kepiting', 'versi': '2.0', 'kategori': 'hewan'}))
