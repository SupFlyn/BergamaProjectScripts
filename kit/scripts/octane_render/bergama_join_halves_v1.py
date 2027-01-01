# -*- coding: utf-8 -*-
"""Bergama: upright strips of a picture -> one picture, before colour and brightness are set.  v1, 31 Dec 2026.  Plain Python.
Run    python bergama_join_halves_v1.py <view> <mode> [words]          after bergama_octane_outdoor_v1.py -- <view> <mode> [words] 1of2  and  2of2 (or 1of3 ...)
Then   python bergama_house_tone_v1.py <view> joined[_words]
Works when no FLAG line comes: the strips fit to the pixel and are equally bright where they overlap; with a whole picture of the same view it is compared too."""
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


TAG = "_".join([MODE] + sorted(q.replace("=", "") for q in sys.argv[3:]))      # the same words as for the strips
found = sorted(glob.glob(os.path.join(D, "%s_%s_1of*_*.npy" % (VIEW, TAG))))
N = max((int(os.path.basename(f)[len("%s_%s_1of" % (VIEW, TAG)):].split("_")[0]) for f in found), default=0)      # number of strips
names = sorted(os.path.basename(f)[len("%s_%s_1of%d_" % (VIEW, TAG, N)):-4] for f in found if "_1of%d_" % N in f and not f.endswith("_mask.npy"))
if not names:
    print("FLAG no first strip of %s %s" % (VIEW, TAG))
LAP = 128                                                   # twice the LAP of the render script
OUT_ = "joined" + ("_" + TAG[len(MODE) + 1:] if TAG != MODE else "")
for g in names:
    F = [os.path.join(D, "%s_%s_%dof%d_%s.npy" % (VIEW, TAG, i, N, g)) for i in range(1, N + 1)]
    if not all(os.path.isfile(f) for f in F):
        print("FLAG strips of %s missing" % g); continue
    out = np.load(F[0])
    for i, f in enumerate(F[1:], 2):
        b = np.load(f); p, q = out[:, -LAP:], b[:, :LAP]
        k = float(q[..., :3].mean() / max(p[..., :3].mean(), 1e-9)) if out.ndim == 3 else float(q.mean() / max(p.mean(), 1e-9))
        if float(p[..., :3].mean()) < 1e-8:
            k = 1.0                                          # an empty layer
        at = slide(p, q) if light(p).std() > .05 else (0, 0)
        print("%s%-5s strip %d against %d in the overlap: brightness x %.3f, shifted by %s pixels" % ("FLAG " if abs(k - 1) > .05 or at != (0, 0) else "", g, i, i - 1, k, at))
        w = np.linspace(0, 1, LAP + 2)[1:-1].astype(b.dtype)
        w = w[None, :, None] if b.ndim == 3 else w[None]
        out = np.concatenate([out[:, :-LAP], p * (1 - w) + q * w, b[:, LAP:]], 1)
    np.save(os.path.join(D, "%s_%s_%s.npy" % (VIEW, OUT_, g)), out)
    f = os.path.join(D, "%s_%s_%s.npy" % (VIEW, TAG, g))
    if os.path.isfile(f) and np.load(f, mmap_mode="r").shape == out.shape:
        o = np.load(f); d = np.abs(np.exp(light(out)) - np.exp(light(o))) / max(float(np.exp(light(o)).mean()), 1e-9)
        W = out.shape[1]; S = [slice(int(W * i / N) - 64, int(W * i / N) + 64) for i in range(1, N)]
        print("      against the whole picture: brightness x %.3f, difference in the seam strips %.3f, everywhere %.3f" % (out[..., :3].mean() / o[..., :3].mean() if out.ndim == 3 else out.mean() / o.mean(), np.mean([d[:, q].mean() for q in S]), d.mean()))
f = os.path.join(D, "%s_%s_air.npy" % (VIEW, OUT_))
if os.path.isfile(f):
    os.utime(f)                                              # rooms: the tone step takes the rays in the air only when they are newer than the sky
print("joined: %d light layers of %s from %d strips; now: python bergama_house_tone_v1.py %s %s" % (len(names), VIEW, N, VIEW, OUT_))
