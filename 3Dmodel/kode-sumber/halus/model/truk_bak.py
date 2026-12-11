"""Truk Bak v2.0 (halus): truk bak pengangkut pasir bergaya kartun (tanpa merek). Kabin, sasis, bumper, spion, dan knalpot
satu permukaan mulus; kaca, lampu, garis pintu, dan rusuk bak berupa cat.
Bagian bergerak kaku dengan poros/engsel: enam roda (ban + pelek + mur), bak yang terangkat dengan engsel di belakang,
pintu bak yang terbuka dari atas, dan silinder hidrolik dua tahap (tabung + batang) yang memanjang mengikuti bak.
Tulang: akar, badan (suspensi), 6 roda, bak, pintu_bak, hidrolik_a (tabung), hidrolik_b (batang).
Klip: Diam (mesin menyala pelan), Melaju (roda berputar, bodi berguncang), Membongkar (bak terangkat, pintu terbuka, pasir tumpah, bak turun).
python3 truk_bak.py <folder_keluaran>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, '/home/claude/thb/3Dmodel/kode-sumber/halus')
import numpy as np
from halus import *
import fast_simplification as _fs
_simp_asli = _fs.simplify
def _simp(V, F, r, **k):
    """Penyederhanaan lebih halus (agg rendah): permukaan tipis tidak jadi berkerut."""
    return _simp_asli(V, F, r, agg=AGG[0], **k)
AGG = [2]
_fs.simplify = _simp

BAHAN = {'biru': mat('#2f74c0', .42), 'oranye': mat('#f08a24', .45), 'oranye2': mat('#d06f12', .5), 'hitam': mat('#2a2c32', .6),
         'kaca': mat('#bcdcee', .12, .1), 'lampu': mat('#fff3b8', .25), 'merah': mat('#d9302b', .4), 'amber': mat('#f5a31c', .4),
         'putih': mat('#f5f4ee', .5), 'ban': mat('#26272c', .85), 'logam': mat('#c4c9d0', .3, .7), 'gelap': mat('#16171a', .8),
         'abu': mat('#6e747c', .6), 'pasir': mat('#e3c27a', .9)}

RODA_Y, RODA_R, LEBAR_RODA, RODA_X = .27, .27, .18, .47
RODA = {'roda_depan_kanan': (-RODA_X, .8), 'roda_depan_kiri': (RODA_X, .8),
        'roda_tengah_kanan': (-RODA_X, -.5), 'roda_tengah_kiri': (RODA_X, -.5),
        'roda_belakang_kanan': (-RODA_X, -1.0), 'roda_belakang_kiri': (RODA_X, -1.0)}
H = np.array([0, .68, -1.43])              # engsel bak
HG = np.array([0, 1.26, -1.47])            # engsel pintu bak (tepi atas)
P0 = np.array([0, .615, .15])              # tumpuan tabung hidrolik di sasis
Q0 = np.array([0, .665, .15 - np.sqrt(.7 ** 2 - .05 ** 2)])   # kaitan di bawah bak (panjang awal .7)
D0 = (Q0 - P0) / np.linalg.norm(Q0 - P0)
L0 = float(np.linalg.norm(Q0 - P0))


def panel(c, sumbu, hu, hv, r, t):
    """Panel tipis bersudut bulat (kaca). sumbu 'x' (sisi bodi) atau 'z' (depan/belakang); tebal t."""
    c = np.asarray(c, float)
    ia, ib = (2, 0) if sumbu == 'x' else (0, 2)
    def f(P):
        u = np.abs(P[:, ia] - c[ia]); v = np.abs(P[:, 1] - c[1])
        q = np.stack([np.maximum(u - (hu - r), 0), np.maximum(v - (hv - r), 0)], 1)
        return np.maximum(np.linalg.norm(q, axis=1) - r, np.abs(P[:, ib] - c[ib]) - t / 2)
    e = np.array([t, hv, hu]) if sumbu == 'x' else np.array([hu, hv, t])
    return daerah(f, c - e - .02, c + e + .02)


class ModelTruk(Model):
    """Pra-pemecahan HANYA sisi panjang segitiga di dekat batas cat (jendela, garis), tanpa memecah segitiga lancip
    menjadi ribuan kepingan kecil; setelah itu perhalusan batas biasa."""
    pra = .05
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; AGG[0] = 2
        try: return super().mesh(res, segitiga, chunk)
        finally: AGG[0] = 2
    def _pecah_tepi(s, V, F, N, E):
        M = (V[E[:, 0]] + V[E[:, 1]]) / 2
        for _ in range(3): M = M - s.normal(M) * s.sdf(M)[:, None]
        ok = (np.abs(s.sdf(M)) < .002) & (np.linalg.norm(s.normal(M), axis=1) > .5)    # titik tengah di sumbu medial (normal nol) dilewati
        E, M = E[ok], M[ok]
        if len(E) == 0: return V, F, N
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



def jendela(c, ax, hu, hv, r, tebal=.07):
    """Cat persegi bersudut bulat pada permukaan datar: ax 'x' (sisi) atau 'z' (depan/belakang).
    Hanya dekat nol di tepinya (nilai di luar kedalaman 'tebal' = +1) sehingga permukaan di dalamnya tidak dipecah-pecah."""
    c = np.asarray(c, float); ia, ib = (2, 0) if ax == 'x' else (0, 2)
    def f(P):
        qx = np.abs(P[:, ia] - c[ia]) - (hu - r); qy = np.abs(P[:, 1] - c[1]) - (hv - r)
        d = np.linalg.norm(np.stack([np.maximum(qx, 0), np.maximum(qy, 0)], 1), axis=1) + np.minimum(np.maximum(qx, qy), 0) - r
        return np.where(np.abs(P[:, ib] - c[ib]) < tebal, d, 1.0)
    e = np.array([tebal, hv, hu]) if ax == 'x' else np.array([hu, hv, tebal])
    return daerah(f, c - e - .05, c + e + .05)

def lantai(c, hx, hz, ytop, tebal=.03):
    """Cat lantai datar (bidang XZ) pada tinggi y = ytop: persegi tepi tajam."""
    c = np.asarray(c, float)
    def f(P):
        d = np.maximum(np.abs(P[:, 0] - c[0]) - hx, np.abs(P[:, 2] - c[2]) - hz)
        return np.where(np.abs(P[:, 1] - ytop) < tebal, d, 1.0)
    return daerah(f, (c[0] - hx - .05, ytop - tebal, c[2] - hz - .05), (c[0] + hx + .05, ytop + tebal, c[2] + hz + .05))

def buat_roda(cx, cz):
    b = Bagian(BAHAN, res=.0066, segitiga=620); b.perhalus = 0
    c = np.array([cx, RODA_Y, cz]); h = LEBAR_RODA / 2
    ax = lambda w: (c + (-w, 0, 0), c + (w, 0, 0))
    b.tambah(silinder(*ax(h), RODA_R, .055), None, 'ban', k=.004)
    b.tambah(silinder(*ax(h + .004), .165, .012), None, 'logam', k=.004)
    b.tambah(silinder(*ax(h + .01), .122, .012), None, 'gelap', k=.003)                  # cekungan gelap di pelek
    b.tambah(silinder(*ax(h + .02), .075, .02), None, 'logam', k=.004)                  # tutup as
    return b


def buat():
    m = ModelTruk('Truk Bak', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .5, 0))
    for n, (x, z) in RODA.items(): m.tulang(n, 'akar', (x, RODA_Y, z))
    m.tulang('bak', 'badan', tuple(H)); m.tulang('pintu_bak', 'bak', tuple(HG)); m.tulang('pasir', 'bak', (0, .74, -1.3))
    m.tulang('hidrolik_a', 'badan', tuple(P0)); m.tulang('hidrolik_b', 'hidrolik_a', tuple(P0))

    # ---- sasis, kabin, bumper
    m.tambah(kotak((0, .5, -.1), (.7, .14, 2.8), .05), 'badan', 'hitam', k=.02, lentur=.08)
    m.tambah(kotak((0, .5, 1.265), (.96, .15, .1), .05), 'badan', 'hitam', k=.015, lentur=.05, prioritas=.004)
    m.tambah(kotak((0, .5, -1.5), (.92, .13, .08), .04), 'badan', 'hitam', k=.015, lentur=.05, prioritas=.004)
    m.tambah(kotak((0, 1.03, .8), (.95, .8, .78), .13), 'badan', 'biru', k=.03, lentur=.08)
    m.tambah(elips((0, 1.42, .8), (.4, .07, .33)), 'badan', 'biru', k=.1, lentur=.08)
    m.tambah(kotak((0, .6, .8), (.8, .1, .76), .03), 'badan', 'hitam', k=.02, lentur=.05)
    for s in (-1, 1):                                       # rel bawah bak
        m.tambah(kotak((s * .28, .6, -.6), (.12, .07, 1.8), .02), 'badan', 'hitam', k=.015, lentur=.05)
        m.tambah(kapsul((s * .47, 1.17, 1.1), (s * .62, 1.19, 1.12), .018), 'badan', 'hitam', k=.012, lentur=.03)   # spion
        m.tambah(elips((s * .645, 1.19, 1.13), (.026, .08, .055)), 'badan', 'hitam', k=.012, lentur=.03)
        m.tambah(kotak((s * .4, .64, -1.43), (.1, .12, .12), .02), 'badan', 'hitam', k=.015, lentur=.03)         # dudukan engsel bak
    m.tambah(silinder((-.4, .55, .33), (-.4, 1.62, .33), .032, .01), 'badan', 'logam', k=.01, lentur=.05)       # knalpot
    m.tambah(kotak((-.4, .6, .33), (.1, .1, .1), .02), 'badan', 'hitam', k=.01, lentur=.03)
    m.tambah(kapsul((-.4, 1.6, .33), (-.4, 1.66, .33), .042, .036), 'badan', 'abu', k=.008, lentur=.03)
    # as roda + pegas daun
    for z in (.8, -.5, -1.0):
        m.tambah(silinder((-.42, RODA_Y, z), (.42, RODA_Y, z), .04, .01), 'akar', 'hitam', k=.01, lentur=.06)
        for s in (-1, 1):
            m.tambah(kapsul((s * .28, .3, z), (s * .28, .5, z), .035, .03), 'badan', 'hitam', k=.03, lentur=.12)
    m.kurang(kotak((0, -.4, 0), (4, .8, 5), .001), k=.004)

    # ---- cat badan
    for s in (-1, 1):
        m.cat(elips((s * .27, .87, 1.19), (.06, .05, .04)), 'lampu')                           # lampu depan
        m.cat(elips((s * .36, .5, 1.315), (.05, .035, .03)), 'amber')                           # lampu sein di bumper
        m.cat(elips((s * .36, .5, -1.54), (.05, .04, .03)), 'merah')                            # lampu belakang
        m.cat(jendela((s * .475, 1.12, .8), 'x', .24, .16, .05), 'kaca')                       # kaca samping
    m.cat(jendela((0, .86, 1.19), 'z', .13, .08, .035), 'gelap')                                # gril
    m.cat(jendela((0, 1.12, 1.19), 'z', .31, .16, .05), 'kaca')                                 # kaca depan
    m.cat(jendela((0, 1.12, .41), 'z', .31, .16, .05), 'kaca')                                  # kaca belakang
    m.perhalus = 1

    # ---- bak: kotak terbuka, rusuk dicat, lantai bagian dalam
    bk = Bagian(BAHAN, res=.009, segitiga=3600); bk.perhalus = 1
    bk.tambah(kotak((0, .96, -.74), (1.04, .6, 1.46), .04), None, 'oranye', k=.01)
    bk.tambah(silinder((-.56, H[1], H[2] + .005), (.56, H[1], H[2] + .005), .04, .012), None, 'logam', k=.008)     # poros engsel
    bk.tambah(kotak(Q0 + (0, -.025, 0), (.1, .05, .09), .015), None, 'hitam', k=.01)                                # kaitan hidrolik
    bk.kurang(kotak((0, 1.045, -.785), (.88, .63, 1.43), .01), k=.014)
    for s in (-1, 1):
        for zc in (-1.25, -.93, -.61, -.29):                                                                        # rusuk bak (lekuk halus)
            bk.tambah(kotak((s * .525, .96, zc), (.05, .46, .05), .018), None, 'oranye2', k=.014, prioritas=.01)
        bk.tambah(kotak((s * .515, 1.235, -.74), (.07, .05, 1.46), .02), None, 'oranye2', k=.014, prioritas=.01)   # pinggiran atas
    bk.tambah(kotak((0, 1.235, -.025), (1.04, .05, .07), .02), None, 'oranye2', k=.014, prioritas=.01)
    bk.cat(lantai((0, 0, -.78), .4, .64, .73), 'abu')                                                             # lantai dalam
    m.pasang(bk, 'bak')
    # pasir di dalam bak (gundukan halus, ikut bak; hilang saat dibongkar lewat skala)
    ps = Bagian(BAHAN, res=.009, segitiga=600); ps.perhalus = 0
    ps.tambah(elips((0, .86, -.72), (.43, .42, .66)), None, 'pasir', k=.06)
    ps.tambah(elips((0, .84, -.38), (.4, .36, .36)), None, 'pasir', k=.06)
    ps.tambah(elips((0, .82, -1.05), (.38, .32, .3)), None, 'pasir', k=.06)
    ps.kurang(kotak((0, .5, -.7), (2, .43, 3), .001), k=.01)                           # alas rata menempel lantai bak (y .715)
    m.pasang(ps, 'pasir')
    # pintu bak (engsel di tepi atas)
    pg = Bagian(BAHAN, res=.007, segitiga=900); pg.perhalus = 0
    pg.tambah(kotak((0, 1.0, -1.47), (.86, .5, .06), .022), None, 'oranye', k=.004)
    pg.tambah(kapsul(HG + (-.32, 0, 0), HG + (.32, 0, 0), .026), None, 'logam', k=.006)
    pg.tambah(kotak((0, 1.0, -1.5), (.74, .07, .04), .016), None, 'oranye2', k=.012, prioritas=.015)
    pg.tambah(kotak((0, 1.0, -1.5), (.07, .4, .04), .016), None, 'oranye2', k=.012, prioritas=.015)
    m.pasang(pg, 'pintu_bak')
    # silinder hidrolik dua tahap
    tb = Bagian(BAHAN, res=.0032, segitiga=1100); tb.perhalus = 0
    tb.tambah(kapsul(P0, P0 + D0 * .7, .036), None, 'abu', k=.004)
    tb.tambah(silinder(P0 - np.array([.0, .0, -.0]) + (-.05, 0, 0), P0 + (.05, 0, 0), .028, .006), None, 'logam', k=.004)
    tb.tambah(kotak((0, .565, P0[2]), (.1, .07, .08), .015), None, 'hitam', k=.006)
    m.pasang(tb, 'hidrolik_a')
    bt = Bagian(BAHAN, res=.0028, segitiga=700); bt.perhalus = 0
    bt.tambah(kapsul(P0 + D0 * .02, P0 + D0 * .7, .02), None, 'logam', k=.003)
    bt.tambah(silinder(Q0 + (-.04, 0, 0), Q0 + (.04, 0, 0), .024, .006), None, 'logam', k=.004)
    m.pasang(bt, 'hidrolik_b')
    # poros roda + roda
    for n, (x, z) in RODA.items(): m.pasang(buat_roda(x, z), n)
    return m


# ---- animasi
RODA_LIST = list(RODA)
ALPHA0 = np.arctan2(D0[2], D0[1])

def getar(t, D, a=.0015):
    return {'badan': (a * 1.6 * gel(t, D, 13, .4), 0, a * 1.2 * gel(t, D, 10, 1.1), 0, a * gel(t, D, 14), 0)}

def bak_pose(th, gerbang):
    """Sudut bak th (rad, naik ke depan) -> offset bak, pintu, dan silinder hidrolik yang mengikuti kaitan."""
    R = rotx(-th)
    Q = H + R @ (Q0 - H)
    d = Q - P0; L = np.linalg.norm(d); d = d / L
    psi = np.arctan2(d[2], d[1]) - ALPHA0
    dl = (L - L0) * D0
    return {'bak': (-th, 0, 0), 'pintu_bak': (gerbang, 0, 0), 'hidrolik_a': (psi, 0, 0), 'hidrolik_b': (0, 0, 0, dl[0], dl[1], dl[2])}

def diam_(t, D=2.0):
    return gabung(getar(t, D))

def melaju_(t, D=1.0):
    o = {'badan': (.012 * gel(t, D, 2, .6), 0, .008 * gel(t, D, 3, 1.2), 0, .01 * gel(t, D, 2), 0)}
    for n in RODA_LIST: o[n] = (4 * np.pi * t / D, 0, 0)
    return gabung(o, getar(t, D, .001))

D_M = 9.0
def membongkar_(t, D=D_M):
    th = .92 * kunci(t, [(0, 0), (.8, 0), (3.6, 1.0), (4.0, 1.0), (4.6, 1.0), (5.2, 1.0), (7.9, 0), (D, 0)])
    gb = .85 * kunci(t, [(0, 0), (1.5, 0), (2.6, 0), (3.3, .6), (3.7, 1.0), (5.2, 1.0), (6.2, 1.0), (7.0, .25), (7.6, 0), (D, 0)])
    o = bak_pose(th, gb)
    o['badan'] = (.012 * ss(th / .92) * 1.0, 0, 0)               # sasis sedikit menunduk saat bak naik
    geser = ss((t - 3.4) / 2.0) - ss((t - 8.0) / .9)               # pasir meluncur ke belakang, lalu muatan baru
    o['pasir'] = (0, 0, 0, 0, 0, -.35 * geser)
    sc = max(.02, 1 - .98 * geser)
    return skala_tulang(gabung(o, getar(t, D, .0009 * (1 - ss((t - 7.8) / 1.0)) * (1 - ss((1.0 - t) / 1.0)))), {'pasir': (sc ** .5, sc, sc)})

def klip(m=None):
    return [('Diam', 2.0, diam_, True), ('Melaju', 1.0, melaju_, True), ('Membongkar', D_M, membongkar_, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'truk_bak.glb'), m, klip(m), res=.012, segitiga=5000,
                    info={'nama': 'Truk Bak', 'versi': '2.0', 'kategori': 'benda'}))
