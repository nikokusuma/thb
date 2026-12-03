import numpy as np
from rig import *

def leg2(r, mats, parent, side, fb, hip, L1, L2, rr, band=None, hoof='hoof'):
    x, y, z = hip
    kn = (x, y-L1, z); ft = (x, 0.05, z)
    pa, be = f'paha_{fb}_{side}', f'betis_{fb}_{side}'
    r.bone(pa, parent, hip); r.bone(be, pa, kn)
    if band:
        banded(r, pa, hip, kn, rr, rr*.75, 4, band[0], band[1]); banded(r, be, kn, (x, .1, z), rr*.72, rr*.5, 4, band[0], band[1])
    else:
        r.add(pa, mats, limb(hip, kn, rr, rr*.75)); r.add(be, mats, limb(kn, (x, .1, z), rr*.72, rr*.5))
    r.add(pa, mats if not band else band[0], ell(hip, (rr*1.15, rr*1.2, rr*1.2)))
    r.add(be, hoof, limb((x, .1, z), (x, 0.0, z+.01), rr*.55, rr*.65)); r.add(be, hoof, ell((x, .02, z+.015), (rr*.7, .03, rr*.8), 1))

def quad_offsets(t, D, A, K, legs, bob, bodyrock=0):
    o = {}
    for nm, ph in legs:
        o[f'paha_{nm}'] = O(rx=-A*sw(t, D, 1, ph)); o[f'betis_{nm}'] = O(rx=K*max(0, np.cos(2*np.pi*t/D+ph)))
    o['akar'] = O(d=(0, bob*abs(np.sin(2*np.pi*t/D)), 0)); o['pinggul'] = O(rx=bodyrock*sw(t, D, 2, .5), rz=.02*sw(t, D, 1))
    return o
LEGS = [('depan_kanan', 0), ('belakang_kiri', 0), ('depan_kiri', np.pi), ('belakang_kanan', np.pi)]

def zebra():
    M = {'putih': mat('#f2f0ea', .7), 'hitam': mat('#161616', .6), 'hoof': mat('#222222', .5), 'hidung': mat('#3a3a3a', .6), 'mata': mat('#050505', .2), 'dalam': mat('#d9a8a0', .7)}
    r = Rig(M)
    r.bone('akar', None, (0, 0, 0)); r.bone('pinggul', 'akar', (0, .98, -.3)); r.bone('badan', 'pinggul', (0, 1.0, .3))
    r.bone('leher', 'badan', (0, 1.15, .55)); r.bone('kepala', 'leher', (0, 1.55, .85)); r.bone('rahang', 'kepala', (0, 1.4, 1.0))
    r.bone('ekor', 'pinggul', (0, 1.08, -.68))
    r.bone('telinga_kanan', 'kepala', (-.05, 1.62, .83)); r.bone('telinga_kiri', 'kepala', (.05, 1.62, .83))
    for s, x in (('kanan', -1), ('kiri', 1)):
        leg2(r, 'putih', 'badan', s, 'depan', (x*.17, .88, .4), .43, .45, .07, ('putih', 'hitam'))
        leg2(r, 'putih', 'pinggul', s, 'belakang', (x*.18, .9, -.45), .45, .45, .08, ('putih', 'hitam'))
    # badan
    r.add('badan', 'putih', ell((0, 1.0, .3), (.27, .31, .42)))
    r.add('pinggul', 'putih', ell((0, .98, -.3), (.28, .3, .42))); r.add('pinggul', 'putih', ell((0, .96, 0), (.26, .28, .3)))
    for z0, bone, c, rz in ((.5, 'badan', (0, 1.0, .3), .42), (.38, 'badan', (0, 1.0, .3), .42), (.26, 'badan', (0, 1.0, .3), .42), (.14, 'badan', (0, 1.0, .3), .42),
                            (-.2, 'pinggul', (0, .98, -.3), .42), (-.32, 'pinggul', (0, .98, -.3), .42), (-.44, 'pinggul', (0, .98, -.3), .42), (-.56, 'pinggul', (0, .98, -.3), .42)):
        d = (z0-c[2])/rz; s = np.sqrt(max(.05, 1-d*d)); rx_ = (.27 if bone == 'badan' else .28)*s*1.012; ry_ = (.31 if bone == 'badan' else .3)*s*1.012
        r.add(bone, 'hitam', ell((0, c[1], z0), (rx_, ry_, .042)))
    banded(r, 'leher', (0, 1.13, .52), (0, 1.55, .85), .17, .1, 7, 'putih', 'hitam')
    # kepala
    r.add('kepala', 'putih', limb((0, 1.55, .85), (0, 1.43, 1.1), .1, .075))
    r.add('kepala', 'putih', ell((0, 1.4, 1.13), (.075, .07, .09))); r.add('kepala', 'hidung', ell((0, 1.375, 1.2), (.07, .06, .05)))
    for z in (.9, .96): r.add('kepala', 'hitam', limb((0, 1.55-(z-.85)*.5, z), (0, 1.5-(z-.85)*.5, z+.03), .102-(z-.85)*.1, .1-(z-.85)*.1))
    for x in (-1, 1):
        r.add('kepala', 'mata', ell((x*.085, 1.54, .98), .016, 1))
        r.add('kepala', 'hitam', ell((x*.09, 1.56, .93), (.01, .04, .02), 1))
        r.add('telinga_kanan' if x < 0 else 'telinga_kiri', 'putih', cone((x*.05, 1.62, .83), (x*.08, 1.78, .8), .035))
        r.add('telinga_kanan' if x < 0 else 'telinga_kiri', 'hitam', cone((x*.06, 1.7, .81), (x*.08, 1.79, .8), .028))
        r.add('kepala', 'hidung', ell((x*.03, 1.385, 1.245), (.012, .015, .01), 1))
    r.add('rahang', 'hidung', ell((0, 1.34, 1.17), (.055, .025, .07)))
    # surai
    for i in range(7):
        t0 = i/6; p = np.array([0, 1.15+.42*t0+.1, .52+.33*t0-.05])
        r.add('leher', 'hitam', ell(p, (.022, .07, .05), 1))
    r.add('ekor', 'putih', limb((0, 1.08, -.68), (0, .75, -.78), .035, .025)); r.add('ekor', 'hitam', limb((0, .75, -.78), (0, .45, -.78), .04, .02))
    D = 3.0
    def diam(t): return {'leher': O(rx=.03*sw(t, D)), 'ekor': O(rx=.2*sw(t, D, 2), rz=.15*sw(t, D, 1)), 'telinga_kanan': O(rz=.1*max(0, sw(t, D, 3))), 'telinga_kiri': O(rz=-.1*max(0, sw(t, D, 2, 1))), 'badan': O(rx=.01*sw(t, D))}
    def jalan(t):
        o = quad_offsets(t, 1.6, .4, .6, LEGS, .015, .02); o['leher'] = O(rx=.06*sw(t, 1.6, 2, 1)); o['ekor'] = O(rz=.3*sw(t, 1.6)); return o
    def lari(t):
        o = quad_offsets(t, .8, .75, .9, LEGS, .05, .05); o['leher'] = O(rx=.15*sw(t, .8, 2, 1)); o['ekor'] = O(rx=.5, rz=.2*sw(t, .8)); return o
    def makan(t):
        D = 3.0; u = t/D; d = sm(u/.2)-sm((u-.8)/.2); o = diam(t)
        o['leher'] = O(rx=.85*d); o['kepala'] = O(rx=.35*d); o['rahang'] = O(rx=.12*max(0, sw(t, D, 4))*d)
        return o
    return r, [('Diam', 3.0, diam), ('Jalan', 1.6, jalan), ('Lari', .8, lari), ('Makan', 3.0, makan)]

def singa():
    M = {'bulu': mat('#d49a4c', .75), 'perut': mat('#e8c890', .75), 'surai': mat('#6b3a16', .85), 'surai2': mat('#8a4e1e', .85), 'hidung': mat('#3a1c1c', .6),
         'mata': mat('#e8b020', .3), 'pupil': mat('#050505', .3), 'gigi': mat('#f4f0e4', .5), 'mulut': mat('#b0545a', .6), 'cakar': mat('#e8c890', .6)}
    r = Rig(M)
    r.bone('akar', None, (0, 0, 0)); r.bone('pinggul', 'akar', (0, .72, -.28)); r.bone('badan', 'pinggul', (0, .78, .2))
    r.bone('leher', 'badan', (0, .85, .42)); r.bone('kepala', 'leher', (0, .92, .62)); r.bone('rahang', 'kepala', (0, .8, .76))
    r.bone('ekor1', 'pinggul', (0, .8, -.62)); r.bone('ekor2', 'ekor1', (0, .55, -.82))
    for s, x in (('kanan', -1), ('kiri', 1)):
        leg2(r, 'bulu', 'badan', s, 'depan', (x*.16, .62, .3), .3, .3, .08, None, 'cakar')
        leg2(r, 'bulu', 'pinggul', s, 'belakang', (x*.18, .66, -.35), .32, .3, .09, None, 'cakar')
    r.add('badan', 'bulu', ell((0, .78, .2), (.24, .27, .38)))
    r.add('pinggul', 'bulu', ell((0, .72, -.28), (.24, .26, .36))); r.add('pinggul', 'bulu', ell((0, .72, 0), (.22, .24, .26)))
    r.add('badan', 'perut', ell((0, .62, .2), (.14, .12, .3)))
    r.add('kepala', 'bulu', ell((0, .92, .66), (.14, .13, .14)))
    r.add('kepala', 'perut', ell((0, .86, .8), (.08, .065, .08))); r.add('kepala', 'hidung', ell((0, .9, .87), (.03, .02, .02), 1))
    r.add('kepala', 'hidung', limb((0, .89, .87), (0, .84, .87), .006))
    for x in (-1, 1):
        r.add('kepala', 'mata', ell((x*.065, .96, .79), .017, 1)); r.add('kepala', 'pupil', ell((x*.07, .96, .805), (.004, .012, .004), 1))
        r.add('kepala', 'bulu', ell((x*.1, 1.04, .58), (.04, .04, .02))); r.add('kepala', 'perut', ell((x*.1, 1.04, .6), (.025, .025, .01), 1))
    r.add('rahang', 'perut', ell((0, .8, .79), (.05, .02, .07))); r.add('rahang', 'mulut', ell((0, .815, .78), (.04, .01, .06), 1))
    for x in (-1, 1): r.add('kepala', 'gigi', cone((x*.03, .83, .84), (x*.03, .79, .85), .008))
    # surai
    rng = np.random.RandomState(4)
    for i in range(34):
        a = rng.uniform(0, 2*np.pi); rad = rng.uniform(.14, .2)
        c = (np.cos(a)*rad*1.05, .92+np.sin(a)*rad*1.0, .56+rng.uniform(-.04, .05))
        r.add('kepala', 'surai' if i % 2 else 'surai2', ell(c, (.07, .075, .09), 1))
    for i in range(7): r.add('leher', 'surai', ell((rng.uniform(-.12, .12), .7+rng.uniform(0, .2), .34+rng.uniform(-.05, .04)), (.08, .1, .1), 1))
    r.add('ekor1', 'bulu', limb((0, .8, -.62), (0, .55, -.82), .03, .022)); r.add('ekor2', 'bulu', limb((0, .55, -.82), (0, .22, -.85), .022, .018))
    r.add('ekor2', 'surai', ell((0, .15, -.85), (.045, .1, .045)))
    D = 3.0
    def diam(t): return {'badan': O(rx=.012*sw(t, D)), 'ekor1': O(rz=.12*sw(t, D)), 'ekor2': O(rz=.25*sw(t, D, 1, 1)), 'kepala': O(ry=.2*sw(t, D, 1, .5), rx=.04*sw(t, D, 2)), 'rahang': O(rx=.03)}
    def jalan(t):
        o = quad_offsets(t, 1.4, .4, .6, LEGS, .015, .03); o['ekor1'] = O(rz=.2*sw(t, 1.4)); o['ekor2'] = O(rz=.3*sw(t, 1.4, 1, 1)); o['kepala'] = O(rx=.06*sw(t, 1.4, 2, 1)); return o
    def lari(t):
        o = quad_offsets(t, .7, .85, 1.0, LEGS, .06, .08); o['ekor1'] = O(rx=.4); return o
    def mengaum(t):
        D = 2.4; u = t/D; a = sm(u/.2)-sm((u-.75)/.2); o = diam(t)
        o['kepala'] = O(rx=-.5*a); o['rahang'] = O(rx=1.0*a); o['leher'] = O(rx=-.2*a); o['badan'] = O(rx=-.05*a); return o
    def menerkam(t):
        D = 1.6; u = t/D; o = {}
        c = sm(u/.35)-sm((u-.35)/.08); j = sm((u-.4)/.1)-sm((u-.65)/.25)
        h = .45*np.sin(np.pi*min(max((u-.42)/.4, 0), 1)) if .42 < u < .82 else 0
        o['akar'] = O(d=(0, h-.12*c, 0)); o['badan'] = O(rx=.15*c-.2*j); o['pinggul'] = O(rx=.12*c)
        for fb, base in (('depan', -1.3), ('belakang', .6)):
            for s in ('kanan', 'kiri'):
                o[f'paha_{fb}_{s}'] = O(rx=(.8 if fb == 'belakang' else -.2)*c+base*j*(1 if fb == 'depan' else -.6)); o[f'betis_{fb}_{s}'] = O(rx=.8*c-.3*j)
        o['rahang'] = O(rx=.7*sm((u-.55)/.1)*(1-sm((u-.75)/.15))); o['kepala'] = O(rx=-.1*j); o['ekor1'] = O(rx=-.3*j)
        return o
    return r, [('Diam', 3.0, diam), ('Jalan', 1.4, jalan), ('Lari', .7, lari), ('Mengaum', 2.4, mengaum), ('Menerkam', 1.6, menerkam)]

def bangau():
    M = {'bulu': mat('#f5f5f2', .8), 'bulu2': mat('#dcdcd6', .8), 'paruh': mat('#e8a820', .5), 'kaki': mat('#2a2a28', .6), 'mata': mat('#101010', .2), 'mata2': mat('#e8c830', .3)}
    r = Rig(M)
    r.bone('akar', None, (0, 0, 0)); r.bone('badan', 'akar', (0, .62, 0)); r.bone('leher1', 'badan', (0, .68, .14)); r.bone('leher2', 'leher1', (0, .82, .1)); r.bone('kepala', 'leher2', (0, .96, .18))
    r.bone('ekor', 'badan', (0, .64, -.18))
    for s, x in (('kanan', -1), ('kiri', 1)):
        r.bone(f'sayap_{s}', 'badan', (x*.08, .7, .02)); r.bone(f'ujung_sayap_{s}', f'sayap_{s}', (x*.095, .5, -.02))
        r.bone(f'paha_{s}', 'badan', (x*.04, .58, -.01)); r.bone(f'betis_{s}', f'paha_{s}', (x*.04, .3, 0))
    r.add('badan', 'bulu', ell((0, .63, 0), (.09, .1, .21))); r.add('badan', 'bulu2', ell((0, .61, -.08), (.08, .08, .18)))
    r.add('ekor', 'bulu', cone((0, .64, -.18), (0, .58, -.36), .05))
    r.add('leher1', 'bulu', limb((0, .68, .14), (0, .82, .1), .03, .022)); r.add('leher1', 'bulu', ell((0, .68, .14), .035, 1))
    r.add('leher2', 'bulu', limb((0, .82, .1), (0, .96, .18), .022, .02)); r.add('leher2', 'bulu', ell((0, .82, .1), .025, 1))
    r.add('kepala', 'bulu', ell((0, .97, .2), (.026, .028, .05)))
    r.add('kepala', 'paruh', cone((0, .965, .24), (0, .945, .43), .014))
    for x in (-1, 1): r.add('kepala', 'mata2', ell((x*.02, .985, .215), .008, 1)); r.add('kepala', 'mata', ell((x*.025, .985, .219), .004, 1))
    for s, x in (('kanan', -1), ('kiri', 1)):
        r.add(f'sayap_{s}', 'bulu', ell((x*.094, .6, -.03), (.01, .1, .15)))
        r.add(f'ujung_sayap_{s}', 'bulu2', ell((x*.094, .42, -.05), (.008, .11, .12)))
        r.add(f'paha_{s}', 'paruh', limb((x*.04, .58, -.01), (x*.04, .3, 0), .011, .008))
        r.add(f'betis_{s}', 'kaki', limb((x*.04, .3, 0), (x*.04, .02, 0), .008, .007))
        for dx, dz in ((-.025, .06), (0, .08), (.025, .06), (0, -.04)): r.add(f'betis_{s}', 'kaki', limb((x*.04, .02, 0), (x*.04+dx, .008, dz), .006, .003))
    D = 3.0
    def diam(t):
        return {'leher1': O(rx=.03*sw(t, D)), 'leher2': O(rx=-.04*sw(t, D, 1, .5)), 'kepala': O(ry=.15*max(0, sw(t, D, 1, 1)), rx=.05*sw(t, D, 2)),
                'sayap_kanan': O(rz=-.04), 'sayap_kiri': O(rz=.04), 'ekor': O(rx=.04*sw(t, D, 2))}
    def jalan(t):
        D = 2.0; o = diam(t)
        for s, ph in (('kanan', 0), ('kiri', np.pi)):
            o[f'paha_{s}'] = O(rx=-.35*sw(t, D, 1, ph)); o[f'betis_{s}'] = O(rx=.5*max(0, np.cos(2*np.pi*t/D+ph))+.1*sw(t, D, 1, ph))
        o['leher1'] = O(rx=.12*sw(t, D, 2, .5)); o['leher2'] = O(rx=-.1*sw(t, D, 2, .5)); o['akar'] = O(d=(0, .01*abs(np.sin(2*np.pi*t/D)), 0)); return o
    def terbang(t):
        D = .8; a = sw(t, D, 1, 0); o = {}
        for s, x in (('kanan', -1), ('kiri', 1)):
            o[f'sayap_{s}'] = O(rz=x*(1.05+.6*a)*-1*-1); o[f'ujung_sayap_{s}'] = O(rz=x*(.45*sw(t, D, 1, -1.2)))
            o[f'paha_{s}'] = O(rx=.5); o[f'betis_{s}'] = O(rx=.8)
        o['leher1'] = O(rx=.5); o['leher2'] = O(rx=-.5); o['badan'] = O(rx=-.1+.04*a); o['akar'] = O(d=(0, .03*a, 0)); return o
    def mematuk(t):
        D = 1.6; u = t/D; o = diam(t)
        a = sm(u/.3)-sm((u-.3)/.05); b = sm((u-.3)/.07)-sm((u-.55)/.25)
        o['leher1'] = O(rx=-.45*a+.7*b); o['leher2'] = O(rx=.6*a+.4*b); o['kepala'] = O(rx=.3*b); o['badan'] = O(rx=.15*b); return o
    return r, [('Diam', 3.0, diam), ('Jalan', 2.0, jalan), ('Terbang', .8, terbang), ('Mematuk', 1.6, mematuk)]

def penyu():
    M = {'cangkang': mat('#6b6a2c', .55), 'plat': mat('#3e3d18', .55), 'kulit': mat('#9aa560', .6), 'perut': mat('#e8dcae', .65), 'mata': mat('#101010', .2)}
    r = Rig(M)
    r.bone('akar', None, (0, 0, 0)); r.bone('badan', 'akar', (0, .12, 0)); r.bone('kepala', 'badan', (0, .11, .26))
    r.bone('ekor', 'badan', (0, .1, -.26))
    for s, x in (('kanan', -1), ('kiri', 1)):
        r.bone(f'sirip_depan_{s}', 'badan', (x*.15, .1, .12)); r.bone(f'sirip_belakang_{s}', 'badan', (x*.1, .09, -.2))
    r.add('badan', 'cangkang', ell((0, .12, 0), (.18, .075, .25)))
    r.add('badan', 'perut', ell((0, .09, 0), (.15, .04, .21)))
    def plate(x, z, s=.045):
        y = .12+.075*np.sqrt(max(0.02, 1-(x/.18)**2-(z/.25)**2))+.003
        r.add('badan', 'plat', ell((x, y, z), (s, .01, s*1.2), 1))
    for z in (.15, .02, -.11, -.2): plate(0, z, .05 if z in (.02, -.11) else .04)
    for x in (-.1, .1):
        for z in (.1, -.04, -.17): plate(x, z, .04)
    r.add('kepala', 'kulit', limb((0, .11, .2), (0, .12, .28), .05, .04)); r.add('kepala', 'kulit', ell((0, .125, .31), (.045, .04, .06)))
    r.add('kepala', 'perut', cone((0, .115, .34), (0, .108, .385), .022))
    for x in (-1, 1): r.add('kepala', 'mata', ell((x*.036, .14, .325), .009, 1))
    r.add('ekor', 'kulit', cone((0, .1, -.24), (0, .09, -.34), .03))
    for s, x in (('kanan', -1), ('kiri', 1)):
        r.add(f'sirip_depan_{s}', 'kulit', ell((x*.26, .1, .1), (.13, .012, .05)))
        r.add(f'sirip_depan_{s}', 'kulit', ell((x*.17, .105, .13), (.045, .02, .06)))
        r.add(f'sirip_belakang_{s}', 'kulit', ell((x*.17, .09, -.24), (.07, .01, .04)))
    D = 3.0
    def diam(t): return {'kepala': O(rx=.06*sw(t, D, 1)), 'sirip_depan_kanan': O(rz=-.1*sw(t, D)), 'sirip_depan_kiri': O(rz=.1*sw(t, D)), 'badan': O(d=(0, .006*sw(t, D), 0))}
    def renang(t):
        D = 2.0; o = {}
        for s, x in (('kanan', -1), ('kiri', 1)):
            o[f'sirip_depan_{s}'] = O(rz=x*(.2-.65*sw(t, D, 1, 0)), ry=x*.25*sw(t, D, 1, 1.4)); o[f'sirip_belakang_{s}'] = O(rz=x*.3*sw(t, D, 1, 1))
        o['badan'] = O(rx=.05*sw(t, D, 1, 1.6), d=(0, .02*sw(t, D, 1, 1.2), 0)); o['kepala'] = O(rx=-.05*sw(t, D, 1, 1.2)); o['ekor'] = O(ry=.2*sw(t, D, 1)); return o
    def makan(t):
        D = 1.4; u = t/D; a = sm(u/.3)-sm((u-.3)/.05); b = sm((u-.3)/.1)-sm((u-.6)/.3)
        o = diam(t); o['kepala'] = O(rx=.25*a-.1*b, d=(0, 0, .04*a+.07*b)); o['badan'] = O(rx=.05*b); return o
    return r, [('Diam', 3.0, diam), ('Berenang', 2.0, renang), ('Makan', 1.4, makan)]
