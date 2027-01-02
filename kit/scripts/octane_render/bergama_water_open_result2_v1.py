# -*- coding: utf-8 -*-
"""second way, own file: a single good moment is enough, the height goes down until the laid water fits; every other check is the one of water_open_result.py.  last words: way=<text for the json> dry=<metres kept clear of dry places>
open river water for all views: long shapes stay, only the slope of the river and waves over about 3 m go out; ripples under 15 cm softened to a fifth.
python water_open_result.py <tag> <cell> <x0,x1,y0,y1> <out folder> [seconds of card time]   -> pro_water.npz + json; the heights themselves stay as calculated, the factor "height" stands in the json"""
import glob, json, math, os, re, subprocess, sys
import numpy as np
from scipy import ndimage as nd
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, S); os.environ["BGA_PRO_WATER"] = "0"
WAY = next((q[4:] for q in sys.argv if q.startswith('way=')), ''); DRY = float(next((q[4:] for q in sys.argv if q.startswith('dry=')), .15)); A_ = [q for q in sys.argv if not q.startswith(('way=', 'dry='))]; sys.argv = A_[:1]; import bergama_pro_water_v1 as P, bergama_pro_skin_v1 as K; RP = P.RP; RP.deep_line(True)
tag, cell, box, R = A_[1], float(A_[2]), [float(q) for q in A_[3].split(",")], A_[4]; os.makedirs(R, exist_ok=True); D = "D:/Bergama/cached/water_pair/"; d = .02
SPAN, STEEP, REPEAT = .058, .070, .30      # metres on the water as laid; middle steepness of the calm water that was accepted; limit for repetition: our own water 0.09, the same piece laid like tiles 0.84 (measured 2 Jan)


def rectangle(ok):
    best = (0, 0, 0); H = np.zeros(ok.shape[1], int)
    for r in ok:
        H = np.where(r, H + 1, 0); st = []
        for i, q in enumerate(list(H) + [0]):
            s = i
            while st and st[-1][1] >= q:
                s, a = st.pop(); best = max(best, (min(a, i - s), a, i - s))
            st.append((s, q))
    return best[1] * d, best[2] * d


Z = np.load(D + "ground.npz")["Z"]; q = np.load(D + "flow.npz"); h0 = q["h"]; files = sorted(glob.glob("D:/Bergama/cached/pro_tiles/%s_p[0-9][0-9][0-9].npy" % tag))[-8:]
T, N, W = [], [], None
for f in files:
    X, Y, H = K.sheet(np.load(f), cell, box, d=d); i, j = (Y > box[2] + .1) & (Y < box[3] - .1), (X > box[0] + .7) & (X < box[1] - 1.0); X, Y, H = X[j], Y[i], H[np.ix_(i, j)]
    g, o, ho = (P.ground_fine(t, X, Y) for t in (Z, RP.surface(h0, Z), h0)); base = np.broadcast_to(np.interp(X, RP.gx, RP.still(RP.gx))[None], g.shape)
    w = ~np.isnan(H) & (np.nan_to_num(H, nan=-9) > g + .012); w = nd.binary_closing(nd.binary_opening(w, iterations=1), iterations=1) & ~np.isnan(H)
    E = P.carry(np.nan_to_num(H), w, base); jump = E - nd.median_filter(E, 5); E = np.where(np.abs(jump) > .02, E - jump, E); W = w if W is None else W & w; T.append(E); N.append(os.path.basename(f))
ok = nd.distance_transform_edt(np.pad(W & (ho > .04), 1))[1:-1, 1:-1] * d >= DRY
ok[:, X < box[0] + 1.52] = False                            # straight ripples behind the artificial inlet: laid side by side they drew lines over the river (2 Jan 2027)
slope = lambda e: np.hypot(*np.gradient(e, d))[ok]; good, line = [], []
for n, E in zip(N, T):
    b = P.lowpass(E - base, d, .04, .07); h = b - P.lowpass(b, d, 2.4, 3.6); h = h - .8 * (h - P.lowpass(h, d, .12, .18)); lev = 100 * float(np.median((E - o)[ok]))
    step = 100 * max(float(np.abs(np.diff(h, axis=0))[ok[1:] & ok[:-1]].max()), float(np.abs(np.diff(h, axis=1))[ok[:, 1:] & ok[:, :-1]].max())); s = float(np.median(slope(h))); span = 100 * float(np.ptp(h[ok])); span9 = 100 * float(np.ptp(np.percentile(h[ok], (.5, 99.5))))
    bad = [t for t, c in (("not a number", not np.isfinite(h).all()), ("level %+.1f cm" % lev, abs(lev) > 1.5), ("step %.1f cm" % step, step > 4)) if c]; print("%s: level %+.2f cm, middle steepness %.3f, span %.1f cm, 99 %% within %.1f cm, step %.1f cm %s" % (n, lev, s, span, span9, step, "FLAG " + ", ".join(bad) if bad else "good")); good.append((h, s, span, bad))
keep = [q for q in good if not q[3]]; use = keep or good; hh = np.stack([q[0] for q in use]).astype(np.float32); a, b = rectangle(ok); piece = min(3.0, .95 * min(a, b))
height = min(1.0, STEEP / float(np.mean([q[1] for q in use]))); J = os.path.join(R, "pro_water.json"); F = os.path.join(R, "pro_water.npz"); np.savez_compressed(F, h=hh, ok=ok, d=np.float32(d))
B = ((.0, .10), (.10, .15), (.15, .40), (.40, 1.2), (1.2, 3.0)); m0 = use[len(use) // 2][0]
bands = {"%g-%g cm" % (100 * lo, 100 * hi): round(float(np.sqrt(sum((t[ok] ** 2).mean() for t in np.gradient((P.lowpass(m0, d, lo * .8, lo * 1.2) if lo else m0) - P.lowpass(m0, d, hi * .8, hi * 1.2), d)))), 4) for lo, hi in B}
why = [] if len(keep) >= 1 else ["only %d of %d moments pass" % (len(keep), len(good))]
if min(a, b) < 1.5: why.append("clear rectangle only %.1f x %.1f m" % (b, a))
info = dict(use=not why, why="; ".join(why) or WAY + "; checks passed on %d of %d moments" % (len(keep), len(good)), file=F, d=d, rows=ok.shape[0], cols=ok.shape[1], frames=len(use), piece=round(piece, 2), fill=.3, long=.5, height=round(height, 3), height_note="factor chosen for calm water, not a calculated flow", steepness_middle_as_calculated=round(float(np.mean([q[1] for q in use])), 4), steepness_by_length_as_calculated=bands, span_cm_as_calculated=round(max(q[2] for q in use), 1), clear_rectangle_m=[round(b, 2), round(a, 2)], origin_m=[round(float(X[0]), 3), round(float(Y[0]), 3)], axes="columns = x = flow, rows = y", box=box, cell=cell, seconds=float(A_[5]) if len(A_) > 5 else 0)
save = lambda: open(J, "w", encoding="utf-8").write(json.dumps(info, indent=1)); save()
code = """import sys, numpy as np
sys.path.insert(0, r'%s'); import bergama_river_piece_v1 as RP
big, bad = 0, []
for a in (((1000, 1000), .025), ((800, 800), .02), ((800, 800), .035, (.6, .8)), ((700, 700), .05, (.95, -.31)), ((900, 900), .025, (.98, -.21)), ((1200, 1200), .02, (1.0, -.08))):
    h = np.asarray(RP.open_water(*a), float); s = RP.straight_lines(h, a[1]); big = max(big, float(np.ptp(h))) if np.isfinite(h).all() else 9
    if s[0] > .32 or s[1] > 1.6: bad.append('%%.2f / %%.2f at %%s' %% (*s, a[1]))
    if len(a) == 2 and a[1] == .025: np.save(r'%s', h.astype(np.float32))
print('RANGE', big, RP.PRO); print('LINES', '; '.join(bad) or 'none')""" % (S, os.path.join(R, "laid_25m.npy"))
for go in range(8):                                          # laid over 25 x 25 m by the shared file, as in the renders
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=dict(os.environ, BGA_PRO_WATER=J)); m = re.search(r"RANGE ([\d.]+) (\w+)", r.stdout)
    if not m: info.update(use=False, why="shared file: " + r.stderr[-200:]); save(); print(r.stdout, r.stderr[-900:]); break
    span = float(m[1]); print("laid over 25 m with height %.3f: span %.1f cm, calculated water in use %s" % (info["height"], 100 * span, m[2])); info["span_cm_laid_25m"] = round(100 * span, 1); save()
    if span <= .06: break
    info["height"] = round(info["height"] * .058 / span, 3); save()
else:
    info.update(use=False, why="span over 6 cm"); save()
if info["use"] and m and m[2] != "True":
    info.update(use=False, why="shared file does not take the result"); save()
li = re.search(r"LINES (.+)", r.stdout); info["straight_lines"] = li[1].strip() if li else "not checked"
if info["straight_lines"] != "none": info.update(use=False, why="straight lines: " + info["straight_lines"])
save()
if os.path.isfile(os.path.join(R, "laid_25m.npy")):
    L = np.load(os.path.join(R, "laid_25m.npy")).astype(float); gy, gx = np.gradient(L, .025); from PIL import Image
    Image.fromarray(np.clip(128 + 900 * (.7 * gx + .7 * gy), 0, 255).astype(np.uint8)).save(os.path.join(R, "laid_25m_from_above.png"))
    w = L - nd.gaussian_filter(L, 40); ac = np.fft.fftshift(np.fft.irfft2(np.abs(np.fft.rfft2(w * np.outer(np.hanning(1000), np.hanning(1000)))) ** 2, L.shape)); ac /= ac.max(); yy, xx = np.mgrid[-500:500, -500:500] * .025; k = (np.hypot(xx, yy) > 1.5) & (np.hypot(xx, yy) < 11); p = np.argmax(np.where(k, ac, -1)); rep = float(ac.flat[p]); info.update(use=info["use"] and rep < REPEAT, why=info["why"] if rep < REPEAT else "repeats over 25 m: %.2f" % rep); info["repetition"] = dict(strongest=round(float(ac.flat[p]), 3), at_m=[round(float(xx.flat[p]), 2), round(float(yy.flat[p]), 2)]); save()
print(json.dumps(info))
