# -*- coding: utf-8 -*-
"""Wave simulation for the Bergama river (25 Dec 2026): small gravity and surface-tension waves (linear water wave theory, real dispersion) that travel over a slow current
which runs around the stones. The stones, swimming ducks and a few drops make the waves. Speeds and strengths are drawing choices, not measurements."""
import numpy as np
from scipy import ndimage, fft
import bergama_water_one_v1 as ONE

def run(solid, size, sign, ducks=(), speed=.45, depth=.4, T=11.0, dt=.05, seed=3, n=640, pad=1.5, drops=7):
    """solid: square mask over size x size m, the river runs along the 2nd axis; ducks: (x, y, dir_x, dir_y) from the corner in m. Returns height in m on n x n, and the current"""
    solid = ndimage.binary_closing(solid, iterations=6, border_value=0) | solid; r = np.random.default_rng(seed); st = size / n; p = int(pad / st); m = n + 2 * p; m = fft.next_fast_len(m, real=True); q = m - n - p
    B = ndimage.zoom(solid.astype(np.float32), n / solid.shape[0], order=1, grid_mode=True, mode="nearest") > .5
    c = 256; Bc = ndimage.zoom(solid.astype(np.float32), c / solid.shape[0], order=1, grid_mode=True, mode="nearest") > .5
    vx, vy, _ = ONE.current(Bc, size / c, sign); cap = lambda v: np.pad(np.clip(ndimage.zoom(v, n / c, order=1, grid_mode=True, mode="nearest"), -2, 2), ((p, q),) * 2, mode="edge").astype(np.float32) * speed
    U, V = cap(vx), cap(vy); S = np.pad(B, ((p, q),) * 2, mode="edge")
    I, J = np.meshgrid(np.arange(m, dtype=np.float32), np.arange(m, dtype=np.float32), indexing="ij"); back = np.stack((I - U * dt / st, J - V * dt / st))
    k = np.hypot(fft.fftfreq(m, st)[:, None], fft.rfftfreq(m, st)[None]) * 2 * np.pi; g_ = 9.81 + 7.3e-5 * k * k; kt = k * np.tanh(k * depth); w = np.sqrt(kt * g_); w[0, 0] = 1
    damp = np.exp(-(.10 + 4e-5 * k * k) * dt); co, si = np.cos(w * dt) * damp, np.sin(w * dt) * damp; a, b = kt / w * si, g_ / w * si
    d = np.minimum(np.minimum(I, m - 1 - I), np.minimum(J, m - 1 - J)) * st; keep = (1 - .25 * np.clip(1 - d / pad, 0, 1) ** 2) * np.where(S, .75, 1)
    dist = ndimage.distance_transform_edt(~S) * st; rim = np.exp(-(dist / .16) ** 2) * ~S; G = np.gradient(ndimage.gaussian_filter(dist, 3), st); push = np.clip(-(G[0] * U + G[1] * V), 0, None) / speed * rim
    blob = lambda x, y, s: np.exp(-(((I - p) * st - x) ** 2 + ((J - p) * st - y) ** 2) / (2 * s * s))
    band = lambda: (lambda z: z / z.std())((lambda z: ndimage.gaussian_filter(z, .07 / st, mode="wrap") - ndimage.gaussian_filter(z, .20 / st, mode="wrap"))(r.normal(size=(m, m)).astype(np.float32)))
    at = lambda q, x, y: float(q[min(m - 1, max(0, int(x / st) + p)), min(m - 1, max(0, int(y / st) + p))])
    ducks = [(x, y, .34 * ex + at(U, x, y), .34 * ey + at(V, x, y)) for x, y, ex, ey in ducks]      # 0.34 m/s through the water, whichever way the river runs
    N_ = int(T / dt); H = np.zeros((m, m), np.float32); F = H.copy(); lap = band(); free = np.argwhere(~B & (ndimage.distance_transform_edt(~B) * st > 1.5)) * st
    D = [(int(N_ - r.uniform(1.2, 4.5) / dt), *free[r.integers(len(free))]) for _ in range(drops)]
    for i in range(N_):
        H, F = (ndimage.map_coordinates(z, back, order=3, mode="grid-wrap") for z in (H, F))
        if i % 5 == 0: lap = .6 * lap + .8 * band()
        P = rim * lap * .035 + push * .45
        t = (i - N_) * dt
        for x, y, ex, ey in ducks: P = P + .8 * blob(x + ex * t, y + ey * t, .10)
        F = F - (P * dt).astype(np.float32)
        for j, x, y in D:
            if i == j: H = H - (.035 * blob(x, y, .085)).astype(np.float32)
        h, f = fft.rfft2(H, workers=4), fft.rfft2(F, workers=4)
        H, F = (fft.irfft2(z, s=(m, m), workers=4).astype(np.float32) * keep for z in (co * h + a * f, co * f - b * h))
    cut = lambda z: z[p:p + n, p:p + n]
    return cut(H), cut(U), cut(V), B

def river(solid, size, sign, ducks=(), seed=3, waves=.022, breath=.010, lines=.006, n=1024, **kw):
    """the finished height field: simulated waves + a breath of wind in long patches + faint lines along the current"""
    H, U, V, B = run(solid, size, sign, ducks, seed=seed, n=int(640 * size / 24), **kw); st = size / len(H); open_ = ndimage.distance_transform_edt(~B) * st > .5
    steep = lambda Z: np.sqrt(np.mean((np.gradient(Z, st)[0] ** 2 + np.gradient(Z, st)[1] ** 2)[open_]))
    every = lambda Z: np.sqrt(np.mean(np.gradient(Z, st)[0] ** 2 + np.gradient(Z, st)[1] ** 2))
    g = np.hypot(*np.gradient(H, st)); print("SIM: steepness mean %.4f, 99 %% %.4f" % (steep(H), np.percentile(g[open_], 99))); r = np.random.default_rng(seed + 1); w = ndimage.gaussian_filter(r.normal(size=H.shape), 1.3 / st); w = w / w.std() * 1.3; gx, gy = np.gradient(w, st); far = np.clip(ndimage.distance_transform_edt(~B) * st / 1.5, 0, 1)
    U, V = U + .11 * gy * far, V - .11 * gx * far; q = np.maximum(np.hypot(U, V), 1e-6); ux, uy = U / q, V / q          # slow eddies bend the lines
    R = lambda a, b: (lambda w: ndimage.gaussian_filter(w, a / st) - ndimage.gaussian_filter(w, b / st))(r.normal(size=H.shape).astype(np.float32))
    br = ONE.along(R(.055, .18), uy, -ux, int(.22 / st)); pt = ndimage.gaussian_filter(r.normal(size=H.shape), (.5 / st, 1.9 / st)); pt = np.clip(pt / pt.std() * .7 + .35, 0, 1.6); br = br * pt
    ln = ONE.along(R(.10, .32), ux.astype(np.float32), uy.astype(np.float32), int(1.1 / st)); ln = ln * np.clip(.6 + .8 * ndimage.gaussian_filter(r.normal(size=H.shape), 1.0 / st) * 2 * np.sqrt(np.pi) * 1.0 / st, 0, 1.6)
    s = steep(H) or 1; Z = H * waves / s; gz = ndimage.gaussian_filter(np.hypot(*np.gradient(Z, st)), .08 / st); Z = Z / np.maximum(1, gz / .07) + br * breath / every(br) + ln * lines / every(ln)
    return ndimage.zoom(Z, n / len(H), order=3, grid_mode=True, mode="nearest"), (U, V, B)
