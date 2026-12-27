# -*- coding: utf-8 -*-
"""Bergama: how much of a building a camera sees past ground and tree crowns, and a search for better cameras.  v1, 25 Dec 2026.  python -P -X utf8 camera_free_v1.py now | search <hub|begum> [x0 x1 y0 y1 step]
Building <key>.glb, ground <site>_ground.json (0.5 m), trees <site>_site.json with species.  Crown = ellipsoid as wide as the tree model is drawn (real_trees_in_views_v2).  Two figures: "60" = each crown lets 40 % through, "full" = crowns closed.
Trunks count in the search as closed posts (as thick as drawn: 6 - 7 % of the height, willow and olive 9 %); no trunk nearer than 9 m in the picture.  Not counted: bushes, trees added by the render script."""
import json, math, os, struct, sys
import numpy as np
I = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc") + os.sep
B = {"hub": ("hub.glb", "hub_river7"), "begum": ("begum_paved.glb", "begum_river7")}
BASE = {"pine": .55, "ash": .25, "olive": .28, "plane": .25, "willow": .2, "tamarisk": .1}
WIDE = {"pine": 1.08, "ash": .84, "olive": 1.2, "plane": .89, "willow": 1.01, "tamarisk": 1.14}      # width / height of the models
NOW = {"h1": ("hub", (102.0, -88.0, -9.91), (50, 0), 27, .15, 4095 / 1969), "h2": ("hub", (-3.4, -1.4, -3.25), (30.6, 7.6), 22, .14, 2277 / 1205), "h3": ("hub", (34, 3.8, 1.6), (60, -.6), 22, .12, 2277 / 1205),
       "n5": ("begum", (52.0, -69.0, .97), (43, -4), 26, 0.0, 4095 / 1969)}


class Place:
    def __init__(s, key):
        g, site = B[key]
        d = open(I + g, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; G = json.loads(d[20:20 + n]); st = 28 + n
        def acc(i):
            a = G["accessors"][i]; v = G["bufferViews"][a["bufferView"]]; k = {"VEC3": 3, "SCALAR": 1}[a["type"]]
            return np.frombuffer(d, {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]], a["count"] * k, st + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
        T = []
        for m in G["meshes"]:
            for q in m["primitives"]:
                p = acc(q["attributes"]["POSITION"]).astype(float); T.append(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)[acc(q["indices"]).reshape(-1, 3)])
        s.T = np.concatenate(T)
        g = json.load(open(I + site + "_ground.json")); s.x0, s.y0, s.c, s.n, s.names = g["x0"], g["y0"], g["cell"], g["n"], [q.lower() for q in g["names"]]
        s.Z, s.K = np.array(g["z"], float), np.array(g["k"])
        E = []
        for q in json.load(open(I + site + "_site.json", encoding="utf-8"))["plants"]:
            if "species" in q:
                h, sp = q["size"][2], q["species"]; w0 = WIDE[sp] * h; w = w0 * min(1.25, max(.85, max(q["size"][:2]) / w0)); b = BASE[sp]
                E.append((q["at"][0], q["at"][1], q["z"] + h * (1 + b) / 2, w / 2, h * (1 - b) / 2))
        s.E = np.array(E); s.R = np.array([[q["at"][0], q["at"][1], q["z"] + q["size"][2] * (BASE[q["species"]] + .15), q["size"][2] * {"willow": .045, "olive": .07}.get(q["species"], .032)] for q in json.load(open(I + site + "_site.json", encoding="utf-8"))["plants"] if "species" in q])
    def posts(s, o, P):
        """is a trunk between o and the points?"""
        o = np.asarray(o, float); d = P - o; dd = (d[:, :2] ** 2).sum(1); w = s.R[None, :, :2] - o[:2]; t = (w * d[:, None, :2]).sum(2) / dd[:, None]
        q = np.linalg.norm(w - t[..., None] * d[:, None, :2], axis=2); return ((t > 0) & (t < 1) & (q < s.R[:, 3]) & (o[2] + t * d[:, 2:3] < s.R[:, 2])).any(1)

    def ground(s, x, y):
        i, j = ((np.asarray(x) - s.x0) / s.c).astype(int), ((np.asarray(y) - s.y0) / s.c).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < s.n) & (j < s.n); i, j = np.clip(i, 0, s.n - 1), np.clip(j, 0, s.n - 1)
        return np.where(ok & (s.K[i, j] >= 0), s.Z[i, j], -999.0), np.where(ok, s.K[i, j], -1)

    def past(s, o, P):
        """-> (ground free, number of crowns between o and every point of P)"""
        o = np.asarray(o, float); t = np.linspace(.01, .985, 160)[:, None, None]; Q = o + (P - o) * t
        g = (s.ground(Q[..., 0], Q[..., 1])[0] < Q[..., 2] + .05).all(0)
        k = 1 / s.E[:, [3, 3, 4]]; a = (P - o)[:, None] * k; c = ((o - s.E[:, :3]) * k)[None]
        A, H, C = (a * a).sum(2), (a * c).sum(2), (c * c).sum(2) - 1; D = H * H - A * C; r = np.sqrt(np.maximum(D, 0))
        return g, ((D > 0) & ((-H + r) / A > 0) & ((-H - r) / A < 1)).sum(1), (D > 0) & ((-H + r) / A > 0) & ((-H - r) / A < 1)

    def first(s, o, d, near=None):
        T = s.T if near is None else s.T[near]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        h = np.cross(d, e2); a = (e1 * h).sum(1); f = np.where(abs(a) > 1e-12, 1 / np.where(a == 0, 1, a), 0); q0 = o - T[:, 0]; u = f * (q0 * h).sum(1); q = np.cross(q0, e1); v = f * (q @ d); t = f * (e2 * q).sum(1)
        k = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .05) & (a != 0)
        return t[k].min() if k.any() else None

    def facade(s):
        """points of the south and west facade (outermost surface seen from there) and of the roof edge; -> points, normals"""
        lo, hi = s.T.min((0, 1)), s.T.max((0, 1)); P, N = [], []
        for ax, n in ((0, (0, -1, 0)), (1, (-1, 0, 0))):
            for a in np.arange(lo[ax] + .7, hi[ax], 1.5):
                for z in np.arange(.4, hi[2] + .3, .8):
                    o = np.array([a, lo[1] - 5, z]) if ax == 0 else np.array([lo[0] - 5, a, z]); d = np.array(n, float) * -1
                    m = s.T[:, :, ax]; k = (m.min(1) <= a) & (m.max(1) >= a) & (s.T[:, :, 2].min(1) <= z) & (s.T[:, :, 2].max(1) >= z); t = s.first(o, d, k)
                    if t is not None and t < 25:
                        P.append(o + d * (t - .15)); N.append(n)
        return np.array(P), np.array(N, float)


def project(P, o, to, lens, shift, asp):
    d = np.array(to, float) - np.array(o[:2]); d /= np.linalg.norm(d); v = P - np.array(o); f = v[:, :2] @ d; r = v[:, :2] @ np.array([d[1], -d[0]]); F = lens / 36
    ok = f > .1; f = np.where(ok, f, 1); return np.where(ok, .5 + F * r / f, 9), np.where(ok, (.5 + shift) - F * asp * v[:, 2] / f, 9)


def picture(S, o, to, lens, shift, asp, nx=88):
    """share of the building in the picture that is free: one ray per cell; what the ground hides is not part of it"""
    ny = int(nx / asp); o = np.array(o, float); T = S.T.reshape(-1, 3); u, v = project(T, o, to, lens, shift, asp); u, v = u.reshape(-1, 3), v.reshape(-1, 3); near = (u == 9).any(1); allb = (u == 9).all(1)
    a0, a1, b0, b1 = (np.where(near, -99, u.min(1)), np.where(near, 99, u.max(1)), np.where(near, -99, v.min(1)), np.where(near, 99, v.max(1)))
    d = np.array(to, float) - o[:2]; d /= np.linalg.norm(d); r = np.array([d[1], -d[0]]); F = lens / 36; P = []
    for i in range(nx):
        c = ~allb & (a0 <= (i + .5) / nx) & (a1 >= (i + .5) / nx); c = np.nonzero(c)[0]
        for j in range(ny):
            w = np.array([*(d + r * ((i + .5) / nx - .5) / F), ((.5 + shift) - (j + .5) / ny) / F / asp]); k = c[(b0[c] <= (j + .5) / ny) & (b1[c] >= (j + .5) / ny)]; t = S.first(o, w, k) if len(k) else None
            if t is not None and t < 160:
                P.append(o + w * t)
    P = np.array(P); g, n, H = S.past(o, P); P, n, H = P[g], n[g], H[g]
    top = np.argsort(-H.sum(0))[:4]
    return len(P) / (nx * ny), .4 ** n, n == 0, [(S.E[i, :2].round(1).tolist(), "%.1f m wide" % (2 * S.E[i, 3]), "hides %.0f %%" % (100 * H[:, i].mean())) for i in top if H[:, i].any()]


if __name__ == "__main__":
    if sys.argv[1] == "now":
        S = {k: Place(k) for k in B}
        for k, (b, o, to, l, sh, asp) in NOW.items():
            a, p60, full, who = picture(S[b], o, to, l, sh, asp)
            print("%s: building fills %.0f %% of the picture; free %.0f %% (crowns 60 %%), %.0f %% (crowns closed); before it: %s" % (k, 100 * a, 100 * p60.mean(), 100 * full.mean(), who), flush=True)
        P, N = S["hub"].facade(); o = np.array(NOW["h1"][1]); f = ((P - o) * N).sum(1) < 0; g, n, _ = S["hub"].past(o, P[f])
        print("h1 facade points: %d of %d face the camera; free %.0f %% (60), %.0f %% (closed); hidden by ground %.0f %%" % (f.sum(), len(f), 100 * (g * .4 ** n).mean(), 100 * (g & (n == 0)).mean(), 100 * (~g).mean()))
        for k in S:
            print(k, "ground names", S[k].names, "trees", len(S[k].E))
        sys.exit()
    key = sys.argv[2]; X0, X1, Y0, Y1, ST = map(float, sys.argv[3:8]) if len(sys.argv) > 7 else (-100, 190, -130, 0, 3); S = Place(key); fc = I + "facade_%s.npz" % key; src = os.path.getmtime(I + B[key][0])
    if not os.path.isfile(fc) or os.path.getmtime(fc) < src:      # kept: the same for every search
        P, N = S.facade(); np.savez(fc, P=P, N=N)
    P, N = (np.load(fc)[q] for q in "PN"); asp = 4095 / 1969; mid = P.mean(0); R = []
    south = (N[:, 1] < 0)
    water = [i for i, q in enumerate(S.names) if "water" in q]; path = [i for i, q in enumerate(S.names) if any(w in q for w in ("path", "quay", "paving", "deck", "stepped"))]; bad = water + [i for i, q in enumerate(S.names) if "bed" in q]
    print("facade points", len(P), "south", int(south.sum()), "| water", [S.names[i] for i in water], "| paths", [S.names[i] for i in path], flush=True)
    for x in np.arange(X0, X1, ST):
        for y in np.arange(Y0, Y1, ST):
            z, k = S.ground(x, y); z, k = float(z), int(k)
            if k < 0 or k in bad or z < -900 or math.hypot(x - mid[0], y - mid[1]) < 25:
                continue
            for eye in (map(float, sys.argv[8].split(",")) if len(sys.argv) > 8 else (1.6, 3.0, 4.5, 6.0)):
                o = np.array([x, y, z + eye])
                if (((o - S.E[:, :3]) / (S.E[:, [3, 3, 4]] + .8)) ** 2).sum(1).min() < 1:
                    continue
                f = ((P - o) * N).sum(1) < 0
                if f.sum() < .5 * south.sum() or not (f & south).any():
                    continue
                Q = P[f]; a = np.unwrap(np.arctan2(Q[:, 1] - y, Q[:, 0] - x)); m = (a.min() + a.max()) / 2; half = (a.max() - a.min()) / 2
                if half > math.radians(35):
                    continue
                lens = min(40.0, 18 / math.tan(min(half * 1.12, 1.2)))
                if lens < 24:
                    continue
                to = (x + 50 * math.cos(m), y + 50 * math.sin(m)); d = np.array([math.cos(m), math.sin(m)]); roof = ((Q[:, 2] - o[2]) / ((Q[:, :2] - o[:2]) @ d)).max(); shift = lens / 36 * asp * roof - .5 + .27
                shift = min(.30, max(-.05, shift)); U, V = project(Q, o, to, lens, shift, asp); wide = U.max() - U.min()
                if wide < .5 or V.min() < .2:
                    continue
                L = np.array([[x + r * math.cos(m + q), y + r * math.sin(m + q)] for q in (-.25, 0, .25) for r in range(2, 45, 2)]); kk = S.ground(L[:, 0], L[:, 1])[1]; wa, pa = np.isin(kk, water).mean(), np.isin(kk, path).mean()
                if wa < .08 and pa < .08:
                    continue
                w = S.R[:, :2] - o[:2]; r = np.linalg.norm(w, axis=1); near = (r < 9) & (w @ d > r * math.cos(math.atan(18 / lens) + .08))
                if near.any():
                    continue
                g, n, _ = S.past(o, Q); g = g & ~S.posts(o, Q); R.append(((g & (n == 0)).mean(), (g * .4 ** n).mean(), x, y, eye, z, m, lens, shift, wide, wa, pa, S.names[k], to, (~g).mean()))
    print("cameras tried:", len(R)); json.dump([[float(q) if not isinstance(q, (str, tuple)) else q for q in r] for r in R], open(os.path.join(os.path.dirname(I[:-1]), "camera_free_%s_%d_%d.json" % (key, X0, Y0)), "w"))
    for nm, c in (("with water", lambda r: r[10] >= .15), ("path only", lambda r: r[10] < .15)):
        got = []
        for r in sorted(filter(c, R), key=lambda r: -(r[0] + r[1])):
            if all(math.hypot(r[2] - q[2], r[3] - q[3]) > (14 if ST > 2 else 6) for q in got):
                got.append(r)
            if len(got) == (9 if ST > 2 else 5):
                break
        print("---", nm)
        for r in got:
            print("free closed %.0f %%, 60: %.0f %% | at %.0f, %.0f eye %.1f (ground %.2f, %s) towards %.1f, %.1f lens %.0f shift %.2f | building %.0f %% of the width, water %.0f %% path %.0f %% of the foreground, ground hides %.0f %%" % (100 * r[0], 100 * r[1], r[2], r[3], r[4], r[5], r[12], *r[13], r[7], r[8], 100 * r[9], 100 * r[10], 100 * r[11], 100 * r[14]))