# -*- coding: utf-8 -*-
"""Bergama: what the current draws on the river: streaks along the flow, thin foam at stones and behind them.  v1, 28 Dec 2026.  Used by bergama_octane_water_v4.py; numpy only.
marks(dry, u, v): square fields over 24 x 24 m, rows from low y; dry = ground above the water; u, v in metres per second -> streak (height, mean steepness 1), foam (cover 0 to 1), both n x n"""
import numpy as np

S = 24.0


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def soft(a, s):
    k = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.rfftfreq(a.shape[1])[None] ** 2))
    return np.fft.irfft2(np.fft.rfft2(a) * k, a.shape).astype(np.float32)


def grain(seed, size, n):
    """random field with spots of about `size` metres, spread 1"""
    a = soft(np.random.default_rng(seed).standard_normal((n, n), np.float32), size / S * n / 2.4)
    return (a - a.mean()) / a.std()


def grow(a, n):
    q = np.clip((np.arange(n) + .5) * a.shape[0] / n - .5, 0, a.shape[0] - 1.001)
    i, f = q.astype(int), (q % 1).astype(np.float32)
    a = a[i] * (1 - f)[:, None] + a[i + 1] * f[:, None]
    return a[:, i] * (1 - f) + a[:, i + 1] * f


def near(a, y, x):
    n = a.shape[0]
    return a[np.clip(y + .5, 0, n - 1).astype(np.int32), np.clip(x + .5, 0, n - 1).astype(np.int32)]


def marks(dry, u, v, n=2048, reach=1.3, tail=1.1):
    dry = grow(dry.astype(np.float32), n) > .5
    u, v = grow(u.astype(np.float32), n), grow(v.astype(np.float32), n)
    sp = np.hypot(u, v)
    mid = max(float(np.median(sp[~dry & (sp > .02)])), 1e-3)
    dx, dy = u / np.maximum(sp, 1e-4), v / np.maximum(sp, 1e-4)
    px = n / S
    shore = sst(.03, .22, soft(dry.astype(np.float32), .07 * px)) * ~dry                      # the first centimetres of water beside stones and bank
    push = np.clip(soft(np.where(dry, 0, sp), .12 * px) / mid, 0, 1.5) * sst(.15, .8, soft(np.where(dry, 0, sp), .2 * px) / mid)      # only where the water moves
    src = shore * push * sst(-.6, .8, grain(5, .35, n))
    fine, wide = grain(1, .045, n), grain(2, .16, n)
    Y, X = np.mgrid[0:n, 0:n].astype(np.float32)
    foam, line, wt = src.copy(), fine + .8 * wide, 1.0
    step = 1.5
    for side in (-1, 1):                                                                       # -1: against the current, where the foam comes from
        y, x = Y.copy(), X.copy()
        for k in range(1, int((tail * 2 if side < 0 else reach) * px / step)):
            a, b = near(dy, y, x), near(dx, y, x)
            y += side * step * a; x += side * step * b
            d = k * step / px
            if d < reach:
                w = np.cos(np.pi / 2 * d / reach) ** 2
                line += w * (near(fine, y, x) + .8 * near(wide, y, x)); wt += w if side < 0 else 0
            if side < 0 and k % 2 == 0:
                foam = np.maximum(foam, near(src, y, x) * np.exp(-d / tail * 1.6))
    line = (line - line[~dry].mean()) / line[~dry].std()
    line *= ~dry * np.clip(sp / mid, 0, 1.3) * (.25 + .75 * sst(-1.0, 1.0, grain(6, 1.6, n)))      # in soft patches, not the same everywhere
    gy, gx = np.gradient(line, S / n)
    streak = line / np.sqrt((gx * gx + gy * gy)[~dry & (sp < 5 * mid)].mean())
    lace = 1 - np.abs(grain(8, .05, n)) * 1.3                                                    # thin threads, open between them
    foam = soft(foam, 1.0)
    cover = soft(sst(.42, 1.05, foam * .95 + .28 * lace + .08 * line) * sst(.05, .40, foam), 1.2) * .34      # fewer and softer than before (28 Dec)
    edge = np.minimum(np.minimum(X, n - 1 - X), np.minimum(Y, n - 1 - Y)) / px                   # the cut faces of the block are no stones: no foam within half a metre
    return streak.astype(np.float32), (cover * sst(.4, .8, edge) * ~dry).astype(np.float32)
