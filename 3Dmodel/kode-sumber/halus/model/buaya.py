"""Buaya v2.0 (halus): buaya hijau ramah anak (tanpa gigi runcing berlebihan): badan, kepala berhidung panjang, ekor pipih
panjang, punggung berpunggung bergerigi halus, empat kaki merentang, rahang bawah terpisah (mulut bisa membuka lebar).
Badan, kepala, kaki, ekor satu permukaan mulus; belang ekor, perut krem, mata kuning berpupil tegak, lubang hidung, bagian dalam mulut dicat;
gigi putih tumpul sebagai aksesori kaku pada rahang atas dan bawah.
Tulang: akar, pinggul, badan, kepala, rahang, ekor1-4, kaki_/betis_/telapak_ x (depan|belakang) x (kanan|kiri).
Klip: Diam (bernapas, ekor bergoyang), Jalan (merayap, badan meliuk), Menerkam (menerjang dan mengatup rahang), Menganga (menguap lebar).
python3 buaya.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
import numpy as np
from halus import *

SISI = {'kanan': -1, 'kiri': 1}
BAHAN = {'hijau': mat('#5b8a3b', .65), 'gelap': mat('#35542a', .7), 'perut': mat('#e6dba0', .7), 'mulut': mat('#d9707a', .6),
         'dalam': mat('#a8454f', .7), 'gigi': mat('#faf6e8', .45), 'mata': mat('#f2c230', .3), 'pupil': mat('#0a0a0a', .25),
         'hidung': mat('#243320', .6), 'kuku': mat('#e2d9b2', .55), 'kilau': mat('#ffffff', .3)}


class ModelDetail(Model):
    """Pemecahan segitiga LOKAL hanya di sekitar cat detail kecil (mata, hidung, bibir): tepi bulat mulus tanpa membengkakkan file."""
    def cat_detail(s, bentuk, bahan, sisi=None):
        s.cat(bentuk, bahan); s.cat_list[-1]['detail'] = sisi or True
    def mesh(s, res=0.008, segitiga=20000, chunk=400000):
        smax = s.sisi_maks; s.sisi_maks = None
        semua = s.cat_list
        s.cat_list = []; per = s.perhalus; s.perhalus = 0
        V, F, N, _ = Model.mesh(s, res, segitiga, chunk)
        s.cat_list = semua; s.perhalus = per; s.sisi_maks = smax
        det = [c for c in semua if c.get('detail')]
        for _ in range(6):
            C = V[F].mean(1)
            Lm = np.max([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 0)
            mk = np.zeros(len(F), bool)
            for c in det:
                sm = smax if c['detail'] is True else c['detail']
                dc = c['b'].d(C); dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
                mk |= ((np.abs(dc) < Lm * .6) | ((dv < 0) != (dc < 0)[:, None]).any(1)) & (Lm > sm)
            if not mk.any(): break
            V, F, N = s._pecah(V, F, N, mk)
        for _ in range(s.perhalus): V, F, N = s._perhalus_batas(V, F, N, res)
        V, F, N = s._potong_warna(V, F, N)
        nl = np.linalg.norm(N, axis=1); jelek = nl < .5
        if jelek.any():                                   # normal nol (celah sempit): ganti dengan normal permukaan sekitar
            fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fl = np.linalg.norm(fn, axis=1); fn = fn / np.maximum(fl, 1e-12)[:, None]
            acc = np.zeros_like(N)
            for i in range(3): np.add.at(acc, F[:, i], fn)
            al = np.linalg.norm(acc, axis=1); acc = acc / np.maximum(al, 1e-12)[:, None]
            N = N.copy(); N[jelek] = acc[jelek]
            masih = np.linalg.norm(N, axis=1) < .5; N[masih] = (0, 1, 0)
        N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        return V, F, N, s.label(V[F].mean(1))


YM = .165                                                   # tinggi celah mulut
EK = [(0, .18, -.5), (0, .15, -.85), (0, .12, -1.2), (0, .09, -1.55), (0, .06, -1.95)]
KAKI_T = {}
for _sn, _s in SISI.items():
    KAKI_T['depan_' + _sn] = [(_s * .17, .16, .3), (_s * .37, .115, .34), (_s * .405, .03, .4)]
    KAKI_T['belakang_' + _sn] = [(_s * .17, .16, -.3), (_s * .38, .115, -.36), (_s * .41, .03, -.3)]


def buat():
    m = ModelDetail('Buaya', BAHAN)
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', (0, .19, -.25))
    m.tulang('badan', 'pinggul', (0, .19, .1))
    m.tulang('kepala', 'badan', (0, .22, .5))
    m.tulang('rahang', 'kepala', (0, .15, .5))
    m.tulang('ekor1', 'pinggul', EK[0]); m.tulang('ekor2', 'ekor1', EK[1]); m.tulang('ekor3', 'ekor2', EK[2]); m.tulang('ekor4', 'ekor3', EK[3])
    for sn in SISI:
        for nm, ind in (('depan', 'badan'), ('belakang', 'pinggul')):
            t = KAKI_T['%s_%s' % (nm, sn)]
            m.tulang('kaki_%s_%s' % (nm, sn), ind, t[0]); m.tulang('betis_%s_%s' % (nm, sn), 'kaki_%s_%s' % (nm, sn), t[1])
            m.tulang('telapak_%s_%s' % (nm, sn), 'betis_%s_%s' % (nm, sn), t[2])
    # badan depan dan belakang, leher dan tengkorak
    m.tambah(elips((0, .19, .16), (.205, .145, .36)), 'badan', 'hijau', k=.09, lentur=.14)
    m.tambah(elips((0, .19, -.22), (.215, .15, .36)), 'pinggul', 'hijau', k=.1, lentur=.14)
    m.tambah(elips((0, .245, .5), (.17, .1, .2)), 'kepala', 'hijau', k=.07, lentur=.1)
    # moncong atas (kotak membulat, dasar rata di atas celah mulut) dan rahang bawah
    m.tambah(kotak((0, .235, .78), (.3, .12, .46), .05), 'kepala', 'hijau', k=.05, lentur=.06)
    m.tambah(kotak((0, .232, .96), (.19, .115, .26), .045), 'kepala', 'hijau', k=.05, lentur=.05)
    m.tambah(kotak((0, .11, .75), (.245, .09, .5), .04), 'rahang', 'perut', k=.04, lentur=.05)
    m.tambah(kotak((0, .11, .93), (.155, .09, .28), .04), 'rahang', 'perut', k=.04, lentur=.04)
    # mata menonjol (halus) dan hidung bertonjolan
    for s in (-1, 1):
        m.tambah(elips((s * .092, .335, .54), (.048, .04, .055)), 'kepala', 'hijau', k=.03, lentur=.04)
        m.tambah(elips((s * .03, .292, 1.035), (.024, .016, .03)), 'kepala', 'hijau', k=.02, lentur=.02)
    # ekor pipih dan meruncing
    ek = [((0, .165, -.65), (.12, .14, .25), 'ekor1'), ((0, .135, -1.0), (.085, .11, .25), 'ekor2'),
          ((0, .105, -1.35), (.058, .085, .25), 'ekor3'), ((0, .075, -1.7), (.03, .055, .27), 'ekor4')]
    for c, r, b in ek: m.tambah(elips(c, r), b, 'hijau', k=.09, lentur=.1)
    # kaki merentang ke samping
    for sn, s in SISI.items():
        for nm in ('depan', 'belakang'):
            t = [np.array(q) for q in KAKI_T['%s_%s' % (nm, sn)]]
            m.tambah(kapsul(t[0], t[1], .08, .052), 'kaki_%s_%s' % (nm, sn), 'hijau', k=.05, lentur=.08)
            m.tambah(kapsul(t[1], t[2] + (0, .02, 0), .052, .04), 'betis_%s_%s' % (nm, sn), 'hijau', k=.03, lentur=.06)
            f = t[2] + np.array([0, .0, .05])
            m.tambah(elips(f + (0, .005, 0), (.052, .02, .085)), 'telapak_%s_%s' % (nm, sn), 'hijau', k=.025, lentur=.04)
            for j in (-1, 0, 1):
                a = f + np.array([s * .015 * j, .0, .07]); b = a + np.array([s * .035 * j, 0, .045])
                m.tambah(kapsul(a, b, .018, .012), 'telapak_%s_%s' % (nm, sn), 'hijau', k=.015, lentur=.03)
    m.kurang(kotak((0, -.2, 0), (6, .4, 8), .001), k=.01)
    # celah mulut: memisahkan rahang atas dan bawah (tembus lebar)
    m.kurang(kotak((0, YM, .86), (.7, .009, .52), .004), k=.003)
    # punggung bergerigi halus: gundukan elips dilebur
    def puncak(z):
        lo, hi = 0.0, .6
        for _ in range(26):
            mid = (lo + hi) / 2
            if m.sdf(np.array([[0, mid, z]]))[0] < 0: lo = mid
            else: hi = mid
        return lo
    for z, b in ((.38, 'badan'), (.18, 'badan'), (-.02, 'badan'), (-.22, 'pinggul'), (-.42, 'pinggul'), (-.62, 'ekor1'), (-.84, 'ekor1'),
                 (-1.06, 'ekor2'), (-1.28, 'ekor2'), (-1.5, 'ekor3')):
        yt = puncak(z)
        sc = 1.0 if z > -.7 else .8 if z > -1.2 else .55
        m.tambah(elips((0, yt - .004, z), (.028 * sc, .034 * sc, .06 * sc)), b, 'hijau', k=.03, lentur=.06)
    # ---- cat
    zs = [1.1, .5, 0., -.4, -.8, -1.15, -1.5, -1.95]; yc = [.235, .22, .19, .19, .16, .125, .09, .06]; rc = [.07, .14, .17, .17, .13, .09, .055, .02]
    def tengah(P):
        z = P[:, 2]; return np.interp(-z, [-q for q in zs], yc), np.interp(-z, [-q for q in zs], rc)
    def perut(P):
        y0, r = tengah(P)
        return np.maximum.reduce([P[:, 1] - (y0 - .5 * r), P[:, 2] - .6, -2.05 - P[:, 2], np.maximum(np.abs(P[:, 0]) - .6, 0) * 0])
    m.cat(daerah(perut, (-.6, -.01, -2.1), (.6, .45, .62)), 'perut')
    kaki_k = []
    for sn in SISI:
        for nm in ('depan', 'belakang'):
            t = [np.array(q) for q in KAKI_T['%s_%s' % (nm, sn)]]
            kaki_k += [kapsul(t[0], t[1], .09), kapsul(t[1], t[2] + (0, .05, .0), .06)]
    m.cat(daerah(lambda P: np.min([b.d(P) for b in kaki_k], 0) - .0, (-.6, -.05, -.6), (.6, .3, .7)), 'hijau')            # kaki tetap hijau (menimpa perut)
    def belang(P):
        y0, r = tengah(P)
        ph = ((P[:, 2] + .25 * np.abs(P[:, 0])) / .2) % 1.0
        v = np.abs(ph - .5) * .2 - .022 * 2.0 + .0
        v = np.abs(ph - .5) * .2 - (.1 - .045)
        v = -v                                                               # pita lebar 0.09
        return np.maximum.reduce([v, (y0 + .25 * r) - P[:, 1], P[:, 2] - .3, -1.9 - P[:, 2]])
    m.cat(daerah(belang, (-.5, 0, -2.0), (.5, .5, .4)), 'gelap')
    # bagian dalam mulut (dinding celah) merah muda, bibir tipis
    m.cat_detail(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 1] - YM) - .027, .6 - P[:, 2], P[:, 2] - 1.14]), (-.4, YM - .05, .5), (.4, YM + .05, 1.2)), 'dalam', sisi=.011)
    # lubang hidung, mata kuning berpupil tegak
    for s in (-1, 1):
        m.cat_detail(elips((s * .03, .3, 1.06), (.013, .007, .02)), 'hidung', sisi=.01)
        e = np.array([s * .1, .352, .56])
        m.cat_detail(elips(e, (.03, .032, .032)), 'mata', sisi=.012)
        m.cat_detail(elips(e + (s * .016, .003, .008), (.008, .029, .012)), 'pupil', sisi=.01)
    # gigi tumpul putih (aksesori kaku): atas menggantung dari rahang atas, bawah menjulang dari rahang bawah
    def lebar_atas(z): return .15 if z < .8 else .095 + (.15 - .095) * np.clip((.95 - z) / .15, 0, 1) * 0 + 0
    ga = Bagian(BAHAN, res=.0018, segitiga=2200); ga.perhalus = 0
    gb = Bagian(BAHAN, res=.0018, segitiga=2200); gb.perhalus = 0
    for i in range(8):
        z = .66 + .05 * i; w = .13 if z < .8 else .085
        for s in (-1, 1):
            ga.tambah(kapsul((s * w, YM + .017, z), (s * w, YM - .003, z), .011, .0035), None, 'gigi', k=.003)
            z2 = z + .025; w2 = .085 if z2 < .8 else .052
            gb.tambah(kapsul((s * w2, YM - .017, z2), (s * w2, YM + .001, z2), .01, .003), None, 'gigi', k=.003)
    m.pasang(ga, 'kepala'); m.pasang(gb, 'rahang')
    m.perhalus = 0; m.sisi_maks = .06
    return m


KAKI = ['telapak_%s_%s' % (n, s) for n in ('depan', 'belakang') for s in ('kanan', 'kiri')]

def ekor_g(t, D, a=1.0, k=1, ph=0.0):
    return {'ekor1': (0, .1 * a * gel(t, D, k, ph), 0), 'ekor2': (0, .14 * a * gel(t, D, k, ph - .7), 0),
            'ekor3': (0, .18 * a * gel(t, D, k, ph - 1.4), 0), 'ekor4': (0, .22 * a * gel(t, D, k, ph - 2.1), 0)}

def diam(t, D=4.0):
    o = {'badan': (.012 * gel(t, D), .02 * gel(t, D, 1, 1), 0), 'pinggul': (.006 * gel(t, D, 1, .5), 0, 0),
         'kepala': (-.015 * gel(t, D, 1, .5), .05 * gel(t, D, 1, 2), 0), 'rahang': (.004 + .004 * gel(t, D, 2), 0, 0)}
    o.update(ekor_g(t, D, 1.0))
    return o

def melangkah(t, D=1.8, A=.45, L=.28, liuk=.1):
    o = {}
    fase = {('depan', 'kanan'): 0, ('belakang', 'kiri'): 0, ('depan', 'kiri'): .5, ('belakang', 'kanan'): .5}
    for (nm, sn), ph0 in fase.items():
        s = SISI[sn]; ph = 2 * np.pi * (t / D + ph0)
        naik = lembut_pos(np.cos(ph + .25), .25) / 1.1
        o['kaki_%s_%s' % (nm, sn)] = (0, -s * A * np.sin(ph), s * L * naik)
        o['betis_%s_%s' % (nm, sn)] = (0, 0, -s * .5 * L * naik)
        o['telapak_%s_%s' % (nm, sn)] = (0, s * .5 * A * np.sin(ph), 0)
    ph = 2 * np.pi * t / D
    o.update({'pinggul': (0, -liuk * .8 * np.sin(ph), 0), 'badan': (0, liuk * 1.5 * np.sin(ph), 0), 'kepala': (0, -liuk * 1.2 * np.sin(ph), 0),
              'rahang': (.006, 0, 0),
              'ekor1': (0, -liuk * 1.2 * np.sin(ph - .6), 0), 'ekor2': (0, liuk * 1.4 * np.sin(ph - 1.4), 0),
              'ekor3': (0, liuk * 1.6 * np.sin(ph - 2.2), 0), 'ekor4': (0, liuk * 1.8 * np.sin(ph - 3.0), 0)})
    return o

def jalan(t, D=1.8): return gabung(melangkah(t, D))

def menerkam(t, D=3.6):
    """Mengendap (merunduk), menerjang ke depan dengan rahang terbuka lebar, mengatup keras, lalu kembali ke pose Diam."""
    siap = kunci(t, [(0, 0), (.9, 1), (1.3, 1), (1.7, 0), (D, 0)])
    serang = kunci(t, [(0, 0), (1.2, 0), (1.55, 1), (1.85, 1), (2.15, 0), (D, 0)])
    buka = kunci(t, [(0, 0), (1.0, 0), (1.45, .9), (1.85, 1.0), (2.0, .05), (2.1, .03), (2.5, 0), (D, 0)])
    add = {'akar': (0, 0, 0, 0, 0, -.06 * siap + .22 * serang),
           'badan': (.08 * siap - .1 * serang, 0, 0), 'kepala': (.1 * siap - .22 * serang, 0, 0),
           'rahang': (.85 * buka, 0, 0), 'pinggul': (-.04 * siap, 0, 0),
           'ekor1': (.05 * serang, 0, 0), 'ekor2': (.04 * serang, 0, 0)}
    for sn, s in SISI.items():
        add['kaki_depan_' + sn] = (0, -s * (-.25 * siap + .45 * serang), 0)
        add['kaki_belakang_' + sn] = (0, -s * (.2 * siap - .3 * serang), 0)
    return gabung(diam(0), add)

def menganga(t, D=5.0):
    """Menguap lebar: kepala menengadah, rahang membuka perlahan lalu menutup, ekor bergoyang."""
    e = amplop(t, D, 1.2, 1.2)
    buka = kunci(t, [(0, 0), (1.2, 0), (2.2, 1), (3.0, 1), (3.9, 0), (D, 0)])
    add = {'kepala': (-.28 * buka, 0, 0), 'rahang': (.9 * buka, 0, 0), 'badan': (-.04 * e, 0, 0)}
    for k_, v in ekor_g(t, D, .6, 2).items(): add[k_] = tuple(x * e for x in v)
    return gabung(diam(0), add)

def klip():
    return [('Diam', 4.0, lambda t: gabung(diam(t)), True), ('Jalan', 1.8, jalan, True), ('Menerkam', 3.6, menerkam, False), ('Menganga', 5.0, menganga, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'buaya.glb'), m, klip(), res=.0065, segitiga=11000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Buaya', 'versi': '2.0', 'kategori': 'hewan'}))
