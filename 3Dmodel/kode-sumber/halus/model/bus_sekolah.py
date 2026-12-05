"""Bus Sekolah v2.0 (halus): bus sekolah kuning bergaya kartun (tanpa merek). Bodi, kap mesin, atap, bumper, dan
spion satu permukaan mulus dengan lekuk roda; jendela, lampu, garis hitam, dan bagian dalam pintu berupa cat.
Bagian bergerak kaku dengan engsel/poros: empat roda (ban + pelek + mur), pintu penumpang (kiri depan, membuka keluar),
rambu STOP segi delapan (terlipat di sisi bodi lalu membuka keluar), dan dua wiper kaca depan.
Tulang: akar, badan (suspensi), roda_depan_kanan/kiri, roda_belakang_kanan/kiri, pintu, rambu, wiper_a, wiper_b.
Klip: Diam (mesin menyala pelan), Melaju (roda berputar, bodi berguncang), Berhenti (mengerem, pintu dan rambu membuka lalu menutup),
Hujan (wiper menyapu kaca).
python3 bus_sekolah.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
import fast_simplification as _fs
_simp_asli = _fs.simplify
def _simp(V, F, r, **k):
    """Penyederhanaan lebih halus (agg rendah): segitiga di dekat tepi bodi tidak jadi lancip panjang."""
    return _simp_asli(V, F, r, agg=AGG, **k)
AGG = 2
_fs.simplify = _simp

BAHAN = {'kuning': mat('#f3b312', .42), 'hitam': mat('#232428', .6), 'kaca': mat('#34495c', .12, .15), 'lampu': mat('#fff1b0', .25),
         'merah': mat('#d32f2a', .4), 'amber': mat('#f59a1c', .4), 'putih': mat('#f5f4ee', .5), 'ban': mat('#2a2b30', .85),
         'logam': mat('#c4c9d0', .3, .7), 'gelap': mat('#17181b', .8), 'kaca2': mat('#9fb7c9', .1, .1)}

RODA_Y, RODA_R, RODA_X, LEBAR_RODA = .24, .24, .43, .17
Z_DEPAN, Z_BELAKANG = .85, -.7
RODA = {'roda_depan_kanan': (-RODA_X, Z_DEPAN), 'roda_depan_kiri': (RODA_X, Z_DEPAN),
        'roda_belakang_kanan': (-RODA_X, Z_BELAKANG), 'roda_belakang_kiri': (RODA_X, Z_BELAKANG)}
HING_PINTU = np.array([.51, .72, .435])
HING_RAMBU = np.array([.512, .5, .03])
WIPER = {'wiper_a': np.array([-.28, .885, .458]), 'wiper_b': np.array([.0, .885, .458])}
KUNING_Y = (.34, .84)


class ModelBus(Model):
    """Pra-pemecahan HANYA sisi panjang segitiga di dekat batas cat (jendela, garis), tanpa memecah segitiga lancip
    menjadi ribuan kepingan kecil; setelah itu perhalusan batas biasa."""
    pra = .09
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _pecah_tepi(s, V, F, N, E):
        M = (V[E[:, 0]] + V[E[:, 1]]) / 2
        for _ in range(3): M = M - s.normal(M) * s.sdf(M)[:, None]
        base = len(V); V = np.vstack([V, M]); N = np.vstack([N, s.normal(M)])
        key = {(int(a), int(b)): base + i for i, (a, b) in enumerate(E)}
        def mid(a, b): return key.get((a, b) if a < b else (b, a), -1)
        out = []
        for a, b, c_ in F.tolist():
            ms = [mid(a, b), mid(b, c_), mid(c_, a)]; n_ = sum(x >= 0 for x in ms)
            if n_ == 0: out.append((a, b, c_)); continue
            if n_ == 3:
                ab, bc, ca = ms; out += [(a, ab, ca), (ab, b, bc), (ca, bc, c_), (ab, bc, ca)]; continue
            vs = [a, b, c_]
            for r in range(3):
                if n_ == 1 and ms[0] >= 0: break
                if n_ == 2 and ms[2] < 0: break
                vs = vs[1:] + vs[:1]; ms = ms[1:] + ms[:1]
            a, b, c_ = vs; ab, bc, ca = ms
            if n_ == 1: out += [(a, ab, c_), (ab, b, c_)]
            else: out += [(ab, b, bc), (a, ab, bc), (a, bc, c_)]
        return V, np.array(out, np.int64), N
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl == 1:
            for _ in range(10):
                C = V[F].mean(1); near = np.zeros(len(F), bool)
                Le = np.stack([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 1)
                Lm = Le.max(1)
                for c in s.cat_list:
                    dc = c['b'].d(C); near |= np.abs(dc) < .02 + Lm * .6
                    dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
                    near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
                near &= Lm > s.pra
                if not near.any(): break
                Fn = F[near]; e = np.sort(np.vstack([Fn[:, [0, 1]], Fn[:, [1, 2]], Fn[:, [2, 0]]]), 1)
                Ln = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1)
                E = np.unique(e[Ln > s.pra], axis=0)
                if len(E) == 0: break
                V, F, N = s._pecah_tepi(V, F, N, E)
            return V, F, N
        return super()._perhalus_batas(V, F, N, res)


def buat_roda(cx, cz):
    b = Bagian(BAHAN, res=.0058, segitiga=1700); b.perhalus = 0
    c = np.array([cx, RODA_Y, cz]); h = LEBAR_RODA / 2; sx = np.sign(cx)
    ax = lambda w: (c + (-w, 0, 0), c + (w, 0, 0))
    b.tambah(silinder(*ax(h), RODA_R, .05), None, 'ban', k=.004)
    b.tambah(silinder(*ax(h + .004), .15, .012), None, 'logam', k=.004)
    b.tambah(silinder(*ax(h + .014), .075, .02), None, 'logam', k=.004)
    # lubang pelek besar (cat; ikut berputar sehingga putaran roda terlihat)
    for i in range(5):
        aa = 2 * np.pi * i / 5
        q = c + np.array([0, .108 * np.cos(aa), .108 * np.sin(aa)])
        b.cat(silinder(q + (-.3, 0, 0), q + (.3, 0, 0), .03, .0005), 'gelap')
    return b


def panel(c, sumbu, hu, hv, r, t):
    """Panel tipis bersudut bulat. sumbu 'x' (sisi bodi), 'z' (depan/belakang); tebal t, setengah lebar hu (horizontal), hv (tegak)."""
    c = np.asarray(c, float)
    def f(P):
        u = np.abs(P[:, 2 if sumbu == 'x' else 0] - c[2 if sumbu == 'x' else 0]); v = np.abs(P[:, 1] - c[1])
        q = np.stack([np.maximum(u - (hu - r), 0), np.maximum(v - (hv - r), 0)], 1)
        d2 = np.linalg.norm(q, axis=1) - r
        w = np.abs(P[:, 0 if sumbu == 'x' else 2] - c[0 if sumbu == 'x' else 2]) - t / 2
        return np.maximum(d2, w)
    e = np.array([t, hv, hu]) if sumbu == 'x' else np.array([hu, hv, t])
    return daerah(f, c - e - .02, c + e + .02)


def octagon(c, a, tebal, sumbu_x=True):
    """segi delapan beraturan di bidang YZ (apotema a, tebal pada sumbu X)."""
    def f(P):
        u = np.abs(P[:, 2] - c[2]); v = np.abs(P[:, 1] - c[1])
        d = np.maximum.reduce([u - a, v - a, (u + v) / np.sqrt(2) - a])
        return np.maximum(d, np.abs(P[:, 0] - c[0]) - tebal / 2)
    return daerah(f, c - (.2, .2, .2), c + (.2, .2, .2))


def buat():
    m = ModelBus('Bus Sekolah', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .6, 0))
    for n, (x, z) in RODA.items(): m.tulang(n, 'akar', (x, RODA_Y, z))
    m.tulang('pintu', 'badan', tuple(HING_PINTU)); m.tulang('rambu', 'badan', tuple(HING_RAMBU))
    for n, p in WIPER.items(): m.tulang(n, 'badan', tuple(p))

    # ---- bodi: kabin, atap melengkung, kap mesin, bumper, rangka bawah, spion
    m.tambah(kotak((0, .75, -.35), (1.0, .98, 1.6), .12), 'badan', 'kuning', k=.03, lentur=.1)
    m.tambah(elips((0, 1.2, -.35), (.44, .08, .78)), 'badan', 'kuning', k=.1, lentur=.1)
    m.tambah(kotak((0, .57, .84), (.92, .46, .8), .1), 'badan', 'kuning', k=.04, lentur=.1)
    m.tambah(kotak((0, .36, 1.27), (.96, .1, .1), .045), 'badan', 'hitam', k=.01, lentur=.05, prioritas=.004)
    m.tambah(kotak((0, .36, -1.2), (1.0, .1, .1), .045), 'badan', 'hitam', k=.01, lentur=.05, prioritas=.004)
    m.tambah(kotak((0, .31, -.05), (.6, .1, 2.2), .04), 'badan', 'hitam', k=.02, lentur=.05)
    for s in (-1, 1):
        m.tambah(kapsul((s * .49, .93, .5), (s * .64, .95, .55), .011), 'badan', 'hitam', k=.012, lentur=.03)
        m.tambah(elips((s * .665, .95, .56), (.02, .07, .05)), 'badan', 'hitam', k=.012, lentur=.03)
    # lekuk roda
    for n, (x, z) in RODA.items():
        s = np.sign(x)
        m.kurang(silinder((s * .3, RODA_Y, z), (s * .75, RODA_Y, z), .3, .02), k=.02)
    m.kurang(kotak((0, -.4, 0), (4, .8, 4), .001), k=.004)

    # ---- cat badan
    ys = .62
    m.cat(kotak((0, .565, 1.23), (.36, .24, .1), .05), 'gelap')                                 # gril
    for s in (-1, 1):
        m.cat(elips((s * .32, .62, 1.23), (.065, .065, .04)), 'lampu')                          # lampu depan
        m.cat(elips((s * .32, .465, 1.23), (.035, .028, .04)), 'amber')
        m.cat(elips((s * .38, 1.185, .455), (.036, .026, .04)), 'merah')                        # lampu peringatan atap
        m.cat(elips((s * .22, 1.185, .455), (.036, .026, .04)), 'amber')
        m.cat(elips((s * .38, 1.185, -1.155), (.036, .026, .04)), 'merah')
        m.cat(elips((s * .22, 1.185, -1.155), (.036, .026, .04)), 'amber')
        m.cat(elips((s * .38, .55, -1.155), (.05, .05, .04)), 'merah')                          # lampu belakang
        m.cat(elips((s * .38, .44, -1.155), (.03, .025, .04)), 'amber')
    m.cat(kotak((0, .36, 1.32), (.22, .06, .06), .01), 'putih')                                   # pelat nomor
    m.perhalus = 1
    m.sisi_maks = None

    # ---- panel kaca, lubang pintu, dan garis hitam melingkar (Bagian kaku di bodi: bidang datar tetap rapi dan ringan)
    g = Bagian(BAHAN, res=.0036, segitiga=7000); g.perhalus = 0
    for s_ in (-1, 1):
        for zc in (-.93, -.62, -.31, .0):
            g.tambah(panel((s_ * .5, .98, zc), 'x', .13, .135, .045, .014), None, 'kaca', k=.002)
    g.tambah(panel((-.5, .98, .27), 'x', .13, .135, .045, .014), None, 'kaca', k=.002)
    g.tambah(panel((0, .99, .452), 'z', .43, .145, .06, .014), None, 'kaca', k=.002)
    g.tambah(panel((0, .99, -1.152), 'z', .36, .135, .05, .014), None, 'kaca', k=.002)
    g.tambah(panel((.5, .72, .27), 'x', .17, .44, .02, .012), None, 'gelap', k=.002)
    m.pasang(g, 'badan')

    # ---- bagian bergerak (kaku)
    for n, (x, z) in RODA.items(): m.pasang(buat_roda(x, z), n)
    # pintu penumpang: engsel di tepi depan, membuka keluar
    p = Bagian(BAHAN, res=.004, segitiga=1500); p.perhalus = 0
    p.tambah(kotak((.5, .72, .275), (.03, .86, .3), .012), None, 'kuning', k=.004)
    m.pasang(p, 'pintu')
    pg = Bagian(BAHAN, res=.0036, segitiga=900); pg.perhalus = 0
    pg.tambah(panel((.515, .99, .275), 'x', .1, .135, .04, .012), None, 'kaca', k=.002)
    m.pasang(pg, 'pintu')
    # rambu STOP: lengan pendek + segi delapan, terlipat rapat di sisi bodi
    r = Bagian(BAHAN, res=.0035, segitiga=3400); r.perhalus = 0
    cp = np.array([HING_RAMBU[0] + .004, HING_RAMBU[1], HING_RAMBU[2] - .15])
    r.tambah(kapsul(HING_RAMBU + (0, 0, .004), HING_RAMBU + (0, 0, -.05), .009), None, 'hitam', k=.004)
    r.tambah(octagon(cp, .115, .014), None, 'putih', k=.003)
    r.cat(octagon(cp, .097, .05), 'merah')
    r.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - cp[1]) - .016, np.abs(P[:, 2] - cp[2]) - .066), cp - .2, cp + .2), 'putih')
    m.pasang(r, 'rambu')
    # wiper: lengan menuju +X saat parkir
    for n, pv in WIPER.items():
        w = Bagian(BAHAN, res=.0016, segitiga=500); w.perhalus = 0
        w.tambah(kapsul(pv, pv + (.24, 0, 0), .0065, .005), None, 'hitam', k=.002)
        w.tambah(kapsul(pv + (.05, 0, .0), pv + (.235, .0, .0) + (0, .018, 0), .0035, .0035), None, 'hitam', k=.002)
        w.tambah(elips(pv, (.014, .014, .009)), None, 'logam', k=.002)
        m.pasang(w, n)
    return m


# ---- animasi
KANAN_KIRI = list(RODA)

def getar(t, D, a=.0015):
    """Getaran mesin menyala: bodi bergoyang sangat halus (loop D)."""
    return {'badan': (a * 1.6 * gel(t, D, 13, .4), 0, a * 1.2 * gel(t, D, 10, 1.1), 0, a * gel(t, D, 14), 0)}

def diam_(t, D=2.0):
    return gabung(getar(t, D))

def melaju_(t, D=1.0):
    o = {'badan': (.012 * gel(t, D, 2, .6), 0, .008 * gel(t, D, 3, 1.2), 0, .01 * gel(t, D, 2), 0)}
    for n in KANAN_KIRI: o[n] = (4 * np.pi * t / D, 0, 0)
    return gabung(o, getar(t, D, .001))

D_B = 7.0
_g = np.linspace(0, D_B, 4001)
def _kec(t): return ss(t / .9) * (1 - ss((t - 1.9) / 1.1))
_kum = np.concatenate([[0], np.cumsum((_kec(_g[1:]) + _kec(_g[:-1])) / 2 * np.diff(_g))])
_OMEGA = 2 * np.pi * 3 / _kum[-1]         # tiga putaran penuh, sehingga roda kembali ke pose awal

def berhenti_(t, D=D_B):
    th = float(np.interp(t, _g, _kum)) * _OMEGA
    pitch = -.018 * ss((t - .1) / .5) * (1 - ss((t - .9) / .6)) + .03 * ss((t - 1.8) / .4) * (1 - ss((t - 2.2) / .7))
    pintu = -1.62 * kunci(t, [(0, 0), (2.4, 0), (2.9, .55), (3.4, 1.0), (3.6, 1.04), (3.9, 1.0), (5.2, 1.0), (5.7, .5), (6.2, 0), (D, 0)])
    rambu = -1.57 * kunci(t, [(0, 0), (3.0, 0), (3.4, .6), (3.8, 1.05), (4.05, 1.0), (4.9, 1.0), (5.3, .5), (5.7, 0), (D, 0)])
    o = {'badan': (pitch, 0, 0, 0, .004 * pitch / .03, 0), 'pintu': (0, pintu, 0), 'rambu': (0, rambu, 0)}
    for n in KANAN_KIRI: o[n] = (th, 0, 0)
    return gabung(o, getar(t, D, .0008 * (1 - ss((t - 2.0) / .5))))

def hujan_(t, D=3.0):
    sudut = 1.2 * (.5 - .5 * np.cos(2 * np.pi * 2 * t / D))
    o = {'wiper_a': (0, 0, sudut), 'wiper_b': (0, 0, sudut)}
    return gabung(o, getar(t, D))

def klip(m=None):
    return [('Diam', 2.0, diam_, True), ('Melaju', 1.0, melaju_, True), ('Berhenti', D_B, berhenti_, False), ('Hujan', 3.0, hujan_, True)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'bus_sekolah.glb'), m, klip(m), res=.01, segitiga=20000,
                    info={'nama': 'Bus Sekolah', 'versi': '2.0', 'kategori': 'benda'}))
