"""Burung hantu v2.0 (halus): burung hantu cokelat bertubuh bulat tegak, kepala besar menyatu dengan badan,
jambul telinga, cakram wajah krem, mata jingga besar berpupil hitam, paruh bengkok, dada krem berbintik,
kaki berbulu dengan cakar hitam. Badan, kepala, jambul, paruh, ekor, sayap dan kaki = satu permukaan mulus.
Sayap dibentuk terbentang lalu dilipat di sisi badan (pose ikat = terlipat rapi), dibuka lagi saat terbang.
Wajah, mata, bintik dada dan ujung sayap dicat (rata, tanpa tonjolan).
Tulang lama tetap: akar, badan, leher, kepala, ekor, sayap_1_*, sayap_2_*, paha_*, kaki_*.
Klip: Diam, Menoleh (kepala berputar jauh ke kiri dan kanan), Terbang.  python3 burung_hantu.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial.transform import Rotation
from halus import *

BAHAN = {'badan': mat('#8a6849', .85), 'dada': mat('#d6b98f', .85), 'wajah': mat('#ecdcb9', .8),
         'sayap': mat('#7b5a3d', .85), 'ujung': mat('#4c3624', .85), 'bintik': mat('#5a4430', .85),
         'paruh': mat('#57504a', .5), 'kaki': mat('#c4a57c', .8), 'cakar': mat('#151515', .4),
         'mata': mat('#f29a18', .3), 'hitam': mat('#0b0b0b', .2), 'kilau': mat('#ffffff', .3)}
SISI = {'kanan': -1, 'kiri': 1}
BAHU = np.array((.116, .3, .025)); SIKU = .25

def lipat(s, f=1.0):
    """Rotasi bahu: sayap terbentang (f=0) -> terlipat di sisi badan (f=1), lewat satu sumbu (mulus)."""
    span0 = np.array([s, 0., 0]); chord0 = np.array([0, 0, -1.]); n0 = np.cross(span0, chord0)
    span1 = np.array([s * .07, -.85, -.72]); span1 /= np.linalg.norm(span1)
    chord1 = np.array([s * .06, -1, .3]); chord1 -= (chord1 @ span1) * span1; chord1 /= np.linalg.norm(chord1)
    n1 = np.cross(span1, chord1)
    R = np.stack([span1, chord1, n1], 1) @ np.stack([span0, chord0, n0], 1).T
    rv = Rotation.from_matrix(R).as_rotvec() * f
    M = np.eye(4); M[:3, :3] = Rotation.from_rotvec(rv).as_matrix(); return M

LIPAT_UJUNG = (0, 0, .1)   # koreksi siku saat terlipat: ujung sayap sedikit ke dalam (sejajar ekor)

def peta_sayap(s):
    """Peta titik sayap terbentang -> terlipat. fin: bagian dalam (bahu), fout: bagian luar (lewat siku)."""
    S = np.array((s * BAHU[0], BAHU[1], BAHU[2])); El = np.array((s * SIKU, BAHU[1], BAHU[2]))
    Lm = lipat(s)[:3, :3]; C = E(LIPAT_UJUNG[0], s * LIPAT_UJUNG[1], s * LIPAT_UJUNG[2])[:3, :3]
    fin = lambda p: S + Lm @ (np.asarray(p, float) - S)
    fout = lambda p: S + Lm @ (El + C @ (np.asarray(p, float) - El) - S)
    return fin, fout, Lm, C

def ke_terbentang(P, bagian='dalam'):
    """Kebalikan peta_sayap untuk banyak titik (sisi dipilih dari tanda x): untuk mengecat pola sayap."""
    out = np.empty_like(P)
    for s in (-1, 1):
        k = (P[:, 0] * s) >= 0
        S = np.array((s * BAHU[0], BAHU[1], BAHU[2])); El = np.array((s * SIKU, BAHU[1], BAHU[2]))
        Lm = lipat(s)[:3, :3]; C = E(LIPAT_UJUNG[0], s * LIPAT_UJUNG[1], s * LIPAT_UJUNG[2])[:3, :3]
        q = S + (P[k] - S) @ Lm
        if bagian == 'luar': q = El + (q - El) @ C
        out[k] = q
    return out

def buat():
    m = Model('Burung hantu', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, .216, 0))
    m.tulang('leher', 'badan', (0, .352, 0)); m.tulang('kepala', 'leher', (0, .434, .01))
    m.tulang('ekor', 'badan', (0, .24, -.094))
    for sn, s in SISI.items():
        m.tulang('sayap_1_' + sn, 'badan', (s * BAHU[0], BAHU[1], BAHU[2]))
        m.tulang('sayap_2_' + sn, 'sayap_1_' + sn, tuple(peta_sayap(s)[0]((s * SIKU, BAHU[1], BAHU[2]))))
        m.tulang('paha_' + sn, 'badan', (s * .048, .12, .006)); m.tulang('kaki_' + sn, 'paha_' + sn, (s * .05, .022, .012))
    # badan telur tegak + kepala besar (menyatu tanpa leher yang terlihat)
    m.tambah(elips((0, .235, -.005), (.108, .14, .1)), 'badan', 'badan', k=.04, lentur=.07)
    m.tambah(elips((0, .37, 0), (.09, .06, .08)), 'leher', 'badan', k=.05, lentur=.05)
    m.tambah(elips((0, .435, .008), (.104, .088, .088)), 'kepala', 'badan', k=.05, lentur=.05)
    # jambul telinga
    for s in (-1, 1):
        m.tambah(kapsul((s * .058, .49, -.005), (s * .078, .548, -.012), .024, .004), 'kepala', 'badan', k=.022, lentur=.03)
    # paruh bengkok kecil
    m.tambah(kapsul((0, .43, .088), (0, .41, .106), .013, .0045), 'kepala', 'paruh', k=.01, lentur=.02, prioritas=.002)
    # ekor pendek
    m.tambah(elips((0, .15, -.1), (.045, .012, .05), rotx(-1.0)), 'ekor', 'sayap', k=.03, lentur=.04)
    # sayap: dibentuk terbentang lalu dilipat (rotasi kaku di bahu)
    for sn, s in SISI.items():
        fin, fout, Lm, C = peta_sayap(s)
        m.tambah(elips(fin((s * .18, BAHU[1], -.03)), (.08, .013, .066), Lm), 'sayap_1_' + sn, 'sayap', k=.012, lentur=.025)
        m.tambah(elips(fout((s * .3, BAHU[1], -.034)), (.075, .009, .06), Lm @ C), 'sayap_2_' + sn, 'sayap', k=.01, lentur=.04)
    # kaki berbulu pendek, jari bercakar hitam
    for sn, s in SISI.items():
        m.tambah(kapsul((s * .048, .14, .01), (s * .05, .03, .014), .028, .02), 'paha_' + sn, 'kaki', k=.03, lentur=.035)
        for dx, dz in ((-.02, .04), (.006, .046), (.026, .03), (-.004, -.03)):
            a = np.array((s * .05, .022, .014)); b = a + (s * dx, -.012, dz)
            m.tambah(kapsul(a, b, .011, .008), 'kaki_' + sn, 'kaki', k=.008, lentur=.015)
            d = np.array((s * dx, 0, dz)); d /= np.linalg.norm(d)
            m.tambah(kapsul(b, b + d * .016 + (0, -.006, 0), .0065, .002), 'kaki_' + sn, 'cakar', k=.003, lentur=.01, prioritas=.002)
    m.kurang(kotak((0, -.05, 0), (2, .1, 2), .001), k=.001)
    # cat: dada krem berbintik, cakram wajah, mata besar
    m.cat(daerah(lambda P: np.maximum(np.sqrt((P[:, 0] / .085) ** 2 + ((P[:, 1] - .22) / .12) ** 2) - 1, .02 - P[:, 2])), 'dada')
    rng = np.random.default_rng(3)
    for i in range(16):
        x = rng.uniform(-.06, .06); y = rng.uniform(.14, .32)
        if (x / .075) ** 2 + ((y - .22) / .11) ** 2 > 1: continue
        z = .1 * np.sqrt(max(0, 1 - (x / .108) ** 2 - ((y - .235) / .14) ** 2))
        m.cat(elips((x, y, z), (.009, .0055, .03)), 'bintik')
    def wajah(P):
        d = np.minimum(np.hypot(P[:, 0] - .043, P[:, 1] - .432), np.hypot(P[:, 0] + .043, P[:, 1] - .432)) - .05
        return np.maximum(d, .03 - P[:, 2])
    m.cat(daerah(wajah), 'wajah')
    for s in (-1, 1):
        e = np.array((s * .042, .438, .088))
        m.cat(elips(e, (.027, .027, .03)), 'mata')
        m.cat(elips(e + (0, 0, .002), (.0145, .0145, .03)), 'hitam')
        m.cat(elips(e + (s * -.005, .006, .004), (.0045, .0045, .02)), 'kilau')
    def ujung(P):
        Q = ke_terbentang(P, 'luar')
        return np.maximum.reduce([.305 - np.abs(Q[:, 0]) - .15 * Q[:, 2], np.abs(Q[:, 1] - BAHU[1]) - .02])
    m.cat(daerah(ujung), 'ujung')
    m.perhalus = 1
    return m

KAKI = ['kaki_kanan', 'kaki_kiri']

def sayap_lipat(o, napas=0.0):
    for sn, s in SISI.items():
        o['sayap_1_' + sn] = E(0, 0, s * napas)
    return o

def diam_sudut(t, D=3.0):
    return {'badan': (.02 * gel(t, D), 0, 0), 'leher': (.03 * gel(t, D, 1, .6), .1 * gel(t, D, 1, 1.2), 0),
            'kepala': (.04 * gel(t, D, 2), .15 * gel(t, D, 1, 1.6), .1 * gel(t, D, 1, .3)), 'ekor': (.05 * gel(t, D, 2, 1), 0, 0)}

def diam(t, D=3.0):
    return sayap_lipat(gabung(diam_sudut(t, D)), .015 * gel(t, D))

def menoleh(t, D=3.0):
    """Kepala berputar jauh ke kiri, kembali, lalu ke kanan (khas burung hantu); badan tetap diam."""
    yaw = kunci(t, [(0, 0), (.55, 1.25), (1.05, 1.25), (1.5, 0), (1.95, -1.25), (2.45, -1.25), (D, 0)], loop=D)
    tilt = kunci(t, [(0, 0), (.55, .12), (1.05, .18), (1.5, 0), (1.95, -.12), (2.45, -.18), (D, 0)], loop=D)
    o = {'badan': (.015 * gel(t, D), 0, 0), 'leher': (0, .45 * yaw, 0), 'kepala': (.03 * gel(t, D, 2), .55 * yaw, tilt),
         'ekor': (.04 * gel(t, D, 2, 1), 0, 0)}
    return sayap_lipat(gabung(o), .01 * gel(t, D))

def terbang(t, D=.7):
    ph = 2 * np.pi * t / D
    o = {}
    for sn in SISI:
        o['paha_' + sn] = (.7, 0, 0); o['kaki_' + sn] = (.5, 0, 0)
    o.update({'badan': (.3 + .04 * np.sin(ph), 0, 0), 'leher': (-.12, 0, 0), 'kepala': (-.15 - .04 * np.sin(ph), 0, 0),
              'ekor': (-.2 + .1 * np.sin(ph - .8), 0, 0)})
    g = gabung(o)
    for sn, s in SISI.items():
        L = lipat(s); C = E(LIPAT_UJUNG[0], s * LIPAT_UJUNG[1], s * LIPAT_UJUNG[2])
        g['sayap_1_' + sn] = E(0, s * .1 * np.sin(ph + 1.2), s * (.12 + .7 * np.sin(ph))) @ L.T
        g['sayap_2_' + sn] = L @ E(0, s * (.12 + .06 * np.sin(ph + 1.6)), s * (.06 + .42 * np.sin(ph - 1.0))) @ C.T @ L.T
    g['_bebas'] = True; g['_angkat'] = .3 + .03 * np.sin(ph - 1.4)
    return g

def klip():
    return [('Diam', 3.0, diam, True), ('Menoleh', 3.0, menoleh, True), ('Terbang', .7, terbang, True)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'burung_hantu.glb'), m, klip(), res=.0026, segitiga=15000,
                    ground=(KAKI, m.bind[KAKI[0]][1, 3]), info={'nama': 'Burung hantu', 'versi': '2.0', 'kategori': 'hewan'}))
