"""Laba-laba v2.0 (halus): laba-laba kartun bertubuh dua ruas (kepala-dada dan perut bulat besar) berwarna cokelat jingga dengan
bercak krem di perut (cat), delapan mata (dua besar di depan), sepasang taring kecil yang bisa membuka-menutup, sepasang palpus pendek,
dan delapan kaki berbuku tiga ruas yang terbuka lebar. Seluruh tubuh dan kaki = satu permukaan mulus; mata, bercak, dan cincin lutut = cat.
Tulang: akar, badan (kepala-dada), perut, taring_kanan/kiri, dan per kaki: paha, betis, telapak, ujung (4 pasang x kanan/kiri).
Klip: Diam (bernapas, kaki bergetar halus), Jalan (gaya tetrapod: empat kaki melangkah bergantian), Menyapa (dua kaki depan terangkat dan melambai).
python3 laba_laba.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'badan': mat('#8a4426', .55), 'perut': mat('#4a2a3a', .55), 'bercak': mat('#f0d9a8', .6), 'kaki': mat('#6e3520', .55),
         'sendi': mat('#e0a65a', .55), 'mata': mat('#120d10', .2), 'kilau': mat('#ffffff', .3), 'taring': mat('#f2e6c8', .4),
         'palpus': mat('#a45a34', .55), 'dahi': mat('#c87a45', .55)}
SISI = {'kanan': -1, 'kiri': 1}
RF = .0075
# pasangan kaki (dari depan ke belakang): z pinggul, lutut(x,y,dz), siku(x,y,dz), telapak(x,dz)
PASANG = {'1': (.085, (.15, .30, .14), (.26, .16, .24), (.31, .30)),
          '2': (.05, (.17, .31, .07), (.29, .17, .12), (.35, .15)),
          '3': (.015, (.17, .31, -.06), (.29, .17, -.11), (.34, -.17)),
          '4': (-.02, (.15, .29, -.15), (.26, .16, -.25), (.30, -.34))}


def titik(ln, s):
    zh, (kx, ky, kz), (ax, ay, az), (fx, fz) = PASANG[ln]
    return (np.array((s * .042, .155, zh)), np.array((s * kx, ky, zh + kz)), np.array((s * ax, ay, zh + az)), np.array((s * fx, RF, zh + fz)))


def buat():
    m = Model('Laba-laba', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .16, .05)); m.tulang('perut', 'badan', (0, .17, -.05))
    for sn, s in SISI.items():
        m.tulang('taring_' + sn, 'badan', (s * .02, .14, .125))
        for ln in PASANG:
            H, K, A, F = titik(ln, s); nm = '%s_%s' % (ln, sn)
            m.tulang('paha_' + nm, 'badan', tuple(H)); m.tulang('betis_' + nm, 'paha_' + nm, tuple(K))
            m.tulang('telapak_' + nm, 'betis_' + nm, tuple(A)); m.tulang('ujung_' + nm, 'telapak_' + nm, tuple(F))
            m.tambah(kapsul(H, K, .022, .016), 'paha_' + nm, 'kaki', k=.02, lentur=.03)
            m.tambah(kapsul(K, A, .016, .0125), 'betis_' + nm, 'kaki', k=.014, lentur=.025)
            m.tambah(kapsul(A, F + (0, RF * .6, 0), .0125, .0078), 'telapak_' + nm, 'kaki', k=.012, lentur=.02)
            m.tambah(elips(F + (0, RF * .2, 0), (.0085, RF, .0085)), 'ujung_' + nm, 'kaki', k=.006, lentur=.012)
            m.cat(elips(K, (.021, .021, .021)), 'sendi'); m.cat(elips(A, (.0165, .0165, .0165)), 'sendi')
    # kepala-dada, dahi, sambungan perut (pedikel), perut besar
    m.tambah(elips((0, .16, .048), (.078, .06, .1)), 'badan', 'badan', k=.04, lentur=.05)
    m.tambah(elips((0, .178, .108), (.06, .052, .05)), 'badan', 'dahi', k=.035, lentur=.04, prioritas=.003)
    m.tambah(elips((0, .165, -.04), (.035, .03, .04)), 'perut', 'badan', k=.02, lentur=.03)
    m.tambah(elips((0, .185, -.15), (.108, .105, .14)), 'perut', 'perut', k=.05, lentur=.06)
    m.tambah(elips((0, .178, -.265), (.045, .045, .05)), 'perut', 'perut', k=.04, lentur=.05)
    # palpus pendek dan taring
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .034, .138, .13), (s * .046, .115, .17), .013, .009), 'badan', 'palpus', k=.01, lentur=.02)
        m.tambah(kapsul((s * .02, .14, .125), (s * .016, .112, .15), .02, .013), 'taring_' + sn, 'badan', k=.01, lentur=.02, prioritas=.002)
        m.tambah(kapsul((s * .016, .112, .15), (s * .012, .088, .163), .012, .005), 'taring_' + sn, 'taring', k=.006, lentur=.015, prioritas=.004)
    m.kurang(kotak((0, -.05, 0), (2, .1, 2), .001), k=.002)
    # cat: mata (dua besar + enam kecil), bercak perut
    for s in (-1, 1):
        e = np.array((s * .026, .192, .146))
        m.cat(elips(e, (.017, .02, .03)), 'mata'); m.cat(elips(e + (s * -.003, .009, .001), (.0065, .0065, .0065)), 'kilau')
        for (dx, dy, dz, r) in ((.05, .2, .118, .011), (.038, .216, .124, .0085), (.054, .212, .094, .0085)):
            m.cat(elips((s * dx, dy, dz), (r, r, r * 1.3)), 'mata')
    for (zc, rx, rz) in ((-.085, .026, .02), (-.135, .03, .024), (-.185, .026, .022), (-.23, .016, .016)):
        m.cat(elips((0, .29, zc), (rx, .06, rz)), 'bercak')
    for s in (-1, 1):
        m.cat(elips((s * .075, .225, -.14), (.02, .015, .04), rotz(s * .5)), 'bercak')
        m.cat(elips((s * .08, .21, -.2), (.016, .013, .03), rotz(s * .5)), 'bercak')
    m.perhalus = 2
    return m


LEGS = ['%s_%s' % (l, sn) for l in PASANG for sn in SISI]
KAKI = ['ujung_' + n for n in LEGS]
GRUP_A = {'1_kiri', '2_kanan', '3_kiri', '4_kanan'}


def diam_o(t, D=4.0):
    o = {'badan': (.012 * gel(t, D, 2), 0, .006 * gel(t, D)), 'perut': (.04 * gel(t, D, 2, .6), .03 * gel(t, D, 1, .4), 0)}
    for i, nm in enumerate(LEGS):
        s = -1 if nm.endswith('kanan') else 1
        o['paha_' + nm] = (0, .015 * gel(t, D, 1, i * .8), s * .02 * gel(t, D, 2, i * .7))
        o['betis_' + nm] = (0, 0, s * .03 * gel(t, D, 2, i * .7 + .6))
    for sn, s in SISI.items():
        o['taring_' + sn] = (0, 0, s * (.03 + .03 * gel(t, D, 3, s)))
    return o

def diam_(t, D=4.0):
    return gabung(diam_o(t, D))

def jalan_(t, D=1.2):
    ph0 = 2 * np.pi * t / D; o = {}
    A = {'1': .4, '2': .3, '3': .3, '4': .4}
    for nm in LEGS:
        ln, sn = nm.split('_'); s = SISI[sn]
        ph = ph0 + (0 if nm in GRUP_A else np.pi)
        f = A[ln] * np.sin(ph); ang = lembut_pos(np.cos(ph), .5)
        o['paha_' + nm] = (0, -s * f, s * .3 * ang)
        o['betis_' + nm] = (0, 0, s * .45 * ang)
        o['telapak_' + nm] = (0, 0, -s * .12 * ang)
    o['badan'] = (.012 * np.sin(2 * ph0), .04 * np.sin(ph0), .03 * np.sin(ph0 + .6))
    o['perut'] = (.03 * np.sin(2 * ph0 + .5), -.08 * np.sin(ph0), 0)
    for sn, s in SISI.items():
        o['taring_' + sn] = (0, 0, s * (.03 + .015 * gel(t, D, 2, s)))
    return gabung(o)

def menyapa_(t, D=5.0):
    e = amplop(t, D, 1.0, 1.0); ee = ss((t - 1.0) / .4) * ss((D - 1.0 - t) / .4)
    add = {'badan': (-.12 * e, 0, 0), 'perut': (.1 * e, 0, 0)}
    for sn, s in SISI.items():
        nm = '1_' + sn
        gel_ = np.sin(2 * np.pi * 3 * (t - 1.0) / (D - 2.0) + (0 if s > 0 else np.pi)) * ee
        add['paha_' + nm] = (-.15 * e, -s * .3 * e, s * (.85 * e + .12 * gel_))
        add['betis_' + nm] = (0, 0, s * (.3 * e + .35 * gel_))
        add['telapak_' + nm] = (0, 0, s * .25 * gel_)
        add['taring_' + sn] = (0, 0, s * (.25 * ee + .1 * np.sin(2 * np.pi * 4 * t / D) * ee))
    return gabung(diam_o(t * 4.0 / D, 4.0), add)

def klip(m=None):
    return [('Diam', 4.0, diam_, True), ('Jalan', 1.2, jalan_, True), ('Menyapa', 5.0, menyapa_, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'laba_laba.glb'), m, klip(m), res=.0028, segitiga=8000,
                    ground=(KAKI, RF), info={'nama': 'Laba-laba', 'versi': '2.0', 'kategori': 'hewan'}))
