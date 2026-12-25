# -*- coding: utf-8 -*-
"""Bergama: brick sample for the near picture s2b: relief 14 mm, mortar pushed back to 9 mm behind the brick faces (drawing choices).  v1, 25 Dec 2026"""
import os
import numpy as np
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, "make_study_corner_v1.py"), encoding="utf-8").read()
ns = {"__file__": os.path.join(HERE, "make_study_corner_v1.py")}
exec(compile(t[:t.index("hp, hc, hb = height(")], "study", "exec"), ns)
h = ns["height"]("medieval_red_brick")
H, e = np.histogram(ndimage.gaussian_filter(h, 2), 100, (0, 1))
H = ndimage.gaussian_filter1d(H.astype(float), 2)
c = (e[1:] + e[:-1]) / 2
print("heights, share per 10 %:", (H.reshape(10, 10).sum(1) / H.sum()).round(3).tolist())
from numpy import percentile as pc
# two groups (Otsu): mortar | brick
w = np.cumsum(H); m = np.cumsum(H * c); T = m[-1]; W = w[-1]
s = (T * w / W - m) ** 2 / (w * (W - w) + 1e-9)
k = c[np.nanargmax(s[:-1])]
lo, hi = np.median(h[h < k]), np.median(h[h >= k])
print("border %.2f, mortar %.2f (%.0f %% of the wall), brick %.2f: now %.1f mm apart" % (k, lo, 100 * (h < k).mean(), hi, 14 * (hi - lo)))
target = 9.0 / 14.0
x = [0.0, lo, hi, 1.0]
top = max(hi, target + 0.03)
y = [0.0, top - target, top, 1.0]
g = np.interp(h, x, y)
print("after: %.1f mm apart" % (14 * (np.median(g[h >= k]) - np.median(g[h < k]))))
ns["wall"]("brick_near", 12.9, 15.1, 0.0, 1.2, 14.62, 0.0012, g, 2.0, 0.014)