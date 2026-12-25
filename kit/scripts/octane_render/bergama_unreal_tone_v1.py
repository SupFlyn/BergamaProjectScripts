# -*- coding: utf-8 -*-
"""Bergama: Unreal 5.8's own way from light to picture, for raw Octane light.  v1, 25 Dec 2026
Order as in PostProcessTonemap.usf / PostProcessCombineLUTs.usf: exposure 1 / 2^EV (r.EyeAdaptation.LensAttenuation 0.78 in 5.8; 1.2 was the older version), local exposure (project setting 0.8 / 0.8), sharpening, vignette, white balance, gamut expansion, grade, film curve.
Used by the tone steps of the corner and the blocks; nothing in here is fitted to a picture."""
import numpy as np
import bergama_block_tone_v1 as T

LE = 0.8                                                 # r.DefaultFeature.LocalExposure.*ContrastScale of the Unreal projects
W3 = np.array([1 / 3, 1 / 3, 1 / 3])                     # r.AutoExposure.LuminanceMethod 0
WIDE = T.XA @ np.array([[0.5441691, 0.2395926, 0.1666943], [0.2394656, 0.7021530, 0.0583814], [-0.0023439, 0.0361834, 1.0552183]]) @ T.FROM1


def box(a, w, h):
    from PIL import Image
    return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((w, h), Image.BOX))


def local_exposure(c, ev, ref_w):
    """factor per pixel; c = exposed light, ref_w = width of the Unreal picture (its cells are 128 pixels of it)"""
    h, w = c.shape[:2]
    L = np.log2(np.maximum(c @ W3, 1e-6))
    mid = np.log2(0.18)
    # blurred log light: kernel 50 % of the width, exp(-16.7 (d/R)^2), mirrored at the edges
    sw = 200; sh = max(2, round(sw * h / w))
    s = box(L, sw, sh)
    R = 0.25 * sw
    n = int(R)
    k = np.exp(-16.7 * (np.arange(-n, n + 1) / R) ** 2); k /= k.sum()
    for ax in (0, 1):
        q = np.pad(s, [(n, n) if i == ax else (0, 0) for i in (0, 1)], mode="symmetric")
        s = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), ax, q)
    yy, xx = (np.arange(h) + .5) / h * sh - .5, (np.arange(w) + .5) / w * sw - .5

    def lerp2(a, y, x):
        y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
        fy, fx = (y - y0)[:, None], (x - x0)[None]
        g = lambda i, j: a[np.clip(i, 0, a.shape[0] - 1)][:, np.clip(j, 0, a.shape[1] - 1)]
        return (g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy
    blur = lerp2(s, yy, xx)
    # bilateral grid: cells of 128 pixels, 32 steps of light over 30 stops
    cell = 128.0 * w / ref_w
    gw, gh = int(np.ceil(w / cell - 1e-6)), int(np.ceil(h / cell - 1e-6))
    pos = np.clip((L + ev + 10.0) / 30.0, 0, 1) * 31      # L is log2(light / 2^EV); range -10 to 20 EV
    b0 = np.minimum(pos.astype(int), 30); f = pos - b0
    iy, ix = np.repeat((np.arange(h) // cell).astype(int)[:, None], w, 1), np.repeat((np.arange(w) // cell).astype(int)[None], h, 0)
    base = (iy * gw + ix) * 32 + b0
    G = [np.zeros(gh * gw * 32), np.zeros(gh * gw * 32)]
    for off, wt in ((0, 1 - f), (1, f)):
        G[0] += np.bincount((base + off).ravel(), (wt * L).ravel(), gh * gw * 32)
        G[1] += np.bincount((base + off).ravel(), wt.ravel(), gh * gw * 32)
    G = [q.reshape(gh, gw, 32) for q in G]
    y, x = (np.arange(h) + .5) / cell - .5, (np.arange(w) + .5) / cell - .5
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    S = [np.zeros((h, w)), np.zeros((h, w))]
    for dy in (0, 1):
        for dx in (0, 1):
            wy = (y - y0 if dy else 1 - y + y0)[:, None] * (x - x0 if dx else 1 - x + x0)[None]
            j, i = np.clip(y0 + dy, 0, gh - 1)[:, None], np.clip(x0 + dx, 0, gw - 1)[None]
            for off, wt in ((0, 1 - f), (1, f)):
                for q in (0, 1):
                    S[q] += wy * wt * G[q][j, i, b0 + off]
    bil = np.where(S[1] < 1e-3, blur, S[0] / np.maximum(S[1], 1e-9))
    B = bil * 0.4 + blur * 0.6 - mid
    return 2.0 ** (B * (LE - 1))


def sharpen(c, amount, loc):
    """r.Tonemapper.Sharpen; 5 pixels"""
    lum = lambda a: a @ np.array([0.2126, 0.7152, 0.0722])
    p = np.pad(c, ((1, 1), (1, 1), (0, 0)), mode="edge")
    n = [p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]]
    a = lum(c)
    e = np.clip(1 - loc * np.max([np.abs(a - lum(q)) for q in n], 0), 0, 1)
    f = (-e * amount / 6)[..., None]
    return np.maximum(c * (1 + 4 * -f) + sum(n) * f, 0)


def grade(c, wb, g):
    """white balance, gamut expansion, saturation, contrast, gain, film curve -> sRGB numbers"""
    c = c @ T.white_balance(wb).T @ T.TO1.T
    y = (c @ T.Y1)[..., None]
    k = c / np.where(np.abs(y) < 1e-9, 1e-9, y) - 1
    amt = (1 - 2.0 ** (-4 * (k * k).sum(-1, keepdims=True))) * (1 - 2.0 ** (-4 * y * y))
    c = c + (c @ WIDE.T - c) * amt
    y = (c @ T.Y1)[..., None]
    c = np.maximum(y + (c - y) * g[0], 0)
    c = (c / 0.18) ** g[1] * 0.18 * np.array(g[2:5])
    return T.srgb(T.film(c) @ T.FROM1.T)


def picture(raw, ev, wb, g, ref_w, sharp=0.0, vignette=0.0, local=True):
    """raw = light / 2^EV as bergama_octane_raw gives it, background already in it"""
    c = np.maximum(raw.astype(np.float64), 0)
    h, w = c.shape[:2]
    m = local_exposure(c, ev, ref_w) if local else np.ones((h, w))
    if sharp:
        c = sharpen(c, sharp, m)
    c = c * m[..., None]
    if vignette:
        A = w / h
        y, x = np.mgrid[0:h, 0:w]
        q = 2 ** .5 / (1 + A * A) ** .5 * vignette
        x, y = ((x + .5) / w * 2 - 1) * A * q, ((y + .5) / h * 2 - 1) * q
        c = c * (1 / (1 + x * x + y * y) ** 2)[..., None]
    return grade(c, wb, g)
