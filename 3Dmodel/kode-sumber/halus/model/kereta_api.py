"""Kereta Api v2.0 (halus): lokomotif uap hijau dengan tender batu bara. Badan, boiler, kabin berongga berjendela, cerobong,
kubah kuningan, lampu depan, penghalau rintangan, tender dan batu bara = satu permukaan mulus; pita kuningan, pintu ruang asap,
garis tender dicat. Sepuluh roda berjari-jari lubang (lima poros), dua batang penghubung kuningan, tiga gumpal asap cerobong
dan tiga gumpal uap peluit = Bagian bertulang sendiri.
Tulang: akar, as_1, as_2, as_3, as_t1, as_t2, batang_kanan, batang_kiri, asap1-3, uap1-3.
Klip: Diam (asap tipis, bodi bergoyang pelan), Berjalan (roda dan batang berputar serempak, asap mengepul), Peluit (uap menyembur dari peluit).
python3 kereta_api.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *
import fast_simplification as _fs
_simp_asli = _fs.simplify
def _simp(V, F, r, **k):
    """Penyederhanaan lebih halus (agg rendah): segitiga di dekat tepi bodi tidak jadi lancip panjang."""
    return _simp_asli(V, F, r, agg=4, **k)
_fs.simplify = _simp

BAHAN = {'hijau': mat('#1f7a4d', .5), 'hijau2': mat('#16603c', .55), 'krem': mat('#efe3c0', .6), 'hitam': mat('#2a2d33', .55),
         'merah': mat('#c8372d', .5), 'kuningan': mat('#d9a83a', .32, .55), 'logam': mat('#b8c0c8', .35, .5),
         'lampu': mat('#fff1a0', .25, 0, '#ffe680'), 'batubara': mat('#1c1c20', .85), 'asap': mat('#f2f2f2', .9),
         'dalam': mat('#c9b88c', .7), 'kaca': mat('#8fd0e6', .25)}

RW = .38                       # jari-jari roda
RC = .15                       # jari-jari engkol
XR = .5                        # sumbu x roda
AS = {'as_1': -.4, 'as_2': .5, 'as_3': 1.4, 'as_t1': -1.8, 'as_t2': -2.55}
CER = np.array((0, 1.78, 1.3))
PLT = np.array((0, 1.6, .22))
D_B = 2.4                      # durasi Berjalan
PUTAR = 2                      # putaran roda per D_B


def roda(sx, z, pin):
    """Roda berlubang enam (jari-jari), pelek logam, hub dan pasak engkol kuningan. sx = +1 kiri, -1 kanan."""
    x = sx * XR; Cy = RW
    b = Bagian(BAHAN, res=.0048, segitiga=800); b.perhalus = 0
    b.tambah(silinder((x - .035, Cy, z), (x + .035, Cy, z), RW - .03, .014), None, 'merah', k=.004)
    b.tambah(torus((x, Cy, z), RW - .03, .033, np.stack([(0, 1, 0), (1, 0, 0), (0, 0, 1)], 1)), None, 'logam', k=.005, prioritas=.01)
    b.tambah(silinder((x + sx * .03, Cy, z), (x + sx * .085, Cy, z), .075, .015), None, 'kuningan', k=.008)
    for j in range(6):
        a = 2 * np.pi * j / 6 + .52
        hy, hz = Cy + .235 * np.cos(a), z + .235 * np.sin(a)
        b.kurang(silinder((x - .09, hy, hz), (x + .09, hy, hz), .068, .0), k=.014)
    b.tambah(silinder((x + sx * .03, Cy + pin[0], z + pin[1]), (x + sx * .1, Cy + pin[0], z + pin[1]), .042, .01), None, 'kuningan', k=.006)
    return b


def batang(sx, pin):
    """Batang penghubung roda 1-3 di sisi luar, mengikuti pasak engkol."""
    x = sx * (XR + .115)
    zs = [AS['as_1'], AS['as_2'], AS['as_3']]
    P = [np.array((x, RW + pin[0], z + pin[1])) for z in zs]
    b = Bagian(BAHAN, res=.005, segitiga=450); b.perhalus = 0
    b.tambah(kotak((P[0] + P[2]) / 2, (.026, .06, abs(P[2][2] - P[0][2])), .01), None, 'logam', k=.004)
    for p in P:
        b.tambah(silinder(p + (sx * -.013, 0, 0), p + (sx * .02, 0, 0), .05, .008), None, 'kuningan', k=.004)
    return b


def buat():
    m = Model('Kereta Api', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    for n, z in AS.items(): m.tulang(n, 'akar', (0, RW, z))
    m.tulang('batang_kanan', 'akar', (-XR - .115, RW, .5)); m.tulang('batang_kiri', 'akar', (XR + .115, RW, .5))
    for i in (1, 2, 3): m.tulang('asap%d' % i, 'akar', tuple(CER))
    for i in (1, 2, 3): m.tulang('uap%d' % i, 'akar', tuple(PLT))
    # ---- rangka, boiler, kabin, cerobong, kubah
    m.tambah(kotak((0, .5, .45), (.84, .14, 3.0), .03), 'akar', 'hitam', k=.03, lentur=.03)
    m.tambah(silinder((0, 1.0, -.05), (0, 1.0, 1.75), .4, .07), 'akar', 'hijau', k=.05, lentur=.03)
    m.tambah(kotak((0, 1.2, -.5), (.98, 1.32, 1.04), .085), 'akar', 'hijau2', k=.03, lentur=.03, prioritas=.01)
    m.tambah(elips((0, 1.84, -.5), (.58, .09, .68)), 'akar', 'krem', k=.025, lentur=.03, prioritas=.02)
    m.tambah(kerucut_elips(1.72, 1.3, (.15, .15), (.085, .085), .02, (0, 1.3)), 'akar', 'hitam', k=.03, lentur=.03, prioritas=.01)
    m.tambah(elips((0, 1.42, .75), (.17, .13, .17)), 'akar', 'kuningan', k=.04, lentur=.03, prioritas=.01)
    m.tambah(elips((0, 1.4, .42), (.11, .1, .11)), 'akar', 'hijau2', k=.04, lentur=.03, prioritas=.01)
    # ---- penghalau rintangan, balok penyangga, kopling
    for s_ in (-1, 1):                                                                       # penghalau rintangan: jeruji V merah
        for x0 in (.42, .22):
            m.tambah(kapsul((s_ * x0, .6, 1.97), (s_ * .02, .45, 2.32), .036, .03), 'akar', 'merah', k=.03, lentur=.03, prioritas=.01)
    m.tambah(kapsul((-.34, .54, 2.06), (.34, .54, 2.06), .032), 'akar', 'merah', k=.02, lentur=.03, prioritas=.01)
    m.tambah(kotak((0, .56, 1.98), (.98, .15, .08), .03), 'akar', 'merah', k=.02, lentur=.03, prioritas=.02)
    m.tambah(kotak((0, .56, -3.0), (.98, .15, .08), .03), 'akar', 'merah', k=.02, lentur=.03, prioritas=.02)
    m.tambah(kapsul((0, .5, -.98), (0, .5, -1.27), .045), 'akar', 'hitam', k=.02, lentur=.03)
    # ---- ruang asap dan pintu (satu permukaan dengan boiler)
    m.tambah(silinder((0, 1.0, 1.42), (0, 1.0, 1.78), .408, .03), 'akar', 'hitam', k=.012, lentur=.02, prioritas=.06)      # ruang asap
    m.tambah(silinder((0, 1.0, 1.735), (0, 1.0, 1.79), .3, .016), 'akar', 'logam', k=.006, lentur=.02, prioritas=.08)       # pintu ruang asap
    # ---- tender: rangka, bak, batu bara
    m.tambah(kotak((0, .5, -2.1), (.84, .14, 1.75), .03), 'akar', 'hitam', k=.03, lentur=.03)
    m.tambah(kotak((0, .98, -2.1), (.92, .82, 1.8), .1), 'akar', 'hijau', k=.03, lentur=.03, prioritas=.01)
    m.tambah(elips((0, 1.4, -2.1), (.4, .17, .78)), 'akar', 'batubara', k=.07, lentur=.03, prioritas=.02)
    # ---- rongga kabin: berongga, terbuka di belakang, jendela samping tembus
    m.kurang(kotak((0, 1.2, -.57), (.84, 1.2, .94), .02), k=.012)
    m.kurang(kotak((0, 1.38, -.5), (1.4, .46, .52), .035), k=.012)
    m.perhalus = 0
    # ---- cat
    m.cat(kotak((0, 1.2, -.57), (.9, 1.26, 1.0), .02), 'dalam')                                                   # dinding dalam kabin
    # ---- hiasan kecil sebagai Bagian halus: pita boiler, lampu depan, kenop pintu, peluit
    for z in (.55, 1.05):
        pt = Bagian(BAHAN, res=.004, segitiga=1000); pt.perhalus = 0
        pt.tambah(silinder((0, 1.0, z - .03), (0, 1.0, z + .03), .43, .02), None, 'kuningan', k=.004)
        pt.kurang(silinder((0, 1.0, z - .1), (0, 1.0, z + .1), .39, .0), k=.004)
        m.pasang(pt, 'akar')
    lp = Bagian(BAHAN, res=.0032, segitiga=1400); lp.perhalus = 0
    lp.tambah(silinder((0, 1.49, 1.42), (0, 1.49, 1.8), .13, .04), None, 'hitam', k=.01)
    lp.tambah(silinder((0, 1.49, 1.78), (0, 1.49, 1.83), .092, .014), None, 'lampu', k=.004, prioritas=.02)
    m.pasang(lp, 'akar')
    kn = Bagian(BAHAN, res=.0025, segitiga=500); kn.perhalus = 0
    kn.tambah(silinder((0, 1.0, 1.775), (0, 1.0, 1.818), .055, .016), None, 'kuningan', k=.004)
    m.pasang(kn, 'akar')
    pl = Bagian(BAHAN, res=.0028, segitiga=700); pl.perhalus = 0
    pl.tambah(kapsul((0, 1.37, .22), (0, 1.58, .22), .052, .036), None, 'kuningan', k=.008)
    pl.tambah(elips((0, 1.6, .22), (.043, .02, .043)), None, 'kuningan', k=.006)
    m.pasang(pl, 'akar')
    # ---- roda, batang, asap, uap
    pin_k = (0, RC)      # kanan: pasak di depan poros
    pin_l = (RC, 0)      # kiri: pasak di atas poros (beda fase 90 derajat)
    for n, z in AS.items():
        m.pasang(roda(-1, z, pin_k), n); m.pasang(roda(1, z, pin_l), n)
    m.pasang(batang(-1, pin_k), 'batang_kanan'); m.pasang(batang(1, pin_l), 'batang_kiri')
    for i in (1, 2, 3):
        a = Bagian(BAHAN, res=.007, segitiga=450); a.perhalus = 0
        a.tambah(elips(CER, (.12, .1, .12)), None, 'asap', k=.01); m.pasang(a, 'asap%d' % i)
        u = Bagian(BAHAN, res=.005, segitiga=350); u.perhalus = 0
        u.tambah(elips(PLT, (.07, .06, .07)), None, 'asap', k=.01); m.pasang(u, 'uap%d' % i)
    return m


def klip(m):
    def roda_o(th):
        o = {}
        for n in AS: o[n] = (th, 0, 0)
        o['batang_kanan'] = (0, 0, 0, 0, -RC * np.sin(th), RC * (np.cos(th) - 1))
        o['batang_kiri'] = (0, 0, 0, 0, RC * (np.cos(th) - 1), RC * np.sin(th))
        return o
    def asap_o(t, D, naik, hanyut):
        o = {}
        for i, f in enumerate((0, 1 / 3, 2 / 3)):
            u = (t / D + f) % 1.0
            o['asap%d' % (i + 1)] = (0, 0, 0, .06 * np.sin(2 * np.pi * (u + f) * 2) * u, naik * u, -hanyut * u)
        return o
    def finish(o, t, D, ukuran, uap=None):
        g = gabung(o)
        for i, f in enumerate((0, 1 / 3, 2 / 3)):
            u = (t / D + f) % 1.0
            s = max(float(ss(u / .22) * ss((1 - u) / .5) * (.55 + 1.5 * u)) * ukuran, .001)
            skala_tulang(g, {'asap%d' % (i + 1): s})
        for i in (1, 2, 3):
            skala_tulang(g, {'uap%d' % i: .001 if uap is None else max(uap[i - 1], .001)})
        return g
    def fn_diam(t):
        D = 4.0
        o = {'akar': (.004 * gel(t, D), 0, .003 * gel(t, D, 1, 1.0), 0, .004 * gel(t, D, 2, .3), 0)}
        o.update(roda_o(0.0)); o.update(asap_o(t, D, .5, .1))
        return finish(o, t, D, .6)
    def fn_jalan(t):
        D = D_B
        th = 2 * np.pi * PUTAR * t / D
        o = roda_o(th)
        o['akar'] = (.006 * gel(t, D, PUTAR * 2, .5), 0, .004 * gel(t, D, PUTAR, 0), 0, .005 * gel(t, D, PUTAR * 2, .2), 0)
        Dp = D / 2
        o.update(asap_o(t, Dp, 1.0, .9))
        return finish(o, t, Dp, 1.0)
    def fn_peluit(t):
        D = 4.0
        e = float(ss((t - .3) / .4) * ss((D - .9 - t) / .5))
        o = {'akar': (-.012 * e, 0, 0, 0, .012 * e, 0)}
        o.update(roda_o(0.0)); o.update(asap_o(t, D, .5, .1))
        uap = []
        for i, f in enumerate((0, 1 / 3, 2 / 3)):
            u = ((t - .3) / .6 + f) % 1.0
            uap.append(float(ss(u / .2) * ss((1 - u) / .55) * (.5 + 1.7 * u)) * e)
            o['uap%d' % (i + 1)] = (0, 0, 0, .05 * np.sin(2 * np.pi * (u + f) * 3) * u * e, .65 * u * e, .03 * u * e)
        return finish(o, t, D, .6, uap)
    return [('Diam', 4.0, fn_diam, True), ('Berjalan', D_B, fn_jalan, True), ('Peluit', 4.0, fn_peluit, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    res = float(sys.argv[2]) if len(sys.argv) > 2 else .014
    m = buat()
    print(tulis_glb(os.path.join(out, 'kereta_api.glb'), m, klip(m), res=res, segitiga=18000,
                    info={'nama': 'Kereta Api', 'versi': '2.0', 'kategori': 'benda'}))
