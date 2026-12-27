# -*- coding: utf-8 -*-
"""Bergama: simulated river surface of one block, for the water V6 of bergama_octane_water_v1.py.  v1, 26 Dec 2026.  Plain Python with numpy and scipy, no graphics card, 1 to 3 minutes.
Run     python bergama_water_surface_v1.py <block>            after "<block> V6-prep" of the water script
Reads   output/bergama_octane/water/<block>_prep.npz    rel: height of the solid ground above the water surface (rows low y to high y), ducks, down: +1 or -1
Writes  output/bergama_octane/water/<block>_surface.npz h: wave height in metres, solid, s: metres of river between the bank and each point (stream function); rows low y to high y"""
import os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import types
sys.modules.setdefault("bpy", types.ModuleType("bpy"))      # the water module names Blender, the simulation does not need it
import bergama_water_one_v1 as ONE
import bergama_water_sim_v1 as SIM
KEY = sys.argv[1]
W = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets", "output", "bergama_octane", "water")
P = np.load(os.path.join(W, KEY + "_prep.npz"))
sign, N = int(P["down"]), 1024
B = ndimage.zoom((P["rel"] > 0).T.astype(np.float32), N / P["rel"].shape[0], order=1, grid_mode=True, mode="nearest") > .5      # first index x
size, right = 24.0, B[-1]
if 0.02 < right.mean() < .98:                                   # the river leaves over the right edge: 12 m more river there, the bank goes on in a straight line, else the current would end at a wall
    y = np.where(~B.all(0))[0]
    x = np.argmin(B[:, y], axis=0)
    a, b = np.polyfit(y, x, 1)
    m = N * 3 // 2
    X, Y = np.meshgrid(np.arange(m), np.arange(m) - (m - N) // 2, indexing="ij")
    C = X < a * Y + b
    j = (m - N) // 2
    C[:N, j:j + N] = B
    for q in range(j):                                          # above and below the block: like its edge rows inside the block's width
        C[:N, q], C[:N, j + N + q] = B[:, 0], B[:, -1]
    B, size = C, 36.0
    print("river leaves over the right edge: field made 36 m wide, bank line %.2f m per m" % a)
else:
    j = 0
off = j * 24.0 / N
ducks = [(x, y + off, a, b) for x, y, a, b in P["ducks"].tolist()]
print(KEY, "runs to", "+y" if sign > 0 else "-y", "| water %.0f %%" % (100 * (~B).mean()), "| ducks", [tuple(round(q, 2) for q in d) for d in ducks])
c = 256
vy = ONE.current(ndimage.zoom(B.astype(np.float32), c / B.shape[0], order=1, grid_mode=True, mode="nearest") > .5, size / c, sign)[1] * sign
s = np.cumsum(np.clip(vy, -2, 2), axis=0) * size / c
H, _ = SIM.river(B, size, sign, ducks, n=B.shape[0])
s = ndimage.zoom(s, B.shape[0] / c, order=1, grid_mode=True, mode="nearest")
H, s, B = (q[:N, j:j + N].T for q in (H, s, B))
print("height %.2f mm (middle), 99.9 %% %.2f mm, across the river %.1f m" % (np.median(abs(H[~B])) * 1000, np.percentile(abs(H[~B]), 99.9) * 1000, s.max()))
np.savez(os.path.join(W, KEY + "_surface.npz"), h=H.astype(np.float32), solid=B, s=s.astype(np.float32))
