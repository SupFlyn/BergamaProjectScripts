# -*- coding: utf-8 -*-
"""Bergama: centre lines of the car bridges of the site file (slabs "Other-ROOF, Bergama bridge stone").  v1, 25 Dec 2026.  python -P -X utf8 bridge_lines_v1.py <site glb name> -> ifc/bridge_lines.json, points x, y (site file), z above sea, width across, every 1 m; only slabs wider than 6 m"""
import json, os, struct, sys
import numpy as np
I = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
f = open(os.path.join(I, sys.argv[1]), "rb"); h = f.read(20); G = json.loads(f.read(struct.unpack("<I", h[12:16])[0])); f.read(8); D = f.read(); OUT = []
def acc(i):
    a = G["accessors"][i]; v = G["bufferViews"][a["bufferView"]]
    return np.frombuffer(D, {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]], a["count"] * {"SCALAR": 1, "VEC3": 3}[a["type"]], v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 1 if a["type"] == "SCALAR" else 3)
for q in G["nodes"]:
    if "mesh" not in q or "Other-ROOF" not in q["name"] or "bridge" not in q["name"].lower():
        continue
    for p in G["meshes"][q["mesh"]]["primitives"]:
        V = acc(p["attributes"]["POSITION"]).astype(float); V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); F = acc(p["indices"]).reshape(-1, 3); w, inv = np.unique(V.round(2), axis=0, return_inverse=True); F = inv.ravel()[F]; g = np.arange(len(w))
        while True:
            m = g[F].min(1); n = g.copy(); [np.minimum.at(n, F[:, k], m) for k in range(3)]
            if (n == g).all(): break
            g = n
        for c in np.unique(g[F[:, 0]]):
            T = w[F[g[F[:, 0]] == c]]; X = T.reshape(-1, 3); m = X[:, :2].mean(0); e = np.linalg.eigh(np.cov((X[:, :2] - m).T))[1][:, 1]; r = np.array([-e[1], e[0]]); a, o = (T[:, :, :2] - m) @ e, (T[:, :, :2] - m) @ r; L = []
            for t in np.arange(a.min() + 1.5, a.max() - 1.5, 1.0):
                P = []
                for i, j in ((0, 1), (1, 2), (2, 0)):
                    k = (a[:, i] - t) * (a[:, j] - t) < 0; s = (t - a[k, i]) / (a[k, j] - a[k, i]); P.append(np.stack([o[k, i] + s * (o[k, j] - o[k, i]), T[k, i, 2] + s * (T[k, j, 2] - T[k, i, 2])], 1))
                P = np.concatenate(P)
                if len(P):
                    d = (P[:, 0].min() + P[:, 0].max()) / 2; top = P[:, 1].max(); L.append([*(m + e * t + r * d).round(3).tolist(), round(float(top), 3), round(float(np.ptp(P[:, 0])), 2)])
            if len(L) > 20:
                W = [q[3] for q in L]; car = np.median(W) > 6; car and OUT.append(dict(yaw=float(np.degrees(np.arctan2(e[1], e[0]))), p=L)); print("car bridge:" if car else "footbridge, left out:", " %d points, first %s last %s, cut width %.2f .. %.2f m (median %.2f), middle survey %.1f / %.1f" % (len(L), L[0][:3], L[-1][:3], min(W), max(W), np.median(W), m[0] + 30300, m[1] + 31800))
json.dump(OUT, open(os.path.join(I, "bridge_lines.json"), "w"))