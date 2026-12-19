"""Dokter Hewan v2.0 (halus): dokter hewan perempuan berhijab kuning, seragam hijau tosca bergambar jejak kaki (cat), celana hijau tua,
sepatu putih, stetoskop abu-abu melingkar di leher. Kandang hewan oranye berjeruji (jendela depan cat, jejak kaki di sisi) dibawa di tangan kiri.
Tulang: 18 tulang standar. Klip: Diam, Jalan, Mengelus Hewan (berjongkok mengelus hewan di depannya), Lambai.
python3 dokter_hewan.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
from orang_umum import *


class ModelWajah(Model):
    """Pemecahan segitiga ekstra HANYA di sekitar kepala (mata, mulut, tepi hijab tetap tajam) tanpa menambah segitiga di badan."""
    pusat = None; radius = .2; lanjut = 2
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
        near &= (L > res * .5) & (np.linalg.norm(C - s.pusat, axis=1) < s.radius)
        return s._pecah(V, F, N, near)


B = bahan({'kulit': '#d9a07a', 'rambut': '#3a2418', 'atas': '#1fa08c', 'atas2': '#157a6b', 'bawah': '#1b6e63', 'sepatu': '#f3f4f6',
           'kerudung': '#eab640', 'kerudung2': '#c98f1c', 'putih2': '#ffffff', 'stetoskop': '#3b4350', 'logam': '#c4ccd4',
           'kandang': '#ee8a3c', 'kandang2': '#d86f22', 'jendela': '#2b2a30', 'gagang': '#6b7480', 'sol': '#1b6e63'},
          {'sepatu': .4, 'rambut': .7, 'kerudung': .8, 'kerudung2': .8, 'kandang': .55, 'kandang2': .6, 'jendela': .5, 'gagang': .5,
           'atas': .85, 'atas2': .85, 'bawah': .85})
m = ModelWajah('Dokter Hewan', B)
c = tubuh(m, dict(tinggi_total=1.62, lengan='pendek', lengan_bahan='atas', bawah='celana', rambut='botak', bahu_lebar=.92, perut=.92))
k = c['k']; HC = np.array([0, 1.645, .005]) * k; kh = k
m.pusat = HC; m.radius = .17 * k; m.lanjut = 1; m.perhalus = 2; m.sisi_maks = .07
def H(x, y, z): return HC + np.array([x, y, z]) * kh
def P(x, y, z): return np.array([x, y, z]) * k

# ---- hijab: cangkang kepala dengan bukaan wajah, lilitan leher dan jilbab menutup bahu (satu permukaan dengan badan)
E = elips(H(0, .032, -.03), np.array([.137, .152, .148]) * kh)
F = elips(H(0, -.022, .12), np.array([.089, .118, .1]) * kh)
cang = Bentuk(lambda Q: smax(E.d(Q), -F.d(Q), .006 * kh), E.lo, E.hi)
m.tambah(cang, 'kepala', 'kerudung', k=.012, lentur=.02, prioritas=.02)
m.tambah(elips(P(0, 1.47, -.005), np.array([.114, .092, .104]) * k), 'kepala', 'kerudung', k=.03, lentur=.05, prioritas=.02)
m.tambah(kerucut_elips(1.5 * k, 1.3 * k, (.108 * k, .095 * k), (.146 * k, .116 * k), .02 * k, c=(0, -.003 * k)), 'badan', 'kerudung', k=.03, lentur=.04, prioritas=.02)
m.cat(daerah(lambda Q: np.maximum(F.d(Q) - .013 * kh, -F.d(Q)), HC - .3, HC + .3), 'kerudung2')              # bingkai gelap tipis di tepi wajah

# ---- seragam: kerah V (cat) di bawah jilbab, jejak kaki putih di dada kiri, garis bawah lengan, sepatu
PAD = np.array([.088, 1.17, .115]) * k
m.cat(elips(PAD, np.array([.024, .019, .07]) * k), 'putih2')                                                 # telapak
for dx, dy in ((-.034, .036), (-.012, .05), (.012, .05), (.034, .036)):                                      # empat jari
    m.cat(elips(PAD + np.array([dx, dy, 0]) * k, np.array([.0105, .0125, .07]) * k), 'putih2')
m.cat(daerah(lambda Q: Q[:, 1] - .028 * k, P(-.4, -.1, -.4), P(.4, .1, .4)), 'sol')

# ---- stetoskop melingkar di leher (aksesori kaku di badan, menempel ke permukaan jilbab)
jal = [(-.06, 1.2, .13), (-.075, 1.3, .12), (-.1, 1.4, .095), (-.1, 1.46, .02), (-.06, 1.48, -.08), (0, 1.485, -.1)]
jal = jal + [(-x, y, z) for (x, y, z) in jal[::-1][1:]]
jal = np.array(jal) * k
r = .0075 * k
for _ in range(14):
    d_ = m.sdf(jal); jal = jal - m.normal(jal) * (d_ - (r + .004 * k))[:, None]
st = Bagian(B, res=.0026, segitiga=2200); st.perhalus = 0
st.tambah(tabung_jalur(list(jal), r), None, 'stetoskop', k=.004)
nrm = m.normal(jal[:1])[0]
p0 = jal[0] - np.array([0, .035, 0]) * k
st.tambah(kapsul(jal[0], p0, r), None, 'stetoskop', k=.004)
st.tambah(silinder(p0 - nrm * .002, p0 + nrm * .014 * k, .021 * k, .004), None, 'logam', k=.006)
pe = jal[-1] - np.array([0, .03, 0]) * k
st.tambah(kapsul(jal[-1], pe, r * .8), None, 'logam', k=.004)
st.tambah(elips(pe, .011 * k), None, 'logam', k=.004)
m.pasang(st, 'badan')

# ---- kandang hewan di tangan kiri: gagang melengkung, badan oranye bersudut bulat, jendela berjeruji (cat) di sisi depan, jejak kaki di sisi samping
sh2, el2, wr2, d_, d2_ = c['arah_lengan']['kiri']
nL = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
zL = np.cross(nL, d2_); zL *= np.sign(zL[2])
a = d2_ / np.linalg.norm(d2_)
G2 = wr2 + a * .062 * k
RL = np.stack([nL, a, zL], 1)
gh = Bagian(B, res=.0018, segitiga=1200); gh.perhalus = 0                                                    # gagang (bagian terpisah agar tidak hilang saat penyederhanaan)
gh.tambah(kapsul(G2 - zL * .075 * k, G2 + zL * .075 * k, .0125 * k), None, 'gagang', k=.003)
gh.tambah(kapsul(G2 + zL * .075 * k, G2 + zL * .075 * k + a * .1 * k, .0125 * k), None, 'gagang', k=.003)
gh.tambah(kapsul(G2 - zL * .075 * k, G2 - zL * .075 * k + a * .1 * k, .0125 * k), None, 'gagang', k=.003)
m.pasang(gh, 'tangan_kiri')
BC = G2 + a * .205 * k
kd = Bagian(B, res=.0048, segitiga=3600); kd.perhalus = 1
kd.tambah(kotak(BC, np.array([.15, .205, .3]) * k, .045 * k, RL), None, 'kandang', k=.003)
kd.cat(kotak(BC + zL * .152 * k, np.array([.108, .15, .05]) * k, .03 * k, RL), 'jendela')                    # jendela depan
for dx in (-.032, 0, .032):                                                                                  # jeruji (cat warna badan di atas jendela)
    kd.cat(kotak(BC + zL * .152 * k + nL * dx * k, np.array([.0125, .17, .06]) * k, .004 * k, RL), 'kandang')
for sd in (-1, 1):                                                                                           # jejak kaki putih di kedua sisi samping
    PD = BC + nL * sd * .0755 * k
    kd.cat(elips(PD, np.array([.03, .024, .028]) * k, RL), 'putih2')
    for dx, dy in ((-.04, .036), (-.014, .056), (.014, .056), (.04, .036)):
        kd.cat(elips(PD + zL * dx * k + a * (-dy + .03) * k - a * .03 * k, np.array([.025, .0125, .0125]) * k, RL), 'putih2')
m.pasang(kd, 'tangan_kiri')

# ---- klip: lengan kiri sedikit menjauh dari badan agar kandang tidak menembus paha
def rest_kiri(pose, tambah=.2):
    for b_, v in (('lengan_atas_kiri', (0, 0, tambah)),):
        pose[b_] = tuple(np.array(pose.get(b_, (0, 0, 0))[:3]) + np.array(v))
    return pose

def diam_k(D=4.0):
    return ('Diam', D, lambda t: gabung(rest_kiri(pose_diam(t, D)), kerangka=c['kerangka']), True)

def jalan_k(D=1.1):
    def fn(t):
        p = rest_kiri(pose_jalan(t, D), .26)
        p['lengan_atas_kiri'] = (p['lengan_atas_kiri'][0] * .55, p['lengan_atas_kiri'][1], p['lengan_atas_kiri'][2])      # kandang berat: ayunan lengan kiri kecil
        return gabung(p, kerangka=c['kerangka'])
    return ('Jalan', D, fn, True)

def mengelus(D=7.0):
    """Berjongkok dengan punggung condong, tangan kanan mengelus hewan di depan (empat kali belaian), kepala menunduk tersenyum."""
    ms = 1.3; per = 1.0; t0 = 1.6; n = 4
    def bel(base, amp, ph=0):
        ks = [(0, base), (t0 - .2, base)]
        for i in range(2 * n): ks.append((t0 + (per / 2) * (i + .5) , base + amp * (1 if i % 2 == 0 else -1) * (-1 if ph else 1)))
        ks += [(t0 + n * per + .3, base), (D, base)]
        return ks
    tetap = lambda v: [(0, v), (D, v)]
    return aksi(c, 'Mengelus Hewan', D, {
        'paha_kanan': {'rx': tetap(-1.2)}, 'paha_kiri': {'rx': tetap(-1.25)},
        'betis_kanan': {'rx': tetap(2.1)}, 'betis_kiri': {'rx': tetap(2.15)},
        'kaki_kanan': {'rx': tetap(-.9)}, 'kaki_kiri': {'rx': tetap(-.95)},
        'badan': {'rx': tetap(.35)},
        'kepala': {'rx': tetap(.3), 'ry': [(0, 0), (2.5, .1), (4.5, -.1), (D, 0)]},
        'lengan_atas_kanan': {'rx': bel(-.62, .2), 'rz': tetap(.1)},
        'lengan_bawah_kanan': {'rx': bel(-.35, .28, 1)},
        'tangan_kanan': {'rx': bel(.1, .22, 1), 'ry': tetap(0)},
        'lengan_atas_kiri': {'rx': tetap(.1), 'rz': tetap(.12)},
        'lengan_bawah_kiri': {'rx': tetap(-.3)},
    }, masuk=ms, keluar=ms)


if __name__ == '__main__':
    klip = [diam_k(), jalan_k(), mengelus(), lambai(c)]
    print(tulis_glb(os.path.join(sys.argv[1], 'dokter_hewan.glb'), m, klip, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']),
                    res=.0056, segitiga=8000, info={'nama': 'Dokter Hewan', 'versi': '2.0', 'kategori': 'profesi'}))
