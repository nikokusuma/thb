"""Capung v2.0 (halus): capung biru berdada hijau - kepala bermata besar teal, dada hijau berloreng hitam, perut panjang ramping
biru bercincin hitam (dua ruas tulang yang lentur), 6 kaki ramping, dan 4 sayap bening berurat (dua pasang) dengan bintik tepi
cokelat. Badan satu permukaan mulus; loreng, cincin perut, wajah dan mata berupa cat. Ukuran asli (panjang badan sekitar 7 cm).
Tulang: akar, badan, kepala, perut, perut2, sayap_depan_kanan/kiri, sayap_belakang_kanan/kiri.
Klip: Hinggap (sayap terbuka mendatar, kepala menoleh, perut berdenyut), Terbang (sayap depan dan belakang mengepak bergantian,
melayang naik-turun), Lepas Landas (sayap mulai mengepak, naik melayang, lalu mendarat lagi).
Memakai SayapDatar dari kupu_kupu.py (lembar sayap datar dengan batas cat rapi).
python3 capung.py <folder_keluaran>"""
import sys, os
sys.path.insert(0, '/home/claude/thb/3Dmodel/kode-sumber/halus')
sys.path.insert(0, '/home/claude/thb/3Dmodel/kode-sumber/halus/model')
import numpy as np
from halus import *
from kupu_kupu import SayapDatar, kurva, halus_kecil, garis2
from bentuk_putar import Bubut

BAHAN = {'hijau': mat('#79c142', .55), 'kuning': mat('#d9e66a', .55), 'hitam': mat('#171a17', .55), 'biru': mat('#2f86e6', .5),
         'mata': mat('#18b8a6', .22), 'mata_gelap': mat('#0b4650', .25), 'kilau': mat('#ffffff', .25),
         'sayap': mat('#dff1f7', .2, a=.45), 'urat': mat('#4e4437', .5, a=.9), 'stigma': mat('#5a3a1e', .5),
         'dasar': mat('#e9c25a', .4, a=.7)}
for _b in ('sayap', 'urat', 'stigma', 'dasar'): BAHAN[_b]['dua_sisi'] = True
SISI = {'kanan': -1, 'kiri': 1}

Z_DEPAN, Z_BELAKANG = .0252, .0205                 # letak akar sayap pada dada
Y_DEPAN, Y_BELAKANG = .0194, .0186
# garis tepi sayap kiri (x positif) relatif terhadap letak akar; kanan dicerminkan
TEPI_DEPAN = [(.0025, .0042), (.012, .0054), (.0235, .0052), (.0335, .0036), (.0375, .0010), (.0345, -.0020),
              (.0245, -.0034), (.0125, -.0036), (.0045, -.0022), (.0022, .0004)]
TEPI_BELAKANG = [(.0025, .0026), (.012, .0036), (.0255, .0032), (.0350, .0018), (.0380, -.0006), (.0345, -.0038),
                 (.0245, -.0062), (.0125, -.0078), (.0050, -.0064), (.0022, -.0030)]


def sayap_datar(s, z0, y0, tepi, depan):
    poli = kurva([(s * x, z0 + z) for x, z in tepi], 24)
    if s < 0: poli = poli[::-1]
    sy = SayapDatar(BAHAN, poli, y0, h=.0013)
    h = sy.h
    lx = [t[0] for t in tepi[:5]]; lz = [t[1] for t in tepi[:5]]              # garis tepi depan (pangkal -> ujung)
    tx = [t[0] for t in tepi[:3:-1]]; tz = [t[1] for t in tepi[:3:-1]]        # garis tepi belakang (pangkal -> ujung)
    LE = lambda x: np.interp(x, lx, lz); TE = lambda x: np.interp(x, tx, tz)
    def garis(a, b, ra, rb, bahan='urat'):
        sy.cat(kapsul((s * a[0], y0, z0 + a[1]), (s * b[0], y0, z0 + b[1]), ra, rb), bahan)
        sy.ekstra.append(garis2((s * a[0], z0 + a[1]), (s * b[0], z0 + b[1]), ra, rb, h))
    ujung = .0334
    xs = np.linspace(.0045, ujung, 10)
    def lintasan(f, geser=0.0):
        return [(x, TE(x) + f * (LE(x) - TE(x)) + geser) for x in xs]
    costa = lintasan(1.0, -.0003)                                             # tepi depan lebih tebal
    for i in range(len(xs) - 1): garis(costa[i], costa[i + 1], .00018, .00017)
    F = (.72, .46, .2)
    jalur = [lintasan(f) for f in F]
    for p in jalur:
        for i in range(len(xs) - 1): garis(p[i], p[i + 1], .00011, .0001)
    # urat silang rapat antara costa, ketiga urat memanjang dan tepi belakang
    batas = [costa] + jalur
    for x in np.arange(.0075, .0322, .0032):
        for j in range(len(batas) - 1):
            ya = np.interp(x, xs, [q[1] for q in batas[j]]); yb = np.interp(x + .0007, xs, [q[1] for q in batas[j + 1]])
            garis((x, ya), (x + .0007, yb), .00008, .00008)
    # bintik tepi (pterostigma) dekat ujung, di bawah costa
    xa, xb = .0266, .0311
    def stigma(P):
        x = s * P[:, 0]; zl = P[:, 2] - z0; le = np.interp(x, lx, lz)
        return np.maximum.reduce([xa - x, x - xb, (le - .0017) - zl, zl - (le - .0004)])
    sy.cat(daerah(stigma, (-.05, -.01, -.05), (.05, .05, .05)), 'stigma')
    sy.ekstra.append(np.array([(s * x, z0 + LE(x) - dz) for x in np.linspace(xa, xb, 10) for dz in (.0017, .0004)] +
                              [(s * x, z0 + LE(x) - dz) for x in (xa, xb) for dz in np.linspace(.0004, .0017, 6)]))
    # pangkal sayap berwarna kuning tua
    sy.cat(daerah(lambda P: s * P[:, 0] - .0052, (-.05, -.01, -.05), (.05, .05, .05)), 'dasar')
    return sy


def buat():
    m = halus_kecil(Model('Capung', BAHAN))
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('badan', 'akar', (0, .0148, .0225))
    m.tulang('kepala', 'badan', (0, .0148, .0300))
    m.tulang('perut', 'badan', (0, .0152, .0170))
    m.tulang('perut2', 'perut', (0, .01465, -.0110))
    for sn, s in SISI.items():
        m.tulang('kaki_' + sn, 'badan', (s * .002, .0112, .0246))
        m.tulang('sayap_depan_' + sn, 'badan', (s * .0018, Y_DEPAN, Z_DEPAN))
        m.tulang('sayap_belakang_' + sn, 'badan', (s * .0018, Y_BELAKANG, Z_BELAKANG))
    # dada: tegap, sedikit miring ke depan
    m.tambah(elips((0, .0148, .0233), (.0043, .0045, .0068), rotx(-.12)), 'badan', 'hijau', k=.0008, lentur=.003)
    m.tambah(elips((0, .0146, .0192), (.0034, .0038, .0034)), 'badan', 'hijau', k=.0008, lentur=.003)
    # kepala: bulat lebar, mata majemuk besar di kiri-kanan, wajah di depan
    m.tambah(elips((0, .0150, .0338), (.0031, .0030, .0027)), 'kepala', 'hijau', k=.0007, lentur=.0025)
    m.tambah(elips((0, .0140, .0361), (.0027, .0024, .0017)), 'kepala', 'kuning', k=.0006, lentur=.002)
    for s in (-1, 1):
        m.tambah(elips((s * .0029, .0156, .0340), (.0027, .0031, .0030)), 'kepala', 'mata', k=.0004, lentur=.0025)
    m.kurang(kotak((0, -.05, 0), (.5, .1, .5), .0001), k=.0003)
    # ---- cat
    # dada: loreng hitam miring di tiap sisi + garis tengah punggung; leher kuning
    for z_c, w in ((.0006, .00055), (-.0028, .00055)):
        m.cat(daerah(lambda P, z_c=z_c, w=w: np.maximum.reduce([np.abs((P[:, 2] - .0233) + .55 * (P[:, 1] - .0148) - z_c) - w, .0018 - np.abs(P[:, 0]),
                                                           np.abs(P[:, 1] - .0148) - .0046]), (-.02, 0, .01), (.02, .03, .035)), 'hitam')
    m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 0]) - .0004, .0160 - P[:, 1], np.abs(P[:, 2] - .0230) - .0062]), (-.01, .0, .01), (.01, .03, .035)), 'hitam')
    # mata: bagian atas lebih gelap, kilau kecil; wajah kuning, garis hitam di dahi
    for s in (-1, 1):
        ec = np.array((s * .0029, .0156, .0340))
        m.cat(elips(ec + np.array((s * .0004, .0016, .0016)), (.0017, .0012, .0017)), 'mata_gelap')
        e2 = ec + np.array((s * .0017, .0012, .0013))
        for _ in range(6): e2 = e2 - m.normal(e2[None])[0] * m.sdf(e2[None])[0]
        m.cat(elips(e2, .00045), 'kilau')
    m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 0]) - .0011, np.abs(P[:, 1] - .0160) - .00035, .0348 - P[:, 2]]), (-.02, .0, .02), (.02, .03, .05)), 'hitam')
    m.perhalus = 2
    # ---- perut: benda putar analitik (mulus, cincin hitam tajam), dua ruas pada tulang perut dan perut2
    zr = [.0170, .0090, .0, -.0090, -.0180, -.0270, -.0360, -.0388]
    rv = [.0021, .0020, .0018, .0017, .0016, .0015, .0012, .0004]
    r_z = lambda z: float(np.interp(-z, [-q for q in zr], rv))
    cincin = [.0125, .0078, .0031, -.0016, -.0063, -.0110, -.0157, -.0204, -.0251, -.0298, -.0345]
    def ruas(z_awal, z_akhir, titik_a, titik_b, band, tebal=0.0):
        pa = np.array(titik_a, float); pb = np.array(titik_b, float); d = pb - pa; L = np.linalg.norm(d); w = d / L
        h_dari = lambda z: z_awal - z                      # jarak sepanjang sumbu (kemiringan sumbu sangat kecil)
        pts = [(0.0, 0.0, band[0][2])]
        for (za, zb, bh) in band:
            pts.append((r_z(za) + (tebal if bh == 'hitam' else 0), h_dari(za), bh))
        pts.append((r_z(band[-1][1]) + (tebal if band[-1][2] == 'hitam' else 0), h_dari(band[-1][1]), band[-1][2]))
        pts.append((0.0, h_dari(band[-1][1]), band[-1][2]))
        # bahan titik i berlaku untuk segmen i -> i+1: titik pertama (tutup alas) memakai bahan band pertama
        return Bubut(BAHAN, pts, c=pa, sumbu=w, sisi=36)
    lebar = .00045
    # ruas depan (tulang perut): dari dada sampai cincin sendi
    band = [(.0170, .0131, 'hijau')]
    z = .0131
    for zc in [c_ for c_ in cincin if c_ > -.0106]:
        band += [(z, zc + lebar, 'biru'), (zc + lebar, zc - lebar, 'hitam')]; z = zc - lebar
    band += [(z, -.0110, 'biru')]
    pA = ruas(.0170, -.0110, (0, .0152, .0170), (0, .01465, -.0110), band)
    # ruas belakang (tulang perut2): mulai dengan kerah hitam yang menutup sendi, sampai ujung
    z0 = -.0110 + .0008
    bandB = [(z0, -.0110 - lebar, 'hitam')]
    z = -.0110 - lebar
    for zc in [c_ for c_ in cincin if c_ < -.0120]:
        bandB += [(z, zc + lebar, 'biru'), (zc + lebar, zc - lebar, 'hitam')]; z = zc - lebar
    bandB += [(z, -.0345 - lebar - .0015, 'biru'), (-.0345 - lebar - .0015, -.0388, 'hitam')]
    pB = ruas(z0, -.0388, (0, .01465 + (.0008 / .0275) * .00175, z0), (0, .0129, -.0388), bandB, tebal=.00006)
    m.pasang(pA, 'perut'); m.pasang(pB, 'perut2')
    # ---- 6 kaki ramping (bagian kaku di dada): paha keluar-turun, betis menjejak
    for s in (-1, 1):
        kk = halus_kecil(Bagian(BAHAN, res=.0001, segitiga=1300)); kk.perhalus = 0
        for z0, dz in ((.0292, .0062), (.0246, .0005), (.0200, -.0058)):
            a = np.array((s * .0016, .0112, z0)); b = np.array((s * .0058, .0078, z0 + dz * .45)); c = np.array((s * .0078, .0006, z0 + dz))
            kk.tambah(tabung_jalur([a, b], .00046), None, 'hitam', k=.00012)
            kk.tambah(kapsul(b, c, .00044, .00032), None, 'hitam', k=.00012)
        m.pasang(kk, 'kaki_kiri' if s > 0 else 'kaki_kanan')
    # ---- sayap (bagian kaku bertulang sendiri)
    for sn, s in SISI.items():
        m.pasang(sayap_datar(s, Z_DEPAN, Y_DEPAN, TEPI_DEPAN, True), 'sayap_depan_' + sn)
        m.pasang(sayap_datar(s, Z_BELAKANG, Y_BELAKANG, TEPI_BELAKANG, False), 'sayap_belakang_' + sn)
    return m


# ---- klip
def sayap_pose(u_dep, u_bel, twist_dep=0.0, twist_bel=0.0, sapu_dep=0.0, sapu_bel=0.0):
    o = {}
    for sn, s in SISI.items():
        o['sayap_depan_' + sn] = (twist_dep, -s * sapu_dep, s * u_dep)
        o['sayap_belakang_' + sn] = (twist_bel, -s * sapu_bel, s * u_bel)
    return o

def hinggap(t, D=3.6):
    toleh = kunci(t, [(0, 0), (.7, 0), (1.2, .3), (1.9, .3), (2.5, -.25), (3.0, -.25), (D, 0)], loop=D)
    getar = .02 * gel(t, D / 6, 1, 0) * np.clip(gel(t, D, 1, 1.0) * 3, 0, 1)
    o = sayap_pose(-.1 + .03 * gel(t, D) + getar, -.14 + .03 * gel(t, D, 1, .6) - getar, sapu_dep=.1, sapu_bel=-.05)
    o['kepala'] = (.04 * gel(t, D, 1, .7), toleh, .02 * toleh)
    o['perut'] = (.035 * gel(t, D, 2, .2) + .02, 0, .02 * gel(t, D, 1, .5))
    o['perut2'] = (.03 * gel(t, D, 2, .6) + .02, 0, .04 * gel(t, D, 1, 1.1))
    o['badan'] = (.012 * gel(t, D), 0, 0)
    return gabung(o)

def terbang(t, D=.45):
    ph = 2 * np.pi * 3 * t / D                      # 3 kepak per 0,45 detik; sayap depan & belakang bergantian
    o = sayap_pose(.1 + .62 * np.sin(ph), .1 + .62 * np.sin(ph + np.pi * .85),
                   twist_dep=.22 * np.cos(ph), twist_bel=.22 * np.cos(ph + np.pi * .85),
                   sapu_dep=.1 * np.cos(ph), sapu_bel=.1 * np.cos(ph + np.pi * .85))
    o['akar'] = (0, 0, 0, 0, .05 + .004 * np.sin(2 * np.pi * t / D * 3 + 1.2) + .003 * np.sin(2 * np.pi * t / D), 0)
    o['badan'] = (-.16 + .02 * np.sin(ph + 1.0), 0, 0)
    o['perut'] = (.1 + .03 * np.sin(ph + .6), 0, .02 * np.sin(2 * np.pi * t / D))
    o['perut2'] = (.12 + .04 * np.sin(ph + 1.0), 0, .05 * np.sin(2 * np.pi * t / D + .8))
    o['kepala'] = (.1, .0, 0)
    for sn in SISI: o['kaki_' + sn] = (-.55 + .05 * np.sin(ph + .8), 0, 0)
    g = gabung(o); g['_bebas'] = True
    return g

def lepas_landas(t, D=3.4):
    amp = float(ss((t - .15) / .7) * ss((D - .35 - t) / .7))
    naik = float(ss((t - .55) / .9) * ss((D - 1.0 - t) / .95))
    ph = 2 * np.pi * 7.5 * t / 1.0                       # frekuensi kepak tetap (7,5 Hz), amplitudo naik-turun mulus
    dasar = hinggap(t * 3.6 / D)
    u1 = amp * (.14 + .62 * np.sin(ph)); u2 = amp * (.14 + .62 * np.sin(ph + np.pi * .85))
    ek = sayap_pose(u1, u2, twist_dep=amp * .22 * np.cos(ph), twist_bel=amp * .22 * np.cos(ph + np.pi * .85),
                    sapu_dep=amp * .1 * np.cos(ph), sapu_bel=amp * .1 * np.cos(ph + np.pi * .85))
    ek['akar'] = (0, 0, 0, 0, .07 * naik + .003 * np.sin(2 * np.pi * t / .9) * naik, 0)
    ek['badan'] = (-.16 * naik, 0, 0)
    ek['perut'] = (.1 * naik, 0, 0); ek['perut2'] = (.12 * naik, 0, 0); ek['kepala'] = (.1 * naik, 0, 0)
    for sn in SISI: ek['kaki_' + sn] = (-.55 * naik, 0, 0)
    ek = gabung(ek)
    kerja = {}
    # sayap: pose dasar hinggap dikurangi sesuai amplitudo (hindari penjumlahan ganda di awal & akhir)
    for k_, M in dasar.items(): kerja[k_] = M
    for k_, M in ek.items():
        kerja[k_] = kerja[k_] @ M if k_ in kerja else M
    return kerja

def klip(m):
    return [('Hinggap', 3.6, hinggap, True), ('Terbang', .45, terbang, True), ('Lepas Landas', 3.4, lepas_landas, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'capung.glb'), m, klip(m), res=.00013, segitiga=2600, fps=60,
                    info={'nama': 'Capung', 'versi': '2.0', 'kategori': 'hewan'}))
