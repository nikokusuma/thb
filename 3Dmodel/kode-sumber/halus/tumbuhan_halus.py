"""tumbuhan_halus.py - pembantu halus.py untuk TUMBUHAN (banyak batang/daun tipis).

* ModelTumbuhan: sama dengan Model, tetapi medan jarak (SDF) hanya dihitung di dalam kotak
  batas tiap bentuk (+ jari-jari leburan). Hasilnya sama persis di dekat permukaan, tetapi jauh
  lebih cepat, sehingga daun tipis bisa dibuat dengan resolusi rapat.
* pita(...): daun / bilah pipih yang melengkung mulus (penampang elips pipih yang meruncing,
  boleh sedikit cekung seperti talang), mengikuti kurva Catmull-Rom.
* kurva_buka(...): titik kurva Catmull-Rom terbuka yang rapat.
"""
import numpy as np
from skimage import measure
import fast_simplification
from halus import *


def kurva_buka(titik, n=8):
    """Catmull-Rom terbuka melalui titik kontrol (k,d) -> titik rapat ((k-1)*n+1, d)."""
    P = np.asarray(titik, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for u in np.linspace(0, 1, n, endpoint=False):
            u2, u3 = u * u, u * u * u
            out.append(.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    out.append(P[-2])
    return np.array(out)


def pita(titik, lebar, tebal, sisi=(1, 0, 0), lekuk=0.0, n=8):
    """Daun/bilah pipih mulus.
    titik = titik kontrol garis tengah (pangkal -> ujung); lebar, tebal = setengah lebar dan
    setengah tebal di tiap titik kontrol (angka atau daftar); sisi = arah lebar daun (vektor atau
    daftar vektor per titik); lekuk = kecekungan (talang) daun, 0 = rata."""
    T = np.asarray(titik, float); k = len(T)
    lb = np.broadcast_to(np.asarray(lebar, float), (k,)); tb = np.broadcast_to(np.asarray(tebal, float), (k,))
    sv = np.asarray(sisi, float)
    if sv.ndim == 1: sv = np.tile(sv, (k, 1))
    C = kurva_buka(T, n)
    W = kurva_buka(np.c_[lb, tb, sv], n)
    w, h, S = np.maximum(W[:, 0], 1e-4), np.maximum(W[:, 1], 1e-4), W[:, 2:5]
    tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    S = S - (S * tg).sum(1, keepdims=True) * tg; S /= np.linalg.norm(S, axis=1, keepdims=True)
    Nn = np.cross(tg, S)
    A, B = C[:-1], C[1:]; AB = B - A; L2 = (AB * AB).sum(1); Ln = np.sqrt(L2)

    def fn(P):
        best = np.full(len(P), np.inf); j = np.zeros(len(P), int); hh = np.zeros(len(P)); raw = np.zeros(len(P))
        for i in range(len(A)):
            r = P - A[i]; t0 = (r @ AB[i]) / L2[i]; t = np.clip(t0, 0, 1)
            d2 = ((r - t[:, None] * AB[i]) ** 2).sum(1)
            m = d2 < best; best[m] = d2[m]; j[m] = i; hh[m] = t[m]; raw[m] = t0[m]
        a0 = j; a1 = j + 1; f = hh[:, None]
        c = A[a0] + f * AB[a0]
        ww = w[a0] * (1 - hh) + w[a1] * hh; th = h[a0] * (1 - hh) + h[a1] * hh
        s_ = S[a0] * (1 - f) + S[a1] * f; n_ = Nn[a0] * (1 - f) + Nn[a1] * f
        r = P - c
        a = (r * s_).sum(1); b = (r * n_).sum(1) - lekuk * a * a / np.maximum(ww, 1e-4)
        k0 = np.sqrt((a / ww) ** 2 + (b / th) ** 2); k1 = np.sqrt((a / ww ** 2) ** 2 + (b / th ** 2) ** 2)
        d = np.where(k1 > 1e-12, k0 * (k0 - 1) / np.maximum(k1, 1e-12), -np.minimum(ww, th))
        along = np.where(j == 0, -raw * Ln[0], 0) + np.where(j == len(A) - 1, (raw - 1) * Ln[-1], 0)
        along = np.maximum(along, 0)
        return np.where(along > 0, np.where(d > 0, np.hypot(d, along), along), d)
    e = max(lb.max(), tb.max())
    return Bentuk(fn, C.min(0) - e, C.max(0) + e)


class ModelTumbuhan(Model):
    """Model dengan SDF jarang (sparse): tiap bentuk hanya dihitung di dekat kotak batasnya."""
    tepi = 0.004   # jarak tambahan (m) di luar kotak batas tempat SDF dihitung eksak

    def _d(s, t, P):
        b = t['b']; m = s.tepi + t.get('k', 0)
        if (b.hi - b.lo).max() > 5: return b.d(P)
        q = np.maximum(np.maximum(b.lo - P, P - b.hi), 0)
        near = (q <= m).all(1)
        d = np.linalg.norm(q, axis=1)
        if near.any(): d[near] = b.d(P[near])
        return d

    def sdf(s, P, per_bentuk=False):
        P = np.asarray(P, float)
        D = [s._d(t, P) for t in s.tambah_list]
        u = D[0].copy()
        for i in range(1, len(D)): u = smin(u, D[i], s.tambah_list[i]['k'])
        for t in s.kurang_list: u = smax(u, -s._d(t, P), t['k'])
        return (u, np.stack(D)) if per_bentuk else u

    def label(s, P, D=None):
        if D is None: D = np.stack([s._d(t, P) for t in s.tambah_list])
        return Model.label(s, P, D)

    def mesh(s, res=0.008, segitiga=20000, chunk=400000):
        if getattr(s, 'ekstra', None) and not getattr(s, '_dalam', False):
            s._dalam = True
            try: return s.mesh_lengkap(res, segitiga)
            finally: s._dalam = False
        lo = np.min([t['b'].lo for t in s.tambah_list], 0) - 3 * res
        hi = np.max([t['b'].hi for t in s.tambah_list], 0) + 3 * res
        n = np.ceil((hi - lo) / res).astype(int) + 1
        ax = [lo[i] + np.arange(n[i]) * res for i in range(3)]
        vol = np.full(tuple(n), 1.0, np.float32)

        def sub(b, m):
            i0 = np.clip(np.floor((b.lo - m - lo) / res).astype(int), 0, n - 1)
            i1 = np.clip(np.ceil((b.hi + m - lo) / res).astype(int) + 1, 1, n)
            return tuple(slice(i0[i], i1[i]) for i in range(3)), i0, i1

        def isi(b, m, op):
            sl, i0, i1 = sub(b, m)
            G = np.stack(np.meshgrid(ax[0][sl[0]], ax[1][sl[1]], ax[2][sl[2]], indexing='ij'), -1)
            shp = G.shape[:3]; G = G.reshape(-1, 3)
            d = np.empty(len(G), np.float32)
            for i in range(0, len(G), chunk): d[i:i + chunk] = b.d(G[i:i + chunk])
            vol[sl] = op(vol[sl], d.reshape(shp))

        first = True
        for t in s.tambah_list:
            k = t['k']
            if first: isi(t['b'], s.tepi + k, lambda v, d: np.minimum(v, d)); first = False
            else: isi(t['b'], s.tepi + k, lambda v, d, k=k: smin(v, d, k).astype(np.float32))
        for t in s.kurang_list:
            k = t['k']; isi(t['b'], s.tepi + k, lambda v, d, k=k: smax(v, -d, k).astype(np.float32))
        V, F, _, _ = measure.marching_cubes(vol, 0.0, spacing=(res, res, res))
        V = V + lo
        if len(F) > segitiga:
            V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), 1 - segitiga / len(F))
            V = V.astype(float)
        for _ in range(3):
            d = s.sdf(V); V = V - s.normal(V) * d[:, None]
        N = s.normal(V)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if ((fn * N[F[:, 0]]).sum(1) > 0).mean() < .5: F = F[:, ::-1].copy()
        smaks = getattr(s, 'sisi_maks', None)    # bagi sisi yang panjang (segitiga jadi seragam)
        for _ in range(12 if smaks else 0):
            E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
            E = np.unique(E, axis=0)
            E = E[np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) > smaks]
            if getattr(s, 'sisi_maks_cat', False) and len(E) and s.cat_list:   # hanya di dekat batas cat
                Mp = (V[E[:, 0]] + V[E[:, 1]]) / 2; Lm = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
                E = E[np.min([np.abs(c['b'].d(Mp)) for c in s.cat_list], 0) < Lm + smaks]
            if not len(E): break
            V, F, N = s._bagi_sisi(V, F, N, E)
        for _ in range(getattr(s, 'perhalus', 2)): V, F, N = s._perhalus_batas(V, F, N, res)
        V, F, N = s._potong_warna(V, F, N)
        lab = s.label(V[F].mean(1))
        if getattr(s, 'rapikan', 0): V, N = s._rapikan_lipatan(V, F, N, s.rapikan)
        return V, F, N, lab

    def _rapikan_lipatan(s, V, F, N, putaran=8):
        """Opsional (s.rapikan = jumlah putaran): segitiga terlipat di lekukan sempit (mis. pangkal
        akar, pertemuan batang dan tajuk) dirapikan: titik-titiknya beserta tetangga diratakan
        (Laplacian) lalu ditempel lagi ke permukaan halus, sampai tidak ada yang terbalik."""
        from scipy import sparse
        e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
        A = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V), len(V)))
        A = ((A + A.T) > 0).astype(float).tocsr()
        deg = np.asarray(A.sum(1)).ravel(); deg[deg == 0] = 1
        for _ in range(putaran):
            fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            fa = np.linalg.norm(fn, axis=1); fu = fn / np.maximum(fa, 1e-12)[:, None]
            cmin = np.min([(fu * N[F[:, i]]).sum(1) for i in range(3)], 0)
            bad = ((fn * N[F].sum(1)).sum(1) <= 0) | (fa < 1e-12) | (cmin < getattr(s, 'rapikan_cos', -2))
            if not bad.any(): break
            sel = np.zeros(len(V), bool); sel[F[bad].ravel()] = True
            for _ in range(2): sel = sel | (A @ sel.astype(float) > 0)
            idx = np.where(sel)[0]
            M = (A[idx] @ V) / deg[idx, None]
            P = V[idx] * .3 + M * .7
            for _ in range(3): P = P - s.normal(P) * s.sdf(P)[:, None]
            V = V.copy(); V[idx] = P; N = N.copy(); N[idx] = s.normal(P)
        return V, N

    def _bagi_sisi(s, V, F, N, E):
        """Bagi dua sisi-sisi E (tanpa celah); titik baru ditempel ke permukaan halus."""
        M = (V[E[:, 0]] + V[E[:, 1]]) / 2
        for _ in range(3): M = M - s.normal(M) * s.sdf(M)[:, None]
        base = len(V); V = np.vstack([V, M]); N = np.vstack([N, s.normal(M)])
        key = {(int(a), int(b)): base + i for i, (a, b) in enumerate(E)}
        def mid(a, b): return key.get((a, b) if a < b else (b, a), -1)
        out = []
        for a, b, c_ in F.tolist():
            m_ = [mid(a, b), mid(b, c_), mid(c_, a)]; n_ = sum(x >= 0 for x in m_)
            if n_ == 0: out.append((a, b, c_)); continue
            if n_ == 3:
                ab, bc, ca = m_; out += [(a, ab, ca), (ab, b, bc), (ca, bc, c_), (ab, bc, ca)]; continue
            vs = [a, b, c_]; ms = m_
            for r in range(3):
                if n_ == 1 and ms[0] >= 0: break
                if n_ == 2 and ms[2] < 0: break
                vs = vs[1:] + vs[:1]; ms = ms[1:] + ms[:1]
            a, b, c_ = vs; ab, bc, ca = ms
            if n_ == 1: out += [(a, ab, c_), (ab, b, c_)]
            else: out += [(ab, b, bc), (a, ab, bc), (a, bc, c_)]
        return V, np.array(out, np.int64), N

    # ------------------------------------------------------------ jaring analitik (daun tipis, bulir)
    def tambah_mesh(s, V, F, N, bahan, tulang, bobot=None):
        """Tambah jaring analitik yang mulus (dari pita_mesh / tabung_mesh / elips_mesh).
        tulang = nama tulang (bobot 1) atau daftar nama; bobot = larik (n_verteks, len(tulang))."""
        if not hasattr(s, 'ekstra'): s.ekstra = []
        nm = [tulang] if isinstance(tulang, str) else list(tulang)
        W = np.ones((len(V), 1)) if bobot is None else np.asarray(bobot, float)
        s.ekstra.append((np.asarray(V, float), np.asarray(F, np.int64), np.asarray(N, float), s.matidx[bahan], nm, W))

    def mesh_lengkap(s, res, segitiga):
        V, F, N, lab = ModelTumbuhan.mesh(s, res, segitiga)
        s._nS, s._nFS = len(V), len(F)
        for (v, f, n, mi, nm, w) in getattr(s, 'ekstra', []):
            F = np.vstack([F, f + len(V)]); V = np.vstack([V, v]); N = np.vstack([N, n])
            lab = np.r_[lab, np.full(len(f), mi)]
        return V, F, N, lab

    def bobot(s, V, F, haluskan=8):
        nS, nFS = getattr(s, '_nS', len(V)), getattr(s, '_nFS', len(F))
        J4, W4 = Model.bobot(s, V[:nS], F[:nFS], haluskan)
        bidx = {n: i for i, n in enumerate(s.names)}
        Js, Ws = [J4], [W4]
        for (v, f, n, mi, nm, w) in getattr(s, 'ekstra', []):
            j = np.zeros((len(v), 4), np.uint8); ww = np.zeros((len(v), 4))
            k = min(4, len(nm))
            top = np.argsort(-w, 1)[:, :k]
            for c in range(k):
                j[:, c] = np.array([bidx[x] for x in nm])[top[:, c]]
                ww[:, c] = np.take_along_axis(w, top[:, c:c + 1], 1)[:, 0]
            ww /= ww.sum(1, keepdims=True)
            Js.append(j); Ws.append(ww)
        return np.vstack(Js).astype(np.uint8), np.vstack(Ws)


def _normal_rata(V, F):
    n = np.zeros_like(V)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for i in range(3): np.add.at(n, F[:, i], fn)
    L = np.linalg.norm(n, axis=1, keepdims=True)
    return n / np.maximum(L, 1e-12)


def _arahkan(V, F, N):
    """Balik tiap segitiga yang menghadap berlawanan dengan normal verteksnya."""
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    bad = (fn * N[F].sum(1)).sum(1) < 0
    F = F.copy(); F[bad] = F[bad][:, ::-1]
    return F


def _grid_faces(nu, nv, offset=0, tutup_v=False):
    F = []
    for i in range(nu - 1):
        for j in range(nv - (0 if tutup_v else 1)):
            a = offset + i * nv + j; b = offset + i * nv + (j + 1) % nv
            c = a + nv; d = b + nv
            F += [(a, c, b), (b, c, d)]
    return np.array(F, np.int64)


def pita_mesh(titik, lebar, sisi=(1, 0, 0), lekuk=0.0, n=8, nx=5):
    """Lembar daun tipis (satu sisi, pakai bahan dua_sisi) sepanjang kurva mulus.
    Mengembalikan V, F, N, u (u = 0 di pangkal .. 1 di ujung, untuk bobot)."""
    T = np.asarray(titik, float); k = len(T)
    lb = np.broadcast_to(np.asarray(lebar, float), (k,)); sv = np.asarray(sisi, float)
    if sv.ndim == 1: sv = np.tile(sv, (k, 1))
    C = kurva_buka(T, n); Wd = kurva_buka(np.c_[lb, sv], n)
    w, S = np.maximum(Wd[:, 0], 2e-4), Wd[:, 1:4]
    tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    S = S - (S * tg).sum(1, keepdims=True) * tg; S /= np.linalg.norm(S, axis=1, keepdims=True)
    Nn = np.cross(tg, S)
    us = np.linspace(-1, 1, nx)
    V = (C[:, None, :] + S[:, None, :] * (w[:, None] * us[None])[..., None]
         + Nn[:, None, :] * (lekuk * w[:, None] * us[None] ** 2)[..., None]).reshape(-1, 3)
    F = _grid_faces(len(C), nx)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    u = np.repeat(L / L[-1], nx)
    return V, F, _normal_rata(V, F), u


def tabung_mesh(C, r, na=10, tutup=(True, True)):
    """Tabung mulus sepanjang titik rapat C (n,3) dengan jari-jari r (n,), ujung dibulatkan.
    Mengembalikan V, F, N, u (0 pangkal .. 1 ujung)."""
    C = np.asarray(C, float); r = np.broadcast_to(np.asarray(r, float), (len(C),))
    tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    a = np.cross(tg[0], (0, 1, 0) if abs(tg[0][1]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a)
    X = [a]
    for i in range(1, len(C)):
        x = X[-1] - (X[-1] @ tg[i]) * tg[i]; X.append(x / np.linalg.norm(x))
    X = np.array(X); Y = np.cross(tg, X)
    th = np.linspace(0, 2 * np.pi, na, endpoint=False)
    rings_c, rings_r, rings_t, rings_n_t = list(C), list(r), list(tg), [0.0] * len(C)
    # tutup bulat: cincin tambahan di ujung
    def cap(i, sgn):
        out = []
        for ang in (np.pi / 6, np.pi / 3, np.pi * .45):
            out.append((C[i] + sgn * tg[i] * r[i] * np.sin(ang), r[i] * np.cos(ang), sgn * np.sin(ang), i))
        return out
    pre = cap(0, -1)[::-1] if tutup[0] else []; post = cap(len(C) - 1, 1) if tutup[1] else []
    ring = [(c, rr, 0.0, i) for i, (c, rr) in enumerate(zip(C, r))]
    allr = pre + ring + post
    V, N, U = [], [], []
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L = L / max(L[-1], 1e-9)
    for (c, rr, nt, i) in allr:
        for t in th:
            dirn = np.cos(t) * X[i] + np.sin(t) * Y[i]
            V.append(c + dirn * rr); nn = dirn * np.sqrt(max(1 - nt * nt, 0)) + tg[i] * nt
            N.append(nn / np.linalg.norm(nn)); U.append(L[i])
    nr = len(allr); F = list(_grid_faces(nr, na, 0, True))
    V = list(V)
    if tutup[0]:
        V.append(C[0] - tg[0] * r[0]); N.append(-tg[0]); U.append(0.0); p = len(V) - 1
        F += [(p, j, (j + 1) % na) for j in range(na)]
    if tutup[1]:
        V.append(C[-1] + tg[-1] * r[-1]); N.append(tg[-1]); U.append(1.0); p = len(V) - 1; b = (nr - 1) * na
        F += [(p, b + (j + 1) % na, b + j) for j in range(na)]
    V = np.array(V); F = np.array(F, np.int64); N = np.array(N); N /= np.linalg.norm(N, axis=1, keepdims=True)
    F = _arahkan(V, F, N)
    return V, F, N, np.array(U)


def elips_mesh(c, r, R=None, nu=8, nv=7):
    """Elipsoid mulus (normal analitik). Mengembalikan V, F, N."""
    c = np.asarray(c, float); r = np.asarray(r, float); R = np.eye(3) if R is None else np.asarray(R, float)
    V, N = [], []
    for i in range(1, nv):
        ph = np.pi * i / nv
        for j in range(nu):
            t = 2 * np.pi * j / nu
            q = np.array([np.sin(ph) * np.cos(t), np.sin(ph) * np.sin(t), np.cos(ph)])
            V.append(c + R @ (q * r)); n = R @ (q / r); N.append(n / np.linalg.norm(n))
    F = list(_grid_faces(nv - 1, nu, 0, True))
    V.append(c + R @ (np.array([0, 0, 1.0]) * r)); N.append(R @ np.array([0, 0, 1.0])); p = len(V) - 1
    F += [(p, (j + 1) % nu, j) for j in range(nu)]
    V.append(c + R @ (np.array([0, 0, -1.0]) * r)); N.append(R @ np.array([0, 0, -1.0])); q_ = len(V) - 1; b = (nv - 2) * nu
    F += [(q_, b + j, b + (j + 1) % nu) for j in range(nu)]
    V = np.array(V); F = np.array(F, np.int64); N = np.array(N); N /= np.linalg.norm(N, axis=1, keepdims=True)
    F = _arahkan(V, F, N)
    return V, F, N
