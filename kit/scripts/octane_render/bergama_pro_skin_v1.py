# -*- coding: utf-8 -*-
"""Bergama: our own top sheet of the water from the particles of Pro Particles; replaces the tool's mesher (120 s limit, thousands of inner bubbles).  v1, 2 Jan 2027.  New file.
How     particles counted in fine boxes, softened over about half a cell; the sheet is the highest place in every column where the water is half as dense as inside (found between the boxes); single drops are thinner than that and vanish
Run     python bergama_pro_skin_v1.py <particles .npy/.npz> <cell> <x0,x1,y0,y1> <out.npz>     out = v, f like a mesh of the tool, so the older steps read it unchanged"""
import sys, time
import numpy as np


def sheet(P, cell, box, d=.01, soft=.5):
    """P: particles x,y,z.  -> X, Y, heights (nan = no water)"""
    from scipy import ndimage as nd
    x0, x1, y0, y1 = box; dz = .005; z0 = float(np.percentile(P[:, 2], .01)) - .05; z1 = float(np.percentile(P[:, 2], 99.99)) + .08
    n = (int(round((y1 - y0) / d)), int(round((x1 - x0) / d)), int((z1 - z0) / dz) + 1)
    k = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1) & (P[:, 2] > z0) & (P[:, 2] < z1); P = P[k]
    i, j, q = ((P[:, 1] - y0) / d).astype(np.int64), ((P[:, 0] - x0) / d).astype(np.int64), ((P[:, 2] - z0) / dz).astype(np.int64)
    i, j = np.minimum(i, n[0] - 1), np.minimum(j, n[1] - 1)
    D = np.bincount((i * n[1] + j) * n[2] + q, minlength=n[0] * n[1] * n[2]).reshape(n).astype(np.float32)
    D *= (.56 * cell) ** 3 / (d * d * dz)                    # 1 = packed as filled at the start
    for ax, s in ((0, soft * cell / d), (1, soft * cell / d), (2, .6 * cell / dz)):
        D = nd.gaussian_filter1d(D, s, axis=ax, mode="nearest", truncate=3)
    w = D >= .5; top = n[2] - 1 - np.argmax(w[..., ::-1], -1); has = w.any(-1) & (top < n[2] - 1)
    t = np.minimum(top, n[2] - 2)[..., None]; a, b = np.take_along_axis(D, t, -1)[..., 0], np.take_along_axis(D, t + 1, -1)[..., 0]
    H = z0 + dz * (top + .5 + np.clip((a - .5) / np.maximum(a - b, 1e-6), 0, 1))
    return x0 + d * (np.arange(n[1]) + .5), y0 + d * (np.arange(n[0]) + .5), np.where(has, H, np.nan)


def mesh(X, Y, H):
    ok = ~np.isnan(H); ny, nx = H.shape; c = ok[1:, 1:] & ok[:-1, 1:] & ok[1:, :-1] & ok[:-1, :-1]
    j, i = np.nonzero(c); a = j * nx + i; f = np.concatenate([np.stack([a, a + 1, a + nx + 1], 1), np.stack([a, a + nx + 1, a + nx], 1)])
    use, f = np.unique(f, return_inverse=True); x, y = np.meshgrid(X, Y)
    return np.stack([x.ravel()[use], y.ravel()[use], H.ravel()[use]], 1).astype(np.float32), f.reshape(-1, 3)


if __name__ == "__main__":
    t0 = time.time(); a = np.load(sys.argv[1], mmap_mode="r" if sys.argv[1].endswith("npy") else None)
    P = np.array(a["pos"] if getattr(a, "dtype", None) is None or a.dtype.names else a, np.float32); X, Y, H = sheet(P, float(sys.argv[2]), [float(q) for q in sys.argv[3].split(",")]); v, f = mesh(X, Y, H)
    np.savez(sys.argv[4], v=v, f=f); print("sheet of %d particles: %d points, %.1f %% without water, %.0f s" % (len(P), len(v), 100 * np.isnan(H).mean(), time.time() - t0))
