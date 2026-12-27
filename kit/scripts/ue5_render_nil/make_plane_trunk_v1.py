# -*- coding: utf-8 -*-
"""Bergama: thick common trunk for the plane tree (drawing choice; the model's own trunk is a pole at 15 m).  v1, 25 Dec 2026.  Own shape, wears the bark picture of the plane model.  Writes cached/bergama_ue5/trees_real/plane_trunk/plane_trunk.glb (metres, y up)."""
import json, math, os, struct
import numpy as np
H, R0, R1, N, K = 1.50, 0.185, 0.135, 48, 24      # height, half width at 0.35 m and at the top (tree 6.39 m high)
V, U, F = [], [], []
for j in range(K + 1):
    y = -0.12 + (H + 0.12) * j / K
    for i in range(N + 1):
        a = 2 * math.pi * i / N
        r = R0 + (R1 - R0) * max(0.0, (y - 0.35) / (H - 0.35)) + 0.11 * math.exp(-max(y, 0) / 0.16) * (1 + 0.35 * math.cos(5 * a + 0.6))
        r *= 1 + 0.045 * math.sin(3 * a + 1.3 * y) + 0.02 * math.sin(7 * a - 2.1 * y)
        if j == K:
            r *= 0.8
        V.append((r * math.cos(a), y, r * math.sin(a)))
        U.append((2.0 * i / N, 1.0 - y / 1.2))
for j in range(K):
    for i in range(N):
        a, b = j * (N + 1) + i, (j + 1) * (N + 1) + i
        F += [(a, b, a + 1), (a + 1, b, b + 1)]
c = len(V)
V.append((0.0, H + 0.03, 0.0)); U.append((0.5, 0.0))
F += [(K * (N + 1) + i, c, K * (N + 1) + i + 1) for i in range(N)]
V, U, F = np.array(V, "<f4"), np.array(U, "<f4"), np.array(F, "<u4")
n = np.zeros_like(V)
f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
for k in range(3):
    np.add.at(n, F[:, k], f)
s = np.arange(K + 1) * (N + 1)
n[s] = n[s + N] = n[s] + n[s + N]
n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
assert (np.sum(n[:c] * V[:c] * (1, 0, 1), axis=1) > 0).mean() > 0.95, "normals point inwards"
B = [V.tobytes(), n.astype("<f4").tobytes(), U.tobytes(), F.tobytes()]
off = np.cumsum([0] + [len(q) for q in B])
G = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "plane_trunk"}], "materials": [{"name": "trunk"}],
     "meshes": [{"name": "plane_trunk", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}]}], "buffers": [{"byteLength": int(off[-1])}],
     "bufferViews": [{"buffer": 0, "byteOffset": int(off[i]), "byteLength": len(B[i])} for i in range(4)],
     "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(V), "type": "VEC3", "min": V.min(0).tolist(), "max": V.max(0).tolist()}, {"bufferView": 1, "componentType": 5126, "count": len(V), "type": "VEC3"},
                   {"bufferView": 2, "componentType": 5126, "count": len(V), "type": "VEC2"}, {"bufferView": 3, "componentType": 5125, "count": int(F.size), "type": "SCALAR"}]}
j = json.dumps(G).encode()
j += b" " * (-len(j) % 4)
D = b"".join(B)
d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "trees_real", "plane_trunk")
os.makedirs(d, exist_ok=True)
open(os.path.join(d, "plane_trunk.glb"), "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(D)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(D), b"BIN\0") + D)
print("plane trunk: %.2f m high, %.2f m thick at 0.35 m, %.2f m at the top, %d triangles" % (H, 2 * R0, 2 * R1, len(F)))