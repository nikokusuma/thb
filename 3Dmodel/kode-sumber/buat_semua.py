"""Membuat ulang 13 model rantai makanan (v1.6.0) lengkap dengan rangka dan animasi.
Pakai:  pip install trimesh numpy scipy   lalu   python buat_semua.py
Hasil ditulis ke ../models/hewan dan ../models/tanaman."""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import write_glb
HERE = os.path.dirname(os.path.abspath(__file__))
DAFTAR = {'hewan': [('m_kecil', ['tikus', 'ular', 'belalang', 'kadal', 'udang']), ('m_besar', ['bangau', 'penyu', 'zebra', 'singa'])],
          'tanaman': [('m_tumbuhan', ['padi', 'ganggang', 'rumput_laut', 'fitoplankton'])]}
for kat, mods in DAFTAR.items():
    for mod, fns in mods:
        m = importlib.import_module(mod)
        for fn in fns:
            rig, clips = getattr(m, fn)()
            out = os.path.join(HERE, '..', 'models', kat, fn + '.glb')
            print(fn, write_glb(out, rig, clips) // 1024, 'KB', [c[0] for c in clips])
