"""Prahara v2.0 (halus): robot raksasa berzirah (game Defense Earth), tinggi +-3,4 m. Zirah gunmetal dengan panel
abu terang dan toska, lampu laser merah muda; kepala kubah dengan visor menyala dan sirip toska; bahu bola besar
dengan cincin toska dan meriam di atasnya; lengan bawah & kepalan besar; tulang kering toska; kaki trapesium gelap.
Badan + pinggul = SATU permukaan halus berbobot lentur (pinggang melengkung); lampu, visor, garis panel = cat.
Anggota tubuh = Bagian kaku halus pada tulangnya, dengan bola sendi gelap penutup di pinggul, lutut, mata kaki,
siku dan pergelangan (tidak bercelah, tidak tampak patah); sendi bahu tersembunyi di dalam bola bahu.
Tulang (sama dengan model lama, 18): akar, pinggul, paha/betis/kaki x kanan/kiri, badan, kepala,
bahu/lengan_atas/lengan_bawah/tangan x kanan/kiri. Klip (nama sama dengan model lama): Diam, Jalan, Pukul, Tembak.
python3 prahara.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from manusia_halus import pose_jalan

BAHAN = {'armor_gunmetal': mat('#8594a3', .38, .45), 'armor_light': mat('#b0bfcf', .33, .45),
         'armor_dark': mat('#616e7c', .45, .45), 'armor_teal': mat('#45bfc6', .35, .5),
         'laser_emitter': mat('#ff8ff2', .4, 0, emis='#ff4fe6')}
GM, LT, DK, TL, LS = 'armor_gunmetal', 'armor_light', 'armor_dark', 'armor_teal', 'laser_emitter'
SISI = (('kanan', -1), ('kiri', 1))

m = Model('Prahara', BAHAN); m.perhalus = 1
m.tulang('akar', None, (0, 0, 0))
m.tulang('pinggul', 'akar', (0, 1.45, 0))
J = {}
for sn, s in SISI:
    J['pangkal', sn] = np.array([s * .37, 1.45, 0]); J['lutut', sn] = np.array([s * .46, .93, .02])
    J['tumit', sn] = np.array([s * .54, .27, .06])
    m.tulang('paha_' + sn, 'pinggul', J['pangkal', sn])
    m.tulang('betis_' + sn, 'paha_' + sn, J['lutut', sn])
    m.tulang('kaki_' + sn, 'betis_' + sn, J['tumit', sn])
m.tulang('badan', 'pinggul', (0, 1.65, 0))
m.tulang('kepala', 'badan', (0, 2.7, .02))
for sn, s in SISI:
    J['bahu', sn] = np.array([s * .8, 2.45, 0]); J['sendi_bahu', sn] = np.array([s * 1.08, 2.28, 0])
    J['siku', sn] = np.array([s * 1.16, 1.58, 0]); J['gelang', sn] = np.array([s * 1.21, .98, .02])
    m.tulang('bahu_' + sn, 'badan', J['bahu', sn])
    m.tulang('lengan_atas_' + sn, 'bahu_' + sn, J['sendi_bahu', sn])
    m.tulang('lengan_bawah_' + sn, 'lengan_atas_' + sn, J['siku', sn])
    m.tulang('tangan_' + sn, 'lengan_bawah_' + sn, J['gelang', sn])


# ---------------------------------------------------------------- bentuk bantu
def trapesium(cx, cz, y0, y1, w0, w1, d0, d1, rad=.05):
    """Balok meruncing bersudut bulat: setengah lebar w, setengah tebal d berubah linear dari y0 ke y1."""
    h = y1 - y0; kx = (w1 - w0) / h; kz = (d1 - d0) / h
    cx_, cz_ = np.sqrt(1 + kx * kx), np.sqrt(1 + kz * kz)
    def fn(P):
        y = P[:, 1]; t = np.clip((y - y0) / h, 0, 1)
        w = w0 + (w1 - w0) * t; d = d0 + (d1 - d0) * t
        q = np.stack([(np.abs(P[:, 0] - cx) - w + rad) / cx_, np.abs(y - (y0 + y1) / 2) - h / 2 + rad,
                      (np.abs(P[:, 2] - cz) - d + rad) / cz_], 1)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - rad
    W, D = max(w0, w1), max(d0, d1)
    return Bentuk(fn, (cx - W, y0, cz - D), (cx + W, y1, cz + D))

def hex2d(a, b, r):
    """Jarak bertanda segi enam (jari-jari dalam r) pada bidang (a, b)."""
    kx, ky, kz = -.8660254, .5, .57735
    a, b = np.abs(a), np.abs(b)
    dt = np.minimum(kx * a + ky * b, 0)
    a = a - 2 * dt * kx; b = b - 2 * dt * ky
    a = a - np.clip(a, -kz * r, kz * r); b = b - r
    return np.hypot(a, b) * np.sign(b)

def hex_depan(c, r, z0):
    """Cat segi enam menghadap +Z di (c.x, c.y), hanya permukaan dengan z > z0."""
    return daerah(lambda P: np.maximum(hex2d(P[:, 0] - c[0], P[:, 1] - c[1], r), z0 - P[:, 2]),
                  (c[0] - r * 1.3, c[1] - r * 1.3, z0), (c[0] + r * 1.3, c[1] + r * 1.3, z0 + .5))

def hex_samping(c, r, s, x0):
    """Cat segi enam menghadap ke luar (sumbu X bertanda s) di (c.y, c.z), hanya bila s*x > x0."""
    return daerah(lambda P: np.maximum(hex2d(P[:, 2] - c[2], P[:, 1] - c[1], r), x0 - s * P[:, 0]),
                  (-3, c[1] - r * 1.3, c[2] - r * 1.3), (3, c[1] + r * 1.3, c[2] + r * 1.3))


# ---------------------------------------------------------------- badan + pinggul (satu permukaan lentur)
m.tambah(kotak((0, 1.46, 0), (.98, .34, .62), .12), 'pinggul', GM, k=.03, lentur=.08)
m.tambah(kotak((0, 1.45, .27), (.24, .22, .1), .035), 'pinggul', DK, k=.025, lentur=.06)        # pelindung depan
m.tambah(trapesium(0, 0, 1.62, 2.62, .34, .7, .3, .44, .1), 'badan', GM, k=.06, lentur=.12)     # dada meruncing
m.tambah(trapesium(0, -.01, 2.58, 2.8, .66, .4, .42, .28, .06), 'badan', GM, k=.04, lentur=.06)  # atap bahu
for s in (-1, 1):                                                                                 # dada terang
    m.tambah(elips((s * .3, 2.28, .38), (.25, .16, .12)), 'badan', LT, k=.035, lentur=.06, prioritas=.01)
m.tambah(kotak((0, 1.86, .33), (.56, .3, .12), .04), 'badan', TL, k=.03, lentur=.06, prioritas=.01)  # pelat perut
m.tambah(elips((0, 2.78, 0), (.2, .06, .18)), 'badan', DK, k=.03, lentur=.05)                    # kerah leher
# cat
m.tambah(kotak((0, 1.6, 0), (1.0, .075, .64), .035), 'pinggul', TL, k=.012, lentur=.06, prioritas=.015)  # sabuk toska
m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 0]) / .055 + np.abs(P[:, 1] - 2.25) / .1 - 1, .3 - P[:, 2]),
             (-.06, 2.14, .3), (.06, 2.36, .7)), LS)                                               # permata berlian
for s in (-1, 1):
    m.cat(hex_depan((s * .34, 2.3), .035, .4), LS)                                                 # lampu dada
m.cat(hex_depan((0, 1.68), .03, .3), LS)                                                           # lampu perut
m.cat(hex_depan((0, 1.45), .04, .3), LS)                                                           # lampu pinggul
m.kurang(kotak((0, -.2, 0), (9, .4, 9), .001), k=.001)


def bag(res=.008, seg=2500, ph=0, sm=None):
    b = Bagian(BAHAN, res=res, segitiga=seg); b.perhalus = ph
    if sm: b.perhalus = sm              # lebih banyak pemecahan di dekat cat (cat di bidang datar tetap rapi)
    return b

# ---------------------------------------------------------------- kepala
kp = bag(.006, 3500, 1)
kp.tambah(kapsul((0, 2.66, 0), (0, 2.82, .02), .12), None, DK, k=.02)                               # leher
kp.tambah(elips((0, 2.96, .03), (.245, .26, .25)), None, GM, k=.02)                                 # kubah
kp.tambah(elips((0, 2.79, .15), (.17, .1, .13)), None, DK, k=.05)                                   # topeng rahang
kp.tambah(kotak((0, 3.16, -.07), (.06, .16, .36), .025), None, TL, k=.03)                           # sirip
for s in (-1, 1):
    kp.tambah(silinder((s * .2, 2.93, .02), (s * .262, 2.93, .02), .085, .015), None, TL, k=.02)     # telinga
kp.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 1] - (2.935 + .22 * np.abs(P[:, 0]) - .03)) - .022,
                                           np.abs(P[:, 0]) - .175, .15 - P[:, 2]]), (-.2, 2.85, .15), (.2, 3.02, .4)), LS)  # visor
kp.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - 2.77) - .01, np.maximum(np.abs(P[:, 0]) - .08, .22 - P[:, 2])),
              (-.1, 2.74, .2), (.1, 2.8, .4)), GM)                                                  # kisi mulut
m.pasang(kp, 'kepala')

# ---------------------------------------------------------------- bahu + meriam (tulang bahu, diam)
for sn, s in SISI:
    C = np.array([s * .98, 2.57, 0])
    bh = bag(.008, 3800, 1)
    bh.tambah(elips(C, (.5, .5, .5)), None, GM, k=.02)
    bh.tambah(torus(C + (0, -.15, 0), .485, .04, rotz(s * .12)), None, TL, k=.015)                 # cincin
    bh.tambah(kotak(C + (s * .07, .46, -.04), (.22, .12, .24), .04), None, TL, k=.04)              # dudukan meriam
    a, b = C + (s * .08, .46, -.03), C + (s * .24, .8, .1)
    bh.tambah(silinder(a, b, .062, .02), None, DK, k=.02)                                          # laras
    u = (b - a) / np.linalg.norm(b - a)
    bh.tambah(silinder(b - u * .1, b + u * .01, .085, .02), None, DK, k=.015)                       # moncong
    bh.tambah(silinder(b - u * .02, b + u * .012, .052, .01), None, LS, k=0)                         # pemancar (rata dengan moncong)
    bh.tambah(kotak(C + (s * .05, .36, -.38), (.05, .2, .22), .02), None, TL, k=.05)                # sirip belakang
    m.pasang(bh, 'bahu_' + sn)

# ---------------------------------------------------------------- lengan
for sn, s in SISI:
    sb, sk, gl = J['sendi_bahu', sn], J['siku', sn], J['gelang', sn]
    la = bag(.007, 2400, 1)
    la.tambah(elips(sb + (0, -.12, 0), (.28, .28, .28)), None, GM, k=.02)                          # bola lengan atas
    la.tambah(kotak((s * 1.09, 1.92, 0), (.5, .52, .5), .13), None, GM, k=.05)
    la.tambah(kotak((s * 1.1, 1.94, .2), (.38, .46, .14), .05), None, LT, k=.03)                    # pelat depan
    m.pasang(la, 'lengan_atas_' + sn)
    lb = bag(.007, 2400, 1, 2)
    lb.tambah(elips(sk, (.21, .21, .21)), None, DK, k=.01)                                         # bola siku
    lb.tambah(torus(sk + (s * .05, -.04, 0), .25, .045), None, TL, k=.02)                          # cincin siku
    lb.tambah(kotak((s * 1.22, 1.27, 0), (.6, .56, .62), .13), None, GM, k=.03)
    lb.tambah(kotak((s * 1.19, 1.27, .29), (.3, .44, .08), .025), None, TL, k=.02)                 # panel toska
    lb.tambah(kotak((s * 1.5, 1.29, 0), (.06, .44, .2), .02), None, DK, k=.02)                     # ventilasi luar
    for y in (1.15, 1.29, 1.43):
        lb.cat(hex_samping((0, y, 0), .045, s, 1.51), LS)
    m.pasang(lb, 'lengan_bawah_' + sn)
    tg = bag(.007, 3000, 1, 3)
    tg.tambah(elips(gl, (.17, .17, .17)), None, DK, k=.01)                                         # pergelangan
    tg.tambah(kotak((s * 1.23, .74, .02), (.62, .46, .6), .14), None, GM, k=.03)                    # kepalan
    tg.tambah(kotak((s * 1.23, .84, .29), (.46, .11, .08), .025), None, LT, k=.02)                 # buku jari
    tg.cat(hex_samping((0, .74, .02), .045, s, 1.52), LS)
    m.pasang(tg, 'tangan_' + sn)

# ---------------------------------------------------------------- kaki
for sn, s in SISI:
    pk, lt, tm = J['pangkal', sn], J['lutut', sn], J['tumit', sn]
    pa = bag(.007, 2200, 1)
    pa.tambah(elips(pk, (.23, .23, .23)), None, DK, k=.01)                                         # sendi pinggul
    pa.tambah(kotak((s * .4, 1.19, 0), (.48, .46, .5), .13), None, GM, k=.04)
    m.pasang(pa, 'paha_' + sn)
    be = bag(.007, 2300, 1, 2)
    be.tambah(elips(lt, (.2, .2, .2)), None, DK, k=.01)                                            # bola lutut
    be.tambah(trapesium(s * .5, .06, .3, .86, .25, .21, .27, .23, .1), None, TL, k=.04)           # tulang kering
    be.tambah(kotak((s * .47, .93, .25), (.22, .2, .1), .035), None, DK, k=.03)                   # tempurung lutut
    be.cat(hex_depan((s * .47, .93), .04, .28), LS)
    m.pasang(be, 'betis_' + sn)
    kk = bag(.006, 2300, 1)
    kk.tambah(elips(tm, (.15, .15, .15)), None, DK, k=.01)                                         # mata kaki
    kk.tambah(trapesium(s * .56, .12, 0, .24, .3, .21, .41, .3, .04), None, DK, k=.03)
    kk.tambah(kotak((s * .56, .19, .12), (.5, .045, .74), .02), None, TL, k=.004, prioritas=.004)    # lis toska
    m.pasang(kk, 'kaki_' + sn)


# ---------------------------------------------------------------- klip
def pose_diam(t, D=2.4):
    o = {'akar': (0, 0, 0, 0, .02 * gel(t, D, 1), 0),
         'badan': (-.015 * gel(t, D, 1, .4), .02 * gel(t, D, 1, 1.2), 0),
         'kepala': (-.03 * gel(t, D, 1), .05 * gel(t, D, 1), 0)}
    for sn, s in SISI:
        o['lengan_atas_' + sn] = (-.15 - .03 * gel(t, D, 1, s * .3), 0, s * .12)
        o['lengan_bawah_' + sn] = (-.25 - .02 * gel(t, D, 1, s * .3 - .6), 0, 0)
    return o

def diam(D=2.4):
    return ('Diam', D, lambda t: gabung(pose_diam(t, D)), True)

def jalan(D=1.2):
    def fn(t):
        o = pose_jalan(t, D, A=.42)
        ph0 = 2 * np.pi * t / D
        o['pinggul'] = (0, .06 * np.sin(ph0), .02 * np.cos(2 * ph0))
        o['badan'] = (.04 + .01 * np.cos(2 * ph0), -.08 * np.sin(ph0), 0)
        o['kepala'] = (.01 * np.cos(2 * ph0 + .5), .05 * np.sin(ph0), 0)
        for sn, s in SISI:
            ph = ph0 + (0 if sn == 'kanan' else np.pi)
            o.pop('bahu_' + sn, None); o.pop('tangan_' + sn, None)
            o['lengan_atas_' + sn] = (-.1 + .45 * np.sin(ph - .25), 0, s * .12)
            o['lengan_bawah_' + sn] = (-.35 - .15 * np.sin(ph - .6), 0, 0)
        return gabung(o)
    return ('Jalan', D, fn, True)

AX = {'rx': 0, 'ry': 1, 'rz': 2, 'dx': 3, 'dy': 4, 'dz': 5}

def pukul(D=1.2):
    """Ancang-ancang menarik tinju kanan ke belakang, meninju lurus ke depan sambil memutar badan, lalu kembali."""
    K = lambda *v: [(D * a, b) for a, b in v]
    kunci_tulang = {
        'lengan_atas_kanan': {'rx': K((0, 0), (.2, .45), (.29, .38), (.47, -1.4), (.63, -1.4), (.83, -.6), (1, 0))},
        'lengan_bawah_kanan': {'rx': K((0, 0), (.2, -.95), (.29, -.9), (.47, .25), (.63, .25), (.83, .1), (1, 0))},
        'lengan_atas_kiri': {'rx': K((0, 0), (.22, -.45), (.8, -.45), (1, 0))},
        'lengan_bawah_kiri': {'rx': K((0, 0), (.22, -.95), (.8, -.95), (1, 0))},
        'badan': {'ry': K((0, 0), (.2, -.2), (.29, -.16), (.47, .35), (.63, .35), (.83, .15), (1, 0))},
        'paha_kanan': {'rx': K((0, 0), (.25, .2), (.75, .2), (1, 0))},
        'kaki_kanan': {'rx': K((0, 0), (.25, -.2), (.75, -.2), (1, 0))},
        'paha_kiri': {'rx': K((0, 0), (.25, -.3), (.75, -.3), (1, 0))},
        'betis_kiri': {'rx': K((0, 0), (.25, .1), (.75, .1), (1, 0))},
        'kaki_kiri': {'rx': K((0, 0), (.25, .2), (.75, .2), (1, 0))},
        'akar': {'dz': K((0, 0), (.3, .1), (.47, .15), (.63, .15), (.83, .06), (1, 0))},
    }
    def fn(t):
        o = pose_diam(t * 2.4 / D, 2.4); add = {}
        for b, curves in kunci_tulang.items():
            v = [0.0] * 6
            for a_, keys in curves.items(): v[AX[a_]] = kunci(t, keys)
            add[b] = tuple(v)
        return gabung(o, add)
    return ('Pukul', D, fn, False)

def tembak(D=1.6):
    """Kedua lengan terangkat ke samping-depan, kaki melebar, tiga kali hentakan tembakan laser, lalu kembali."""
    def fn(t):
        e = amplop(t, D, .45, .4)
        p = sum(np.exp(-((t - ti) / .045) ** 2) for ti in (.62, .86, 1.1))     # hentakan halus
        o = pose_diam(t * 2.4 / D, 2.4); add = {}
        add['badan'] = (-.12 * e + .035 * p, 0, 0)
        add['kepala'] = (-.15 * e, 0, 0)
        for sn, s in SISI:
            add['lengan_atas_' + sn] = (-.35 * e + .08 * p, 0, s * 1.0 * e)
            add['lengan_bawah_' + sn] = (.05 * e - .1 * p, 0, 0)
            add['paha_' + sn] = (0, 0, s * .12 * e)
            add['kaki_' + sn] = (0, 0, -s * .12 * e)
        return gabung(o, add)
    return ('Tembak', D, fn, False)


if __name__ == '__main__':
    out = os.path.join(sys.argv[1], 'prahara.glb')
    print(tulis_glb(out, m, [diam(), jalan(), pukul(), tembak()], res=.011, segitiga=8000,
                    ground=(['kaki_kanan', 'kaki_kiri'], .27),
                    info={'nama': 'Prahara', 'versi': '2.0', 'kategori': 'karakter'}))
