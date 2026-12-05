"""Ukur kehalusan gerak: lonjakan percepatan sudut (jerk) per klip, dan sambungan loop."""
import sys, json, struct, numpy as np
def load(p):
    b = open(p, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L])
    bin_ = b[20 + L + 8:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]
        n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(bin_, np.float32, a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], n)
    return j, acc
for p in sys.argv[1:]:
    j, acc = load(p)
    print(p.split('/')[-1])
    for an in j['animations']:
        worst = 0; seam = 0
        for ch in an['channels']:
            if ch['target']['path'] != 'rotation': continue
            s = an['samplers'][ch['sampler']]; t = acc(s['input'])[:, 0]; q = acc(s['output']).astype(float)
            dt = np.diff(t).mean()
            ang = 2 * np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(1)), 0, 1)) / dt    # kecepatan sudut
            if len(ang) > 2:
                acc2 = np.abs(np.diff(ang)) / dt                                        # perubahan kecepatan
                worst = max(worst, np.percentile(acc2, 99))
            seam = max(seam, 2 * np.arccos(min(1, abs(float(q[0] @ q[-1])))))
        print('  %-10s lonjakan-kecepatan(p99) %6.1f rad/s2   beda awal-akhir %.3f rad' % (an['name'], worst, seam))
