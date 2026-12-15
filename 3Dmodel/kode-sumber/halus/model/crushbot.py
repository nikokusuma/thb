"""Crush Bot v1.0 - model 3D robot tarung mini (desain asli) untuk game Crush Bot.
Dibuat dengan halus.py v2.0: bodi = satu permukaan halus (SDF dilebur), roda dan senjata = Bagian kaku
pada tulangnya masing-masing, semua lengkap dengan rangka tulang dan animasi.

BODI (bodi_<id>.glb), panjang +-0,9 m, menghadap +Z, roda di tanah (y = 0):
  Tulang: akar > badan > soket_senjata, antena;  akar > roda_depan_kanan/kiri, roda_belakang_kanan/kiri
  Klip  : Diam, Maju, Mundur, Belok_Kiri, Belok_Kanan, Kena, Menang
  Bahan yang diwarnai ulang di game: cat (warna utama), cat2 (warna aksen), velg (warna ban), lampu (warna motor)
SENJATA (senjata_<id>.glb), titik pangkal (0,0,0) = posisi tulang soket_senjata (y = 0,16 m dari tanah):
  pendorong (pelat), baji (pelat_angkat), gergaji (cakram), palu (lengan_palu), capit (capit_kanan/kiri), bor (mata_bor)
  Klip  : Diam, Serang
Jalankan: python3 crushbot.py <folder_keluaran> [id ...]
Salinan di koleksi: senjata dinaikkan 0,16 m (tulang akar) supaya berdiri di lantai; di game titik pangkalnya = soket bodi.
Sumber asli ada di repo games, folder crushbot/kode-model/ (crushbot_model.py).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from halus import *

VERSI = '1.0'
SOKET_Y = 0.16          # tinggi soket senjata dari tanah (sama untuk semua bodi)
R_RODA = 0.13           # jari-jari ban
RODA_X = 0.355          # jarak pusat roda dari sumbu tengah
LEBAR_RODA = 0.09

def bahan_bodi():
    return {'cat': mat('#d8342c', .38, .1), 'cat2': mat('#f2c230', .4, .1), 'gelap': mat('#25272e', .6, .3),
            'logam': mat('#b9c0c8', .3, .8), 'ban': mat('#1d1d21', .85), 'velg': mat('#e8ecf0', .3, .6),
            'lampu': mat('#7ff6ff', .25, emis='#3fd8ea'), 'kaca': mat('#18212d', .12, .2)}

def bahan_senjata():
    return {'aksen': mat('#f2c230', .4, .1), 'gelap': mat('#25272e', .6, .3), 'logam': mat('#aeb6bf', .3, .85),
            'tajam': mat('#dfe5ea', .3, .8), 'nyala': mat('#ff8a2a', .3, emis='#ff6a10')}

# ---------------------------------------------------------------- bentuk bantu (profil samping ZY)
def sd_poli(Q, pts):
    v = np.asarray(pts, float); d = np.full(len(Q), np.inf); s = np.ones(len(Q)); j = len(v) - 1
    for i in range(len(v)):
        e = v[j] - v[i]; w = Q - v[i]
        h = np.clip((w @ e) / (e @ e), 0, 1); b = w - h[:, None] * e; d = np.minimum(d, (b * b).sum(1))
        c1 = Q[:, 1] >= v[i, 1]; c2 = Q[:, 1] < v[j, 1]; c3 = e[0] * w[:, 1] > e[1] * w[:, 0]
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3); s = np.where(flip, -s, s); j = i
    return s * np.sqrt(d)

def ciut(pts, r):
    v = np.asarray(pts, float); n = len(v); L = []
    for i in range(n):
        a, b = v[i], v[(i + 1) % n]; e = (b - a) / np.linalg.norm(b - a); L.append((a + np.array([-e[1], e[0]]) * r, e))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = L[i - 1], L[i]
        t = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1); out.append(p1 + d1 * t[0])
    return np.array(out)

def prisma(pts, hx, r, taper=0.0, y0=0.0):
    """Prisma membulat: profil ZY cembung (berlawanan jarum jam), lebar |x| <= hx - taper*(y-y0)."""
    inn = ciut(pts, r); P2 = np.asarray(pts, float)
    def fn(P):
        d2 = sd_poli(P[:, [2, 1]], inn)
        dx = np.abs(P[:, 0]) - (hx - taper * (P[:, 1] - y0) - r)
        q = np.stack([np.maximum(d2, 0), np.maximum(dx, 0)], 1)
        return np.linalg.norm(q, axis=1) + np.minimum(np.maximum(d2, dx), 0) - r
    return daerah(fn, (-hx - .05, P2[:, 1].min() - .05, P2[:, 0].min() - .05), (hx + .05, P2[:, 1].max() + .05, P2[:, 0].max() + .05))

def hex_garis(skala, lebar, y_min):
    """Cat garis heksagon (pola tempurung) dilihat dari atas, hanya di atas y_min."""
    r = np.array([1.0, 1.7320508]); h = r * .5; nrm = np.array([1, 1.7320508]) / 2.0
    def fn(P):
        p = P[:, [0, 2]] / skala
        a = np.mod(p, r) - h; b = np.mod(p - h, r) - h
        gv = np.where(((a * a).sum(1) < (b * b).sum(1))[:, None], a, b)
        q = np.abs(gv); c = np.maximum(q @ nrm, q[:, 0])
        return np.maximum(np.abs(c - .5) * skala - lebar, y_min - P[:, 1])
    return daerah(fn)

# ---------------------------------------------------------------- roda (Bagian kaku)
def buat_roda(B, sx, cz):
    b = Bagian(B, res=.0045, segitiga=1100); b.perhalus = 0
    c = np.array([sx * RODA_X, R_RODA, cz]); h = LEBAR_RODA / 2
    ax = lambda w0, w1: (c + (sx * w0, 0, 0), c + (sx * w1, 0, 0))
    b.tambah(silinder(*ax(-h, h), R_RODA, .03), None, 'ban', k=.003)
    b.tambah(silinder(*ax(-h + .012, h + .004), .082, .01), None, 'velg', k=.004)
    b.tambah(silinder(*ax(-h - .05, h + .014), .026, .008), None, 'logam', k=.004)     # poros masuk ke bodi
    for i in range(12):                                                               # alur ban (cat)
        a = 2 * np.pi * i / 12; u = np.array([0, np.cos(a), np.sin(a)])
        R = np.stack([(1, 0, 0), u, np.cross((1, 0, 0), u)], 1)
        b.cat(kotak(c + u * R_RODA, (LEBAR_RODA * .8, .03, .014), .004, R), 'gelap')
    for i in range(5):                                                                # lubang pelek (cat)
        a = 2 * np.pi * i / 5 + .3
        b.cat(elips(c + np.array([0, .052 * np.cos(a), .052 * np.sin(a)]), (.2, .017, .017)), 'gelap')
    return b

# ---------------------------------------------------------------- bodi
class Bodi:
    """Dasar semua bodi: rangka tulang, sasis bawah, dudukan soket, roda."""
    def __init__(s, nama, z_depan, z_roda=(.3, -.3), antena=None):
        s.B = bahan_bodi(); s.m = Model(nama, s.B); m = s.m
        s.z_depan = z_depan; s.z_roda = z_roda
        m.tulang('akar', None, (0, 0, 0))
        m.tulang('badan', 'akar', (0, .17, 0))
        m.tulang('soket_senjata', 'badan', (0, SOKET_Y, z_depan))
        s.antena = antena
        if antena is not None: m.tulang('antena', 'badan', antena)
        for sn, sx in (('kanan', -1), ('kiri', 1)):
            m.tulang('roda_depan_' + sn, 'akar', (sx * RODA_X, R_RODA, z_roda[0]))
            m.tulang('roda_belakang_' + sn, 'akar', (sx * RODA_X, R_RODA, z_roda[1]))

    def sasis(s, lebar=.56, z0=-.42, z1=None, tinggi=(.06, .16)):
        z1 = s.z_depan - .03 if z1 is None else z1
        s.m.tambah(kotak((0, sum(tinggi) / 2, (z0 + z1) / 2), (lebar, tinggi[1] - tinggi[0], z1 - z0), .035), 'badan', 'gelap', k=.02, lentur=.1)

    def soket(s):
        """Dudukan senjata: blok gelap di depan dengan baut (cat)."""
        z = s.z_depan
        s.m.tambah(kotak((0, SOKET_Y, z - .035), (.2, .11, .07), .02), 'badan', 'gelap', k=.02, lentur=.1)
        for x in (-.06, .06):
            for y in (SOKET_Y - .03, SOKET_Y + .03):
                s.m.cat(elips((x, y, z), (.012, .012, .02)), 'logam')

    def antena_bagian(s, panjang=.16):
        if s.antena is None: return
        a = np.array(s.antena)
        b = Bagian(s.B, res=.003, segitiga=700); b.perhalus = 0
        b.tambah(silinder(a - (0, .02, 0), a + (0, .015, 0), .02, .006), None, 'gelap', k=.004)
        b.tambah(kapsul(a, a + (0, panjang, -.03), .007), None, 'logam', k=.004)
        b.tambah(elips(a + (0, panjang + .012, -.032), .02), None, 'lampu', k=.004)
        s.m.pasang(b, 'antena')

    def roda(s):
        for sn, sx in (('kanan', -1), ('kiri', 1)):
            s.m.pasang(buat_roda(s.B, sx, s.z_roda[0]), 'roda_depan_' + sn)
            s.m.pasang(buat_roda(s.B, sx, s.z_roda[1]), 'roda_belakang_' + sn)

    def potong_bawah(s):
        s.m.kurang(kotak((0, -.2, 0), (2, .5, 2), .001), k=.004)    # rata di bawah (jarak tanah 6 cm)
        s.m.perhalus = 1


def bodi_kumbang():
    """Kumbang: tempurung bulat seimbang, garis sayap di punggung, bintik aksen, mata menyala."""
    b = Bodi('Bodi Kumbang', .44, antena=(0, .36, -.22)); m = b.m
    b.sasis()
    m.tambah(elips((0, .19, -.03), (.29, .17, .39)), 'badan', 'cat', k=.03, lentur=.1)
    m.tambah(elips((0, .2, .3), (.17, .1, .12)), 'badan', 'gelap', k=.04, lentur=.1)            # kepala
    b.soket()
    b.potong_bawah()
    m.cat(kotak((0, .3, -.06), (.016, .2, .8), .006), 'gelap')                                   # garis sayap
    for x, z, r in ((-.15, .05, .045), (.15, .05, .045), (-.16, -.2, .055), (.16, -.2, .055), (-.08, -.34, .035), (.08, -.34, .035)):
        m.cat(elips((x, .35, z), (r, .3, r)), 'cat2')
    for x in (-.075, .075):
        m.cat(elips((x, .24, .4), (.03, .022, .04)), 'lampu')
    b.antena_bagian(); b.roda()
    return b

def bodi_banteng():
    """Banteng: kotak tebal dan berat, tanduk bemper logam, visor menyala, baut di pelat."""
    b = Bodi('Bodi Banteng', .46, z_roda=(.29, -.31)); m = b.m
    b.sasis(lebar=.6)
    m.tambah(kotak((0, .15, -.01), (.6, .16, .86), .05), 'badan', 'cat', k=.02, lentur=.1)
    m.tambah(kotak((0, .28, -.07), (.46, .14, .56), .055), 'badan', 'cat', k=.03, lentur=.1)
    for sx in (-1, 1):                                                                          # tanduk bemper
        m.tambah(tabung_jalur([(sx * .2, .2, .36), (sx * .27, .24, .43), (sx * .3, .32, .45)], .028), 'badan', 'logam', k=.02, lentur=.05)
    b.soket()
    b.potong_bawah()
    m.cat(kotak((0, .3, .21), (.36, .045, .04), .015), 'lampu')                                    # visor
    m.cat(kotak((0, .23, -.05), (.62, .03, .9), .01), 'cat2')                                      # garis samping
    for x in (-.17, .17):
        for z in (-.3, .15):
            m.cat(elips((x, .35, z), (.013, .1, .013)), 'logam')                                   # baut atap
    b.roda()
    return b

def bodi_sriti():
    """Sriti: baji rendah dan ringan, sirip belakang, kokpit kaca, garis aksen."""
    b = Bodi('Bodi Sriti', .45, antena=None); m = b.m
    b.sasis(lebar=.52)
    prof = [(-.42, .07), (.44, .07), (.44, .12), (-.1, .30), (-.42, .30)]
    m.tambah(prisma(prof, .28, .04), 'badan', 'cat', k=.02, lentur=.1)
    m.tambah(elips((0, .3, -.2), (.12, .07, .16)), 'badan', 'kaca', k=.02, lentur=.1)           # kokpit
    for sx in (-1, 1):                                                                          # sirip
        m.tambah(kapsul((sx * .2, .3, -.32), (sx * .24, .42, -.4), .022, .012), 'badan', 'cat2', k=.03, lentur=.05)
    b.soket()
    b.potong_bawah()
    for sx in (-1, 1):
        m.cat(daerah(lambda P, sx=sx: np.maximum(np.abs(P[:, 0] - sx * .14) - .025, .14 - P[:, 1])), 'cat2')   # garis
        m.cat(elips((sx * .12, .13, .45), (.035, .02, .03)), 'lampu')
    b.roda()
    return b

def bodi_kura():
    """Kura: tempurung kubah dengan pola heksagon, rok pelindung tebal, kepala kecil."""
    b = Bodi('Bodi Kura', .45, antena=(0, .4, -.05)); m = b.m
    b.sasis()
    m.tambah(elips((0, .16, -.02), (.31, .22, .41)), 'badan', 'cat', k=.03, lentur=.1)
    m.tambah(elips((0, .12, -.02), (.33, .055, .43)), 'badan', 'gelap', k=.03, lentur=.1)       # rok pelindung
    m.tambah(elips((0, .16, .37), (.1, .075, .08)), 'badan', 'gelap', k=.04, lentur=.1)         # kepala
    b.soket()
    b.potong_bawah()
    m.cat(hex_garis(.13, .0075, .2), 'cat2')
    for x in (-.05, .05):
        m.cat(elips((x, .2, .44), (.02, .018, .03)), 'lampu')
    b.antena_bagian(.12); b.roda()
    return b

def bodi_petir():
    """Petir: bodi balap rendah, sayap belakang (spoiler), kanopi kaca, garis petir."""
    b = Bodi('Bodi Petir', .47, z_roda=(.31, -.29)); m = b.m
    b.sasis(lebar=.54)
    prof = [(-.44, .07), (.47, .07), (.47, .13), (.15, .21), (-.25, .26), (-.44, .26)]
    m.tambah(prisma(prof, .29, .04, .25, .07), 'badan', 'cat', k=.02, lentur=.1)
    m.tambah(elips((0, .26, -.06), (.11, .06, .17)), 'badan', 'kaca', k=.02, lentur=.1)         # kanopi
    for sx in (-1, 1):                                                                          # tiang spoiler
        m.tambah(kapsul((sx * .16, .25, -.36), (sx * .16, .35, -.4), .016), 'badan', 'gelap', k=.02, lentur=.05)
    m.tambah(kotak((0, .36, -.41), (.5, .024, .12), .01), 'badan', 'cat2', k=.02, lentur=.05)    # spoiler
    b.soket()
    b.potong_bawah()
    jalur = [(.0, .3, .45), (-.08, .3, .3), (.06, .3, .18), (-.06, .3, .02)]
    m.cat(tabung_jalur(jalur, .028), 'cat2')                                                     # garis petir
    for sx in (-1, 1):
        m.cat(elips((sx * .17, .11, .47), (.05, .02, .03)), 'lampu')
    b.roda()
    return b

BODI = {'kumbang': bodi_kumbang, 'banteng': bodi_banteng, 'sriti': bodi_sriti, 'kura': bodi_kura, 'petir': bodi_petir}

# ---------------------------------------------------------------- animasi bodi
RODA = ['roda_depan_kanan', 'roda_depan_kiri', 'roda_belakang_kanan', 'roda_belakang_kiri']

def getar(t, D, a=.004):
    return {'badan': (a * .4 * gel(t, D, 3, .7), 0, a * .5 * gel(t, D, 2, 1.3), 0, a * gel(t, D, 4), 0)}

def klip_bodi(ada_antena):
    def ant(t, D, a=.12):
        return {'antena': (a * gel(t, D, 1, .4), 0, a * .6 * gel(t, D, 1, 1.9))} if ada_antena else {}
    def diam(t, D=2.0): return gabung(getar(t, D), ant(t, D, .08))
    def jalan(arah):
        def f(t, D=1.0):
            o = {n: (arah * 2 * np.pi * 2 * t / D, 0, 0) for n in RODA}
            o['badan'] = (-arah * .03 + .006 * gel(t, D, 2), 0, .004 * gel(t, D, 1, .5), 0, .004 * gel(t, D, 4), 0)
            return gabung(o, ant(t, D, .15))
        return f
    def belok(arah):              # arah +1 = kiri (sisi +X maju lebih lambat): roda kiri mundur, roda kanan maju
        def f(t, D=1.0):
            o = {}
            for n in RODA:
                s = -1 if n.endswith('kiri') else 1
                o[n] = (arah * s * 2 * np.pi * 2 * t / D, 0, 0)
            o['badan'] = (0, 0, -arah * .04, 0, .004 * gel(t, D, 4), 0)
            return gabung(o, ant(t, D, .15))
        return f
    def kena(t, D=0.8):
        a = kunci(t, [(0, 0), (.08, 1), (.25, -.45), (.45, .18), (.62, -.05), (D, 0)])
        g = {'badan': (-.22 * a, .1 * a, .08 * a, 0, .02 * max(a, 0), -.05 * a)}
        return gabung(g, getar(t, D), ant(t, D, .1), {'antena': (.5 * a, 0, 0)} if ada_antena else {})
    def menang(t, D=1.6):
        loncat = kunci(t, [(0, 0), (.25, 0), (.45, .12), (.65, 0), (.8, 0), (1.0, .08), (1.2, 0), (D, 0)])
        putar = 2 * np.pi * ss((t - .2) / 1.1)              # seluruh robot berputar (akar), roda ikut
        o = {'akar': (0, putar, 0, 0, loncat, 0), 'badan': (-.15 * loncat / .12, 0, 0)}
        return gabung(o, ant(t, D, .2))
    return [('Diam', 2.0, diam, True), ('Maju', 1.0, jalan(1), True), ('Mundur', 1.0, jalan(-1), True),
            ('Belok_Kiri', 1.0, belok(1), True), ('Belok_Kanan', 1.0, belok(-1), True),
            ('Kena', 0.8, kena, False), ('Menang', 1.6, menang, False)]

# ---------------------------------------------------------------- senjata
G = -SOKET_Y              # tinggi tanah dalam koordinat senjata

def bag(B, res=.0035, seg=2500):
    b = Bagian(B, res=res, segitiga=seg); b.perhalus = 0; return b

def dudukan(m, lebar=.18):
    """Pelat belakang senjata yang menempel ke dudukan soket bodi."""
    m.tambah(kotak((0, 0, .02), (lebar, .1, .05), .018), 'akar', 'gelap', k=.01, lentur=.05)
    for x in (-.06, .06):
        m.cat(elips((x, .03, .046), (.011, .011, .012)), 'logam')
        m.cat(elips((x, -.03, .046), (.011, .011, .012)), 'logam')

def senjata_pendorong():
    B = bahan_senjata(); m = Model('Senjata Pendorong', B)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('pelat', 'akar', (0, -.02, .1))
    dudukan(m)
    for x in (-.11, .11):                                                       # selongsong piston
        m.tambah(silinder((x, -.02, .03), (x, -.02, .1), .026, .006), 'akar', 'gelap', k=.01, lentur=.05)
    p = bag(B, .0035, 3000)
    p.tambah(kotak((0, -.03, .145), (.52, .17, .05), .02), None, 'aksen', k=.008)
    p.tambah(kotak((0, G + .025, .17), (.5, .04, .03), .012), None, 'logam', k=.02)            # bibir bawah
    for x in (-.11, .11):
        p.tambah(silinder((x, -.02, .04), (x, -.02, .14), .016, .004), None, 'logam', k=.006)  # batang piston
    p.cat(kotak((0, .045, .17), (.54, .022, .04), .006), 'gelap')
    for x in (-.17, 0, .17):
        p.cat(elips((x, -.03, .17), (.03, .03, .02)), 'tajam')                                   # paku tumpul
    m.pasang(p, 'pelat')
    def diam(t, D=2.0): return gabung({'pelat': (0, 0, 0, 0, 0, .004 * gel(t, D))})
    def serang(t, D=.6):
        d = kunci(t, [(0, 0), (.08, .09), (.2, .09), (.45, 0), (D, 0)])
        return gabung({'pelat': (0, 0, 0, 0, 0, d)})
    return m, [('Diam', 2.0, diam, True), ('Serang', .6, serang, False)]

def senjata_baji():
    B = bahan_senjata(); m = Model('Senjata Baji', B)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('pelat_angkat', 'akar', (0, -.05, .05))
    dudukan(m)
    for x in (-.14, .14):                                                       # engsel
        m.tambah(kotak((x, -.04, .055), (.04, .06, .05), .012), 'akar', 'gelap', k=.01, lentur=.05)
    p = bag(B, .0035, 3000)
    prof = [(.03, -.07), (.34, G + .006), (.34, G + .022), (.05, -.025)]       # pelat miring sampai ke tanah
    p.tambah(prisma(prof, .26, .008), None, 'aksen', k=.006)
    p.tambah(silinder((-.12, -.05, .05), (.12, -.05, .05), .02, .005), None, 'logam', k=.01)   # poros engsel
    p.cat(daerah(lambda P: .3 - P[:, 2]), 'tajam')                              # ujung tajam
    for x in (-.12, 0, .12):
        p.cat(kapsul((x, -.05, .1), (x, G + .03, .26), .012), 'gelap')         # alur
    m.pasang(p, 'pelat_angkat')
    def diam(t, D=2.0): return gabung({'pelat_angkat': (.01 * gel(t, D), 0, 0)})
    def serang(t, D=.7):
        a = kunci(t, [(0, 0), (.1, -.95), (.28, -.95), (.55, 0), (D, 0)])
        return gabung({'pelat_angkat': (a, 0, 0)})
    return m, [('Diam', 2.0, diam, True), ('Serang', .7, serang, False)]

def senjata_gergaji():
    B = bahan_senjata(); m = Model('Senjata Gergaji', B)
    C = np.array([0, -.05, .23])
    m.tulang('akar', None, (0, 0, 0)); m.tulang('cakram', 'akar', tuple(C))
    dudukan(m)
    m.tambah(kotak((0, -.035, .1), (.09, .05, .16), .018), 'akar', 'gelap', k=.015, lentur=.05)   # lengan
    m.tambah(silinder(C + (0, .0, 0), C + (0, .045, 0), .04, .01), 'akar', 'gelap', k=.015, lentur=.05)  # rumah poros
    d = bag(B, .003, 3500)
    d.tambah(silinder(C - (0, .012, 0), C + (0, .012, 0), .165, .006), None, 'tajam', k=.004)
    for i in range(8):                                                          # gigi
        a = 2 * np.pi * i / 8; u = np.array([np.sin(a), 0, np.cos(a)]); v = np.array([np.cos(a), 0, -np.sin(a)])
        R = np.stack([v, (0, 1, 0), u], 1)
        d.tambah(kotak(C + u * .165 + v * .02, (.05, .02, .04), .008, R), None, 'logam', k=.01)
    d.tambah(silinder(C - (0, .02, 0), C + (0, .02, 0), .05, .008), None, 'aksen', k=.006)
    for i in range(4):
        a = 2 * np.pi * i / 4 + .4
        d.cat(elips(C + np.array([.1 * np.sin(a), 0, .1 * np.cos(a)]), (.025, .2, .025)), 'gelap')
    m.pasang(d, 'cakram')
    def diam(t, D=2.0): return gabung({'cakram': (0, 2 * np.pi * t / D, 0)})
    def serang(t, D=1.0): return gabung({'cakram': (0, 2 * np.pi * 6 * t / D, 0)})
    return m, [('Diam', 2.0, diam, True), ('Serang', 1.0, serang, True)]

def senjata_palu():
    B = bahan_senjata(); m = Model('Senjata Palu', B)
    H = np.array([0, .12, .03])
    m.tulang('akar', None, (0, 0, 0)); m.tulang('lengan_palu', 'akar', tuple(H))
    dudukan(m)
    m.tambah(kotak((0, .06, .04), (.07, .14, .06), .02), 'akar', 'gelap', k=.015, lentur=.05)      # tiang
    m.tambah(silinder(H - (.05, 0, 0), H + (.05, 0, 0), .03, .008), 'akar', 'logam', k=.01, lentur=.05)
    p = bag(B, .0035, 3500)
    kepala = H + np.array([0, .14, .17])
    p.tambah(kapsul(H, kepala, .024), None, 'gelap', k=.01)
    p.tambah(kotak(kepala, (.24, .13, .13), .03), None, 'logam', k=.012)                     # kepala palu
    for sx in (-1, 1):
        p.tambah(silinder(kepala + (sx * .1, 0, 0), kepala + (sx * .13, 0, 0), .07, .015), None, 'aksen', k=.01)  # muka pukul
    p.cat(kotak(kepala, (.07, .14, .14), .01), 'aksen')
    m.pasang(p, 'lengan_palu')
    def diam(t, D=2.0): return gabung({'lengan_palu': (-.03 + .03 * gel(t, D), 0, 0)})
    def serang(t, D=.8):
        a = kunci(t, [(0, 0), (.15, -.45), (.28, 1.15), (.42, 1.15), (.65, 0), (D, 0)])
        return gabung({'lengan_palu': (a, 0, 0)})
    return m, [('Diam', 2.0, diam, True), ('Serang', .8, serang, False)]

def senjata_capit():
    B = bahan_senjata(); m = Model('Senjata Capit', B)
    m.tulang('akar', None, (0, 0, 0))
    for sn, s in (('kanan', -1), ('kiri', 1)): m.tulang('capit_' + sn, 'akar', (s * .11, -.03, .06))
    dudukan(m, .26)
    m.tambah(kotak((0, -.03, .06), (.3, .06, .06), .02), 'akar', 'gelap', k=.012, lentur=.05)
    for sn, s in (('kanan', -1), ('kiri', 1)):
        c = bag(B, .003, 2500)
        J = np.array([s * .11, -.03, .06])
        c.tambah(silinder(J - (0, .035, 0), J + (0, .035, 0), .03, .008), None, 'logam', k=.008)
        jalur = [J, J + (s * .09, 0, .1), J + (s * .07, 0, .22), J + (-s * .03, 0, .28)]
        c.tambah(tabung_jalur(jalur, .024), None, 'aksen', k=.02)
        c.tambah(elips(J + (s * .09, 0, .12), (.035, .04, .06)), None, 'aksen', k=.03)          # punggung capit
        c.cat(elips(J + (-s * .03, 0, .28), .035), 'tajam')
        m.pasang(c, 'capit_' + sn)
    def diam(t, D=2.0):
        a = .04 * gel(t, D)
        return gabung({'capit_kanan': (0, -a, 0), 'capit_kiri': (0, a, 0)})
    def serang(t, D=.7):
        a = kunci(t, [(0, 0), (.1, -.25), (.25, .55), (.4, .55), (.6, 0), (D, 0)])
        return gabung({'capit_kanan': (0, a, 0), 'capit_kiri': (0, -a, 0)})
    return m, [('Diam', 2.0, diam, True), ('Serang', .7, serang, False)]

def senjata_bor():
    B = bahan_senjata(); m = Model('Senjata Bor', B)
    A = np.array([0, -.03, .09])
    m.tulang('akar', None, (0, 0, 0)); m.tulang('mata_bor', 'akar', tuple(A))
    dudukan(m)
    m.tambah(kapsul((0, -.03, .03), (0, -.03, .09), .065, .055), 'akar', 'gelap', k=.015, lentur=.05)
    b = bag(B, .003, 3000)
    b.tambah(kapsul(A + (0, 0, .015), A + (0, 0, .29), .06, .008), None, 'tajam', k=.006)
    b.tambah(silinder(A - (0, 0, .005), A + (0, 0, .03), .066, .01), None, 'aksen', k=.006)
    def ulir(P):                                                                # alur spiral (cat)
        q = P - A; ang = np.arctan2(q[:, 1], q[:, 0]); z = q[:, 2]
        return np.abs(np.mod(ang / (2 * np.pi) - z / .07, 1.0) - .5) * .07 - .026
    b.cat(daerah(ulir, A + (-.1, -.1, .04), A + (.1, .1, .3)), 'logam')
    m.pasang(b, 'mata_bor')
    def diam(t, D=2.0): return gabung({'mata_bor': (0, 0, 2 * np.pi * t / D)})
    def serang(t, D=1.0):
        maju = kunci(t, [(0, 0), (.15, .05), (.7, .05), (D, 0)])
        return gabung({'mata_bor': (0, 0, 2 * np.pi * 5 * t / D, 0, 0, maju)})
    return m, [('Diam', 2.0, diam, True), ('Serang', 1.0, serang, False)]

SENJATA = {'pendorong': senjata_pendorong, 'baji': senjata_baji, 'gergaji': senjata_gergaji,
           'palu': senjata_palu, 'capit': senjata_capit, 'bor': senjata_bor}

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    ids = sys.argv[2:] or (list(BODI) + list(SENJATA))
    for i in ids:
        if i in BODI:
            b = BODI[i]()
            print(i, tulis_glb(os.path.join(out, 'bodi_%s.glb' % i), b.m, klip_bodi(b.antena is not None), res=.008, segitiga=5000, fps=30,
                               info={'nama': b.m.nama, 'versi': VERSI, 'kategori': 'kendaraan', 'game': 'Crush Bot'}), flush=True)
        elif i in SENJATA:
            m, k = SENJATA[i]()
            print(i, tulis_glb(os.path.join(out, 'senjata_%s.glb' % i), m, k, res=.005, segitiga=1500, fps=30,
                               info={'nama': m.nama, 'versi': VERSI, 'kategori': 'benda', 'game': 'Crush Bot'}), flush=True)
