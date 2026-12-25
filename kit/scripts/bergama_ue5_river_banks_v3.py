# -*- coding: utf-8 -*-
"""Bergama: site model of a river view with the bank rule of 25 Dec 2026.  v3, 25 Dec 2026
v3: ground is taken out only above the floor of a room (before: from 2 cm under it, which took the top of the platform, 1.5 cm under floor 0.00) and only inside the room's outline:
    faces across the outline are split to pieces under 0.3 m first (before: a whole face went when its middle lay in a room, also the part outside the walls)
python -X utf8 bergama_ue5_river_banks_v3.py begum_river4 siteair4 68 -52.5 170
v2: also for the hub (key hub_...); every mesh comes from the whole site, the near export only fills what is not there (railings, furniture); stones smaller, rougher, in groups with gaps, half in the bank,
    only where the bank round them is steeper than 37 degrees; their foot up to 0.25 m over the water is a mesh of its own (moss tone in the picture)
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
PLACE, ROT, ZERO = {"begum": (30523.937, 31516.079, 54.479), "hub": (29695.203, 32668.687, 81.915)}, {"begum": 321.588, "hub": 310.094}, (30300.0, 31800.0)      # as in bergama_ue5_render_v1_92.py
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
NEAR = os.path.isfile(src) or os.path.isfile(base + "_site_clean.glb") and who == "begum"
if NEAR:
    if not os.path.isfile(src):
        shutil.copy2(base + "_site_clean.glb", src)
    g, bb = L.read(src)
    for m in g["meshes"]:
        if "-Terrain-" not in m["name"]:
            T, N = soup(g, bb, m)
            OUT[m["name"]] = (T, N)
OLD = set(OUT)
g, bb = L.read(os.path.join(L.IFC, SITE + "_site_bed.glb"))
c, s = math.cos(th), math.sin(th)
R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])               # site file -> the building's own axes
o = np.array([PLACE[who][0] - ZERO[0], PLACE[who][1] - ZERO[1], PLACE[who][2]])
for m in g["meshes"]:
    ground = "-Terrain" in m["name"]
    T, N = soup(g, bb, m)
    T = (T - o) @ R.T - np.array(off, float)
    k = near(T)
    if not k.any():
        continue
    n = m["name"]
    if ground:
        n = n.replace("TerrainContext", "Terrain").split("__")[1]
        n = "SITE-Terrain-SITE__" + ("Grass - Brown" if n.startswith("Existing ground") else n)
    if n in OLD:                                             # the whole site is newer: its kerbs, canopies, houses in place of those of the near export
        OLD.discard(n)
        del OUT[n]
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


if "SITE-Terrain-SITE__Bergama kerb granite" in OUT and "SITE-Other-BEAM__Bergama kerb granite" in OLD:      # river7 holds the kerbs as one continuous mesh
    OLD.discard("SITE-Other-BEAM__Bergama kerb granite")
    del OUT["SITE-Other-BEAM__Bergama kerb granite"]
if any(n.startswith("SITE-Objects-") for n in OUT):          # the objects of the whole site are joined: those of the near export would stand twice
    for n in [q for q in OLD if "-OBJECT-" in q or "Edge-Railing" in q]:
        OLD.discard(n)
        del OUT[n]
for n in sorted(OLD):
    print("kept from the near export (the whole site has no such mesh): %s, %d triangles" % (n, len(OUT[n][0])))
def cut_room(T, N, r):
    """(T, N) without what lies over the floor of room r -> T, N, area taken out"""
    z, ring = r.get("z", 0.0), np.array(r["poly"], float)
    lo, hi = ring[:, :2].min(0), ring[:, :2].max(0)
    c = (T[:, :, :2].max(1) >= lo).all(1) & (T[:, :, :2].min(1) <= hi).all(1) & (T[:, :, 2].max(1) > z + 0.003) & (T[:, :, 2].min(1) < z + 2.0)
    keep, gone, todo = [(T[~c], N[~c])], 0.0, (T[c], N[c], np.nonzero(c)[0])
    parts, hit = [], set()
    while len(todo[0]):
        A, B, I = todo
        e = np.linalg.norm(A - np.roll(A, -1, 1), axis=2).max(1)
        k = e < 0.3
        q = A[k].mean(1)
        bad = in_poly(q, r["poly"]) & (q[:, 2] > z + 0.003) & (q[:, 2] < z + 2.0)
        gone += float(np.linalg.norm(np.cross(A[k][bad][:, 1] - A[k][bad][:, 0], A[k][bad][:, 2] - A[k][bad][:, 0]), axis=1).sum() / 2)
        hit |= set(I[k][bad].tolist())
        parts.append((A[k][~bad], B[k][~bad], I[k][~bad]))
        A, B, I = A[~k], B[~k], I[~k]
        far = (A[:, :, :2].max(1) < lo).any(1) | (A[:, :, :2].min(1) > hi).any(1)      # pieces that no longer touch the room stay whole
        parts.append((A[far], B[far], I[far]))
        A, B, I = A[~far], B[~far], I[~far]
        S = []
        for X in (A, B):
            m = (X + np.roll(X, -1, 1)) / 2
            S.append(np.concatenate([np.stack([X[:, 0], m[:, 0], m[:, 2]], 1), np.stack([m[:, 0], X[:, 1], m[:, 1]], 1), np.stack([m[:, 2], m[:, 1], X[:, 2]], 1), m]))
        todo = (S[0], S[1], np.tile(I, 4))
    whole = np.array([i for i in np.nonzero(c)[0] if i not in hit], int)      # nothing of it was taken out: the face stays as it was
    keep.append((T[whole], N[whole]))
    for A, B, I in parts:
        k = np.isin(I, list(hit))
        keep.append((A[k], B[k]))
    return np.concatenate([k[0] for k in keep]), np.concatenate([k[1] for k in keep]), gone


cut = 0.0
for n in list(OUT):                                          # no ground above the floors inside the building
    if "-Terrain-" in n and "Water" not in n:
        T, N = OUT[n]
        for r in J["rooms"]:
            T, N, a_ = cut_room(T, N, r)
            cut += a_
            if a_ > 0.01:
                print("  %s: %.2f m2 over the floor of room %s" % (n.split("__")[1], a_, r.get("long") or r.get("name") or "?"))
        OUT[n] = (T, N)
print("ground inside rooms taken out: %.1f m2" % cut)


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
D, NI = distance_transform_edt(~wet, return_indices=True)
D, WZ = D * cell, Z[NI[0], NI[1]]                       # distance to the water and its level there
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


def vnoise(x, y, s, seed):
    """smooth noise 0 - 1 with a grain of s metres"""
    h = lambda i, j: np.random.default_rng((int(i) * 73856093) ^ (int(j) * 19349663) ^ seed & 0x7FFFFFFF if i >= 0 and j >= 0 else abs(int(i) * 73856093 + int(j) * 19349663 * 3 + seed)).random()
    i, j = math.floor(x / s), math.floor(y / s)
    u, v = x / s - i, y / s - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v


def boulders(T, steep, radii=(0.46, 0.35, 0.26, 0.19, 0.13)):
    """v2: rough stones in groups; steep(x, y) = is the bank there steeper than STEEP"""
    rnd = np.random.default_rng(5)
    nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    a = np.linalg.norm(nn, axis=1)
    nn = nn / np.maximum(a, 1e-12)[:, None] * np.sign(nn[:, 2:] + 1e-12)
    P, TT, NN = [], [], []
    for r in radii:
        t = rnd.choice(len(T), int(a.sum() / 2 * 9 / r), p=a / a.sum())
        u = np.sort(rnd.random((len(t), 2)), 1)
        q = T[t, 0] * u[:, :1] + T[t, 1] * (u[:, 1:] - u[:, :1]) + T[t, 2] * (1 - u[:, 1:])
        for p, n_ in zip(q, nn[t]):
            g_ = vnoise(p[0], p[1], 5.5, 11)                  # groups: middle of a group big stones, rim small ones, gaps between them
            if g_ < 0.47 or r > 0.13 + (g_ - 0.47) * 1.6 or not all(steep(p[0] + r * dx, p[1] + r * dy) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))):
                continue
            if all((p[0] - e[0]) ** 2 + (p[1] - e[1]) ** 2 + (p[2] - e[2]) ** 2 > (0.90 * (r + e[3])) ** 2 for e in P):
                P.append((p[0], p[1], p[2], r) + tuple(n_))
    shape = {k: ico(k) for k in (1, 2, 3, 4)}
    for x, y, z, r, *n_ in P:
        d = math.hypot(x - CX, y - CY)
        V, F = shape[4 if d < 18 else 3 if d < 45 else 2]
        V = V.copy()
        for _ in range(16):                                  # worn planes
            c_ = rnd.normal(size=3)
            c_ /= np.linalg.norm(c_)
            o_ = np.maximum(V @ c_ - rnd.uniform(0.62, 0.92), 0)
            V -= o_[:, None] * c_
        for f, h_ in ((2.2, 0.060), (5.5, 0.030), (12.0, 0.016)):      # hollows and grain
            V *= (1 + h_ * np.sin(V @ rnd.normal(size=3) * f + rnd.uniform(0, 6)) * np.sin(V @ rnd.normal(size=3) * f + rnd.uniform(0, 6)))[:, None]
        n_ = np.array(n_)
        e1 = np.cross([0, 0, 1.0], n_)
        e1 = e1 / max(np.linalg.norm(e1), 1e-9)
        g_ = rnd.uniform(-1.2, 1.2)
        e2 = np.cross(n_, e1)
        e1, e2 = e1 * math.cos(g_) + e2 * math.sin(g_), e2 * math.cos(g_) - e1 * math.sin(g_)
        h = r * rnd.uniform(0.60, 0.90)
        W = V[:, :1] * e1 * r * rnd.uniform(1.0, 1.35) + V[:, 1:2] * e2 * r * rnd.uniform(0.85, 1.1) + V[:, 2:] * n_ * h + np.array([x, y, z]) + n_ * h * rnd.uniform(-0.12, 0.12)      # half in the bank
        X = W[F]
        N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
        vn_ = np.zeros_like(W)
        for k in range(3):
            np.add.at(vn_, F[:, k], N)
        f_ = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        v_ = vn_ / np.maximum(np.linalg.norm(vn_, axis=1), 1e-12)[:, None]
        c_ = 0.6 * f_[:, None] + 0.4 * v_[F]
        TT.append(X)
        NN.append(c_ / np.maximum(np.linalg.norm(c_, axis=2), 1e-12)[..., None])
    return (np.concatenate(TT), np.concatenate(NN), [2 * q[3] for q in P]) if P else (np.zeros((0, 3, 3)), np.zeros((0, 3, 3)), [])


if "SITE-Terrain-SITE__Stone bank" in OUT:
    q = OUT["SITE-Terrain-SITE__Stone bank"][0]
    q = q[np.hypot(q.mean(1)[:, 0] - CX, q.mean(1)[:, 1] - CY) < 100]
    stone = [i for i, v in enumerate(names) if "Stone bank" in v]

    def steep(x, y):
        i, j = int((x - x0) / cell), int((y - y0) / cell)
        return 0 <= i < n and 0 <= j < n and K[i, j] in stone
    T, N, w = boulders(q, steep) if len(q) else ([], [], [])
    if len(w):
        ce = T.mean(1)
        i, j = (np.clip(((ce[:, k] - v) / cell).astype(int), 0, n - 1) for k, v in ((0, x0), (1, y0)))
        low = (ce[:, 2] < WZ[i, j] + 0.25) & (D[i, j] < 6)
        for nm, k in (("Set boulder stone", ~low), ("Set boulder moss", low)):
            if k.any():
                OUT["SITE-Boulder-ADDED__" + nm] = (T[k], N[k])
        print("boulders added on the stone bank (not in Archicad): %d, %.2f to %.2f m, %d triangles, of them %d at the water line" % (len(w), min(w), max(w), len(T), low.sum()))
    else:
        print("FLAG boulders: none placed")
S0 = json.load(open(os.path.join(L.IFC, SITE + "_site.json"), encoding="utf-8"))
P0 = json.load(open(base + "_site.json", encoding="utf-8")) if os.path.isfile(base + "_site.json") else {"offset": off, "source": S0["source"]}
new = []
for p in S0["plants"]:
    q = R @ (np.array([p["at"][0], p["at"][1], p["z"]]) - o) - np.array(off, float)
    if math.hypot(q[0] - CX, q[1] - CY) < RAD:
        new.append(dict(p, at=[round(float(q[0]), 3), round(float(q[1]), 3)], z=round(float(q[2]), 3)))
P0["plants"] = new
json.dump(P0, open(base + "_site.json", "w", encoding="utf-8"), ensure_ascii=False)
print("plants of the whole-site export round the camera: %d, of them reeds %d" % (len(new), sum("eed" in p["lib"] for p in new)))
buf, js = bytearray(), {"asset": {"version": "2.0", "generator": "bergama_ue5_river_banks_v3"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "bufferViews": [], "accessors": []}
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
