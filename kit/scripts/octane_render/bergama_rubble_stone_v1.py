# -*- coding: utf-8 -*-
"""Bergama: own picture of an old rubble stone wall (colour, relief, roughness), 2.4 x 2.4 m, repeats without a seam.  v1, 27 Dec 2026
Stones in uneven courses with recessed joints; the grain comes from the concrete scan that is already in the project (Poly Haven, CC0). Nothing is downloaded.
Run:    python bergama_rubble_stone_v1.py <folder of concrete_floor_worn_001> <output folder>
Writes  rock_tile_floor_col.jpg, _nor.jpg, _rough.jpg (the name that the material table uses for the old bridge and old walls)
Works when the last line is "rubble done"."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC, OUT, N, SIZE = sys.argv[1], sys.argv[2], 2048, 2.4
rng = np.random.default_rng(7)
px = N / SIZE


def noise(cells, seed):
    """smooth noise that repeats, -1 to 1"""
    g = np.random.default_rng(seed).normal(size=(cells, cells))
    z = ndi.zoom(np.pad(g, 3, mode="wrap"), N / cells, order=3)
    o = int(3 * N / cells)
    z = z[o:o + N, o:o + N]
    return z / np.abs(z).max()


yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
wx = xx + noise(14, 1) * 0.045 * px + noise(50, 2) * 0.012 * px     # the joints wander
wy = yy + noise(14, 3) * 0.055 * px + noise(50, 4) * 0.012 * px
h = rng.uniform(0.14, 0.34, 40)
h = h[:np.searchsorted(np.cumsum(h), SIZE) + 1]
rows = np.concatenate([[0], np.cumsum(h / h.sum() * N)])
wy %= N
row = np.clip(np.searchsorted(rows, wy.ravel(), side="right").reshape(N, N) - 1, 0, len(h) - 1)
ID, edge, count = np.zeros((N, N), np.int32), np.zeros((N, N), np.float32), 0
for r in range(len(h)):
    w = rng.uniform(0.18, 0.62, 30)
    w = w[:np.searchsorted(np.cumsum(w), SIZE) + 1]
    cols = np.concatenate([[0], np.cumsum(w / w.sum() * N)])
    m = row == r
    u = (wx[m] + rng.uniform(0, N)) % N
    c = np.clip(np.searchsorted(cols, u, side="right") - 1, 0, len(w) - 1)
    ID[m] = count + c
    a, b = np.minimum(u - cols[c], cols[c + 1] - u), np.minimum(wy[m] - rows[r], rows[r + 1] - wy[m])
    q = 0.05 * px                                                       # round corners
    a2, b2 = np.maximum(q - a, 0), np.maximum(q - b, 0)
    edge[m] = q - np.hypot(a2, b2)
    count += len(w)
joint = 0.008 * px * (1 + 0.5 * noise(30, 5))
s = np.clip((edge - joint) / (0.016 * px), 0, 1)
stone = s * s * (3 - 2 * s)                                             # 0 in the joint, 1 on the stone
src = {k: Image.open(os.path.join(SRC, "concrete_floor_worn_001_%s.jpg" % k)).convert("RGB").resize((N, N)) for k in ("col", "rough")}
col, rough = np.asarray(src["col"], np.float32) / 255, np.asarray(src["rough"], np.float32) / 255
ox, oy = rng.integers(0, N, count)[ID], rng.integers(0, N, count)[ID]
iy, ix = (yy.astype(int) + oy) % N, (xx.astype(int) + ox) % N
grain = col[iy, ix]
tone = np.clip(rng.normal(1.0, 0.14, count), 0.7, 1.3)[ID][..., None]
warm = rng.normal(0.03, 0.022, count)[ID][..., None] * np.array([1, 0.1, -1], np.float32)
c = grain * tone * (1 + warm) * (1 + 0.10 * noise(90, 6) + 0.10 * noise(25, 7))[..., None]
mortar = grain.mean((0, 1)) * 0.62 * (1 + 0.15 * noise(200, 8))[..., None]
c = mortar + (c - mortar) * stone[..., None]
H = stone * 0.020 * (1 + rng.normal(0, 0.25, count)[ID]) + stone * (0.004 * noise(40, 9) + 0.002 * noise(150, 10))      # metres
H = ndi.gaussian_filter(H, 1.5, mode="wrap")
dx, dy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 * px, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 * px
n = np.stack([-dx, dy, np.ones_like(H)], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
r = np.clip(rough * 0 + 0.86 + 0.08 * (1 - stone[..., None]), 0, 1)
os.makedirs(OUT, exist_ok=True)
for k, a in (("col", c), ("nor", n * 0.5 + 0.5), ("rough", r)):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "rock_tile_floor_%s.jpg" % k), quality=93)
print("%d stones in %d courses" % (count, len(h)))
print("rubble done")
