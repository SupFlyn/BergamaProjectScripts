# -*- coding: utf-8 -*-
"""Bergama Group 6: UE5 EXTRAS v2 (24 Dec 2026): prepares data that bergama_ue5_render_v1_73.py reads. No Archicad, no Unreal.

1. reeds:    plants_aras/reed/reed_plants_pack.glb -> reeds.glb (5 single reeds, foot at the zero point) + two 2k colour maps
2. railings: ifc/n6v115b.glb: glass walls 0.9 - 1.2 m high = balustrades: their axis lines go to ifc/n6v115b_rail.json and their triangles leave
             the building mesh (the untouched model stays beside it as n6v115b_full.glb); the render script draws them as real glass railings
3. shelves:  boards of the drawn shelves in ifc/hub.glb -> ifc/hub_shelf.json (for the book shapes)
v2: bodies are told apart by their closed surface in file order (v1 joined a balustrade with the tall glass wall it touches and missed it)
Run: python -I bergama_ue5_extras_v2.py
"""
import sys
import io, json, math, os, shutil, struct
import numpy as np
from PIL import Image

UEC = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Assets",) if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5")
IFC, REED = os.path.join(UEC, "ifc"), os.path.join(UEC, "plants_aras", "reed")


def read(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[20 + n + 8:])


def write(p, g, bb):
    j = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    j += b" " * (-len(j) % 4)
    bb = bytes(bb) + b"\0" * (-len(bb) % 4)
    with open(p, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(bb)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(bb), 0x004E4942) + bb)


def arr(g, bb, i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    k, t = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]], {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
    o, w = v.get("byteOffset", 0) + a.get("byteOffset", 0), np.dtype(t).itemsize * k
    st = v.get("byteStride", w)
    return np.stack([np.frombuffer(bytes(bb[o + st * q:o + st * q + w]), t) for q in range(a["count"])]) if st != w else np.frombuffer(bytes(bb[o:o + w * a["count"]]), t).reshape(-1, k)


def solids(P, F):
    """connected bodies -> list of face index arrays"""
    u, inv = np.unique(np.round(P, 3), axis=0, return_inverse=True)
    f, p = inv.ravel()[F], list(range(len(u)))

    def root(a):
        while p[a] != a:
            p[a] = p[p[a]]
            a = p[a]
        return a
    for a, b, c in f:
        p[root(b)] = root(a)
        p[root(c)] = root(a)
    r = np.array([root(a) for a in f[:, 0]])
    return [np.nonzero(r == q)[0] for q in np.unique(r)]


def bodies(P, F):
    """v2: faces in file order -> closed bodies: a body ends where every edge so far has been used an even number of times"""
    _u, inv = np.unique(np.round(P, 3), axis=0, return_inverse=True)
    f, out, odd, start = inv.ravel()[F], [], set(), 0
    for i, t in enumerate(f):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            odd ^= {(min(a, b), max(a, b))} if a != b else set()
        if not odd:
            out.append(np.arange(start, i + 1))
            start = i + 1
    return out + ([np.arange(start, len(F))] if start < len(F) else [])


def reeds():
    g, bb = read(os.path.join(REED, "reed_plants_pack.glb"))
    for i, n in ((0, "reed_stem.png"), (2, "reed_leaf.png")):
        v = g["bufferViews"][g["images"][g["textures"][i]["source"]]["bufferView"]]
        im = Image.open(io.BytesIO(bytes(bb[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])))
        im.thumbnail((2048, 2048))
        im.save(os.path.join(REED, n))
        print("texture", n, im.mode, im.size, "mean", np.asarray(im.convert("RGBA"), float).reshape(-1, 4).mean(0).round(1))
    out = {"asset": {"version": "2.0", "generator": "bergama_ue5_extras_v1"}, "scene": 0, "scenes": [{"nodes": list(range(5))}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [],
           "materials": [{"name": "reed_stem", "doubleSided": True}, {"name": "reed_leaf", "doubleSided": True}]}
    buf = bytearray()

    def add(a, kind, comp, target):
        out["bufferViews"].append({"buffer": 0, "byteOffset": len(buf), "byteLength": a.nbytes, "target": target})
        q = {"bufferView": len(out["bufferViews"]) - 1, "componentType": comp, "count": len(a) if kind != "SCALAR" else a.size, "type": kind}
        if kind == "VEC3":
            q.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        out["accessors"].append(q)
        buf.extend(a.tobytes())
        return len(out["accessors"]) - 1
    k = 0
    for nd in g["nodes"]:
        if not nd.get("name", "").startswith("Reed_") or "children" not in nd:
            continue
        s, pr = nd["matrix"][0], []
        for c in nd["children"]:
            for q in g["meshes"][g["nodes"][c]["mesh"]]["primitives"]:
                A = q["attributes"]
                pr.append({"attributes": {"POSITION": add((arr(g, bb, A["POSITION"]) * s).astype("<f4"), "VEC3", 5126, 34962), "NORMAL": add(arr(g, bb, A["NORMAL"]).astype("<f4"), "VEC3", 5126, 34962),
                                          "TEXCOORD_0": add(arr(g, bb, A["TEXCOORD_0"]).astype("<f4"), "VEC2", 5126, 34962)},
                           "indices": add(arr(g, bb, q["indices"]).astype("<u4").ravel(), "SCALAR", 5125, 34963), "material": q["material"]})
        out["meshes"].append({"name": "reed_%d" % k, "primitives": pr})
        out["nodes"].append({"name": "reed_%d" % k, "mesh": k})
        k += 1
    out["buffers"] = [{"byteLength": len(buf)}]
    write(os.path.join(REED, "reeds.glb"), out, buf)
    print("reeds.glb:", k, "reeds")


def axis_lines(poly):
    """axis pieces of a thin wall seen from above: pairs of parallel edges one wall thickness apart -> (x0, y0, x1, y1, thickness)"""
    E, out = [(np.array(a), np.array(b)) for a, b in zip(poly[:-1], poly[1:]) if math.dist(a, b) > 0.02], []
    for i, (a, b) in enumerate(E):
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array([-d[1], d[0]])
        for c, e in E[i + 1:]:
            f = (e - c) / np.linalg.norm(e - c)
            t = float(np.dot(c - a, n))
            if abs(abs(np.dot(d, f)) - 1) > 1e-3 or not 0.02 < abs(t) < 0.16:
                continue
            s0, s1 = max(0.0, min(np.dot(c - a, d), np.dot(e - a, d))), min(np.linalg.norm(b - a), max(np.dot(c - a, d), np.dot(e - a, d)))
            if s1 - s0 > 0.2:
                p, q = a + d * s0 + n * t / 2, a + d * s1 + n * t / 2
                out.append([round(float(v), 3) for v in (*p, *q)] + [round(abs(t), 3)])
    return out


def railings(key):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    src, full = os.path.join(IFC, key + ".glb"), os.path.join(IFC, key + "_full.glb")
    if not os.path.isfile(full):
        shutil.copy2(src, full)
    g, bb = read(full)
    rows, gone = [], 0
    for m in g["meshes"]:
        if not (m["name"].startswith("WALL__") and "glass" in m["name"].lower()):
            continue
        for q in m["primitives"]:
            P, ac = arr(g, bb, q["attributes"]["POSITION"]), g["accessors"][q["indices"]]
            F = arr(g, bb, q["indices"]).reshape(-1, 3)
            X = np.c_[P[:, 0], -P[:, 2], P[:, 1]]           # metres of the building file: x east, y north, z up
            keep = np.ones(len(F), bool)
            for s in bodies(P, F):
                v = X[F[s]].reshape(-1, 3)
                z0, z1 = v[:, 2].min(), v[:, 2].max()
                print("   body %d faces z %.2f..%.2f" % (len(s), z0, z1))
                if not 0.9 < z1 - z0 < 1.2:
                    continue
                T = [Polygon(t[:, :2]) for t in X[F[s]] if np.ptp(t[:, 2]) < 0.002 and abs(t[0, 2] - z1) < 0.002]
                po = unary_union([t.buffer(0.0005, join_style=2) for t in T if t.area > 1e-6]).simplify(0.002)
                L = [r for w in getattr(po, "geoms", [po]) for r in axis_lines(list(w.exterior.coords))]
                if not L:
                    print("FLAG balustrade without an axis line, left as it is: at", v.mean(0).round(2))
                    continue
                keep[s] = False
                gone += len(s)
                rows += [r[:4] + [round(float(z0), 3), round(float(z1), 3), r[4]] for r in L]
            F = F[keep].astype({5125: "<u4", 5123: "<u2"}[ac["componentType"]])
            o = g["bufferViews"][ac["bufferView"]].get("byteOffset", 0) + ac.get("byteOffset", 0)
            bb[o:o + F.nbytes] = F.tobytes()
            ac["count"] = int(F.size)
            ac.pop("min", None)
            ac.pop("max", None)
    write(src, g, bb)
    json.dump({"note": "x0 y0 x1 y1 z0 z1 wall thickness, m, building frame; taken out of the glb of this size", "size": os.path.getsize(src), "rows": rows}, open(os.path.join(IFC, key + "_rail.json"), "w"), indent=0)
    print("railings", key, len(rows), "pieces,", round(sum(math.dist(r[:2], r[2:4]) for r in rows), 1), "m;", gone, "triangles taken out of the wall mesh")
    for r in rows:
        print("  ", r)


def shelves(key):
    g, bb = read(os.path.join(IFC, key + ".glb"))
    B = []
    for m in g["meshes"]:
        if m["name"].startswith("OBJECT__Wood"):
            for q in m["primitives"]:
                P = arr(g, bb, q["attributes"]["POSITION"])
                F, X = arr(g, bb, q["indices"]).reshape(-1, 3), np.c_[P[:, 0], -P[:, 2], P[:, 1]]
                for s in solids(P, F):
                    v = X[F[s]].reshape(-1, 3)
                    a, b = v.min(0), v.max(0)
                    if b[2] - a[2] < 0.05 and (0.22 < min(b[0] - a[0], b[1] - a[1]) < 0.5 or 0.65 < min(b[0] - a[0], b[1] - a[1]) < 0.75) and max(b[0] - a[0], b[1] - a[1]) > 0.55:
                        B.append((a, b))
    out = []
    for a, b in B:
        up = [c[2] - b[2] for c, d in B if abs(c[0] - a[0]) < 0.05 and abs(c[1] - a[1]) < 0.05 and abs(d[0] - b[0]) < 0.05 and abs(d[1] - b[1]) < 0.05 and c[2] > b[2] + 0.1]
        dn = [1 for c, d in B if abs(c[0] - a[0]) < 0.05 and abs(c[1] - a[1]) < 0.05 and d[2] < a[2] - 0.1]
        if (up and min(up) < 0.6) or (dn and not up):       # a board of a stack; the top board carries nothing here
            if up:
                x, y = b[0] - a[0], b[1] - a[1]
                half = [(a[0], a[1], b[0], b[1])]
                if min(x, y) > 0.5:                          # v3: a double shelf, read from both sides: two rows back to back
                    m = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                    half = [(a[0], a[1], b[0], m[1]), (a[0], m[1], b[0], b[1])] if x > y else [(a[0], a[1], m[0], b[1]), (m[0], a[1], b[0], b[1])]
                out += [[round(float(v), 3) for v in h + (b[2], min(up))] for h in half]
    json.dump({"note": "x0 y0 x1 y1 top z, clear height above; m, building frame", "rows": out}, open(os.path.join(IFC, key + "_shelf.json"), "w"), indent=0)
    print("shelves", key, len(out), "boards with a clear space above, from", len(B), "flat boards")
    for r in out[:8]:
        print("  ", r)


if "shelves" in sys.argv[1:]:                                # v3: "python bergama_ue5_extras_v3.py shelves" = the shelves only, no model file is touched
    shelves("hub")
else:
    reeds()
    railings("n6v115b")
    shelves("hub")
