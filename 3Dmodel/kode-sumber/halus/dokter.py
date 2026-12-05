"""Dokter v2.0 (halus) - contoh model profesi dengan halus.py + manusia_halus.py.
Jalankan: python3 dokter.py [folder_keluaran]"""
import sys, os, numpy as np
from halus import *
from manusia_halus import *

BAHAN = {
    'kulit': mat('#e0a57f', .55), 'rambut': mat('#3a2618', .7), 'atas': mat('#1d8a8c', .75),
    'bawah': mat('#1b7680', .75), 'jas': mat('#f2f4f6', .65), 'sepatu': mat('#3a404b', .5),
    'mata': mat('#1c1716', .3), 'putih': mat('#ffffff', .4), 'mulut': mat('#9a4740', .6),
    'garis': mat('#c9d0d8', .7), 'biru': mat('#2f6fd1', .5), 'stetoskop': mat('#2b313b', .45),
    'logam': mat('#b8c0c8', .3, .8), 'papan': mat('#9a6a3c', .6), 'kertas': mat('#fbfaf3', .8),
}

def buat():
    m = Model('Dokter', BAHAN)
    c = tubuh(m, dict(jas=True, lengan='panjang', bawah='celana', rambut='pendek'))
    k = c['k']
    # --- detail jas (semua CAT, tanpa tonjolan)
    m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 0]) - (P[:, 1] - 1.19 * k) * .55, 1.19 * k - P[:, 1],
                                              P[:, 1] - 1.45 * k, .02 * k - P[:, 2]]), (-.2, 1.1, 0), (.2, 1.5, .3)), 'atas')
    m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 0]) - (P[:, 1] - 1.34 * k) * .75, 1.34 * k - P[:, 1],
                                              P[:, 1] - 1.45 * k, .02 * k - P[:, 2]]), (-.2, 1.3, 0), (.2, 1.5, .3)), 'kulit')
    m.cat(kotak((.012 * k, 1.0 * k, .14 * k), (.005 * k, .38 * k, .1)), 'garis')                 # belahan jas
    for y in (1.15, 1.05, .95):
        m.cat(elips((.03 * k, y * k, .14 * k), (.009 * k, .009 * k, .06)), 'garis')              # kancing
    m.cat(kotak((.085 * k, 1.315 * k, .13 * k), (.065 * k, .006 * k, .08)), 'garis')            # saku dada
    for s in (-1, 1):
        m.cat(kotak((s * .1 * k, .93 * k, .14 * k), (.075 * k, .006 * k, .1)), 'garis')        # saku bawah
    m.cat(kotak((-.112 * k, 1.27 * k, .12 * k), (.045 * k, .016 * k, .1)), 'biru')             # papan nama
    # --- stetoskop (aksesori kaku di badan, ditempelkan ke permukaan jas)
    jal = [(-.055, 1.2, .14), (-.07, 1.3, .13), (-.085, 1.38, .1), (-.085, 1.44, .03), (-.05, 1.465, -.04), (0, 1.47, -.06)]
    jal = jal + [(-x, y, z) for (x, y, z) in jal[::-1][1:]]
    jal = np.array(jal) * k
    r = .0075 * k
    for _ in range(12):
        d = m.sdf(jal); jal = jal - m.normal(jal) * (d - (r + .004 * k))[:, None]
    st = Bagian(BAHAN, res=.0022, segitiga=1800); st.perhalus = 0
    st.tambah(tabung_jalur(list(jal), r), None, 'stetoskop', k=.004)
    nrm = m.normal(jal[:1])[0]
    p0 = jal[0] - np.array([0, .03, 0]) * k
    st.tambah(kapsul(jal[0], p0, r), None, 'stetoskop', k=.004)
    st.tambah(silinder(p0 - nrm * .002, p0 + nrm * .014 * k, .02 * k, .004), None, 'logam', k=.006)
    pe = jal[-1] - np.array([0, .025, 0]) * k
    st.tambah(kapsul(jal[-1], pe, r * .8), None, 'logam', k=.004)
    st.tambah(elips(pe, .011 * k), None, 'logam', k=.004)
    m.pasang(st, 'badan')
    # --- papan klip di tangan kiri
    sh, el, wr, d, d2 = c['arah_lengan']['kiri']
    n = np.array([-np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])
    zf = np.cross(n, d2); zf *= np.sign(zf[2])
    R = np.stack([n, d2, zf], 1)
    pc = wr + d2 * .2 * k + zf * .0 * k
    pb = Bagian(BAHAN, res=.003, segitiga=1400); pb.perhalus = 1
    pb.tambah(kotak(pc, np.array([.008, .30, .22]) * k, .004, R), None, 'papan', k=.002)
    clip_c = wr + d2 * .07 * k
    pb.tambah(kotak(clip_c, np.array([.016, .035, .07]) * k, .005, R), None, 'logam', k=.004)
    pb.cat(kotak(pc - n * .004 * k + d2 * .01 * k, np.array([.004, .25, .19]) * k, .002, R), 'kertas')
    for i in range(5):
        pb.cat(kotak(pc - n * .006 * k + d2 * (-.06 + .045 * i) * k, np.array([.004, .007, .14]) * k, .001, R), 'garis')
    m.pasang(pb, 'tangan_kiri')
    # --- pena di saku dada (kaki pena menempel ke permukaan jas)
    pa = np.array([[.072, 1.29, .2], [.072, 1.37, .2]]) * k
    for _ in range(10):
        dd = m.sdf(pa); pa = pa - m.normal(pa) * (dd - .006 * k)[:, None]
    pn = Bagian(BAHAN, res=.0018, segitiga=500); pn.perhalus = 0
    pn.tambah(kapsul(pa[0], pa[1], .0055 * k), None, 'biru', k=.002)
    pn.tambah(kapsul(pa[1] - np.array([0, .03, 0]) * k + m.normal(pa[1:])[0] * .006 * k, pa[1] + m.normal(pa[1:])[0] * .006 * k, .002 * k), None, 'logam', k=.002)
    m.pasang(pn, 'badan')
    return m, c

def klip(m, c):
    D = 4.4
    tulis = [(D * (.34 + .07 * i), (.22 if i % 2 else 0)) for i in range(5)]
    memeriksa = aksi(c, 'Memeriksa', D, {
        'lengan_atas_kiri': {'rx': [(0, 0), (1.0, -.38), (D - 1.0, -.38), (D, 0)], 'rz': [(0, 0), (1.0, -.22), (D - 1.0, -.22), (D, 0)]},
        'lengan_bawah_kiri': {'rx': [(0, 0), (1.0, -1.15), (D - 1.0, -1.15), (D, 0)], 'ry': [(0, 0), (1.0, .7), (D - 1.0, .7), (D, 0)]},
        'tangan_kiri': {'ry': [(0, 0), (1.0, .35), (D - 1.0, .35), (D, 0)], 'rx': [(0, 0), (1.0, .25), (D - 1.0, .25), (D, 0)]},
        'lengan_atas_kanan': {'rx': [(0, 0), (.4, 0), (1.3, -.42), (D - .9, -.42), (D, 0)], 'rz': [(0, 0), (1.3, .5), (D - .9, .5), (D, 0)]},
        'lengan_bawah_kanan': {'rx': [(0, 0), (.4, 0), (1.3, -1.2), (D - .9, -1.2), (D, 0)]},
        'tangan_kanan': {'rx': [(0, 0), (1.3, 0)] + tulis + [(D - .9, 0), (D, 0)]},
        'kepala': {'rx': [(0, 0), (1.1, .32), (2.6, .34), (3.0, .14), (3.25, .32), (3.5, .05), (D, 0)], 'ry': [(0, 0), (1.1, .12), (3.5, 0), (D, 0)]},
        'badan': {'rx': [(0, 0), (1.1, .05), (D - .8, .05), (D, 0)]},
    }, masuk=.9, keluar=.9)
    return [diam(c), jalan(c), memeriksa, lambai(c)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m, c = buat()
    info = tulis_glb(os.path.join(out, 'dokter.glb'), m, klip(m, c), ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']), segitiga=12000,
                     info={'nama': 'Dokter', 'versi': '2.0', 'kategori': 'profesi'})
    print(info)
