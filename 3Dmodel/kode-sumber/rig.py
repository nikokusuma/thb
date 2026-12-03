"""Toolkit model 3D + rig (rigid skinning) -> GLB.  v1.0
Konvensi: glTF 2.0, Y atas, model menghadap +Z, 1 unit = 1 m, kanan = -X, kiri = +X."""
import json, struct, numpy as np, trimesh
inv = np.linalg.inv

def Tm(x, y, z):
    M = np.eye(4); M[:3, 3] = [x, y, z]; return M
def rotx(a): c, s = np.cos(a), np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def roty(a): c, s = np.cos(a), np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rotz(a): c, s = np.cos(a), np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def E(rx=0, ry=0, rz=0):
    M = np.eye(4); M[:3,:3] = rotx(rx) @ roty(ry) @ rotz(rz); return M
def O(rx=0, ry=0, rz=0, d=(0,0,0)):
    return Tm(*d) @ E(rx, ry, rz)
def m2q(R):  # -> (w,x,y,z)
    t = np.trace(R)
    if t > 0:
        S = np.sqrt(t+1)*2; q = [.25*S,(R[2,1]-R[1,2])/S,(R[0,2]-R[2,0])/S,(R[1,0]-R[0,1])/S]
    elif R[0,0] > R[1,1] and R[0,0] > R[2,2]:
        S = np.sqrt(1+R[0,0]-R[1,1]-R[2,2])*2; q = [(R[2,1]-R[1,2])/S,.25*S,(R[0,1]+R[1,0])/S,(R[0,2]+R[2,0])/S]
    elif R[1,1] > R[2,2]:
        S = np.sqrt(1+R[1,1]-R[0,0]-R[2,2])*2; q = [(R[0,2]-R[2,0])/S,(R[0,1]+R[1,0])/S,.25*S,(R[1,2]+R[2,1])/S]
    else:
        S = np.sqrt(1+R[2,2]-R[0,0]-R[1,1])*2; q = [(R[1,0]-R[0,1])/S,(R[0,2]+R[2,0])/S,(R[1,2]+R[2,1])/S,.25*S]
    q = np.array(q); return q/np.linalg.norm(q)

def srgb(h, a=1.0):
    h = h.lstrip('#'); v = [int(h[i:i+2], 16)/255 for i in (0,2,4)]
    v = [(c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4) for c in v]
    return [v[0], v[1], v[2], a]
def mat(hexc, rough=0.6, metal=0.0, emis=None, a=1.0):
    d = {'base': srgb(hexc, a), 'rough': rough, 'metal': metal}
    if emis: d['emis'] = srgb(emis)[:3]
    return d

# ---------- bentuk dasar ----------
def ell(c, r, sub=2):
    m = trimesh.creation.icosphere(subdivisions=sub, radius=1.0)
    m.apply_scale(r if np.ndim(r) else [r]*3); m.apply_translation(c); return m
def hull(pts): return trimesh.convex.convex_hull(np.array(pts, float))
def limb(p0, p1, r0, r1=None, n=10):
    r1 = r0 if r1 is None else r1
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1-p0; L = np.linalg.norm(d); d /= L
    a = np.array([0,1,0]) if abs(d[1]) < .9 else np.array([1,0,0])
    u = np.cross(d, a); u /= np.linalg.norm(u); v = np.cross(d, u)
    pts = []
    for k in range(n):
        t = 2*np.pi*k/n; o = np.cos(t)*u + np.sin(t)*v
        pts += [p0+o*r0, p1+o*r1]
    return hull(pts)
def cone(p0, p1, r): return limb(p0, p1, r, 0.002)
def rbox(c, s, rad=0.01):
    pts = []
    for sx in (-1,1):
        for sy in (-1,1):
            for sz in (-1,1):
                pts.append([c[0]+sx*(s[0]/2-rad), c[1]+sy*(s[1]/2-rad), c[2]+sz*(s[2]/2-rad)])
    ms = [ell(p, rad, 1) for p in pts]
    return hull(np.vstack([m.vertices for m in ms]))
def banded(rig, bone, p0, p1, r0, r1, n, ma, mb):
    p0 = np.array(p0, float); p1 = np.array(p1, float)
    for i in range(n):
        t0, t1 = i/n, (i+1)/n
        a = p0+(p1-p0)*t0; b = p0+(p1-p0)*t1
        ra = r0+(r1-r0)*t0; rb = r0+(r1-r0)*t1
        rig.add(bone, ma if i % 2 == 0 else mb, limb(a, b, ra*(1.0 if i % 2 == 0 else 1.03), rb*(1.0 if i % 2 == 0 else 1.03)))

class Rig:
    def __init__(s, mats): s.mats, s.names, s.parent, s.bind, s.geo = mats, [], {}, {}, {}
    def bone(s, n, p, pos):
        s.names.append(n); s.parent[n] = p
        s.bind[n] = Tm(*pos) if p is None else s.bind[p] @ Tm(*(np.array(pos)-s.bind[p][:3,3]))
        s.geo[n] = {}
    def add(s, n, m, mesh): s.geo[n].setdefault(m, []).append(mesh)
    def W0(s): return {n: s.bind[n] for n in s.names}
    def fk(s, off=None):
        off = off or {}; W0 = s.W0(); W = {}
        for n in s.names:
            p = s.parent[n]
            w = W0[n] if p is None else W[p] @ inv(W0[p]) @ W0[n]
            W[n] = w @ off[n] if n in off else w
        return W

def write_glb(path, rig, clips, fps=30, extras=None):
    names = rig.names; idx = {n: i for i, n in enumerate(names)}
    buf = bytearray(); views = []; accs = []
    def add_view(data, target=None):
        while len(buf) % 4: buf.append(0)
        views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(data), **({'target': target} if target else {})})
        buf.extend(data); return len(views)-1
    def add_acc(data, comp, typ, count, target=None, mn=None, mx=None, norm=False):
        a = {'bufferView': add_view(data, target), 'componentType': comp, 'type': typ, 'count': count}
        if mn is not None: a['min'] = mn; a['max'] = mx
        if norm: a['normalized'] = True
        accs.append(a); return len(accs)-1
    matnames = list(rig.mats.keys()); materials = []
    for k in matnames:
        m = rig.mats[k]
        d = {'name': k, 'pbrMetallicRoughness': {'baseColorFactor': m['base'], 'metallicFactor': m['metal'], 'roughnessFactor': m['rough']}, 'doubleSided': True}
        if 'emis' in m: d['emissiveFactor'] = m['emis']
        if m['base'][3] < 1: d['alphaMode'] = 'BLEND'
        materials.append(d)
    prims = []
    for mi, mn in enumerate(matnames):
        P, N, J, I = [], [], [], []; base = 0
        for bn in names:
            for mesh in rig.geo[bn].get(mn, []):
                sm = mesh.smooth_shaded if hasattr(mesh, 'smooth_shaded') else mesh
                v = np.array(sm.vertices, np.float32); nrm = np.array(sm.vertex_normals, np.float32)
                P.append(v); N.append(nrm); J.append(np.full(len(v), idx[bn], np.uint8))
                I.append(np.array(sm.faces, np.uint32).reshape(-1) + base); base += len(v)
        if not P: continue
        P = np.vstack(P); N = np.vstack(N); J = np.concatenate(J); I = np.concatenate(I)
        j4 = np.zeros((len(J), 4), np.uint8); j4[:, 0] = J
        w4 = np.zeros((len(J), 4), np.float32); w4[:, 0] = 1
        prims.append({'attributes': {
            'POSITION': add_acc(P.tobytes(), 5126, 'VEC3', len(P), 34962, P.min(0).tolist(), P.max(0).tolist()),
            'NORMAL': add_acc(N.tobytes(), 5126, 'VEC3', len(N), 34962),
            'JOINTS_0': add_acc(j4.tobytes(), 5121, 'VEC4', len(J), 34962),
            'WEIGHTS_0': add_acc(w4.tobytes(), 5126, 'VEC4', len(J), 34962)},
            'indices': add_acc(I.tobytes(), 5125, 'SCALAR', len(I), 34963), 'material': mi})
    W0 = rig.W0()
    ibm = np.array([inv(W0[n]).T.reshape(-1) for n in names], np.float32)  # kolom-utama
    ibm_acc = add_acc(ibm.tobytes(), 5126, 'MAT4', len(names))
    children = {n: [] for n in names}
    for n in names:
        if rig.parent[n]: children[rig.parent[n]].append(idx[n])
    nodes = []
    for n in names:
        p = rig.parent[n]; L = W0[n] if p is None else inv(W0[p]) @ W0[n]
        d = {'name': n, 'translation': [float(x) for x in L[:3, 3]]}
        if children[n]: d['children'] = children[n]
        nodes.append(d)
    mesh_node = len(nodes)
    nodes.append({'name': extras.get('name', 'Model') if extras else 'Model', 'mesh': 0, 'skin': 0})
    roots = [idx[n] for n in names if rig.parent[n] is None]
    animations = []
    for cname, dur, fn in clips:
        N = int(round(dur*fps)); times = np.arange(N+1, dtype=np.float32)/fps
        Ws = [rig.fk(fn(min(k/fps, dur - 1e-6) if k < N else 0.0)) for k in range(N+1)]
        t_acc = add_acc(times.tobytes(), 5126, 'SCALAR', N+1, None, [float(times[0])], [float(times[-1])])
        samplers, channels = [], []
        for n in names:
            p = rig.parent[n]; T = []; Q = []
            for W in Ws:
                L = W[n] if p is None else inv(W[p]) @ W[n]
                T.append(L[:3, 3]); q = m2q(L[:3, :3]); Q.append([q[1], q[2], q[3], q[0]])
            Q = np.array(Q, np.float32)
            for k in range(1, len(Q)):
                if np.dot(Q[k], Q[k-1]) < 0: Q[k] = -Q[k]
            T = np.array(T, np.float32)
            samplers.append({'input': t_acc, 'output': add_acc(T.tobytes(), 5126, 'VEC3', len(T)), 'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers)-1, 'target': {'node': idx[n], 'path': 'translation'}})
            samplers.append({'input': t_acc, 'output': add_acc(Q.tobytes(), 5126, 'VEC4', len(Q)), 'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers)-1, 'target': {'node': idx[n], 'path': 'rotation'}})
        animations.append({'name': cname, 'samplers': samplers, 'channels': channels})
    gj = {'asset': {'version': '2.0', 'generator': 'rig.py v1.0 (Claude)'},
          'scene': 0, 'scenes': [{'nodes': roots + [mesh_node]}], 'nodes': nodes,
          'meshes': [{'name': 'Mesh', 'primitives': prims}], 'materials': materials,
          'skins': [{'joints': list(range(len(names))), 'inverseBindMatrices': ibm_acc, 'skeleton': roots[0]}],
          'animations': animations, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}]}
    js = json.dumps(gj, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    bn = bytes(buf) + b'\0' * ((4 - len(buf) % 4) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bn))
    out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bn), 0x004E4942) + bn
    open(path, 'wb').write(out)
    return len(out)

def sw(t, dur, k=1, ph=0.0): return np.sin(2*np.pi*k*t/dur + ph)
def sm(x): x = min(max(x, 0.0), 1.0); return x*x*(3-2*x)
