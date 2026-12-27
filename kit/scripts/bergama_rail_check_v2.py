# -*- coding: utf-8 -*-
"""Bergama: lists walkable edges with a drop and no barrier, in a building model and the site round it.  v2, 24 Dec 2026   (reads only, no Unreal, no Archicad)

python bergama_rail_check_v2.py hub begum_paved
reads <key>.glb, <key>_site_clean.glb, <key>.rooms.json; writes output/bergama_ue5/rail_check_<key>.csv
Method: 0.2 m grid. Walkable = floors, stairs, ramps, terraces, decks, paths, paving and mown lawn that can be reached on foot (steps up to 0.25 m) from the ground outside,
with 1.7 m of free height. Edge = 0.4 and 0.6 m further out nothing lies less than DROP under it. Barrier = anything between 0.45 and 1.0 m above the edge.
DROP 0.5 m is the working limit of this list, not a rule from a regulation. Lengths are measured on the grid, about +- 10 %. Slopes of brown grass and the river bank are not walkable here,
nor is the ground under a building floor. "beside the building" = the ground is missing between this edge and the building (open trench in the model).
v2: lengths corrected: v1 counted the row of cells behind the edge a second time, its lengths were up to three times too long."""
import csv, json, math, os, re, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bergama_ue5_people_v1 import tris, IFC

DROP, C, H, MARGIN, SHORT = 0.5, 0.2, 0.1, 45.0, 0.6
PLACE = {"hub": (29695.203, 32668.687, 81.915, 310.094), "begum_paved": (30523.937, 31516.079, 54.479, 321.588)}      # survey E, N, sea level, turn (render script)
NOFLOOR = re.compile(r"^(FURN|OBJECT|ROOF|CEILING|RAILING|DOOR|WINDOW|WALL|COLUMN|BEAM|SITE-(Canopy|Plinth|Street|envelope|Buildings|Riverwater|structure|4autumn))|water|stonework - 13|grass - brown|-(WALL|ROOF|BEAM)__", re.I)
OPEN = re.compile(r"^(FURN|OBJECT|DOOR|RAILING)|water", re.I)      # does not stop a person (doors) or is judged as barrier only
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(IFC))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(IFC))), "Assets", "output", "bergama_ue5")) else ()), "output", "bergama_ue5")


def sample(T, step):
    """points on the triangles, about step apart"""
    s = np.ceil(np.max(np.linalg.norm(T - T[:, [1, 2, 0]], axis=2), axis=1) / step).astype(int).clip(1, 600)
    for k in np.unique(s):
        u, v = np.meshgrid(np.arange(k + 1) / k, np.arange(k + 1) / k)
        i = u + v <= 1 + 1e-9
        w = np.c_[1 - u[i] - v[i], u[i], v[i]]
        Q = T[s == k]
        for part in np.array_split(Q, max(1, int(len(Q) * len(w) / 3e6))):
            yield np.einsum("wc,tcd->twd", w, part).reshape(-1, 3)


def check(key):
    B, S = tris(os.path.join(IFC, key + ".glb")), tris(os.path.join(IFC, key + "_site_clean.glb"))
    off = json.load(open(os.path.join(IFC, key + ".rooms.json"), encoding="utf-8"))["offset"]
    A = np.vstack([v.reshape(-1, 3) for n, v in B.items() if not n.startswith("SITE")])
    lo, hi = A.min(0) - MARGIN, A.max(0) + MARGIN
    nx, ny, z0 = int((hi[0] - lo[0]) / C) + 1, int((hi[1] - lo[1]) / C) + 1, float(lo[2] - 5)
    NZ = 2048
    allk, solid, walk, names, slab, bld = [], [], [], [], [], []
    for src, D in (("building file", B), ("site file", S)):
        for n, T in D.items():
            if src == "building file" and n.startswith("SITE"):
                continue                                     # the building file's own strip of paving is not used where the site is
            T = T[(T[..., 0].max(1) > lo[0]) & (T[..., 0].min(1) < hi[0]) & (T[..., 1].max(1) > lo[1]) & (T[..., 1].min(1) < hi[1])]
            if not len(T):
                continue
            nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            flat = np.abs(nn[:, 2]) > 0.85 * np.maximum(np.linalg.norm(nn, axis=1), 1e-12)
            floor = not NOFLOOR.search(n)
            if floor:
                names.append((src, n))
            for part, fl in ((T[flat], True), (T[~flat], False)):
                for P in sample(part, C * 0.7) if len(part) else ():
                    i, j, k = ((P[:, 0] - lo[0]) / C).astype(int), ((P[:, 1] - lo[1]) / C).astype(int), ((P[:, 2] - z0) / H).astype(int)
                    ok = (i > 3) & (i < nx - 4) & (j > 3) & (j < ny - 4) & (k > 0) & (k < NZ)
                    q = (i[ok].astype(np.int64) * ny + j[ok]) * NZ + k[ok]
                    if not re.search("water", n, re.I):
                        allk.append(np.unique(q))
                    if src == "building file":
                        bld.append(np.unique(q))
                        if fl and re.search("^(SLAB|CEILING)|Beton - 04", n):
                            slab.append(np.unique(q))
                    if not OPEN.search(n):
                        solid.append(np.unique(q))
                    if floor and fl:
                        u, f = np.unique(q, return_index=True)
                        walk.append(np.c_[u, np.round(P[ok][f, 2] * 1000).astype(np.int64), np.full(len(u), len(names) - 1)])
    allk, solid = np.unique(np.concatenate(allk)), np.unique(np.concatenate(solid))
    slab, bld = np.unique(np.concatenate(slab)), np.unique(np.concatenate(bld))
    W = np.vstack(walk)
    W = W[np.lexsort((-W[:, 1], W[:, 0] // NZ))]
    cell, z = W[:, 0] // NZ, W[:, 1] / 1000.0
    keep = np.r_[True, (cell[1:] != cell[:-1]) | (z[:-1] - z[1:] > 0.12)]      # one layer per floor: the highest of what lies together
    W, cell, z = W[keep], cell[keep], z[keep]
    has = lambda K, c, a, b: np.searchsorted(K, c * NZ + ((b - z0) / H).astype(int), "right") - np.searchsorted(K, c * NZ + ((a - z0) / H).astype(int), "left") > 0
    free = ~has(solid, cell, z + 0.45, z + 1.7)
    free &= ~(has(slab, cell, z + 0.7, z + 3.6) & np.array([q[0] == "site file" for q in names])[W[:, 2]])
    W, cell, z = W[free], cell[free], z[free]
    first, last = np.searchsorted(cell, np.arange(nx * ny)), np.searchsorted(cell, np.arange(nx * ny), "right")
    a, b = [], []
    for d in (1, ny, ny + 1, ny - 1):
        s, e = first[(cell + d).clip(0, nx * ny - 1)], last[(cell + d).clip(0, nx * ny - 1)]
        for m in range(int((e - s).max())):
            i = np.where(s + m < e)[0]
            i = i[np.abs(z[i] - z[s[i] + m]) <= 0.25]
            a.append(i)
            b.append(s[i] + m)
    a, b = np.concatenate(a), np.concatenate(b)
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(z), len(z))), directed=False)
    site = np.array([q[0] == "site file" for q in names])[W[:, 2]]
    main = np.bincount(lab[site]).argmax()
    on = lab == main
    print("%s: %d m2 can be reached on foot, %d m2 of floor-like surface cannot (roofs, closed parts)" % (key, on.sum() * C * C, (~on).sum() * C * C), flush=True)
    outer, edge, drop, gap = np.zeros(len(z), int), np.zeros(len(z), int), np.zeros(len(z)), np.zeros(len(z), bool)
    top = lambda c, h: np.searchsorted(allk, c * NZ + ((h + 0.3 - z0) / H).astype(int), "right") - 1
    for d in (1, -1, ny, -ny):
        low, bar = np.full(len(z), 99.0), np.zeros(len(z), bool)
        for m in (2, 3):
            c = cell + m * d
            i = top(c, z)
            g = np.where(allk[i.clip(0)] // NZ == c, z - (z0 + (allk[i.clip(0)] % NZ + 1) * H), 50.0)
            low = np.minimum(low, g)
        for m in range(-1, 4):
            bar |= has(allk, cell + m * d, z + 0.45, z + 1.0)
        i = on & (low >= DROP) & (low < 49) & ~bar
        edge += i
        nb = np.zeros(len(z), bool)                         # is there still floor of the same height one cell further out?
        s_, e_ = first[(cell + d).clip(0, nx * ny - 1)], last[(cell + d).clip(0, nx * ny - 1)]
        for m in range(int((e_ - s_).max())):
            q = np.where(s_ + m < e_)[0]
            nb[q[np.abs(z[q] - z[s_[q] + m]) <= 0.25]] = True
        outer += i & ~nb
        for m in range(4, 13):
            gap |= i & has(bld, cell + m * d, z - 2.0, z + 3.0)
        drop = np.where(i, np.maximum(drop, low), drop)
    I = np.where(edge > 0)[0]
    x, y = lo[0] + (cell[I] // ny + 0.5) * C, lo[1] + (cell[I] % ny + 0.5) * C
    P = np.c_[x, y, z[I] * 0.5]
    from scipy.spatial import cKDTree
    pr = cKDTree(P).query_pairs(0.45, output_type="ndarray") if len(P) else np.zeros((0, 2), int)
    _, g = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(P), len(P))), directed=False)
    E0, N0, Z0, turn = PLACE[key]
    cs, sn = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    sv = lambda p: (E0 + cs * (p[0] + off[0]) - sn * (p[1] + off[1]), N0 + sn * (p[0] + off[0]) + cs * (p[1] + off[1]))
    rows = []
    for q in range(g.max() + 1 if len(g) else 0):
        i = np.where(g == q)[0]
        p = np.c_[x[i], y[i]]
        far = p[np.argmax(np.linalg.norm(p - p[0], axis=1))]
        oth = p[np.argmax(np.linalg.norm(p - far, axis=1))]
        L = float(np.sqrt(outer[I[i]]).sum() * C)
        if L < SHORT:
            continue
        who = names[np.bincount(W[I[i], 2]).argmax()]
        dr = drop[I[i]]
        mid = p[np.argmin(np.linalg.norm(p - p.mean(0), axis=1))]
        rows.append([who[0], who[1] + ("  (beside the building)" if who[0] == "site file" and gap[I[i]].mean() > 0.5 else ""), round(L, 1), round(float(np.median(dr)), 2), round(float(dr.max()), 2), round(float(Z0 + z[I[i]].min()), 2), round(float(Z0 + z[I[i]].max()), 2)] + ["%.1f" % v for v in sv(oth) + sv(far)] + ["%.2f" % v for v in (*oth, *far, *mid)] + ["%.2f" % z[I[i[np.argmin(np.linalg.norm(p - mid, axis=1))]]]])
    rows.sort(key=lambda r: (r[0], -r[2] * r[4]))
    p = os.path.join(OUT, "rail_check_%s.csv" % key)
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["file", "surface in the model", "length m", "drop m, middle value", "drop m, largest", "edge height from, m sea level", "to", "start E", "start N", "end E", "end N", "start x in the building frame", "start y", "end x", "end y", "point on the edge x", "y", "height over the floor"])
        w.writerows(rows)
    print("%s: %d open edges of %.1f m or more, %.0f m together -> %s" % (key, len(rows), SHORT, sum(r[2] for r in rows), p))
    for r in rows[:40]:
        print("  ", " | ".join(str(v) for v in r))


if __name__ == "__main__":
    for k in sys.argv[1:]:
        check(k)
