# -*- coding: utf-8 -*-
"""Bergama: stones that stand dry in our water stand dry in the new water too; the level comes down to ours only round the named stones and blends out softly, everywhere else the surface stays untouched.  v3, 2 Jan 2027.  New file.
Kept    the chute between the two big stones, pinned in the review of 1 Jan 22:20 UTC ("water behaves much better over here"), is not touched at all; at the big stone only the back left edge comes down
Run     python bergama_pro_skin_level_v2.py <skin.npz> <new skin.npz> [out=.35] [width=.3] [only=look]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
import bergama_pro_water_v1 as P, bergama_water_pair_v1 as WP
RP = P.RP; RP.deep_line(True); D = r"D:\Bergama\cached\water_pair" + "\\"; O = dict(a.split("=") for a in sys.argv[3:])
Z = np.load(D + "ground.npz")["Z"]; h = np.load(D + "flow.npz")["h"]; q = dict(np.load(sys.argv[1])); X, Y, E = q["X"], q["Y"], q["E"].astype(float); d = X[1] - X[0]
g, o, ho = P.ground_fine(Z, X, Y), P.ground_fine(RP.surface(h, Z), X, Y), P.ground_fine(h, X, Y); dry0 = nd.binary_opening(ho < .004, iterations=2); lab, n = nd.label(dry0)
xx, yy = np.meshgrid(X, Y); T = {}
for name, (k, r, f, long, top, yaw) in zip(("big", "small"), WP.NEW):
    x, y = WP.spot(r, f); near = np.bincount(lab[np.hypot(xx - x, yy - y) < long / 2], minlength=n + 1); near[0] = 0; T[name] = (lab > 0) & np.isin(lab, np.nonzero(near > 30)[0]) & (np.hypot(xx - x, yy - y) < .7 * long)
    print("%s stone at x %.2f y %.2f, dry in ours %.0f cm2" % (name, x, y, 1e4 * d * d * T[name].sum()))
t = np.ix_((Y > 8.7) & (Y < 12), (X > 10.4) & (X < 12.9)); wet = (E > g + .01) & (ho > .01)
slope = lambda A: float(np.sqrt(np.mean([(k[t][wet[t]] ** 2).mean() for k in np.gradient(A, d)]) * 2))
say = lambda name, A: print("%-22s dry: big %4.0f, small %4.0f cm2; fallen dry outside %4.0f cm2; level %+.1f cm; steepness %.3f" % (name, *(1e4 * d * d * ((A < g) & T[k]).sum() for k in ("big", "small")), 1e4 * d * d * ((A < g) & (ho > .01) & (E > g))[t].sum(), 100 * np.median((A - o)[t][wet[t]]), slope(A)))
say("as it is", E)
if O.get("only") == "look":
    for c in (.5, 1, 1.5): say("whole sheet -%.1f cm" % c, E - c / 100)
    sys.exit()
out, w = float(O.get("out", .35)), float(O.get("width", .3)); s = w / d / 4; W = wet.astype(float)
import math
eye = np.array((13.78, 10.33, WP.LEVEL_AT(13.78) + 1.60)); a_ = math.radians(38); Fw, Rt, Up = np.array((-math.cos(a_), 0, -math.sin(a_))), np.array((0, 1., 0)), np.array((-math.sin(a_), 0, math.cos(a_)))
v = np.stack([xx, yy, np.maximum(E, g)], -1) - eye; dep = v @ Fw; px, py = 640 + (v @ Rt) / dep / .9 * 1280, 360 - (v @ Up) / dep / .9 * 1280      # place of every square in the picture of 1280 x 720
line = [(500, 395), (590, 470), (625, 560), (660, 628), (740, 719)]; dl = np.full(px.shape, 1e9)                                              # the chute, from the lip down to the lower rim
for (ax, ay), (bx, by) in zip(line, line[1:]):
    k = np.clip(((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); dl = np.minimum(dl, np.hypot(px - ax - k * (bx - ax), py - ay - k * (by - ay)))
safe = (dl < 95) & (dep > .3); free = RP.sst(0, .18, nd.distance_transform_edt(~safe) * d)
T["big"] &= (py < 430) & (px < 980)
L = nd.gaussian_filter((E - o) * W, s) / np.maximum(nd.gaussian_filter(W, s), .02); far = nd.distance_transform_edt(~(T["big"] | T["small"])) * d
m = (1 - RP.sst(.08, .08 + out, far)) * free; N = E - m * np.maximum(L, 0); say("round the stones", N)
c_ = np.unravel_index(np.argmin(np.hypot(px - 660, py - 628)), px.shape); print("chute: %d squares kept, largest change %.3f cm; at x %.2f y %.2f change %.3f cm" % (safe.sum(), 100 * np.abs(N - E)[safe].max(), X[c_[1]], Y[c_[0]], 100 * (N - E)[c_]))
s_ = near_ = (m > 0) & (N > g + .01); S = lambda A: np.hypot(*np.gradient(A, d)); print("slope in the changed places, middle/95/99 %%: before %s, after %s, ours %s" % tuple(np.percentile(S(A)[near_], (50, 95, 99)).round(2).tolist() for A in (E, N, o)))
dL = np.hypot(*np.gradient(m * np.maximum(L, 0), d)); print("the blend itself: lowered by up to %.1f cm, its slope 99 %% below %.3f, largest %.3f" % (100 * (m * np.maximum(L, 0))[t].max(), np.percentile(dL[t][dL[t] > 1e-4], 99), dL[t].max()))
q["E"] = N.astype(q["E"].dtype); np.savez(sys.argv[2], **q)