# -*- coding: utf-8 -*-
"""Bergama: small turned and rounded parts for the table sets of the renders.  v1, 25 Dec 2026.  Run: python -P -X utf8 make_table_set.py
Writes cached/bergama_ue5/table_set/table_set.glb: shaker (glass, filling, cap), tumbler, bottle (glass, filling, pourer), napkin holder, napkin, seat cushion (1 m cube size, scaled in Unreal).
Sizes are drawing choices (usual tableware), additions of the renders, not in Archicad."""
import json, math, os, struct
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "table_set")


def lathe(P, n=48, crease=50.0):
    """profile (r, z) from the middle of the underside outwards, up and back to the middle -> triangles, normals"""
    P = np.array([p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > 1e-6], float)
    d = np.diff(P, axis=0)
    N = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
    T, NN = [], []
    A = np.linspace(0, 2 * math.pi, n + 1)
    for i in range(len(d)):
        a = N[i] + N[i - 1] if i and N[i] @ N[i - 1] > math.cos(math.radians(crease)) else N[i]
        b = N[i] + N[i + 1] if i + 1 < len(d) and N[i] @ N[i + 1] > math.cos(math.radians(crease)) else N[i]
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        q = lambda p, w: (p[0] * math.cos(w), p[0] * math.sin(w), p[1])
        for u, v in zip(A[:-1], A[1:]):
            c = [q(P[i], u), q(P[i], v), q(P[i + 1], v), q(P[i + 1], u)]
            m = [q(a, u), q(a, v), q(b, v), q(b, u)]
            for k in ((0, 1, 2), (0, 2, 3)):
                t = [c[j] for j in k]
                if np.linalg.norm(np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))) > 1e-12:
                    T.append(t)
                    NN.append([m[j] for j in k])
    return np.array(T), np.array(NN)


def arc(cx, cz, r, a0, a1, n=5):
    return [(cx + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def plate(w, h, t, r, y=0.0, z=0.0):
    """upright plate w x h, thickness t along y, corners rounded with r"""
    C = [(sx * (w / 2 - r) + r * math.cos(math.radians(a)), z + h / 2 + sz * (h / 2 - r) + r * math.sin(math.radians(a)))
         for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.linspace(a0, a0 + 90, 7)]
    T, N, m = [], [], (0.0, z + h / 2)
    for s in (-1, 1):
        for p, q in zip(C, C[1:] + C[:1]):
            T.append([(m[0], y + s * t / 2, m[1]), (p[0], y + s * t / 2, p[1]), (q[0], y + s * t / 2, q[1])])
            N.append([(0, s, 0)] * 3)
    for p, q in zip(C, C[1:] + C[:1]):
        n = np.array((q[1] - p[1], 0, p[0] - q[0]))
        if np.linalg.norm(n) < 1e-9:
            continue
        n = tuple(n / np.linalg.norm(n))
        a, b, c, d = (p[0], y - t / 2, p[1]), (q[0], y - t / 2, q[1]), (q[0], y + t / 2, q[1]), (p[0], y + t / 2, p[1])
        T += [[a, b, c], [a, c, d]]
        N += [[n] * 3] * 2
    return np.array(T, float), np.array(N, float)


def cushion(nu=64, nv=32):
    """soft square cushion in a box of 1 x 1 x 1 m round its middle"""
    f = lambda c, e: np.sign(c) * np.abs(c) ** e
    U, V = np.linspace(-math.pi, math.pi, nu + 1), np.linspace(-math.pi / 2, math.pi / 2, nv + 1)
    P = np.array([[(0.5 * f(math.cos(v), 0.55) * f(math.cos(u), 0.28), 0.5 * f(math.cos(v), 0.55) * f(math.sin(u), 0.28), 0.5 * f(math.sin(v), 0.75)) for u in U] for v in V], float)
    T = [t for i in range(nv) for j in range(nu) for t in ((P[i, j], P[i, j + 1], P[i + 1, j + 1]), (P[i, j], P[i + 1, j + 1], P[i + 1, j]))]
    T = np.array([t for t in T if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-12])
    G = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    S = {}
    for t, g in zip(T, G):
        for p in t:
            k = tuple(np.round(p, 5))
            S[k] = S.get(k, 0) + g
    N = np.array([[S[tuple(np.round(p, 5))] for p in t] for t in T])
    return T, N / np.maximum(np.linalg.norm(N, axis=2), 1e-15)[..., None]


def join(*L):
    return np.concatenate([q[0] for q in L]), np.concatenate([q[1] for q in L])


PARTS = {
    "shaker_glass": lathe([(0, 0), (0.0165, 0)] + arc(0.0165, 0.0025, 0.0025, -90, 0) + [(0.0168, 0.056), (0, 0.056)]),
    "shaker_fill": lathe([(0, 0.004), (0.0160, 0.004), (0.0150, 0.040), (0, 0.042)]),
    "shaker_cap": lathe([(0, 0.0545), (0.0180, 0.0545)] + arc(0.0175, 0.0555, 0.0007, -45, 0) + [(0.0180, 0.0635)] + arc(0.0095, 0.0635, 0.0085, 0, 90, 9) + [(0, 0.0722)]),
    "tumbler": lathe([(0, 0), (0.0285, 0)] + arc(0.0285, 0.003, 0.003, -90, 0) + [(0.0360, 0.0944)] + arc(0.0350, 0.0946, 0.0010, 0, 180, 7) + [(0.0296, 0.010), (0.0270, 0.0080), (0, 0.0080)]),
    "bottle_glass": lathe([(0, 0), (0.0225, 0)] + arc(0.0225, 0.003, 0.003, -90, 0) + [(0.0255, 0.110)] + arc(0.0135, 0.110, 0.0120, 0, 60, 7) + [(0.0125, 0.132), (0.0105, 0.142), (0.0100, 0.166)] + arc(0.0100, 0.1685, 0.0025, -90, 90, 7) + [(0, 0.171)]),
    "bottle_fill": lathe([(0, 0.005), (0.0232, 0.005), (0.0232, 0.088), (0, 0.088)]),
    "bottle_pourer": lathe([(0, 0.1705), (0.0095, 0.1705), (0.0095, 0.176), (0.0065, 0.180), (0.0036, 0.203), (0.0036, 0.205), (0, 0.205)]),
    "napkin_holder": join(plate(0.130, 0.085, 0.0022, 0.012, -0.024, 0.0), plate(0.130, 0.085, 0.0022, 0.012, 0.024, 0.0), plate(0.118, 0.0024, 0.0480, 0.0010, 0.0, 0.0)),
    "napkin": plate(0.122, 0.118, 0.0016, 0.004),
    "cushion": cushion(),
}
os.makedirs(OUT, exist_ok=True)
buf, g = bytearray(), {"asset": {"version": "2.0", "generator": "make_table_set v1"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [{}],
                       "materials": [{"name": "plain", "pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.8, 0.8, 1], "metallicFactor": 0, "roughnessFactor": 0.5}}]}


def add(a, kind, comp):
    g["bufferViews"].append({"buffer": 0, "byteOffset": len(buf), "byteLength": a.nbytes})
    q = {"bufferView": len(g["bufferViews"]) - 1, "componentType": comp, "count": len(a), "type": kind}
    if kind == "VEC3":
        q.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    g["accessors"].append(q)
    buf.extend(a.tobytes())
    buf.extend(b"\0" * (-len(buf) % 4))
    return len(g["accessors"]) - 1


for name, (T, N) in PARTS.items():
    fl = np.einsum("ij,ij->i", np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), N.sum(1)) < 0
    T[fl], N[fl] = T[fl][:, ::-1], N[fl][:, ::-1]
    up = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).reshape(-1, 3).astype("<f4")
    V = up(T)
    uv = np.stack([T[..., 0] + T[..., 1], T[..., 2]], -1).reshape(-1, 2).astype("<f4")
    g["meshes"].append({"name": name, "primitives": [{"attributes": {"POSITION": add(V, "VEC3", 5126), "NORMAL": add(up(N), "VEC3", 5126), "TEXCOORD_0": add(uv, "VEC2", 5126)}, "indices": add(np.arange(len(V)).astype("<u4"), "SCALAR", 5125), "material": 0}]})
    g["nodes"].append({"name": name, "mesh": len(g["meshes"]) - 1})
    g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
    print("%-14s %5d triangles, %.1f x %.1f x %.1f cm" % ((name, len(T)) + tuple((T.reshape(-1, 3).max(0) - T.reshape(-1, 3).min(0)) * 100)))
g["buffers"][0]["byteLength"] = len(buf)
j = json.dumps(g).encode()
j += b" " * (-len(j) % 4)
with open(os.path.join(OUT, "table_set.glb"), "wb") as f:
    f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(buf)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0") + buf)