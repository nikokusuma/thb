"""orang_umum.py v2.0 - pembuat cepat model orang halus (manusia & profesi) dari konfigurasi."""
import os, sys, numpy as np
from halus import *
from manusia_halus import *

DASAR = {'mata': '#1c1716', 'putih': '#ffffff', 'mulut': '#9a4740', 'pipi': '#e8958a', 'garis': '#c9d0d8'}

def bahan(warna, kasar=None):
    """warna = {nama_bahan: '#hex'}; semua bahan wajib tersedia."""
    w = dict(DASAR); w.update(warna); kasar = kasar or {}
    return {k: mat(v, kasar.get(k, .6 if k not in ('mata', 'putih') else .35)) for k, v in w.items()}

def kaus_kaki(m, c, atas=.3, bahan='kaos'):
    k = c['k']
    m.cat(daerah(lambda P: np.maximum(P[:, 1] - atas * k, .1 * k - P[:, 1]), (-1, 0, -1), (1, 1, 1)), bahan)

def kancing(m, c, ys, x=0.0, z=.14, r=.008, bahan='kancing'):
    k = c['k']
    for y in ys: m.cat(elips((x * k, y * k, z * k), (r * k, r * k, .06)), bahan)

def sabuk(m, c, y=1.05, lebar=.028, bahan='sabuk'):
    k = c['k']
    m.cat(daerah(lambda P: np.maximum(np.abs(P[:, 1] - y * k) - lebar * k / 2, np.abs(P[:, 0]) - .18 * k), (-1, (y - .1) * k, -1), (1, (y + .1) * k, 1)), bahan)

def dasi(m, c, bahan='dasi'):
    k = c['k']
    m.cat(daerah(lambda P: np.maximum.reduce([np.abs(P[:, 0]) - (.011 * k + (1.40 * k - P[:, 1]) * .06), 1.19 * k + np.abs(P[:, 0]) - P[:, 1],
                                              P[:, 1] - 1.405 * k, .02 * k - P[:, 2]]), (-.1, 1.1 * k, 0), (.1, 1.45 * k, .4)), bahan)

def saku(m, c, x=.085, y=1.31, bahan='garis'):
    k = c['k']
    m.cat(kotak((x * k, y * k, .13 * k), (.06 * k, .006 * k, .08)), bahan)

KLIP = {'Diam': diam, 'Jalan': jalan, 'Lari': lari, 'Lompat': lompat, 'Lambai': lambai, 'Duduk': duduk}

def tulis(m, c, nama_klip, path, kategori, nama, ekstra=None, segitiga=12000):
    ekstra = ekstra or {}
    kl = [ekstra[n] if n in ekstra else KLIP[n](c) for n in nama_klip]
    return tulis_glb(path, m, kl, ground=(['kaki_kanan', 'kaki_kiri'], c['y_kaki']), segitiga=segitiga,
                     info={'nama': nama, 'versi': '2.0', 'kategori': kategori})
