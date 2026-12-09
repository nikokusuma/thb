"""Botika v2.0 (halus): robot kecil toska-oranye (game Defense Earth). Kepala kotak membulat dengan layar wajah
(mata & mulut menyala = cat), telinga cakram oranye, antena dengan bola oranye; badan toska dengan panel dada krem
(lampu = cat); pinggang lentur gelap; lengan & kaki dari potongan kaku halus dengan bola sendi penutup di bahu,
siku, pergelangan, pinggul, lutut dan mata kaki (tidak bercelah, tidak tampak patah).
Badan + pinggang + pinggul = SATU permukaan halus berbobot lentur; anggota tubuh = Bagian kaku pada tulangnya.
Tulang (sama dengan model lama, 17): akar, pinggul, badan, kepala, antena, lengan_atas/lengan_bawah/tangan x kanan/kiri,
paha/betis/kaki x kanan/kiri. Klip (nama sama dengan model lama): Diam, Jalan, Lambai, Lompat.
python3 botika.py <folder_keluaran> [alamat.gltf]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from manusia_halus import pose_jalan

BAHAN = {'badan': mat('#19b5a8', .4), 'oranye': mat('#ff9a1f', .4), 'krem': mat('#fff2d1', .5),
         'sendi': mat('#30303f', .5, .2), 'layar': mat('#70f3ff', .25, emis='#2fb8c8'), 'kaca': mat('#141a24', .2)}
SISI = (('kanan', -1), ('kiri', 1))

m = Model('Botika', BAHAN)
m.tulang('akar', None, (0, 0, 0))
m.tulang('pinggul', 'akar', (0, .42, 0))
m.tulang('badan', 'pinggul', (0, .50, 0))
m.tulang('kepala', 'badan', (0, .82, 0))
m.tulang('antena', 'kepala', (0, 1.14, 0))
J = {}
for sn, s in SISI:
    J['bahu', sn] = np.array([s * .26, .74, 0]); J['siku', sn] = np.array([s * .28, .58, 0]); J['gelang', sn] = np.array([s * .29, .45, 0])
    m.tulang('lengan_atas_' + sn, 'badan', J['bahu', sn])
    m.tulang('lengan_bawah_' + sn, 'lengan_atas_' + sn, J['siku', sn])
    m.tulang('tangan_' + sn, 'lengan_bawah_' + sn, J['gelang', sn])
for sn, s in SISI:
    J['pangkal', sn] = np.array([s * .1, .40, 0]); J['lutut', sn] = np.array([s * .1, .24, 0]); J['tumit', sn] = np.array([s * .1, .09, 0])
    m.tulang('paha_' + sn, 'pinggul', J['pangkal', sn])
    m.tulang('betis_' + sn, 'paha_' + sn, J['lutut', sn])
    m.tulang('kaki_' + sn, 'betis_' + sn, J['tumit', sn])

# ---------------------------------------------------------------- badan (satu permukaan lentur)
m.tambah(kotak((0, .655, 0), (.45, .31, .31), .075), 'badan', 'badan', k=.02, lentur=.05)
m.tambah(elips((0, .505, 0), (.165, .05, .12)), 'pinggul', 'sendi', k=.03, lentur=.05)                # pinggang
m.tambah(kotak((0, .44, 0), (.3, .1, .22), .045), 'pinggul', 'sendi', k=.03, lentur=.04)              # pinggul
# panel dada krem + lampu (cat)
m.cat(kotak((0, .64, .16), (.25, .16, .06), .025), 'krem')
for x0, b in ((-.07, 'oranye'), (0, 'layar'), (.07, 'oranye')):
    m.cat(kotak((x0, .64, .16), (.038, .09, .07), .012), b)
m.perhalus = 1

def bag(res=.003, seg=2500, ph=0):
    b = Bagian(BAHAN, res=res, segitiga=seg); b.perhalus = ph; return b

# ---------------------------------------------------------------- kepala
kp = bag(.003, 10000, 1)
kp.tambah(kotak((0, 1.0, 0), (.47, .29, .35), .075), None, 'badan', k=.01)
kp.tambah(kapsul((0, .79, 0), (0, .88, 0), .042), None, 'sendi', k=.01)                                # leher
kp.tambah(elips((0, .82, 0), (.06, .04, .06)), None, 'sendi', k=.02)
kp.cat(kotak((0, 1.0, .17), (.37, .21, .06), .045), 'kaca')                                            # layar wajah
for s in (-1, 1):
    kp.cat(elips((s * .07, 1.025, .18), (.036, .046, .04)), 'layar')                                   # mata
kp.cat(kotak((0, .945, .18), (.08, .016, .05), .008), 'layar')                                          # mulut
for s in (-1, 1):                                                                                      # telinga cakram
    kp.tambah(silinder((s * .225, 1.0, 0), (s * .278, 1.0, 0), .062, .016), None, 'oranye', k=.012)
    kp.tambah(silinder((s * .27, 1.0, 0), (s * .292, 1.0, 0), .03, .008), None, 'sendi', k=.008)
m.pasang(kp, 'kepala')
an = bag(.0025, 1800)
an.tambah(kapsul((0, 1.12, 0), (0, 1.27, 0), .014), None, 'sendi', k=.005)
an.tambah(elips((0, 1.135, 0), (.035, .02, .035)), None, 'sendi', k=.01)
an.tambah(elips((0, 1.3, 0), (.045, .045, .045)), None, 'oranye', k=.01)
m.pasang(an, 'antena')

# ---------------------------------------------------------------- lengan
for sn, s in SISI:
    bh, sk, gl = J['bahu', sn], J['siku', sn], J['gelang', sn]
    la = bag(.003, 1400)
    la.tambah(elips(bh, (.07, .07, .07)), None, 'oranye', k=.01)                                       # bola bahu
    la.tambah(kapsul(bh, sk, .042, .038), None, 'sendi', k=.02)
    m.pasang(la, 'lengan_atas_' + sn)
    lb = bag(.003, 1800)
    lb.tambah(elips(sk, (.047, .047, .047)), None, 'sendi', k=.01)                                     # bola siku
    lb.tambah(kapsul(sk + (gl - sk) * .25, gl + (sk - gl) * .1, .058, .054), None, 'badan', k=.012)
    lb.tambah(torus(gl + (sk - gl) * .14, .053, .011, sumbu(sk - gl)), None, 'oranye', k=.006)          # cincin manset
    m.pasang(lb, 'lengan_bawah_' + sn)
    tg = bag(.003, 1400)
    tg.tambah(elips(gl + (0, -.045, 0), (.07, .07, .07)), None, 'oranye', k=.01)                        # tangan bola
    tg.tambah(kapsul(gl + (0, .01, 0), gl + (0, -.02, 0), .036), None, 'sendi', k=.012)                 # pergelangan
    m.pasang(tg, 'tangan_' + sn)

# ---------------------------------------------------------------- kaki
for sn, s in SISI:
    pk, lt, tm = J['pangkal', sn], J['lutut', sn], J['tumit', sn]
    pa = bag(.003, 1600)
    pa.tambah(elips(pk, (.055, .055, .055)), None, 'sendi', k=.01)
    pa.tambah(kapsul(pk, lt, .046, .042), None, 'sendi', k=.02)
    m.pasang(pa, 'paha_' + sn)
    be = bag(.003, 1800)
    be.tambah(elips(lt, (.052, .052, .052)), None, 'sendi', k=.01)                                     # bola lutut
    be.tambah(kapsul(lt + (0, -.035, 0), tm + (0, .03, 0), .066, .06), None, 'badan', k=.012)
    be.tambah(torus(lt + (0, -.05, 0), .062, .011), None, 'oranye', k=.006)
    m.pasang(be, 'betis_' + sn)
    kk = bag(.003, 1700)
    kk.tambah(elips(tm + (0, .005, -.005), (.042, .036, .042)), None, 'sendi', k=.01)                  # mata kaki
    kk.tambah(kotak((s * .1, .045, .04), (.15, .09, .23), .04), None, 'oranye', k=.01)
    kk.cat(daerah(lambda P: np.abs(P[:, 1] - .012) - .012), 'sendi')                                    # sol
    m.pasang(kk, 'kaki_' + sn)


# ---------------------------------------------------------------- klip
def antena(t, D, a=.12):
    return (a * .6 * gel(t, D, 2, .4), 0, a * gel(t, D, 1, 1.1))

def pose_diam(t, D=2.0):
    o = {'badan': (-.02 * gel(t, D), .04 * gel(t, D, 1, .8), 0), 'pinggul': (0, 0, .015 * gel(t, D, 1, .3)),
         'kepala': (.03 * gel(t, D, 1, .5), .1 * gel(t, D, 1, 1.4), .03 * gel(t, D, 1, 2.0)), 'antena': antena(t, D)}
    for sn, s in SISI:
        o['lengan_atas_' + sn] = (.04 * gel(t, D, 1, s * .6), 0, s * .1)
        o['lengan_bawah_' + sn] = (-.22 - .04 * gel(t, D, 1, s * .6 - .5), 0, 0)
        o['tangan_' + sn] = (0, s * .1 * gel(t, D, 1, 1), 0)
    return o

def diam(D=2.0):
    return ('Diam', D, lambda t: gabung(pose_diam(t, D)), True)

def jalan(D=1.0):
    def fn(t):
        o = pose_jalan(t, D, A=.45); ph0 = 2 * np.pi * t / D
        o['kepala'] = (.03 + .02 * np.cos(2 * ph0 + .5), .06 * np.sin(ph0), -.03 * np.sin(ph0))
        o['antena'] = (.12 * np.cos(2 * ph0 - .6), 0, .1 * np.sin(ph0 - .5))
        for sn, s in SISI:
            ph = ph0 + (0 if sn == 'kanan' else np.pi)
            o['lengan_atas_' + sn] = (.45 * np.sin(ph - .25), 0, s * .12)
            o['lengan_bawah_' + sn] = (-.3 - .25 * lembut_pos(-np.sin(ph - .6), .2), 0, 0)
            o['tangan_' + sn] = (.1 * np.sin(ph - .8), 0, 0)
        return gabung(o)
    return ('Jalan', D, fn, True)

def aksi(nama, D, kunci_tulang, masuk=.45, keluar=.55, D_dasar=2.0):
    ax = {'rx': 0, 'ry': 1, 'rz': 2, 'dx': 3, 'dy': 4, 'dz': 5}
    def fn(t):
        e = amplop(t, D, masuk, keluar); o = pose_diam(t * D_dasar / D, D_dasar)
        add = {}
        for b, curves in kunci_tulang.items():
            v = [0.0] * 6
            for a_, keys in curves.items(): v[ax[a_]] = e * kunci(t, keys)
            add[b] = tuple(v)
        return gabung(o, add)
    return (nama, D, fn, False)

def lambai(D=2.0):
    w = [(i * D / 10, (.35 if i % 2 else -.35) if 2 <= i <= 8 else 0) for i in range(11)]
    return aksi('Lambai', D, {
        'lengan_atas_kanan': {'rz': [(0, 0), (D * .25, -2.05), (D * .75, -2.05), (D, 0)], 'rx': [(0, 0), (D * .25, -.3), (D * .75, -.3), (D, 0)]},
        'lengan_bawah_kanan': {'rz': [(t, (-.25 + v) if 0 < t < D else 0) for t, v in w], 'rx': [(0, 0), (D * .25, .15), (D * .75, .15), (D, 0)]},
        'tangan_kanan': {'rz': [(t, v * .5) for t, v in w]},
        'kepala': {'rz': [(0, 0), (D * .3, -.12), (D * .7, -.12), (D, 0)], 'rx': [(0, 0), (D * .4, -.06), (D, 0)]},
        'badan': {'rz': [(0, 0), (D * .3, -.04), (D * .7, -.04), (D, 0)]},
        'antena': {'rz': [(0, 0), (D * .3, -.3), (D * .5, .25), (D * .7, -.2), (D, 0)]},
    })

def lompat(D=1.4, tinggi=.2):
    """Lompat di tempat (loop): jongkok -> melesat dengan tangan terbentang -> melayang -> mendarat lembut."""
    def fn(t):
        u = t / D
        jk = kunci(u, [(0, 0), (.24, 1), (.4, -.1), (.7, -.08), (.86, .7), (1.0, 0)])
        naik = tinggi * np.sin(np.pi * np.clip((u - .35) / .52, 0, 1)) ** 2
        a = ss(naik / tinggi)
        o = pose_diam(t * 2.0 / D, 2.0)
        o['badan'] = (.22 * max(jk, 0), 0, 0); o['kepala'] = (-.15 * max(jk, 0) - .08 * a, 0, 0)
        o['antena'] = (.5 * kunci(u, [(0, 0), (.25, -.3), (.45, .5), (.7, .2), (.9, -.35), (1, 0)]), 0, 0)
        o['pinggul'] = (0, 0, 0)
        for sn, s in SISI:
            o['paha_' + sn] = (-.85 * max(jk, 0) + .1 * min(jk, 0), 0, -s * .06 * a)
            o['betis_' + sn] = (1.5 * max(jk, 0) + .3 * a, 0, 0)
            o['kaki_' + sn] = (-.6 * max(jk, 0) + .25 * a, 0, s * .03 * a)
            sw = kunci(u, [(0, 0), (.22, .5), (.42, -.6), (.7, -.4), (.88, .25), (1.0, 0)])
            o['lengan_atas_' + sn] = (sw * (1 - a), 0, s * (.1 + 1.35 * a))
            o['lengan_bawah_' + sn] = (-.3 + .2 * a, 0, s * .2 * a)
        off = gabung(o); off['_angkat'] = float(naik)
        return off
    return ('Lompat', D, fn, True)


if __name__ == '__main__':
    out = os.path.join(sys.argv[1], 'botika.glb')
    print(tulis_glb(out, m, [diam(), jalan(), lambai(), lompat()], res=.006, segitiga=10000,
                    ground=(['kaki_kanan', 'kaki_kiri'], .09),
                    info={'nama': 'Botika', 'versi': '2.0', 'kategori': 'karakter'}))
    if len(sys.argv) > 2:
        glb_ke_gltf(out, sys.argv[2])
