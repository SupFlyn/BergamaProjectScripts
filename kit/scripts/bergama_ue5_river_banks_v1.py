# -*- coding: utf-8 -*-
"""Bergama: site model of a river view with the bank rule of 25 Dec 2026.  v1, 25 Dec 2026
python -X utf8 bergama_ue5_river_banks_v1.py begum_river4 siteair4 68 -52.5 170
arguments: key of the near model, key of the whole site, camera place x y in the building's own metres, radius kept round it (m)
Why: in the near export the existing ground is not cut by the river (it lies over the water); the whole-site export has it cut. All ground and water surfaces come from there.
Reads   <key>_site.glb's cleaned copy <key>_site_clean.glb, <key>.rooms.json, <site>_site_bed.glb
Writes  <key>_site_clean.glb, <key>_ground.json (0.5 m grid), the file before is kept as <key>_site_clean_before_banks.glb. Then run bergama_ue5_bed_split_v1.py <key>.
Bank rule (Aras: "from stone boulders orr make over here grass aswell"): inside BANK_M of the water a slope of 10 - 37 degrees becomes "Meadow bank" (closed grass, no bushes),
a steeper one up to 80 degrees "Stone bank", with boulders set on it side by side, big ones first (0.4 - 1.9 m; an addition in Unreal, not in Archicad). No vertex is moved.
Trees, shrubs and reeds: also from the whole-site export (<site>_site.json), because the reeds of the near export stand 0.9 m above the new water."""
import json, math, os, shutil, sys
import numpy as np
from scipy.ndimage import distance_transform_edt
import bergama_ue5_library_shelves_v1 as L

KEY, SITE, CX, CY, RAD = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
PLACE, ROT, ZERO = {"begum": (30523.937, 31516.079, 54.479)}, {"begum": 321.588}, (30300.0, 31800.0)      # as in bergama_ue5_render_v1_92.py
BANK_M, FLAT, STEEP, WALL = 25.0, 10.0, 37.0, 80.0
who = next(k for k in PLACE if KEY.startswith(k))
base = os.path.join(L.IFC, KEY)
J = json.load(open(base + ".rooms.json", encoding="utf-8"))
off, th = J["offset"], math.radians(ROT[who])


def soup(g, bb, m):
    """triangles (n, 3, 3) and normals of one mesh, x east, y north, z up"""
    T, N = [], []
    for q in m["primitives"]:
        F = L.arr(g, bb, q["indices"]).reshape(-1, 3)
        for k, o in (("POSITION", T), ("NORMAL", N)):
            o.append(L.arr(g, bb, q["attributes"][k])[F].astype(float)[:, :, [0, 2, 1]] * [1, -1, 1])
    return np.concatenate(T), np.concatenate(N)


def near(T):
    lo, hi = T[:, :, :2].min(1), T[:, :, :2].max(1)
    return np.hypot(np.maximum(np.maximum(lo[:, 0] - CX, CX - hi[:, 0]), 0), np.maximum(np.maximum(lo[:, 1] - CY, CY - hi[:, 1]), 0)) < RAD


OUT = {}
src = base + "_site_clean_before_banks.glb"
if not os.path.isfile(src):
    shutil.copy2(base + "_site_clean.glb", src)
g, bb = L.read(src)
for m in g["meshes"]:
    if "-Terrain-" not in m["name"]:
        T, N = soup(g, bb, m)
        OUT[m["name"]] = (T, N)
g, bb = L.read(os.path.join(L.IFC, SITE + "_site_bed.glb"))
c, s = math.cos(th), math.sin(th)
R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])               # site file -> the building's own axes
o = np.array([PLACE[who][0] - ZERO[0], PLACE[who][1] - ZERO[1], PLACE[who][2]])
for m in g["meshes"]:
    if "-Terrain" not in m["name"]:
        continue
    T, N = soup(g, bb, m)
    T = (T - o) @ R.T - np.array(off, float)
    k = near(T)
    if not k.any():
        continue
    n = m["name"].replace("TerrainContext", "Terrain").split("__")[1]
    n = "SITE-Terrain-SITE__" + ("Grass - Brown" if n.startswith("Existing ground") else n)
    a = OUT.get(n)
    T, N = T[k], N[k] @ R.T
    OUT[n] = (T, N) if a is None else (np.concatenate([a[0], T]), np.concatenate([a[1], N]))


def in_poly(P, r):
    r, hit = np.array(r, float), np.zeros(len(P), bool)
    for a, b in zip(r, np.roll(r, -1, 0)):
        q = (a[1] > P[:, 1]) != (b[1] > P[:, 1])
        with np.errstate(divide="ignore", invalid="ignore"):
            hit ^= q & (P[:, 0] < (b[0] - a[0]) * (P[:, 1] - a[1]) / (b[1] - a[1]) + a[0])
    return hit


cut = 0
for n in list(OUT):                                          # no ground above the floors inside the building
    if "-Terrain-" in n and "Water" not in n:
        T, N = OUT[n]
        q = T.mean(1)
        bad = np.zeros(len(T), bool)
        for r in J["rooms"]:
            bad |= in_poly(q, r["poly"]) & (q[:, 2] > r.get("z", 0.0) - 0.02) & (q[:, 2] < r.get("z", 0.0) + 2.0)
        cut += int(bad.sum())
        OUT[n] = (T[~bad], N[~bad])
print("ground faces inside rooms taken out: %d" % cut)


def grid(names, half=150.0, cell=0.5):
    x0, y0, n = 45.0 - half, 15.0 - half, int(2 * half / cell)
    Z, K = np.full((n, n), -999.0), np.full((n, n), -1, int)
    for i, nm in enumerate(names):
        T = OUT[nm][0] - [x0, y0, 0]
        d = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 1] - T[:, 0, 1])
        nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        up = np.abs(nn[:, 2]) >= 0.2 * np.maximum(np.linalg.norm(nn, axis=1), 1e-12)
        lo, hi = np.maximum(np.ceil(T[:, :, :2].min(1) / cell - 0.5), 0).astype(int), np.minimum(np.floor(T[:, :, :2].max(1) / cell - 0.5), n - 1).astype(int)
        for t in np.nonzero(up & (np.abs(d) > 1e-9) & (hi >= lo).all(1))[0]:
            (i0, j0), (i1, j1), q = lo[t], hi[t], T[t]
            X, Y = np.meshgrid((np.arange(i0, i1 + 1) + 0.5) * cell, (np.arange(j0, j1 + 1) + 0.5) * cell, indexing="ij")
            u = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y - q[0, 1])) / d[t]
            w = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d[t]
            z = q[0, 2] + u * (q[1, 2] - q[0, 2]) + w * (q[2, 2] - q[0, 2])
            zz, kk = Z[i0:i1 + 1, j0:j1 + 1], K[i0:i1 + 1, j0:j1 + 1]
            ok = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (z > zz)
            zz[ok], kk[ok] = z[ok], i
    return x0, y0, cell, n, Z, K


land = lambda: [n for n in sorted(OUT) if "-Terrain-" in n or "Proposal-SLAB" in n]
names = land()
x0, y0, cell, n, Z, K = grid(names)
wet = np.isin(K, [i for i, q in enumerate(names) if "Water" in q])
D = distance_transform_edt(~wet) * cell
A = {"Meadow bank": 0.0, "Stone bank": 0.0}
for nm in [q for q in names if "Grass" in q]:                # slope of the face, distance of its middle to the water
    T, N = OUT[nm]
    nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    a = np.linalg.norm(nn, axis=1)
    sl = np.degrees(np.arccos(np.clip(np.abs(nn[:, 2]) / np.maximum(a, 1e-12), 0, 1)))
    q = T.mean(1)
    i, j = (((q[:, k] - v) / cell).astype(int) for k, v in ((0, x0), (1, y0)))
    ok = (i >= 0) & (j >= 0) & (i < n) & (j < n)
    d = np.where(ok, D[np.clip(i, 0, n - 1), np.clip(j, 0, n - 1)], 999.0)
    top = ok & (q[:, 2] > Z[np.clip(i, 0, n - 1), np.clip(j, 0, n - 1)] - 0.6)      # undersides of the solids stay as they are
    for new, lo_, hi_ in (("Meadow bank", FLAT, STEEP), ("Stone bank", STEEP + 1e-6, WALL)):
        k = (sl >= lo_) & (sl <= hi_) & (d < BANK_M) & top
        if k.any():
            A[new] += a[k].sum() / 2
            p = OUT.get("SITE-Terrain-SITE__" + new)
            OUT["SITE-Terrain-SITE__" + new] = (T[k], N[k]) if p is None else (np.concatenate([p[0], T[k]]), np.concatenate([p[1], N[k]]))
            T, N, d, sl, top, a = T[~k], N[~k], d[~k], sl[~k], top[~k], a[~k]
    OUT[nm] = (T, N)
OUT = {k: v for k, v in OUT.items() if len(v[0])}
names = land()
x0, y0, cell, n, Z, K = grid(names)
json.dump({"x0": x0, "y0": y0, "cell": cell, "n": n, "names": [q.split("__")[1] for q in names], "z": [[round(float(q), 2) for q in r] for r in Z], "k": K.tolist()}, open(base + "_ground.json", "w", encoding="utf-8"))


def ico(k):
    p = (1 + 5 ** 0.5) / 2
    V = [np.array(q, float) / math.hypot(1, p) for q in ((-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1))]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(k):
        mid, G = {}, []

        def m(a, b):
            q = (min(a, b), max(a, b))
            if q not in mid:
                v = V[a] + V[b]
                mid[q] = len(V)
                V.append(v / np.linalg.norm(v))
            return mid[q]
        for a, b, c_ in F:
            x, y, z = m(a, b), m(b, c_), m(c_, a)
            G += [(a, x, z), (b, y, x), (c_, z, y), (x, y, z)]
        F = G
    return np.array(V), np.array(F)


def boulders(T, radii=(0.72, 0.55, 0.42, 0.31, 0.22)):
    """rounded stones cut by 10 planes, long side along the slope line, a third of them in the bank"""
    rnd = np.random.default_rng(5)
    nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    a = np.linalg.norm(nn, axis=1)
    nn = nn / np.maximum(a, 1e-12)[:, None] * np.sign(nn[:, 2:] + 1e-12)
    P, TT, NN = [], [], []
    for r in radii:
        t = rnd.choice(len(T), int(a.sum() / 2 * 14 / r), p=a / a.sum())
        u = np.sort(rnd.random((len(t), 2)), 1)
        q = T[t, 0] * u[:, :1] + T[t, 1] * (u[:, 1:] - u[:, :1]) + T[t, 2] * (1 - u[:, 1:])
        for p, n_ in zip(q, nn[t]):
            if all((p[0] - e[0]) ** 2 + (p[1] - e[1]) ** 2 + (p[2] - e[2]) ** 2 > (0.86 * (r + e[3])) ** 2 for e in P):
                P.append((p[0], p[1], p[2], r) + tuple(n_))
    shape = {k: ico(k) for k in (1, 2, 3)}
    for x, y, z, r, *n_ in P:
        d = math.hypot(x - CX, y - CY)
        V, F = shape[3 if d < 22 else 2 if d < 60 else 1]
        V = V.copy()
        for _ in range(10):
            c_ = rnd.normal(size=3)
            c_ /= np.linalg.norm(c_)
            o_ = np.maximum(V @ c_ - rnd.uniform(0.70, 0.93), 0)
            V -= o_[:, None] * c_
        V *= (1 + 0.03 * np.sin(V @ rnd.normal(size=3) * 5 + rnd.uniform(0, 6)))[:, None]
        n_ = np.array(n_)
        e1 = np.cross([0, 0, 1.0], n_)
        e1 = e1 / max(np.linalg.norm(e1), 1e-9)
        g_ = rnd.uniform(-0.35, 0.35)
        e2 = np.cross(n_, e1)
        e1, e2 = e1 * math.cos(g_) + e2 * math.sin(g_), e2 * math.cos(g_) - e1 * math.sin(g_)
        h = r * rnd.uniform(0.60, 0.75)
        W = V[:, :1] * e1 * r * rnd.uniform(1.10, 1.30) + V[:, 1:2] * e2 * r * rnd.uniform(1.0, 1.15) + V[:, 2:] * n_ * h + np.array([x, y, z]) + n_ * h * 0.30
        X = W[F]
        N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
        vn_ = np.zeros_like(W)
        for k in range(3):
            np.add.at(vn_, F[:, k], N)
        f_ = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        v_ = vn_ / np.maximum(np.linalg.norm(vn_, axis=1), 1e-12)[:, None]
        c_ = 0.5 * f_[:, None] + 0.5 * v_[F]                 # half way between flat and smooth: worn edges
        TT.append(X)
        NN.append(c_ / np.maximum(np.linalg.norm(c_, axis=2), 1e-12)[..., None])
    return np.concatenate(TT), np.concatenate(NN), [2 * q[3] for q in P]


if "SITE-Terrain-SITE__Stone bank" in OUT:
    q = OUT["SITE-Terrain-SITE__Stone bank"][0]
    q = q[np.hypot(q.mean(1)[:, 0] - CX, q.mean(1)[:, 1] - CY) < 100]
    if len(q):
        T, N, w = boulders(q)
        OUT["SITE-Boulder-ADDED__Set boulder stone"] = (T, N)
        print("boulders added on the stone bank (not in Archicad): %d, %.2f to %.2f m, %d triangles" % (len(w), min(w), max(w), len(T)))
P0, S0 = (json.load(open(q + "_site.json", encoding="utf-8")) for q in (base, os.path.join(L.IFC, SITE)))
new = []
for p in S0["plants"]:
    q = R @ (np.array([p["at"][0], p["at"][1], p["z"]]) - o) - np.array(off, float)
    if math.hypot(q[0] - CX, q[1] - CY) < RAD:
        new.append(dict(p, at=[round(float(q[0]), 3), round(float(q[1]), 3)], z=round(float(q[2]), 3)))
P0["plants"] = new
json.dump(P0, open(base + "_site.json", "w", encoding="utf-8"), ensure_ascii=False)
print("plants of the whole-site export round the camera: %d, of them reeds %d" % (len(new), sum("eed" in p["lib"] for p in new)))
buf, js = bytearray(), {"asset": {"version": "2.0", "generator": "bergama_ue5_river_banks_v1"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "bufferViews": [], "accessors": []}
tri = 0
for nm, (T, N) in sorted(OUT.items()):
    k = near(T)
    T, N = T[k], N[k]
    if not len(T):
        continue
    V = np.concatenate([np.round(T.reshape(-1, 3), 3), np.round(N.reshape(-1, 3), 2)], 1)[:, [0, 2, 1, 3, 5, 4]] * [1, 1, -1, 1, 1, -1]
    V, ix = np.unique(V.astype("<f4"), axis=0, return_inverse=True)
    ids = []
    for a, ty, ct, tg in ((V[:, :3], "VEC3", 5126, 34962), (V[:, 3:], "VEC3", 5126, 34962), (ix.ravel().astype("<u4"), "SCALAR", 5125, 34963)):
        js["bufferViews"].append({"buffer": 0, "byteOffset": len(buf), "byteLength": a.nbytes, "target": tg})
        buf += a.tobytes()
        js["accessors"].append({"bufferView": len(js["bufferViews"]) - 1, "componentType": ct, "count": len(a), "type": ty})
        ids.append(len(js["accessors"]) - 1)
    js["accessors"][ids[0]].update(min=[float(q) for q in V[:, :3].min(0)], max=[float(q) for q in V[:, :3].max(0)])
    js["materials"].append({"name": nm.split("__")[1], "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [.6, .6, .6, 1], "metallicFactor": 0, "roughnessFactor": .8}})
    js["meshes"].append({"name": nm, "primitives": [{"attributes": {"POSITION": ids[0], "NORMAL": ids[1]}, "indices": ids[2], "material": len(js["materials"]) - 1}]})
    js["nodes"].append({"name": nm, "mesh": len(js["meshes"]) - 1})
    js["scenes"][0]["nodes"].append(len(js["nodes"]) - 1)
    tri += len(T)
js["buffers"] = [{"byteLength": len(buf)}]
L.write(base + "_site_clean.glb", js, buf)
print("%s: %d triangles, %.0f MB; within %.0f m of the water: grass bank %.0f m2, stone bank %.0f m2" % (KEY, tri, len(buf) / 1e6, BANK_M, A["Meadow bank"], A["Stone bank"]))
print("ground on the 0.5 m grid, m2:", {names[i].split("__")[1]: int((K == i).sum() * cell * cell) for i in range(len(names))})
if not wet.any():
    print("FLAG no open water on the grid")
