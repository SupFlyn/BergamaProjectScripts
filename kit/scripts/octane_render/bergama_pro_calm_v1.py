# -*- coding: utf-8 -*-
"""Bergama: calm upper half of the close-up: the calculated ripples shorter than about 15 cm are softened away from the stones, blended over 50 cm; prints the steepness by wave length against our water.  v1, 2 Jan 2027.  New file.
Why     review of 1 Jan 2027, 22:21 UTC: "this is too bubbly ... too much ripple in this one"
Run     python bergama_pro_calm_v1.py <skin.npz> <new skin.npz> [cut=.15] [left=0] [wind=0]      left = share of the short ripples kept;  wind = share of our added short waves kept up there (also read by the picture script)"""
import os, sys, math
os.environ["BGA_PRO_WATER"] = "0"; A_ = sys.argv[:]; sys.argv = A_[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
import bergama_pro_water_v1 as P, bergama_water_pair_v1 as WP
RP = P.RP; RP.deep_line(True); O = dict(a.split("=") for a in A_[3:]); cut, left, keepw, cur = float(O.get("cut", .15)), float(O.get("left", 0)), float(O.get("wind", 0)), float(O.get("current", 0))
UP0, UP1 = float(O.get("from", 11.25)), float(O.get("to", 11.75))      # metres along the stream: calm before the first, lively behind the second


def calm(x): return 1 - RP.sst(UP0, UP1, x)


D = r"D:\Bergama\cached\water_pair" + "\\"; Z = np.load(D + "ground.npz")["Z"]; F = np.load(D + "flow.npz"); h, u, v = F["h"], F["u"], F["v"]
q = dict(np.load(A_[1])); X, Y, E = q["X"], q["Y"], q["E"].astype(float); d = X[1] - X[0]; f = lambda A: P.ground_fine(A, X, Y)
g, o, ho = f(Z), f(RP.surface(h, Z)), f(h); xx, yy = np.meshgrid(X, Y); sp = RP.soft(np.hypot(u, v) * (h > .004), 2)
wind = RP.wind_relief(seed=20) * (1 - .8 * RP.sst(.35, .80, sp)); rip = RP.ripples(h, u, v)
dry = (Z > RP.surface(h, Z) - .03).astype(np.float32); far = 1 - RP.sst(.02, .30, RP.soft(dry, 3)); U = calm(xx)
short = E - P.lowpass(E, d, cut * .8, cut * 1.2); N = E - U * (1 - left) * short; mid = float(O.get("mid", 1)); wide = P.lowpass(N, d, .96, 1.44); N = N - U * (1 - mid) * (N - wide)      # mid = share of the calculated waves of 15 cm to 1.2 m kept in the calm half
add = lambda c: f(wind + c * far * (rip - wind)); new = N + add(cur) * (1 - U * (1 - keepw)); ours = o + f(rip)
eye = np.array((13.78, 10.33, WP.LEVEL_AT(13.78) + 1.6)); a = math.radians(38); V = np.stack([xx, yy, np.maximum(E, g)], -1) - eye; dep = V @ np.array((-math.cos(a), 0, -math.sin(a)))
px, py = 640 + V[..., 1] / dep / .9 * 1280, 360 - (V @ np.array((-math.sin(a), 0, math.cos(a)))) / dep / .9 * 1280
away = nd.distance_transform_edt((ho > .04) & (E > g + .03)) * d > .12; see = away & (px > 0) & (px < 1280) & (xx > X[0] + .4) & (yy > Y[0] + .1) & (yy < Y[-1] - .1)
for n, k in (("upper half", see & (py > 0) & (py < 230)), ("transition", see & (py >= 230) & (py < 330)), ("below", see & (py >= 330) & (py < 720))):
    print("%s, %.2f m2, 12 cm away from every stone" % (n, k.sum() * d * d))
    for nm, S in (("ours", ours), ("new as sent", E + add(.6)), ("new now", new)):
        r = []
        for lo, hi in ((0, .10), (.10, .15), (.15, .40), (.40, 1.2)):
            b = (P.lowpass(S, d, lo * .8, lo * 1.2) if lo else S) - P.lowpass(S, d, hi * .8, hi * 1.2); r.append(math.sqrt(sum((t[k] ** 2).mean() for t in np.gradient(b, d))))
        al = np.hypot(*np.gradient(S, d))[k]; print("  %-12s under 10 cm %.3f | 10-15 %.3f | 15-40 %.3f | 40-120 %.3f | together %.3f, middle %.3f" % (nm, *r, math.sqrt((al ** 2).mean()), np.median(al)))
print("largest change below the transition %.3f cm" % (100 * np.abs(N - E)[xx > UP1].max()))
q["E"] = N.astype(q["E"].dtype); q["calm"] = np.array((UP0, UP1, keepw)); np.savez(A_[2], **q)