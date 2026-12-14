"""Astronaut v2.0 (halus): astronaut perempuan berkulit sawo matang, baju antariksa putih dengan garis jingga di lengan, bantalan lutut jingga,
panel dada berlampu kecil, tambalan misi bundar polos, sabuk biru, sarung tangan putih berpergelangan abu-abu, sepatu bot abu-abu.
Helm putih dengan kaca pelindung emas dinaikkan di dahi dan bantal telinga; wajah terlihat. Tabung udara di punggung. Tablet data di tangan kiri.
Baju, lampu, tambalan, garis = cat (tanpa lambang resmi). Tulang: 18 tulang standar.
Klip: Diam, Jalan, Menunjuk Bintang (tangan kanan menunjuk ke atas, kepala mendongak), Melayang (melayang pelan tanpa bobot, lengan dan kaki terbuka).
python3 astronaut.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Model dengan pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut tetap tajam saat dilihat dari dekat)."""
    pusat = None; radius = .2; lanjut = 2
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl <= s.lanjut: return super()._perhalus_batas(V, F, N, res)
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c_ in s.cat_list:
            dc = c_['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c_['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        near &= (L > res * .5) & (np.linalg.norm(C - s.pusat, axis=1) < s.radius)
        return s._pecah(V, F, N, near)


class BagianRata(Bagian):
    """Bagian yang segitiganya dibagi merata (sisi) sebelum warna dipotong: bidang datar tidak 'berbantal' dan batas cat rapi."""
    def __init__(s, *a, sisi=None, **k):
        Bagian.__init__(s, *a, **k); s.sisi_rata = sisi
    def _perhalus_batas(s, V, F, N, res=.008):
        V, F, N = Model._perhalus_batas(s, V, F, N, res)
        for _ in range(6 if s.sisi_rata else 0):
            Lm = np.max([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 0)
            mk = Lm > s.sisi_rata
            if not mk.any(): break
            V, F, N = s._pecah(V, F, N, mk)
        return V, F, N

    def mesh(s, *a, **k):
        V, F, N, lab = Bagian.mesh(s, *a, **k)
        N = np.array(N, float); bad = np.linalg.norm(N, axis=1) < .5
        if bad.any():                                   # normal nol -> rata-rata normal muka tetangga
            fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            acc = np.zeros_like(N)
            for i in range(3): np.add.at(acc, F[:, i], fn)
            acc /= np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)
            N[bad] = acc[bad]
            still = np.linalg.norm(N, axis=1) < .5
            N[still] = [0, 1, 0]
        return V, F, N, lab


B = bahan({'kulit': '#b9825a', 'rambut': '#3a2418', 'atas': '#f2f4f7', 'bawah': '#e8ebf0', 'sepatu': '#7d8794', 'sol': '#4a515b',
           'oranye': '#ff7a1c', 'biru': '#2e62c9', 'biru_tua': '#1f3f8f', 'logam': '#aeb7c2', 'panel': '#b9c1cb', 'merah': '#e0453a', 'hijau': '#3fbf6a',
           'kuning': '#f4cf3a', 'helm': '#f6f7fa', 'visor': '#d49a2c', 'tablet': '#2b3038', 'layar': '#6fd0ff', 'layar2': '#ffffff', 'tas': '#dfe3e9', 'tas2': '#9aa4b0',
           'kuku': '#d8dde3'},
          {'sepatu': .45, 'rambut': .65, 'logam': .35, 'helm': .4, 'visor': .2, 'tablet': .35, 'oranye': .6, 'atas': .6, 'bawah': .6, 'tas': .5})
B['layar']['emis'] = [.1, .45, .6]
B['visor']['metal'] = .6
m = ModelWajah('Astronaut', B)
c = tubuh(m, dict(tinggi_total=1.62, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=.94, perut=.95))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC + np.array([0, -.012, .1]) * k; m.radius = .11 * k; m.lanjut = 1; m.perhalus = 3; m.sisi_maks = .06
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- baju antariksa (cat): cincin leher, panel dada, lampu kecil, tambalan misi, papan nama, sabuk biru
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - 1.452 * k) - .013 * k, np.linalg.norm(Q[:, [0, 2]] - np.array([0, -.005 * k]), axis=1) - .07 * k),
             P(-.2, 1.4, -.2), P(.2, 1.5, .2)), 'logam')
m.cat(kotak((0, 1.2 * k, .115 * k), (.13 * k, .085 * k, .1), .008 * k), 'panel')
for i, kl in enumerate(('merah', 'kuning', 'hijau')):
    m.cat(elips(((-.035 + .035 * i) * k, 1.21 * k, .13 * k), (.0085 * k, .0085 * k, .06)), kl)
m.cat(kotak((0, 1.17 * k, .125 * k), (.1 * k, .01 * k, .1), .002 * k), 'sepatu')
m.cat(elips((.105 * k, 1.29 * k, .1 * k), (.036 * k, .036 * k, .07)), 'biru')                     # tambalan misi (polos)
m.cat(elips((.105 * k, 1.29 * k, .1 * k), (.024 * k, .024 * k, .08)), 'layar2')
m.cat(elips((.105 * k, 1.29 * k, .1 * k), (.012 * k, .012 * k, .09)), 'oranye')
m.cat(kotak((-.1 * k, 1.29 * k, .105 * k), (.07 * k, .025 * k, .1), .003 * k), 'biru_tua')       # papan nama
sabuk(m, c, y=.985, lebar=.034, bahan='biru_tua')
m.cat(kotak((0, .985 * k, .14 * k), (.05 * k, .034 * k, .2), .004 * k), 'logam')
# ---- garis jingga melingkar di lengan atas, pergelangan abu-abu, sarung tangan putih
for sn in ('kanan', 'kiri'):
    sh_, el_, wr_, d_, d2_ = c['arah_lengan'][sn]
    mid_ = sh_ + (el_ - sh_) * .55
    for tb in (-.026, .018):
        cb = mid_ + (el_ - sh_) / np.linalg.norm(el_ - sh_) * tb * k * 1.0
        ax = (el_ - sh_) / np.linalg.norm(el_ - sh_)
        def pita(Q, cb=cb, ax=ax):
            u = (Q - cb) @ ax; rad = np.linalg.norm(np.cross(Q - cb, ax), axis=1)
            return np.maximum(np.abs(u) - .0105 * k, rad - .075 * k)
        m.cat(daerah(pita, cb - .3, cb + .3), 'oranye')
    m.cat(kapsul(wr_ + d2_ * .0 * k, wr_ + d2_ * .17 * k, .062 * k, .058 * k), 'atas')                # sarung tangan putih
    def cincin(Q, wr_=wr_, d2_=d2_):
        u = (Q - (wr_ - d2_ * .02 * k)) @ d2_; rad = np.linalg.norm(np.cross(Q - wr_, d2_), axis=1)
        return np.maximum(np.abs(u) - .014 * k, rad - .07 * k)
    m.cat(daerah(cincin, wr_ - .3, wr_ + .3), 'logam')                                                    # cincin pergelangan
# ---- lutut jingga, sepatu bot abu-abu
for s_ in (-1, 1):
    m.cat(elips((s_ * .098 * k, .5 * k, .075 * k), (.052 * k, .06 * k, .045)), 'oranye')
m.cat(daerah(lambda Q: Q[:, 1] - .21 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')
m.cat(daerah(lambda Q: Q[:, 1] - .028 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - .21 * k) - .008 * k, 0 * Q[:, 0]), P(-.4, 0, -.4), P(.4, .4, .4)), 'oranye')

# ---- helm putih berkaca emas (aksesori kaku di kepala): cangkang berlubang di depan, wajah terlihat
tp = Bagian(B, res=.0014, segitiga=6500); tp.perhalus = 1
cen = H(0, .015, -.005)
outer = elips(cen, np.array([.168, .17, .178]) * kh)
inner = elips(cen + np.array([0, -.005, -.008]) * kh, np.array([.14, .142, .152]) * kh)
buka = elips(H(0, -.012, .15), np.array([.098, .118, .13]) * kh)
def _cangkang(Q):
    d = smax(outer.d(Q), -inner.d(Q), .006 * kh)
    d = smax(d, -buka.d(Q), .008 * kh)
    d = smax(d, (HC[1] - .105 * kh) - Q[:, 1], .006 * kh)
    return d
tp.tambah(Bentuk(_cangkang, outer.lo, outer.hi), None, 'helm', k=.006)
tp.tambah(torus(H(0, -.104, -.005), .136 * kh, .02 * kh), None, 'logam', k=.006)                         # cincin leher helm
def _visor(Q):
    rel = (Q - cen) / kh
    return np.maximum.reduce([np.abs(rel[:, 0]) - .125 + 1.6 * (rel[:, 1] - .12) ** 2, rel[:, 1] - .18, .095 - rel[:, 1], -rel[:, 2] - .0, -(outer.d(Q) + .014 * kh) / kh])
tp.cat(daerah(_visor, cen - .3, cen + .3), 'visor')                                                         # kaca emas dinaikkan (cat rata di cangkang)
for s_ in (-1, 1):
    tp.tambah(elips(H(s_ * .166, -.01, -.01), np.array([.028, .06, .06]) * kh), None, 'logam', k=.008)        # bantal telinga
m.pasang(tp, 'kepala')

# ---- tabung udara di punggung (aksesori kaku di badan): ransel putih, panel belakang, lampu
tb = BagianRata(B, res=.0026, segitiga=1600, sisi=.03); tb.perhalus = 1
tb.tambah(kotak(P(0, 1.245, -.165), np.array([.27, .4, .13]) * k, .04 * k), None, 'tas', k=.004)
tb.tambah(kotak(P(0, 1.1, -.172), np.array([.25, .1, .13]) * k, .03 * k), None, 'tas2', k=.004)
tb.cat(kotak(P(0, 1.28, -.232), np.array([.15, .11, .012]) * k, .008 * k), 'panel')
for i, kl in enumerate(('hijau', 'kuning', 'merah')):
    tb.cat(elips(P(-.04 + .04 * i, 1.28, -.232), (.01 * k, .01 * k, .03)), kl)
tb.cat(kotak(P(0, 1.37, -.232), np.array([.15, .018, .012]) * k, .005 * k), 'oranye')
m.pasang(tb, 'badan')

# ---- tablet data di tangan kiri (aksesori kaku): bingkai gelap, layar menyala dengan grafik sederhana
sh, el, wr, d, d2 = c['arah_lengan']['kiri']
n = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zf = np.cross(n, d2); zf *= np.sign(zf[2])
R = np.stack([n, d2, zf], 1)
pc = wr + d2 * .2 * k
tl = BagianRata(B, res=.0026, segitiga=1600, sisi=.03); tl.perhalus = 1
tl.tambah(kotak(pc, np.array([.016, .17, .26]) * k, .008 * k, R), None, 'tablet', k=.003)
tl.cat(kotak(pc - n * .007 * k, np.array([.008, .14, .23]) * k, .004 * k, R), 'layar')
tl.cat(kotak(pc - n * .01 * k + d2 * .035 * k - zf * .03 * k, np.array([.008, .05, .12]) * k, .002 * k, R), 'layar2')
for j, (hh, ll) in enumerate(((.03, -.07), (.06, -.07), (-.01, -.07))):
    tl.cat(kotak(pc - n * .01 * k + d2 * (-.045) * k + zf * (.07 - .045 * j) * k, np.array([.008, .02, .03]) * k, .002 * k, R), 'oranye')
m.pasang(tl, 'tangan_kiri')


# ---- klip
def menunjuk(D=6.0):
    """Tangan kanan menunjuk ke atas (ke bintang), kepala mendongak mengikuti, badan sedikit condong, tangan kiri menahan tablet."""
    def lt(a_, b_, v): return [(0, 0), (a_, v), (D - b_, v), (D, 0)]
    return aksi(c, 'Menunjuk Bintang', D, {
        'lengan_atas_kanan': {'rx': [(0, 0), (1.3, -2.2), (D - 1.3, -2.2), (D, 0)], 'rz': lt(1.3, 1.3, -.3)},
        'lengan_bawah_kanan': {'rx': lt(1.3, 1.3, -.12)},
        'tangan_kanan': {'rx': lt(1.3, 1.3, -.1)},
        'lengan_atas_kiri': {'rx': lt(1.2, 1.0, -.15), 'rz': lt(1.2, 1.0, -.05)},
        'lengan_bawah_kiri': {'rx': lt(1.2, 1.0, -.25)},
        'badan': {'rx': [(0, 0), (1.3, -.1), (D - 1.3, -.1), (D, 0)], 'ry': lt(1.3, 1.3, -.12)},
        'kepala': {'rx': [(0, 0), (1.3, -.5), (3.0, -.55), (3.6, -.42), (4.3, -.55), (D - 1.3, -.5), (D, 0)], 'ry': lt(1.3, 1.3, .2)},
    }, masuk=1.2, keluar=1.2)

def melayang(D=6.0):
    """Melayang pelan tanpa bobot (loop): badan naik-turun lembut dan berputar kecil, lengan dan kaki terbuka mengambang."""
    def fn(t):
        ph = 2 * np.pi * t / D
        o = pose_diam(t * 4.0 / D)
        add = {'akar': (.1 * np.sin(ph), .25 * np.sin(ph + .6), .1 * np.sin(ph + 1.4)),
               'badan': (-.12 + .05 * np.sin(ph - .8), 0, .06 * np.sin(ph)),
               'kepala': (.08 * np.sin(ph - 1.5), .18 * np.sin(ph + .4), 0)}
        for sn, s in SISI.items():
            add['lengan_atas_' + sn] = (-.15 + .25 * np.sin(ph + s * .9), 0, s * (1.05 + .22 * np.sin(ph + s * 1.3 + .5)))
            add['lengan_bawah_' + sn] = (-.45 + .22 * np.sin(ph + s * 1.1 - .6), 0, 0)
            add['tangan_' + sn] = (.15 * np.sin(ph + s), 0, 0)
            add['paha_' + sn] = (-.55 + .22 * np.sin(ph + s * 1.2), 0, s * (.18 + .1 * np.sin(ph - s)))
            add['betis_' + sn] = (.75 + .25 * np.sin(ph + s * .8 + 1), 0, 0)
            add['kaki_' + sn] = (.25 * np.sin(ph + s), 0, 0)
        off = gabung(o, add, kerangka=c['kerangka'])
        off['_bebas'] = True; off['_angkat'] = .42 + .09 * np.sin(ph - .3)
        return off
    return ('Melayang', D, fn, True)


if __name__ == '__main__':
    klip = [diam(c, 3.6), jalan(c, 1.1), menunjuk(), melayang()]
    print(tulis_glb(os.path.join(sys.argv[1], 'astronaut.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0072, segitiga=2000, info={'nama': 'Astronaut', 'versi': '2.0', 'kategori': 'profesi'}))
