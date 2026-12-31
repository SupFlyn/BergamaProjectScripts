# -*- coding: utf-8 -*-
"""Bergama: left and right half of a picture -> one picture, before colour and brightness are set.  v1, 31 Dec 2026.  Plain Python.
Run    python bergama_join_halves_v1.py <view> <mode>          after bergama_octane_outdoor_v1.py -- <view> <mode> left  and  right
Then   python bergama_house_tone_v1.py <view> halves
Works when no FLAG line comes: both halves fit to the pixel and are equally bright where they overlap; with a whole picture of the same view it is compared too."""
import glob, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_block_tone_v1 as T
D = os.path.join(T.ROOT, "output", "bergama_octane", "house")
VIEW, MODE = sys.argv[1:3]


def light(a):
    return np.log(np.maximum(a[..., :3].mean(-1) if a.ndim == 3 else a, 1e-7))


def slide(a, b):
    """how far b has to move to lie on a (rows, columns), looked for up to 8 pixels"""
    a, b = (q - q.mean() for q in (light(a), light(b)))
    best = {}
    for y in range(-8, 9):
        for x in range(-8, 9):
            best[y, x] = float(np.mean((a[8:-8, 8:-8] - np.roll(b, (y, x), (0, 1))[8:-8, 8:-8]) ** 2))
    return min(best, key=best.get)


names = sorted(os.path.basename(f)[len("%s_%s_left_" % (VIEW, MODE)):-4] for f in glob.glob(os.path.join(D, "%s_%s_left_*.npy" % (VIEW, MODE))))
if not names:
    print("FLAG no left half of %s" % VIEW)
for g in names:
    f = os.path.join(D, "%s_%s_right_%s.npy" % (VIEW, MODE, g))
    if not os.path.isfile(f):
        print("FLAG right half of %s missing" % g); continue
    a, b = np.load(os.path.join(D, "%s_%s_left_%s.npy" % (VIEW, MODE, g))), np.load(f)
    LAP = 128                    # twice the LAP of the render script
    p, q = a[:, -LAP:], b[:, :LAP]
    k = float(q[..., :3].mean() / max(p[..., :3].mean(), 1e-9)) if a.ndim == 3 else float(q.mean() / max(p.mean(), 1e-9))
    at = slide(p, q) if light(p).std() > .05 else (0, 0)
    print("%s%-5s right against left in the overlap: brightness x %.3f, shifted by %s pixels" % ("FLAG " if abs(k - 1) > .05 or at != (0, 0) else "", g, k, at))
    w = np.linspace(0, 1, LAP + 2)[1:-1].astype(a.dtype)
    w = w[None, :, None] if a.ndim == 3 else w[None]
    out = np.concatenate([a[:, :-LAP], p * (1 - w) + q * w, b[:, LAP:]], 1)
    np.save(os.path.join(D, "%s_halves_%s.npy" % (VIEW, g)), out)
    f = os.path.join(D, "%s_%s_%s.npy" % (VIEW, MODE, g))
    if os.path.isfile(f) and np.load(f, mmap_mode="r").shape == out.shape:
        o = np.load(f); d = np.abs(np.exp(light(out)) - np.exp(light(o))) / max(float(np.exp(light(o)).mean()), 1e-9)
        m = out.shape[1] // 2
        print("      against the whole picture: left x %.3f, right x %.3f, difference in the seam strip %.3f, elsewhere %.3f" % (out[:, :m].mean() / o[:, :m].mean(), out[:, m:].mean() / o[:, m:].mean(), d[:, m - 64:m + 64].mean(), d.mean()))
print("joined: %d light layers of %s" % (len(names), VIEW))
