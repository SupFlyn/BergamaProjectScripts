# -*- coding: utf-8 -*-
"""Bergama: takes out the white dots, single sun rays that the render noise left over, from the sun part of a raw picture before the tone step.  Glints on waves stay: they have bright surroundings or are larger.  v1, 2 Jan 2027.  New file.
Run     python bergama_pro_dots_v1.py <..._sun.npy> [<new ..._sun.npy>]     without a second name: only counts"""
import sys
import numpy as np
from scipy import ndimage as nd
a = np.load(sys.argv[1]); Y = a[..., :3] @ np.array([.2126, .7152, .0722]); m = nd.median_filter(Y, 9)
l, n = nd.label(Y > np.maximum(12 * m, .25), np.ones((3, 3))); z = np.bincount(l.ravel(), minlength=n + 1); top = nd.maximum(Y, l, np.arange(n + 1)) if n else np.zeros(1)
ok = (z <= 20) & (top > .5); ok[0] = False; hot = nd.binary_dilation(ok[l], iterations=2)
b = a.copy()
for c in range(3): b[..., c][hot] = nd.median_filter(a[..., c], 13)[hot]
print("%d dots, %d of %d pixels changed; largest value %.1f -> %.1f; light of the sun part %.1f %% less" % (ok.sum(), hot.sum(), hot.size, Y.max(), (b[..., :3] @ np.array([.2126, .7152, .0722])).max(), 100 * (1 - b[..., :3].sum() / a[..., :3].sum())))
if len(sys.argv) > 2: np.save(sys.argv[2], b)