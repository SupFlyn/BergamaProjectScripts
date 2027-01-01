# -*- coding: utf-8 -*-
"""Bergama: brings a saved state of Pro Particles to the level of our own water; its waves below half a metre and its speeds stay.  v1, 2 Jan 2027.  New file.
How     every column of water is stretched from the ground up by what it lacks on average within half a metre; the same share of particles is added (or left out), so the packing stays
Run     python bergama_pro_level_v1.py <state.npy> <new.npy> <ground.npz> <flow.npz>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
import bergama_river_piece_v1 as RP
RP.deep_line(True)
a = np.load(sys.argv[1]); Z = np.load(sys.argv[3])["Z"]; h = np.load(sys.argv[4])["h"]; S = RP.surface(h, Z); g = RP.DX
x, y, z = a["pos"].T.astype(float); i, j = np.clip(((y - RP.Y0) / g).astype(int), 0, RP.NY - 1), np.clip(((x - RP.X0) / g).astype(int), 0, RP.NX - 1)
T = np.full(Z.shape, -9.0); np.maximum.at(T, (i, j), z); ok = (T > Z + .03) & (h > .03)
D = lambda q: nd.gaussian_filter(np.where(ok, q, 0), 10) / np.maximum(nd.gaussian_filter(ok.astype(float), 10), 1e-3)
L = np.clip(D(S - T - .005), -.06, .08); H = np.maximum(D(T - Z), .05); f = np.clip(1 + L / H, .7, 1.5)[i, j]
up = z > Z[i, j]; n = np.where(up, Z[i, j] + (z - Z[i, j]) * f, z); rng = np.random.default_rng(3); r = rng.random(len(a))
b = a.copy(); p = a["pos"].copy(); p[:, 2] = n; b["pos"] = p; more = b[up & (r < f - 1)].copy(); q = more["pos"] + rng.uniform(-.006, .006, more["pos"].shape); more["pos"] = q; more["id"] = a["id"].max() + 1 + np.arange(len(more))
c = np.concatenate([b[~up | (r < np.minimum(f, 1))], more]); c["old_pos"] = c["pos"]; np.save(sys.argv[2], c)
T2 = np.full(Z.shape, -9.0); np.maximum.at(T2, (np.clip(((c["pos"][:, 1] - RP.Y0) / g).astype(int), 0, RP.NY - 1), np.clip(((c["pos"][:, 0] - RP.X0) / g).astype(int), 0, RP.NX - 1)), c["pos"][:, 2])
print("particles %d -> %d, level against ours, middle %.1f -> %.1f cm; fields %s" % (len(a), len(c), 100 * np.median((T - S)[ok]), 100 * np.median((T2 - S)[ok]), a.dtype.names))
