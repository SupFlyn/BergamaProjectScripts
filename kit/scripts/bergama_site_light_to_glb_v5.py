# -*- coding: utf-8 -*-
"""Bergama: light whole-site export (surfaces per element, plants as points) -> one GLB for the view from the air in Unreal.  v5, 25 Dec 2026

v5: existing meadow and hills in three surfaces by their real slope (under 6, 6 - 15, over 15 degrees), so that the hills keep their relief in one muted colour family

v4: project and surroundings are told apart by the layer of the site file (CONTEXT below; class TerrainContext); ground of the older town read-out is left out
    where the site file has its own ground (an old tile lay across the stream); houses in three plaster tones, one per house (drawing choice, not in the file)

python bergama_site_light_to_glb_v1.py EXPORT.pkl CANOPIES.pkl|- KEY [context.pkl|context sweep.json ...]
    EXPORT.pkl      geo_*_full.pkl of the stream edge job (Tapir geometry of the site file, model metres; survey = model + (30300, 31800))
    CANOPIES.pkl    geo_canopies.pkl of the same job, "-" = none
    KEY             name of the result: cached/bergama_ue5/ifc/KEY_site_clean.glb, KEY_site.json (trees, shrubs, reeds: place and height), KEY_ground.json (2 m grid)
Replaces the IFC route of bergama_site_to_glb_v1.py for the whole site (that IFC was 2.4 GB). Only facts from the exports; what cannot be read is printed.
Season: autumn water only. Neighbouring houses: walls and slabs plain plaster, roofs clay tile (drawing choice), so that the project stands out.
"""
import collections, json, os, pickle, re, struct, sys, time
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
HALF, CELL, MID = 1400.0, 2.0, (60.0, 110.0)      # m: ground grid, half its side, cell, middle
SEASON = "autumn"
CONTEXT = re.compile(r"^BGA (Terrain|Streets|Bridges|Stairs)")      # v4: layers of the site file that hold what exists; everything else in it = project
FOOT = []                                                   # v4: house outlines of the town read-out -> which house a wall belongs to
PLANT = re.compile(r"reed|saz|tree|abelia|shrub", re.I)
CLASS = {"Mesh": "SITE", "Slab": "SLAB", "Wall": "WALL", "Beam": "BEAM", "Roof": "ROOF", "Stair": "STAIR", "Column": "COLUMN", "Morph": "BUILDINGELEMENTPROXY"}


class Plain(pickle.Unpickler):
    """plain types and numpy only"""
    def find_class(self, m, n):
        if m.split(".")[0] == "numpy" or m == "collections" or (m == "builtins" and n in ("set", "frozenset", "complex", "slice", "bytearray")):
            return super().find_class(m, n)
        raise pickle.UnpicklingError("not allowed: %s.%s" % (m, n))


def ears(P):
    """polygon ring -> index triples, ear clipping in its main plane"""
    n = np.zeros(3)
    for i in range(len(P)):
        n += np.cross(P[i - 1], P[i])
    k = int(np.argmax(abs(n)))
    Q, I, out, g = P[:, [q for q in range(3) if q != k]], list(range(len(P))), [], 0
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if sum(Q[i - 1][0] * Q[i][1] - Q[i][0] * Q[i - 1][1] for i in range(len(Q))) < 0:
        I = I[::-1]
    while len(I) > 3 and g < len(I):
        A, B, C = Q[I[-1]], Q[I[0]], Q[I[1]]
        t = cr(A, B, C)
        if abs(t) <= 1e-12:
            I.pop(0)
            g = 0
            continue
        if t > 0:
            o = Q[I[2:-1]]
            f = lambda u, v: (v[0] - u[0]) * (o[:, 1] - u[1]) - (v[1] - u[1]) * (o[:, 0] - u[0])
            if not ((f(A, B) > -1e-12) & (f(B, C) > -1e-12) & (f(C, A) > -1e-12)).any():
                out.append((I[-1], I[0], I[1]))
                I.pop(0)
                g = 0
                continue
        I = I[1:] + I[:1]
        g += 1
    if len(I) == 3:
        out.append(tuple(I))
    return out, len(I) > 3


def tone(P):
    """surface name of a house wall: one of three tones, the same for the whole house (nearest house outline)"""
    import shapely
    x, y = np.asarray(P, float).reshape(-1, np.shape(P)[-1])[:, :2].mean(0)
    k = FOOT[0].nearest(shapely.Point(x, y)) if FOOT else int(x // 30) * 7 + int(y // 30)
    return "Town plaster " + "ABC"[int(k) * 5 % 3]


def read(path, S, drop, canopy=False):
    """elements of one export into S[(class name, surface)] = list of (n, 3, 3) arrays"""
    d = Plain(open(path, "rb")).load()
    surf = d["attr"]["Surface"]
    for e in d["el"]:
        L = e.get("layer") or ""
        if "(hidden)" in L.lower() or (re.search(r"water - \d", L, re.I) and SEASON not in L.lower()):
            drop[L] += 1
            continue
        house = "Buildings" in L
        grp = "Canopy" if canopy else "TerrainContext" if e["type"] == "Mesh" and CONTEXT.search(L) else "Terrain" if e["type"] == "Mesh" else re.sub(r"\W+", "", re.sub(r"^BGA ", "", L))
        cls = "SITE-%s-%s" % (grp, CLASS.get(e["type"], "BUILDINGELEMENTPROXY"))
        for b in e.get("bodies") or []:
            V = np.array([(v["x"], v["y"], v["z"]) for v in b["vertices"]], float)
            by = collections.defaultdict(list)
            wall = tone(V) if house and len(V) else ""
            for p in b["polygons"]:
                q = p.get("surfaceId") or {}
                sf = surf.get(q.get("guid") if isinstance(q, dict) else q) or "no surface"
                if house and sf == "Bergama historic red":  # heritage walls of the site file keep a red of their own
                    drop["faces with the surface Bergama historic red, drawn as Heritage red"] += 1
                    sf = "Heritage red"
                elif house:
                    sf = "Town roof" if e["type"] == "Roof" else wall
                ids = p["vertexIds"]
                if len(ids) == 3:
                    by[sf].append(ids)
                elif len(ids) > 3:
                    tr, bad = ears(V[ids])
                    drop["polygons not fully filled"] += bad
                    by[sf] += [[ids[i] for i in t] for t in tr]
            for sf, t in by.items():
                S[(cls, sf)].append(V[np.array(t)])
    return d


def read_sweep(path, S, drop, tiles=()):
    """town round the site from the read-out of the context file (bga_sweep json): ground and streets from their points, houses as plain volumes; a roof = eave outline, eave and ridge height, equal slopes"""
    import shapely
    from scipy.spatial import Delaunay
    shapely_poly = lambda o, h=(): shapely.make_valid(shapely.Polygon([(q["x"], q["y"]) for q in o], [[(q["x"], q["y"]) for q in (r.get("polygonOutline") or r.get("polygonCoordinates") or [])] for r in h]))
    d = json.load(open(path, encoding="utf-8"))
    print("context read-out of %s: %s" % (d["made"], os.path.basename(d["project"])))
    kind = {"BGA Terrain": "Grass - Brown", "BGA Streets": "Bergama road surface", "BGA Proposal": "Stonework - 12"}

    def fill(P, Z, area):                                   # points with heights -> triangles inside the outline
        P, i = np.unique(np.round(P, 3), axis=0, return_index=True)
        if len(P) < 3 or area.area < 0.01:
            return None
        Z, o = Z[i], P.mean(0)
        try:
            T = Delaunay(P - o).simplices
        except Exception:
            return None
        c = P[T].mean(1)
        T = T[shapely.contains_xy(area.buffer(0.01), c[:, 0], c[:, 1])]
        return np.concatenate([P[T], Z[T][:, :, None]], 2) if len(T) else None

    def upright(o, z0, z1):                                 # closed ring -> walls
        A, B = np.array(o[:-1], float), np.array(o[1:], float)
        a0, b0, a1, b1 = (np.c_[q, np.full(len(q), z)] for q, z in ((A, z0), (B, z0), (A, z1), (B, z1)))
        return np.concatenate([np.stack([a0, b0, b1], 1), np.stack([a0, b1, a1], 1)])
    for e in d["elements"]:
        t, L, q = e["type"], e["layer"], e["d"]
        house = L.startswith("BGA Buildings")
        if t == "Mesh" and "@" in e["eid"] and e["eid"].split("@")[1] in tiles:
            drop["town read-out: ground tile that the site file holds itself"] += 1
            continue
        if t == "Mesh" and L in kind:
            V = [(v["x"], v["y"], v["z"]) for v in q["polygonCoordinates"]]
            for r in (q.get("holes") or []) + (q.get("sublines") or []):
                V += [(v["x"], v["y"], v["z"]) for v in r.get("coordinates") or r.get("polygonCoordinates") or []]
            V = np.array(V, float)
            T = fill(V[:, :2], V[:, 2] + q["level"], shapely_poly(q["polygonCoordinates"], q.get("holes") or []))
            if T is not None:
                S[("SITE-TerrainContext-SITE", kind[L])].append(T)
                continue
        elif t == "Wall" and (house or L == "BGA Streets") and "begCoordinate" in q:
            a, b = ((q[k]["x"], q[k]["y"]) for k in ("begCoordinate", "endCoordinate"))
            S[("SITE-Buildingsenvelope-WALL", tone([a, b]))].append(upright([a, b], q["zCoordinate"], q["zCoordinate"] + q["height"]))
            continue
        elif t in ("Slab", "Roof") and house and len(q.get("polygonOutline") or []) > 3:
            o, z = [(v["x"], v["y"]) for v in q["polygonOutline"]], q["zCoordinate"]
            A = shapely_poly(q["polygonOutline"], q.get("holes") or [])
            if t == "Slab":
                S[("SITE-Buildingsenvelope-SLAB", tone(o))].append(upright(o, z - q["thickness"], z))
                T = fill(np.array(o, float), np.full(len(o), z), A)
            else:
                rise = max(float(e["eid"].split("@")[1].split(",")[5]) / 100.0 - z - q["thickness"], 0.0) if "@" in e["eid"] else 0.0
                lo, hi = 0.0, 60.0                          # half the greatest width = where the slopes meet
                while hi - lo > 0.02:
                    m = (lo + hi) / 2
                    lo, hi = (m, hi) if not A.buffer(-m, join_style="mitre").is_empty else (lo, m)
                P, Z = [np.array(o, float)], [np.zeros(len(o))]
                for k in (0.33, 0.66, 0.97):
                    c = shapely.get_coordinates(A.buffer(-k * lo, join_style="mitre"))
                    P.append(c)
                    Z.append(np.full(len(c), k * rise))
                S[("SITE-Buildingsenvelope-ROOF", "Town roof")].append(upright(o, z, z + q["thickness"]))
                T = fill(np.concatenate(P), np.concatenate(Z) + z + q["thickness"], A)
            if T is not None:
                S[("SITE-Buildingsenvelope-" + ("ROOF" if t == "Roof" else "SLAB"), "Town roof" if t == "Roof" else tone(o))].append(T)
                continue
        drop["context, not drawn: %s %s" % (t, L)] += 1


def write_glb(S, dst):
    buf, views, acc, meshes, nodes, mats, mi, total = bytearray(), [], [], [], [], [], {}, 0
    for (cls, sf), v in sorted(S.items()):
        T = np.concatenate(v)
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        a = np.linalg.norm(n, axis=1)
        T, n = T[a > 1e-8], (n[a > 1e-8].T / a[a > 1e-8]).T
        if not len(T):
            continue
        if cls.startswith("SITE-Terrain"):                      # ground sheets look up
            f = n[:, 2] < 0
            T[f], n[f] = T[f][:, ::-1], -n[f]
        P = np.concatenate([T.reshape(-1, 3)[:, [0, 2, 1]] * (1, 1, -1), np.repeat(n, 3, 0)[:, [0, 2, 1]] * (1, 1, -1)], 1).astype("<f4")
        P[:, 3:] = P[:, 3:].round(3)
        _, first, inv = np.unique(np.ascontiguousarray(P + 0.0).view("V24").ravel(), return_index=True, return_inverse=True)
        U = P[first]
        if sf not in mi:
            mi[sf] = len(mats)
            mats.append({"name": sf, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [.6, .6, .6, 1], "metallicFactor": 0, "roughnessFactor": .7}})
        ids = []
        for arr, typ, ct, tg in ((U[:, :3], "VEC3", 5126, 34962), (U[:, 3:], "VEC3", 5126, 34962), (inv.ravel().astype("<u4"), "SCALAR", 5125, 34963)):
            views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": arr.nbytes, "target": tg})
            buf += arr.tobytes()
            ac = {"bufferView": len(views) - 1, "componentType": ct, "count": len(arr), "type": typ}
            if len(ids) == 0:
                ac["min"], ac["max"] = [float(q) for q in arr.min(0)], [float(q) for q in arr.max(0)]
            acc.append(ac)
            ids.append(len(acc) - 1)
        nm = "%s__%s" % (cls, sf)
        meshes.append({"name": nm, "primitives": [{"attributes": {"POSITION": ids[0], "NORMAL": ids[1]}, "indices": ids[2], "material": mi[sf]}]})
        nodes.append({"name": nm, "mesh": len(meshes) - 1})
        total += len(T)
        print("  %-64s %8d triangles" % (nm, len(T)))
    j = json.dumps({"asset": {"version": "2.0", "generator": "bergama_site_light_to_glb_v5"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes,
                    "materials": mats, "buffers": [{"byteLength": len(buf)}], "bufferViews": views, "accessors": acc}, ensure_ascii=False).encode("utf-8")
    j += b" " * (-len(j) % 4)
    with open(dst, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(buf)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0"))
        f.write(buf)
    print("%s: %d meshes, %d triangles, %.0f MB" % (os.path.basename(dst), len(meshes), total, os.path.getsize(dst) / 1e6))


def ground(S, G):
    """height and surface of the upper ground on a 2 m grid; v4: adds the ground of S to G (site file first, then the town)"""
    x0, y0, n = MID[0] - HALF, MID[1] - HALF, int(2 * HALF / CELL)
    if not G:
        G.update(x0=x0, y0=y0, cell=CELL, n=n, names=[], z=np.full((n, n), -999.0), k=np.full((n, n), -1, int))
    Z, K, names = G["z"], G["k"], G["names"]
    for (cls, sf), v in S.items():
        if not cls.startswith("SITE-Terrain") and not (cls.endswith("-SLAB") and "Proposal" in cls):
            continue
        names.append(sf + (" (context)" if "Context" in cls else ""))
        T = np.concatenate(v) - (x0, y0, 0)
        c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        lo, hi = np.ceil(T[:, :, :2].min(1) / CELL - 0.5), np.floor(T[:, :, :2].max(1) / CELL - 0.5)
        T = T[(abs(c[:, 2]) > 0.2 * np.linalg.norm(c, axis=1)) & (abs(c[:, 2]) > 1e-9) & (hi >= lo).all(1)]
        for t in T:
            i0, j0 = np.maximum(np.ceil(t[:, :2].min(0) / CELL - 0.5), 0).astype(int)
            i1, j1 = np.minimum(np.floor(t[:, :2].max(0) / CELL - 0.5), n - 1).astype(int)
            if i1 < i0 or j1 < j0:
                continue
            X, Y = np.meshgrid((np.arange(i0, i1 + 1) + 0.5) * CELL - t[0, 0], (np.arange(j0, j1 + 1) + 0.5) * CELL - t[0, 1], indexing="ij")
            a, b = t[1] - t[0], t[2] - t[0]
            d = a[0] * b[1] - b[0] * a[1]
            u, w = (X * b[1] - b[0] * Y) / d, (a[0] * Y - X * a[1]) / d
            z = t[0, 2] + u * a[2] + w * b[2]
            zz, kk = Z[i0:i1 + 1, j0:j1 + 1], K[i0:i1 + 1, j0:j1 + 1]
            ok = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (z > zz)
            zz[ok], kk[ok] = z[ok], len(names) - 1


def only_outside(S, G):
    """v4: takes ground triangles of the town read-out away where the site file has ground of its own"""
    own = (G["k"] >= 0) & (G["z"] > 30.0)                   # below 30 m: undersides of single solids, not ground
    at = lambda q: own[tuple(np.clip(((q - (G["x0"], G["y0"])) / G["cell"]).astype(int), 0, G["n"] - 1).T)]
    gone = left = 0.0
    for key in [q for q in S if q[0].startswith("SITE-Terrain")]:
        T = np.concatenate(S[key])
        area = abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) / 2
        out = at(T[:, :, :2].mean(1))
        gone, left = gone + area[out].sum(), left + area[~out].sum()
        S[key] = [T[~out]]
        big = area[~out & (at(T[:, 0, :2]) | at(T[:, 1, :2]) | at(T[:, 2, :2]))]
        if (big > 50).any():
            print("FLAG %s: %d large triangles (over 50 m2) still reach over ground of the site file" % (key[1], (big > 50).sum()))
    print("town read-out: %.0f m2 of ground left out (the site file has its own there), %.0f m2 kept" % (gone, left))


def save_ground(G, dst):
    K, names = G["k"], G["names"]
    json.dump(dict(G, z=[[round(float(q), 2) for q in r] for r in G["z"]], k=K.tolist()), open(dst, "w", encoding="utf-8"))
    print("ground grid m2: %s; empty %d" % ({names[i]: int((K == i).sum() * CELL * CELL) for i in range(len(names))}, (K < 0).sum() * CELL * CELL))


STEPS = 16                                                  # v2: colour steps of the ground outside the model, near to far


def around(S, js):
    """v2: neutral ground outside the model, NOT survey data: carries the height of the nearest model edge outwards and fades to the mean slope of that edge"""
    from scipy.ndimage import minimum_filter
    from scipy.spatial import cKDTree
    g = json.load(open(js, encoding="utf-8"))
    K, Z, c = np.array(g["k"]), np.array(g["z"], float), g["cell"]
    on = (K >= 0) & (Z > 30.0)                              # below 30 m: undersides of single solids, not ground
    L = minimum_filter(np.where(on, Z, 999.0), 7)
    I, J = np.nonzero(on)
    P, H = np.c_[g["x0"] + (I + 0.5) * c, g["y0"] + (J + 0.5) * c], L[I, J]
    A = np.c_[P, np.ones(len(P))]
    fit = np.linalg.lstsq(A, H, rcond=None)[0]
    far = np.cumsum(20.0 * 1.25 ** np.arange(28))           # rings growing outwards to about 40 km
    ax = [np.r_[(lo - far)[::-1], np.arange(lo, hi, 10.0), hi + far] for lo, hi in zip(P.min(0) - 100, P.max(0) + 100)]
    X, Y = np.meshgrid(*ax, indexing="ij")
    q = np.c_[X.ravel(), Y.ravel()]
    d, k = cKDTree(P).query(q)
    w = np.exp(-d / 250.0)
    z = w * H[k] + (1 - w) * np.clip(np.c_[q, np.ones(len(q))] @ fit, np.percentile(H, 2), np.percentile(H, 98)) - 0.6
    V, n = np.c_[q, z].reshape(X.shape + (3,)), (d < 1.5 * c).reshape(X.shape)
    a, b, e, f = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]
    out = ~(n[:-1, :-1] & n[1:, :-1] & n[1:, 1:] & n[:-1, 1:])
    D = d.reshape(X.shape)
    step = np.clip(np.log(np.maximum((D[:-1, :-1] + D[1:, 1:]) / 2, 60.0) / 60.0) / np.log(2500.0 / 60.0) * STEPS, 0, STEPS - 1).astype(int)      # colour steps with the distance: haze
    for i in range(STEPS):
        m = out & (step == i)
        if m.any():
            S[("SITE-Around-SITE", "Outside the model %02d" % i)] = [np.stack([a, b, e], 2)[m], np.stack([a, e, f], 2)[m]]
    print("ground outside the model (not survey data): %d triangles, heights %.0f to %.0f m" % (2 * out.sum(), z.min(), z.max()))


def on_ground(plants, js):
    """v3: every plant against the ground of this export (2 m grid). It may lie anywhere between the lowest and highest ground of its cell and the 8 round it (slope);
    more than 0.10 m outside that = put on the nearer limit and named. Plants in or beside water keep the height of the file (they stand on the bed)."""
    g = json.load(open(js, encoding="utf-8"))
    Z, K, n = np.array(g["z"], float), np.array(g["k"]), g["n"]
    water = np.array(["water" in q.lower() for q in g["names"]] + [False])
    far, wet, none, under = collections.defaultdict(list), 0, 0, []
    for p in list(plants):
        i, j = int((p["at"][0] - g["x0"]) / g["cell"]), int((p["at"][1] - g["y0"]) / g["cell"])
        a = np.s_[max(i - 1, 0):min(i + 2, n), max(j - 1, 0):min(j + 2, n)]
        z = Z[a][(K[a] >= 0) & (Z[a] > 30.0)] if 0 <= i < n and 0 <= j < n else []      # under 30 m: undersides of single solids, not ground
        if not len(z):
            none += 1
        elif water[K[a]].any():
            wet += 1
        else:
            to = min(max(p["z"], z.min()), z.max())
            if p["z"] - to < -0.10 and not re.search("grass|stonework", g["names"][K[i, j]], re.I):
                under.append((p["lib"], [round(q) for q in p["at"]], g["names"][K[i, j]]))      # under paving or a deck: not lifted onto it
                plants.remove(p)
            elif abs(p["z"] - to) > 0.10:
                far[p["lib"]].append((p["z"] - to, p["at"]))
                p["z"] = float(to)
    print("plants against the ground: %d checked, %d at the water (height of the file kept), %d without ground under them" % (len(plants), wet, none))
    if under:
        print("FLAG plants under a hard surface, left out: %d: %s" % (len(under), under[:12]))
    for lib, v in sorted(far.items()):
        w = max(v, key=lambda q: abs(q[0]))
        print("FLAG %s: %d more than 0.10 m off (%d floating, %d sunk, worst %+.2f m at %.0f, %.0f), put on the ground" % (lib, len(v), sum(q[0] > 0 for q in v), sum(q[0] < 0 for q in v), w[0], *w[1]))


def main(src, can, key, more):
    t0, S, drop = time.time(), collections.defaultdict(list), collections.Counter()
    import shapely
    for q in more:                                          # v4: house outlines first, for the three wall tones
        if q.endswith(".json") and not FOOT:
            P = [e["d"].get("polygonOutline") or [] for e in json.load(open(q, encoding="utf-8"))["elements"] if e["type"] == "Slab" and e["layer"] == "BGA Buildings - envelope"]
            FOOT.append(shapely.STRtree([shapely.Polygon([(v["x"], v["y"]) for v in o]) for o in P if len(o) > 2]))
    d = read(src, S, drop)
    tiles = {str(e.get("id")).split("@")[1] for e in d["el"] if e["type"] == "Mesh" and "@" in str(e.get("id"))}
    plants, other = [], collections.Counter()
    for p in d["plants"]:
        if not PLANT.search(p["lib"]):
            other[p["lib"]] += 1
            continue
        o, z = p["origin"], p.get("dim")
        if not z:
            drop["plant without a size: " + p["lib"]] += 1
            continue
        plants.append({"lib": p["lib"], "layer": p["layer"], "at": [o["x"], o["y"]], "z": o["z"], "size": [z["x"], z["y"], z["z"]]})
    if can != "-":
        read(can, S, drop, canopy=True)
    G, base = {}, os.path.join(OUT, key)
    ground(S, G)
    for q in more:
        W = collections.defaultdict(list)
        read_sweep(q, W, drop, tiles) if q.endswith(".json") else read(q, W, drop)
        only_outside(W, G)
        ground(W, G)
        for k, v in W.items():
            S[k] += v
    save_ground(G, base + "_ground.json")
    around(S, base + "_ground.json")
    on_ground(plants, base + "_ground.json")
    for key_ in [q for q in S if q[0] == "SITE-TerrainContext-SITE" and "grass" in q[1].lower()]:
        T = np.concatenate(S.pop(key_))
        c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        up = abs(c[:, 2]) / np.maximum(np.linalg.norm(c, axis=1), 1e-12)
        k = (up < np.cos(np.radians(6.0))).astype(int) + (up < np.cos(np.radians(15.0)))
        for i in range(3):
            if (k == i).any():
                S[(key_[0], "Existing ground slope %d" % (i + 1))].append(T[k == i])
    write_glb(S, base + "_site_clean.glb")
    json.dump({"offset": [0, 0, 0], "source": os.path.abspath(src), "plants": plants}, open(base + "_site.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("plants as points: %s" % dict(collections.Counter(q["lib"] for q in plants)))
    print("FLAG objects of the file that the export holds only as points, not drawn: %s" % dict(other))
    print("left out: %s" % dict(drop))
    print("%.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
