# -*- coding: utf-8 -*-
"""Bergama: four rough river stones, about 1 m wide, for the water line of the renders (own shapes, additions, not in Archicad) -> cached/bergama_ue5/stones/stones.glb"""
import json, math, os, struct
import numpy as np
OUT = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Assets",) if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "stones")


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


os.makedirs(OUT, exist_ok=True)
buf, g = bytearray(), {"asset": {"version": "2.0", "generator": "make_stones v1"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [{}], "materials": [{"name": "plain"}]}


def add(a, kind, comp):
    g["bufferViews"].append({"buffer": 0, "byteOffset": len(buf), "byteLength": a.nbytes})
    q = {"bufferView": len(g["bufferViews"]) - 1, "componentType": comp, "count": len(a), "type": kind}
    if kind == "VEC3":
        q.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    g["accessors"].append(q)
    buf.extend(a.tobytes())
    return len(g["accessors"]) - 1


for s in range(4):
    rnd = np.random.default_rng(20 + s)
    V, F = ico(3)
    V = V.copy()
    for _ in range(16):                                  # worn planes
        c = rnd.normal(size=3)
        c /= np.linalg.norm(c)
        V -= np.maximum(V @ c - rnd.uniform(0.62, 0.92), 0)[:, None] * c
    for f, h in ((2.2, 0.060), (5.5, 0.030), (12.0, 0.016)):      # hollows and grain
        V *= (1 + h * np.sin(V @ rnd.normal(size=3) * f + rnd.uniform(0, 6)) * np.sin(V @ rnd.normal(size=3) * f + rnd.uniform(0, 6)))[:, None]
    V = V * [0.55, 0.42, 0.34]
    X = V[F]
    n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
    v = np.zeros_like(V)
    for k in range(3):
        np.add.at(v, F[:, k], n)
    n = 0.6 * (n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None])[:, None] + 0.4 * (v / np.maximum(np.linalg.norm(v, axis=1), 1e-12)[:, None])[F]
    n = n / np.maximum(np.linalg.norm(n, axis=2), 1e-12)[..., None]
    up = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).reshape(-1, 3).astype("<f4")
    g["meshes"].append({"name": "river_stone_%d" % s, "primitives": [{"attributes": {"POSITION": add(up(X), "VEC3", 5126), "NORMAL": add(up(n), "VEC3", 5126)}, "indices": add(np.arange(len(F) * 3).astype("<u4"), "SCALAR", 5125), "material": 0}]})
    g["nodes"].append({"name": "river_stone_%d" % s, "mesh": s})
    g["scenes"][0]["nodes"].append(s)
g["buffers"][0]["byteLength"] = len(buf)
j = json.dumps(g).encode()
j += b" " * (-len(j) % 4)
with open(os.path.join(OUT, "stones.glb"), "wb") as f:
    f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(buf)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0") + buf)
print("stones.glb:", len(buf), "bytes")
