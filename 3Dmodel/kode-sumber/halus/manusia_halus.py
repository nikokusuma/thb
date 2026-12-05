"""manusia_halus.py v2.0 - tubuh manusia HALUS (satu permukaan utuh) dengan 18 tulang standar
(sama dengan model orang lama: akar, pinggul, badan, kepala, bahu/lengan_atas/lengan_bawah/
tangan, paha/betis/kaki x kanan/kiri) + klip standar Diam, Jalan, Lambai dan pembuat klip aksi.

Pakai:
    from halus import *; from manusia_halus import *
    m = Model('Dokter', BAHAN)               # BAHAN harus punya: kulit, rambut, atas, bawah, sepatu, mata, putih
    cfg = tubuh(m, dict(lengan='panjang', bawah='celana', rambut='pendek'))
    klip = [diam(cfg), jalan(cfg), lambai(cfg), aksi(cfg, 'Memasak', 3.0, {...})]
    tulis_glb('x.glb', m, klip, ground=(['kaki_kanan','kaki_kiri'], cfg['y_kaki']))

Pose ikat (bind) = A-pose (lengan 30 derajat dari badan) agar lengan tidak melebur dengan pinggul.
Klip Diam menurunkan lengan ke posisi santai."""
import numpy as np
from halus import *

SISI = {'kanan': -1, 'kiri': 1}

def tubuh(m, cfg=None):
    c = dict(tinggi=1.72, lengan='panjang', bawah='celana', rambut='pendek', jas=False,
             bahu_lebar=1.0, perut=1.0, kepala=1.0, sudut_a=0.52, lengan_bahan=None)
    c.update(cfg or {})
    hk = c['kepala']
    if c.get('tinggi_total'):                     # tinggi sampai ujung rambut (m), mis. anak 1.28
        k = c['tinggi_total'] / (1.645 + .165 * hk)
    else:
        k = c['tinggi'] / 1.72
    c['k'] = k
    def P(x, y, z): return np.array([x, y, z]) * k
    HC = P(0, 1.645, .005)
    def H(x, y, z): return HC + np.array([x, y, z]) * k * hk     # titik relatif pusat kepala
    # ---- tulang
    m.tulang('akar', None, (0, 0, 0))
    m.tulang('pinggul', 'akar', P(0, .95, 0))
    m.tulang('badan', 'pinggul', P(0, 1.08, 0))
    m.tulang('kepala', 'badan', P(0, 1.525, 0))
    a = c['sudut_a']; c['arah_lengan'] = {}
    for sn, s in SISI.items():
        bw = c['bahu_lebar']
        sh = P(s * .185 * bw, 1.405, -.01)
        d = np.array([s * np.sin(a), -np.cos(a), 0.0])
        el = sh + d * .275 * k
        d2 = d + np.array([0, 0, .12]); d2 /= np.linalg.norm(d2)
        wr = el + d2 * .245 * k
        m.tulang('bahu_' + sn, 'badan', P(s * .07, 1.42, -.01))
        m.tulang('lengan_atas_' + sn, 'bahu_' + sn, sh)
        m.tulang('lengan_bawah_' + sn, 'lengan_atas_' + sn, el)
        m.tulang('tangan_' + sn, 'lengan_bawah_' + sn, wr)
        hip = P(s * .092, .90, 0); kn = P(s * .098, .49, .005); an = P(s * .1, .09, -.01)
        m.tulang('paha_' + sn, 'pinggul', hip)
        m.tulang('betis_' + sn, 'paha_' + sn, kn)
        m.tulang('kaki_' + sn, 'betis_' + sn, an)
        c['arah_lengan'][sn] = (sh, el, wr, d, d2)
        c.setdefault('kerangka', {})
        c['kerangka']['lengan_bawah_' + sn] = kerangka_anggota(d2)
        c['kerangka']['tangan_' + sn] = kerangka_anggota(d2)
    c['y_kaki'] = .09 * k
    atas = 'jas' if c['jas'] else 'atas'
    lb_atas = c['lengan_bahan'] or atas
    # ---- kepala & leher
    m.tambah(elips(HC, np.array([.115, .13, .122]) * k * hk), 'kepala', 'kulit', k=.02, lentur=.02)
    m.tambah(elips(H(0, -.06, .03), np.array([.085, .07, .085]) * k * hk), 'kepala', 'kulit', k=.05, lentur=.02)
    m.tambah(kapsul(P(0, 1.44, -.005), np.array([0, max(1.56 * k, HC[1] - .09 * k * hk), 0]), .047 * k), 'kepala', 'kulit', k=.03, lentur=.06)
    m.tambah(elips(H(0, -.013, .113), np.array([.018, .026, .022]) * k * hk), 'kepala', 'kulit', k=.012, lentur=.01)
    for s_ in (-1, 1):
        m.tambah(elips(H(s_ * .113, -.01, -.01), np.array([.018, .032, .024]) * k * hk), 'kepala', 'kulit', k=.012, lentur=.01)
    # ---- badan
    bw = c['bahu_lebar']; pr = c['perut']
    m.tambah(elips(P(0, 1.27, 0), np.array([.165 * bw, .18, .11]) * k), 'badan', atas, k=.04, lentur=.07, prioritas=.01)
    m.tambah(kapsul(P(-.15 * bw, 1.385, -.01), P(.15 * bw, 1.385, -.01), .062 * k), 'badan', atas, k=.05, lentur=.06)
    m.tambah(elips(P(0, 1.12, .0), np.array([.148 * pr, .12, .098 * pr]) * k), 'badan', atas, k=.05, lentur=.08, prioritas=.01)
    m.tambah(elips(P(0, .97, 0), np.array([.155, .11, .1]) * k), 'pinggul', 'jas' if c['jas'] else 'bawah', k=.05, lentur=.08)
    # ---- lengan & tangan
    for sn, s in SISI.items():
        sh, el, wr, d, d2 = c['arah_lengan'][sn]
        lb = lb_atas if c['lengan'] == 'panjang' else 'kulit'
        mid = sh + (el - sh) * .55; rm = (.052 + (.044 - .052) * .55) * k
        m.tambah(kapsul(sh, mid, .052 * k, rm), 'lengan_atas_' + sn, lb_atas if c['lengan'] != 'tanpa' else 'kulit', k=.03, lentur=.05)
        m.tambah(kapsul(mid, el, rm, .044 * k), 'lengan_atas_' + sn, lb, k=.01, lentur=.05)
        m.tambah(kapsul(el, wr, .043 * k, .036 * k), 'lengan_bawah_' + sn, lb, k=.025, lentur=.05)
        n = np.array([-s * np.cos(c['sudut_a']), -np.sin(c['sudut_a']), 0.0])   # telapak menghadap badan
        zf = np.cross(n, d2); zf *= np.sign(zf[2]) if zf[2] != 0 else 1
        R = np.stack([n, d2, zf], 1)
        m.tambah(kapsul(wr - d2 * .01 * k, wr + d2 * .035 * k, .031 * k), 'tangan_' + sn, 'kulit', k=.02, lentur=.03)
        m.tambah(elips(wr + d2 * .075 * k, np.array([.022, .058, .043]) * k, R), 'tangan_' + sn, 'kulit', k=.02, lentur=.03)
        t0 = wr + d2 * .045 * k + zf * .03 * k
        m.tambah(kapsul(t0, t0 + d2 * .035 * k + zf * .018 * k + n * .008 * k, .014 * k, .012 * k), 'tangan_' + sn, 'kulit', k=.012, lentur=.02)
        if c['lengan'] == 'panjang':   # manset lengan
            m.cat(kapsul(wr - d2 * .03 * k, wr - d2 * .005 * k, .05 * k), lb)
    # ---- kaki
    for sn, s in SISI.items():
        hip = P(s * .092, .90, 0); kn = P(s * .098, .49, .005); an = P(s * .1, .09, -.01)
        bawah = c['bawah']
        mid = hip + (kn - hip) * .4; rm = (.082 + (.058 - .082) * .4) * k
        m.tambah(kapsul(hip, mid, .082 * k, rm), 'paha_' + sn, 'kulit' if bawah == 'rok' else 'bawah', k=.04, lentur=.06)
        m.tambah(kapsul(mid, kn, rm, .058 * k), 'paha_' + sn, 'bawah' if bawah == 'celana' else 'kulit', k=.01, lentur=.06)
        m.tambah(kapsul(kn, an + P(0, .02, 0), .056 * k, .04 * k), 'betis_' + sn, 'bawah' if bawah == 'celana' else 'kulit', k=.03, lentur=.05)
        m.tambah(elips(P(s * .1, .042, .04), np.array([.056, .055, .118]) * k), 'kaki_' + sn, 'sepatu', k=.025, lentur=.025)
    m.kurang(kotak((0, -.1, 0), (3, .2, 3), .001), k=.006)       # telapak rata di lantai
    if c['bawah'] == 'rok' or c['jas']:
        y_atas, y_bawah = (1.02 * k, (.80 if c['jas'] else c.get('rok_bawah', .62)) * k)
        r_bawah = (.19 if c['jas'] else .2) * k
        mt = 'jas' if c['jas'] else 'bawah'
        rl = c.get('rok_lebar', 1.0)
        rb = (.176 * k, .114 * k) if c['jas'] else (.2 * k * rl, .15 * k * rl)
        m.tambah(kerucut_elips(1.05 * k, y_bawah, (.138 * k, .09 * k), rb, .014 * k), 'pinggul', mt, k=.008, lentur=.06, prioritas=.012)
        m.rok = dict(prim=len(m.tambah_list) - 1, y_atas=y_atas - .1 * k, y_bawah=y_bawah)
        m.kait_bobot = [bobot_rok]
    # ---- rambut
    r = c['rambut']
    if r != 'botak':
        m.tambah(elips(H(0, .07, -.03), np.array([.124, .095, .125]) * k * hk), 'kepala', 'rambut', k=.02, lentur=.02)
        m.tambah(elips(H(0, .005, -.06), np.array([.118, .11, .095]) * k * hk), 'kepala', 'rambut', k=.02, lentur=.02)
    if r == 'sanggul':
        m.tambah(elips(H(0, .055, -.135), np.array([.06, .06, .055]) * k * hk), 'kepala', 'rambut', k=.03, lentur=.02)
    if r == 'kuncir':
        m.tambah(kapsul(H(0, .045, -.125), H(0, -.085, -.175), .045 * k * hk, .03 * k * hk), 'kepala', 'rambut', k=.03, lentur=.02)
    if r == 'kuncir_dua':                         # dua kuncir di samping (anak perempuan)
        for s_ in (-1, 1):
            m.tambah(kapsul(H(s_ * .12, .02, -.05), H(s_ * .155, -.07, -.06), .042 * k * hk, .036 * k * hk), 'kepala', 'rambut', k=.025, lentur=.02)
            m.cat(torus(H(s_ * .127, .0, -.052), .03 * k * hk, .012 * k * hk, sumbu((s_ * .35, -1, 0), (0, 0, 1))), c.get('ikat_bahan', 'bawah'))
    if r in ('panjang', 'sebahu'):
        dy = -.2 if r == 'panjang' else -.115
        m.tambah(elips(H(0, dy * .6, -.065), np.array([.125, abs(dy) * .9 + .06, .075]) * k * hk), 'kepala', 'rambut', k=.03, lentur=.02)
    # ---- wajah (cat, tanpa tonjolan)
    for s_ in (-1, 1):
        e = H(s_ * .042, .003, .113)
        m.cat(elips(e, np.array([.0155, .021, .035]) * k * hk), 'mata')
        m.cat(elips(e + np.array([.005, .007, 0]) * k * hk, np.array([.0048, .0048, .04]) * k * hk), 'putih')
        m.cat(elips(H(s_ * .047, .042, .107), np.array([.026, .006, .04]) * k * hk), 'rambut')     # alis
        if 'pipi' in m.matidx:
            m.cat(elips(H(s_ * .07, -.035, .095), np.array([.016, .011, .04]) * k * hk), 'pipi')
    # mulut tersenyum: pita tipis melengkung
    yM = HC[1] - .06 * k * hk; kh = k * hk
    m.cat(daerah(lambda P_: np.maximum(np.abs(P_[:, 1] - (yM + 6 * (P_[:, 0] / kh) ** 2 * kh)) - .0045 * kh,
                                       np.abs(P_[:, 0]) - .026 * kh) + np.where(P_[:, 2] > .08 * kh, 0, 1),
                 (-.1, yM - .05, 0), (.1, yM + .05, .3)), 'mulut')
    return c

# ---------------------------------------------------------------- bobot rok/jas
def bobot_rok(m, V, J4, W4):
    """Ujung rok/jas ikut paha kiri/kanan secara bertahap -> tidak tertembus kaki saat jalan."""
    if not hasattr(m, 'rok'): return J4, W4
    r = m.rok; t = m.tambah_list[r['prim']]
    D = np.stack([q['b'].d(V) for q in m.tambah_list]); own = np.argmin(D, 0) == r['prim']
    bidx = {n: i for i, n in enumerate(m.names)}
    f = ss((r['y_atas'] - V[:, 1]) / (r['y_atas'] - r['y_bawah'])) * .75
    for sn, s in SISI.items():
        side = 1 / (1 + np.exp(-(s * V[:, 0]) / .025))
        w = f * side
        sel = own & (w > .01)
        for i in np.where(sel)[0]:
            ws = dict(zip(J4[i].tolist(), W4[i].tolist()))
            pj = bidx['paha_' + sn]; pp = bidx['pinggul']
            ws = {kk: vv * (1 - w[i]) for kk, vv in ws.items()}
            ws[pj] = ws.get(pj, 0) + w[i]
            items = sorted(ws.items(), key=lambda x: -x[1])[:4]
            tot = sum(v for _, v in items)
            J4[i] = [kk for kk, _ in items] + [0] * (4 - len(items))
            W4[i] = [v / tot for _, v in items] + [0] * (4 - len(items))
    return J4, W4

# ---------------------------------------------------------------- klip
def _istirahat(s):
    """Sudut lengan santai (dari A-pose)."""
    return {'lengan_atas': (0, 0, -s * .40), 'lengan_bawah': (-.16, 0, 0), 'tangan': (0, 0, -s * .04)}

def pose_diam(t, D=4.0):
    o = {'badan': (-.018 * gel(t, D), 0, 0), 'pinggul': (0, 0, .012 * gel(t, D, 1, .4)),
         'kepala': (.02 * gel(t, D, 2, .3), .07 * gel(t, D, 1, .9), 0)}
    for sn, s in SISI.items():
        r = _istirahat(s)
        o['bahu_' + sn] = (0, 0, s * .015 * gel(t, D))
        o['lengan_atas_' + sn] = (r['lengan_atas'][0] + .03 * gel(t, D, 1, s * .6), 0, r['lengan_atas'][2])
        o['lengan_bawah_' + sn] = (r['lengan_bawah'][0] - .025 * gel(t, D, 1, s * .6 - .5), 0, 0)
        o['tangan_' + sn] = r['tangan']
    return o

def diam(cfg, D=4.0):
    return ('Diam', D, lambda t: gabung(pose_diam(t, D), kerangka=cfg['kerangka']), True)

def pose_jalan(t, D=1.1, A=.42, lari=False):
    ph0 = 2 * np.pi * t / D; o = {}
    sp = 1.6 if lari else 1.0
    o['pinggul'] = (0, .10 * sp * np.sin(ph0), .035 * np.cos(2 * ph0))
    o['badan'] = (.045 * sp + .015 * np.cos(2 * ph0), -.13 * sp * np.sin(ph0), -.02 * np.cos(2 * ph0))
    o['kepala'] = (.03 + .015 * np.cos(2 * ph0 + .5), .05 * np.sin(ph0), 0)
    for sn, s in SISI.items():
        ph = ph0 + (0 if sn == 'kanan' else np.pi)
        th = -A * sp * np.sin(ph) - .04
        kn = .1 + (.85 + .5 * lari) * lembut_pos(np.cos(ph + .35), .2) + .08 * lembut_pos(np.sin(ph - .2), .2)
        ft = -(th + kn) * .92 + .28 * lembut_pos(-np.sin(ph + .5), .2) - .1 * lembut_pos(np.sin(ph - .3), .2)
        o['paha_' + sn] = (th, -s * .02, 0)
        o['betis_' + sn] = (kn, 0, 0)
        o['kaki_' + sn] = (ft, 0, 0)
        r = _istirahat(s)
        arm = .36 * sp * np.sin(ph - .25)
        o['lengan_atas_' + sn] = (arm, 0, r['lengan_atas'][2] + s * .03)
        o['lengan_bawah_' + sn] = (-.22 - (.25 + .6 * lari) * lembut_pos(-np.sin(ph - .6), .2) - .5 * lari, 0, 0)
        o['tangan_' + sn] = (.1 * np.sin(ph - .8), 0, r['tangan'][2])
        o['bahu_' + sn] = (0, 0, s * .02 * np.cos(ph))
    return o

def jalan(cfg, D=1.1):
    return ('Jalan', D, lambda t: gabung(pose_jalan(t, D), kerangka=cfg['kerangka']), True)

def lari(cfg, D=0.7):
    return ('Lari', D, lambda t: gabung(pose_jalan(t, D, A=.5, lari=True), kerangka=cfg['kerangka']), True)

def aksi(cfg, nama, D, kunci_tulang, dasar=pose_diam, masuk=.5, keluar=.5, loop=False, putar=None, D_dasar=4.0):
    """Klip aksi: pose dasar (Diam) + kurva kunci tiap tulang, masuk/keluar lembut.
    kunci_tulang = {'lengan_atas_kanan': {'rx': [(t, v), ...], 'rz': [...]}, ...}"""
    ax = {'rx': 0, 'ry': 1, 'rz': 2, 'dx': 3, 'dy': 4, 'dz': 5}
    def fn(t):
        e = 1.0 if loop else amplop(t, D, masuk, keluar)
        add = {}
        for b, curves in kunci_tulang.items():
            v = [0.0] * 6
            for a_, keys in curves.items(): v[ax[a_]] = e * kunci(t, keys, D if loop else None)
            add[b] = tuple(v)
        tb = t if loop else t * D_dasar / D     # pose dasar tepat satu putaran -> awal = akhir
        off = gabung(dasar(tb), add, kerangka=cfg['kerangka'])
        for b, (ax_, keys) in (putar or {}).items():   # putaran sepanjang sumbu bebas (mis. lengan)
            off[b] = off.get(b, np.eye(4)) @ AA(ax_, e * kunci(t, keys, D if loop else None))
        return off
    return (nama, D, fn, loop)

def lambai(cfg, D=2.6, sisi='kanan'):
    s = SISI[sisi]
    T = [(0, 0), (D * .5, 0), (D, 0)]
    w = [(i * D / 10, (.32 if i % 2 else -.32) if 2 <= i <= 8 else 0) for i in range(11)]
    return aksi(cfg, 'Lambai', D, {
        'lengan_atas_' + sisi: {'rz': [(0, 0), (D * .25, s * 1.5), (D * .75, s * 1.5), (D, 0)],
                                'rx': [(0, 0), (D * .25, -.25), (D * .75, -.25), (D, 0)]},
        'lengan_bawah_' + sisi: {'rz': [(t, (s * 1.3 + v) if 0 < t < D else 0) for t, v in w]},
        'tangan_' + sisi: {'rz': [(t + .08, v * .6) for t, v in w[:-1]] + [(D, 0)]},
        'kepala': {'rz': [(0, 0), (D * .3, -s * .08), (D * .7, -s * .08), (D, 0)], 'rx': [(0, 0), (D * .4, -.05), (D, 0)]},
        'badan': {'rz': [(0, 0), (D * .3, -s * .03), (D * .7, -s * .03), (D, 0)]},
    }, masuk=.45, keluar=.55)


def lompat(cfg, D=1.0, tinggi=.22):
    """Lompat di tempat (loop): jongkok -> melesat -> melayang -> mendarat lembut."""
    def fn(t):
        u = t / D
        jongkok = kunci(u, [(0, 0), (.25, 1), (.38, -.15), (.72, -.1), (.85, .8), (1.0, 0)])
        naik = tinggi * np.sin(np.pi * np.clip((u - .36) / .5, 0, 1)) ** 1.2
        o = pose_diam(t * 4.0 / D)
        o['badan'] = (.25 * jongkok, 0, 0); o['kepala'] = (-.12 * jongkok, 0, 0)
        for sn, s in SISI.items():
            o['paha_' + sn] = (-.85 * max(jongkok, 0) + .1 * min(jongkok, 0), 0, 0)
            o['betis_' + sn] = (1.4 * max(jongkok, 0) + .25 * (naik > .02) * ss(naik / tinggi), 0, 0)
            o['kaki_' + sn] = (-.55 * max(jongkok, 0) + .35 * ss(naik / tinggi), 0, 0)
            r = _istirahat(s)
            ayun = kunci(u, [(0, 0), (.25, .6), (.45, -1.5), (.7, -1.15), (.88, .3), (1.0, 0)])
            o['lengan_atas_' + sn] = (ayun, 0, r['lengan_atas'][2] + s * .45 * ss(naik / tinggi))
            o['lengan_bawah_' + sn] = (-.35, 0, 0)
        off = gabung(o, kerangka=cfg['kerangka']); off['_angkat'] = float(naik)
        return off
    return ('Lompat', D, fn, True)

def duduk(cfg, D=3.0):
    """Duduk santai di kursi (loop): paha mendatar, betis tegak, tangan di paha."""
    k = cfg['k']
    turun = -(0.90 - 0.52) * k
    def fn(t):
        o = {'akar': (0, 0, 0, 0, turun, 0), 'badan': (.04 - .015 * gel(t, D), 0, 0), 'pinggul': (0, 0, 0),
             'kepala': (.03 * gel(t, D, 1, .5), .08 * gel(t, D, 1, 1.2), 0)}
        for sn, s in SISI.items():
            o['paha_' + sn] = (-1.5, -s * .06, 0)
            o['betis_' + sn] = (1.5, 0, 0)
            o['kaki_' + sn] = (0, 0, 0)
            o['lengan_atas_' + sn] = (-.18 + .02 * gel(t, D, 1, s), 0, -s * .46)
            o['lengan_bawah_' + sn] = (-.8, 0, 0)
            o['tangan_' + sn] = (.15, 0, 0)
            o['bahu_' + sn] = (0, 0, s * .012 * gel(t, D))
        off = gabung(o, kerangka=cfg['kerangka']); off['_bebas'] = True
        return off
    return ('Duduk', D, fn, True)
