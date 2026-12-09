"""Kipas Angin v2.0 (halus): kipas berdiri putih-biru. Alas bundar, tabung bawah, tiang abu-abu, dan kerah
satu permukaan mulus (tombol = cat). Kepala (rumah motor, tombol putar di atas, kisi ventilasi = cat, leher
yang masuk ke kerah sebagai poros toleh) kaku pada tulang 'kepala'. Kurungan berkubah (jari-jari melengkung,
cincin, lencana tengah) ikut kepala. Baling-baling 3 daun yang terpuntir pada poros motor (tulang 'baling').
Tulang (sama dengan model lama): akar, tiang, kepala, baling.
Klip (nama sama dengan model lama): Diam (baling pelan, kepala mengangguk halus), Berputar (baling cepat),
Menoleh (kepala menoleh kiri-kanan sambil baling berputar).
python3 kipas_angin.py <folder_keluaran>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from halus import *
from bentuk_putar import Kawat, Bubut

BAHAN = {'badan': mat('#f3f1ea', .45), 'biru': mat('#3fa8e1', .4), 'abu': mat('#99a4ad', .35, .6),
         'gelap': mat('#30303f', .6), 'tombol': mat('#ff6c59', .45)}

YK = 1.10                       # tinggi sumbu kepala
ZB = .165                       # bidang baling-baling
R_KURUNG = .262                 # jari-jari kurungan
Z_RIM = .14


def _jarak_garis2(px, pz, titik):
    """Jarak 2D titik (px,pz) ke polyline titik [(x,z),...]."""
    d = np.full(len(px), 1e9)
    for (ax, az), (bx, bz) in zip(titik[:-1], titik[1:]):
        vx, vz = bx - ax, bz - az; L2 = vx * vx + vz * vz
        t = np.clip(((px - ax) * vx + (pz - az) * vz) / L2, 0, 1)
        d = np.minimum(d, np.hypot(px - ax - t * vx, pz - az - t * vz))
    return d


def z_depan(r):     # kubah depan: dari bibir (R, Z_RIM) ke tengah (0, .27)
    u = np.clip(r / R_KURUNG, 0, 1)
    return Z_RIM + .13 * np.sqrt(np.maximum(1 - u ** 2, 0)) ** .8

def z_belakang(r):  # kubah belakang: dari bibir ke depan motor (r .09, z .05)
    return Z_RIM - .09 * np.sin(np.pi / 2 * np.clip((R_KURUNG - r) / (R_KURUNG - .09), 0, 1))


def kurungan():
    """Kurungan berkubah: bibir, jari-jari depan & belakang yang melengkung, cincin konsentris."""
    k = Kawat(BAHAN, 'abu', .0048, sisi=8)
    def titik(r, z, a): return np.stack([r * np.cos(a), YK + r * np.sin(a), z], -1)
    rs = np.linspace(.048, R_KURUNG, 26)
    for i in range(12):
        a = 2 * np.pi * i / 12; k.tambah_jalur(titik(rs, z_depan(rs), np.full_like(rs, a)))
    rb = np.linspace(.084, R_KURUNG, 22)
    for i in range(10):
        a = 2 * np.pi * (i + .5) / 10; k.tambah_jalur(titik(rb, z_belakang(rb), np.full_like(rb, a)))
    A = np.linspace(0, 2 * np.pi, 73)
    for Rk in (.1, .185):
        k.tambah_jalur(titik(np.full_like(A, Rk), np.full_like(A, z_depan(Rk)), A), tutup=True)
    k.tambah_jalur(titik(np.full_like(A, .175), np.full_like(A, z_belakang(.175)), A), tutup=True)
    bibir = Kawat(BAHAN, 'abu', .008, sisi=14)
    A2 = np.linspace(0, 2 * np.pi, 145)
    bibir.tambah_jalur(titik(np.full_like(A2, R_KURUNG + .002), np.full_like(A2, Z_RIM), A2), tutup=True)
    # lencana tengah
    lb = Bagian(BAHAN, res=.0015, segitiga=1800); lb.perhalus = 0
    c = np.array([0, YK, z_depan(0)])
    lb.tambah(silinder(c + (0, 0, -.014), c + (0, 0, .007), .052, .007), None, 'biru', k=.004)
    lb.tambah(elips(c + (0, 0, .007), (.022, .022, .008)), None, 'abu', k=.005)                  # sekrup tengah
    return [k, bibir, lb]


def kepala():
    """Rumah motor (benda putar sumbu Z) dengan alur ventilasi & garis hias sebagai warna profil,
    leher (poros toleh) dan tombol putar di atas."""
    zs = list(-.165 - .1 * np.cos(np.linspace(0, np.pi / 2, 18))) + list(np.linspace(-.165, .135, 46))
    pita = [(-.24, -.231, 'gelap'), (-.217, -.208, 'gelap'), (-.194, -.185, 'gelap'), (.064, .076, 'biru')]
    for z0, z1, _ in pita: zs += [z0, z1]
    zs = np.unique(np.round(zs, 6))
    def r_z(z):
        if z <= -.165: return .084 * np.sin(np.arccos(np.clip((-.165 - z) / .1, -1, 1))) ** .75
        if z <= .03: return .084 + .003 * np.sin(np.pi * (z + .165) / .195)
        return .084 - (.084 - .032) * ss((z - .03) / .105)
    def warna(z):
        for z0, z1, bh in pita:
            if z0 <= z < z1: return bh
        return 'badan'
    prof = [(r_z(z), z, warna((z + zs[min(i + 1, len(zs) - 1)]) / 2)) for i, z in enumerate(zs)]
    prof += [(.028, .142, 'badan'), (.021, .1465, 'badan'), (.014, .149, 'abu'), (.011, .153, 'abu'),
             (.011, .174, 'abu'), (.009, .1775, 'abu'), (.005, .179, 'abu'), (0, .1795, 'abu')]
    rumah = Bubut(BAHAN, prof, c=(0, YK, 0), sumbu=(0, 0, 1), sisi=56)
    leher = Bubut(BAHAN, [(0, .958, 'badan'), (.012, .959, 'badan'), (.02, .962, 'badan'), (.024, .967, 'badan'),
                          (.025, .975, 'badan'), (.025, 1.06, 'badan'), (0, 1.06, 'badan')], sisi=32)
    tombol = Bubut(BAHAN, [(0, YK + .06, 'biru'), (.016, YK + .06, 'biru'), (.016, YK + .09, 'biru'), (.0145, YK + .097, 'biru'),
                           (.01, YK + .1, 'biru'), (0, YK + .101, 'biru')], c=(0, 0, -.085), sisi=24)
    return [rumah, leher, tombol]


def tiang():
    """Tiang teleskop + kerah berlubang (tempat leher kepala berputar) + mulut tabung bawah."""
    t = Bubut(BAHAN, [(0, .45, 'abu'), (.016, .45, 'abu'), (.018, .453, 'abu'), (.018, .926, 'badan'),
                      (.0215, .9268, 'badan'), (.0251, .9295, 'badan'), (.0283, .9333, 'badan'), (.031, .938, 'badan'),
                      (.036, .939, 'badan'), (.0375, .941, 'badan'), (.038, .945, 'badan'), (.038, .982, 'badan'),
                      (.0374, .9862, 'badan'), (.0357, .9889, 'badan'), (.033, .99, 'badan'), (.0295, .9895, 'badan'),
                      (.0285, .987, 'badan'), (.028, .98, 'badan'), (.027, .972, 'badan'), (0, .97, 'badan')], sisi=36)
    mulut = Bubut(BAHAN, [(.034, .468, 'badan'), (.037, .4705, 'badan'), (.0398, .474, 'badan'), (.0415, .48, 'badan'),
                          (.0415, .508, 'badan'), (.0405, .5132, 'badan'), (.0378, .5165, 'badan'), (.033, .518, 'badan'),
                          (.024, .5176, 'badan'), (.0202, .5155, 'badan'), (.0187, .512, 'badan'), (.0185, .5, 'badan')], sisi=40)
    return [t, mulut]


def baling():
    b = Bagian(BAHAN, res=.0014, segitiga=6500); b.perhalus = 0
    c = np.array([0, YK, ZB])
    b.tambah(silinder(c + (0, 0, -.03), c + (0, 0, .028), .042, .014), None, 'biru', k=.006)    # hub
    b.tambah(elips(c + (0, 0, .028), (.04, .04, .024)), None, 'biru', k=.01)
    for i in range(3):
        a = np.pi / 2 + 2 * np.pi * i / 3
        u = np.array([np.cos(a), np.sin(a), 0]); v = np.array([-np.sin(a), np.cos(a), 0])
        p = np.radians(28)
        wx = v * np.cos(p) + np.array([0, 0, 1]) * np.sin(p)                                       # arah lebar (terpuntir)
        nz = np.cross(wx, u)
        R = np.stack([wx, u, nz], 1)
        b.tambah(elips(c + u * .128 + v * .012, (.072, .088, .009), R), None, 'biru', k=.018)
    return b


def buat():
    m = Model('Kipas Angin', BAHAN)
    m.tulang('akar', None, (0, 0, 0)); m.tulang('tiang', 'akar', (0, .06, 0))
    m.tulang('kepala', 'tiang', (0, YK, 0)); m.tulang('baling', 'kepala', (0, YK, ZB))
    # ---- dudukan: satu permukaan mulus
    m.tambah(silinder((0, 0, 0), (0, .062, 0), .24, .028), 'akar', 'badan', k=.01, lentur=.05)
    m.tambah(kapsul((0, .04, 0), (0, .47, 0), .052, .039), 'tiang', 'badan', k=.045, lentur=.05)
    m.kurang(kotak((0, -.2, 0), (1, .4, 1), .001), k=.003)                                       # dasar rata
    for i, (bx, bh) in enumerate(((-.045, 'tombol'), (0, 'abu'), (.045, 'gelap'))):              # tombol (cat)
        m.cat(kotak((bx, .062, .16), (.032, .03, .026), .009), bh)
    m.perhalus = 1; m.sisi_maks = .016
    for b in tiang(): m.pasang(b, 'tiang')
    for b in kepala(): m.pasang(b, 'kepala')
    for b in kurungan(): m.pasang(b, 'kepala')
    m.pasang(baling(), 'baling')
    return m


def klip(m=None):
    def diam(t):    # baling pelan 1 putaran / 4 d, kepala mengangguk halus
        return gabung({'baling': (0, 0, -2 * np.pi * t / 4), 'kepala': (.015 * (1 - np.cos(2 * np.pi * t / 4)), 0, 0)})
    def putar(t):   # 6 putaran / 2 d
        return gabung({'baling': (0, 0, -2 * np.pi * 6 * t / 2)})
    def toleh(t):   # menoleh kiri-kanan (sinus) sambil berputar 12 putaran / 4 d
        return gabung({'kepala': (0, .6 * np.sin(2 * np.pi * t / 4), 0), 'baling': (0, 0, -2 * np.pi * 12 * t / 4)})
    return [('Diam', 4.0, diam, True), ('Berputar', 2.0, putar, True), ('Menoleh', 4.0, toleh, True)]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = buat()
    print(tulis_glb(os.path.join(out, 'kipas_angin.glb'), m, klip(m), res=.0025, segitiga=4000,
                    info={'nama': 'Kipas angin', 'versi': '2.0', 'kategori': 'benda'}))
