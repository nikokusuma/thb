"""hewan_halus.py v2.0 - bantuan untuk hewan berkaki empat yang HALUS: kaki 3 ruas (paha, betis,
kaki), leher & ekor berantai, pola bulu sebagai CAT (bintik, belang, sel) tanpa tonjolan,
serta klip Diam dan Jalan (gaya 'langkah' atau 'pace') dengan ground-lock lembut.

Nama tulang kaki: paha_<depan|belakang>_<kanan|kiri>, betis_..., kaki_...
"""
import numpy as np
from scipy.spatial import cKDTree
from halus import *

SISI = {'kanan': -1, 'kiri': 1}

def kaki_hewan(m, letak, sn, titik, jari, induk, bahan, bahan_kuku, kuku_r, k_lebur=.05):
    """titik = [sendi_atas, sendi_tengah, sendi_bawah, ujung_kaki]; jari = 4 jari-jari."""
    nm = '%s_%s' % (letak, sn)
    t = [np.asarray(p, float) for p in titik]
    m.tulang('paha_' + nm, induk, t[0]); m.tulang('betis_' + nm, 'paha_' + nm, t[1]); m.tulang('kaki_' + nm, 'betis_' + nm, t[2])
    m.tambah(kapsul(t[0], t[1], jari[0], jari[1]), 'paha_' + nm, bahan, k=k_lebur * 1.6, lentur=jari[1] * 1.2)
    m.tambah(kapsul(t[1], t[2], jari[1], jari[2]), 'betis_' + nm, bahan, k=k_lebur, lentur=jari[1] * 1.1)
    m.tambah(kapsul(t[2], t[3] + np.array([0, kuku_r[1], 0]), jari[2], jari[3]), 'kaki_' + nm, bahan, k=k_lebur * .6, lentur=jari[2] * 1.1)
    m.tambah(elips(t[3] + np.array([0, kuku_r[1] * .55, kuku_r[2] * .25]), kuku_r), 'kaki_' + nm, bahan_kuku, k=k_lebur * .4, lentur=.02)
    return nm

def pola_sel(lo, hi, jarak, lebar_garis, seed=7, masker=None):
    """Pola sel (seperti kulit jerapah): negatif = di dalam bercak, garis terang di antara sel."""
    rng = np.random.default_rng(seed)
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    n = np.ceil((hi - lo) / jarak).astype(int) + 1
    g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)
    pts = lo + (g + .2 + .6 * rng.random(g.shape)) * jarak
    tree = cKDTree(pts)
    def fn(P):
        d, _ = tree.query(P, k=2)
        v = lebar_garis - (d[:, 1] - d[:, 0])
        if masker is not None: v = np.where(masker(P), v, 1.0)
        return v
    return daerah(fn, lo, hi)

def pola_belang(sumbu, jarak, lebar, gelombang=.0, masker=None):
    """Belang (zebra/harimau): pita tegak lurus 'sumbu' (indeks 0/1/2) dengan liukan."""
    def fn(P):
        u = P[:, sumbu] + gelombang * np.sin(P[:, 1] * 9) * np.cos(P[:, 2] * 5)
        ph = (u / jarak) % 1.0
        v = np.abs(ph - .5) * jarak - (jarak / 2 - lebar / 2)
        v = -v
        if masker is not None: v = np.where(masker(P), v, 1.0)
        return v
    return daerah(fn)

# ---------------------------------------------------------------- klip
def kaki_list(m):
    return [n[5:] for n in m.names if n.startswith('paha_')]

def pose_jalan4(t, D, kaki, A=.3, gaya='langkah', angkat=1.0):
    """Jalan di tempat. gaya 'langkah' (belakang-kiri, depan-kiri, belakang-kanan, depan-kanan)
    atau 'pace' (dua kaki sisi yang sama bersamaan: jerapah, unta)."""
    fase = {'langkah': {'belakang_kiri': 0, 'depan_kiri': .25, 'belakang_kanan': .5, 'depan_kanan': .75},
            'pace': {'belakang_kiri': 0, 'depan_kiri': .04, 'belakang_kanan': .5, 'depan_kanan': .54}}[gaya]
    o = {}
    for nm in kaki:
        ph = 2 * np.pi * (t / D + fase[nm])
        sw = lembut_pos(np.cos(ph + .3), .25)
        o['paha_' + nm] = (-A * np.sin(ph), 0, 0)
        if nm.startswith('depan'):
            o['betis_' + nm] = (-.12 * sw * angkat, 0, 0)
            o['kaki_' + nm] = (1.05 * sw * angkat, 0, 0)
        else:
            o['betis_' + nm] = (.3 * sw * angkat, 0, 0)
            o['kaki_' + nm] = (-.55 * sw * angkat, 0, 0)
    return o

def klip_jalan4(m, D, extra=None, A=.3, gaya='langkah', nama='Jalan'):
    kk = kaki_list(m)
    def fn(t):
        o = pose_jalan4(t, D, kk, A, gaya)
        return gabung(o, extra(t) if extra else {})
    return (nama, D, fn, True)
