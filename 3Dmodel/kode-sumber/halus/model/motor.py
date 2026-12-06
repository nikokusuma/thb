"""Motor v2.0 (halus): skuter matik merah bergaya kartun (tanpa merek). Pelindung kaki, dek kaki, bodi belakang, jok,
blok mesin, dan knalpot satu permukaan mulus (bodi belakang memakai lekuk roda); lampu dicat.
Bagian bergerak kaku dengan poros/engsel: setang (garpu, spakbor depan, penutup kemudi, lampu depan, stang, spion)
berputar pada sumbu kemudi yang miring, roda depan & belakang (ban + pelek + poros), dan standar samping (engsel di kiri).
Tulang (sama dengan model lama): akar, rangka, stang > roda_depan, roda_belakang, standar.
Klip (nama sama dengan model lama): Diam (parkir miring di standar), Jalan, Belok_Kiri, Belok_Kanan, Parkir.
Fungsi umum kendaraan roda dua (sumbu kemudi, standar, klip) juga dipakai sepeda.py.
python3 motor.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from halus import *
import mobil                                  # penyederhanaan lembut berulang + prisma profil samping
from mobil import prisma

BAHAN = {'cat': mat('#d6332a', .38), 'jok': mat('#1d1c1e', .7), 'plastik': mat('#2a2c30', .6), 'ban': mat('#1c1c1f', .85),
         'velg': mat('#a3a8b0', .3, .7), 'krom': mat('#dadce1', .25, .8), 'lampu': mat('#fff7da', .25),
         'lampu_belakang': mat('#e1252e', .35), 'amber': mat('#f59a1c', .4)}


# ---------------------------------------------------------------- kendaraan roda dua: geometri umum
class RodaDua:
    """Sumbu kemudi miring (rake) melalui poros roda depan; standar samping di kiri (+X)."""
    def __init__(s, roda_depan, roda_belakang, rake_deg, t_stang, pivot_standar, kaki_standar, miring_parkir_deg, belok_deg, miring_belok_deg, lipat=(.04, .05, 1.0)):
        s.RD = np.array(roda_depan, float); s.RB = np.array(roda_belakang, float)
        r = np.radians(rake_deg); s.u = np.array([0, np.cos(r), -np.sin(r)])          # arah sumbu kemudi (ke atas)
        s.n = np.array([0, -np.sin(r), -np.cos(r)])                                        # tegak lurus sumbu, ke belakang
        s.STANG = s.A(t_stang)
        s.Rk = np.stack([np.array([1., 0, 0]), s.u, np.cross([1., 0, 0], s.u)], 1)      # kerangka kemudi (y = sumbu)
        s.miring_parkir = np.radians(miring_parkir_deg); s.belok = np.radians(belok_deg); s.miring_belok = np.radians(miring_belok_deg)
        # standar: arah terlipat (ke depan, rapat di bawah dek) -> arah turun ke tanah saat motor miring
        s.PIV = np.array(pivot_standar, float); s.f = np.array(lipat, float); s.f /= np.linalg.norm(s.f)
        th = -s.miring_parkir; c, sn = np.cos(th), np.sin(th)
        Rz = lambda a: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        piv_dunia = Rz(th) @ s.PIV
        d = Rz(-th) @ (np.array(kaki_standar, float) - piv_dunia)
        s.Ls = np.linalg.norm(d); s.d = d / s.Ls
        ax = np.cross(s.f, s.d); s.ax = ax / np.linalg.norm(ax); s.sudut_standar = np.arccos(np.clip(s.f @ s.d, -1, 1))
    def A(s, t): return s.RD + t * s.u

    def standar(s, bahan_batang, bahan_kaki, BAHAN, r=.012):
        b = Bagian(BAHAN, res=.003, segitiga=900); b.perhalus = 0
        L = s.Ls - .012
        b.tambah(kapsul(s.PIV, s.PIV + s.f * L, r, r * .85), None, bahan_batang, k=.004)
        b.tambah(elips(s.PIV + s.f * L, (.022, .012, .03), sumbu(s.f, (0, 1, 0))), None, bahan_kaki, k=.006)     # kaki
        b.tambah(silinder(s.PIV + (-.022, 0, 0), s.PIV + (.022, 0, 0), .018, .004), None, bahan_kaki, k=.004)  # engsel
        return b

    # ---- animasi
    def pose(s, t, D, putaran, miring=0.0, kemudi=0.0, standar=0.0, sudut_roda=None, bob=0.0, tambahan=None):
        th = 2 * np.pi * putaran * t / D if sudut_roda is None else sudut_roda
        o = {'akar': (0, 0, miring), 'rangka': (0, 0, 0, 0, bob, 0), 'roda_depan': (th, 0, 0), 'roda_belakang': (th, 0, 0)}
        if tambahan: o.update(tambahan(th))
        M = gabung(o, {'stang': (0, kemudi, 0)}, kerangka={'stang': s.Rk})
        M['standar'] = AA(s.ax, standar * s.sudut_standar)
        return M

    def klip(s, D_jalan, putaran, tambahan=None, putaran_parkir=1, kemudi_parkir=7, goyang=0, tambahan_parkir=None):
        kp = np.radians(kemudi_parkir); tp = tambahan if tambahan_parkir is None else tambahan_parkir
        def diam(t, D=2.0):
            return s.pose(t, D, 0, -s.miring_parkir, kp + np.radians(goyang) * gel(t, D, 1), 1.0, 0.0, tambahan=tambahan)
        def jalan(t, D=D_jalan):
            return s.pose(t, D, putaran, 0, 0, 0, bob=.003 * gel(t, D, 2), tambahan=tambahan)
        def belok(arah):
            def f(t, D=D_jalan):
                return s.pose(t, D, putaran, -arah * s.miring_belok + .004 * gel(t, D, 1), arah * s.belok, 0, bob=.002 * gel(t, D, 2), tambahan=tambahan)
            return f
        # parkir: meluncur pelan sampai berhenti (roda tepat putaran_parkir putaran), standar turun, motor miring, setang dibelokkan
        g = np.linspace(0, 2.0, 2001)
        kec = 1 - ss(g / .9); kum = np.concatenate([[0], np.cumsum((kec[1:] + kec[:-1]) / 2 * np.diff(g))]); w = 2 * np.pi * putaran_parkir / kum[-1]
        def parkir(t, D=2.0):
            th = float(np.interp(t, g, kum)) * w
            return s.pose(t, D, 0, -s.miring_parkir * ss((t - .95) / .65), kp * ss((t - 1.3) / .6),
                          ss((t - .45) / .55), sudut_roda=th, tambahan=tp)
        return [('Diam', 2.0, diam, True), ('Jalan', D_jalan, jalan, True), ('Belok_Kiri', D_jalan, belok(1), True),
                ('Belok_Kanan', D_jalan, belok(-1), True), ('Parkir', 2.0, parkir, False)]


RD2 = RodaDua(roda_depan=(0, .25, .658), roda_belakang=(0, .25, -.62), rake_deg=15, t_stang=.725,
              pivot_standar=(.12, .27, -.02), kaki_standar=(.30, 0, .10), miring_parkir_deg=7.4, belok_deg=18, miring_belok_deg=11.5)


def roda(c, R, lebar, BAHAN, r_pelek=.15):
    b = Bagian(BAHAN, res=.004, segitiga=1700); b.perhalus = 0
    c = np.asarray(c, float); h = lebar / 2
    b.tambah(silinder(c - (h, 0, 0), c + (h, 0, 0), R, h * .95), None, 'ban', k=.004)
    b.tambah(silinder(c - (h + .004, 0, 0), c + (h + .004, 0, 0), r_pelek, .012), None, 'velg', k=.005)
    b.tambah(silinder(c - (h + .02, 0, 0), c + (h + .02, 0, 0), .035, .01), None, 'krom', k=.004)        # poros
    for i in range(5):                                                                                    # lubang pelek (cat)
        a = 2 * np.pi * i / 5; q = c + np.array([0, .095 * np.cos(a), .095 * np.sin(a)])
        b.cat(elips(q, (.3, .03, .03)), 'plastik')
    return b


def buat():
    s = RD2
    m = Model('Motor', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('rangka', 'akar', (0, .5, 0))
    m.tulang('stang', 'rangka', tuple(s.STANG)); m.tulang('roda_depan', 'stang', tuple(s.RD))
    m.tulang('roda_belakang', 'rangka', tuple(s.RB)); m.tulang('standar', 'rangka', tuple(s.PIV))

    # ---- bodi (satu permukaan): pelindung kaki, dek, bodi belakang, jok, mesin, knalpot
    m.tambah(prisma([(.24, .30), (.36, .30), (.46, .55), (.43, .93), (.33, .93), (.27, .55)], .17, .04, .05, .30), 'rangka', 'cat', k=.03, lentur=.05)
    m.tambah(kotak((0, .33, .06), (.30, .06, .62), .025), 'rangka', 'plastik', k=.03, lentur=.05)
    m.tambah(prisma([(-.22, .36), (-.18, .70), (-.88, .74), (-.95, .62), (-.80, .42)], .17, .07), 'rangka', 'cat', k=.05, lentur=.05)
    m.tambah(kotak((0, .755, -.52), (.29, .09, .66), .04), 'rangka', 'jok', k=.012, lentur=.03, prioritas=.006)
    m.tambah(kotak((.118, .29, -.45), (.075, .13, .45), .03), 'rangka', 'plastik', k=.02, lentur=.03, prioritas=.004)
    m.tambah(kapsul((-.118, .25, -.32), (-.13, .31, -.86), .034), 'rangka', 'plastik', k=.02, lentur=.03, prioritas=.004)
    m.tambah(kapsul((-.13, .31, -.86), (-.135, .315, -.92), .03), 'rangka', 'krom', k=.006, lentur=.02, prioritas=.006)
    m.kurang(silinder((-.077, .25, -.62), (.077, .25, -.62), .29, .01), k=.015)                          # lekuk roda belakang
    m.kurang(kotak((0, -.4, 0), (2, .8, 3), .001), k=.004)
    # cat
    m.cat(elips((0, .66, -.95), (.1, .045, .08)), 'lampu_belakang')
    for x in (-.15, .15):
        m.cat(elips((x, .60, -.92), (.035, .025, .06)), 'amber')                                          # sein belakang
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - .45) - .012, P[:, 2] + .2)), 'jok')             # lis bodi belakang
    m.perhalus = 1

    # ---- setang (berputar pada sumbu kemudi)
    st = Bagian(BAHAN, res=.0035, segitiga=4500); st.perhalus = 1
    A = s.A
    for x in (-.065, .065):                                                                               # garpu
        st.tambah(kapsul(s.RD + (x, 0, 0), A(.36) + (x, 0, 0), .017), None, 'krom', k=.006)
    st.tambah(silinder(s.RD + (-.075, 0, 0), s.RD + (.075, 0, 0), .016, .004), None, 'krom', k=.004)    # poros depan
    st.tambah(kapsul(A(.33), A(.70), .055, .048), None, 'cat', k=.02)                                   # penutup kemudi
    st.tambah(kotak(A(.36) + (0, .0, -.0), (.18, .04, .10), .02), None, 'cat', k=.02)                   # mahkota garpu
    # spakbor depan: kulit lengkung di atas-depan roda
    def spakbor(P, c=s.RD):
        r = np.sqrt((P[:, 1] - c[1]) ** 2 + (P[:, 2] - c[2]) ** 2)
        d = smax(np.abs(r - .30) - .011, np.abs(P[:, 0]) - .072, .01)
        return smax(d, np.maximum(.33 - P[:, 1], .55 - P[:, 2]), .02)
    st.tambah(daerah(spakbor, s.RD - (.1, .1, .4), s.RD + (.1, .4, .4)), None, 'cat', k=.004)
    kc = A(.76) + (0, 0, .03)
    st.tambah(elips(kc, (.15, .075, .12)), None, 'cat', k=.03)                                         # rumah lampu
    st.cat(elips(kc + (0, .0, .11), (.07, .045, .06)), 'lampu')
    for x in (-.12, .12):
        st.cat(elips(kc + (x, -.01, .085), (.025, .018, .05)), 'amber')                                  # sein depan
    hb = A(.77) + (0, 0, -.06)
    st.tambah(kapsul(hb + (-.26, 0, 0), hb + (.26, 0, 0), .014), None, 'plastik', k=.01)               # stang
    for sg in (-1, 1):
        st.tambah(kapsul(hb + (sg * .2, 0, 0), hb + (sg * .32, 0, 0), .021), None, 'jok', k=.004)       # handel
        st.tambah(kapsul(hb + (sg * .17, .01, 0), hb + (sg * .25, .2, -.02), .006), None, 'krom', k=.004)  # tangkai spion
        st.tambah(elips(hb + (sg * .26, .23, -.02), (.05, .036, .013)), None, 'plastik', k=.006)          # spion
    m.pasang(st, 'stang')

    m.pasang(roda(s.RD, .25, .10, BAHAN), 'roda_depan')
    m.pasang(roda(s.RB, .25, .12, BAHAN), 'roda_belakang')
    m.pasang(s.standar('plastik', 'plastik', BAHAN), 'standar')
    return m


def klip(m=None):
    return RD2.klip(1.2, 2)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'motor.glb'), m, klip(m), res=.006, segitiga=14000,
                    info={'nama': 'Motor', 'versi': '2.0', 'kategori': 'benda'}))
