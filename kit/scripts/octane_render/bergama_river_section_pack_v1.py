# -*- coding: utf-8 -*-
"""Bergama: the river cut lengthwise along the deep line, through one real stone ramp -> one small file for the render.  v1, 28 Dec 2026.  Plain Python with numpy, scipy and shapely, runs beside the project files.
Run     python bergama_river_section_pack_v1.py <out folder> [whole]        whole = no cut: the river with both banks and 90 m upstream, for pictures along the water -> outdoor_river_whole.npz + .json
Writes  <out>/outdoor_river_section.npz (per surface: v = corner points, t = triangles) and outdoor_river_section.json (figures, places of trees and plants, soil pockets on the ramp)
Works when it prints no FLAG line.
Place   RIVER-RAMP-308E311N-01 of site file 28c, below the seating steps of the left bank: 24 m, 0.59 m.  The levels are read from the file.
Unrolled  the deep line (4 m wide, 45 cm lower) and the low channel run slightly oblique in the bed.  The cut follows their middle and is drawn straight: only the flat river bed is shifted sideways for that, up to 2 m; steps and bank stand exactly.  Lengths downstream and all heights are the real ones.
Frame   metres; x = downstream, 0 = middle of the ramp; y = from the middle of the deep line (0 = the cut) to the left bank; z = 0 at the concrete of the lower level part beside the deep line.
Layers  stones 15 to 20 cm out of the concrete, concrete 25 cm, membrane 2 mm, gravel drain 15 cm (research water_1, Q6; README of river_ramps_v1).  The membrane is drawn 3 cm thick, or it could not be seen."""
import collections, json, lzma, math, os, pickle, re, sys
import numpy as np
import shapely
from shapely.geometry import Polygon
F = "/mnt/project-files/final_review_2026-12-23/master_fix/"
OUT, WHOLE = sys.argv[1], "whole" in sys.argv[2:]
RAMP, AT, TURN, CUT = "RIVER-RAMP-308E311N-01", (512.0, -645.0), -27.0, 9.0        # middle and flow direction measured on the ramp; the bank keeps its distance to a line 9 m from the middle
AXIS = [(-37.3, 8.03), (-11.0, 6.97), (-10.35, 7.15), (13.85, 11.07), (49.9, 11.85)]      # middle of the deep line and of the low channel, read from RIVER-DEEP-307E311N-03, RIVER-DEEP-308E311N-02, RIVER-RAMP-STONE-308E311N-01
HALF, DEEP, LOW = 26.0, 42.0, -2.2                          # metres shown each side of the middle, behind the cut, below the lower level part
LEFT, SIDE = (90.0, -40.0) if WHOLE else (HALF, 0.0)       # upstream end, and where the block begins across the river
CONCRETE, MEMBRANE, GRAVEL = .25, .03, .15
C, S = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))
ROLE = [("river bed", "riverbed"), ("timber deck", "timber"), ("rubble", None), ("cycle path", "cycle"), ("park green", "lawn"), ("kerb granite", "kerb"), ("concrete pavers", "pavers"), ("quay paving", "quay"), ("stepped terrace", "step"), ("ground", "ground"), ("retaining wall", "wall"), ("road surface", "asphalt")]
V, T, NV = collections.defaultdict(list), collections.defaultdict(list), collections.Counter()
Z0 = 0.0


def world(p):
    p = np.asarray(p, float)
    x, y = p[:, 0] - AT[0], p[:, 1] - AT[1]
    X_, Y_ = x * C + y * S, -x * S + y * C
    mid = np.interp(X_, *np.array(AXIS).T)
    k = np.where(Y_ > mid, np.clip((Y_ - mid - 3) / (21 - mid - 3), 0, 1), np.clip((mid - 3 - Y_) / (mid - 3 + 14), 0, 1))      # up to 3 m from the deep line all of the shift, none from the foot of the steps on
    return np.stack([X_, Y_ - mid * (1 - k) - CUT * k, p[:, 2] - Z0], 1)


def tri(v, ring, holes):
    """triangles of one polygon that keep its facing"""
    a = v[ring]
    n = np.cross(a - a[0], np.roll(a, -1, 0) - a[0]).sum(0)
    if len(ring) == 3 and not holes:
        return [a]
    k = [j for j in range(3) if j != int(np.abs(n).argmax())]
    at, out = {(round(v[j][k[0]], 6), round(v[j][k[1]], 6)): v[j] for j in [*ring, *(q for h in holes for q in h)]}, []
    try:
        for g in shapely.constrained_delaunay_triangles(Polygon(v[ring][:, k], [v[h][:, k] for h in holes])).geoms:
            t = np.array([at[(round(x, 6), round(y, 6))] for x, y in list(g.exterior.coords)[:3]])
            out.append(t if np.cross(t[1] - t[0], t[2] - t[0]) @ n > 0 else t[::-1])
    except Exception:
        BAD[0] += 1
    return out


BAD = [0]
BOX = [(0, 1, -LEFT), (0, -1, -HALF), (1, 1, SIDE), (1, -1, -DEEP), (2, 1, LOW)]      # axis, sign, limit: sign * coordinate >= limit


def clip(p):
    """a triangle cut at the sides of the picture's block -> triangles"""
    for ax, s, lim in BOX:
        d = s * p[:, ax] - lim
        if (d >= 0).all():
            continue
        if (d < 0).all():
            return []
        q = []
        for i in range(len(p)):
            j = (i + 1) % len(p)
            if d[i] >= 0:
                q.append(p[i])
            if (d[i] >= 0) != (d[j] >= 0):
                q.append(p[i] + (p[j] - p[i]) * d[i] / (d[i] - d[j]))
        p = np.array(q)
    return [p[[0, i, i + 1]] for i in range(1, len(p) - 1)]


def add(role, tris):
    if tris:
        v = np.concatenate(tris)
        V[role].append(v); T[role].append(np.arange(len(v)).reshape(-1, 3) + NV[role]); NV[role] += len(v)


def bodies(e):
    for b in e["bodies"]:
        if b["vertices"]:
            v = world([(q["x"], q["y"], q["z"]) for q in b["vertices"]])
            yield v, [(q["vertexIds"], [h.get("vertexIds") if isinstance(h, dict) else h for h in q.get("holes", [])]) for q in b["polygons"]]


G = pickle.load(lzma.open(F + "site_ground_up28c/geo_site_ground_up28c.pkl.xz"))["el"]
# 1 the figures of this ramp, read from its concrete along the cut
BED = [t for e in G if e["mat"] == "Bergama river bed concrete" for v, P in bodies(e) if np.abs(v[:, 0]).min() < HALF + 40 and np.abs(v[:, 1]).min() < 40 for p in P for t in tri(v, *p) if np.cross(t[1] - t[0], t[2] - t[0])[2] > 1e-6]


def bed(x, y=.01):
    z = []
    for t in BED:
        d = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
        a, b = ((t[1, 1] - t[2, 1]) * (x - t[2, 0]) + (t[2, 0] - t[1, 0]) * (y - t[2, 1])) / d, ((t[2, 1] - t[0, 1]) * (x - t[2, 0]) + (t[0, 0] - t[2, 0]) * (y - t[2, 1])) / d
        if min(a, b, 1 - a - b) > -1e-6:
            z.append(a * t[0, 2] + b * t[1, 2] + (1 - a - b) * t[2, 2])
    return max(z) if z else None


X = np.arange(-HALF, HALF + .01, .1)
Z = np.array([np.nan if (q := bed(x)) is None else q for x in X])
if np.isnan(Z).any():
    print("FLAG no bed at x", X[np.isnan(Z)][:9]); Z = np.interp(X, X[~np.isnan(Z)], Z[~np.isnan(Z)])
cutz = Z.copy()                                             # the concrete in the cut: with the deep line
Z = np.array([bed(x, 2.6) for x in X], float)               # and beside it, where the ramp has its plain figures
if np.isnan(Z).any():
    print("FLAG no bed beside the deep line")
up, dn = Z[0], Z[-1]
g = (up - dn) / 24                                          # the first and last centimetre of the slope are found by its steepness
a, b = X[np.argmax(Z < up - .012)] - .012 / g, X[len(Z) - 1 - np.argmax(Z[::-1] > dn + .012)] + .012 / g
Z0 = dn; Z -= dn; cutz -= dn; BED = [t - (0, 0, dn) for t in BED]
f = {"ramp": RAMP, "from": round(float(a), 1), "to": round(float(b), 1), "drop": round(float(up - dn), 2), "level": round(float(dn), 2), "water": .15, "cut": CUT, "at": AT, "turn": TURN, "half": HALF, "concrete": CONCRETE, "gravel": GRAVEL}
print("ramp from x %.1f to %.1f = %.1f m, drop %.2f m, 1:%.0f; level parts at %.2f and %.2f" % (a, b, b - a, up - dn, (b - a) / (up - dn), up, dn))
if abs(b - a - 24) > 1 or abs(up - dn - .59) > .03:
    print("FLAG not the standard ramp of the sheet (24 m, 0.59 m)")

# 2 the site behind the cut
for e in G:
    if re.search("Water|hidden|filled outside", e["layer"]) or e["type"] == "Railing" or not e["mat"]:
        continue
    for v, P in bodies(e):
        if v[:, 0].max() < -LEFT or v[:, 0].min() > HALF or v[:, 1].max() < SIDE or v[:, 1].min() > DEEP:
            continue
        r = next((q for p, q in ROLE if re.search(p, e["mat"], re.I)), "?")
        if r == "?":
            print("FLAG no surface for", e["mat"], e["id"])
        elif r:
            add(r, [c for p in P for t in tri(v, *p) for c in clip(t)])

# 2b every paver (30 x 15 cm) and every slab of the quay (100 x 50 cm) as its own block with a worn, slightly tilted top; the flat paving stays below as the joint
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
R, GAP, U = np.random.default_rng(7), .008, {}


def blocks(role, long, wide, deep, tile):
    Q0 = np.concatenate(V[role])[np.concatenate(T[role])]
    up_ = np.cross(Q0[:, 1] - Q0[:, 0], Q0[:, 2] - Q0[:, 0])[:, 2] > 1e-6
    q0 = Q0[up_]
    area = shapely.union_all([Polygon(t[:, :2]).buffer(1e-3) for t in q0]).buffer(-1e-3)
    P_, k_ = np.unique(q0.reshape(-1, 3).round(3), axis=0), 4
    high, near = LinearNDInterpolator(P_[:, :2], P_[:, 2]), NearestNDInterpolator(P_[:, :2], P_[:, 2])
    x0, y0, x1, y1 = area.bounds
    gx, gy = np.meshgrid(np.arange(math.floor(x0 / long) - 1, x1 / long + 1), np.arange(math.floor(y0 / wide), y1 / wide + 1))
    gx, gy = ((gx + .5 * (gy % 2)) * long).ravel(), (gy * wide).ravel()
    q = shapely.box(gx, gy, gx + long, gy + wide)
    shapely.prepare(area)
    q = q[shapely.intersects(area, q)]
    whole = shapely.contains(area, q)
    rings = [shapely.get_coordinates(w)[:4] for w in shapely.orient_polygons(q[whole])]
    for h in (h for w in shapely.intersection(q[~whole], area) for h in getattr(w, "geoms", [w]) if h.geom_type == "Polygon" and h.area > .0008):
        for w in ([h] if h.convex_hull.area < h.area * 1.02 else shapely.constrained_delaunay_triangles(h).geoms):
            rings.append(shapely.get_coordinates(shapely.orient_polygons(w.convex_hull.simplify(.002)))[:-1])
    n = 0
    for c in rings:
        k = len(c)
        if k < 3:
            continue
        m = c.mean(0)
        inn = (m - c) / np.maximum(np.linalg.norm(m - c, axis=1, keepdims=True), 1e-6)
        lo, top = c + inn * GAP * .7, c + inn * (GAP * .7 + .004 + .004 * R.random((k, 1)))
        z = high(c[:, 0], c[:, 1]); z = np.where(np.isnan(z), near(c[:, 0], c[:, 1]), z)
        tilt = ((c - m) * R.uniform(-.012, .012, 2) * (.3 / long)).sum(1) + R.uniform(-.0035, .0025)
        pts = np.concatenate([np.c_[lo, z - deep - .01], np.c_[lo, z + tilt - .004], np.c_[top, z + tilt]])
        i = np.arange(k); j = (i + 1) % k
        tr = np.concatenate([np.concatenate([np.stack([i + r * k, j + r * k, j + (r + 1) * k], 1), np.stack([i + r * k, j + (r + 1) * k, i + (r + 1) * k], 1)]) for r in (0, 1)] + [np.stack([np.full(k - 2, 2 * k), 2 * k + i[1:-1], 2 * k + i[2:]], 1)])
        r = "stones_" + role + ("", "", "_2", "_3")[R.integers(0, 4)]
        V[r].append(pts); T[r].append(tr + NV[r]); NV[r] += len(pts); U.setdefault(r, []).append((pts[:, :2] + R.random(2) * 9) / tile); n += 1
    for v in V[role]:
        v[:, 2] -= deep
    print("%s as blocks: %d, %.0f m2" % (role, n, area.area))


blocks("pavers", .30, .15, .03, 2.0); blocks("quay", 1.0, .5, .04, 3.0)


# 3 the cut face: bands that follow the bed, 1 cm before the pieces of the model
def band(role, top, low, y=-.01):
    q = []
    for i in range(len(X) - 1):
        a_, b_, c_, d_ = (X[i], y, low[i]), (X[i + 1], y, low[i + 1]), (X[i + 1], y, top[i + 1]), (X[i], y, top[i])
        q += [np.array([a_, b_, c_]), np.array([a_, c_, d_])]
    for i in range(len(X) - 1):                             # the 1 cm on top, so that no slit shows
        q += [np.array([(X[i], y, top[i]), (X[i + 1], y, top[i + 1]), (X[i + 1], .0, top[i + 1])]), np.array([(X[i], y, top[i]), (X[i + 1], .0, top[i + 1]), (X[i], .0, top[i])])]
    add(role, q)


z = cutz.copy()
if WHOLE:
    band = lambda *a: None
for role, d in (("cut_concrete", CONCRETE), ("cut_membrane", MEMBRANE), ("cut_gravel", GRAVEL)):
    band(role, z, z - d); z = z - d
band("cut_soil", z, np.full(len(X), LOW))

# 4 plants and trees of the site file, soil pockets between the stones (their places are our proposal)
import csv
from scipy.spatial import cKDTree
SP = [r for r in csv.DictReader(open("/mnt/project-files/ue5_renders_2026-12-24/TREES_BY_SPECIES_v38_survey.csv", encoding="utf-8-sig")) if r["species"] != "shrub"]
KD = cKDTree([[float(r["E"]) - 30300, float(r["N"]) - 31800] for r in SP])      # planned species, by place
L = []
for o in json.load(open(F + "rebuild_guide_2026-12-25/smooth24/SITE_objects24b.json"))["objects"]:
    p = world([(o["x"], o["y"], o["z"])])[0]
    if -LEFT + 1 < p[0] < HALF - 1 and SIDE < p[1] < DEEP - .5:
        d, j = KD.query((o["x"], o["y"]))
        L.append([o["part"] + ("|" + SP[j]["species"] if "Tree" in o["part"] and d < .6 else ""), *(round(float(q), 3) for q in p), *o["dim"]])
R, pockets = np.random.default_rng(5), []
while len(pockets) < 13:
    x, y, r = R.uniform(a + 1.6, b - 1.6), R.uniform(1.6, 11.5), R.uniform(.55, .95)
    if y - r > .75 and bed(x, y + r + .4) is not None and all(math.hypot(x - q[0], y - q[1]) > r + q[2] + 1.1 for q in pockets):      # the low channel at y 0 stays free
        pockets.append([round(x, 2), round(y, 2), round(r, 2)])
while WHOLE and len(pockets) < 27:                          # and on the other side of the low channel
    x, y, r = R.uniform(a + 1.6, b - 1.6), -R.uniform(1.6, 20), R.uniform(.55, .95)
    if y + r < -.75 and bed(x, y - r - .4) is not None and all(math.hypot(x - q[0], y - q[1]) > r + q[2] + 1.1 for q in pockets):
        pockets.append([round(x, 2), round(y, 2), round(r, 2)])
f["deep"] = [round(float((Z - cutz)[k].max()), 2) for k in (X < a, X > b)]
print("deep line in the cut: %.2f m lower above the ramp, %.2f m below it" % tuple(f["deep"]))
f["pockets"], f["objects"] = pockets, L
os.makedirs(OUT, exist_ok=True)
A = {}
for r in V:
    A[r + "__v"], A[r + "__t"] = np.concatenate(V[r]).astype(np.float32), np.concatenate(T[r]).astype(np.int32)
    print("%-14s %7d triangles, z %.2f to %.2f" % (r, len(A[r + "__t"]), A[r + "__v"][:, 2].min(), A[r + "__v"][:, 2].max()))
for r in U:
    A[r + "__u"] = np.concatenate(U[r]).astype(np.float32)
A["bed_x"], A["bed_z"], A["cut_z"] = X, Z, cutz            # concrete beside the deep line, and in the cut
np.savez_compressed(os.path.join(OUT, "outdoor_river_%s.npz" % ("whole" if WHOLE else "section")), **A)
json.dump(f, open(os.path.join(OUT, "outdoor_river_%s.json" % ("whole" if WHOLE else "section")), "w"), separators=(",", ":"))
print("%d pockets, %d plants and trees, %d polygons not cut into triangles" % (len(pockets), len(L), BAD[0]))
if BAD[0] > 20:
    print("FLAG many polygons without triangles")
