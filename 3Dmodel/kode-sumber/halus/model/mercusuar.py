"""Mercusuar v2.0 (halus): mercusuar kartun merah-putih (tanpa merek). Menara kerucut berpita merah, tapak batu, balkon berpagar,
ruang lampu berkaca bening dengan atap merah tua. Badan satu permukaan mulus; jendela, pita, bingkai pintu, dan bercak batu berupa cat.
Bagian bergerak kaku dengan poros/engsel: lampu putar (lensa + dua berkas cahaya), pintu lengkung berengsel dengan gerendel, dan
penunjuk angin di puncak.
Tulang: akar, lampu, pintu, angin. Klip: Diam (penunjuk angin bergoyang), Menyorot (lampu berputar penuh, berkas cahaya menyapu), Membuka (pintu dibuka lalu ditutup).
python3 mercusuar.py <folder_keluaran>"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
for _p in ('/home/claude/thb/3Dmodel/kode-sumber/halus', os.path.join(_d, '..')):
    sys.path.insert(0, _p)
import numpy as np
from halus import *
from bentuk_putar import Kawat, Bubut, Superelips, Lempeng, garis_lengkung


BAHAN = {'putih': mat('#f7f3ea', .55), 'merah': mat('#d13b2f', .5), 'atap': mat('#a8231c', .45), 'batu': mat('#8b9097', .85),
         'batu2': mat('#6c727a', .9), 'gelap': mat('#1c2632', .35), 'abu': mat('#5f6e7d', .5), 'logam': mat('#b9c1ca', .3, .7),
         'kayu': mat('#8e5a2c', .6), 'kayu2': mat('#6a4220', .7), 'kaca': mat('#cdebff', .08, 0, None, .22),
         'lampu': mat('#ffd75e', .3, 0, '#ffcf45'), 'lensa': mat('#f9dc7a', .15, .1, '#d9a62a'), 'cahaya': mat('#ffd24a', .5, 0, '#ffc531', .24),
         'pagar': mat('#f4f1ea', .5), 'kaca2': mat('#7fb4d8', .2, .1)}
BAHAN['kaca']['dua_sisi'] = True
BAHAN['cahaya']['dua_sisi'] = True

R0, R1 = .5, .27            # jari-jari menara bawah/atas
Y0, Y1 = .1, 2.02           # alas / puncak menara
def rad(y): return R0 + (R1 - R0) * (y - Y0) / (Y1 - Y0)
ALPHA = np.arctan(abs(R1 - R0) / (Y1 - Y0))          # kemiringan dinding menara


def bulat(poly, rads, n=4):
    """Profil bubut dengan sudut dibulatkan (busur Bezier kuadrat) -> daftar (r, h)."""
    P = [np.array(p, float) for p in poly]; out = []
    for i, p in enumerate(P):
        r = rads[i] if i < len(rads) else 0
        if r <= 0 or i == 0 or i == len(P) - 1:
            out.append(tuple(p)); continue
        a = P[i - 1] - p; b = P[i + 1] - p; la, lb = np.linalg.norm(a), np.linalg.norm(b); a /= la; b /= lb
        ang = np.arccos(np.clip(a @ b, -1, 1)); t = min(r / np.tan(ang / 2), la * .45, lb * .45)
        p0, p1 = p + a * t, p + b * t
        for u in np.linspace(0, 1, n):
            out.append(tuple((1 - u) ** 2 * p0 + 2 * (1 - u) * u * p + u ** 2 * p1))
    return out

def bubut(bahan, poly, rads, c, sumbu=(0, 1, 0), sisi=48, n=4):
    return Bubut(BAHAN, [(r, h, bahan) for r, h in bulat(poly, rads, n)], c=c, sumbu=sumbu, sisi=sisi)

class ModelLokal(Model):
    """Pemecahan segitiga ekstra HANYA di zona tertentu (jendela, pintu), supaya batas cat melengkung tetap tajam
    tanpa menambah segitiga di badan menara yang polos."""
    zona = []
    def _perhalus_batas(s, V, F, N, res=.008):
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c in s.cat_list:
            dc = c['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        dz = np.zeros(len(F), bool)
        for (pc, rz) in s.zona: dz |= np.linalg.norm(C - pc, axis=1) < rz
        near &= (L > res * .45) & dz
        return s._pecah(V, F, N, near)


def lengkung2d(P, cx, y0, hw, H):
    """Jarak 2D pintu lengkung (lebar 2*hw, tinggi H, atas setengah lingkaran). P: (n,2) = (x, y) lokal."""
    x = np.abs(P[:, 0] - cx); y = P[:, 1]; ys = y0 + H - hw
    return np.where(y > ys, np.hypot(x, y - ys) - hw, np.maximum(x - hw, y0 - y))

# kerangka lokal pintu: sejajar dinding menara yang miring
YC = .45
ZC = rad(YC)
NRM = np.array([0, np.sin(ALPHA), np.cos(ALPHA)])       # normal dinding
VD = np.array([0, np.cos(ALPHA), -np.sin(ALPHA)])        # arah naik sepanjang dinding
RP = np.stack([[1, 0, 0], VD, NRM], 1)                   # kolom = sumbu x, v, w lokal
PUSAT = np.array([0, YC, ZC])
def lokal(P): return (P - PUSAT) @ RP                     # -> (u, v, w)
HW, TIN = .17, .6                                          # setengah lebar, tinggi pintu (tegak lurus di lokal v dari v=-.29)
V0 = -.2

def kerangka_cat(hw, tin, dw_min):
    """Daerah cat lengkung pada dinding menara (hanya sisi depan)."""
    def fn(P):
        q = lokal(P)
        d = lengkung2d(np.stack([q[:, 0], q[:, 1]], 1), 0.0, V0, hw, tin)
        return np.maximum(d, .25 - P[:, 2])
    return daerah(fn, (-.5, 0, .2), (.5, 1.2, .9))


def buat():
    m = ModelLokal('Mercusuar', BAHAN); m.zona = [(PUSAT + (0, .12, 0), .42)]
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('lampu', 'akar', (0, 2.34, 0))
    m.tulang('pintu', 'akar', tuple(PUSAT + np.array([HW, 0, 0])))     # sumbu engsel: tepi kanan pintu (+x)
    m.tulang('angin', 'akar', (0, 3.2, 0))

    # ---- badan: tapak batu, menara kerucut, lantai balkon, cincin ruang lampu, tiang, atap, bola puncak
    m.tambah(elips((0, .0, 0), (.95, .24, .95)), 'akar', 'batu', k=.09, lentur=.1)                                   # gundukan batu
    for (rx, rz, rr) in ((.62, .5, .17), (-.7, .35, .15), (.2, -.85, .17), (-.45, -.7, .13), (.8, -.2, .12), (-.2, .86, .13)):
        m.tambah(elips((rx, .02, rz), (rr, rr * .75, rr)), 'akar', 'batu', k=.1, lentur=.1)
    m.tambah(kerucut_elips(Y1, Y0, (R1, R1), (R0, R0), .02), 'akar', 'putih', k=.035, lentur=.1)
    m.kurang(kotak((0, -.2, 0), (4, .4, 4), .001), k=.012)

    # ---- cat: pita merah, jendela, bingkai dan lubang pintu, bercak batu
    def pita(P):
        d = np.minimum.reduce([np.abs(P[:, 1] - yc) - .16 for yc in (.46, 1.14, 1.82)])
        return np.maximum(d, np.hypot(P[:, 0], P[:, 2]) - .56)
    m.cat(daerah(pita, (-.6, .2, -.6), (.6, 2.0, .6)), 'merah')
    def jendela(y, deg, rx=.065, ry=.1):
        a = np.radians(deg); r = rad(y)
        c = np.array([r * np.sin(a), y, r * np.cos(a)]); Rm = roty(a)
        m.zona.append((c, .14))
        m.cat(elips(c, (rx + .022, ry + .022, .3), Rm), 'abu')
        m.cat(elips(c, (rx, ry, .3), Rm), 'gelap')
    jendela(.80, 62); jendela(1.48, -38)
    m.cat(kerangka_cat(HW + .045, TIN + .05, .25), 'abu')                                           # bingkai pintu
    m.cat(kerangka_cat(HW, TIN, .25), 'gelap')                                                      # lubang pintu (terlihat saat dibuka)
    m.perhalus = 2; m.sisi_maks = None

    # ---- bagian kaku diam (mesh analitik, normal mulus): lantai balkon, dudukan, atap, puncak, pagar, tiang dan kaca ruang lampu
    m.pasang(bubut('atap', [(0, 0), (.46, 0), (.46, .12), (0, .12)], [0, .035, .035, 0], (0, 1.98, 0), sisi=40), 'akar')
    m.pasang(bubut('abu', [(0, 0), (.33, 0), (.33, .08), (0, .08)], [0, .012, .015, 0], (0, 2.1, 0), sisi=56), 'akar')
    m.pasang(bubut('logam', [(0, 0), (.085, 0), (.085, .09), (0, .09)], [0, .01, .02, 0], (0, 2.17, 0), sisi=32), 'akar')
    m.pasang(bubut('atap', [(0, 0), (.43, 0), (.43, .03), (.38, .05), (.05, .4), (0, .4)], [0, .01, .012, .03, .02, 0], (0, 2.6, 0), sisi=40, n=4), 'akar')
    th = np.linspace(-np.pi / 2, np.pi / 2, 9)
    m.pasang(Bubut(BAHAN, [(.058 * np.cos(t), .02 + .058 * np.sin(t), 'logam') for t in th], c=(0, 3.0, 0), sisi=24), 'akar')       # bola puncak
    m.pasang(bubut('logam', [(0, 0), (.014, 0), (.012, .2), (0, .2)], [0, 0, .004, 0], (0, 3.03, 0), sisi=16, n=3), 'akar')            # poros penunjuk angin
    m.pasang(Bubut(BAHAN, [(0, 0, 'kaca'), (.283, 0, 'kaca'), (.283, .45, 'kaca'), (0, .45, 'kaca')], c=(0, 2.15, 0), sisi=36), 'akar')   # kaca
    tg = Kawat(BAHAN, 'abu', .028, sisi=10)                                                                     # tiang ruang lampu
    for i in range(8):
        a_ = 2 * np.pi * (i + .5) / 8
        tg.tambah_jalur(np.array([[.31 * np.sin(a_), 2.14, .31 * np.cos(a_)], [.31 * np.sin(a_), 2.62, .31 * np.cos(a_)]]))
    m.pasang(tg, 'akar')
    ps = Kawat(BAHAN, 'pagar', .014, sisi=8)                                                                   # tiang pagar balkon
    for i in range(20):
        a_ = 2 * np.pi * i / 20
        ps.tambah_jalur(np.array([[.42 * np.sin(a_), 2.08, .42 * np.cos(a_)], [.42 * np.sin(a_), 2.34, .42 * np.cos(a_)]]))
    m.pasang(ps, 'akar')
    for yy, rr in ((2.34, .019), (2.2, .012)):                                                                  # pegangan atas dan tengah
        kr = Kawat(BAHAN, 'pagar', rr, sisi=8)
        ang = np.linspace(0, 2 * np.pi, 49)
        kr.tambah_jalur(np.stack([.42 * np.sin(ang), np.full(49, yy), .42 * np.cos(ang)], 1), tutup=True)
        m.pasang(kr, 'akar')

    # ---- lampu putar (kaku): poros, bola lampu, dua blok lensa bulat, piringan, dua berkas cahaya kerucut
    ly = 2.34
    lp = Bubut(BAHAN, [(r, h, 'logam') for r, h in bulat([(0, 0), (.02, 0), (.02, .42), (0, .42)], [0, 0, 0, 0], 3)], c=(0, 2.17, 0), sisi=16)
    m.pasang(lp, 'lampu')
    m.pasang(Superelips(BAHAN, 'lampu', (0, ly, 0), (.058, .082, .058), e=1.0, nu=24, nv=12), 'lampu')
    for s_ in (-1, 1):
        m.pasang(Superelips(BAHAN, 'lensa', (s_ * .13, ly, 0), (.028, .1, .08), e=.35, nu=24, nv=12), 'lampu')
        m.pasang(bubut('cahaya', [(0, 0), (.035, 0), (.27, 1.5), (0, 1.5)], [0, 0, 0, 0], (s_ * .22, ly, 0), sumbu=(s_, 0, 0), sisi=40, n=2), 'lampu')
    for hh in (-.115, .1):
        m.pasang(bubut('logam', [(0, 0), (.13, 0), (.13, .014), (0, .014)], [0, .005, .005, 0], (0, ly + hh, 0), sisi=40, n=3), 'lampu')

    # ---- pintu lengkung berengsel (kaku, mesh analitik): daun kayu bertepi bulat, dua gerendel, gagang, dua engsel
    OD = PUSAT + RP @ np.array([0, V0 + .025, 0])                 # tengah tepi bawah pintu pada dinding (tepi bulat menambah .025)
    hw = HW - .004; tot = TIN - .004
    m.pasang(Lempeng(BAHAN, 'kayu', garis_lengkung(hw - .025, tot - hw - .025, n_busur=28, r_sudut=.03), OD, RP, .008, .025), 'pintu')
    for vy in (.12, .38):
        kel = np.array([(hw - .035, vy - .022), (hw - .035, vy + .022), (-hw + .035, vy + .022), (-hw + .035, vy - .022)])[::-1]
        m.pasang(Lempeng(BAHAN, 'logam', kel, OD, RP, .035, .0045, n_tepi=5), 'pintu')
    m.pasang(Superelips(BAHAN, 'logam', OD + RP @ np.array([-.095, .27, .052]), (.019, .019, .015), e=1.0, R=RP, nu=20, nv=12), 'pintu')   # gagang
    kh = Kawat(BAHAN, 'logam', .014, sisi=10)
    for vy in (.1, .46):                                         # engsel di tepi kanan
        ha = OD + RP @ np.array([HW, vy, .008])
        kh.tambah_jalur(np.array([ha - VD * .035, ha + VD * .035]))
    m.pasang(kh, 'pintu')

    # ---- penunjuk angin (kaku): panah dengan sirip ekor, berputar pada poros puncak
    ks = Kawat(BAHAN, 'logam', .01, sisi=10); ks.tambah_jalur(np.array([[-.2, 3.2, 0], [.18, 3.2, 0]]))
    m.pasang(ks, 'angin')
    m.pasang(bubut('logam', [(0, 0), (.028, 0), (.0, .1)], [0, 0, 0], (.17, 3.2, 0), sumbu=(1, 0, 0), sisi=16, n=2), 'angin')
    m.pasang(Superelips(BAHAN, 'merah', (-.19, 3.2, 0), (.055, .06, .005), e=.35, nu=28, nv=14), 'angin')
    m.pasang(Superelips(BAHAN, 'logam', (0, 3.2, 0), (.022, .022, .022), e=1.0, nu=20, nv=12), 'angin')
    return m


# ---- animasi
def diam(t, D=4.0):
    return {'angin': (0, .28 * gel(t, D) + .08 * gel(t, D, 2, .7), 0)}

AX_ENGSEL = VD.copy()
def klip():
    D0 = 4.0
    def fdiam(t): return gabung(diam(t, D0))
    Dm = 6.0
    def menyorot(t):
        o = {'lampu': (0, 2 * np.pi * t / Dm, 0), 'angin': (0, .3 * gel(t, Dm, 1, .4) + .07 * gel(t, Dm, 3, 1.1), 0)}
        return gabung(o)
    Dp = 6.4
    def membuka(t):
        sdt = kunci(t, [(0, 0), (.9, 0), (2.4, 1.0), (4.0, 1.0), (5.5, 0), (Dp, 0)])
        sudut = 1.75 * sdt                          # sekitar 100 derajat
        off = gabung(diam(t * D0 / Dp, D0))
        off['pintu'] = AA(AX_ENGSEL, -sudut)        # engsel di sisi +x: daun terbuka ke luar (+z)
        return off
    return [('Diam', D0, fdiam, True), ('Menyorot', Dm, menyorot, True), ('Membuka', Dp, membuka, False)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'mercusuar.glb'), m, klip(), res=.0105, segitiga=8500, fps=30,
                    info={'nama': 'Mercusuar', 'versi': '2.0', 'kategori': 'benda'}))
