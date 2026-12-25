# -*- coding: utf-8 -*-
"""Bergama: raw light of the Octane corner -> the picture as Unreal 5.8 makes it, and the comparison.  v2, 25 Dec 2026.  Run: python bergama_corner_tone_v2.py test3|final3"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_unreal_tone_v1 as U
import bergama_block_tone_v1 as T
D, M = os.path.join(T.ROOT, "output", "bergama_octane", "corner"), sys.argv[1]
a = np.load(os.path.join(D, "corner_v3_%s.npy" % M))[..., :3]
h, w = a.shape[:2]
p = U.picture(a, 5.6, 4000.0, (0.90, 1.05, 1.0, 1.0, 1.0), 1600, 0.5, 0.25)
Image.fromarray((p * 255 + 0.5).astype(np.uint8)).save(os.path.join(D, "corner_v3_%s.png" % M))
r = np.asarray(Image.open(os.path.join(D, "reference_test117.png")).convert("RGB").resize((w, h), Image.BOX), float) / 255
d = np.abs(p - r).mean(-1)
print("mean difference %.4f; over 5 %%: %.1f %% of the pixels, over 10 %%: %.1f %%" % (d.mean(), 100 * (d > .05).mean(), 100 * (d > .1).mean()))
for n, (x0, y0, x1, y1) in {"wall left": (.02, .2, .15, .6), "wall right": (.85, .2, .98, .6), "pot": (.23, .68, .34, .8), "table": (.64, .79, .76, .84), "vase": (.755, .25, .785, .33), "vase middle": (.655, .44, .685, .52), "floor": (.02, .88, .085, .98), "chair": (.5, .85, .6, .88), "shelf door": (.65, .90, .71, .945), "basket": (.69, .08, .725, .14)}.items():
    q = np.s_[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    print("  %-12s Octane %s  Unreal %s" % (n, p[q].mean((0, 1)).round(3).tolist(), r[q].mean((0, 1)).round(3).tolist()))
for n, (x, y) in {"plaster left": (60, 60), "plaster middle": (620, 40), "plaster right": (1400, 260)}.items():
    f = lambda i: i[y:y + 160, x:x + 160].mean(-1)
    g = lambda q: float((q - np.asarray(Image.fromarray(q.astype(np.float32), "F").resize((8, 8), Image.BOX).resize((160, 160), Image.BICUBIC))).std())
    print("  %-14s relief contrast Octane %.4f  Unreal %.4f" % (n, g(f(p)), g(f(r))))
