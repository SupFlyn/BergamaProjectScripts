# -*- coding: utf-8 -*-
"""Bergama: takes upright pieces of the site ground out of the building footprint. <key>_site.glb -> <key>_site_clean.glb (the original stays).
Why (23 Dec 2026): close_edges() of bergama_ifc_to_glb_v3.py put a 0.3 m upright face along leftover slivers of the paving; one ran through Begum's
dining hall as a dark diagonal band. Also writes <key>_lane.json: the open edges of the bike lane, for the edge line in the render.
Run: python -X utf8 bergama_site_clean_v1.py begum hub"""
import json, math, os, re, struct, sys, collections
import numpy as np
import shapely
from shapely.ops import unary_union

IFC = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Assets",) if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
PIECE = 0.3                                                 # m: long upright triangles are cut to pieces of this size, then judged one by one
ABOVE = 0.02                                                # m above / below the floor that still counts as floor level


def read(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def arr(g, bd, i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    k, t = {"SCALAR": 1, "VEC3": 3}[a["type"]], {5126: "<f4", 5125: "<u4"}[a["componentType"]]
    return np.frombuffer(bytes(bd), t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)


def put(g, bd, a, comp, typ, target):
    bd += b"\0" * (-len(bd) % 4)
    g["bufferViews"].append({"buffer": 0, "byteOffset": len(bd), "byteLength": a.nbytes, "target": target})
    bd += a.tobytes()
    q = {"bufferView": len(g["bufferViews"]) - 1, "componentType": comp, "count": len(a), "type": typ}
    if typ == "VEC3":
        q["min"], q["max"] = [float(v) for v in a.min(0)], [float(v) for v in a.max(0)]
    g["accessors"].append(q)
    return len(g["accessors"]) - 1


def cut(t, out):
    """halves the longest edge until every plan edge is short"""
    todo = [t]
    while todo:
        q = todo.pop()
        e = [math.hypot(*(q[(i + 1) % 3][:2] - q[i][:2])) for i in range(3)]
        i = int(np.argmax(e))
        if e[i] <= PIECE:
            out.append(q)
            continue
        a, b, c = q[i], q[(i + 1) % 3], q[(i + 2) % 3]
        m = (a + b) / 2
        todo += [np.array([a, m, c]), np.array([m, b, c])]


def lane_edges(P, F):
    """edges of the lane surface that have the lane on one side only: [x0, y0, z0, x1, y1, z1, inward x, inward y]"""
    T = [shapely.Polygon(t[:, :2]) for t in P[F]]
    ok = [i for i, q in enumerate(T) if q.area > 1e-4]
    U = unary_union([T[i].buffer(0.004) for i in ok])
    shapely.prepare(U)
    n, side, out = collections.Counter(), {}, []
    r = lambda p: (round(float(p[0]), 2), round(float(p[1]), 2))
    for i in ok:
        t = P[F[i]]
        for a, b, c in ((t[0], t[1], t[2]), (t[1], t[2], t[0]), (t[2], t[0], t[1])):
            k = frozenset((r(a), r(b)))
            n[k] += 1
            side[k] = (a, b, c)
    for k, m in n.items():
        a, b, c = side[k]
        w = math.hypot(b[0] - a[0], b[1] - a[1])
        if m != 1 or w < 0.05:
            continue
        nx, ny = -(b[1] - a[1]) / w, (b[0] - a[0]) / w
        if (c[0] - a[0]) * nx + (c[1] - a[1]) * ny < 0:
            nx, ny = -nx, -ny
        o = shapely.Point((a[0] + b[0]) / 2 - nx * 0.05, (a[1] + b[1]) / 2 - ny * 0.05)
        if not U.contains(o):                               # lane on the other side too = a joint inside the lane, no edge
            out.append([round(float(v), 3) for v in (*a, *b, nx, ny)])
    return out


def main(key):
    J = json.load(open(os.path.join(IFC, key + ".rooms.json"), encoding="utf-8"))
    low = min(r["z0"] for r in J["rooms"])
    U = unary_union([shapely.Polygon(r["poly"]).buffer(0.3, join_style=2) for r in J["rooms"] if r["z0"] < low + 1.0]).buffer(0.1, join_style=2).buffer(-0.15, join_style=2)
    gb, bb = read(os.path.join(IFC, key + ".glb"))          # rooms do not cover every part of a hall: the floor itself counts too
    fl = [U]
    for nd in gb["nodes"]:
        if re.match("SLAB|BUILDINGELEMENTPROXY", nd["name"]):
            p = gb["meshes"][nd["mesh"]]["primitives"][0]
            V = arr(gb, bb, p["attributes"]["POSITION"])
            T = np.c_[V[:, 0], -V[:, 2], V[:, 1]][arr(gb, bb, p["indices"]).reshape(-1, 3)]
            for t in T[abs(T[:, :, 2] - low).max(1) < 0.12]:
                q = shapely.Polygon(t[:, :2])
                if q.area > 1.0:
                    fl.append(q)
    U = unary_union(fl).buffer(-0.02)
    print("%s: footprint %.0f m2" % (key, U.area))
    shapely.prepare(U)
    g, bd = read(os.path.join(IFC, key + "_site.glb"))
    lane = []
    for nd in g["nodes"]:
        if not nd["name"].startswith("SITE-Terrain") or re.search("water", nd["name"], re.I):
            continue
        p = g["meshes"][nd["mesh"]]["primitives"][0]
        V, N, F = arr(g, bd, p["attributes"]["POSITION"]), arr(g, bd, p["attributes"]["NORMAL"]), arr(g, bd, p["indices"]).reshape(-1, 3)
        P = np.c_[V[:, 0], -V[:, 2], V[:, 1]].astype(float)
        if "cycle path" in nd["name"]:
            lane = lane_edges(P, F)
        T = P[F]
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        up = abs(n[:, 2]) <= 0.2 * (np.linalg.norm(n, axis=1) + 1e-12)
        bx = U.bounds
        near = up & (T[:, :, 2].max(1) > low - ABOVE) & (T[:, :, 2].min(1) < low + 2.5) & (T[:, :, 0].max(1) > bx[0]) & (T[:, :, 0].min(1) < bx[2]) & (T[:, :, 1].max(1) > bx[1]) & (T[:, :, 1].min(1) < bx[3])
        drop, newv, newn, gone = set(), [], [], 0.0
        for i in np.where(near)[0]:
            if not U.intersects(shapely.LineString(np.vstack([T[i][:, :2], T[i][:1, :2]]))):
                continue
            q = []
            cut(T[i], q)
            keep = [t for t in q if t[:, 2].max() <= low - ABOVE or not U.contains(shapely.Point(t[:, 0].mean(), t[:, 1].mean()))]
            if len(keep) == len(q):
                continue
            drop.add(int(i))
            gone += np.linalg.norm(n[i]) / 2 * (1 - len(keep) / len(q))
            for t in keep:
                newv += [(v[0], v[2], -v[1]) for v in t]
                newn += [N[F[i][0]]] * 3
        if not drop:
            continue
        F2 = np.delete(F, sorted(drop), axis=0).astype("<u4")
        if newv:
            F2 = np.vstack([F2, np.arange(len(V), len(V) + len(newv), dtype="<u4").reshape(-1, 3)])
            V, N = np.vstack([V, np.array(newv, "<f4")]), np.vstack([N, np.array(newn, "<f4")])
        p["attributes"]["POSITION"], p["attributes"]["NORMAL"] = put(g, bd, V.astype("<f4"), 5126, "VEC3", 34962), put(g, bd, N.astype("<f4"), 5126, "VEC3", 34962)
        p["indices"] = put(g, bd, F2.reshape(-1).astype("<u4"), 5125, "SCALAR", 34963)
        print("%s %s: %d upright triangles cut inside the footprint, about %.1f m2 (both faces) taken out" % (key, nd["name"], len(drop), gone))
    bd += b"\0" * (-len(bd) % 4)
    g["buffers"][0]["byteLength"] = len(bd)
    j = json.dumps(g, ensure_ascii=False).encode("utf-8")
    j += b" " * (-len(j) % 4)
    dst = os.path.join(IFC, key + "_site_clean.glb")
    with open(dst, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bd)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bd), b"BIN\0") + bytes(bd))
    json.dump(lane, open(os.path.join(IFC, key + "_lane.json"), "w"))
    print("%s: %s written; bike lane edges %d, %.0f m" % (key, dst, len(lane), sum(math.hypot(e[3] - e[0], e[4] - e[1]) for e in lane)))
    if not lane:
        print("FLAG %s: no bike lane edges found" % key)


if __name__ == "__main__":
    for k_ in sys.argv[1:]:
        main(k_)
