"""bentuk_putar.py - bagian kaku yang dibuat langsung sebagai mesh analitik (bukan SDF + marching cubes):
Kawat (pipa bulat disapu sepanjang jalur) dan Bubut (benda putar dari profil, seperti hasil bubut).
Normalnya analitik, jadi sangat mulus dan ringan. Dipakai seperti Bagian: m.pasang(obj, 'tulang')."""
import numpy as np
from halus import Bagian


class Kawat(Bagian):
    """Bagian dari kawat bulat: tiap jalur disapu lingkaran (normal analitik, sangat mulus dan ringan)."""
    def __init__(s, mats, bahan, r, sisi=10):
        super().__init__(mats); s.jalur = []; s.r = r; s.sisi = sisi; s.bahan = bahan
    def tambah_jalur(s, P, tutup=False):
        s.jalur.append((np.asarray(P, float), tutup))
    def mesh(s, res=None, segitiga=None):
        Vs, Ns, Fs = [], [], []; base = 0; n = s.sisi
        ang = 2 * np.pi * np.arange(n) / n
        for P, tutup in s.jalur:
            if tutup: P = P[:-1] if np.allclose(P[0], P[-1]) else P
            m = len(P)
            T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if tutup else np.gradient(P, axis=0)
            T /= np.linalg.norm(T, axis=1, keepdims=True)
            a0 = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); a0 /= np.linalg.norm(a0)
            Us = [a0]
            for i in range(1, m):                           # bingkai transport sejajar
                u = Us[-1] - (Us[-1] @ T[i]) * T[i]; Us.append(u / np.linalg.norm(u))
            U = np.array(Us); W = np.cross(T, U)
            if tutup:                                       # sebar sisa puntiran sepanjang lingkaran
                ue = U[-1] - (U[-1] @ T[0]) * T[0]; ue /= np.linalg.norm(ue)
                tw = np.arctan2(ue @ W[0], ue @ U[0])
                ph = -tw * np.arange(m) / m
                c, s_ = np.cos(ph)[:, None], np.sin(ph)[:, None]
                U, W = U * c + W * s_, W * c - U * s_
            Nr = (U[:, None, :] * np.cos(ang)[None, :, None] + W[:, None, :] * np.sin(ang)[None, :, None])
            V = P[:, None, :] + s.r * Nr
            Vs.append(V.reshape(-1, 3)); Ns.append(Nr.reshape(-1, 3))
            segs = m if tutup else m - 1
            for i in range(segs):
                i2 = (i + 1) % m
                for k in range(n):
                    k2 = (k + 1) % n
                    a_, b_, c_, d_ = base + i * n + k, base + i * n + k2, base + i2 * n + k2, base + i2 * n + k
                    Fs += [(a_, b_, c_), (a_, c_, d_)]
            vcount = m * n
            if not tutup:                                   # tutup ujung (setengah bola rata kecil)
                for e, sg in ((0, -1), (m - 1, 1)):
                    ci = base + vcount; Vs.append((P[e] + T[e] * sg * s.r * .6)[None]); Ns.append((T[e] * sg)[None])
                    for k in range(n):
                        k2 = (k + 1) % n
                        f = (base + e * n + k, base + e * n + k2, ci)
                        Fs.append(f if sg > 0 else f[::-1]); 
                    vcount += 1
            base += vcount
        V = np.vstack(Vs); N = np.vstack(Ns); F = np.array(Fs, np.int64)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if ((fn * N[F[:, 0]]).sum(1) > 0).mean() < .5: F = F[:, ::-1].copy()
        return V, F, N, np.full(len(F), s.matidx[s.bahan])


class Bubut(Bagian):
    """Benda putar: profil [(r, h, bahan), ...] diputar mengelilingi sumbu (pusat c, arah sumbu).
    h = jarak sepanjang sumbu dari c. bahan titik i berlaku untuk segmen i -> i+1.
    Telusuri profil berlawanan jarum jam pada bidang (r ke kanan, h ke atas): dinding luar naik, tutup atas ke dalam.
    Normal dihitung dari kemiringan profil (mulus). Mulai/akhiri profil di r = 0 untuk benda tertutup."""
    def __init__(s, mats, profil, c=(0, 0, 0), sumbu=(0, 1, 0), sisi=48):
        super().__init__(mats); s.profil = profil; s.c = np.asarray(c, float); s.sisi = sisi
        w = np.asarray(sumbu, float); s.w = w / np.linalg.norm(w)
        u = np.cross(s.w, (1, 0, 0) if abs(s.w[0]) < .9 else (0, 0, 1)); s.u = u / np.linalg.norm(u)
        s.v = np.cross(s.w, s.u)
    def mesh(s, res=None, segitiga=None):
        r = np.array([p[0] for p in s.profil], float); h = np.array([p[1] for p in s.profil], float)
        bh = [p[2] for p in s.profil]; m = len(r); n = s.sisi
        dr = np.gradient(r); dh = np.gradient(h)
        nr, nh = dh, -dr                                      # normal 2D (keluar bila profil naik di h)
        L = np.hypot(nr, nh); nr, nh = nr / L, nh / L
        a = 2 * np.pi * np.arange(n) / n
        rad = np.cos(a)[:, None] * s.u + np.sin(a)[:, None] * s.v   # n x 3
        V = s.c + r[:, None, None] * rad[None] + h[:, None, None] * s.w
        N = nr[:, None, None] * rad[None] + nh[:, None, None] * s.w
        V = V.reshape(-1, 3); N = N.reshape(-1, 3); N /= np.linalg.norm(N, axis=1, keepdims=True)
        F = []; lab = []
        for i in range(m - 1):
            for k in range(n):
                k2 = (k + 1) % n
                a_, b_, c_, d_ = i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k
                if r[i] > 1e-7: F.append((a_, b_, c_)); lab.append(s.matidx[bh[i]])
                if r[i + 1] > 1e-7: F.append((a_, c_, d_)); lab.append(s.matidx[bh[i]])
        F = np.array(F, np.int64); lab = np.array(lab)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if ((fn * N[F[:, 0]]).sum(1) > 0).mean() < .5: F = F[:, ::-1].copy()
        return V, F, N, lab


class Superelips(Bagian):
    """Superelipsoid (kotak membulat mulus) dengan jari-jari (a,b,c) dan eksponen e (kecil = makin kotak).
    Mesh parametrik dengan normal dari gradien implisit (tanpa marching cubes)."""
    def __init__(s, mats, bahan, c, r, e=.25, R=None, nu=72, nv=36):
        super().__init__(mats); s.c = np.asarray(c, float); s.r = np.asarray(r, float); s.e = e
        s.R = np.eye(3) if R is None else np.asarray(R, float); s.nu, s.nv = nu, nv; s.bahan = bahan
    def mesh(s, res=None, segitiga=None):
        e = s.e; a, b, c = s.r
        def sc(w): return np.sign(np.cos(w)) * np.abs(np.cos(w)) ** e
        def ss_(w): return np.sign(np.sin(w)) * np.abs(np.sin(w)) ** e
        u = np.linspace(-np.pi, np.pi, s.nu, endpoint=False)
        v = np.linspace(-np.pi / 2, np.pi / 2, s.nv)
        U, Vv = np.meshgrid(u, v)
        X = a * sc(Vv) * sc(U); Y = b * ss_(Vv); Z = c * sc(Vv) * ss_(U)
        P = np.stack([X, Y, Z], -1).reshape(-1, 3)
        q = 2 / e                                                   # gradien implisit |x/a|^q + |y/b|^q + |z/c|^q
        G = np.stack([np.sign(P[:, 0]) * np.abs(P[:, 0] / a) ** (q - 1) / a,
                      np.sign(P[:, 1]) * np.abs(P[:, 1] / b) ** (q - 1) / b,
                      np.sign(P[:, 2]) * np.abs(P[:, 2] / c) ** (q - 1) / c], 1)
        G[np.abs(Vv.reshape(-1)) > np.pi / 2 - 1e-6] = (0, 1, 0)
        G[Vv.reshape(-1) < -np.pi / 2 + 1e-6] = (0, -1, 0)
        N = G / np.linalg.norm(G, axis=1, keepdims=True)
        F = []
        for i in range(s.nv - 1):
            for k in range(s.nu):
                k2 = (k + 1) % s.nu
                a_, b_, c_, d_ = i * s.nu + k, i * s.nu + k2, (i + 1) * s.nu + k2, (i + 1) * s.nu + k
                F += [(a_, b_, c_), (a_, c_, d_)]
        F = np.array(F, np.int64)
        V = s.c + P @ s.R.T; N = N @ s.R.T
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        ok = np.linalg.norm(fn, axis=1) > 1e-12; F = F[ok]; fn = fn[ok]
        if ((fn * N[F[:, 0]]).sum(1) > 0).mean() < .5: F = F[:, ::-1].copy()
        return V, F, N, np.full(len(F), s.matidx[s.bahan])


class Segi8(Bagian):
    """Benda bersegi delapan (menara, alas, atap limas) dengan sudut tegak membulat, dibuat langsung sebagai mesh.
    profil = [(s, rho, y, bahan), ...] dari bawah ke atas; titik = s * (inti*(A(y) - rc) + n*rc) + n*rho,
    inti = titik segi delapan apotema 1 (satu sisi menghadap +Z), n = normal luar 2D, A(y) = apotema.
    s = 0 menutup di sumbu (alas/atap). Normal dihitung dari turunan permukaan (mulus, sisi datar tetap datar)."""
    def __init__(s, mats, profil, A, rc=.05, c=(0, 0), n_sisi=4, n_sudut=6):
        super().__init__(mats); s.profil = profil; s.A = A; s.rc = rc; s.c = np.asarray(c, float)
        s.ns, s.nk = n_sisi, n_sudut
    def _uv(s):
        """Titik inti & normal 2D sepanjang keliling (8 x (sisi datar + busur sudut))."""
        th = np.pi / 8; core = []; nrm = []
        for k in range(8):
            a = k * np.pi / 4                                   # normal sisi k (k=0 -> +Z)
            f = np.array([np.sin(a), np.cos(a)]); tg = np.array([np.cos(a), -np.sin(a)])
            v0 = f - tg * np.tan(th); v1 = f + tg * np.tan(th)  # sudut inti (apotema 1)
            for t in np.linspace(0, 1, s.ns, endpoint=False):
                core.append(v0 + (v1 - v0) * t); nrm.append(f)
            for t in np.linspace(0, 1, s.nk, endpoint=False):
                b = a + np.pi / 4 * t; core.append(v1); nrm.append(np.array([np.sin(b), np.cos(b)]))
        return np.array(core), np.array(nrm)
    def mesh(s, res=None, segitiga=None):
        core, nrm = s._uv(); n = len(core); pr = s.profil; m = len(pr)
        V = np.zeros((m, n, 3))
        for i, (sc, rho, y, _) in enumerate(pr):
            A = s.A(y)
            xz = sc * (core * (A - s.rc) + nrm * s.rc) + nrm * rho
            V[i, :, 0] = xz[:, 0] + s.c[0]; V[i, :, 2] = xz[:, 1] + s.c[1]; V[i, :, 1] = y
        du = np.roll(V, -1, 1) - np.roll(V, 1, 1)
        dt = np.gradient(V, axis=0)
        N = np.cross(dt, du)
        L = np.linalg.norm(N, axis=2)
        for i, (sc, rho, y, _) in enumerate(pr):              # baris di sumbu: normal tegak
            if sc == 0 and rho == 0: N[i] = (0, 1 if i == m - 1 else -1, 0); L[i] = 1
        N = N / np.maximum(L, 1e-12)[..., None]
        side = np.array([p[0] > 0 for p in pr])
        rad = V[side][..., [0, 2]] - s.c
        if (np.sum(N[side][..., [0, 2]] * rad, -1) < 0).mean() > .5:
            N = -N
            for i, (sc, rho, y, _) in enumerate(pr):
                if sc == 0 and rho == 0: N[i] = (0, 1 if i == m - 1 else -1, 0)
        F = []; lab = []
        for i in range(m - 1):
            for k in range(n):
                k2 = (k + 1) % n
                a_, b_, c_, d_ = i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k
                F += [(a_, b_, c_), (a_, c_, d_)]; lab += [s.matidx[pr[i][3]]] * 2
        V = V.reshape(-1, 3); N = N.reshape(-1, 3); F = np.array(F, np.int64); lab = np.array(lab)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        ok = np.linalg.norm(fn, axis=1) > 1e-12; F = F[ok]; lab = lab[ok]; fn = fn[ok]
        if ((fn * N[F[:, 0]]).sum(1) > 0).mean() < .5: F = F[:, ::-1].copy()
        return V, F, N, lab


def garis_lengkung(r, h, n_busur=24, r_sudut=.02, n_sudut=4, bawah=True):
    """Titik keliling (x, v) bentuk pintu/jendela melengkung (lebar 2r, sisi tegak h, atap setengah lingkaran),
    berlawanan jarum jam mulai kanan bawah. Sudut bawah dibulatkan r_sudut. bawah=False -> jalur terbuka (tanpa sisi bawah)."""
    P = []
    if bawah:
        for a in np.linspace(-np.pi / 2, 0, n_sudut):                       # sudut kanan bawah
            P.append((r - r_sudut + r_sudut * np.cos(a), r_sudut + r_sudut * np.sin(a)))
    else:
        P.append((r, 0.0))
    for v in np.linspace(r_sudut if bawah else 0, h, 5)[1:]: P.append((r, v))
    for a in np.linspace(0, np.pi, n_busur)[1:]: P.append((r * np.cos(a), h + r * np.sin(a)))
    for v in np.linspace(h, r_sudut if bawah else 0, 5)[1:]: P.append((-r, v))
    if bawah:
        for a in np.linspace(np.pi, 3 * np.pi / 2, n_sudut)[1:]:
            P.append((-r + r_sudut + r_sudut * np.cos(a), r_sudut + r_sudut * np.sin(a)))
        for x in np.linspace(-r + r_sudut, r - r_sudut, 6)[1:-1]: P.append((x, 0.0))
    return np.array(P)


class Lempeng(Bagian):
    """Lempeng tipis berbentuk keliling cembung (x, v) dengan tepi membulat penuh, pada kerangka (O, RF):
    titik dunia = O + RF @ (x, v, w). Tebal 2t, bidang tengah w = w0. Tepi luar = keliling + t."""
    def __init__(s, mats, bahan, keliling, O, RF, w0, t, n_tepi=7):
        super().__init__(mats); s.k = np.asarray(keliling, float); s.O = np.asarray(O, float); s.RF = np.asarray(RF, float)
        s.w0, s.t, s.nt, s.bahan = w0, t, n_tepi, bahan
    def mesh(s, res=None, segitiga=None):
        K = s.k; n = len(K)
        T = np.roll(K, -1, 0) - np.roll(K, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        n2 = np.stack([T[:, 1], -T[:, 0]], 1)                                  # normal luar (keliling berlawanan jarum jam)
        ph = np.linspace(-np.pi / 2, np.pi / 2, s.nt)
        Vl, Nl = [], []
        for f in ph:
            xy = K + n2 * s.t * np.cos(f)
            Vl.append(np.column_stack([xy, np.full(n, s.w0 + s.t * np.sin(f))]))
            Nl.append(np.column_stack([n2 * np.cos(f), np.full(n, np.sin(f))]))
        c = K.mean(0)
        Vl.append(np.array([[c[0], c[1], s.w0 - s.t]])); Nl.append(np.array([[0, 0, -1.]]))
        Vl.append(np.array([[c[0], c[1], s.w0 + s.t]])); Nl.append(np.array([[0, 0, 1.]]))
        V = np.vstack(Vl); N = np.vstack(Nl); F = []
        for i in range(s.nt - 1):
            for k in range(n):
                k2 = (k + 1) % n; a, b, c_, d = i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k
                F += [(a, b, c_), (a, c_, d)]
        cb, cf = s.nt * n, s.nt * n + 1
        for k in range(n):
            k2 = (k + 1) % n
            F.append((cb, k2, k)); F.append((cf, (s.nt - 1) * n + k, (s.nt - 1) * n + k2))
        F = np.array(F, np.int64)
        V = s.O + V @ s.RF.T; N = N @ s.RF.T
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if ((fn * N[F[:, 0]]).sum(1) > 0).mean() < .5: F = F[:, ::-1].copy()
        return V, F, N, np.full(len(F), s.matidx[s.bahan])
