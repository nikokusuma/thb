"""Crush Bot v1.1 - model 3D robot tarung mini (desain asli) untuk game Crush Bot.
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

VERSI = '1.1'
SOKET_Y = 0.16          # tinggi soket senjata dari tanah (sama untuk semua bodi)
R_RODA = 0.13           # jari-jari ban
RODA_X = 0.355          # jarak pusat roda dari sumbu tengah
LEBAR_RODA = 0.09

def bahan_bodi():
    return {'cat': mat('#d8342c', .38, .1), 'cat2': mat('#f2c230', .4, .1), 'gelap': mat('#25272e', .6, .3),
            'logam': mat('#b9c0c8', .3, .8), 'ban': mat('#1d1d21', .85), 'velg': mat('#e8ecf0', .3, .6),
            'lampu': mat('#7ff6ff', .25, emis='#3fd8ea'), 'kaca': mat('#18212d', .12, .2),
            'nyala': mat('#ffb340', .3, emis='#ff7a10')}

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

def klip_bodi(ada_antena, ekstra=None):
    """ekstra(nama_klip, t, D) -> kamus gabung(...) untuk tulang tambahan bodi (baling, kipas, kabin, bak, api ...)."""
    dasar = _klip_bodi_dasar(ada_antena)
    if not ekstra: return dasar
    def bungkus(nm, f, D):
        return lambda t, D=D: {**f(t, D), **ekstra(nm, t, D)}
    return [(nm, D, bungkus(nm, f, D), lp) for nm, D, f, lp in dasar]

def _klip_bodi_dasar(ada_antena):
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


# ================================================================ v1.1: 16 bodi baru + 4 senjata baru
TAU = 2 * np.pi

def kaku(B, res=.004, seg=2000):
    b = Bagian(B, res=res, segitiga=seg); b.perhalus = 0; return b

def bilah_radial(b, C, sumbu_putar, n, panjang, lebar, tebal, bahan, sudut0=0.0, miring=.35):
    """Bilah baling-baling/kipas di sekitar pusat C, berputar pada sumbu 'z' (bilah di bidang XY) atau 'y' (bidang XZ)."""
    for i in range(n):
        a = sudut0 + TAU * i / n
        if sumbu_putar == 'z':
            u = np.array([np.cos(a), np.sin(a), 0.]); v = np.array([-np.sin(a), np.cos(a), 0.]); w = np.array([0, 0, 1.])
        else:
            u = np.array([np.cos(a), 0., np.sin(a)]); v = np.array([-np.sin(a), 0., np.cos(a)]); w = np.array([0, 1., 0])
        R = np.stack([u, v * np.cos(miring) + w * np.sin(miring), -v * np.sin(miring) + w * np.cos(miring)], 1)
        b.tambah(kotak(C + u * panjang / 2, (panjang, lebar, tebal), min(tebal, lebar) * .45, R), None, bahan, k=.006)

def jendela(m, c, ukuran, rad=.012):
    m.cat(kotak(c, ukuran, rad), 'kaca')

def lampu_depan(m, z, y, x=.17, r=(.035, .022, .03)):
    for sx in (-1, 1): m.cat(elips((sx * x, y, z), r), 'lampu')

def lis_tapak(m, x_luar, z0, z1, langkah=.055):
    """Alur rantai tapak di sisi luar penutup roda (cat gelap)."""
    def fn(P):
        return np.maximum(np.abs(np.mod(P[:, 2], langkah) - langkah / 2) - .011, x_luar - .02 - np.abs(P[:, 0]))
    m.cat(daerah(fn, (-1, .04, z0), (1, .3, z1)), 'ban')

# ---------------- seri Mobil
def bodi_jip():
    """Jip: kotak off-road dengan palang guling, ban cadangan di belakang, kursi terbuka."""
    b = Bodi('Bodi Jip', .45, antena=(.22, .26, -.38)); m = b.m
    b.sasis()
    m.tambah(kotak((0, .17, -.02), (.6, .14, .84), .045), 'badan', 'cat', k=.02, lentur=.1)
    m.tambah(kotak((0, .255, .22), (.54, .07, .34), .04), 'badan', 'cat', k=.03, lentur=.1)           # kap mesin
    m.tambah(kotak((0, .33, .05), (.52, .13, .03), .012, rotx(-.25)), 'badan', 'kaca', k=.01, lentur=.05)   # kaca depan
    for sx in (-1, 1):
        m.tambah(tabung_jalur([(sx * .25, .24, -.06), (sx * .25, .43, -.1), (sx * .25, .25, -.36)], .02), 'badan', 'gelap', k=.012, lentur=.05)
        m.tambah(kotak((sx * .12, .28, -.14), (.17, .1, .15), .03), 'badan', 'gelap', k=.02, lentur=.05)  # kursi
    m.tambah(kapsul((-.25, .43, -.1), (.25, .43, -.1), .02), 'badan', 'gelap', k=.012, lentur=.05)       # palang guling
    m.tambah(torus((0, .25, -.465), .085, .035, rotx(np.pi / 2)), 'badan', 'ban', k=.015, lentur=.05)   # ban cadangan
    m.tambah(silinder((0, .25, -.47), (0, .25, -.44), .055, .008), 'badan', 'velg', k=.01, lentur=.05)
    b.soket(); b.potong_bawah()
    m.cat(kotak((0, .2, -.02), (.62, .025, .86), .01), 'cat2')
    for x in (-.09, -.03, .03, .09): m.cat(kotak((x, .2, .44), (.025, .07, .04), .008), 'gelap')   # gril
    lampu_depan(m, .43, .22, .2)
    b.antena_bagian(.2); b.roda()
    return b

def bodi_formula():
    """Formula: mobil balap roda terbuka, hidung ramping, sayap depan dan belakang, pembalap berhelm."""
    b = Bodi('Bodi Formula', .46, z_roda=(.29, -.3)); m = b.m
    b.sasis(lebar=.32, z0=-.4)
    m.tambah(prisma([(-.08, .07), (.46, .07), (.46, .12), (.1, .22), (-.08, .22)], .14, .03), 'badan', 'cat', k=.02, lentur=.1)
    m.tambah(kotak((0, .17, -.17), (.34, .17, .48), .06), 'badan', 'cat', k=.04, lentur=.1)
    for sx in (-1, 1): m.tambah(elips((sx * .2, .15, -.13), (.085, .06, .2)), 'badan', 'cat', k=.04, lentur=.1)   # sidepod
    m.tambah(elips((0, .3, -.07), .065), 'badan', 'cat2', k=.015, lentur=.05)                       # helm
    m.tambah(kapsul((0, .29, -.18), (0, .25, -.38), .05, .04), 'badan', 'cat', k=.03, lentur=.05)     # kotak udara
    m.tambah(kotak((0, .085, .44), (.54, .02, .08), .008), 'badan', 'cat2', k=.012, lentur=.05)       # sayap depan
    for sx in (-1, 1):
        m.tambah(kapsul((sx * .1, .24, -.36), (sx * .1, .37, -.41), .014), 'badan', 'gelap', k=.01, lentur=.05)
    m.tambah(kotak((0, .38, -.42), (.5, .025, .1), .01), 'badan', 'cat2', k=.012, lentur=.05)         # sayap belakang
    b.soket(); b.potong_bawah()
    m.cat(elips((0, .3, -.03), (.07, .03, .04)), 'kaca')                                              # kaca helm
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 0]) - .02, .18 - P[:, 1]), (-1, .1, -.1), (1, .4, .5)), 'cat2')   # garis tengah
    m.cat(elips((0, .23, -.07), (.1, .03, .1)), 'gelap')                                              # lubang kokpit
    b.roda()
    return b

def bodi_pikap():
    """Pikap: kabin depan, bak terbuka di belakang dengan peti, lampu sorot di atap."""
    b = Bodi('Bodi Pikap', .45); m = b.m
    b.sasis()
    m.tambah(kotak((0, .16, -.02), (.6, .1, .86), .04), 'badan', 'cat', k=.02, lentur=.1)
    m.tambah(kotak((0, .21, .34), (.56, .1, .2), .04), 'badan', 'cat', k=.03, lentur=.1)              # kap
    m.tambah(kotak((0, .29, .12), (.56, .2, .28), .05), 'badan', 'cat', k=.03, lentur=.1)             # kabin
    m.tambah(kotak((0, .24, -.25), (.58, .13, .38), .03), 'badan', 'cat', k=.02, lentur=.1)           # bak
    m.kurang(kotak((0, .29, -.25), (.5, .14, .32), .02), k=.01)
    m.tambah(kotak((0, .24, -.22), (.26, .08, .14), .015), 'badan', 'gelap', k=.006, lentur=.05)      # peti
    m.tambah(kotak((0, .4, .14), (.36, .03, .05), .012), 'badan', 'gelap', k=.01, lentur=.05)         # palang lampu
    b.soket(); b.potong_bawah()
    jendela(m, (0, .32, .26), (.44, .085, .1), .02); jendela(m, (-.28, .32, .11), (.1, .085, .19), .02); jendela(m, (.28, .32, .11), (.1, .085, .19), .02)
    b.segitiga = 7000
    for x in (-.12, -.04, .04, .12): m.cat(elips((x, .41, .165), (.022, .014, .012)), 'lampu')
    m.cat(kotak((0, .2, -.02), (.62, .02, .86), .008), 'cat2')
    lampu_depan(m, .44, .21, .19)
    b.roda()
    return b

def bodi_sedan():
    """Sedan sport: kabin trapesium dengan kaca melingkar, spoiler kecil, garis balap ganda."""
    b = Bodi('Bodi Sedan', .46); m = b.m
    b.sasis()
    m.tambah(kotak((0, .16, .0), (.58, .13, .88), .05), 'badan', 'cat', k=.02, lentur=.1)
    m.tambah(prisma([(-.22, .2), (.2, .2), (.08, .35), (-.14, .35)], .25, .03, .3, .2), 'badan', 'cat', k=.03, lentur=.1)
    for sx in (-1, 1): m.tambah(kapsul((sx * .17, .22, -.42), (sx * .17, .27, -.43), .012), 'badan', 'gelap', k=.01, lentur=.05)
    m.tambah(kotak((0, .28, -.44), (.44, .02, .07), .008), 'badan', 'cat2', k=.01, lentur=.05)        # spoiler
    b.soket(); b.potong_bawah()
    m.cat(daerah(lambda P: np.maximum.reduce([.25 - P[:, 1], P[:, 1] - .335, .025 - np.abs(P[:, 2] + .02)])), 'kaca')
    m.cat(daerah(lambda P: np.maximum(np.abs(np.abs(P[:, 0]) - .06) - .018, .2 - P[:, 1])), 'cat2')
    lampu_depan(m, .45, .19, .19, (.05, .018, .03))
    for sx in (-1, 1): m.cat(elips((sx * .2, .19, -.45), (.05, .016, .03)), 'lampu')
    b.roda()
    return b

# ---------------- seri Mesin Berat
def penutup_tapak(m, b, z0=-.4, z1=.42):
    for sx in (-1, 1):
        m.tambah(kotak((sx * .36, .145, (z0 + z1) / 2), (.13, .2, z1 - z0), .075), 'badan', 'gelap', k=.012, lentur=.05)
    lis_tapak(m, .425, z0 - .05, z1 + .05)

def bodi_buldoser():
    """Buldoser: tapak rantai, kabin berpalang, cerobong knalpot, garis bahaya."""
    b = Bodi('Bodi Buldoser', .46); m = b.m
    m.tulang('cerobong', 'badan', (.14, .5, .2))
    b.sasis(lebar=.5)
    penutup_tapak(m, b)
    m.tambah(kotak((0, .24, .14), (.44, .17, .34), .04), 'badan', 'cat', k=.03, lentur=.1)           # mesin
    m.tambah(kotak((0, .35, -.13), (.38, .22, .3), .04), 'badan', 'cat', k=.03, lentur=.1)            # kabin
    m.tambah(kotak((0, .47, -.13), (.44, .03, .36), .012), 'badan', 'gelap', k=.01, lentur=.05)       # atap
    for sx in (-1, 1):
        for sz in (-1, 1): m.tambah(kapsul((sx * .2, .25, -.13 + sz * .16), (sx * .2, .47, -.13 + sz * .16), .015), 'badan', 'gelap', k=.008, lentur=.05)
    m.tambah(silinder((.14, .32, .2), (.14, .49, .2), .025, .006), 'badan', 'gelap', k=.01, lentur=.05)   # knalpot
    b.soket(); b.potong_bawah()
    jendela(m, (0, .38, .02), (.3, .1, .03)); jendela(m, (-.19, .38, -.13), (.03, .1, .22)); jendela(m, (.19, .38, -.13), (.03, .1, .22))
    for y in (.2, .26): m.cat(kotak((0, y, .31), (.46, .028, .08), .01), 'cat2')                     # garis muka mesin
    lampu_depan(m, .31, .3, .15)
    b.roda()
    return b

def bodi_ekskavator():
    """Ekskavator: tapak rantai, kabin berputar, lengan dan sekop terlipat ke belakang."""
    b = Bodi('Bodi Ekskavator', .45); m = b.m; B = b.B
    m.tulang('kabin', 'badan', (0, .25, -.02))
    m.tulang('lengan_atas', 'kabin', (.13, .36, .02))
    m.tulang('lengan_bawah', 'lengan_atas', (.13, .6, -.22))
    b.sasis(lebar=.5)
    penutup_tapak(m, b)
    m.tambah(kotak((0, .2, -.02), (.5, .08, .78), .03), 'badan', 'gelap', k=.02, lentur=.1)
    b.soket(); b.potong_bawah()
    k = kaku(B, .004, 3500)
    k.tambah(silinder((0, .23, -.02), (0, .27, -.02), .25, .01), None, 'gelap', k=.006)
    k.tambah(kotak((0, .33, -.1), (.46, .13, .46), .035), None, 'cat', k=.01)                         # rumah mesin
    k.tambah(kotak((-.12, .45, .06), (.2, .17, .2), .035), None, 'cat', k=.01)                        # kabin operator
    k.tambah(elips((0, .32, -.33), (.22, .08, .07)), None, 'cat', k=.02)                              # pemberat
    k.cat(kotak((-.12, .47, .16), (.16, .1, .03), .01), 'kaca'); k.cat(kotak((-.22, .47, .06), (.03, .1, .14), .01), 'kaca')
    k.cat(kotak((0, .3, -.1), (.48, .02, .48), .005), 'cat2')
    m.pasang(k, 'kabin')
    la = kaku(B, .004, 2000)
    la.tambah(tabung_jalur([(.13, .36, .02), (.13, .56, -.08), (.13, .6, -.22)], .035), None, 'cat2', k=.01)
    la.tambah(silinder((.09, .36, .02), (.17, .36, .02), .03, .006), None, 'logam', k=.004)
    la.tambah(kapsul((.13, .33, .06), (.13, .5, -.06), .015), None, 'logam', k=.006)                  # silinder hidrolik
    m.pasang(la, 'lengan_atas')
    lb = kaku(B, .004, 2000)
    lb.tambah(kapsul((.13, .6, -.22), (.13, .45, -.42), .028), None, 'cat2', k=.01)
    lb.tambah(silinder((.09, .6, -.22), (.17, .6, -.22), .026, .006), None, 'logam', k=.004)
    lb.tambah(kotak((.13, .42, -.45), (.14, .08, .1), .02, rotx(.5)), None, 'gelap', k=.012)          # sekop
    for x in (.08, .13, .18): lb.tambah(kapsul((x, .37, -.42), (x, .345, -.4), .01, .006), None, 'logam', k=.004)
    m.pasang(lb, 'lengan_bawah')
    b.roda()
    def ekstra(nm, t, D):
        if nm == 'Menang':
            u = kunci(t, [(0, 0), (.3, 0), (.7, 1), (1.2, 1), (D, 0)])
            return gabung({'kabin': (0, TAU * ss(t / D), 0), 'lengan_atas': (-.45 * u, 0, 0), 'lengan_bawah': (.5 * u, 0, 0)})
        if nm == 'Kena':
            a = kunci(t, [(0, 0), (.1, 1), (.3, -.5), (.5, .2), (D, 0)])
            return gabung({'kabin': (0, .12 * a, 0), 'lengan_atas': (.15 * a, 0, 0), 'lengan_bawah': (-.2 * a, 0, 0)})
        return gabung({'kabin': (0, .12 * gel(t, D, 1), 0), 'lengan_atas': (.04 * gel(t, D, 1, .8), 0, 0), 'lengan_bawah': (.06 * gel(t, D, 1, 1.4), 0, 0)})
    b.ekstra = ekstra
    return b

def bodi_lokomotif():
    """Lokomotif uap: ketel silinder, cerobong, kubah uap, kabin masinis, cincin emas."""
    b = Bodi('Bodi Lokomotif', .46); m = b.m
    m.tulang('cerobong', 'badan', (0, .56, .26))
    b.sasis(lebar=.5)
    m.tambah(silinder((0, .27, .37), (0, .27, -.14), .16, .025), 'badan', 'cat', k=.03, lentur=.1)     # ketel
    m.tambah(silinder((0, .27, .37), (0, .27, .41), .15, .012), 'badan', 'gelap', k=.01, lentur=.05)
    m.tambah(kotak((0, .32, -.28), (.48, .26, .26), .04), 'badan', 'cat', k=.03, lentur=.1)           # kabin
    m.tambah(kotak((0, .46, -.28), (.54, .03, .32), .012), 'badan', 'gelap', k=.01, lentur=.05)       # atap
    m.tambah(silinder((0, .4, .26), (0, .52, .26), .045, .01), 'badan', 'gelap', k=.015, lentur=.05)  # cerobong
    m.tambah(silinder((0, .52, .26), (0, .56, .26), .065, .012), 'badan', 'gelap', k=.012, lentur=.05)
    m.tambah(elips((0, .42, .04), .065), 'badan', 'cat2', k=.02, lentur=.05)                          # kubah uap
    for sx in (-1, 1): m.tambah(kotak((sx * .25, .18, .1), (.07, .02, .6), .008), 'badan', 'gelap', k=.01, lentur=.05)
    b.soket(); b.potong_bawah()
    for zc in (.3, .15, -.02): m.cat(daerah(lambda P, zc=zc: np.maximum(np.abs(P[:, 2] - zc) - .012, .2 - P[:, 1]), (-1, .1, zc - .05), (1, .5, zc + .05)), 'cat2')
    jendela(m, (-.24, .36, -.28), (.03, .1, .14)); jendela(m, (.24, .36, -.28), (.03, .1, .14))
    m.cat(elips((0, .4, .41), (.04, .04, .03)), 'lampu')
    b.roda()
    return b

def bodi_truktambang():
    """Truk tambang: kabin di samping, bak jungkit raksasa yang terangkat saat menang."""
    b = Bodi('Bodi Truk Tambang', .45); m = b.m; B = b.B
    m.tulang('bak', 'badan', (0, .28, -.42))
    b.sasis(lebar=.58)
    m.tambah(kotak((0, .21, .0), (.58, .1, .86), .035), 'badan', 'gelap', k=.02, lentur=.1)
    m.tambah(kotak((0, .27, .33), (.6, .06, .22), .03), 'badan', 'cat', k=.02, lentur=.1)             # dek depan
    m.tambah(kotak((-.15, .36, .3), (.24, .16, .18), .04), 'badan', 'cat', k=.03, lentur=.1)          # kabin
    m.tambah(kotak((.12, .31, .32), (.2, .08, .16), .03), 'badan', 'cat', k=.03, lentur=.1)           # mesin
    b.soket(); b.potong_bawah()
    jendela(m, (-.15, .39, .39), (.2, .08, .03)); jendela(m, (-.27, .39, .3), (.03, .08, .14))
    m.cat(kotak((0, .27, .44), (.4, .035, .03), .01), 'gelap')
    lampu_depan(m, .44, .27, .26, (.03, .02, .02))
    bk = kaku(B, .005, 3000)
    bk.tambah(kotak((0, .37, -.13), (.64, .18, .62), .04), None, 'cat2', k=.01)
    bk.kurang(kotak((0, .43, -.15), (.54, .18, .52), .03), k=.008)
    bk.tambah(kotak((0, .465, .21), (.64, .03, .2), .012), None, 'cat2', k=.01)                       # atap pelindung kabin
    for z in (-.3, -.1, .1): bk.tambah(kotak((0, .37, z), (.67, .14, .025), .01), None, 'cat2', k=.006)   # rusuk
    m.pasang(bk, 'bak')
    b.roda()
    def ekstra(nm, t, D):
        if nm == 'Menang': return gabung({'bak': (-.65 * kunci(t, [(0, 0), (.3, 0), (.75, 1), (1.15, 1), (D, 0)]), 0, 0)})
        if nm == 'Kena': return gabung({'bak': (-.08 * kunci(t, [(0, 0), (.1, 1), (.3, -.4), (D, 0)]), 0, 0)})
        return gabung({'bak': (-.005 * (1 + gel(t, D, 2)), 0, 0)})
    b.ekstra = ekstra
    return b

# ---------------- seri Elemen Alam
def bodi_api():
    """Api: tempurung dengan tiga jambul api berliku yang menyala di ujungnya, mata menyala."""
    b = Bodi('Bodi Api', .45); m = b.m
    jambul = {'api_tengah': ((0, .29, .08), .085, 0), 'api_kiri': ((.13, .26, .02), .062, 1), 'api_kanan': ((-.13, .26, .02), .062, -1)}
    for n, (a, r, s) in jambul.items(): m.tulang(n, 'badan', a)
    b.sasis()
    m.tambah(elips((0, .18, -.02), (.29, .14, .4)), 'badan', 'cat', k=.03, lentur=.1)
    m.tambah(elips((0, .2, .3), (.17, .1, .12)), 'badan', 'gelap', k=.04, lentur=.1)
    ujung = {}
    for n, (a, r, s) in jambul.items():
        a = np.array(a); tinggi = 1.0 if s == 0 else .8
        titik = [a + np.array([s * .02 + .03 * np.sin(k * 1.9 + s), .055 * k * tinggi, -.07 * k]) for k in range(5)]
        for k in range(4):
            m.tambah(kapsul(titik[k], titik[k + 1], r * (1 - k * .22), r * (1 - (k + 1) * .22) + .004), n, 'cat2', k=.03, lentur=.08)
        lidah = a + np.array([s * .05 - .04 * (s == 0), .08 * tinggi, -.06])                       # lidah api kecil
        m.tambah(kapsul(a + np.array([0, .02, 0]), lidah + np.array([s * .05 + .05 * (s == 0), .05, -.06]), r * .55, .006), n, 'cat2', k=.03, lentur=.08)
        ujung[n] = titik
    b.soket(); b.potong_bawah()
    for n, titik in ujung.items():
        r = jambul[n][1]
        for k in (3, 4): m.cat(elips(titik[k], r * (1 - k * .2) + .03), 'nyala')                      # ujung api menyala
    for x in (-.075, .075): m.cat(elips((x, .24, .4), (.035, .02, .04)), 'nyala')
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - .15) - .01, -P[:, 2] - .3), (-1, .1, -.5), (1, .2, .5)), 'cat2')
    b.roda()
    def ekstra(nm, t, D):
        f = 2.2 if nm in ('Maju', 'Mundur', 'Belok_Kiri', 'Belok_Kanan') else 1
        k2 = 3 if nm != 'Diam' else 2
        return gabung({'api_tengah': (.07 * f * gel(t, D, k2), 0, .06 * gel(t, D, k2, 1)),
                       'api_kiri': (.09 * f * gel(t, D, k2, .7), 0, .1 * gel(t, D, k2, 2)),
                       'api_kanan': (.09 * f * gel(t, D, k2, 1.6), 0, -.1 * gel(t, D, k2, 2.6))})
    b.ekstra = ekstra
    return b

def bodi_es():
    """Es: tempurung beku dengan kristal-kristal runcing bersudut di punggung."""
    b = Bodi('Bodi Es', .45); m = b.m
    b.sasis()
    m.tambah(elips((0, .17, -.02), (.29, .13, .4)), 'badan', 'cat', k=.03, lentur=.1)
    m.tambah(elips((0, .19, .3), (.16, .09, .12)), 'badan', 'cat', k=.04, lentur=.1)
    kristal = [((0, .33, -.06), (.08, .26, .08), (-.45, 0, .78)), ((.14, .29, .04), (.06, .18, .06), (-.3, 0, .4)),
               ((-.14, .29, .04), (.06, .18, .06), (-.3, 0, 1.2)), ((.11, .3, -.22), (.07, .2, .07), (-.6, 0, .3)),
               ((-.11, .3, -.22), (.07, .2, .07), (-.6, 0, 1.3)), ((0, .29, .14), (.05, .13, .05), (-.2, 0, .78))]
    for c, uk, (rx, ry, rz) in kristal:
        R = rotx(rx) @ roty(ry) @ rotz(rz)
        arah = R @ np.array([0, 1., 0]); c = np.array(c); h = uk[1]
        m.tambah(kapsul(c - arah * h * .45, c + arah * h * .55, uk[0] * .75, .004), 'badan', 'cat2', k=.015, lentur=.05)
    b.soket(); b.potong_bawah()
    for x in (-.07, .07): m.cat(elips((x, .22, .41), (.04, .015, .03)), 'lampu')
    b.roda()
    return b

def bodi_batu():
    """Batu: gumpalan batu besar yang menyatu, retakan gelap, tambalan lumut."""
    b = Bodi('Bodi Batu', .45); m = b.m
    b.sasis()
    gumpal = [((0, .2, -.02), (.27, .15, .36)), ((.12, .24, .14), (.14, .11, .15)), ((-.13, .25, -.12), (.15, .12, .16)),
              ((.1, .27, -.2), (.12, .1, .12)), ((-.08, .28, .1), (.12, .1, .12)), ((0, .22, .3), (.17, .1, .12))]
    for c, r in gumpal: m.tambah(elips(c, r), 'badan', 'cat', k=.06, lentur=.1)
    b.soket(); b.potong_bawah()
    for jalur in ([(-.05, .36, .2), (.02, .37, .05), (-.04, .37, -.1), (.04, .35, -.25)], [(.02, .37, .05), (.15, .33, .02), (.24, .25, .05)],
                  [(-.04, .37, -.1), (-.18, .33, -.16), (-.27, .24, -.2)]):
        m.cat(tabung_jalur(jalur, .015), 'gelap')
    for c, r in (((.15, .32, -.12), .06), ((-.12, .33, .12), .05), ((.0, .3, -.32), .05)): m.cat(elips(c, (r, .2, r)), 'cat2')
    m.cat(kotak((0, .25, .41), (.18, .025, .06), .01), 'gelap')
    for x in (-.05, .05): m.cat(elips((x, .25, .41), (.025, .014, .04)), 'lampu')
    b.roda()
    return b

def bodi_angin():
    """Angin: tubuh tetesan air yang ramping, sirip pusaran, turbin berputar di punggung."""
    b = Bodi('Bodi Angin', .46); m = b.m; B = b.B
    m.tulang('turbin', 'badan', (0, .37, -.22))
    b.sasis(lebar=.5)
    m.tambah(elips((0, .19, -.02), (.27, .13, .43)), 'badan', 'cat', k=.03, lentur=.1)
    for sx in (-1, 1):
        m.tambah(tabung_jalur([(sx * .24, .16, .3), (sx * .28, .22, .05), (sx * .22, .29, -.15), (sx * .12, .33, -.24)], .018), 'badan', 'cat2', k=.02, lentur=.05)
        m.tambah(kapsul((sx * .07, .28, -.2), (sx * .07, .34, -.22), .014), 'badan', 'gelap', k=.012, lentur=.05)
    m.tambah(torus((0, .37, -.22), .11, .018, rotx(np.pi / 2)), 'badan', 'gelap', k=.012, lentur=.05)   # rumah turbin
    b.soket(); b.potong_bawah()
    m.cat(elips((0, .27, .18), (.1, .05, .14)), 'kaca')
    lampu_depan(m, .44, .17, .12, (.04, .015, .03))
    t = kaku(B, .003, 1500)
    t.tambah(elips((0, .37, -.22), (.03, .03, .025)), None, 'logam', k=.004)
    bilah_radial(t, np.array([0, .37, -.22]), 'z', 5, .085, .035, .008, 'cat2', miring=.5)
    m.pasang(t, 'turbin')
    b.roda()
    def ekstra(nm, t2, D):
        n = {'Diam': 2, 'Maju': 3, 'Mundur': 3, 'Belok_Kiri': 2, 'Belok_Kanan': 2}.get(nm, 0)
        if nm in ('Kena', 'Menang'): return gabung({'turbin': (0, 0, TAU * 2 * ss(t2 / D))})
        return gabung({'turbin': (0, 0, TAU * n * t2 / D)})
    b.ekstra = ekstra
    return b

# ---------------- seri Pesawat & Kapal
def bodi_jet():
    """Jet: badan ramping, sayap tinggi tersapu ke belakang, sirip ekor, kanopi, nosel menyala."""
    b = Bodi('Bodi Jet', .46); m = b.m
    b.sasis(lebar=.34)
    m.tambah(kapsul((0, .21, .36), (0, .23, -.34), .07, .12), 'badan', 'cat', k=.04, lentur=.1)
    for sx in (-1, 1):
        m.tambah(kotak((sx * .27, .3, -.1), (.34, .022, .2), .009, roty(-sx * .45)), 'badan', 'cat2', k=.02, lentur=.05)
        m.tambah(kapsul((sx * .08, .22, -.05), (sx * .1, .29, -.1), .04), 'badan', 'cat', k=.03, lentur=.05)     # akar sayap
        m.tambah(kotak((sx * .13, .29, -.38), (.16, .016, .08), .006, roty(-sx * .4)), 'badan', 'cat2', k=.012, lentur=.05)
        m.tambah(elips((sx * .09, .2, .07), (.04, .045, .08)), 'badan', 'gelap', k=.02, lentur=.05)  # saluran udara
    m.tambah(kotak((0, .38, -.33), (.022, .17, .14), .008, rotx(-.35)), 'badan', 'cat2', k=.015, lentur=.05)   # sirip tegak
    m.tambah(silinder((0, .23, -.4), (0, .23, -.46), .075, .01), 'badan', 'gelap', k=.012, lentur=.05)
    b.soket(); b.potong_bawah()
    m.cat(elips((0, .3, .12), (.065, .06, .15)), 'kaca')
    m.cat(elips((0, .23, -.465), (.055, .055, .02)), 'lampu')
    for sx in (-1, 1): m.cat(elips((sx * .42, .3, -.17), (.03, .03, .03)), 'lampu')
    b.roda()
    return b

def bodi_roket():
    """Roket: tabung dengan kerucut hidung, tiga sirip, jendela bundar, nosel menyala."""
    b = Bodi('Bodi Roket', .44); m = b.m
    b.sasis(lebar=.4)
    m.tambah(silinder((0, .25, .24), (0, .25, -.36), .15, .03), 'badan', 'cat', k=.03, lentur=.1)
    m.tambah(kapsul((0, .25, .2), (0, .27, .43), .15, .025), 'badan', 'cat2', k=.03, lentur=.1)      # hidung
    for a in (np.pi / 2, np.pi / 6, 5 * np.pi / 6):
        u = np.array([np.cos(a), np.sin(a), 0])
        R = np.stack([u, np.array([-np.sin(a), np.cos(a), 0]), [0, 0, 1]], 1)
        m.tambah(kotak(np.array([0, .25, -.3]) + u * .2, (.14, .022, .18), .009, R), 'badan', 'cat2', k=.02, lentur=.05)
    m.tambah(silinder((0, .25, -.36), (0, .25, -.44), .1, .015), 'badan', 'gelap', k=.015, lentur=.05)
    b.soket(); b.potong_bawah()
    for z in (.12, -.08): m.cat(daerah(lambda P, z=z: np.abs(P[:, 2] - z) - .018, (-1, 0, z - .05), (1, 1, z + .05)), 'cat2')
    for sx in (-1, 1): m.cat(elips((sx * .15, .27, .02), (.03, .04, .04)), 'kaca')
    m.cat(elips((0, .25, -.445), (.075, .075, .02)), 'lampu')
    b.roda()
    return b

def bodi_kapalselam():
    """Kapal selam: lambung lonjong, menara dengan periskop berputar, sirip selam, baling-baling."""
    b = Bodi('Bodi Kapal Selam', .46); m = b.m; B = b.B
    m.tulang('periskop', 'badan', (0, .44, .06))
    m.tulang('baling', 'badan', (0, .22, -.49))
    b.sasis(lebar=.42)
    m.tambah(elips((0, .22, -.02), (.22, .13, .47)), 'badan', 'cat', k=.03, lentur=.1)
    m.tambah(kotak((0, .37, .03), (.08, .15, .2), .04), 'badan', 'cat', k=.03, lentur=.1)             # menara
    for sx in (-1, 1):
        m.tambah(kotak((sx * .1, .39, .06), (.11, .012, .05), .005), 'badan', 'cat2', k=.01, lentur=.05)
        m.tambah(kotak((sx * .17, .22, -.38), (.13, .012, .06), .005), 'badan', 'cat2', k=.01, lentur=.05)
    m.tambah(kotak((0, .31, -.41), (.012, .1, .07), .005), 'badan', 'cat2', k=.01, lentur=.05)
    m.tambah(kapsul((0, .22, -.43), (0, .22, -.48), .03), 'badan', 'logam', k=.01, lentur=.05)
    b.soket(); b.potong_bawah()
    for z in (.25, .12, -.01, -.14): 
        for sx in (-1, 1): m.cat(elips((sx * .2, .25, z), (.04, .028, .028)), 'kaca')
    m.cat(elips((0, .35, -.2), (.05, .2, .05)), 'gelap')
    p = kaku(B, .0025, 1000)
    p.tambah(kapsul((0, .43, .06), (0, .55, .06), .012), None, 'logam', k=.004)
    p.tambah(kotak((0, .555, .075), (.028, .028, .05), .008), None, 'gelap', k=.004)
    p.cat(elips((0, .555, .1), (.012, .012, .01)), 'kaca')
    m.pasang(p, 'periskop')
    bl = kaku(B, .003, 1200)
    bl.tambah(elips((0, .22, -.5), (.03, .03, .025)), None, 'logam', k=.004)
    bilah_radial(bl, np.array([0, .22, -.5]), 'z', 4, .08, .04, .008, 'logam', miring=.6)
    m.pasang(bl, 'baling')
    b.roda()
    def ekstra(nm, t, D):
        n = {'Diam': 2, 'Maju': 4, 'Mundur': -4, 'Belok_Kiri': 2, 'Belok_Kanan': 2}.get(nm, 0)
        bal = (0, 0, TAU * n * t / D) if n else (0, 0, TAU * ss(t / D))
        return gabung({'baling': bal, 'periskop': (0, .7 * gel(t, D, 1) if nm == 'Diam' else TAU * ss(t / D) if nm == 'Menang' else 0, 0)})
    b.ekstra = ekstra
    return b

def bodi_hovercraft():
    """Hovercraft: rok udara tebal menutupi roda, dek dengan kabin, kipas besar di belakang."""
    b = Bodi('Bodi Hovercraft', .46); m = b.m; B = b.B
    m.tulang('kipas', 'badan', (0, .37, -.3))
    m.tambah(kotak((0, .125, -.01), (.84, .13, .92), .065), 'badan', 'gelap', k=.02, lentur=.1)       # rok udara
    m.tambah(kotak((0, .21, -.01), (.66, .05, .82), .03), 'badan', 'cat', k=.02, lentur=.1)           # dek
    m.tambah(elips((0, .27, .1), (.19, .1, .2)), 'badan', 'cat', k=.03, lentur=.1)                    # kabin
    m.tambah(torus((0, .37, -.3), .14, .022, rotx(np.pi / 2)), 'badan', 'cat2', k=.012, lentur=.05)   # saluran kipas
    for sx in (-1, 1):
        m.tambah(kapsul((sx * .12, .23, -.28), (sx * .12, .28, -.3), .016), 'badan', 'gelap', k=.012, lentur=.05)
        m.tambah(kotak((sx * .06, .37, -.37), (.012, .2, .06), .005), 'badan', 'gelap', k=.008, lentur=.05)   # kemudi
    b.soket(); b.potong_bawah()
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - .29) - .025, .18 - P[:, 2] - 1), (-1, .24, -.2), (1, .34, .4)), 'kaca')
    m.cat(daerah(lambda P: np.abs(P[:, 1] - .14) - .01), 'cat2')
    lampu_depan(m, .45, .2, .2, (.04, .02, .03))
    k = kaku(B, .003, 1500)
    k.tambah(elips((0, .37, -.3), (.035, .035, .03)), None, 'logam', k=.004)
    bilah_radial(k, np.array([0, .37, -.3]), 'z', 6, .12, .045, .008, 'gelap', miring=.45)
    m.pasang(k, 'kipas')
    b.roda()
    def ekstra(nm, t, D):
        n = {'Diam': 3, 'Maju': 6, 'Mundur': -6, 'Belok_Kiri': 4, 'Belok_Kanan': 4}.get(nm, 0)
        return gabung({'kipas': (0, 0, TAU * n * t / D) if n else (0, 0, TAU * 2 * ss(t / D))})
    b.ekstra = ekstra
    return b

BODI.update({'jip': bodi_jip, 'formula': bodi_formula, 'pikap': bodi_pikap, 'sedan': bodi_sedan,
             'buldoser': bodi_buldoser, 'ekskavator': bodi_ekskavator, 'lokomotif': bodi_lokomotif, 'truktambang': bodi_truktambang,
             'api': bodi_api, 'es': bodi_es, 'batu': bodi_batu, 'angin': bodi_angin,
             'jet': bodi_jet, 'roket': bodi_roket, 'kapalselam': bodi_kapalselam, 'hovercraft': bodi_hovercraft})

# ---------------- senjata baru
def senjata_tombak():
    """Tombak: batang panjang yang menusuk jauh ke depan."""
    B = bahan_senjata(); m = Model('Senjata Tombak', B)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('batang', 'akar', (0, -.01, .05))
    dudukan(m)
    m.tambah(silinder((0, -.01, .02), (0, -.01, .17), .04, .008), 'akar', 'gelap', k=.012, lentur=.05)
    t = bag(B, .003, 2500)
    t.tambah(silinder((0, -.01, -.02), (0, -.01, .46), .021, .004), None, 'logam', k=.004)
    t.tambah(silinder((0, -.01, .42), (0, -.01, .45), .055, .01), None, 'aksen', k=.006)
    t.tambah(kapsul((0, -.01, .44), (0, -.01, .63), .048, .004), None, 'tajam', k=.006)
    for sx in (-1, 1): t.tambah(kapsul((0, -.01, .47), (sx * .06, -.01, .43), .012, .004), None, 'tajam', k=.006)   # kait
    t.cat(daerah(lambda P: np.abs(np.mod(P[:, 2], .06) - .03) - .009, (-.1, -.1, .2), (.1, .1, .41)), 'aksen')
    m.pasang(t, 'batang')
    def diam(t2, D=2.0): return gabung({'batang': (0, 0, 0, 0, 0, .004 * gel(t2, D))})
    def serang(t2, D=.5):
        return gabung({'batang': (0, 0, kunci(t2, [(0, 0), (.06, 1), (.2, 1), (.4, 0), (D, 0)]) * 1.5, 0, 0, .15 * kunci(t2, [(0, 0), (.06, 1), (.2, 1), (.4, 0), (D, 0)]))})
    return m, [('Diam', 2.0, diam, True), ('Serang', .5, serang, False)]

def senjata_rantai():
    """Gada rantai: lengan pendek dengan bola berduri pada rantai, diayun lebar ke kiri-kanan."""
    B = bahan_senjata(); m = Model('Senjata Gada Rantai', B)
    J = np.array([0, .07, .07]); C = np.array([0, .0, .36])
    m.tulang('akar', None, (0, 0, 0)); m.tulang('lengan_gada', 'akar', tuple(J)); m.tulang('bola_gada', 'lengan_gada', (0, .07, .26))
    dudukan(m)
    m.tambah(kotak((0, .03, .06), (.07, .1, .06), .02), 'akar', 'gelap', k=.012, lentur=.05)
    l = bag(B, .003, 1500)
    l.tambah(silinder(J - (0, .03, 0), J + (0, .03, 0), .035, .008), None, 'logam', k=.004)
    l.tambah(kapsul(J, (0, .07, .26), .022), None, 'gelap', k=.006)
    m.pasang(l, 'lengan_gada')
    g = bag(B, .003, 3000)
    a = np.array([0, .07, .26])
    for i in range(4):                                                                             # mata rantai
        p = a + (C - a) * (i + .5) / 4.6
        g.tambah(torus(p, .018, .006, rotz(np.pi / 2) if i % 2 else np.eye(3)), None, 'logam', k=.002)
    g.tambah(elips(C, .065), None, 'gelap', k=.004)
    arah = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.7, .7, 0), (-.7, .7, 0), (.7, -.7, 0), (-.7, -.7, 0), (0, .7, .7), (0, -.7, .7)]
    for d in arah:
        d = np.array(d, float); d /= np.linalg.norm(d)
        g.tambah(kapsul(C + d * .05, C + d * .1, .02, .003), None, 'tajam', k=.006)
    g.cat(daerah(lambda P: np.abs(P[:, 1] - C[1]) - .012, C - .08, C + .08), 'aksen')
    m.pasang(g, 'bola_gada')
    def diam(t, D=2.0): return gabung({'lengan_gada': (0, .1 * gel(t, D), 0), 'bola_gada': (0, -.12 * gel(t, D, 1, .6), .05 * gel(t, D, 2))})
    def serang(t, D=.8):
        a1 = kunci(t, [(0, 0), (.12, -1.1), (.32, 1.2), (.48, 1.2), (.7, 0), (D, 0)])
        a2 = kunci(t, [(0, 0), (.15, -.5), (.36, .7), (.52, .2), (.72, -.1), (D, 0)])
        return gabung({'lengan_gada': (0, a1, 0), 'bola_gada': (0, a2, 0)})
    return m, [('Diam', 2.0, diam, True), ('Serang', .8, serang, False)]

def senjata_pisau():
    """Pisau samping: dua bilah lebar yang terbentang ke kiri dan kanan, melebar saat robot berputar."""
    B = bahan_senjata(); m = Model('Senjata Pisau Samping', B)
    m.tulang('akar', None, (0, 0, 0))
    for sn, s in (('kanan', -1), ('kiri', 1)): m.tulang('pisau_' + sn, 'akar', (s * .13, .12, .03))
    dudukan(m, .3)
    m.tambah(kotak((0, .04, .04), (.32, .05, .05), .018), 'akar', 'gelap', k=.012, lentur=.05)
    for s in (-1, 1): m.tambah(kapsul((s * .13, .04, .04), (s * .13, .12, .03), .02), 'akar', 'gelap', k=.012, lentur=.05)
    for sn, s in (('kanan', -1), ('kiri', 1)):
        p = bag(B, .003, 2200)
        J = np.array([s * .13, .12, .03])
        p.tambah(silinder(J - (0, .025, 0), J + (0, .025, 0), .03, .008), None, 'logam', k=.004)
        u = np.array([s * .9, 0, -.44]); u /= np.linalg.norm(u)
        R = np.stack([u, [0, 1, 0], np.cross(u, [0, 1, 0])], 1)
        mid = J + u * .2
        p.tambah(kotak(mid, (.34, .014, .08), .006, R), None, 'aksen', k=.006)
        w = np.cross(u, [0, 1, 0]); w = w / np.linalg.norm(w)
        if w[2] < 0: w = -w
        p.cat(daerah(lambda P, mid=mid, w=w: (P - mid) @ w - .02, mid - .3, mid + .3), 'tajam')
        p.tambah(kapsul(J, J + u * .06, .016), None, 'gelap', k=.006)
        m.pasang(p, 'pisau_' + sn)
    def diam(t, D=2.0):
        a = .03 * gel(t, D)
        return gabung({'pisau_kanan': (0, a, 0), 'pisau_kiri': (0, -a, 0)})
    def serang(t, D=.7):
        a = kunci(t, [(0, 0), (.08, .55), (.5, .55), (.65, 0), (D, 0)])
        return gabung({'pisau_kanan': (0, a, 0), 'pisau_kiri': (0, -a, 0)})
    return m, [('Diam', 2.0, diam, True), ('Serang', .7, serang, False)]

def senjata_meriam():
    """Meriam: laras pendek di atas dudukan putar, menembakkan bola baja dari jauh."""
    B = bahan_senjata(); m = Model('Senjata Meriam', B)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('laras', 'akar', (0, .06, .07))
    dudukan(m)
    m.tambah(silinder((0, -.03, .06), (0, .05, .06), .08, .015), 'akar', 'gelap', k=.012, lentur=.05)
    m.tambah(elips((0, .06, .07), (.07, .055, .07)), 'akar', 'aksen', k=.015, lentur=.05)
    l = bag(B, .003, 2200)
    l.tambah(silinder((0, .06, .06), (0, .06, .33), .042, .008), None, 'logam', k=.004)
    l.tambah(silinder((0, .06, .3), (0, .06, .345), .055, .012), None, 'aksen', k=.004)
    l.kurang(silinder((0, .06, .25), (0, .06, .4), .026, .004), k=.003)
    for z in (.14, .2): l.cat(daerah(lambda P, z=z: np.abs(P[:, 2] - z) - .01, (-.1, -.1, z - .03), (.1, .2, z + .03)), 'gelap')
    m.pasang(l, 'laras')
    def diam(t, D=2.0): return gabung({'laras': (.02 * gel(t, D), 0, 0)})
    def serang(t, D=.5):
        mundur = kunci(t, [(0, 0), (.04, -.07), (.3, 0), (D, 0)])
        return gabung({'laras': (-.12 * kunci(t, [(0, 0), (.04, 1), (.3, 0), (D, 0)]), 0, 0, 0, 0, mundur)})
    return m, [('Diam', 2.0, diam, True), ('Serang', .5, serang, False)]

SENJATA.update({'tombak': senjata_tombak, 'rantai': senjata_rantai, 'pisau': senjata_pisau, 'meriam': senjata_meriam})

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    ids = sys.argv[2:] or (list(BODI) + list(SENJATA))
    for i in ids:
        if i in BODI:
            b = BODI[i]()
            print(i, tulis_glb(os.path.join(out, 'bodi_%s.glb' % i), b.m, klip_bodi(b.antena is not None, getattr(b, 'ekstra', None)), res=.008, segitiga=getattr(b, 'segitiga', 5000), fps=30,
                               info={'nama': b.m.nama, 'versi': VERSI, 'kategori': 'kendaraan', 'game': 'Crush Bot'}), flush=True)
        elif i in SENJATA:
            m, k = SENJATA[i]()
            print(i, tulis_glb(os.path.join(out, 'senjata_%s.glb' % i), m, k, res=.005, segitiga=1500, fps=30,
                               info={'nama': m.nama, 'versi': VERSI, 'kategori': 'benda', 'game': 'Crush Bot'}), flush=True)
