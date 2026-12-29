# -*- coding: utf-8 -*-
"""bergama_heritage_mesh_v1.py (24 Dec 2026): the heritage buildings as triangles, without Archicad.
Reads the same shapes that bergama_heritage_v6b.py and bergama_kizil_avlu_3d_v1_2.py write for Archicad (their GDL text), so a drawing
made in the cloud shows the same building as the site files.
  import bergama_heritage_mesh_v1 as HM;  HM.building("ULU") -> [(triangles (n, 3, 3), surface key)]   x, y in survey m, z over the building's own floor
Buildings: ULU Ulu Cami, K4 Ulucami Koprusu, K3 Tabak Koprusu, TAB Tabaklar Hamami, HHH Haci Hekim Hamami, KIZ Kizil Avlu (z over its datum 65.30 m).
Works when `python bergama_heritage_mesh_v1.py` lists every building with its size and no FLAG."""
import math, os, re, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_heritage_v6b as H

KEY = {n: k for k, (n, _) in H.SURF.items()}
NUM = re.compile(r"-?\d+\.?\d*")


def _rot(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    m = np.eye(4)
    if axis == "X":
        m[1:3, 1:3] = [[c, -s], [s, c]]
    else:
        m[:2, :2] = [[c, -s], [s, c]]
    return m


def _prism(rows, h):
    from mapbox_earcut import triangulate_float64
    rings, cur = [], []
    for x, y, c in rows:
        if c == -1:
            rings.append(cur)
            cur = []
        else:
            cur.append((x, y))
    if cur:
        rings.append(cur)
    p = np.array([q for r in rings for q in r], float)
    f = triangulate_float64(p, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3)
    lo, hi = np.c_[p, np.zeros(len(p))], np.c_[p, np.full(len(p), h)]
    out = [lo[f][:, ::-1], hi[f]]
    for r in rings:
        a = np.array(r, float)
        b = np.roll(a, -1, 0)
        z0, z1 = np.zeros((len(a), 1)), np.full((len(a), 1), h)
        A, B, C, D = np.c_[a, z0], np.c_[b, z0], np.c_[b, z1], np.c_[a, z1]
        out += [np.stack([A, B, C], 1), np.stack([A, C, D], 1)]
    return np.concatenate(out)


def _cone(h, r0, r1, n):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    a = np.c_[r0 * np.cos(t), r0 * np.sin(t), np.zeros(n)]
    b = np.c_[r1 * np.cos(t), r1 * np.sin(t), np.full(n, h)]
    A, B = np.roll(a, -1, 0), np.roll(b, -1, 0)
    c0, c1 = np.tile((0, 0, 0), (n, 1)), np.tile((0, 0, h), (n, 1))
    return np.concatenate([np.stack([a, A, B], 1), np.stack([a, B, b], 1), np.stack([c0, A, a], 1), np.stack([c1, b, B], 1)])


def mesh(g):
    """GDL text of one building -> {surface key: triangles}"""
    M, mat, seg, out = [np.eye(4)], None, 24, {}

    def add(t):
        q = np.asarray(t, float).reshape(-1, 3)
        out.setdefault(mat, []).append((np.c_[q, np.ones(len(q))] @ M[-1].T)[:, :3].reshape(-1, 3, 3))
    for s in g.s:
        w = s.split(None, 1)[0]
        v = [float(x) for x in NUM.findall(s.split(None, 1)[1])] if w not in ("MATERIAL",) else []
        if w == "MATERIAL":
            mat = KEY[s.split('"')[1]]
        elif w in ("ADD", "ADDX", "ADDY", "ADDZ"):
            m = np.eye(4)
            m[:3, 3] = v if w == "ADD" else [v[0] if w[-1] == c else 0 for c in "XYZ"]
            M.append(M[-1] @ m)
        elif w in ("ROTX", "ROTZ"):
            M.append(M[-1] @ _rot(w[-1], v[0]))
        elif w == "DEL":
            del M[-int(v[0]):]
        elif w == "RESOL":
            seg = int(v[0])
        elif w == "PRISM_":
            add(_prism([v[i:i + 3] for i in range(2, len(v), 3)], v[1]))
        elif w == "CONE":
            add(_cone(v[0], v[1], v[2], seg))
        elif w == "PLANE":
            add([[v[1:4], v[4:7], v[7:10]]])
        elif w == "PLANE_":
            add([[v[1:4], v[5:8], v[9:12]]])
        else:
            print("FLAG unknown command", w)
    if len(M) != 1:
        print("FLAG moves left open:", len(M) - 1)
    return [(np.concatenate(t) + (g.o[0], g.o[1], 0), k) for k, t in out.items()]


def building(key, houses=()):
    """houses = outlines of present-day houses in Archicad m: the precinct walls of the Kizil Avlu stop there"""
    if key != "KIZ":
        return mesh(H.BUILD[key]()[0])
    import bergama_kizil_avlu_3d_v1_2 as A

    class Flat(object):                                           # the site's ground points are only on the laptop
        def at(self, px):
            return 0.0

        def house(self, ring):
            q = [A.K.model(p) for p in ring]
            q += [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(q, q[1:] + q[:1])]
            return any(H._in(p, c) for c in houses for p in q)
    gr = Flat()
    return sum([mesh(g) for g in (A.hall(), A.towers(), A.courts(gr), A.precinct(gr))], [])


if __name__ == "__main__":
    for k in ("ULU", "K4", "K3", "TAB", "HHH", "KIZ"):
        p = building(k)
        q = np.concatenate([t.reshape(-1, 3) for t, _ in p])
        print("%s: %d triangles, x %.1f to %.1f, y %.1f to %.1f, z %.2f to %.2f, surfaces %s" % (
            k, sum(len(t) for t, _ in p), *[v for i in range(3) for v in (q[:, i].min(), q[:, i].max())], " ".join(sorted(s for _, s in p))))
