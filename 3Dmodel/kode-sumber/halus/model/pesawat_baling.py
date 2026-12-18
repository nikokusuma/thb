"""Pesawat Baling-Baling v2.0 (halus): pesawat kecil kartun bersayap rendah (tanpa merek, tanpa lambang), badan krem dengan
pita merah, kubah kaca, jendela bulat (cat), sayap elips, ekor dengan sirip dan tiga warna. Badan, sayap, sirip, dan kubah = satu
permukaan mulus. Bagian bergerak kaku dengan poros: baling-baling tiga bilah, roda depan dan dua roda utama (tiap roda tulang
sendiri), aileron kiri-kanan, kemudi arah (rudder), dan kemudi tinggi (elevator).
Tulang: akar, badan, baling, roda_depan, roda_kanan, roda_kiri, aileron_kanan, aileron_kiri, rudder, elevator.
Klip: Diam, Meluncur (roda dan baling-baling berputar), Terbang (miring, naik-turun, kemudi bergerak), Menyalakan Mesin.
python3 pesawat_baling.py <folder_keluaran>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), '/home/claude/thb/3Dmodel/kode-sumber/halus'):
    if _p not in sys.path: sys.path.insert(0, _p)
import numpy as np
from halus import *

BAHAN = {'badan': mat('#f6efdc', .45), 'merah': mat('#d9402f', .42), 'kuning': mat('#f3b633', .42), 'biru': mat('#2c6cb5', .45),
         'kaca': mat('#9ad6ee', .12, .15), 'kaca_gelap': mat('#27496b', .15, .2), 'krom': mat('#c9ced6', .28, .8),
         'ban': mat('#232428', .85), 'putih': mat('#fbf8ef', .45), 'hitam': mat('#2b2d33', .5), 'bilah': mat('#3a2e28', .5)}

Y0 = .76                                      # tinggi sumbu badan
HUB = np.array([0, Y0, 1.355])                # poros baling-baling
RW = .15                                      # jari-jari roda
AX_MAIN = (.56, RW, .16)                      # roda utama (|x|, y, z)
AX_NOSE = (0, RW, .92)                        # roda depan
SW_Y, SW_Z, SW_X, SW_RX, SW_RZ = .60, .27, .92, 1.0, .29   # sayap: tinggi, pusat z, pusat |x|, setengah bentang, setengah tali busur
HZ_A = .20                                    # engsel aileron (z)
HZ_T = -1.60                                  # engsel ekor (z)
AIL_X0, AIL_X1 = 1.12, 1.80
STAB_C = np.array([0, .90, -1.50])
FIN_C = np.array([0, 1.14, -1.50])
Rx = np.stack([[0, 1, 0], [1, 0, 0], [0, 0, 1]], 1)       # torus bersumbu X


def kerat(b, lo, hi, k=.004):
    """Irisan bentuk b dengan kotak [lo, hi] (tepi halus)."""
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    def fn(P):
        return smax(b.d(P), np.maximum(lo - P, P - hi).max(1), k)
    return Bentuk(fn, np.maximum(b.lo, lo), np.minimum(b.hi, hi))


def sayap_elips(s):
    return elips((s * SW_X, SW_Y, SW_Z), (SW_RX, .046, SW_RZ))


def sirip_elips():
    return elips(FIN_C, (.032, .34, .30))


def stab_elips():
    return elips(STAB_C, (.70, .03, .30))


def yc_ekor(z):
    return .82 + (-.5 - z) / 1.1 * .08


class ModelLokal(Model):
    """Pemecahan segitiga putaran ke-2 hanya di sekitar bidang cat yang tipis/kecil (sirip, cincin kap mesin)."""
    zona = []; lanjut = 1
    def mesh(s, res=.008, segitiga=20000, chunk=400000):
        s._lvl = 0; return super().mesh(res, segitiga, chunk)
    def _perhalus_batas(s, V, F, N, res=.008):
        s._lvl += 1
        if s._lvl <= s.lanjut: return super()._perhalus_batas(V, F, N, res)
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        near = np.zeros(len(F), bool)
        for c_ in s.cat_list:
            dc = c_['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c_['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        ada = np.zeros(len(F), bool)
        for (pc, rr) in s.zona: ada |= np.linalg.norm(C - pc, axis=1) < rr
        near &= (L > res * .5) & ada
        return s._pecah(V, F, N, near)


def buat():
    m = ModelLokal('Pesawat Baling-Baling', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('badan', 'akar', (0, Y0, .2))
    m.tulang('baling', 'badan', tuple(HUB))
    m.tulang('roda_depan', 'badan', AX_NOSE)
    m.tulang('roda_kanan', 'badan', (-AX_MAIN[0], AX_MAIN[1], AX_MAIN[2])); m.tulang('roda_kiri', 'badan', AX_MAIN)
    m.tulang('aileron_kanan', 'badan', (-(AIL_X0 + AIL_X1) / 2, SW_Y, HZ_A)); m.tulang('aileron_kiri', 'badan', ((AIL_X0 + AIL_X1) / 2, SW_Y, HZ_A))
    m.tulang('rudder', 'badan', (0, 1.10, HZ_T)); m.tulang('elevator', 'badan', (0, .90, HZ_T))
    B = 'badan'
    # ---- badan: hidung, kabin, perut, kerucut ekor (dilebur besar)
    m.tambah(elips((0, Y0, .98), (.27, .27, .35)), B, 'badan', k=.1, lentur=.1)
    m.tambah(elips((0, Y0 + .02, .50), (.335, .35, .52)), B, 'badan', k=.12, lentur=.1)
    m.tambah(elips((0, Y0 + .04, -.10), (.30, .32, .66)), B, 'badan', k=.12, lentur=.1)
    m.tambah(kapsul((0, .82, -.45), (0, .90, HZ_T + .01), .24, .05), B, 'badan', k=.1, lentur=.1)
    # kubah kaca
    m.tambah(elips((0, 1.0, .34), (.215, .19, .42)), B, 'kaca', k=.04, lentur=.08, prioritas=.02)
    # sayap kiri-kanan, sirip, stabilizer (dilebur ke badan)
    for s in (-1, 1):
        m.tambah(sayap_elips(s), B, 'badan', k=.07, lentur=.1)
    m.tambah(sirip_elips(), B, 'merah', k=.06, lentur=.08, prioritas=.002)
    m.tambah(stab_elips(), B, 'badan', k=.05, lentur=.08)
    # celah engsel: aileron, rudder, elevator
    for s in (-1, 1):
        m.kurang(kotak((s * (AIL_X0 + AIL_X1) / 2, SW_Y, HZ_A - .3), (AIL_X1 - AIL_X0 + .016, .3, .6), .002), k=.002)
    m.kurang(kotak((0, 1.2, HZ_T - .5), (1.7, 1.2, 1.0), .002), k=.002)
    # ---- cat badan
    ys = lambda z: yc_ekor(z) - .06
    m.cat(daerah(lambda P: np.where(P[:, 2] > -.5, np.abs(P[:, 1] - .79) - .03,
                                    np.abs(P[:, 1] - (.79 + (-.5 - P[:, 2]) * .073)) - .03) + np.where((P[:, 2] > -1.5) & (P[:, 2] < 1.0), 0, 1) +
                 np.where(P[:, 1] < 1.0, 0, 1), (-1, 0, -2), (1, 2, 2)), 'merah')
    m.cat(daerah(lambda P: (np.abs(P[:, 2] - 1.14) - .045) + np.where(P[:, 2] > 0, 0, 1), (-1, 0, 0), (1, 2, 2)), 'merah')   # cincin kap mesin
    m.cat(daerah(lambda P: np.abs(P[:, 2] - 1.0) - .016, (-1, 0, 0), (1, 2, 2)), 'kuning')
    for s in (-1, 1):
        for zc in (.60, .36, .12):                                 # jendela bulat
            yj = .91
            m.cat(elips((s * .34, yj, zc), (.09, .08, .08)), 'krom')
            m.cat(elips((s * .34, yj, zc), (.1, .062, .062)), 'kaca_gelap')
    # sirip: pita biru-kuning; stabilizer: ujung merah
    m.cat(daerah(lambda P: np.where((np.abs(P[:, 0]) < .08) & (P[:, 1] > 1.0), np.abs(P[:, 1] - 1.30) - .035, 1.0), (-1, 0.9, -2), (1, 1.6, 0)), 'biru')
    m.cat(daerah(lambda P: np.where((np.abs(P[:, 0]) < .08) & (P[:, 1] > 1.0), np.abs(P[:, 1] - 1.215) - .02, 1.0), (-1, 0.9, -2), (1, 1.6, 0)), 'kuning')
    m.cat(daerah(lambda P: np.where((np.abs(P[:, 1] - .9) < .1) & (P[:, 2] < -1.1), .4 - np.abs(P[:, 0]), 1.0), (-1, 0.6, -2), (1, 1.3, 0)), 'merah')
    # sayap: ujung merah + strip kuning; sedikit garis di tepi depan
    m.cat(daerah(lambda P: np.where((np.abs(P[:, 1] - SW_Y) < .08), 1.46 - np.abs(P[:, 0]), 1.0), (-3, 0.4, -1), (3, 0.9, 1)), 'merah')
    m.cat(daerah(lambda P: np.where((np.abs(P[:, 1] - SW_Y) < .08), np.abs(np.abs(P[:, 0]) - 1.42) - .018, 1.0), (-3, 0.4, -1), (3, 0.9, 1)), 'kuning')
    m.perhalus = 2; m.lanjut = 1
    m.zona = [(np.array([0, 1.1, -1.5]), .45), (np.array([0, .76, 1.05]), .3)]

    # ---- kaki roda (kaku): penyangga utama dan depan
    rg = Bagian(BAHAN, res=.0034, segitiga=1500); rg.perhalus = 0
    for s in (-1, 1):
        a = np.array([s * .22, .56, .22]); b = np.array([s * AX_MAIN[0], RW + .02, AX_MAIN[2]])
        rg.tambah(kapsul(a, b, .034, .028), None, 'krom', k=.01)
        rg.tambah(kapsul(np.array([s * .3, .52, .12]), np.array([s * (AX_MAIN[0] - .03), RW + .12, AX_MAIN[2] - .02]), .018), None, 'krom', k=.008)
        rg.tambah(silinder(b - np.array([s * .02, 0, 0]), np.array([s * (AX_MAIN[0] - .075), RW, AX_MAIN[2]]), .016, .004), None, 'krom', k=.004)
    an = np.array(AX_NOSE)
    rg.tambah(kapsul((0, .56, .92), an + (0, .06, -.005), .034, .027), None, 'krom', k=.01)
    for sx in (-1, 1):
        rg.tambah(kapsul(an + (0, .08, 0), an + (sx * .078, 0, 0), .017), None, 'krom', k=.006)
    m.pasang(rg, 'badan')

    # ---- baling-baling tiga bilah + kerucut hidung
    pr = Bagian(BAHAN, res=.0026, segitiga=1500); pr.perhalus = 0
    pr.tambah(silinder(HUB - (0, 0, .09), HUB + (0, 0, .02), .05, .01), None, 'krom', k=.006)
    pr.tambah(elips(HUB + (0, 0, .04), (.082, .082, .11)), None, 'merah', k=.01)
    pr.tambah(elips(HUB + (0, 0, .13), (.032, .032, .045)), None, 'kuning', k=.01)
    for i in range(3):
        a = 2 * np.pi * i / 3; u = np.array([np.sin(a), np.cos(a), 0.]); pe = np.array([np.cos(a), -np.sin(a), 0.]); zz = np.array([0, 0., 1])
        tw = .38
        pe2 = pe * np.cos(tw) + zz * np.sin(tw); z2 = -pe * np.sin(tw) + zz * np.cos(tw)
        c0 = HUB + (0, 0, .015) + u * .30
        pr.tambah(elips(c0, (.052, .26, .013), np.stack([pe2, u, z2], 1)), None, 'bilah', k=.012)
        pr.tambah(kapsul(HUB + (0, 0, .015) + u * .06, HUB + (0, 0, .015) + u * .15, .026, .02), None, 'bilah', k=.012)
    pr.cat(daerah(lambda P: .44 - np.hypot(P[:, 0] - HUB[0], P[:, 1] - HUB[1]) + np.where(P[:, 2] < HUB[2] + .1, 0, 1)), 'kuning')
    m.pasang(pr, 'baling')

    # ---- roda (dibangun sekali di titik asal, lalu digeser)
    for tl, ctr in (('roda_depan', AX_NOSE), ('roda_kanan', (-AX_MAIN[0], AX_MAIN[1], AX_MAIN[2])), ('roda_kiri', AX_MAIN)):
        m.pasang(RodaB(ctr), tl)

    # ---- aileron, rudder, elevator
    for s in (-1, 1):
        cx = s * (AIL_X0 + AIL_X1) / 2
        ail = Bagian(BAHAN, res=.0034, segitiga=700); ail.perhalus = 0
        sh = kerat(sayap_elips(s), (min(s * AIL_X0, s * AIL_X1), SW_Y - .1, SW_Z - .4), (max(s * AIL_X0, s * AIL_X1), SW_Y + .1, HZ_A - .006), k=.004)
        ail.tambah(sh, None, 'merah', k=.004)
        ail.cat(daerah(lambda P: np.where(np.abs(P[:, 1] - SW_Y) < .08, 1.46 - np.abs(P[:, 0]), 1.0)), 'merah')
        ail.cat(daerah(lambda P: np.where(np.abs(P[:, 1] - SW_Y) < .08, np.abs(np.abs(P[:, 0]) - 1.42) - .018, 1.0)), 'kuning')
        ail.cat(daerah(lambda P: np.where(np.abs(P[:, 1] - SW_Y) < .08, np.abs(np.abs(P[:, 0]) - 1.3) - .01, 1.0)), 'putih')
        m.pasang(ail, 'aileron_kanan' if s < 0 else 'aileron_kiri')
    rd = Bagian(BAHAN, res=.0030, segitiga=800); rd.perhalus = 0
    rd.tambah(kerat(sirip_elips(), (-.1, .7, -2.2), (.1, 1.6, HZ_T - .006)), None, 'merah', k=.004)
    rd.cat(daerah(lambda P: np.abs(P[:, 1] - 1.30) - .035), 'biru'); rd.cat(daerah(lambda P: np.abs(P[:, 1] - 1.215) - .02), 'kuning')
    m.pasang(rd, 'rudder')
    el = Bagian(BAHAN, res=.0034, segitiga=800); el.perhalus = 0
    el.tambah(kerat(stab_elips(), (-1, .7, -2.2), (1, 1.1, HZ_T - .006)), None, 'badan', k=.004)
    el.cat(daerah(lambda P: .4 - np.abs(P[:, 0])), 'merah')
    m.pasang(el, 'elevator')
    return m


_CACHE = {}
class RodaB(Bagian):
    """Roda dibangun sekali di titik asal, lalu digeser ke tempatnya."""
    def __init__(s, geser):
        super().__init__(BAHAN, res=.0026, segitiga=1500); s.perhalus = 0
        s.geser = np.asarray(geser, float); c = np.zeros(3)
        s.tambah(torus(c, RW - .047, .047, Rx), None, 'ban', k=.003)
        s.tambah(silinder(c - (.045, 0, 0), c + (.045, 0, 0), .088, .012), None, 'putih', k=.004)
        s.tambah(silinder(c - (.062, 0, 0), c + (.062, 0, 0), .02, .005), None, 'krom', k=.004)
        def sektor(P):
            a = np.arctan2(P[:, 2], P[:, 1]); r = np.hypot(P[:, 1], P[:, 2])
            gen = (np.floor(a / (np.pi / 3)).astype(int) % 2 == 0)
            return np.where(gen & (r < .078) & (r > .026) & (np.abs(P[:, 0]) > .03), -1.0, 1.0)
        s.cat(daerah(sektor, (-.1, -.2, -.2), (.1, .2, .2)), 'merah')
    def mesh(s, res=.0026, segitiga=1900):
        if 'w' not in _CACHE: _CACHE['w'] = Bagian.mesh(s, res, segitiga)
        V, F, N, lab = _CACHE['w']
        return V + s.geser, F, N, lab


# ---------------------------------------------------------------- animasi
def kontrol(t, D, bank=0.0, ail=0.0, rud=0.0, elv=0.0):
    return {'aileron_kanan': (-ail, 0, 0), 'aileron_kiri': (ail, 0, 0), 'rudder': (0, rud, 0), 'elevator': (elv, 0, 0)}

def diam_o(t, D=4.0):
    o = {'badan': (.006 * gel(t, D, 1, .3), 0, .01 * gel(t, D, 1)), 'aileron_kanan': (.04 * gel(t, D, 1, 1.0), 0, 0),
         'aileron_kiri': (-.04 * gel(t, D, 1, 1.0), 0, 0), 'elevator': (.03 * gel(t, D, 1, .5), 0, 0), 'rudder': (0, .05 * gel(t, D, 1, 2.0), 0)}
    return o

def diam_(t, D=4.0):
    return gabung(diam_o(t, D))

def meluncur_(t, D=2.4):
    o = diam_o(t * 4.0 / D, 4.0)
    for n in ('roda_depan', 'roda_kanan', 'roda_kiri'): o[n] = (-2 * np.pi * 3 * t / D, 0, 0)
    o['baling'] = (0, 0, 2 * np.pi * 6 * t / D)
    o['badan'] = (.006 * gel(t, D, 6, .3), 0, .006 * gel(t, D, 3, 1.2), 0, .004 * gel(t, D, 6, .9), 0)
    o['rudder'] = (0, .18 * gel(t, D, 1, .4), 0)
    return gabung(o)

def terbang_(t, D=4.0):
    ph = 2 * np.pi * t / D
    bank = .2 * np.sin(ph); rate = np.cos(ph)
    o = {'badan': (-.05 * np.sin(2 * ph + .6), 0, bank, 0, .07 * np.sin(2 * ph + .3), 0),
         'baling': (0, 0, 2 * np.pi * 16 * t / D),
         'aileron_kanan': (-.35 * rate, 0, 0), 'aileron_kiri': (.35 * rate, 0, 0),
         'elevator': (.18 * np.sin(2 * ph - .4), 0, 0), 'rudder': (0, .16 * rate, 0)}
    return gabung(o)

D_S = 5.0
def menyalakan_(t, D=D_S):
    e = amplop(t, D, 1.0, 1.2)
    th = 2 * np.pi * 8 * float(ss(t / D))
    getar = .008 * e * np.sin(2 * np.pi * 14 * t / 1.0) * float(ss(t / 2.0)) * float(ss((D - t) / 1.5))
    o = diam_o(t * 4.0 / D, 4.0)
    o['baling'] = (0, 0, th)
    o['badan'] = (.006 * gel(t, D, 1, .3) + getar, 0, .01 * gel(t, D, 1) + getar * .6, 0, getar * .5, 0)
    o['rudder'] = (0, .1 * e * gel(t, D, 2, .4), 0)
    return gabung(o)

def klip(m=None):
    return [('Diam', 4.0, diam_, True), ('Meluncur', 2.4, meluncur_, True), ('Terbang', 4.0, terbang_, True),
            ('Menyalakan Mesin', D_S, menyalakan_, False)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'pesawat_baling.glb'), m, klip(m), res=.013, segitiga=3600,
                    info={'nama': 'Pesawat Baling-Baling', 'versi': '2.0', 'kategori': 'benda'}))
