"""Sepeda v2.0 (halus): sepeda kota hijau toska dengan keranjang depan (tanpa merek). Rangka (pipa atas, pipa bawah,
pipa sadel, garpu belakang), sadel, tiang sadel, dan spakbor belakang satu permukaan mulus dengan sambungan las yang
melengkung halus. Bagian bergerak kaku dengan poros/engsel: setang (garpu, spakbor depan, stang, handel, keranjang
dengan lampu, penyangga) berputar pada sumbu kemudi miring; roda depan & belakang (ban, pelek, jari-jari, hub, gir
belakang); engkol (gir depan + dua lengan + as); dua pedal yang tetap mendatar; standar samping (engsel di kiri).
Tulang (sama dengan model lama): akar, rangka, stang > roda_depan, roda_belakang, engkol > pedal_kanan, pedal_kiri, standar.
Klip (nama sama dengan model lama): Diam (parkir miring di standar, setang bergoyang pelan), Jalan (mengayuh),
Belok_Kiri, Belok_Kanan, Parkir.
python3 sepeda.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from halus import *
from motor import RodaDua                     # sumbu kemudi, standar, dan klip roda dua (juga penyederhanaan lembut)

BAHAN = {'cat': mat('#2a9d8f', .35, .1), 'jok': mat('#5a3925', .6), 'ban': mat('#1c1c1f', .85), 'velg': mat('#c8cbd1', .3, .7),
         'krom': mat('#dadce1', .25, .8), 'plastik': mat('#2a2c30', .6), 'keranjang': mat('#c79f6a', .75),
         'rantai': mat('#555a60', .45, .5), 'lampu': mat('#fff7da', .25)}

R_RODA = .34
S = RodaDua(roda_depan=(0, R_RODA, .529), roda_belakang=(0, R_RODA, -.52), rake_deg=17.4, t_stang=.567,
            pivot_standar=(.075, .30, -.12), kaki_standar=(.22, 0, -.30), miring_parkir_deg=5.7, belok_deg=16.4,
            miring_belok_deg=8.6, lipat=(.02, .07, -1.0))
BB = np.array([0, .30, -.04])                 # as engkol
L_ENGKOL = .17
X_RANTAI = -.07                                # gir & rantai di sisi kanan


def roda(c, BAHAN, gir=False):
    b = Bagian(BAHAN, res=.0032, segitiga=4200); b.perhalus = 0
    c = np.asarray(c, float)
    Rx = np.stack([[0, 1, 0], [1, 0, 0], [0, 0, 1]], 1)                     # torus dengan sumbu X
    b.tambah(torus(c, R_RODA - .022, .022, Rx), None, 'ban', k=.003)
    b.tambah(torus(c, R_RODA - .05, .011, Rx), None, 'velg', k=.006)
    b.tambah(silinder(c - (.035, 0, 0), c + (.035, 0, 0), .022, .006), None, 'krom', k=.004)      # hub + poros
    for i in range(16):                                                       # jari-jari (bersilang ke dua sisi hub)
        a = 2 * np.pi * i / 16; sx = .022 if i % 2 else -.022
        e = np.array([0, np.cos(a), np.sin(a)])
        b.tambah(kapsul(c + (sx, 0, 0) + e * .02, c + e * (R_RODA - .055), .0032), None, 'krom', k=.002)
    if gir:
        b.tambah(silinder(c + (X_RANTAI - .004, 0, 0), c + (X_RANTAI + .004, 0, 0), .042, .002), None, 'rantai', k=.004)
        b.tambah(silinder(c + (X_RANTAI, 0, 0), c + (-.03, 0, 0), .016, .004), None, 'rantai', k=.004)
    return b


def buat():
    m = Model('Sepeda', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('rangka', 'akar', (0, .5, 0))
    m.tulang('stang', 'rangka', tuple(S.STANG)); m.tulang('roda_depan', 'stang', tuple(S.RD))
    m.tulang('roda_belakang', 'rangka', tuple(S.RB))
    m.tulang('engkol', 'rangka', tuple(BB))
    m.tulang('pedal_kanan', 'engkol', tuple(BB + (-.09, -L_ENGKOL, 0))); m.tulang('pedal_kiri', 'engkol', tuple(BB + (.09, L_ENGKOL, 0)))
    m.tulang('standar', 'rangka', tuple(S.PIV))
    A = S.A
    RB = S.RB; ST = np.array([0, .87, -.215])
    # ---- rangka: pipa-pipa dilebur halus (satu permukaan)
    r = .021
    m.tambah(kapsul(A(.50), A(.66), .027), 'rangka', 'cat', k=.01, lentur=.03)                          # pipa kepala
    m.tambah(kapsul(A(.62), ST + (0, .01, .02), r), 'rangka', 'cat', k=.02, lentur=.03)                  # pipa atas
    m.tambah(kapsul(A(.52), BB, r * 1.1), 'rangka', 'cat', k=.02, lentur=.03)                            # pipa bawah
    m.tambah(kapsul(BB, ST, r), 'rangka', 'cat', k=.02, lentur=.03)                                      # pipa sadel
    m.tambah(silinder(BB + (-.05, 0, 0), BB + (.05, 0, 0), .03, .008), 'rangka', 'cat', k=.015, lentur=.03)   # rumah as engkol
    for sx in (-1, 1):
        m.tambah(kapsul(BB + (sx * .02, 0, 0), RB + (sx * .052, 0, 0), .012), 'rangka', 'cat', k=.015, lentur=.03)   # garpu bawah
        m.tambah(kapsul(ST + (sx * .012, -.03, -.01), RB + (sx * .052, 0, 0), .011), 'rangka', 'cat', k=.015, lentur=.03)  # garpu atas
        m.tambah(silinder(RB + (sx * .045, 0, 0), RB + (sx * .062, 0, 0), .016, .004), 'rangka', 'cat', k=.006, lentur=.02)
    # spakbor belakang
    def spakbor_b(P, c=RB):
        rr = np.sqrt((P[:, 1] - c[1]) ** 2 + (P[:, 2] - c[2]) ** 2)
        d = smax(np.abs(rr - (R_RODA + .035)) - .006, np.abs(P[:, 0]) - .036, .006)
        return smax(d, np.maximum(c[1] + .02 - P[:, 1], P[:, 2] - (c[2] + .2)), .015)
    m.tambah(daerah(spakbor_b, RB - (.1, 0, .5), RB + (.1, .5, .3)), 'rangka', 'cat', k=.006, lentur=.03)
    # tiang sadel + sadel
    m.tambah(kapsul(ST, ST + (0, .12, -.035), .013), 'rangka', 'krom', k=.006, lentur=.02, prioritas=.004)
    sd = ST + (0, .145, -.04)
    m.tambah(elips(sd + (0, 0, -.03), (.095, .035, .085)), 'rangka', 'jok', k=.03, lentur=.03, prioritas=.006)
    m.tambah(kapsul(sd + (0, .004, -.02), sd + (0, .008, .15), .03, .022), 'rangka', 'jok', k=.03, lentur=.03, prioritas=.006)
    # rantai (dua sisi lurus antara gir depan dan gir belakang)
    for dy, rr in ((1, .095), (-1, .095)):
        m.tambah(kapsul(BB + (X_RANTAI, dy * rr, 0), RB + (X_RANTAI, dy * .042, 0), .005), 'rangka', 'rantai', k=.002, lentur=.02, prioritas=.004)
    m.kurang(kotak((0, -.4, 0), (2, .8, 3), .001), k=.004)
    m.perhalus = 1

    # ---- setang: garpu, spakbor depan, stang, keranjang (berputar pada sumbu kemudi)
    st = Bagian(BAHAN, res=.003, segitiga=6500); st.perhalus = 1
    mk = A(.47)
    for sx in (-1, 1):
        st.tambah(kapsul(S.RD + (sx * .05, 0, 0), mk + (sx * .045, 0, 0), .013), None, 'cat', k=.012)      # garpu
    st.tambah(kotak(mk, (.12, .03, .05), .014), None, 'cat', k=.012)                                       # mahkota garpu
    st.tambah(silinder(S.RD + (-.065, 0, 0), S.RD + (.065, 0, 0), .009, .003), None, 'krom', k=.003)      # poros depan
    st.tambah(kapsul(A(.66), A(.75), .016), None, 'krom', k=.006)                                         # leher stang
    hb = A(.75) + (0, .01, -.07)
    st.tambah(kapsul(A(.75), hb, .014), None, 'krom', k=.006)
    for sx in (-1, 1):
        st.tambah(kapsul(hb, hb + (sx * .22, .03, -.03), .013), None, 'plastik', k=.008)                  # stang
        st.tambah(kapsul(hb + (sx * .22, .03, -.03), hb + (sx * .31, .035, -.06), .019), None, 'plastik', k=.006)  # handel
    def spakbor_d(P, c=S.RD):
        rr = np.sqrt((P[:, 1] - c[1]) ** 2 + (P[:, 2] - c[2]) ** 2)
        d = smax(np.abs(rr - (R_RODA + .035)) - .006, np.abs(P[:, 0]) - .036, .006)
        return smax(d, np.maximum(c[1] + .08 - P[:, 1], c[2] - .12 - P[:, 2]), .015)
    st.tambah(daerah(spakbor_d, S.RD - (.1, 0, .3), S.RD + (.1, .5, .5)), None, 'cat', k=.004)
    # keranjang: kotak berongga, lampu bulat di depan
    kc = np.array([0, .99, .60])
    st.tambah(kotak(kc, (.38, .22, .30), .025), None, 'keranjang', k=.006)
    st.kurang(kotak(kc + (0, .03, 0), (.35, .23, .27), .015), k=.004)
    st.tambah(silinder(kc + (0, -.01, .14), kc + (0, -.01, .175), .05, .012), None, 'krom', k=.006)                 # lampu
    st.tambah(elips(kc + (0, -.01, .175), (.042, .042, .012)), None, 'lampu', k=.004, prioritas=.003)
    for sx in (-1, 1):                                                                                     # penyangga keranjang
        st.tambah(kapsul(S.RD + (sx * .06, 0, .0), kc + (sx * .12, -.11, .04), .006), None, 'krom', k=.004)
        st.tambah(kapsul(hb + (sx * .05, 0, 0), kc + (sx * .08, .0, -.15), .007), None, 'krom', k=.004)
    m.pasang(st, 'stang')

    # ---- roda
    m.pasang(roda(S.RD, BAHAN), 'roda_depan')
    m.pasang(roda(RB, BAHAN, gir=True), 'roda_belakang')

    # ---- engkol: gir depan + lengan + as
    e = Bagian(BAHAN, res=.0025, segitiga=2600); e.perhalus = 0
    e.tambah(silinder(BB + (X_RANTAI - .004, 0, 0), BB + (X_RANTAI + .004, 0, 0), .1, .002), None, 'rantai', k=.003)
    e.tambah(silinder(BB + (-.085, 0, 0), BB + (.085, 0, 0), .012, .003), None, 'krom', k=.004)
    e.tambah(kapsul(BB + (-.08, 0, 0), BB + (-.09, -L_ENGKOL, 0), .011), None, 'krom', k=.005)
    e.tambah(kapsul(BB + (.08, 0, 0), BB + (.09, L_ENGKOL, 0), .011), None, 'krom', k=.005)
    for i in range(5):                                                                                     # lubang gir (cat)
        a = 2 * np.pi * i / 5; q = BB + np.array([X_RANTAI, .06 * np.cos(a), .06 * np.sin(a)])
        e.cat(elips(q, (.05, .02, .02)), 'plastik')
    m.pasang(e, 'engkol')
    for n, sx in (('pedal_kanan', -1), ('pedal_kiri', 1)):
        p = Bagian(BAHAN, res=.002, segitiga=700); p.perhalus = 0
        c = BB + (sx * .09, sx * L_ENGKOL, 0)
        p.tambah(silinder(c, c + (sx * .045, 0, 0), .006, .002), None, 'krom', k=.003)
        p.tambah(kotak(c + (sx * .085, 0, 0), (.08, .018, .055), .007), None, 'plastik', k=.003)
        m.pasang(p, n)
    m.pasang(S.standar('plastik', 'plastik', BAHAN, r=.01), 'standar')
    return m


def pedal(th):
    """Engkol berputar setengah kecepatan roda; pedal berputar balik sehingga tetap mendatar."""
    return {'engkol': (th / 2, 0, 0), 'pedal_kanan': (-th / 2, 0, 0), 'pedal_kiri': (-th / 2, 0, 0)}

def klip(m=None):
    # Parkir: meluncur tanpa mengayuh (engkol diam), roda tepat 1 putaran
    return S.klip(1.2, 2, tambahan=pedal, kemudi_parkir=8.2, goyang=1.4, tambahan_parkir=lambda th: {})

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'sepeda.glb'), m, klip(m), res=.005, segitiga=12000,
                    info={'nama': 'Sepeda', 'versi': '2.0', 'kategori': 'benda'}))
