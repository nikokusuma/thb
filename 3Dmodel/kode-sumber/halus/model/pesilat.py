"""Pesilat v2.0 (halus): atlet pencak silat laki-laki berotot, ikat kepala (iket) merah marun bersimpul di belakang dengan dua
ujung menjuntai, baju pangsi hitam kerah bulat berbelahan depan, celana hitam, sabuk oranye bersimpul dengan ujung menjuntai
di pinggul, sepatu silat hitam, alis tebal. Semua detail pakaian berupa CAT (tanpa tonjolan); simpul iket menyatu di kepala.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Kuda-Kuda dan Pukulan (kuda-kuda lebar, empat pukulan lurus bergantian),
Tendangan Depan (dua tendangan depan bergantian dengan kuda-kuda).
python3 pesilat.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut, tepi iket tetap tajam) tanpa menambah segitiga di badan."""
    pusat = None; radius = .2; lanjut = 2; zona = ()
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl <= s.lanjut: return super()._perhalus_batas(V, F, N, res)
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c in s.cat_list:
            dc = c['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        dz = np.linalg.norm(C - s.pusat, axis=1) < s.radius
        for pz, rz_ in s.zona: dz |= np.linalg.norm(C - pz, axis=1) < rz_
        near &= (L > res * .5) & dz
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#b9764c', 'rambut': '#1d1410', 'atas': '#2a2d36', 'atas2': '#14161b', 'bawah': '#2a2d36', 'sepatu': '#15171c',
           'iket': '#8e1f2a', 'iket2': '#e0b13a', 'sabuk': '#e8872a', 'sabuk2': '#b9601a', 'kancing': '#d8c9a3'},
          {'sepatu': .5, 'rambut': .7, 'atas': .85, 'atas2': .85, 'bawah': .85, 'iket': .8, 'sabuk': .7})
m = ModelWajah('Pesilat', B)
c = tubuh(m, dict(tinggi_total=1.74, lengan='panjang', bawah='celana', rambut='pendek', bahu_lebar=1.15, perut=.95))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.zona = [(np.array([.08, 1.0, .1]) * k, .13 * k)]; m.lanjut = 1; m.perhalus = 2; m.sisi_maks = .08
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# ---- otot: dada, bahu/lengan atas, paha dan betis lebih besar (menyatu mulus dengan badan)
for sn_, s_ in SISI.items():
    sh_, el_, wr_, d_, d2_ = c['arah_lengan'][sn_]
    m.tambah(elips(P(s_ * .075, 1.315, .05), np.array([.1, .072, .068]) * k), 'badan', 'atas', k=.04, lentur=.07, prioritas=.01)
    m.tambah(kapsul(sh_ + (el_ - sh_) * .16, sh_ + (el_ - sh_) * .68, .064 * k, .056 * k), 'lengan_atas_' + sn_, 'atas', k=.05, lentur=.05)
    m.tambah(kapsul(P(s_ * .094, .86, .01), P(s_ * .097, .6, .012), .092 * k, .07 * k), 'paha_' + sn_, 'bawah', k=.04, lentur=.06)
    m.tambah(kapsul(P(s_ * .1, .43, -.012), P(s_ * .1, .27, -.006), .06 * k, .046 * k), 'betis_' + sn_, 'bawah', k=.03, lentur=.05)

# bahu: warna baju menang di dekat leher
m.tambah(kapsul(np.array([-.14, 1.388, -.01]) * k, np.array([.14, 1.388, -.01]) * k, .062 * k), 'badan', 'atas', k=.04, lentur=.06, prioritas=.03)

# ---- baju pangsi: leher bulat, belahan depan, tali pengikat, saku, sabuk (semua cat)
m.cat(elips(P(0, 1.445, .075), np.array([.06, .082, .12]) * k), 'kulit')                                  # lubang leher bulat
m.cat(daerah(lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - .007 * k, 1.1 * k - Q[:, 1], Q[:, 1] - 1.372 * k, .03 * k - Q[:, 2]]),
             P(-.1, 1.0, 0), P(.1, 1.5, .3)), 'atas2')                                                  # belahan depan
for y in (1.325, 1.245, 1.165):
    m.cat(elips(P(0, y, .122), np.array([.012, .012, .05]) * k), 'kancing')                              # simpul kancing pangsi
for s_ in (-1, 1):
    m.cat(kotak(P(s_ * .095, 1.1, .125), np.array([.07, .005, .08]) * k, .002 * k), 'atas2')              # saku bawah (garis)
# sabuk oranye di pinggang + simpul + dua ujung menjuntai di pinggul kiri
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - 1.03 * k) - .026 * k, np.abs(Q[:, 0]) - .2 * k), P(-.3, .9, -.3), P(.3, 1.15, .3)), 'sabuk')
m.cat(elips(P(.075, 1.03, .1), np.array([.04, .036, .05]) * k), 'sabuk2')                                  # simpul
m.cat(kapsul(P(.07, 1.0, .09), P(.083, .865, .084), .017 * k, .012 * k), 'sabuk2')                          # ujung sabuk 1
m.cat(kapsul(P(.082, 1.0, .09), P(.118, .89, .082), .016 * k, .011 * k), 'sabuk')                           # ujung sabuk 2
# sepatu: dari bawah, sol terang
m.cat(daerah(lambda Q: Q[:, 1] - .2 * k, P(-.4, -.1, -.4), P(.4, .3, .4)), 'sepatu')

# ---- wajah: alis tebal
for s_ in (-1, 1):
    m.cat(elips(H(s_ * .047, .044, .107), np.array([.03, .0078, .04]) * kh), 'rambut')

# ---- ikat kepala (iket): pita di dahi (cat) + simpul di belakang kepala (dilebur) dengan dua ujung menjuntai
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - (HC[1] + .058 * kh)) - .024 * kh, np.linalg.norm((Q - HC) / (.14, .2, .15), axis=1) - 1 + 2 * (Q[:, 2] < -.17 * kh)),
             HC - .3, HC + .3), 'iket')
m.cat(daerah(lambda Q: np.maximum(np.abs(Q[:, 1] - (HC[1] + .058 * kh)) - .0045 * kh, np.linalg.norm((Q - HC) / (.14, .2, .15), axis=1) - 1 + 2 * (Q[:, 2] < -.17 * kh)),
             HC - .3, HC + .3), 'iket2')
m.tambah(elips(H(0, .05, -.128), np.array([.038, .034, .03]) * kh), 'kepala', 'iket', k=.02, lentur=.02, prioritas=.02)
m.tambah(kapsul(H(-.012, .04, -.15), H(-.045, -.07, -.185), .017 * kh, .012 * kh), 'kepala', 'iket', k=.015, lentur=.02, prioritas=.02)
m.tambah(kapsul(H(.012, .04, -.15), H(.04, -.045, -.205), .015 * kh, .011 * kh), 'kepala', 'iket', k=.015, lentur=.02, prioritas=.02)

# ---- klip
def S(t, D, a=1.3):
    """Selubung masuk/keluar kuda-kuda (0 -> 1 -> 0), mulus."""
    return kunci(t, [(0, 0), (a, 1), (D - a, 1), (D, 0)])

def campur(D, g, x, waktu, lebar=(.25, .22, .5), stance=True):
    """Kurva sebuah sumbu: nilai jaga g, menjulur ke x saat tiap waktu pukulan; seluruhnya dikalikan selubung kuda-kuda."""
    def p(t):
        pts = [(0, 0), (D, 0)]
        for t0 in waktu: pts += [(t0 - lebar[0], 0), (t0, 1), (t0 + lebar[1], 1), (t0 + lebar[2], 0)]
        pts.sort()
        return kunci(t, pts)
    ts = sorted(set([0, D, 1.3, D - 1.3] + [t0 + o for t0 in waktu for o in (-lebar[0], 0, lebar[1], lebar[2])]))
    return [(t, (S(t, D) if stance else 1) * (g + (x - g) * p(t))) for t in ts]

def kuda_pukul(D=7.0):
    """Kuda-kuda lebar, dua kepalan dijaga di dada, lalu empat pukulan lurus bergantian (kanan, kiri, kanan, kiri)."""
    kr, kl = [2.0, 3.6], [2.8, 4.4]
    st = lambda v: [(t, v * S(t, D)) for t in (0, 1.3, D - 1.3, D)]
    d = {}
    for sn, s in SISI.items():
        w = kr if sn == 'kanan' else kl
        d['paha_' + sn] = {'rz': st(s * .66), 'rx': st(-.34)}
        d['betis_' + sn] = {'rz': st(-s * .66), 'rx': st(.72)}
        d['kaki_' + sn] = {'rx': st(-.38)}
        d['lengan_atas_' + sn] = {'rx': campur(D, .25, -1.28, w), 'rz': campur(D, .15 * s, .0, w)}
        d['lengan_bawah_' + sn] = {'rx': campur(D, -1.75, -.02, w)}
        d['tangan_' + sn] = {'rx': campur(D, .0, -.15, w)}
    ry = [(0, 0), (1.3, 0)]
    for t0, sg in ((2.0, 1), (2.8, -1), (3.6, 1), (4.4, -1)): ry += [(t0 - .3, 0), (t0, sg * .27), (t0 + .35, 0)]
    ry += [(D - 1.3, 0), (D, 0)]
    d['badan'] = {'ry': ry, 'rx': st(.07)}
    d['kepala'] = {'rx': st(.04)}
    return aksi(c, 'Kuda-Kuda dan Pukulan', D, d, masuk=1.2, keluar=1.2)

def tendangan(D=7.0):
    """Kuda-kuda ringan, dua kepalan dijaga di dada, lalu dua tendangan depan bergantian (kanan, kiri) dengan badan condong ke belakang."""
    st = lambda v, a=1.0: [(t, v * S(t, D, a)) for t in (0, a, D - a, D)]
    d = {}
    def tendang(sn, t0):
        # angkat lutut (tekuk) -> lecutkan tungkai -> tarik lagi -> turun
        pk = lambda g, a, b, c_: [(0, g), (t0 - .65, g), (t0 - .3, a), (t0, b), (t0 + .22, b), (t0 + .6, c_), (t0 + 1.05, g), (D, g)]
        return pk
    for sn, s in SISI.items():
        t0 = 2.3 if sn == 'kanan' else 4.5
        base_pz = s * .22
        # kaki tendang (khusus tiap sisi): kurva waktu berpusat di t0
        paha = [(0, 0), (1.0, -.14), (t0 - .75, -.14), (t0 - .3, -1.05), (t0, -1.4), (t0 + .2, -1.4), (t0 + .65, -.9), (t0 + 1.2, -.14), (D - 1.0, -.14), (D, 0)]
        betis = [(0, 0), (1.0, .35), (t0 - .75, .35), (t0 - .3, 1.75), (t0, .08), (t0 + .2, .08), (t0 + .65, 1.2), (t0 + 1.2, .35), (D - 1.0, .35), (D, 0)]
        kaki = [(0, 0), (1.0, -.1), (t0 - .75, -.1), (t0 - .3, .45), (t0, -.55), (t0 + .2, -.55), (t0 + .65, .2), (t0 + 1.2, -.1), (D - 1.0, -.1), (D, 0)]
        lain = 'kiri' if sn == 'kanan' else 'kanan'
        d['paha_' + sn] = {'rx': paha, 'rz': st(s * .16)}
        d['betis_' + sn] = {'rx': betis, 'rz': st(-s * .1)}
        d['kaki_' + sn] = {'rx': kaki}
    # kaki tumpu: tekuk lutut sedikit saat lawannya menendang, dan badan condong ke belakang
    for sn in ('kanan', 'kiri'):
        t0 = 2.3 if sn == 'kanan' else 4.5
        lain = 'kiri' if sn == 'kanan' else 'kanan'
        a = d['paha_' + lain]['rx']; b = d['betis_' + lain]['rx']
        kp = lambda t: kunci(t, [(0, 0), (t0 - .6, 0), (t0, 1), (t0 + .3, 1), (t0 + .9, 0), (D, 0)])
    for sn, s in SISI.items():
        pass
    for sn, s in SISI.items():
        w = (2.3, 4.5)
        d['lengan_atas_' + sn] = {'rx': st(.25), 'rz': st(.15 * s)}
        d['lengan_bawah_' + sn] = {'rx': st(-1.75)}
        d['tangan_' + sn] = {'rx': st(0.0)}
    lean = [(0, 0), (1.0, .06), (1.7, .06), (2.3, -.2), (2.6, -.2), (3.3, .06), (3.9, .06), (4.5, -.2), (4.8, -.2), (5.5, .06), (D - 1.0, .06), (D, 0)]
    d['badan'] = {'rx': lean}
    d['kepala'] = {'rx': st(.04)}
    return aksi(c, 'Tendangan Depan', D, d, masuk=1.0, keluar=1.0)

if __name__ == '__main__':
    klip = [diam(c, 3.4), jalan(c, 1.05), kuda_pukul(), tendangan()]
    print(tulis_glb(os.path.join(sys.argv[1], 'pesilat.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0056, segitiga=8500, info={'nama': 'Pesilat', 'versi': '2.0', 'kategori': 'profesi'}))
