"""halus.py v2.0 - pembuat model 3D HALUS + rig (skinning lentur) -> GLB.

Beda dengan rig.py v1 (potongan kaku):
  * Bentuk dibuat dari medan jarak (SDF) yang DILEBUR halus (smooth union), lalu
    dijadikan SATU permukaan utuh (marching cubes -> decimation -> diproyeksikan ke
    permukaan). Tidak ada sambungan patah, celah, atau potongan yang menembus.
  * Normal diambil dari gradien SDF -> bayangan mulus tanpa faset.
  * Warna/detail (mata, bintik, kancing, motif) dibuat sebagai CAT (paint): hanya
    mengubah warna permukaan, tidak menambah tonjolan. Batas warna dipotong rapi
    mengikuti garis halus (bukan tangga segitiga).
  * Skinning lentur: tiap verteks punya sampai 4 tulang dengan bobot bertahap di
    sekitar sendi (siku, lutut, pinggang, leher) -> sendi melengkung, tidak patah.
  * Animasi: kurva halus (smootherstep C2, Catmull-Rom, gelombang periodik),
    ground-lock dengan soft-min (tanpa sentakan), 30 fps.

Konvensi: glTF 2.0, Y atas, model menghadap +Z, 1 unit = 1 m, kaki di y = 0,
kanan = -X, kiri = +X. Nama tulang & klip dalam bahasa Indonesia.
"""
import json, struct
import numpy as np
from skimage import measure
import fast_simplification
from scipy import sparse

VERSI = '2.0'
inv = np.linalg.inv

# ---------------------------------------------------------------- matematika
def Tm(x, y, z):
    M = np.eye(4); M[:3, 3] = [x, y, z]; return M
def rotx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def roty(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rotz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def E(rx=0, ry=0, rz=0):
    M = np.eye(4); M[:3, :3] = rotx(rx) @ roty(ry) @ rotz(rz); return M
def O(rx=0, ry=0, rz=0, d=(0, 0, 0)):
    """Offset lokal tulang: rotasi Euler (rad) + geser (m)."""
    return Tm(*d) @ E(rx, ry, rz)
def AA(sumbu_, sudut):
    """Rotasi sumbu-sudut (4x4), mis. memutar tangan sepanjang lengan bawah."""
    a = np.asarray(sumbu_, float); a = a / np.linalg.norm(a); c, s = np.cos(sudut), np.sin(sudut)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    M = np.eye(4); M[:3, :3] = np.eye(3) + s * K + (1 - c) * K @ K; return M
def m2q(R):  # -> (w,x,y,z)
    t = np.trace(R)
    if t > 0:
        S = np.sqrt(t + 1) * 2; q = [.25 * S, (R[2, 1] - R[1, 2]) / S, (R[0, 2] - R[2, 0]) / S, (R[1, 0] - R[0, 1]) / S]
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        S = np.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2]) * 2; q = [(R[2, 1] - R[1, 2]) / S, .25 * S, (R[0, 1] + R[1, 0]) / S, (R[0, 2] + R[2, 0]) / S]
    elif R[1, 1] > R[2, 2]:
        S = np.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2]) * 2; q = [(R[0, 2] - R[2, 0]) / S, (R[0, 1] + R[1, 0]) / S, .25 * S, (R[1, 2] + R[2, 1]) / S]
    else:
        S = np.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1]) * 2; q = [(R[1, 0] - R[0, 1]) / S, (R[0, 2] + R[2, 0]) / S, (R[1, 2] + R[2, 1]) / S, .25 * S]
    q = np.array(q); return q / np.linalg.norm(q)
def sumbu(d, up=(0, 0, 1)):
    """Matriks rotasi 3x3 yang kolom ke-2 (sumbu Y lokal) = arah d."""
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    u = np.asarray(up, float)
    if abs(np.dot(u, d)) > .95: u = np.array([1., 0, 0])
    x = np.cross(d, u); x /= np.linalg.norm(x); z = np.cross(x, d)
    return np.stack([x, d, z], 1)

def srgb(h, a=1.0):
    h = h.lstrip('#'); v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    v = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in v]
    return [v[0], v[1], v[2], a]
def mat(hexc, rough=0.6, metal=0.0, emis=None, a=1.0):
    d = {'base': srgb(hexc, a), 'rough': rough, 'metal': metal}
    if emis: d['emis'] = [min(1.0, c) for c in srgb(emis)[:3]]
    return d

# ---------------------------------------------------------------- bentuk SDF
class Bentuk:
    """Satu bentuk SDF. d(P) -> jarak bertanda (negatif = di dalam). box = (min, max)."""
    def __init__(s, fn, lo, hi): s.fn, s.lo, s.hi = fn, np.asarray(lo, float), np.asarray(hi, float)
    def d(s, P): return s.fn(np.asarray(P, float))

def kapsul(a, b, ra, rb=None):
    """Kerucut bulat (round cone) dari titik a (jari-jari ra) ke b (rb). SDF eksak."""
    rb = ra if rb is None else rb
    a = np.asarray(a, float); b = np.asarray(b, float)
    ba = b - a; l2 = ba @ ba; rr = ra - rb; a2 = l2 - rr * rr; il2 = 1.0 / l2
    def fn(P):
        pa = P - a; y = pa @ ba; z = y - l2
        x2 = np.sum((pa * l2 - np.outer(y, ba)) ** 2, 1); y2 = y * y * l2; z2 = z * z * l2
        k = np.sign(rr) * rr * rr * x2
        d3 = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - ra
        d1 = np.sqrt(x2 + z2) * il2 - rb
        d2 = np.sqrt(x2 + y2) * il2 - ra
        return np.where(np.sign(z) * a2 * z2 > k, d1, np.where(np.sign(y) * a2 * y2 < k, d2, d3))
    r = max(ra, rb)
    return Bentuk(fn, np.minimum(a, b) - r, np.maximum(a, b) + r)

def elips(c, r, R=None):
    """Elipsoid pusat c, jari-jari (rx,ry,rz) pada sumbu lokal R (kolom = sumbu x,y,z)."""
    c = np.asarray(c, float); r = np.asarray(r if np.ndim(r) else [r] * 3, float)
    R = np.eye(3) if R is None else np.asarray(R, float)
    def fn(P):
        q = (P - c) @ R
        k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
        return np.where(k1 > 1e-12, k0 * (k0 - 1) / np.maximum(k1, 1e-12), -r.min())
    e = np.abs(R) @ r
    return Bentuk(fn, c - e, c + e)

def kotak(c, ukuran, rad=0.01, R=None):
    """Balok bersudut bulat. ukuran = panjang sisi (x,y,z), rad = jari-jari sudut."""
    c = np.asarray(c, float); h = np.asarray(ukuran, float) / 2
    R = np.eye(3) if R is None else np.asarray(R, float)
    def fn(P):
        q = np.abs((P - c) @ R) - (h - rad)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - rad
    e = np.abs(R) @ h
    return Bentuk(fn, c - e, c + e)

def silinder(a, b, r, rad=0.005):
    """Silinder dari a ke b, jari-jari r, tepi dibulatkan rad."""
    a = np.asarray(a, float); b = np.asarray(b, float); ba = b - a; L = np.linalg.norm(ba); u = ba / L
    def fn(P):
        pa = P - a; y = pa @ u - L / 2; x = np.linalg.norm(pa - np.outer(pa @ u, u), axis=1)
        q = np.stack([x - (r - rad), np.abs(y) - (L / 2 - rad)], 1)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - rad
    return Bentuk(fn, np.minimum(a, b) - r, np.maximum(a, b) + r)

def torus(c, R_besar, r_kecil, R=None):
    """Donat di bidang XZ lokal."""
    c = np.asarray(c, float); M = np.eye(3) if R is None else np.asarray(R, float)
    def fn(P):
        q = (P - c) @ M
        return np.linalg.norm(np.stack([np.linalg.norm(q[:, [0, 2]], axis=1) - R_besar, q[:, 1]], 1), axis=1) - r_kecil
    e = R_besar + r_kecil
    return Bentuk(fn, c - e, c + e)

def kerucut_elips(y_atas, y_bawah, r_atas, r_bawah, rad=0.01, c=(0, 0)):
    """Tabung berpenampang elips yang meruncing, ujung atas & bawah datar dengan tepi bulat.
    Cocok untuk rok, jas panjang, badan kendaraan. r_* = (rx, rz); c = pusat (x, z)."""
    def fn(P):
        x = P[:, 0] - c[0]; z = P[:, 2] - c[1]; y = P[:, 1]
        t = np.clip((y_atas - y) / (y_atas - y_bawah), 0, 1)
        rx = r_atas[0] + (r_bawah[0] - r_atas[0]) * t; rz = r_atas[1] + (r_bawah[1] - r_atas[1]) * t
        d2 = (np.sqrt((x / rx) ** 2 + (z / rz) ** 2) - 1) * np.minimum(rx, rz)
        dy = np.maximum(y - y_atas, y_bawah - y)
        q0, q1 = d2 + rad, dy + rad
        return np.sqrt(np.maximum(q0, 0) ** 2 + np.maximum(q1, 0) ** 2) + np.minimum(np.maximum(q0, q1), 0) - rad
    r = max(r_atas + r_bawah)
    return Bentuk(fn, (c[0] - r, y_bawah, c[1] - r), (c[0] + r, y_atas, c[1] + r))

def tabung_jalur(titik, r):
    """Pipa halus mengikuti daftar titik (rantai kapsul)."""
    bs = [kapsul(titik[i], titik[i + 1], r) for i in range(len(titik) - 1)]
    def fn(P): return np.min([b.d(P) for b in bs], 0)
    return Bentuk(fn, np.min([b.lo for b in bs], 0), np.max([b.hi for b in bs], 0))

def daerah(fn, lo=(-9, -9, -9), hi=(9, 9, 9)):
    """Bentuk bebas dari fungsi fn(P)->jarak (untuk cat: negatif = dicat)."""
    return Bentuk(fn, lo, hi)

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)

# ---------------------------------------------------------------- kurva animasi
def ss(x):
    """smootherstep C2 (0..1): awal & akhir tanpa sentakan."""
    x = np.clip(x, 0.0, 1.0); return x * x * x * (x * (x * 6 - 15) + 10)
def gel(t, D, k=1, ph=0.0):
    """Gelombang sinus periodik (loop mulus) dengan k putaran per D detik."""
    return np.sin(2 * np.pi * k * t / D + ph)
def lembut_pos(x, e=0.15):
    """max(0,x) yang halus (tanpa sudut tajam)."""
    return 0.5 * (x + np.sqrt(x * x + e * e)) - 0.5 * e
def kunci(t, keys, loop=None):
    """Kurva Catmull-Rom melalui keyframe [(waktu, nilai), ...].
    loop=D -> kurva berulang tiap D detik (kunci pertama = terakhir).
    Tanpa loop: kemiringan 0 di ujung (mulai & berhenti lembut)."""
    ts = np.array([k[0] for k in keys], float); vs = np.array([k[1] for k in keys], float)
    if loop:
        t = t % loop
    if t <= ts[0]: return float(vs[0])
    if t >= ts[-1]: return float(vs[-1])
    i = int(np.searchsorted(ts, t) - 1); i = max(0, min(i, len(ts) - 2))
    def tan(j):
        if loop and (j == 0 or j == len(ts) - 1):
            a, b = len(ts) - 2, 1
            return (vs[b] - vs[a]) / ((ts[b] - ts[0]) + (ts[-1] - ts[a]))
        if j == 0 or j == len(ts) - 1: return 0.0
        return (vs[j + 1] - vs[j - 1]) / (ts[j + 1] - ts[j - 1])
    h = ts[i + 1] - ts[i]; u = (t - ts[i]) / h
    m0, m1 = tan(i) * h, tan(i + 1) * h
    u2, u3 = u * u, u * u * u
    return float((2 * u3 - 3 * u2 + 1) * vs[i] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * vs[i + 1] + (u3 - u2) * m1)
def amplop(t, D, masuk=0.5, keluar=0.5):
    """0 -> 1 -> 0 dengan transisi smootherstep (untuk klip aksi yang kembali ke pose Diam)."""
    return float(ss(t / masuk) * ss((D - t) / keluar))
def gabung(*offs, kerangka=None):
    """Jumlahkan beberapa kamus sudut {tulang: (rx,ry,rz[,dx,dy,dz])} -> kamus offset matriks.
    kerangka = {tulang: R3x3}: sudut dibaca pada sumbu anggota tubuh (x = engsel, y = sepanjang
    tulang, z = depan), mis. siku miring tetap menekuk seperti engsel."""
    tot = {}
    for o in offs:
        for k, v in o.items():
            v = list(v) + [0] * (6 - len(v))
            tot[k] = [a + b for a, b in zip(tot.get(k, [0] * 6), v)]
    out = {}
    for k, v in tot.items():
        M = O(v[0], v[1], v[2], (v[3], v[4], v[5]))
        if kerangka and k in kerangka:
            Rf = np.eye(4); Rf[:3, :3] = kerangka[k]; M = Rf @ M @ Rf.T
        out[k] = M
    return out
def skala_tulang(off, sk):
    """Tambahkan skala ke offset hasil gabung(): sk = {tulang: s atau (sx, sy, sz)} (pada sumbu lokal tulang).
    Dipakai untuk organ yang mengembang (paru-paru, lambung, kerongkongan) dan partikel yang muncul/hilang.
    Skala diam (pose ikat) yang bukan 1 diatur dengan model.skala_awal = {tulang: s}."""
    for k, s in sk.items():
        s = (s, s, s) if np.ndim(s) == 0 else s
        M = np.array(off.get(k, np.eye(4)), float); M[:3, :3] = M[:3, :3] @ np.diag(s); off[k] = M
    return off
def kerangka_anggota(arah, depan=(0, 0, 1)):
    """Kerangka anggota tubuh: y = berlawanan arah tulang (ke induk), z = depan, x = engsel."""
    y = -np.asarray(arah, float); y /= np.linalg.norm(y)
    z = np.asarray(depan, float); z = z - (z @ y) * y; z /= np.linalg.norm(z)
    return np.stack([np.cross(y, z), y, z], 1)
def skala(o, f):
    return {k: tuple(f * x for x in v) for k, v in o.items()}

# ---------------------------------------------------------------- model
class Model:
    def __init__(s, nama, mats):
        s.nama, s.mats = nama, mats
        s.names, s.parent, s.bind = [], {}, {}
        s.tambah_list, s.kurang_list, s.cat_list = [], [], []
        s.aksesori = []   # (Model-bagian, tulang)
        s.matidx = {k: i for i, k in enumerate(mats)}

    # tulang
    def tulang(s, n, p, pos):
        s.names.append(n); s.parent[n] = p; s.bind[n] = Tm(*pos)
    def W0(s): return {n: s.bind[n] for n in s.names}
    def anak(s, n): return [c for c in s.names if s.parent[c] == n]
    def fk(s, off=None):
        off = off or {}; W0 = s.W0(); W = {}
        for n in s.names:
            p = s.parent[n]
            w = W0[n] if p is None else W[p] @ inv(W0[p]) @ W0[n]
            W[n] = w @ off[n] if n in off else w
        return W

    # bentuk
    def tambah(s, bentuk, tulang, bahan, k=0.03, lentur=0.05, prioritas=0.0):
        """Tambah bentuk yang dilebur halus (k = jari-jari leburan, m).
        lentur = lebar daerah peralihan bobot di sekitar bentuk ini (m).
        prioritas (m) = lapisan luar (jas, rok) menang warna bila permukaannya berdekatan."""
        s.tambah_list.append(dict(b=bentuk, tulang=tulang, mat=s.matidx[bahan], k=k, lentur=lentur, pr=prioritas))
    def kurang(s, bentuk, k=0.01):
        s.kurang_list.append(dict(b=bentuk, k=k))
    def cat(s, bentuk, bahan):
        """Cat permukaan (tanpa menambah bentuk). Urutan: yang terakhir menimpa."""
        s.cat_list.append(dict(b=bentuk, mat=s.matidx[bahan]))
    def pasang(s, bagian, tulang):
        """Aksesori kaku (Model lain tanpa tulang) yang ikut satu tulang, mis. alat di tangan."""
        s.aksesori.append((bagian, tulang))

    # medan jarak
    def sdf(s, P, per_bentuk=False):
        D = np.stack([t['b'].d(P) for t in s.tambah_list])
        u = D[0].copy()
        for i in range(1, len(D)): u = smin(u, D[i], s.tambah_list[i]['k'])
        for t in s.kurang_list: u = smax(u, -t['b'].d(P), t['k'])
        return (u, D) if per_bentuk else u
    def label(s, P, D=None):
        if D is None: D = np.stack([t['b'].d(P) for t in s.tambah_list])
        mats = np.array([t['mat'] for t in s.tambah_list])
        pr = np.array([t.get('pr', 0.0) for t in s.tambah_list])[:, None]
        lab = mats[np.argmin(D - pr, 0)]
        for c in s.cat_list:
            lab = np.where(c['b'].d(P) < 0, c['mat'], lab)
        return lab
    def normal(s, P, eps=6e-4):
        g = np.zeros_like(P)
        for i in range(3):
            e = np.zeros(3); e[i] = eps
            g[:, i] = s.sdf(P + e) - s.sdf(P - e)
        n = np.linalg.norm(g, axis=1, keepdims=True); return g / np.maximum(n, 1e-12)

    # jadi mesh
    def mesh(s, res=0.008, segitiga=20000, chunk=400000):
        lo = np.min([t['b'].lo for t in s.tambah_list], 0) - 3 * res
        hi = np.max([t['b'].hi for t in s.tambah_list], 0) + 3 * res
        n = np.ceil((hi - lo) / res).astype(int) + 1
        xs, ys, zs = [lo[i] + np.arange(n[i]) * res for i in range(3)]
        G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
        vol = np.empty(len(G), np.float32)
        for i in range(0, len(G), chunk): vol[i:i + chunk] = s.sdf(G[i:i + chunk])
        vol = vol.reshape(n)
        V, F, _, _ = measure.marching_cubes(vol, 0.0, spacing=(res, res, res))
        V = V + lo
        for _ in range(3):                                  # mesh besar kadang perlu > 1 putaran pengurangan
            if len(F) <= segitiga * 1.1: break
            V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), 1 - segitiga / len(F))
        V = V.astype(float)
        for _ in range(3):                                  # tempelkan verteks ke permukaan halus
            d = s.sdf(V); V = V - s.normal(V) * d[:, None]
        N = s.normal(V)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if ((fn * N[F[:, 0]]).sum(1) > 0).mean() < .5: F = F[:, ::-1].copy()   # segitiga menghadap keluar
        smax = getattr(s, 'sisi_maks', None)    # opsional: segitiga besar di dekat cat dipecah dulu (bidang datar)
        for _ in range(6 if smax else 0):
            Lm = np.max([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 0)
            C = V[F].mean(1)
            dekat = np.min([np.abs(c['b'].d(C)) for c in s.cat_list], 0) < np.maximum(Lm, 2 * smax)
            mk = (Lm > smax) & dekat
            if not mk.any(): break
            V, F, N = s._pecah(V, F, N, mk)
        for _ in range(getattr(s, 'perhalus', 2)): V, F, N = s._perhalus_batas(V, F, N, res)
        V, F, N = s._potong_warna(V, F, N)
        lab = s.label(V[F].mean(1))
        return V, F, N, lab

    def _perhalus_batas(s, V, F, N, res=0.008):
        """Pecah segitiga di dekat batas warna (1->4, tetangga 1->2/3, tanpa celah) agar
        detail kecil seperti kancing, garis, mata tetap tajam."""
        C = V[F].mean(1); L = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
        labs = s.label(np.vstack([C, V[F].reshape(-1, 3)])); lc = labs[:len(F)]; lv = labs[len(F):].reshape(-1, 3)
        near = np.zeros(len(F), bool)
        for c in s.cat_list:
            dc = c['b'].d(C); near |= np.abs(dc) < L * .7
            dv = c['b'].d(V[F].reshape(-1, 3)).reshape(-1, 3)
            near |= ((dv < 0) != (dc < 0)[:, None]).any(1)
        near &= L > res * .9
        return s._pecah(V, F, N, near)

    def _pecah(s, V, F, N, near):
        """Pecah segitiga bertanda 1->4 (tetangga 1->2/1->3, tanpa celah); titik baru ditempel ke permukaan."""
        if not near.any(): return V, F, N
        e = np.sort(np.vstack([F[near][:, [0, 1]], F[near][:, [1, 2]], F[near][:, [2, 0]]]), 1)
        E = np.unique(e, axis=0)
        M = (V[E[:, 0]] + V[E[:, 1]]) / 2
        for _ in range(3): M = M - s.normal(M) * s.sdf(M)[:, None]
        base = len(V); V = np.vstack([V, M]); N = np.vstack([N, s.normal(M)])
        key = {(int(a), int(b)): base + i for i, (a, b) in enumerate(E)}
        def mid(a, b):
            return key.get((a, b) if a < b else (b, a), -1)
        out = []
        for a, b, c_ in F.tolist():
            m_ = [mid(a, b), mid(b, c_), mid(c_, a)]; n_ = sum(x >= 0 for x in m_)
            if n_ == 0: out.append((a, b, c_)); continue
            if n_ == 3:
                ab, bc, ca = m_; out += [(a, ab, ca), (ab, b, bc), (ca, bc, c_), (ab, bc, ca)]; continue
            # putar agar pola standar
            vs = [a, b, c_]; ms = m_
            for r in range(3):
                if n_ == 1 and ms[0] >= 0: break
                if n_ == 2 and ms[2] < 0: break
                vs = vs[1:] + vs[:1]; ms = ms[1:] + ms[:1]
            a, b, c_ = vs; ab, bc, ca = ms
            if n_ == 1: out += [(a, ab, c_), (ab, b, c_)]
            else: out += [(ab, b, bc), (a, ab, bc), (a, bc, c_)]
        return V, np.array(out, np.int64), N

    def _potong_warna(s, V, F, N):
        """Belah segitiga di batas warna supaya garis batas halus (bukan bergerigi)."""
        for m in np.unique(s.label(V)):
            inside = s.label(V) == m
            cnt = inside[F].sum(1)
            mix = np.where((cnt == 1) | (cnt == 2))[0]
            if len(mix) == 0: continue
            keep = np.ones(len(F), bool); keep[mix] = False
            Fm = F[mix]; Im = inside[Fm]
            # putar supaya verteks "sendiri" ada di posisi 0 (urutan siklik tetap)
            lone = np.where(Im.sum(1) == 1, np.argmax(Im, 1), np.argmin(Im, 1))
            r = np.stack([lone, (lone + 1) % 3, (lone + 2) % 3], 1)
            Fr = np.take_along_axis(Fm, r, 1)
            ea = np.sort(Fr[:, [0, 1]], 1); eb = np.sort(Fr[:, [0, 2]], 1)
            E = np.unique(np.vstack([ea, eb]), axis=0)
            pa, pb = V[E[:, 0]], V[E[:, 1]]; ia = inside[E[:, 0]]
            lo_, hi_ = np.zeros(len(E)), np.ones(len(E))
            for _ in range(8):
                mid = (lo_ + hi_) / 2
                P = pa + (pb - pa) * mid[:, None]
                same = (s.label(P) == m) == ia
                lo_ = np.where(same, mid, lo_); hi_ = np.where(same, hi_, mid)
            tt = (lo_ + hi_) / 2
            NP = pa + (pb - pa) * tt[:, None]
            NN = N[E[:, 0]] * (1 - tt[:, None]) + N[E[:, 1]] * tt[:, None]
            NN /= np.linalg.norm(NN, axis=1, keepdims=True)
            base = len(V); V = np.vstack([V, NP]); N = np.vstack([N, NN])
            key = {(int(a), int(b)): base + i for i, (a, b) in enumerate(E)}
            pab = np.array([key[(int(a), int(b))] for a, b in ea]); pac = np.array([key[(int(a), int(b))] for a, b in eb])
            a, b, c = Fr[:, 0], Fr[:, 1], Fr[:, 2]
            new = np.vstack([np.stack([a, pab, pac], 1), np.stack([pab, b, c], 1), np.stack([pab, c, pac], 1)])
            F = np.vstack([F[keep], new])
        return V, F, N

    def bobot(s, V, F, haluskan=8):
        """Bobot skinning lentur: tiap bentuk menyumbang ke tulangnya dengan peluruhan
        halus sejauh 'lentur'; hanya tulang induk/anak dari pemilik yang boleh ikut."""
        nb = len(s.names); bidx = {n: i for i, n in enumerate(s.names)}
        D = np.stack([t['b'].d(V) for t in s.tambah_list])
        Wb = np.zeros((len(V), nb))
        for i, t in enumerate(s.tambah_list):
            w = 1 - ss(np.maximum(D[i], 0) / t['lentur'])
            j = bidx[t['tulang']]; Wb[:, j] = np.maximum(Wb[:, j], w)
        own = np.array([bidx[s.tambah_list[i]['tulang']] for i in np.argmin(D, 0)])
        allow = np.zeros((nb, nb), bool)
        for n in s.names:
            i = bidx[n]; allow[i, i] = True
            if s.parent[n]: allow[i, bidx[s.parent[n]]] = True
            for c in s.anak(n): allow[i, bidx[c]] = True
        Wb *= allow[own]
        Wb[np.arange(len(V)), own] = np.maximum(Wb[np.arange(len(V)), own], 1e-3)
        # haluskan di atas graf mesh
        e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
        A = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V), len(V)))
        A = ((A + A.T) > 0).astype(float)
        deg = np.asarray(A.sum(1)).ravel(); deg[deg == 0] = 1
        A = sparse.diags(1 / deg) @ A
        Wb /= Wb.sum(1, keepdims=True)
        for _ in range(haluskan): Wb = 0.5 * Wb + 0.5 * (A @ Wb)
        # 4 terbesar, dinormalkan
        if nb < 4: Wb = np.hstack([Wb, np.zeros((len(V), 4 - nb))])    # model < 4 tulang: lengkapi kolom
        top = np.argsort(-Wb, 1)[:, :4]
        w4 = np.take_along_axis(Wb, top, 1); w4[w4 < 0.01] = 0
        w4 /= w4.sum(1, keepdims=True)
        return top.astype(np.uint8), w4

# ---------------------------------------------------------------- tulis GLB
def _q8(w4):
    """Bobot -> ubyte ternormalisasi yang jumlahnya tepat 255."""
    q = np.round(w4 * 255).astype(int)
    diff = 255 - q.sum(1); i = np.argmax(q, 1)
    q[np.arange(len(q)), i] += diff
    return np.clip(q, 0, 255).astype(np.uint8)

def tulis_glb(path, model, klip, res=0.008, segitiga=20000, fps=30, ground=None, info=None):
    """klip = [(nama, detik, fn(t)->{tulang: offset4x4}, loop:bool)].
    fn boleh menambah '_angkat': meter (naik setelah ground-lock, untuk lompat) dan
    '_bebas': True (tanpa ground-lock, mis. duduk dengan akar diturunkan).
    ground = (daftar_tulang_kaki, tinggi) -> geser tubuh agar kaki terendah menapak (soft-min).
    Mengembalikan ringkasan dict."""
    names = model.names; idx = {n: i for i, n in enumerate(names)}
    skala_awal = {k: (tuple(v) if np.ndim(v) else (v, v, v)) for k, v in getattr(model, 'skala_awal', {}).items()}
    V, F, N, lab = model.mesh(res, segitiga)
    J4, W4 = model.bobot(V, F)
    for kait in getattr(model, 'kait_bobot', []): J4, W4 = kait(model, V, J4, W4)
    parts = []  # (V, N, J4, W4, F, mat)
    for m in np.unique(lab):
        f = F[lab == m]; used = np.unique(f); remap = -np.ones(len(V), int); remap[used] = np.arange(len(used))
        parts.append((V[used], N[used], J4[used], W4[used], remap[f], int(m)))
    for bag, tl in model.aksesori:
        v, f, n, lb = bag.mesh(bag._res, bag._segitiga)
        bi = idx[tl]
        for m in np.unique(lb):
            ff = f[lb == m]; used = np.unique(ff); remap = -np.ones(len(v), int); remap[used] = np.arange(len(used))
            j4 = np.zeros((len(used), 4), np.uint8); j4[:, 0] = bi
            w4 = np.zeros((len(used), 4)); w4[:, 0] = 1
            parts.append((v[used], n[used], j4, w4, remap[ff], model.matidx[bag._bahan_nama[m]]))

    buf = bytearray(); views = []; accs = []
    def add_view(data, target=None):
        while len(buf) % 4: buf.append(0)
        views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(data), **({'target': target} if target else {})})
        buf.extend(data); return len(views) - 1
    def add_acc(data, comp, typ, count, target=None, mn=None, mx=None, norm=False):
        a = {'bufferView': add_view(data, target), 'componentType': comp, 'type': typ, 'count': count}
        if mn is not None: a['min'] = mn; a['max'] = mx
        if norm: a['normalized'] = True
        accs.append(a); return len(accs) - 1

    matnames = list(model.mats.keys()); materials = []
    for k in matnames:
        m = model.mats[k]
        d = {'name': k, 'pbrMetallicRoughness': {'baseColorFactor': m['base'], 'metallicFactor': m['metal'], 'roughnessFactor': m['rough']}}
        if 'emis' in m: d['emissiveFactor'] = m['emis']
        if m['base'][3] < 1: d['alphaMode'] = 'BLEND'
        if m.get('dua_sisi'): d['doubleSided'] = True
        materials.append(d)
    prims = []; nv = 0; nt = 0
    for (v, n, j4, w4, f, mi) in parts:
        v = v.astype(np.float32); n = n.astype(np.float32); nv += len(v); nt += len(f)
        ind = f.reshape(-1).astype(np.uint16 if len(v) < 65535 else np.uint32)
        prims.append({'attributes': {
            'POSITION': add_acc(v.tobytes(), 5126, 'VEC3', len(v), 34962, v.min(0).tolist(), v.max(0).tolist()),
            'NORMAL': add_acc(n.tobytes(), 5126, 'VEC3', len(n), 34962),
            'JOINTS_0': add_acc(np.where(_q8(w4) > 0, j4, 0).astype(np.uint8).tobytes(), 5121, 'VEC4', len(v), 34962),
            'WEIGHTS_0': add_acc(_q8(w4).tobytes(), 5121, 'VEC4', len(v), 34962, norm=True)},
            'indices': add_acc(ind.tobytes(), 5123 if ind.dtype == np.uint16 else 5125, 'SCALAR', len(ind), 34963),
            'material': mi})
    W0 = model.W0()
    ibm = np.array([inv(W0[n]).T.reshape(-1) for n in names], np.float32)
    ibm_acc = add_acc(ibm.tobytes(), 5126, 'MAT4', len(names))
    children = {n: [] for n in names}
    for n in names:
        if model.parent[n]: children[model.parent[n]].append(idx[n])
    nodes = []
    for n in names:
        p = model.parent[n]; L = W0[n] if p is None else inv(W0[p]) @ W0[n]
        d = {'name': n, 'translation': [float(x) for x in L[:3, 3]]}
        if n in skala_awal: d['scale'] = [float(x) for x in skala_awal[n]]
        if children[n]: d['children'] = children[n]
        nodes.append(d)
    mesh_node = len(nodes)
    nodes.append({'name': model.nama, 'mesh': 0, 'skin': 0})
    roots = [idx[n] for n in names if model.parent[n] is None]

    def pose(fn, t):
        off = dict(fn(t)); angkat = off.pop('_angkat', 0.0); bebas = off.pop('_bebas', False)
        W = model.fk(off)
        if ground and not bebas:
            kaki, y0 = ground
            hs = np.array([W[f][1, 3] for f in kaki]); b = 0.012   # soft-min: perpindahan tumpuan mulus
            m = -b * np.log(np.sum(np.exp(-(hs - hs.min()) / b))) + hs.min()
            W = {k: (Tm(0, y0 - m, 0) @ w) for k, w in W.items()}
        if angkat: W = {k: (Tm(0, angkat, 0) @ w) for k, w in W.items()}   # lompatan (setelah menapak)
        return W
    animations = []
    for cname, dur, fn, loop in klip:
        Nf = int(round(dur * fps)); times = np.arange(Nf + 1, dtype=np.float32) / fps; times[-1] = dur
        Ws = [pose(fn, 0.0 if (loop and k == Nf) else min(k / fps, dur)) for k in range(Nf + 1)]
        t_acc = add_acc(times.tobytes(), 5126, 'SCALAR', Nf + 1, None, [0.0], [float(dur)])
        samplers, channels = [], []
        for n in names:
            p = model.parent[n]; T = []; Q = []; S = []
            for W in Ws:
                L = W[n] if p is None else inv(W[p]) @ W[n]
                sk = np.linalg.norm(L[:3, :3], axis=0); S.append(sk)          # skala (lihat skala_tulang)
                T.append(L[:3, 3]); q = m2q(L[:3, :3] / sk); Q.append([q[1], q[2], q[3], q[0]])
            Q = np.array(Q, np.float32)
            for k in range(1, len(Q)):
                if np.dot(Q[k], Q[k - 1]) < 0: Q[k] = -Q[k]
            T = np.array(T, np.float32)
            rest = (W0[n] if p is None else inv(W0[p]) @ W0[n])[:3, 3]
            if p is None or p == names[0] or np.abs(T - rest).max() > 1e-5:
                samplers.append({'input': t_acc, 'output': add_acc(T.tobytes(), 5126, 'VEC3', len(T)), 'interpolation': 'LINEAR'})
                channels.append({'sampler': len(samplers) - 1, 'target': {'node': idx[n], 'path': 'translation'}})
            samplers.append({'input': t_acc, 'output': add_acc(Q.tobytes(), 5126, 'VEC4', len(Q)), 'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers) - 1, 'target': {'node': idx[n], 'path': 'rotation'}})
            S = np.array(S, np.float32)
            if np.abs(S - np.array(skala_awal.get(n, (1, 1, 1)), np.float32)).max() > 1e-5:
                samplers.append({'input': t_acc, 'output': add_acc(S.tobytes(), 5126, 'VEC3', len(S)), 'interpolation': 'LINEAR'})
                channels.append({'sampler': len(samplers) - 1, 'target': {'node': idx[n], 'path': 'scale'}})
        animations.append({'name': cname, 'samplers': samplers, 'channels': channels})
    gj = {'asset': {'version': '2.0', 'generator': 'halus.py v%s (Claude)' % VERSI, **({'extras': info} if info else {})},
          'scene': 0, 'scenes': [{'nodes': roots + [mesh_node]}], 'nodes': nodes,
          'meshes': [{'name': model.nama, 'primitives': prims}], 'materials': materials,
          'skins': [{'joints': list(range(len(names))), 'inverseBindMatrices': ibm_acc, 'skeleton': roots[0]}],
          'animations': animations, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}]}
    js = json.dumps(gj, separators=(',', ':'), ensure_ascii=False).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    bn = bytes(buf) + b'\0' * ((4 - len(buf) % 4) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bn))
    out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bn), 0x004E4942) + bn
    open(path, 'wb').write(out)
    return {'kb': len(out) // 1024, 'verteks': nv, 'segitiga': nt, 'tulang': len(names), 'klip': [k[0] for k in klip]}

class Bagian(Model):
    """Aksesori kaku (alat, topi keras, papan) dibuat dengan SDF yang sama, tanpa tulang."""
    def __init__(s, mats_model, res=0.004, segitiga=3000):
        super().__init__('bagian', mats_model)
        s._res, s._segitiga = res, segitiga
        s._bahan_nama = {i: k for k, i in s.matidx.items()}

def glb_ke_gltf(glb_path, gltf_path):
    """Ubah GLB menjadi .gltf (JSON dengan buffer base64 tertanam) - untuk model yang alamatnya .gltf
    (mis. kaktus.gltf, gajah.gltf) supaya aplikasi yang memakai alamat lama tetap jalan."""
    import base64
    b = open(glb_path, 'rb').read()
    L = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + L].decode())
    off = 20 + L; bl = struct.unpack('<I', b[off:off + 4])[0]
    binb = b[off + 8: off + 8 + bl]
    j['buffers'] = [{'byteLength': j['buffers'][0]['byteLength'],
                     'uri': 'data:application/octet-stream;base64,' + base64.b64encode(binb[:j['buffers'][0]['byteLength']]).decode()}]
    open(gltf_path, 'w').write(json.dumps(j, separators=(',', ':'), ensure_ascii=False))
