# -*- coding: utf-8 -*-
"""Bergama: the scene of a node view (N1 to N6, people views of 27 Dec 2026) -> one small file for the render in Octane.  v1, 29 Dec 2026.  Plain Python with numpy and fast-simplification, runs beside the project files.
Run     python bergama_node_pack_v1.py <out folder> N1 [N2 ...]
Writes  <out>/node_N1.npz.xz: per surface v = corner points (whole numbers, 2 mm steps from "base"), t = triangles;  plants = kind, x, y, z, height, turn;  names = the kinds
Works when it prints no FLAG line.
Same shapes as in the pictures Aras saw; only the very dense ground, bed and small parts are thinned, the drawn people are left out."""
import glob, gzip, io, json, lzma, math, os, struct, sys
import numpy as np
import fast_simplification as FS
B = "/mnt/project-files/final_review_2026-12-23/node_people_views/build/blocks/"
DIR = {"N1": "N1_wide", "N2": "N2_wide", "N3": "N3_wide", "N4": "N4_v3", "N5": "N5_v2", "N6": "N6_v2"}      # the versions Aras's corrections led to
MOST = {"ground": 90000, "riverbed": 40000, "bank": 60000, "meadow": 40000, "lawn": 60000, "top": 150000, "metal": 110000, "plaster": 60000, "timber": 90000}      # everything else 60,000
STEP = .002
SHORT, OTHER = 26000, 9000                                  # most tufts of short grass, most plants of each other kind


def read(d, part):
    f = B + d + "/" + part + ".glb"
    P = sorted(glob.glob(f + ".gz.part_*"))
    b = open(f, "rb").read() if os.path.exists(f) else gzip.decompress(open(f + ".gz", "rb").read() if os.path.exists(f + ".gz") else b"".join(open(p, "rb").read() for p in P)) if P or os.path.exists(f + ".gz") else b""
    if len(b) < 400:
        return
    n = struct.unpack("<I", b[12:16])[0]
    J, o = json.loads(b[20:20 + n]), 20 + n + 8

    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]
        k, dt = {"SCALAR": 1, "VEC3": 3}[a["type"]], np.dtype({5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]])
        return np.frombuffer(b, dt, a["count"] * k, o + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    for q in J["nodes"]:
        if "mesh" in q:
            if any(k in q for k in ("rotation", "scale", "translation", "matrix")):
                print("FLAG moved object", q["name"])
            for p in J["meshes"][q["mesh"]]["primitives"]:
                v = acc(p["attributes"]["POSITION"])
                yield q["name"], v[:, [0, 2, 1]] * (1, -1, 1) if UP else v, acc(p["indices"]).reshape(-1, 3) if "indices" in p else np.arange(len(v)).reshape(-1, 3)


EARTH = ("ground", "riverbed", "bank", "lawn", "meadow")


def seen(a):
    """triangles of the ground one can see: no undersides, no walls between two pieces of solid ground"""
    n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
    z = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    up, c = z > .2, a.mean(1)
    i = np.clip(((c[:, :2] + 100) * 4).astype(int), 0, 799)  # 25 cm squares
    H = np.full((800, 800), -np.inf)
    np.maximum.at(H, (i[up, 0], i[up, 1]), c[up, 2])
    low = np.min([np.roll(H, (p, q), (0, 1)) for p in (-1, 0, 1) for q in (-1, 0, 1)], 0)
    return up | (np.abs(z) <= .2) & (c[:, 2] > low[i[:, 0], i[:, 1]] - .02)


UP = True                                                   # glTF: y is up
for N in sys.argv[2:]:
    d, S = DIR[N], json.load(open(B + DIR[N] + "/scene.json"))
    G = {}
    for part in ("site", "water", "play"):
        for name, v, t in read(d, part) or ():
            k = name.split("__", 1)[-1].replace("_play", "")
            G.setdefault("water" if name == "water__top" else "water_side" if name == "water__side" else k, []).append((v, t))
    out, n0, n1 = {}, 0, 0
    lo = np.min([v.min(0) for L in G.values() for v, _t in L], 0)
    for k, L in G.items():
        if k in EARTH and sum(len(t) for _v, t in L) > 150000:
            L = [(v, t[seen(v[t])]) for v, t in L]
        i, V, T = 0, [], []
        for v, t in L:
            V.append(v); T.append(t.astype(np.int64) + i); i += len(v)
        q = np.round((np.concatenate(V) - lo) / STEP).astype(np.int64)
        key, inv = np.unique(q[:, 0] << 42 | q[:, 1] << 21 | q[:, 2], return_inverse=True)      # 21 bits each, 4 km at 2 mm
        u = np.stack([key >> 42, key >> 21 & 2 ** 21 - 1, key & 2 ** 21 - 1], 1)
        t = inv.ravel()[np.concatenate(T)]
        t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        n0 += len(t)
        m = MOST.get("top" if k == "water" else k, 60000 if not k.startswith("hex_6B5338") else 200000)
        if len(t) > m * 1.2:
            p, t = FS.simplify((u * STEP).astype(np.float32), t.astype(np.int32), target_count=m, agg=3)
            u = np.round(p / STEP).astype(np.int64)
        n1 += len(t)
        if len(t) > 160000:
            print("  %s %s: still %d triangles" % (N, k, len(t)))
        out[k + "__v"], out[k + "__t"] = np.clip(u, 0, 2 ** 32 - 1).astype(np.uint32), t.astype(np.uint32)
    SP = json.load(open(B + d + "/species.json"))
    rnd, P, kinds = np.random.default_rng(5), [], []
    by = {}
    for p in S["plants"]:
        by.setdefault(p[0], []).append(p)
    for k, L in by.items():
        most = len(L) if k.startswith("tree") else SHORT if k == "kit_short" else OTHER
        for i in rnd.permutation(len(L))[:most]:
            _k, x, y, z, h, turn, _w = L[i]
            name = k.replace("kit_", "")
            if k.startswith("tree"):
                s = min(SP, key=lambda s: math.hypot(s[1] - x, s[2] - y), default=None)
                name = "tree_" + (s[0] if s and math.hypot(s[1] - x, s[2] - y) < 5 else k[5:])
            if name not in kinds:
                kinds.append(name)
            P.append((kinds.index(name), x, y, z, h, turn))
    f, w = os.path.join(sys.argv[1], "node_%s.npz.xz" % N), io.BytesIO()
    np.savez(w, base=lo, step=STEP, sun=S["sun"]["to_sun_local"], plants=np.array(P, np.float32), names=np.array(kinds), rect=np.array(S["rect"]), **out)
    open(f, "wb").write(lzma.compress(w.getvalue()))
    print("%s: %d -> %d triangles, %d surfaces, %d plants %s, %.1f MB" % (N, n0, n1, len(G), len(P), kinds, os.path.getsize(f) / 1e6), lo.round(1).tolist())
