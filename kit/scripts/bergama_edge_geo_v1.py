# -*- coding: utf-8 -*-
"""geometry helpers of the edge blocks (run with cached/edge_blocks/venv): bodies -> triangles -> closed solids -> cut by the block"""
import collections, math, os, pickle
import numpy as np
import mapbox_earcut as earcut
import manifold3d as m3

WORK = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Assets",) if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Assets", "cached", "edge_blocks")) else ()), "cached", "edge_blocks")
OX, OY = 30300.0, 31800.0


def load(key):
    """elements of one dump, vertices as survey coordinates"""
    fp = os.path.join(WORK, "geo_%s.pkl" % key)
    d = pickle.load(open(fp, "rb"))
    for r in d["el"]:
        b = r["box"]
        r["box"] = [b[0] + OX, b[1] + OY, b[2], b[3] + OX, b[4] + OY, b[5]]
        r["src"] = key
    for r in d["plants"]:
        o = r["origin"]
        r["at"] = (o["x"] + OX, o["y"] + OY, o["z"])
        r["src"] = key
    return d


def near(d, x, y, r):
    return [e for e in d["el"] if e["box"][3] > x - r and e["box"][0] < x + r and e["box"][4] > y - r and e["box"][1] < y + r]


def tri_body(b, S):
    """(vertices survey, triangles, surface name per triangle)"""
    V = np.array([(v["x"] + OX, v["y"] + OY, v["z"]) for v in b["vertices"]], float)
    T, N = [], []
    for p in b.get("polygons") or b.get("faces"):
        rings = [p["vertexIds"]] + [h["vertexIds"] for h in p.get("holes") or []]
        sid = p.get("surfaceId") or {}
        sid = sid.get("attributeId", sid)
        nm = S.get((sid.get("guid") or "").upper(), "") if sid else ""
        if len(rings) == 1 and len(rings[0]) == 3:
            T.append(tuple(rings[0]))
            N.append(nm)
            continue
        P = V[rings[0]]
        Q = np.roll(P, -1, 0)
        n = np.array([((P[:, 1] - Q[:, 1]) * (P[:, 2] + Q[:, 2])).sum(), ((P[:, 2] - Q[:, 2]) * (P[:, 0] + Q[:, 0])).sum(), ((P[:, 0] - Q[:, 0]) * (P[:, 1] + Q[:, 1])).sum()])
        l = np.linalg.norm(n)
        if l < 1e-10:
            continue
        n /= l
        k = int(np.argmax(abs(n)))
        ax = [(1, 2), (2, 0), (0, 1)][k]
        idx = [i for r in rings for i in r]
        two = V[idx][:, ax]
        ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
        t = earcut.triangulate_float64(two - two.mean(0), ends).reshape(-1, 3)
        for a, c, e in t:
            i, j, q = idx[a], idx[c], idx[e]
            w = np.cross(V[j] - V[i], V[q] - V[i])
            if w[k] * n[k] < 0:
                j, q = q, j
            T.append((i, j, q))
            N.append(nm)
    return V, np.array(T, int).reshape(-1, 3), N


def tris(e, S):
    """all bodies of one element"""
    if "tri" not in e:
        e["tri"] = [tri_body(b, S) for b in e["bodies"]]
    return e["tri"]


def raster(items, x0, y0, n, st, skip_down=True):
    """top height per cell and the item index there (cells: centre x0 + (i + .5) * st). items = [(V, T)]"""
    Z = np.full((n, n), -1e9)
    K = np.full((n, n), -1, int)
    for k, (V, T) in enumerate(items):
        if not len(T):
            continue
        A = V[T]
        lo, hi = A.min(1), A.max(1)
        ok = (hi[:, 0] > x0) & (lo[:, 0] < x0 + n * st) & (hi[:, 1] > y0) & (lo[:, 1] < y0 + n * st)
        A = A[ok]
        I0, I1 = (np.clip(np.trunc((A[:, :, c].min(1) - o) / st - .5), 0, None).astype(int) for c, o in ((0, x0), (1, y0)))      # small triangles all at once, the rest one by one
        M0, M1 = (np.minimum(n - 1, np.trunc((A[:, :, c].max(1) - o) / st + .5).astype(int)) for c, o in ((0, x0), (1, y0)))
        few = (M0 - I0 < 12) & (M1 - I1 < 12)
        a_, b_, c_ = (A[few][:, q] for q in range(3))
        det = (b_[:, 0] - a_[:, 0]) * (c_[:, 1] - a_[:, 1]) - (c_[:, 0] - a_[:, 0]) * (b_[:, 1] - a_[:, 1])
        for di in range(int((M0 - I0)[few].max(initial=-1)) + 1):
            for dj in range(int((M1 - I1)[few].max(initial=-1)) + 1):
                i, j = I0[few] + di, I1[few] + dj
                g = np.flatnonzero((i <= M0[few]) & (j <= M1[few]) & (abs(det) >= 1e-9))
                X, Y, D = x0 + (i[g] + .5) * st - a_[g, 0], y0 + (j[g] + .5) * st - a_[g, 1], det[g]
                p, q = b_[g] - a_[g], c_[g] - a_[g]
                u, v = (X * q[:, 1] - q[:, 0] * Y) / D, (p[:, 0] * Y - X * p[:, 1]) / D
                m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
                i, j, z = i[g][m], j[g][m], (a_[g, 2] + u * p[:, 2] + v * q[:, 2])[m]
                old = Z[i, j]
                np.maximum.at(Z, (i, j), z)
                up = Z[i, j] > old
                K[i[up], j[up]] = k
        for t in A[~few]:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
            det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(det) < 1e-9:
                continue
            i0, i1 = max(0, int((min(ax, bx, cx) - x0) / st - .5)), min(n - 1, int((max(ax, bx, cx) - x0) / st + .5))
            j0, j1 = max(0, int((min(ay, by, cy) - y0) / st - .5)), min(n - 1, int((max(ay, by, cy) - y0) / st + .5))
            if i1 < i0 or j1 < j0:
                continue
            X, Y = np.meshgrid(x0 + (np.arange(i0, i1 + 1) + .5) * st, y0 + (np.arange(j0, j1 + 1) + .5) * st, indexing="ij")
            u = ((X - ax) * (cy - ay) - (cx - ax) * (Y - ay)) / det
            v = ((bx - ax) * (Y - ay) - (X - ax) * (by - ay)) / det
            z = az + u * (bz - az) + v * (cz - az)
            m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (z > Z[i0:i1 + 1, j0:j1 + 1])
            Z[i0:i1 + 1, j0:j1 + 1][m] = z[m]
            K[i0:i1 + 1, j0:j1 + 1][m] = k
    return Z, K


def solid(V, T, names, table):
    """manifold of one closed body in local coordinates, or None. table: list of surface names, face_id = index into it"""
    if len(T) < 4:
        return None
    key = np.round(V, 4)
    U, inv = np.unique(key, axis=0, return_inverse=True)
    inv = np.asarray(inv).reshape(-1)
    t = inv[T]
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    t = t[ok]
    ids = np.array([table.setdefault(n, len(table)) for n, k in zip(names, ok) if k], np.uint32)
    o = m3.Manifold(m3.Mesh64(vert_properties=U.astype(np.float64), tri_verts=t.astype(np.uint64), face_id=ids.astype(np.uint64)))
    if o.status() != m3.Error.NoError or o.is_empty():
        return None
    return o


def clip_soup(V, T, names, planes):
    """open surfaces: every triangle cut by the planes (n, d): keep n.p <= d"""
    P = [(V[t], n) for t, n in zip(T, names)]
    for nn, d in planes:
        out = []
        for p, nm in P:
            s = p @ nn - d
            if (s <= 1e-9).all():
                out.append((p, nm))
                continue
            if (s >= -1e-9).all():
                continue
            q = []
            for i in range(len(p)):
                a, b, sa, sb = p[i], p[(i + 1) % len(p)], s[i], s[(i + 1) % len(p)]
                if sa <= 0:
                    q.append(a)
                if (sa < 0) != (sb < 0) and sa != sb:
                    q.append(a + (b - a) * (sa / (sa - sb)))
            if len(q) >= 3:
                out.append((np.array(q), nm))
        P = out
    vs, ts, ns = [], [], []
    for p, nm in P:
        k = len(vs)
        vs.extend(p)
        for i in range(1, len(p) - 1):
            ts.append((k, k + i, k + i + 1))
            ns.append(nm)
    return np.array(vs).reshape(-1, 3), np.array(ts, int).reshape(-1, 3), ns