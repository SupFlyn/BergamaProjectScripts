# -*- coding: utf-8 -*-
"""Bergama: calmer, paler copy of a sky photo (Poly Haven, CC0).  v2, 25 Dec 2026
python bergama_sky_calm_v2.py HDR_FOLDER SOURCE NAME [share [paler]]      (files <name>_1k.hdr and _4k.hdr in the HDR folder of the render script)
Clouds and gaps are drawn towards the mean of their height ring by share (0.6), colours paler by "paler" (0.33); the sun and everything 12 x brighter than the middle stay. Drawing choice."""
import os, re, sys
import numpy as np

HDR = sys.argv[1]
SRC, DST, SHARE = sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 0.6
PALER = float(sys.argv[5]) if len(sys.argv) > 5 else 0.33


def read(path):
    b = open(path, "rb").read()
    i = b.index(b"\n\n") + 2
    j = b.index(b"\n", i)
    h, w = [int(x) for x in re.findall(rb"\d+", b[i:j])]
    p, out = j + 1, np.zeros((h, 4, w), np.uint8)
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0
            while x < w:
                n = b[p]
                if n > 128:
                    out[y, c, x:x + n - 128] = b[p + 1]
                    x, p = x + n - 128, p + 2
                else:
                    out[y, c, x:x + n] = np.frombuffer(b, np.uint8, n, p + 1)
                    x, p = x + n, p + n + 1
    return b[:j + 1], out


for r in ("1k", "4k"):
    head, q = read(os.path.join(HDR, "%s_%s.hdr" % (SRC, r)))
    C = q[:, :3].astype(float) * 2.0 ** (q[:, 3:4].astype(float) - 136)
    Y = np.einsum("ycx,c->yx", C, (0.2126, 0.7152, 0.0722))
    half = len(Y) // 2
    keep = (Y > 12 * np.median(Y[:half])) | (Y <= 0)
    M = np.where(keep[:, None], np.nan, C)
    ring = np.nanmean(M, 2)
    k = 5 * half // 90                                       # soft over 5 degrees of height
    ring = np.stack([np.convolve(np.pad(np.nan_to_num(ring[:, c]), k, "edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid") for c in range(3)], 1)
    N = C * (1 - SHARE) + ring[:, :, None] * SHARE
    N = N * (1 - PALER) + np.einsum("ycx,c->yx", N, (0.2126, 0.7152, 0.0722))[:, None] * PALER
    N = np.where(keep[:, None], C, N)
    m, e = np.frexp(N.max(1))
    B = np.concatenate([np.clip(N * 2.0 ** (8 - e)[:, None], 0, 255), (e + 128)[:, None]], 1).astype(np.uint8)
    h, _, w = B.shape
    out = bytearray(head)
    for row in B:
        out += bytes((2, 2, w >> 8, w & 255))
        for ch in row:
            for x in range(0, w, 128):
                part = ch[x:x + 128].tobytes()
                out += bytes((len(part),)) + part
    open(os.path.join(HDR, "%s_%s.hdr" % (DST, r)), "wb").write(out)
    print("%s_%s.hdr: %d x %d, spread of the sky brightness %.2f -> %.2f" % (DST, r, w, h, Y[:half].std() / Y[:half].mean(), np.einsum("ycx,c->yx", N, (0.2126, 0.7152, 0.0722))[:half].std() / Y[:half].mean()))
