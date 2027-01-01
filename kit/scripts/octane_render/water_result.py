# -*- coding: utf-8 -*-
"""waves of the Pro Particles calculation for all river pictures.  python water_result.py <seconds of calculation> <x0,x1,y0,y1 of the box> <mesh.npz> [<mesh.npz> ...]   (in order of time, frame number in the name)
-> result/pro_water.npz (h, ok, d) and, last, result/pro_water.json with use = true only if every check passes.  out=<folder> as first word: other folder, for a test"""
import json, os, re, sys, traceback
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r"C:\Users\Administrator\Downloads\Bergama\Blender_Octane\blender\scripts")
A = sys.argv[1:]; R = r"D:\Bergama\cached\water_pair\result"
if A[0].startswith("out="): R = A.pop(0)[4:]
os.makedirs(R, exist_ok=True)
J = dict(use=False, why="", file=os.path.join(R, "pro_water.npz"), d=0, rows=0, cols=0, rms_slope=0, seconds=float(A[0]))


def rectangle(ok, d):
    """biggest true rectangle, first by its shorter side: height, width in metres"""
    best = (0, 0, 0); H = np.zeros(ok.shape[1], int)
    for r in ok:
        H = np.where(r, H + 1, 0); st = []
        for i, q in enumerate(list(H) + [0]):
            s = i
            while st and st[-1][1] >= q:
                s, a = st.pop(); best = max(best, (min(a, i - s), a, i - s))
            st.append((s, q))
    return best[1] * d, best[2] * d


def main():
    import bergama_pro_water_v1 as P
    RP = P.RP; RP.deep_line(True); D = r"D:\Bergama\cached\water_pair" + "\\"
    Z = np.load(D + "ground.npz")["Z"]; q = np.load(D + "flow.npz"); hh, u, v = q["h"], q["u"], q["v"]
    x0, x1, y0, y1 = (float(a) for a in A[1].split(",")); d = .02
    X, Y = np.arange(x0 + .7, x1 - 1.0, d), np.arange(y0 + .02, y1 - .02, d)      # without the inflow and the sill
    g = P.ground_fine(Z, X, Y); base = np.broadcast_to(np.interp(X, RP.gx, RP.still(RP.gx))[None], g.shape)
    ours = P.ground_fine(RP.surface(hh, Z), X, Y); live = P.ground_fine(RP.surface(hh, Z) + RP.ripples(hh, u, v, stir=.6), X, Y)
    high = lambda E: (E - base) - P.lowpass(E - base, d, .8, 1.2)
    files = [f for f in A[2:] if int(re.findall(r"_(\d+)\.npz$", f)[0]) >= 60] or A[2:]
    S, W, N = [], np.ones(g.shape, bool), []
    for f in files[-10:]:
        m = np.load(f); t, drops = P.body(m["v"].astype(float), m["f"]); T = P.skin(m["v"].astype(float), t, X, Y, d)
        w = ~np.isnan(T) & (np.nan_to_num(T, nan=-9) > g + .012); w = nd.binary_closing(nd.binary_opening(w, iterations=1), iterations=1) | w
        E = P.carry(np.nan_to_num(T), w & ~np.isnan(T), base); jump = E - nd.median_filter(E, 5); E = np.where(np.abs(jump) > .02, E - jump, E)
        S.append(P.lowpass(E - base, d, .04, .07) + base); W &= w; N.append((os.path.basename(f), drops))
    a = np.pad(W & (ours - g > .04), 1)                      # the box edge counts as an edge
    ok = nd.distance_transform_edt(a)[1:-1, 1:-1] * d >= .15
    if not ok.any(): raise RuntimeError("no open water 15 cm away from every edge")
    slope = lambda E: float(np.sqrt(np.mean([(k ** 2)[ok].mean() for k in np.gradient(E, d)]) * 2)); mine = slope(high(live))
    good = []
    for (n, drops), E in zip(N, S):
        h = high(E); lev = 100 * float(np.median((E - ours)[ok])); s = slope(h)
        step = 100 * max(float(np.abs(np.diff(h, axis=0))[ok[1:] & ok[:-1]].max()), float(np.abs(np.diff(h, axis=1))[ok[:, 1:] & ok[:, :-1]].max()))
        bad = [w for w, c in (("not a number", not np.isfinite(h).all()), ("level %+.1f cm" % lev, abs(lev) > 1.5), ("slope %.3f, ours %.3f" % (s, mine), not .25 * mine <= s <= 1.5 * mine), ("step %.1f cm" % step, step > 4)) if c]
        print("%s: level %+.2f cm, slope %.3f, ours %.3f, biggest step %.1f cm, %d bubbles and drops left out %s" % (n, lev, s, mine, step, drops, "FLAG " + ", ".join(bad) if bad else "good"))
        good.append((h, s, bad))
    keep = [q for q in good if not q[2]]; use = keep or good
    h = np.stack([q[0] for q in use]).astype(np.float32); a, b = rectangle(ok, d)
    J.update(d=d, rows=ok.shape[0], cols=ok.shape[1], rms_slope=round(float(np.mean([q[1] for q in use])), 4), rms_slope_ours=round(mine, 4), slope_share_of_ours=round(float(np.mean([q[1] for q in use])) / mine, 3), frames=len(use), clear_rectangle_m=[round(b, 2), round(a, 2)], origin_m=[round(float(X[0]), 3), round(float(Y[0]), 3)], axes="columns = x = flow, rows = y")
    np.savez_compressed(J["file"][:-4] + "_new.npz", h=h, ok=ok, d=np.float32(d)); os.replace(J["file"][:-4] + "_new.npz", J["file"])
    if not keep: J["why"] = "own water: no saved step passes: " + "; ".join(good[-1][2])
    elif min(a, b) < 1.0: J["why"] = "own water: clear rectangle only %.2f x %.2f m" % (b, a)
    else: J.update(use=True, why="all checks passed on %d of %d saved steps; only the top skin seen from above is used, so no inner skins" % (len(keep), len(good)))


try:
    if len(A) < 3: raise RuntimeError("no saved step of the calculation")
    main()
except Exception as e:
    traceback.print_exc(); J["why"] = "own water: " + str(e)[:200]
t = os.path.join(R, "pro_water.json"); open(t + ".new", "w", encoding="utf-8").write(json.dumps(J, indent=1)); os.replace(t + ".new", t); print(json.dumps(J))
