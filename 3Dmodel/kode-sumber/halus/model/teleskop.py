"""Teleskop v2.0 (halus): teleskop bias (refraktor) putih-biru di atas tripod kayu berkaki alumunium.
Tripod kayu = satu permukaan mulus. Selongsong alumunium, sepatu karet, cincin kunci, baki, kepala tripod, garpu, tabung, tudung,
okuler dan kenop dibuat sebagai potongan bermaterial tunggal yang saling menutup, jadi batas warnanya selalu tajam (tanpa cat bergerigi).
Bagian bergerak kaku dengan poros/engsel yang terlihat: meja putar + garpu (azimut), tabung teleskop (elevasi, poros melewati
kedua lengan garpu), tudung embun yang meluncur, tabung fokus + okuler, dan dua kenop fokus.
Tulang: akar, azimut, elevasi, tudung, tabung_fokus, kenop_fokus.
Klip: Diam (menyapu langit pelan), Mengamati (putar + angkat tabung lalu fokus), Memanjangkan Tudung (tudung meluncur, kenop fokus diputar).
python3 teleskop.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(_d, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if os.path.isdir(_p): sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'kayu': mat('#b9783d', .65), 'logam': mat('#cfd5dc', .3, .6), 'abu': mat('#56606c', .65, 0), 'abu2': mat('#7d8895', .6, 0),
         'putih': mat('#f5f7fa', .35), 'biru': mat('#2a62c8', .4), 'hitam': mat('#23262d', .5), 'karet': mat('#2b2e34', .8),
         'kaca': mat('#6fb9f0', .1, .2), 'emas': mat('#e8b53b', .35, .5), 'garis': mat('#f2f4f6', .5)}

AZ = np.array((0, 1.06, 0))          # poros azimut (tegak)
PIV = np.array((0, 1.22, 0))         # poros elevasi (sumbu x)
TY = PIV[1] + .1                     # tinggi sumbu tabung di atas poros
PY = TY + .1                         # sumbu pencari bintang
ZF = -.3                             # letak poros kenop fokus (z)
RZ = np.stack([[1, 0, 0], [0, 0, 1], [0, 1, 0]], 1)     # torus mengelilingi sumbu z

def bag(bahan, res, tri):
    """Potongan bermaterial tunggal (tidak ada batas warna, jadi tidak ada cat yang bergerigi)."""
    b = Bagian(BAHAN, res=res, segitiga=tri); b.perhalus = 0; b._b = bahan; return b
def isi(b, bentuk, k=.004): b.tambah(bentuk, None, b._b, k=k)

def buat():
    m = Model('Teleskop', BAHAN); m.perhalus = 0
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('azimut', 'akar', tuple(AZ))
    m.tulang('elevasi', 'azimut', tuple(PIV))
    m.tulang('tudung', 'elevasi', (0, TY, .3))
    m.tulang('tabung_fokus', 'elevasi', (0, TY, -.34))
    m.tulang('kenop_fokus', 'elevasi', (0, TY, ZF))
    pasang = lambda b, t: m.pasang(b, t)
    # ================= TRIPOD (akar): tiga kaki kayu miring, dilebur mulus
    sudut = [np.pi / 2, np.pi / 2 + 2 * np.pi / 3, np.pi / 2 + 4 * np.pi / 3]
    R = .66; YB = .44
    def lp(a, y):
        u = np.array((np.cos(a), 0, np.sin(a))); t = (1.0 - y) / (1.0 - .025)
        return u * (.05 + (R - .05) * t) + (0, y, 0), .033 + (.021 - .033) * t
    for a in sudut:
        pa, ra = lp(a, 1.0); pb, rb = lp(a, .025)
        m.tambah(kapsul(pa, pb, ra, rb), 'akar', 'kayu', k=.03, lentur=.03)
    m.kurang(kotak((0, -.1, 0), (4, .2, 4), .001), k=.006)
    # selongsong alumunium bawah, sepatu karet, dan cincin kunci hitam
    sl = bag('logam', .004, 3600); sp = bag('karet', .003, 1500); kc = bag('hitam', .003, 1800)
    for a in sudut:
        p1, r1 = lp(a, .52); p2, r2 = lp(a, .03)
        isi(sl, kapsul(p1, p2, r1 + .002, r2 + .002), k=.002)
        p3, r3 = lp(a, .075); p4, r4 = lp(a, .012)
        isi(sp, kapsul(p3, p4, r3 + .0045, r4 + .0045), k=.002)
        for y in (.52, .8):
            q1, rq = lp(a, y + .012); q2, _ = lp(a, y - .012)
            isi(kc, kapsul(q1, q2, rq + .0045), k=.002)
    for b_ in (sl, sp): b_.kurang(kotak((0, -.1, 0), (4, .2, 4), .001), k=.002)
    pasang(sl, 'akar'); pasang(sp, 'akar'); pasang(kc, 'akar')
    # baki aksesori + lengan penyangga
    bk = bag('abu', .004, 2400)
    isi(bk, elips((0, YB, 0), (.22, .017, .22)), k=.02)
    for a in sudut:
        isi(bk, kapsul((0, YB, 0), lp(a, YB)[0], .015, .016), k=.02)
    pasang(bk, 'akar')
    # kepala tripod (tetap)
    kp = bag('abu2', .0025, 3000)
    isi(kp, silinder((0, .96, 0), (0, 1.075, 0), .118, .018), k=.02)
    pasang(kp, 'akar')
    kk = bag('hitam', .002, 900)
    isi(kk, kapsul((.1, 1.0, 0), (.17, 1.0, 0), .013, .011), k=.008)
    isi(kk, elips((.182, 1.0, 0), (.026, .024, .024)), k=.01)
    pasang(kk, 'akar')
    # ================= MEJA PUTAR + GARPU (azimut)
    az = bag('abu2', .002, 9500)
    isi(az, silinder((0, 1.077, 0), (0, 1.125, 0), .105, .012), k=.006)
    isi(az, silinder((0, 1.124, 0), (0, 1.15, 0), .082, .008), k=.006)
    for s in (-1, 1):
        isi(az, kotak((s * .105, 1.225, 0), (.034, .24, .1), .015), k=.012)
        isi(az, silinder((s * .118, PIV[1], 0), (s * .14, PIV[1], 0), .046, .01), k=.01)
    pasang(az, 'azimut')
    ac = bag('logam', .0015, 700)
    for s in (-1, 1): isi(ac, silinder((s * .139, PIV[1], 0), (s * .146, PIV[1], 0), .03, .004), k=.002)
    pasang(ac, 'azimut')
    at = bag('garis', .0009, 2400)                                                  # skala derajat: tonjolan kecil
    for i in range(24):
        a = 2 * np.pi * i / 24; u = np.array((np.sin(a), 0, np.cos(a))); tg = np.array((np.cos(a), 0, -np.sin(a)))
        isi(at, kotak(u * .1055 + (0, 1.114, 0), (.005, .016, .0045), .001, np.stack([tg, (0, 1, 0), u], 1)), k=.0005)
    pasang(at, 'azimut')
    # ================= TABUNG (elevasi)
    tb = bag('putih', .0035, 3000)
    isi(tb, silinder((0, TY, -.25), (0, TY, .5), .058, .018), k=.01)
    pasang(tb, 'elevasi')
    ab = bag('abu', .003, 4400)                                                    # sel lensa, rumah fokus, cincin penjepit, rel, pelana, dudukan pencari
    isi(ab, silinder((0, TY, .46), (0, TY, .5), .0625, .004), k=.004)
    isi(ab, silinder((0, TY, -.3), (0, TY, -.25), .05, .01), k=.008)
    isi(ab, silinder((0, TY, -.345), (0, TY, -.3), .04, .008), k=.008)
    for z in (.2, -.12):
        isi(ab, torus((0, TY, z), .062, .014, RZ), k=.008)
        isi(ab, kotak((0, TY - .068, z), (.034, .03, .05), .008), k=.01)
    isi(ab, kotak((0, TY - .082, .04), (.052, .026, .42), .01), k=.01)
    isi(ab, kotak((0, PIV[1] - .005, .04), (.075, .1, .17), .02), k=.015)
    for z in (.13, .0):
        isi(ab, kapsul((0, TY + .035, z), (0, PY - .01, z), .0085), k=.008)
        isi(ab, torus((0, PY, z), .021, .006, RZ), k=.005)
    pasang(ab, 'elevasi')
    bi = bag('biru', .0025, 3400)                                                   # pita biru + badan pencari
    for (z0, z1) in ((.3, .4), (-.2, -.15)): isi(bi, silinder((0, TY, z0), (0, TY, z1), .0605, .003), k=.001)
    bi.kurang(silinder((0, TY, -1), (0, TY, 1), .0535, .0005), k=.001)
    isi(bi, kapsul((0, PY, .2), (0, PY, -.05), .021, .017), k=.008)
    pasang(bi, 'elevasi')
    em = bag('emas', .0015, 1600)
    for (z0, z1) in ((.425, .435), (-.09, -.08)): isi(em, silinder((0, TY, z0), (0, TY, z1), .0615, .002), k=.001)
    em.kurang(silinder((0, TY, -1), (0, TY, 1), .054, .0005), k=.001)
    pasang(em, 'elevasi')
    kc2 = bag('kaca', .0015, 900)
    isi(kc2, elips((0, TY, .497), (.052, .052, .012)), k=.002)
    isi(kc2, elips((0, PY, .236), (.019, .019, .006)), k=.002)
    pasang(kc2, 'elevasi')
    hk = bag('hitam', .0012, 3400)                                                 # kenop pengunci poros
    for s in (-1, 1):
        isi(hk, silinder((s * .148, PIV[1], 0), (s * .182, PIV[1], 0), .032, .008), k=.006)
        for j in range(10):
            a = 2 * np.pi * j / 10; u = np.array((0, np.cos(a), np.sin(a)))
            isi(hk, kapsul(PIV + (s * .152, 0, 0) + u * .032, PIV + (s * .178, 0, 0) + u * .032, .0048), k=.004)
    pasang(hk, 'elevasi')
    pk = bag('hitam', .0018, 1500)
    isi(pk, silinder((0, PY, .2), (0, PY, .235), .027, .008), k=.006)
    isi(pk, silinder((0, PY, -.05), (0, PY, -.085), .012, .004), k=.004)
    pasang(pk, 'elevasi')
    lg = bag('logam', .0015, 1200)                                                 # poros elevasi + tutup ujung
    isi(lg, silinder((-.15, PIV[1], 0), (.15, PIV[1], 0), .02, .006), k=.006)
    for s in (-1, 1): isi(lg, silinder((s * .182, PIV[1], 0), (s * .19, PIV[1], 0), .016, .003), k=.004)
    pasang(lg, 'elevasi')
    # ================= TUDUNG EMBUN (cincin berongga, meluncur)
    t1 = bag('biru', .002, 3600)
    isi(t1, silinder((0, TY, .3), (0, TY, .54), .0735, .006), k=.003)
    t1.kurang(silinder((0, TY, .28), (0, TY, .56), .0625, .0005), k=.001)
    pasang(t1, 'tudung')
    t3 = bag('putih', .0015, 1600)
    isi(t3, silinder((0, TY, .508), (0, TY, .524), .0757, .002), k=.001)
    t3.kurang(silinder((0, TY, .4), (0, TY, .6), .0695, .0005), k=.001)
    pasang(t3, 'tudung')
    t4 = bag('emas', .0015, 1400)
    isi(t4, silinder((0, TY, .33), (0, TY, .34), .0757, .002), k=.001)
    t4.kurang(silinder((0, TY, .2), (0, TY, .6), .0695, .0005), k=.001)
    pasang(t4, 'tudung')
    # ================= TABUNG FOKUS + diagonal bintang + okuler
    f1 = bag('logam', .0016, 1200)
    isi(f1, silinder((0, TY, -.46), (0, TY, -.32), .024, .004), k=.003)
    isi(f1, silinder((0, TY - .09, -.49), (0, TY - .075, -.49), .0215, .003), k=.003)
    pasang(f1, 'tabung_fokus')
    f2 = bag('hitam', .0016, 2000)
    isi(f2, silinder((0, TY, -.52), (0, TY, -.46), .03, .006), k=.004)
    isi(f2, silinder((0, TY - .13, -.49), (0, TY - .02, -.49), .019, .004), k=.004)
    pasang(f2, 'tabung_fokus')
    f3 = bag('karet', .0015, 700)
    isi(f3, silinder((0, TY - .155, -.49), (0, TY - .125, -.49), .025, .008), k=.004)
    pasang(f3, 'tabung_fokus')
    # ================= DUA KENOP FOKUS
    k1 = bag('hitam', .0012, 3200)
    for s in (-1, 1):
        isi(k1, silinder((s * .044, TY, ZF), (s * .068, TY, ZF), .027, .007), k=.004)
        for j in range(10):
            a = 2 * np.pi * j / 10; u = np.array((0, np.cos(a), np.sin(a)))
            isi(k1, kapsul((s * .048, TY, ZF) + u * .0275, (s * .066, TY, ZF) + u * .0275, .0044), k=.004)
    pasang(k1, 'kenop_fokus')
    k2 = bag('logam', .0012, 900)
    isi(k2, silinder((-.075, TY, ZF), (.075, TY, ZF), .0075, .003), k=.003)
    for s in (-1, 1): isi(k2, silinder((s * .068, TY, ZF), (s * .077, TY, ZF), .0135, .003), k=.003)
    pasang(k2, 'kenop_fokus')
    k3 = bag('emas', .0007, 300)
    for s in (-1, 1): isi(k3, silinder((s * .0765, TY + .0045, ZF + .006), (s * .0785, TY + .0045, ZF + .006), .0028, .001), k=.0005)
    pasang(k3, 'kenop_fokus')
    return m


# ---------------------------------------------------------------- klip
EL0 = -.5          # tabung terangkat sekitar 29 derajat

def pose(az=0.0, el=0.0, tud=0.0, tab=0.0, kn=0.0):
    return gabung({'azimut': (0, az, 0), 'elevasi': (EL0 + el, 0, 0), 'tudung': (0, 0, 0, 0, 0, tud),
                   'tabung_fokus': (0, 0, 0, 0, 0, tab), 'kenop_fokus': (kn, 0, 0)})

def klip(m):
    D0 = 6.0
    def diam(t):      # menyapu langit pelan, sambungan loop mulus
        return pose(.12 * gel(t, D0), .035 * gel(t, D0))
    D1 = 8.0
    def amati(t):     # putar ke arah bintang, angkat tabung, fokus lalu kembali
        az = kunci(t, [(0, 0), (1.0, 0), (3.1, .95), (5.3, .95), (7.2, 0), (D1, 0)])
        el = kunci(t, [(0, 0), (1.0, 0), (3.1, -.32), (4.0, -.34), (4.6, -.30), (5.3, -.32), (7.2, 0), (D1, 0)])
        kn = kunci(t, [(0, 0), (3.4, 0), (4.1, 2 * np.pi * .8), (4.9, 2 * np.pi * .8), (5.6, 0), (D1, 0)])
        return pose(az, el, 0.0, -.012 * kn / (2 * np.pi), kn)
    D2 = 6.0
    def tudung(t):    # tudung meluncur keluar, kenop fokus diputar, lalu kembali
        td = kunci(t, [(0, 0), (.7, 0), (2.0, .14), (3.6, .14), (4.9, 0), (D2, 0)])
        kn = kunci(t, [(0, 0), (2.2, 0), (3.1, 2 * np.pi), (3.9, 2 * np.pi), (4.9, 0), (D2, 0)])
        return pose(0.0, 0.0, td, -.012 * kn / (2 * np.pi), kn)
    return [('Diam', D0, diam, True), ('Mengamati', D1, amati, False), ('Memanjangkan Tudung', D2, tudung, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'teleskop.glb'), m, klip(m), res=.006, segitiga=4500, fps=30,
                    info={'nama': 'Teleskop', 'versi': '2.0', 'kategori': 'benda'}))
