# -*- coding: utf-8 -*-
"""Bergama: table and chairs of the study corner with REAL rounded edges.  v1, 25 Dec 2026.  Normal Python (numpy, scipy, trimesh).
Every convex board or leg is pulled in by R and rolled round with a ball of R (rounded edge in the mesh, not in the material); the edge band of the round table is turned again with rounded corners.
R 2.5 mm = drawing choice.  In: cached/bergama_ue5/study/table, table_top, chairs .glb  Out: the same names + _round"""
import os
import numpy as np
import trimesh
from scipy.spatial import HalfspaceIntersection, ConvexHull
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "study")
R = 0.0025


def ball():
    """directions: 6 rows of 24 and the poles"""
    P = [(0, 0, 1), (0, 0, -1)]
    for t in np.radians(np.arange(-75, 90, 15)):
        for a in np.radians(np.arange(0, 360, 15)):
            P.append((np.cos(t) * np.cos(a), np.cos(t) * np.sin(a), np.sin(t)))
    return np.array(P)


def rounded(m):
    h = ConvexHull(m.vertices)
    eq = np.unique(h.equations.round(6), axis=0)
    n = eq[:, :3]
    c = m.vertices.mean(0)
    core = HalfspaceIntersection(np.column_stack([n, eq[:, 3] + R]), c).intersections
    core = np.unique(core.round(6), axis=0)
    dirs = np.vstack([n, ball()])
    P = (core[:, None, :] + R * dirs[None]).reshape(-1, 3)
    N = np.tile(dirs, (len(core), 1))
    q = ConvexHull(P)
    f = q.simplices.copy()
    a, b, d = P[f[:, 0]], P[f[:, 1]], P[f[:, 2]]
    flip = np.einsum("ij,ij->i", np.cross(b - a, d - a), q.equations[:, :3]) < 0
    f[flip] = f[flip][:, ::-1]
    used, r = np.unique(f, return_inverse=True)
    return P[used], N[used], r.reshape(-1, 3)


def ring(m):
    """glTF axes: y up"""
    lo, hi = m.bounds
    cx, cz, ro = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2, (hi[0] - lo[0] + hi[2] - lo[2]) / 4
    ri = np.hypot(m.vertices[:, 0] - cx, m.vertices[:, 2] - cz).min()
    y0, y1 = lo[1], hi[1]
    pr = [(ri, y1, 0, 1)]
    pr += [(ro - R + R * np.sin(t), y1 - R + R * np.cos(t), np.sin(t), np.cos(t)) for t in np.radians(np.arange(0, 91, 15))]
    pr += [(ro - R + R * np.cos(t), y0 + R - R * np.sin(t), np.cos(t), -np.sin(t)) for t in np.radians(np.arange(0, 91, 15))]
    pr += [(ri, y0, 0, -1)]
    K, L = 192, len(pr)
    a = np.linspace(0, 2 * np.pi, K, endpoint=False)
    V = np.array([(cx + p[0] * np.cos(t), p[1], cz + p[0] * np.sin(t)) for t in a for p in pr])
    N = np.array([(p[2] * np.cos(t), p[3], p[2] * np.sin(t)) for t in a for p in pr])
    F = []
    for i in range(K):
        for j in range(L - 1):
            q, r = i * L + j, ((i + 1) % K) * L + j
            F += [(q, r, r + 1), (q, r + 1, q + 1)]
    F = np.array(F)
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    bad = np.einsum("ij,ij->i", g, N[F].mean(1)) < 0
    F[bad] = F[bad][:, ::-1]
    return V, N, F


for name in ("table", "table_top", "chairs"):
    m = trimesh.load(os.path.join(D, name + ".glb"), force="mesh")
    m.merge_vertices(merge_norm=True, merge_tex=True)
    G, note = {}, []
    for c in m.split(only_watertight=False):
        full = c.convex_hull.volume
        if name == "table_top":
            v, k, f = ring(c)
        else:
            if abs(full - c.volume) > 0.03 * full:
                note.append("%s filled up by %.0f %%" % (c.extents.round(3).tolist(), 100 * (full / c.volume - 1)))
            v, k, f = rounded(c)
        G.setdefault("up" if c.extents[1] > c.extents[[0, 2]].max() else "along", []).append((v, k, f, c.bounds.mean(0)[0]))      # legs and posts | boards and rails: the grain differs
    sets = [(name, G)] + ([("chair_one", {q: [p for p in w if p[3] < 15.25] for q, w in G.items()}), ("chair_two", {q: [p for p in w if p[3] >= 15.25] for q, w in G.items()})] if name == "chairs" else [])
    for out, H in sets:
        for q, w in H.items():
            at = np.cumsum([0] + [len(p[0]) for p in w])
            o = trimesh.Trimesh(np.concatenate([p[0] for p in w]), np.concatenate([p[2] + i for p, i in zip(w, at)]), vertex_normals=np.concatenate([p[1] for p in w]), process=False)
            s, nm = trimesh.Scene(), "%s_round_%s" % (out, q)
            s.add_geometry(o, node_name=nm, geom_name=nm)
            s.export(os.path.join(D, nm + ".glb"), include_normals=True)
            print("%s: %d parts, %d triangles, bounds %s (source %s) %s" % (nm, len(w), len(o.faces), o.bounds.round(4).tolist(), m.bounds.round(4).tolist(), note))
