# -*- coding: utf-8 -*-
"""Bergama: places of door handles for the test pictures (the older building models have none).  v1, 26 Dec 2026
Aras 26 Dec: "Doors needs handles".  Hub and N6: doors from the DOOR shapes of the model; community building: from the door list read from its Archicad file.
Drawing choices: axis 1.05 m above the floor of the door; lever on solid leaves, upright pull bar on glass and folding leaves; the hinge side of a single leaf is not in the data, the handle sits at the end chosen here.
Writes cached/bergama_ue5/ifc/<model>_handles.json: x, y, z, direction of the leaf in degrees, kind, way of the lever along the leaf (+1 / -1)."""
import collections, json, math, os, struct
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
I = os.path.join(ROOT, "cached", "bergama_ue5", "ifc")
Z = 1.05


def arr(g, b, i):
    a = g["accessors"][i]
    v, t, k = g["bufferViews"][a["bufferView"]], {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]], {"SCALAR": 1, "VEC3": 3}[a["type"]]
    return np.frombuffer(b, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)


def comps(P, F):
    k = np.unique(P.round(3), axis=0, return_inverse=True)[1].ravel()
    E, n = k[F], k.max() + 1
    c = connected_components(coo_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 2]])), (n, n)), False)[1][k]
    o = np.argsort(c, kind="stable")
    return [P[q] for q in np.split(o, np.nonzero(np.diff(c[o]))[0] + 1)]


def leaves(ends, u0, u1, kind, single_end=1):
    """leaves [(a, b)] along the door -> handle places (u, way)"""
    n = len(ends)
    if n == 1:
        a, b = ends[0]
        return [((b - 0.065, -1) if single_end > 0 else (a + 0.065, 1))]
    out = []
    for i, (a, b) in enumerate(ends):                       # neighbours in pairs: handles at the stiles that meet
        out.append((b - 0.06, -1) if i % 2 == 0 and i + 1 < n else (a + 0.06, 1))
    return out


def from_shapes(m):
    raw = open(os.path.join(I, m + ".glb"), "rb").read()
    n = struct.unpack("<I", raw[12:16])[0]
    g, b, C = json.loads(raw[20:20 + n]), raw[28 + n:], []
    for q in g["meshes"]:
        if not q["name"].startswith(("DOOR", "GRAIN-DOOR")):
            continue
        for r in q["primitives"]:
            P = arr(g, b, r["attributes"]["POSITION"])[:, [0, 2, 1]].astype(float) * [1, -1, 1]
            C += [("Glass" in q["name"], c) for c in comps(P, arr(g, b, r["indices"]).reshape(-1, 3).astype(int))]
    lo, hi = np.array([c.min(0) for _, c in C]), np.array([c.max(0) for _, c in C])
    S = [(i, j) for i in range(len(C)) for j in np.nonzero((lo[i + 1:] <= hi[i] + 0.03).all(1) & (hi[i + 1:] >= lo[i] - 0.03).all(1))[0] + i + 1]
    S = np.array(S or [(0, 0)])
    k = connected_components(coo_matrix((np.ones(len(S)), (S[:, 0], S[:, 1])), (len(C), len(C))), False)[1]
    rows, odd = [], collections.Counter()
    for d in range(k.max() + 1):
        ix = np.nonzero(k == d)[0]
        P = np.concatenate([C[i][1] for i in ix])
        z0 = P[:, 2].min()
        if np.ptp(P[:, 2]) < 1.7:
            odd["lower than 1.7 m"] += 1
            continue
        q = P[:, :2] - P[:, :2].mean(0)
        u = np.linalg.svd(q, full_matrices=False)[2][0]
        v, o = np.array([-u[1], u[0]]), P[:, :2].mean(0)
        a = lambda c, w: (c[:, :2] - o) @ w
        at = [C[i] for i in ix if C[i][1][:, 2].min() < z0 + Z + 0.6 and C[i][1][:, 2].max() > z0 + Z - 0.4]
        gl = sorted((a(c, u).min(), a(c, u).max(), a(c, v).mean()) for s, c in at if s and np.ptp(a(c, v)) < 0.05)
        w0, w1 = a(P, u).min(), a(P, u).max()
        if w1 - w0 > 12 or w1 - w0 < 0.55:
            odd["width %.1f m" % (w1 - w0)] += 1
            continue
        ends = []
        for x0, x1, _ in gl:                                 # panes of one leaf stand under 0.07 m apart (bars), two leaves have two stiles between them
            if ends and x0 - ends[-1][1] < 0.07:
                ends[-1][1] = max(ends[-1][1], x1)
            else:
                ends.append([x0, x1])
        ends = [e for e in ends if e[1] - e[0] > 0.3]
        if ends:
            ends = [e for x0, x1 in ends for e in ([(x0, x1)] if x1 - x0 < 1.15 else [(x0, (x0 + x1) / 2 - 0.09), ((x0 + x1) / 2 + 0.09, x1)])]      # one pane over both leaves
            ends = [(x0 - 0.09, x1 + 0.09) for x0, x1 in ends]
            side = float(np.median([q[2] for q in gl]))
        else:
            nl = 2 if w1 - w0 > 1.35 else 1
            m_ = np.linspace(w0 + 0.05, w1 - 0.05, nl + 1)
            ends, side = list(zip(m_[:-1], m_[1:])), float(np.median(a(P, v)))
        for x, way in leaves(ends, w0, w1, "", 1 if d % 2 else -1):
            p = o + u * x + v * side
            rows.append([round(float(p[0]), 3), round(float(p[1]), 3), round(float(z0 + Z), 3), round(math.degrees(math.atan2(u[1], u[0])), 2), "pull" if gl else "lever", way])
    print(m, "doors", k.max() + 1, "handles", len(rows), dict(collections.Counter(r[4] for r in rows)), "not used", dict(odd))
    return rows


def community():
    D = json.load(open(os.path.join(os.path.dirname(ROOT), "Unreal", "Project Files", "output", "canopy_slim", "measure", "begum_doors.json"), encoding="utf-8"))
    lev, rows, odd = {s["index"]: s["level"] for s in D["stories"]["stories"]}, [], collections.Counter()
    for q in D["Door"]:
        e, x = q["d"]["details"], q["box"]
        nm, w = e["libPart"]["name"], e["width"]
        if "Pocket" in nm:
            odd["pocket door: flush, no handle"] += 1
            continue
        sx, sy = x["xMax"] - x["xMin"], x["yMax"] - x["yMin"]
        along = 0 if sx >= sy else 1
        if nm == "Door" and min(sx, sy) > 0.6 * w:           # leaf drawn open: the box does not tell the wall
            odd["leaf drawn open, not placed"] += 1
            continue
        c = np.array([(x["xMin"] + x["xMax"]) / 2 - 54, (x["yMin"] + x["yMax"]) / 2 + 77])
        nl = max(2, round(w / 1.0)) if "Folding" in nm else 2 if "Double" in nm else 1
        ww = 1.5 if "Sidelights" in nm else w - 0.1
        m = np.linspace(-ww / 2, ww / 2, nl + 1)
        for u, way in leaves(list(zip(m[:-1], m[1:])), 0, 0, "", 1 if e["reflected"] else -1):
            p = c + (np.array([1, 0]) if along == 0 else np.array([0, 1])) * u
            rows.append([round(float(p[0]), 3), round(float(p[1]), 3), round(lev[q["d"]["floorIndex"]] + Z, 3), 90.0 * along, "lever" if nm == "Door" else "pull", way])
    print("begum_glass doors", len(D["Door"]), "handles", len(rows), dict(collections.Counter(r[4] for r in rows)), "not used", dict(odd))
    return rows


for m in ("hub", "n6v122"):
    json.dump(from_shapes(m), open(os.path.join(I, m + "_handles.json"), "w"))
json.dump(community(), open(os.path.join(I, "begum_glass_handles.json"), "w"))
