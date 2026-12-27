# -*- coding: utf-8 -*-
"""Bergama: one chair out of cached/bergama_ue5/study/chairs_round.glb (the left of the two, x under 15.25) as chair_one_round.glb.  v1, 25 Dec 2026.  Normals and shape unchanged."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_ue5_library_shelves_v1 as L
D = os.path.join(L.B, *(("Assets",) if os.path.isdir(os.path.join(L.B, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "study")
g, bb = L.read(os.path.join(D, "chairs_round.glb"))
n = 0
for m in g["meshes"]:
    for q in m["primitives"]:
        P, ac = L.arr(g, bb, q["attributes"]["POSITION"]), g["accessors"][q["indices"]]
        t = L.arr(g, bb, q["indices"]).dtype
        F = L.arr(g, bb, q["indices"]).reshape(-1, 3)
        F = F[(P[F][:, :, 0] < 15.25).all(1)].astype(t)
        # keep only the used points, so that the box of the mesh is that of one chair
        u, inv = np.unique(F, return_inverse=True)
        for k, i in q["attributes"].items():
            a = g["accessors"][i]
            X = L.arr(g, bb, i)[u].copy()
            o = g["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
            bb[o:o + X.nbytes] = X.tobytes()
            a["count"] = len(X)
            if k == "POSITION":
                a["min"], a["max"] = X.min(0).tolist(), X.max(0).tolist()
        F = inv.reshape(-1).astype(t)
        o = g["bufferViews"][ac["bufferView"]].get("byteOffset", 0) + ac.get("byteOffset", 0)
        bb[o:o + F.nbytes] = F.tobytes()
        ac["count"] = int(F.size)
        ac.pop("min", None), ac.pop("max", None)
        n += F.size // 3
L.write(os.path.join(D, "chair_one_round.glb"), g, bb)
print("one chair: %d triangles" % n)
