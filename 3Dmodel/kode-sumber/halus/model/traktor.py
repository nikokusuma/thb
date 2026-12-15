"""Traktor v2.0 (halus): traktor kartun bertubuh hijau kebiruan (tanpa merek), kap mesin, rangka, kabin terbuka berkanopi,
jok, knalpot, dan blok belakang = satu permukaan mulus; lampu, kisi-kisi, dan garis samping = cat.
Bagian bergerak kaku dengan poros: empat roda (dua belakang besar bergerigi V, dua depan beralur) yang berputar, roda depan
yang berbelok, setir yang ikut berputar di porosnya, bajak tiga mata yang bisa diangkat dengan engsel, dan tiga kepulan asap knalpot.
Tulang: akar, badan, kemudi, asap_1..3, roda_belakang_kanan/kiri, putar_depan_* + roda_depan_*, bajak.
Klip: Diam (mesin menyala pelan, asap mengepul), Melaju (roda berputar, setir dan roda depan berbelok), Mengangkat Bajak.
python3 traktor.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *
for _p in (HERE, '/home/claude/thb/3Dmodel/kode-sumber/halus/model'):
    if _p not in sys.path: sys.path.insert(0, _p)
import truk_bak
from truk_bak import ModelTruk, jendela   # pemecahan tepi segitiga di sekitar batas cat (tetap di model/)
import fast_simplification as _fs
_fs.simplify = truk_bak._simp_asli   # pakai penyederhanaan standar

BAHAN = {'badan': mat('#1f9c98', .45), 'badan2': mat('#15706e', .5), 'kuning': mat('#f4b72b', .45), 'ban': mat('#25262b', .85),
         'logam': mat('#c4c9d0', .3, .7), 'abu': mat('#6e747c', .6), 'hitam': mat('#2a2c32', .6), 'jok': mat('#3b3f48', .8),
         'lampu': mat('#fff3b8', .25), 'merah': mat('#d9302b', .4), 'asap': mat('#e1e4e9', .95), 'bajak': mat('#d9732a', .5),
         'garis': mat('#f4efe2', .5)}

RR, RF = .54, .30                            # jari-jari roda belakang / depan
AR = np.array([.78, .54, -.45])              # as belakang (|x|, y, z)
AF = np.array([.60, .30, 1.0])               # as depan
EX = np.array([-.17, 1.84, 1.10])            # ujung knalpot
PV = np.array([0, .68, -1.05])               # engsel bajak
KC = np.array([0, 1.28, .14])                # pusat setir
DK = np.array([0, .8, -.6]); DK = DK / np.linalg.norm(DK)   # arah tiang setir
RODA_BEL = {'roda_belakang_kanan': -1, 'roda_belakang_kiri': 1}
RODA_DEP = {'kanan': -1, 'kiri': 1}


def sayap_busur(cx, cy, cz, R=.66, hw=.24, tebal=.036, a0=-52, a1=58):
    """Sayap (spatbor) melengkung di atas roda: kulit tebal berbentuk busur, tepinya dibulatkan halus."""
    A0, A1 = np.radians(a0), np.radians(a1)
    def fn(P):
        x = P[:, 0] - cx; y = P[:, 1] - cy; z = P[:, 2] - cz
        r = np.hypot(y, z); phi = np.arctan2(z, y)
        d_ring = np.abs(r - R) - tebal
        d_a = np.maximum(phi - A1, A0 - phi) * R
        return smax(smax(d_ring, np.abs(x) - hw, .03), d_a, .03)
    return daerah(fn, (cx - hw - .05, cy - .1, cz - R - .05), (cx + hw + .05, cy + R + .05, cz + R + .05))


def buat():
    m = ModelTruk('Traktor', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', (0, .6, .2))
    m.tulang('kemudi', 'badan', tuple(KC))
    for i in (1, 2, 3): m.tulang('asap_%d' % i, 'badan', tuple(EX))
    m.tulang('bajak', 'badan', tuple(PV))
    for n, s in RODA_BEL.items(): m.tulang(n, 'akar', (s * AR[0], AR[1], AR[2]))
    for sn, s in RODA_DEP.items():
        m.tulang('putar_depan_' + sn, 'akar', (s * AF[0], AF[1], AF[2]))
        m.tulang('roda_depan_' + sn, 'putar_depan_' + sn, (s * AF[0], AF[1], AF[2]))
    B = 'badan'
    # ---- rangka, kap mesin, blok belakang
    m.tambah(kotak((0, .6, .15), (.44, .22, 2.0), .06), B, 'badan2', k=.04, lentur=.08)
    m.tambah(kotak((0, .86, .9), (.58, .5, 1.1), .12), B, 'badan', k=.04, lentur=.08)
    m.tambah(elips((0, 1.08, .88), (.27, .1, .52)), B, 'badan', k=.08, lentur=.08)
    m.tambah(kotak((0, .66, 1.52), (.5, .18, .14), .05), B, 'abu', k=.03, lentur=.05, prioritas=.004)       # bumper depan
    m.tambah(kotak((0, .44, 1.0), (.34, .2, .36), .05), B, 'badan2', k=.03, lentur=.05)                     # tumpuan as depan
    m.tambah(silinder((-AF[0], AF[1], AF[2]), (AF[0], AF[1], AF[2]), .05, .015), B, 'abu', k=.02, lentur=.05)
    m.tambah(kotak((0, .82, -.28), (.5, .4, 1.0), .1), B, 'badan', k=.04, lentur=.08)                       # blok transmisi
    m.tambah(silinder((-AR[0], AR[1], AR[2]), (AR[0], AR[1], AR[2]), .065, .02), B, 'abu', k=.02, lentur=.05)  # as belakang
    m.tambah(kotak((0, .98, -.25), (.8, .05, 1.0), .02), B, 'badan2', k=.02, lentur=.05)                   # lantai kabin
    # jok + sandaran
    m.tambah(kapsul((0, .98, -.33), (0, 1.06, -.33), .055), B, 'abu', k=.02, lentur=.05)
    m.tambah(kotak((0, 1.1, -.33), (.44, .12, .42), .05), B, 'jok', k=.03, lentur=.05, prioritas=.006)
    m.tambah(kotak((0, 1.32, -.56), (.44, .42, .12), .05, rotx(-.14)), B, 'jok', k=.03, lentur=.05, prioritas=.006)
    # dasbor + tiang setir
    m.tambah(kotak((0, 1.1, .3), (.36, .2, .16), .05), B, 'badan', k=.03, lentur=.05)
    m.tambah(kapsul((0, 1.12, .3), tuple(KC - DK * .02), .03), B, 'hitam', k=.02, lentur=.04, prioritas=.003)
    # kanopi: empat tiang + atap
    for s in (-1, 1):
        m.tambah(kapsul((s * .34, .98, -.72), (s * .34, 1.86, -.72), .056), B, 'badan2', k=.03, lentur=.05)
        m.tambah(kapsul((s * .34, 1.0, .2), (s * .34, 1.86, .2), .056), B, 'badan2', k=.03, lentur=.05)
    m.tambah(kotak((0, 1.9, -.26), (.94, .12, 1.14), .055), B, 'badan', k=.03, lentur=.05)
    # knalpot
    m.tambah(silinder((EX[0], 1.1, EX[2]), (EX[0], 1.72, EX[2]), .05, .015), B, 'abu', k=.01, lentur=.04)
    m.tambah(kapsul((EX[0], 1.7, EX[2]), (EX[0], 1.77, EX[2]), .07, .064), B, 'hitam', k=.01, lentur=.04, prioritas=.003)
    # sayap (spatbor) belakang: satu kulit busur di atas roda + lengan penyangga
    for s_ in (-1, 1):
        m.tambah(sayap_busur(s_ * AR[0], AR[1], AR[2]), B, 'badan', k=.02, lentur=.05)
        m.tambah(kapsul((s_ * .38, .98, AR[2]), (s_ * .6, 1.17, AR[2]), .05), B, 'badan2', k=.04, lentur=.06)
    # gandengan belakang
    m.tambah(kotak((0, .55, -.9), (.3, .13, .3), .03), B, 'abu', k=.02, lentur=.05)
    for s in (-1, 1):
        m.tambah(kapsul((s * .2, .52, -.7), (s * .2, .6, PV[2] + .02), .028), B, 'abu', k=.02, lentur=.05)
    # ---- cat badan
    for s in (-1, 1):
        m.cat(elips((s * .17, .96, 1.45), (.058, .058, .07)), 'lampu')                  # lampu depan
        m.cat(elips((s * .22, .76, -.78), (.05, .04, .06)), 'merah')                    # lampu belakang
    m.cat(jendela((0, .8, 1.45), 'z', .17, .1, .04), 'hitam')                            # kisi-kisi (satu panel)
    m.pra = .06; m.perhalus = 1

    # ---- setir (berputar di porosnya)
    Rt = sumbu(DK); xs, zs = Rt[:, 0], Rt[:, 2]
    st = Bagian(BAHAN, res=.0022, segitiga=1300); st.perhalus = 0
    st.tambah(torus(KC, .165, .017, Rt), None, 'hitam', k=.004)
    for a in (0, 2 * np.pi / 3, 4 * np.pi / 3):
        d = np.cos(a) * xs + np.sin(a) * zs
        st.tambah(kapsul(KC, KC + d * .165, .012), None, 'hitam', k=.006)
    st.tambah(silinder(KC - DK * .03, KC + DK * .035, .034, .008), None, 'logam', k=.005)
    st.tambah(silinder(KC + DK * .01, KC + DK * .075, .014, .004) if False else kapsul(KC + xs * .15 + DK * .0, KC + xs * .15 + DK * .06, .017), None, 'kuning', k=.004)
    m.pasang(st, 'kemudi')
    # ---- asap knalpot
    for i in (1, 2, 3):
        a = Bagian(BAHAN, res=.0045, segitiga=420); a.perhalus = 0
        a.tambah(elips(EX, (.06, .05, .055)), None, 'asap', k=.02)
        a.tambah(elips(EX + (.04, .03, -.01), .042), None, 'asap', k=.02)
        a.tambah(elips(EX + (-.035, .02, .02), .036), None, 'asap', k=.02)
        m.pasang(a, 'asap_%d' % i)
    # ---- roda
    def pasang_roda(c, R, hw, rim, jenis):
        res = .0072 if jenis == 'belakang' else .0058
        b = Bagian(BAHAN, res=res, segitiga=1700 if jenis == "belakang" else 1100); b.perhalus = 1
        c = np.asarray(c, float)
        ax = lambda w: (c + (-w, 0, 0), c + (w, 0, 0))
        if jenis == 'belakang':
            b.tambah(silinder(*ax(hw), R - .045, .09), None, 'ban', k=.004)
            N = 15
            for i in range(N):
                a0 = 2 * np.pi * i / N
                for s in (-1, 1):
                    P0 = c + np.array([0, np.cos(a0), np.sin(a0)]) * (R - .033)
                    a1 = a0 - .28
                    P1 = c + np.array([s * (hw - .035), np.cos(a1), np.sin(a1)]) * np.array([1, R - .033, R - .033])
                    b.tambah(kapsul(P0, P1, .036), None, 'ban', k=.012)
        else:
            b.tambah(silinder(*ax(hw), R - .045, .05), None, 'ban', k=.004)
            Mx = np.stack([[0, 1.0, 0], [1.0, 0, 0], [0, 0, 1.0]], 1)
            for xo in (-.07, 0, .07):
                b.tambah(torus(c + (xo, 0, 0), R - .03, .036, Mx), None, 'ban', k=.01)
        b.tambah(silinder(*ax(hw + .012), rim, .03), None, 'kuning', k=.004)
        b.tambah(silinder(*ax(hw + .035), rim * .36, .02), None, 'logam', k=.004)
        b.cat(daerah(lambda P, c=c, hw=hw, rim=rim: np.where(np.abs(P[:, 0] - c[0]) > hw + .005,
                      np.maximum(np.hypot(P[:, 1] - c[1], P[:, 2] - c[2]) - rim * .78, rim * .42 - np.hypot(P[:, 1] - c[1], P[:, 2] - c[2])), 1.0),
                      c - (hw + .1, rim, rim), c + (hw + .1, rim, rim)), 'abu')
        return b
    for n, s in RODA_BEL.items():
        m.pasang(pasang_roda((s * AR[0], AR[1], AR[2]), RR, .2, .32, 'belakang'), n)
    for sn, s in RODA_DEP.items():
        m.pasang(pasang_roda((s * AF[0], AF[1], AF[2]), RF, .11, .175, 'depan'), 'roda_depan_' + sn)
    # ---- bajak tiga mata (engsel di gandengan belakang)
    bj = Bagian(BAHAN, res=.0078, segitiga=3200); bj.perhalus = 0
    ujung = np.array([.28, -.05, -.9])
    bj.tambah(kapsul(PV, PV + ujung, .062, .052), None, 'bajak', k=.014)
    bj.tambah(silinder(PV + (-.1, 0, 0), PV + (.1, 0, 0), .046, .012), None, 'logam', k=.006)
    for s_ in (.3, .63, .96):
        P = PV + ujung * s_
        E_ = P + np.array([0, -.58, -.12])
        bj.tambah(kapsul(P, E_ + (0, .22, 0), .05, .044), None, 'bajak', k=.014)
        bj.tambah(kapsul(E_ + (0, .22, 0), E_, .044, .04), None, 'logam', k=.006, prioritas=.01)
        bj.tambah(kotak(E_ + (.05, .05, .03), (.034, .24, .3), .014, roty(.6) @ rotz(-.25)), None, 'logam', k=.008)
        bj.tambah(kapsul(E_ + (0, .0, .15), E_ + (0, -.01, -.04), .03, .02), None, 'logam', k=.01)
    m.pasang(bj, 'bajak')
    return m


# ---- animasi
ROTASI_ASAP = [(1, 0.0), (2, 1 / 3), (3, 2 / 3)]
def asap_(t, D, per):
    o = {}; sk = {}
    for i, f in ROTASI_ASAP:
        u = ((t / per) + f) % 1.0
        o['asap_%d' % i] = (0, 0, 0, .03 * np.sin(2 * np.pi * u), .62 * u, -.15 * u)
        sk['asap_%d' % i] = .05 + 2.1 * np.sin(np.pi * u) ** .8
    return o, sk

def getar(t, D, a=.0025):
    return {'badan': (a * 2.0 * gel(t, D, 7, .4), 0, a * 1.5 * gel(t, D, 5, 1.1), 0, a * gel(t, D, 9), 0)}

def putar_kemudi(off, ang):
    off['kemudi'] = off.get('kemudi', np.eye(4)) @ AA(DK, ang)
    return off

def diam_(t, D=3.0):
    o = getar(t, D, .0028)
    a, sk = asap_(t, D, D)
    off = gabung(o, a)
    putar_kemudi(off, .06 * gel(t, D))
    return skala_tulang(off, sk)

def melaju_(t, D=5.0):
    ph = 2 * np.pi * t / D
    o = {'badan': (.008 * gel(t, D, 2, .6), 0, .006 * gel(t, D, 3, 1.2), 0, .006 * gel(t, D, 4), 0)}
    for n in RODA_BEL: o[n] = (2 * np.pi * 5 * t / D, 0, 0)
    for sn in RODA_DEP:
        o['roda_depan_' + sn] = (2 * np.pi * 9 * t / D, 0, 0)
        o['putar_depan_' + sn] = (0, .24 * np.sin(ph), 0)
    o['bajak'] = (.012 * gel(t, D, 3, .3), 0, 0)
    a, sk = asap_(t, D, D / 2)
    off = gabung(o, a, getar(t, D, .0016))
    putar_kemudi(off, -.7 * np.sin(ph))
    return skala_tulang(off, sk)

D_B = 6.5
def mengangkat_bajak_(t, D=D_B):
    th = kunci(t, [(0, 0), (.8, 0), (2.5, .52), (4.0, .52), (5.6, 0), (D, 0)])
    rev = ss(t / .8) * ss((D - t) / .8)
    o = {'bajak': (th, 0, 0), 'badan': (.012 * (th / .52) + .004 * gel(t, D, 6) * rev, 0, 0)}
    a, sk = asap_(t, 3.0, 3.0)
    off = gabung(o, a, getar(t, D, .0028 + .0016 * rev))
    putar_kemudi(off, .5 * kunci(t, [(0, 0), (1.0, 0), (2.5, -.35), (4.0, .3), (5.6, 0), (D, 0)]))
    return skala_tulang(off, sk)

def klip(m=None):
    return [('Diam', 3.0, diam_, True), ('Melaju', 5.0, melaju_, True), ('Mengangkat Bajak', D_B, mengangkat_bajak_, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'traktor.glb'), m, klip(m), res=.011, segitiga=6000,
                    info={'nama': 'Traktor', 'versi': '2.0', 'kategori': 'benda'}))
