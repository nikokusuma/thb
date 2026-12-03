import numpy as np
from rig import *

def padi():
    M = {'batang': mat('#7fb03a', .6), 'daun': mat('#5c9a2a', .6), 'bulir': mat('#d9b43a', .55), 'tanah': mat('#5a4a2a', .9), 'air': mat('#6a8a8a', .3, a=.8)}
    r = Rig(M); r.bone('akar', None, (0, 0, 0))
    r.add('akar', 'tanah', ell((0, .0, 0), (.22, .03, .22)))
    rng = np.random.RandomState(7); T = []
    for i in range(7):
        a = 2*np.pi*i/7+rng.uniform(-.3, .3); rad = .025+.05*(i % 2)+.02
        x, z = np.cos(a)*rad, np.sin(a)*rad; lean = (np.cos(a)*.03, np.sin(a)*.03)
        b0 = f'tunas{i+1}_bawah'; b1 = f'tunas{i+1}_atas'
        r.bone(b0, 'akar', (x, .01, z)); r.bone(b1, b0, (x+lean[0], .45+rng.uniform(-.04, .04), z+lean[1]))
        top = (x+lean[0], .45, z+lean[1])
        r.add(b0, 'batang', limb((x, .01, z), top, .01, .007))
        for k in range(2):
            ang = a+(k*2-1)*.8; tip = (x+np.cos(ang)*.2, .55-k*.05, z+np.sin(ang)*.2)
            r.add(b0, 'daun', limb((x, .15+k*.08, z), tip, .01, .002, 6))
        # tangkai malai melengkung
        p0 = np.array(top); dirv = np.array([np.cos(a), 0, np.sin(a)])
        pts = [p0+dirv*0+np.array([0, .0, 0]), p0+np.array([0, .12, 0])+dirv*.03, p0+np.array([0, .2, 0])+dirv*.1, p0+np.array([0, .2, 0])+dirv*.18, p0+np.array([0, .12, 0])+dirv*.23]
        for j in range(len(pts)-1): r.add(b1, 'batang', limb(pts[j], pts[j+1], .005, .004, 6))
        for j in range(10):
            f = j/9; c = np.array(pts[2])*(1-f)+np.array(pts[4])*f+np.array([0, -.01, 0])
            for sd in (-1, 1):
                perp = np.array([-dirv[2], 0, dirv[0]])
                r.add(b1, 'bulir', ell(c+perp*.012*sd, (.008, .008, .018), 1))
        r.add(b1, 'bulir', ell(pts[4]+dirv*.01-np.array([0, .02, 0]), (.009, .009, .02), 1))
    D = 3.0
    def diam(t): return {}
    def angin(t):
        o = {}
        for i in range(7):
            o[f'tunas{i+1}_bawah'] = O(rz=.12*sw(t, D, 1, i*.4), rx=.07*sw(t, D, 1, i*.4+1)); o[f'tunas{i+1}_atas'] = O(rz=.1*sw(t, D, 1, i*.4-.8), rx=.06*sw(t, D, 1, i*.4+.3))
        return o
    def dimakan(t):
        D = 1.2; u = t/D; s = sm(u/.2)*(1-sm((u-.7)/.3)); o = {}
        for i in range(7): o[f'tunas{i+1}_atas'] = O(rx=.5*s*sw(t, .3, 1, i)); o[f'tunas{i+1}_bawah'] = O(rz=.15*s*sw(t, .25, 1, i))
        return o
    return r, [('Diam', 3.0, lambda t: {f'tunas{i+1}_atas': O(rz=.02*sw(t, 3, 1, i)) for i in range(7)}), ('Angin', 3.0, angin), ('Dimakan', 1.2, dimakan)]

def ganggang():
    M = {'hijau': mat('#3fae3a', .45), 'hijau2': mat('#76cf46', .45), 'gelap': mat('#2a7a2c', .5), 'gelembung': mat('#cfeeea', .2, a=.55), 'air': mat('#6ac0c0', .3, a=.35)}
    r = Rig(M); r.bone('akar', None, (0, 0, 0))
    rng = np.random.RandomState(3)
    for i in range(9):
        a = 2*np.pi*i/9+rng.uniform(-.3, .3); rad = rng.uniform(.03, .13); x, z = np.cos(a)*rad, np.sin(a)*rad
        h = rng.uniform(.28, .45); b0 = f'helai{i+1}_bawah'; b1 = f'helai{i+1}_tengah'; b2 = f'helai{i+1}_ujung'
        r.bone(b0, 'akar', (x, .02, z)); r.bone(b1, b0, (x, h*.4, z)); r.bone(b2, b1, (x+np.cos(a)*.03, h*.75, z+np.sin(a)*.03))
        m = 'hijau' if i % 2 else 'hijau2'
        r.add(b0, m, limb((x, .02, z), (x, h*.4, z), .016, .012)); r.add(b1, m, limb((x, h*.4, z), (x+np.cos(a)*.03, h*.75, z+np.sin(a)*.03), .012, .008))
        r.add(b2, m, limb((x+np.cos(a)*.03, h*.75, z+np.sin(a)*.03), (x+np.cos(a)*.07, h, z+np.sin(a)*.07), .008, .003))
        for k in range(3):
            tt = (k+1)/4; c = (x+np.cos(a)*.03*tt, h*(.15+.3*k), z+np.sin(a)*.03*tt)
            r.add(b0 if k == 0 else b1, 'gelap', ell((c[0]+.02, c[1], c[2]+.015), .011, 1))
    r.add('akar', 'gelap', ell((0, .01, 0), (.17, .03, .17)))
    D = 3.0
    def diam(t): return {}
    def gel(t):
        o = {}
        for i in range(9):
            o[f'helai{i+1}_bawah'] = O(rz=.1*sw(t, D, 1, i*.5), rx=.07*sw(t, D, 1, i*.5+1)); o[f'helai{i+1}_tengah'] = O(rz=.18*sw(t, D, 1, i*.5-.7), rx=.1*sw(t, D, 1, i*.5+.4)); o[f'helai{i+1}_ujung'] = O(rz=.25*sw(t, D, 1, i*.5-1.5), rx=.15*sw(t, D, 1, i*.5-.2))
        return o
    def dimakan(t):
        D = 1.2; u = t/D; s = sm(u/.2)*(1-sm((u-.7)/.3)); o = {}
        for i in range(9): o[f'helai{i+1}_tengah'] = O(rz=.4*s*sw(t, .3, 1, i)); o[f'helai{i+1}_ujung'] = O(rx=.5*s*sw(t, .25, 1, i))
        return o
    return r, [('Diam', 3.0, lambda t: {f'helai{i+1}_ujung': O(rz=.03*sw(t, 3, 1, i)) for i in range(9)}), ('Gelombang', 3.0, gel), ('Dimakan', 1.2, dimakan)]

def rumput_laut():
    M = {'daun': mat('#8a8a22', .5), 'daun2': mat('#6a7a1c', .5), 'batang': mat('#5a4a1c', .6), 'batu': mat('#7a7a82', .85), 'gelembung': mat('#c8b858', .4)}
    r = Rig(M); r.bone('akar', None, (0, 0, 0))
    r.add('akar', 'batu', ell((0, .03, 0), (.2, .06, .18))); r.add('akar', 'batu', ell((.08, .05, .05), (.1, .07, .1)))
    rng = np.random.RandomState(11)
    for i in range(5):
        a = 2*np.pi*i/5+rng.uniform(-.3, .3); rad = rng.uniform(.04, .16); x, z = np.cos(a)*rad, np.sin(a)*rad; h = rng.uniform(.5, .75)
        bs = [f'kelp{i+1}_{k}' for k in range(3)]
        ys = [.07, .07+h*.33, .07+h*.66]; top = .07+h
        for k in range(3): r.bone(bs[k], 'akar' if k == 0 else bs[k-1], (x+.012*k*np.cos(a), ys[k], z+.012*k*np.sin(a)))
        for k in range(3):
            y0 = ys[k]; y1 = ys[k+1] if k < 2 else top
            r.add(bs[k], 'batang', limb((x, y0, z), (x, y1, z), .012-.003*k, .009-.003*k if k < 2 else .002, 6))
            for s in (-1, 1):
                perp = np.array([-np.sin(a), 0, np.cos(a)])*s
                cx = np.array([x, (y0+y1)/2, z])+perp*.1
                b = ell(cx, (.09, .15*(y1-y0)/h*3.2, .006), 1)
                rr = trimesh.transformations.rotation_matrix(-a-np.pi/2, [0, 1, 0], cx); b.apply_transform(rr)
                r.add(bs[k], 'daun' if (k+i) % 2 else 'daun2', b)
        r.add(bs[2], 'gelembung', ell((x+.03, top-.12, z), .025, 1)); r.add(bs[1], 'gelembung', ell((x-.03, ys[1]+.05, z+.02), .02, 1))
    D = 3.5
    def gel(t):
        o = {}
        for i in range(5):
            for k in range(3): o[f'kelp{i+1}_{k}'] = O(rz=(.08+.04*k)*sw(t, D, 1, i*.7-k*.8), rx=(.05+.03*k)*sw(t, D, 1, i*.7-k*.8+1.2))
        return o
    def dimakan(t):
        D = 1.2; u = t/D; s = sm(u/.2)*(1-sm((u-.7)/.3)); o = {}
        for i in range(5): o[f'kelp{i+1}_2'] = O(rz=.5*s*sw(t, .3, 1, i)); o[f'kelp{i+1}_1'] = O(rx=.3*s*sw(t, .25, 1, i))
        return o
    return r, [('Diam', 3.5, lambda t: {f'kelp{i+1}_2': O(rz=.03*sw(t, 3.5, 1, i)) for i in range(5)}), ('Gelombang', 3.5, gel), ('Dimakan', 1.2, dimakan)]

def fitoplankton():
    M = {'sel': mat('#4fc060', .3, emis='#0f4a1a', a=.9), 'sel2': mat('#9ae070', .3, emis='#2a5a14', a=.9), 'inti': mat('#1f7a30', .5), 'duri': mat('#7ad070', .4), 'kuning': mat('#d8d84a', .3, emis='#4a4a10', a=.9)}
    r = Rig(M); r.bone('akar', None, (0, .3, 0))
    cells = [(0, .3, 0, .09, 'sel'), (.18, .38, .06, .06, 'sel2'), (-.17, .4, -.05, .065, 'kuning'), (.08, .15, -.15, .05, 'sel2'), (-.12, .16, .14, .055, 'sel'), (.02, .52, -.1, .045, 'kuning'),
             (.25, .22, -.12, .04, 'sel'), (-.26, .28, .1, .04, 'sel2')]
    for i, (x, y, z, rr, m) in enumerate(cells):
        b = f'sel{i+1}'; r.bone(b, 'akar', (x, y, z))
        r.add(b, m, ell((x, y, z), rr, 2)); r.add(b, 'inti', ell((x+rr*.15, y, z+rr*.1), rr*.4, 1))
        for k in range(10):
            v = np.random.RandomState(i*17+k).normal(size=3); v /= np.linalg.norm(v)
            r.add(b, 'duri', limb(np.array([x, y, z])+v*rr*.95, np.array([x, y, z])+v*rr*1.6, rr*.1, .002, 5))
    D = 4.0
    def diam(t): return {f'sel{i+1}': O(d=(0, .012*sw(t, D, 1, i*.9), 0)) for i in range(len(cells))}
    def melayang(t):
        o = {}
        for i in range(len(cells)): o[f'sel{i+1}'] = O(ry=.5*sw(t, D, 1, i), d=(.03*sw(t, D, 1, i*1.3), .03*sw(t, D, 1, i*.9+1), .03*sw(t, D, 1, i*.7+2)))
        o['akar'] = O(ry=.6*sw(t, D, 1)); return o
    def dimakan(t):
        D = 1.0; u = t/D; s = sm(u/.2)*(1-sm((u-.7)/.3)); return {f'sel{i+1}': O(d=(.06*s*sw(t, .2, 1, i), 0, .06*s*sw(t, .25, 1, i+1))) for i in range(len(cells))}
    return r, [('Diam', 4.0, diam), ('Melayang', 4.0, melayang), ('Dimakan', 1.0, dimakan)]
