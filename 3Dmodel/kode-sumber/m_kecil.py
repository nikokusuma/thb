import numpy as np
from rig import *

def tikus():
    M = {'bulu': mat('#8a7968', .8), 'perut': mat('#c9b8a6', .8), 'pink': mat('#e8a0a8', .6),
         'mata': mat('#101010', .3), 'ekor': mat('#d9a3a0', .7)}
    r = Rig(M)
    r.bone('akar', None, (0, 0, 0)); r.bone('badan', 'akar', (0, .075, 0))
    r.bone('kepala', 'badan', (0, .08, .09)); r.bone('ekor1', 'badan', (0, .06, -.13)); r.bone('ekor2', 'ekor1', (0, .045, -.28))
    for s, x in (('kanan', -1), ('kiri', 1)):
        r.bone(f'kaki_depan_{s}', 'badan', (x*.04, .06, .07)); r.bone(f'kaki_belakang_{s}', 'badan', (x*.045, .06, -.08))
    r.add('badan', 'bulu', ell((0, .075, -.02), (.06, .06, .12)))
    r.add('badan', 'perut', ell((0, .06, -.01), (.05, .045, .1)))
    r.add('kepala', 'bulu', ell((0, .085, .115), (.045, .042, .065)))
    r.add('kepala', 'bulu', cone((0, .082, .16), (0, .075, .215), .03))
    r.add('kepala', 'pink', ell((0, .075, .213), .011, 1))
    for x in (-1, 1):
        r.add('kepala', 'pink', ell((x*.034, .128, .095), (.027, .031, .008)))
        r.add('kepala', 'bulu', ell((x*.034, .126, .09), (.024, .028, .007)))
        r.add('kepala', 'mata', ell((x*.032, .1, .14), .009, 1))
        for k in (-1, 0, 1):
            r.add('kepala', 'perut', limb((x*.015, .078+k*.007, .19), (x*.075, .082+k*.02, .2), .0015))
    r.add('ekor1', 'ekor', limb((0, .06, -.13), (0, .045, -.28), .012, .008))
    r.add('ekor2', 'ekor', limb((0, .045, -.28), (0, .06, -.42), .008, .003))
    for s, x in (('kanan', -1), ('kiri', 1)):
        r.add(f'kaki_depan_{s}', 'bulu', limb((x*.04, .06, .07), (x*.04, .01, .085), .014, .01))
        r.add(f'kaki_depan_{s}', 'pink', ell((x*.04, .008, .1), (.012, .008, .02), 1))
        r.add(f'kaki_belakang_{s}', 'bulu', ell((x*.05, .05, -.08), (.03, .045, .055)))
        r.add(f'kaki_belakang_{s}', 'bulu', limb((x*.05, .05, -.08), (x*.045, .01, -.06), .016, .01))
        r.add(f'kaki_belakang_{s}', 'pink', ell((x*.045, .008, -.04), (.012, .008, .03), 1))
    def base(t, D, A, bob=0):
        off = {}
        for s, x, ph in (('kanan', 1, 0), ('kiri', -1, np.pi)):
            off[f'kaki_depan_{s}'] = O(rx=-A*sw(t, D, 1, ph)); off[f'kaki_belakang_{s}'] = O(rx=A*sw(t, D, 1, ph))
        off['akar'] = O(d=(0, bob*abs(sw(t, D, 1, 0)), 0)); off['ekor1'] = O(ry=.35*sw(t, D, 1)); off['ekor2'] = O(ry=.4*sw(t, D, 1, 1))
        return off
    def diam(t):
        D = 2.0; return {'badan': O(rx=.02*sw(t, D)), 'kepala': O(rx=.07*sw(t, D, 2), ry=.15*sw(t, D, 1)), 'ekor1': O(ry=.15*sw(t, D, 1)), 'ekor2': O(ry=.2*sw(t, D, 1, 1))}
    def jalan(t): o = base(t, 1.0, .5, .006); o['kepala'] = O(rx=.05*sw(t, 1.0, 2)); return o
    def lari(t): o = base(t, .5, .8, .015); o['badan'] = O(rx=.08*sw(t, .5, 1, 1)); return o
    def makan(t):
        D = 1.2; o = diam(t); n = .5-.5*np.cos(2*np.pi*3*t/D)
        o['kepala'] = O(rx=.5+.15*n); o['badan'] = O(rx=.12)
        o['kaki_depan_kanan'] = O(rx=-.5-.3*n); o['kaki_depan_kiri'] = O(rx=-.5-.3*n); return o
    return r, [('Diam', 2.0, diam), ('Jalan', 1.0, jalan), ('Lari', .5, lari), ('Makan', 1.2, makan)]

def ular():
    M = {'kulit': mat('#5f7d2c', .5), 'pola': mat('#2b3a12', .5), 'perut': mat('#e5d9a0', .6),
         'mata': mat('#f2c230', .3, emis='#3a2a00'), 'lidah': mat('#d02030', .5), 'pupil': mat('#050505', .3)}
    r = Rig(M); N = 13; zs = [.42-.07*i for i in range(N)]
    def rad(i): return [.03, .034, .036, .038, .04, .04, .039, .037, .033, .028, .022, .015, .009][i]
    r.bone('akar', None, (0, rad(6), zs[6]))
    prev = 'akar'; names = {6: 'akar'}
    for i in range(5, 0, -1):
        nm = f'badan_d{6-i}'; r.bone(nm, prev, (0, rad(i), zs[i])); names[i] = nm; prev = nm
    r.bone('kepala', prev, (0, .03, zs[0]+.0)); r.bone('rahang', 'kepala', (0, .026, zs[0]+.03))
    prev = 'akar'
    for i in range(7, N):
        nm = f'ekor_{i-6}'; r.bone(nm, prev, (0, rad(i), zs[i])); names[i] = nm; prev = nm
    for i in range(1, N):
        b = names[i]; z = zs[i]; rr = rad(i)
        r.add(b, 'kulit', ell((0, rr, z-.0), (rr, rr, .056)))
        r.add(b, 'perut', ell((0, rr*.55, z), (rr*.9, rr*.5, .055)))
        r.add(b, 'pola', ell((0, rr*1.0, z), (rr*1.03, rr*1.03, .017)))
    r.add('kepala', 'kulit', ell((0, .03, zs[0]+.01), (.03, .02, .05)))
    r.add('kepala', 'kulit', ell((0, .03, zs[0]+.05), (.022, .015, .035)))
    for x in (-1, 1):
        r.add('kepala', 'mata', ell((x*.021, .04, zs[0]+.03), .008, 1)); r.add('kepala', 'pupil', ell((x*.027, .04, zs[0]+.034), (.002, .007, .003), 1))
    r.add('kepala', 'perut', ell((0, .016, zs[0]+.02), (.026, .008, .05)))
    r.add('rahang', 'perut', ell((0, .012, zs[0]+.055), (.02, .006, .04)))
    r.add('rahang', 'lidah', limb((0, .012, zs[0]+.085), (0, .012, zs[0]+.16), .003))
    for x in (-1, 1): r.add('rahang', 'lidah', limb((0, .012, zs[0]+.16), (x*.02, .012, zs[0]+.2), .002))
    D = 3.0
    def gel(t, A, ph=.9, spd=1):
        o = {}
        for i in range(1, N):
            if i == 6: continue
            o[names[i]] = O(ry=A*sw(t, D, spd, -ph*i))
        return o
    def diam(t):
        o = gel(t, .05, .5); o['rahang'] = O(rx=.03*(1+sw(t, D, 2))); return o
    def melata(t): return gel(t, .22, .9)
    def menyerang(t):
        T = 2.4; u = t/T; o = gel(t, .04, .5)
        up = sm(u/.45) if u < .45 else 1-sm((u-.55)/.2) if u < .75 else 0
        strike = sm((u-.45)/.1)-sm((u-.6)/.25) if u > .45 else 0
        for k, a in ((1, .55), (2, .55), (3, -.45), (4, -.5), (5, .0)):
            o[f'badan_d{k}'] = O(rx=-(a if a > 0 else a)*up*(1 if k < 3 else 1)*(1-.0))
        o['badan_d4'] = O(rx=.9*up-.9*strike); o['badan_d5'] = O(rx=.5*up-.4*strike)
        o['badan_d1'] = O(rx=-.35*up); o['badan_d2'] = O(rx=-.5*up+.3*strike)
        o['badan_d3'] = O(rx=-.2*up)
        o['rahang'] = O(rx=.9*strike if strike > 0 else 0); o['akar'] = O(d=(0, 0, .12*strike)); return o
    def Dm(t): return diam(t)
    return r, [('Diam', D, Dm), ('Melata', D, melata), ('Menyerang', 2.4, menyerang)]

def belalang():
    M = {'hijau': mat('#6fb52c', .55), 'hijau2': mat('#4a8a1e', .55), 'sayap': mat('#a9c860', .5), 'mata': mat('#1a1a10', .3),
         'perut': mat('#d6e08a', .6), 'kaki': mat('#78c030', .55)}
    r = Rig(M)
    r.bone('akar', None, (0, 0, 0)); r.bone('badan', 'akar', (0, .06, 0)); r.bone('kepala', 'badan', (0, .07, .08))
    for s, x in (('kanan', -1), ('kiri', 1)):
        r.bone(f'antena_{s}', 'kepala', (x*.01, .095, .105)); r.bone(f'sayap_{s}', 'badan', (x*.02, .088, .02))
        r.bone(f'kaki_depan_{s}', 'badan', (x*.02, .05, .05)); r.bone(f'kaki_tengah_{s}', 'badan', (x*.022, .05, .01))
        r.bone(f'paha_belakang_{s}', 'badan', (x*.022, .055, -.03)); r.bone(f'betis_belakang_{s}', f'paha_belakang_{s}', (x*.04, .1, -.085))
    r.add('badan', 'hijau', ell((0, .06, .03), (.026, .03, .05)))
    r.add('badan', 'hijau2', ell((0, .062, -.085), (.022, .026, .09)))
    r.add('badan', 'perut', ell((0, .045, -.08), (.018, .016, .085)))
    r.add('kepala', 'hijau', ell((0, .072, .1), (.021, .028, .03)))
    r.add('kepala', 'hijau', ell((0, .06, .12), (.016, .018, .02)))
    for x in (-1, 1):
        r.add('kepala', 'mata', ell((x*.019, .085, .105), .009, 1))
        r.add(f'antena_{"kanan" if x < 0 else "kiri"}', 'hijau2', limb((x*.01, .095, .105), (x*.025, .15, .16), .002, .001))
        r.add(f'sayap_{"kanan" if x < 0 else "kiri"}', 'sayap', ell((x*.027, .09, -.07), (.016, .004, .11)))
        s = 'kanan' if x < 0 else 'kiri'
        r.add(f'kaki_depan_{s}', 'kaki', limb((x*.02, .05, .05), (x*.04, .0, .075), .006, .003))
        r.add(f'kaki_tengah_{s}', 'kaki', limb((x*.022, .05, .01), (x*.05, .0, .0), .006, .003))
        r.add(f'paha_belakang_{s}', 'hijau', limb((x*.022, .055, -.03), (x*.04, .1, -.085), .013, .009))
        r.add(f'betis_belakang_{s}', 'kaki', limb((x*.04, .1, -.085), (x*.045, .0, -.15), .006, .003))
    def base(t, D, A):
        o = {}
        for s, p1, p2 in (('kanan', 0, np.pi), ('kiri', np.pi, 0)):
            o[f'kaki_depan_{s}'] = O(rx=-A*sw(t, D, 1, p1)); o[f'kaki_tengah_{s}'] = O(rx=-A*sw(t, D, 1, p2)); o[f'paha_belakang_{s}'] = O(rx=.5*A*sw(t, D, 1, p1))
        return o
    def diam(t):
        D = 2.5; return {'antena_kanan': O(rx=.2*sw(t, D, 2), rz=.1*sw(t, D, 3)), 'antena_kiri': O(rx=.2*sw(t, D, 2, 1), rz=-.1*sw(t, D, 3)), 'badan': O(rx=.02*sw(t, D))}
    def jalan(t): o = base(t, 1.0, .5); o['antena_kanan'] = O(rx=.2*sw(t, 1, 2)); o['antena_kiri'] = O(rx=.2*sw(t, 1, 2, 1)); o['akar'] = O(d=(0, .004*abs(sw(t, 1.0)), 0)); return o
    def melompat(t):
        D = 1.6; u = t/D; o = {}
        crouch = sm(u/.3)-sm((u-.3)/.05); air = sm((u-.33)/.07)-sm((u-.8)/.15)
        h = .22*np.sin(np.pi*min(max((u-.35)/.5, 0), 1)) if .35 < u < .85 else 0
        fold = crouch*1.0
        for s in ('kanan', 'kiri'):
            o[f'paha_belakang_{s}'] = O(rx=-.9*fold+.5*air); o[f'betis_belakang_{s}'] = O(rx=1.7*fold-1.0*air)
            o[f'sayap_{s}'] = O(rz=(-1 if s == 'kanan' else 1)*(.9*air*(1+.3*sw(t, .12))))
            o[f'kaki_depan_{s}'] = O(rx=-.3*air)
        o['badan'] = O(rx=-.12*air-.1*crouch); o['akar'] = O(d=(0, h-.02*crouch, 0))
        return o
    return r, [('Diam', 2.5, diam), ('Jalan', 1.0, jalan), ('Melompat', 1.6, melompat)]

def kadal():
    M = {'kulit': mat('#7a8f3a', .6), 'pola': mat('#3d4a1c', .6), 'perut': mat('#e0d08a', .65), 'mata': mat('#e8b020', .3), 'pupil': mat('#050505', .3), 'lidah': mat('#c83040', .5)}
    r = Rig(M)
    r.bone('akar', None, (0, 0, 0)); r.bone('badan', 'akar', (0, .07, 0)); r.bone('kepala', 'badan', (0, .075, .1)); r.bone('rahang', 'kepala', (0, .062, .13))
    r.bone('ekor1', 'badan', (0, .06, -.1)); r.bone('ekor2', 'ekor1', (0, .052, -.22)); r.bone('ekor3', 'ekor2', (0, .04, -.34))
    for s, x in (('kanan', -1), ('kiri', 1)):
        r.bone(f'kaki_depan_{s}', 'badan', (x*.05, .06, .07)); r.bone(f'kaki_belakang_{s}', 'badan', (x*.05, .06, -.07))
    r.add('badan', 'kulit', ell((0, .07, 0), (.05, .042, .12)))
    r.add('badan', 'perut', ell((0, .055, 0), (.04, .03, .11)))
    for z in (.07, .02, -.03, -.08): r.add('badan', 'pola', ell((0, .075, z), (.035, .042, .012)))
    r.add('kepala', 'kulit', ell((0, .075, .13), (.036, .03, .05)))
    r.add('kepala', 'kulit', cone((0, .072, .155), (0, .066, .22), .025))
    for x in (-1, 1):
        r.add('kepala', 'mata', ell((x*.028, .09, .125), .01, 1)); r.add('kepala', 'pupil', ell((x*.034, .09, .13), (.003, .007, .004), 1))
    r.add('rahang', 'perut', ell((0, .058, .17), (.024, .008, .05)))
    r.add('rahang', 'lidah', limb((0, .058, .21), (0, .058, .27), .0025))
    r.add('ekor1', 'kulit', limb((0, .06, -.1), (0, .052, -.22), .035, .026))
    r.add('ekor2', 'kulit', limb((0, .052, -.22), (0, .04, -.34), .026, .017))
    r.add('ekor3', 'pola', limb((0, .04, -.34), (0, .03, -.5), .017, .003))
    for s, x in (('kanan', -1), ('kiri', 1)):
        for nm, z in (('depan', .07), ('belakang', -.07)):
            b = f'kaki_{nm}_{s}'
            r.add(b, 'kulit', limb((x*.05, .06, z), (x*.095, .05, z), .017, .013))
            r.add(b, 'kulit', limb((x*.095, .05, z), (x*.1, .006, z+.012), .013, .009))
            r.add(b, 'perut', ell((x*.1, .006, z+.03), (.014, .005, .03), 1))
    def base(t, D, A):
        o = {}
        for s, x, ph in (('kanan', 1, 0), ('kiri', -1, np.pi)):
            o[f'kaki_depan_{s}'] = O(ry=x*A*sw(t, D, 1, ph)); o[f'kaki_belakang_{s}'] = O(ry=-x*A*sw(t, D, 1, ph))
        o['badan'] = O(ry=.1*sw(t, D, 1)); o['kepala'] = O(ry=-.12*sw(t, D, 1)); o['ekor1'] = O(ry=-.3*sw(t, D, 1, .5)); o['ekor2'] = O(ry=.35*sw(t, D, 1, .2)); o['ekor3'] = O(ry=.4*sw(t, D, 1, 0))
        return o
    def diam(t):
        D = 2.4; return {'badan': O(rx=.02*sw(t, D)), 'rahang': O(rx=.05*(1+sw(t, D, 1))), 'ekor2': O(ry=.15*sw(t, D, 1)), 'ekor3': O(ry=.2*sw(t, D, 1, 1))}
    def jalan(t): return base(t, 1.0, .5)
    def lari(t): o = base(t, .5, .8); o['akar'] = O(d=(0, .006, 0)); return o
    def sergap(t):
        D = 1.4; u = t/D; o = diam(t)
        a = sm(u/.35)-sm((u-.35)/.1); b = sm((u-.35)/.08)-sm((u-.55)/.3)
        o['badan'] = O(rx=.15*a-.1*b); o['kepala'] = O(rx=-.1*b)
        o['rahang'] = O(rx=.8*b); o['akar'] = O(d=(0, 0, .12*b+0*a))
        for s in ('kanan', 'kiri'): o[f'kaki_depan_{s}'] = O(ry=(1 if s == 'kanan' else -1)*.5*b)
        return o
    return r, [('Diam', 2.4, diam), ('Jalan', 1.0, jalan), ('Lari', .5, lari), ('Menyergap', 1.4, sergap)]

def udang():
    M = {'kulit': mat('#f08a60', .45), 'kulit2': mat('#d8603a', .45), 'perut': mat('#fbc8a8', .5), 'mata': mat('#101010', .2), 'antena': mat('#e87848', .5)}
    r = Rig(M)
    r.bone('akar', None, (0, 0, 0)); r.bone('dada', 'akar', (0, .1, .03))
    ys = [.105, .1, .088, .072]; zs = [-.04, -.09, -.13, -.16]
    prev = 'dada'
    for i in range(4): r.bone(f'perut_{i+1}', prev, (0, ys[i], zs[i])); prev = f'perut_{i+1}'
    r.bone('ekor', prev, (0, .05, -.185))
    for s, x in (('kanan', -1), ('kiri', 1)):
        r.bone(f'antena_{s}', 'dada', (x*.012, .12, .1)); r.bone(f'kaki_{s}', 'dada', (x*.02, .085, .03))
    r.add('dada', 'kulit', ell((0, .105, .045), (.034, .036, .07)))
    r.add('dada', 'kulit2', cone((0, .12, .1), (0, .14, .17), .012))
    for x in (-1, 1):
        r.add('dada', 'perut', limb((x*.016, .12, .09), (x*.026, .125, .115), .004)); r.add('dada', 'mata', ell((x*.026, .127, .118), .007, 1))
        s = 'kanan' if x < 0 else 'kiri'
        r.add(f'antena_{s}', 'antena', limb((x*.012, .12, .1), (x*.05, .15, .17), .002)); r.add(f'antena_{s}', 'antena', limb((x*.05, .15, .17), (x*.07, .16, .0), .0015, .001))
        for k in range(4):
            z = .08-k*.022; r.add(f'kaki_{s}', 'perut', limb((x*.02, .085, z), (x*.04, .035, z+.03), .004, .002))
    for i in range(4):
        z = zs[i]; yy = ys[i]
        r.add(f'perut_{i+1}', 'kulit' if i % 2 == 0 else 'kulit2', ell((0, yy-.0, z-.0), (.03-.002*i, .03-.002*i, .04)))
        r.add(f'perut_{i+1}', 'perut', ell((0, yy-.02, z), (.016, .012, .035)))
        for x in (-1, 1): r.add(f'perut_{i+1}', 'perut', limb((x*.012, yy-.025, z), (x*.02, yy-.055, z-.02), .003, .002))
    for x in (-1, 0, 1): r.add('ekor', 'kulit2', ell((x*.02, .045, -.205), (.014, .004, .035)))
    D = 2.0
    def diam(t):
        return {'antena_kanan': O(ry=.15*sw(t, D, 1), rx=.1*sw(t, D, 2)), 'antena_kiri': O(ry=-.15*sw(t, D, 1, 1), rx=.1*sw(t, D, 2, 1)), 'akar': O(d=(0, .003*sw(t, D), 0))}
    def berenang(t):
        D = 1.0; o = diam(t)
        for i in range(1, 5): o[f'perut_{i}'] = O(rx=-.18*(1+sw(t, D, 1, -i*.6))*.6)
        o['ekor'] = O(rx=-.2*sw(t, D, 1, -3.2))
        for s, x in (('kanan', 1), ('kiri', -1)): o[f'kaki_{s}'] = O(rx=.5*sw(t, D, 3, 0))
        o['akar'] = O(d=(0, .008*sw(t, D, 1, 1), 0)); return o
    def melesat(t):
        D = 1.2; u = t/D; o = diam(t); c = sm(u/.4)-sm((u-.4)/.08)
        for i in range(1, 5): o[f'perut_{i}'] = O(rx=-.55*c)
        o['ekor'] = O(rx=-.5*c); return o
    return r, [('Diam', 2.0, diam), ('Berenang', 1.0, berenang), ('Melesat', 1.2, melesat)]
