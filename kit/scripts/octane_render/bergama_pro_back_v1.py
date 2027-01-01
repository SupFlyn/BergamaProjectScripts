# -*- coding: utf-8 -*-
"""Bergama: our own surface in the back of the close-up, the calculated water only round, between and below the stones.  Finds the line across the river where both levels are closest and blends over 50 cm round it.  v1, 2 Jan 2027.  New file.
Run     python bergama_pro_back_v1.py <skin.npz> <new skin.npz> [wide=.5] [x=10.8,11.75]      writes the line (x for every row) as "back"; the picture script blends there with our finished sheet"""
import os, sys, math
os.environ["BGA_PRO_WATER"] = "0"; A_ = sys.argv[:]; sys.argv = A_[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bergama_pro_water_v1 as P
RP = P.RP


def share(x, line, wide): return RP.sst(-wide / 2, wide / 2, x[None] - line[:, None])      # 0 = our surface, 1 = the calculated one


if __name__ == "__main__":
    from scipy import ndimage as nd                          # not in Blender's Python, which only reads share()
    RP.deep_line(True); O = dict(a.split("=") for a in A_[3:]); wide = float(O.get("wide", .5)); a, b = (float(t) for t in O.get("x", "10.8,11.75").split(","))
    D = r"D:\Bergama\cached\water_pair" + "\\"; Z = np.load(D + "ground.npz")["Z"]; F = np.load(D + "flow.npz"); h, u, v = F["h"], F["u"], F["v"]; q = dict(np.load(A_[1])); X, Y, E = q["X"], q["Y"], q["E"].astype(float); d = X[1] - X[0]
    f = lambda A: P.ground_fine(A, X, Y); g, o = f(Z), f(RP.surface(h, Z)); full = o + f(RP.ripples(h, u, v)); wet = (E > g + .01) & (f(h) > .01)
    W = nd.gaussian_filter(wet.astype(float), .1 / d); G = nd.gaussian_filter((E - o) * wet, .1 / d) / np.maximum(W, .05); C = G ** 2 + .0003 * (W < .5); C = nd.gaussian_filter(C, (.05 / d, wide / 4 / d))
    i = np.nonzero((X >= a) & (X <= b))[0]; c = C[:, i]; T = c.copy(); back = np.zeros(c.shape, int); step = 1e-5                                 # the cheapest line from side to side, at most 45 degrees
    for r in range(1, len(Y)):
        k = np.stack([np.r_[np.inf, T[r - 1, :-1]] + step, T[r - 1], np.r_[T[r - 1, 1:], np.inf] + step]); w = k.argmin(0); back[r] = w - 1; T[r] += k.min(0)
    line = np.zeros(len(Y), int); line[-1] = T[-1].argmin()
    for r in range(len(Y) - 1, 0, -1): line[r - 1] = line[r] + back[r][line[r]]
    line = nd.gaussian_filter1d(X[i][line], .12 / d); m = share(X, line, wide); N = m * E + (1 - m) * full; zone = (m > .01) & (m < .99) & wet & (Y > Y[0] + .35)[:, None] & (Y < Y[-1] - .35)[:, None]
    kink = np.hypot(*np.gradient(m, d)) * np.abs(G); print("blend at x %.2f to %.2f; level difference there, middle %.1f, 95 %% below %.1f, largest %.1f cm; slope that the blend adds: middle %.3f, 95 %% below %.3f, largest %.3f; squares over .03: %.0f cm2 of %.0f" % (line.min(), line.max(), *(100 * np.percentile(np.abs(G[zone]), (50, 95, 100))), *np.percentile(kink[zone], (50, 95, 100)), 1e4 * d * d * (kink[zone] > .03).sum(), 1e4 * d * d * zone.sum()))
    l, t = np.argmin(abs(Y - 10.36)), np.argmin(abs(X - 12.43)); print("chute: share of the calculated water %.3f, smallest within 30 cm %.3f" % (m[l, t], m[l - 24:l + 25, t - 24:t + 25].min()))
    q["back"] = line; q["back_wide"] = wide; np.savez(A_[2], **q)