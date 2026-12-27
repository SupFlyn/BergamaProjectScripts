# -*- coding: utf-8 -*-
"""Bergama: current of a river stretch with a straight bank and nothing standing in it, where a liquid simulation gives the same everywhere.  v1, 26 Dec 2026.  Plain Python (numpy)
Speed grows with depth^(2/3) (Manning), slows down to zero in the last decimetres at the bank (done by bergama_water_waves_v1.py), middle of the river = 0.20 m per s, the look choice of V7.
Run     python bergama_water_even_current_v1.py <block>  ->  cached/bergama_octane/liquid/<block>_even.npz ; then bergama_water_waves_v1.py <block> even 10"""
import os, sys
import numpy as np
R = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
K, c = sys.argv[1], .055
X0, NX = (-13.035, 397) if K.startswith("j_") else (-6, 364)
x, y = X0 + (np.arange(NX) + .5) * c, -15 + (np.arange(545) + .5) * c
i, j = (np.clip(((q + 12) * 50).astype(int), 0, 1199) for q in (x, y))
h = np.load(os.path.join(R, "output", "bergama_octane", "water", K + "_bed.npy"))[np.ix_(j, i)] - (69.1527 + .0009 * x[None] + .0020 * y[:, None])
d = np.maximum(-h, 0)
v = -.20 * (d / np.median(d[d > .03])) ** (2 / 3)
os.makedirs(os.path.join(R, "cached", "bergama_octane", "liquid"), exist_ok=True)
np.savez(os.path.join(R, "cached", "bergama_octane", "liquid", K + "_even.npz"), u=0 * v, v=v, h=0 * v, solid=h > -.03, box=[X0, X0 + NX * c, -15, -15 + 545 * c], cell=c)
print("depth middle %.2f m, speed 5-95 %% %s m/s" % (np.median(d[d > .03]), np.percentile(-v[d > .03], [5, 95]).round(3)))
