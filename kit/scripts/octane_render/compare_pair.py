# -*- coding: utf-8 -*-
"""colour, contrast and gloss of two pictures of the pair in the same five areas;  python compare_pair.py left.png right_v2.png"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
A = {"top left": (60, 300, 300, 700), "top right": (40, 280, 760, 1240), "middle": (240, 420, 300, 640), "lower left": (560, 720, 60, 330), "lower right": (610, 720, 700, 1150)}
I = [np.asarray(Image.open(p).convert("RGB")).astype(float) / 255 for p in sys.argv[1:3]]
print("glint = brighter than the blurred surroundings (12 px) by more than .10; dark = darker by more than .10")
for n, (a, b, c, d) in A.items():
    for k, i in zip("12", I):
        L = i @ [.2126, .7152, .0722]; h = (L - nd.gaussian_filter(L, 12))[a:b, c:d]; q = i[a:b, c:d]; m = q.reshape(-1, 3).mean(0)
        g, w = h > .10, h < -.10; lab, cnt = nd.label(g); s = np.bincount(lab.ravel())[1:]; s = s[s > 3]
        print("%-11s %s  mean %s  blue-red %+.3f  contrast %.3f  glints %4.1f %% of the area, %3d of them, middle size %3.0f px  dark %4.1f %%  fine contrast %.3f" % (n, k, m.round(3), m[2] - m[0], L[a:b, c:d].std(), 100 * g.mean(), len(s), np.median(s) if len(s) else 0, 100 * w.mean(), h.std()))
