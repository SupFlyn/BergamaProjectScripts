# -*- coding: utf-8 -*-
"""bergama_node_ground_v1.py (24 Dec 2026): ground levels round the six places, for the small blocks of the concept sheet.
  python bergama_node_ground_v1.py --survey Bergama_Altlik.3dm --course BERGAMA.3dm        writes kit/Data/node_ground_v1.npz
1 levelled points and contour lines of the survey; 2 where the survey has nothing within 12 m (the old town round N2 and N3), the contours
of the course's 3D model, lifted onto the survey levels around them (it lies about 87 m lower and fits the survey only to a few metres:
good for the shape of a hill in a diagram, never for a level). Also the storey numbers written on the houses.
Works when each place lists its points and no FLAG."""
import os, sys

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
HERE = os.path.dirname(os.path.abspath(__file__))
MOVE = np.array((30025.4131, 32284.7501))                             # course model -> survey (README of the course survey folder)
AT = {"N1": (480, 590), "N2": (1190, 745), "N3": (1540, 680), "N4": (2290, 690), "N5": (3650, 870), "N6": (4705, 430)}      # masterplan units, as NODES of the block script
R = 190.0


def verts(g):
    t = type(g).__name__
    p = [g.Point(i) for i in range(g.PointCount)] if t == "PolylineCurve" else [g.PointAtStart, g.PointAtEnd] if t == "LineCurve" else []
    return [(a.X, a.Y, a.Z) for a in p]


def main():
    import rhino3dm
    import bergama_section_zones_v1 as Z
    C = {k: np.array(v) @ Z.M.T + Z.E0 for k, v in AT.items()}
    near = lambda P, r=R: P[np.any([(np.abs(P[:, :2] - c) < r).all(1) for c in C.values()], 0)]
    m = rhino3dm.File3dm.Read(arg("--survey"))
    L = {q.Index: q.Name for q in m.Layers}
    pts, con, st = [], [], []
    for o in m.Objects:
        n, g = L[o.Attributes.LayerIndex], o.Geometry
        if n == "NOKTA_TAKEOMETRI" and hasattr(g, "Location"):
            pts.append((g.Location.X, g.Location.Y, g.Location.Z))
        elif n.startswith("EGRI"):
            con += verts(g)
        elif n == "YAZI_KAT_ADEDI" and hasattr(g, "PlainText") and g.PlainText.strip()[:1].isdigit():
            c = g.GetBoundingBox(False).Center
            st.append((c.X, c.Y, int(g.PlainText.strip()[0])))
    P = np.array(pts)
    P = P[P[:, 2] > 1]
    d, i = cKDTree(P[:, :2]).query(P[:, :2], k=9)
    P = near(P[np.abs(P[:, 2] - np.median(P[i[:, 1:], 2], 1)) < 2.5], 2 * R)      # single points far off their neighbours are misread levels
    Q = np.array(con)
    Q = near(Q[Q[:, 2] > 1], 2 * R)
    S = np.concatenate([P, Q])
    m = rhino3dm.File3dm.Read(arg("--course"))
    L = {q.Index: q.FullPath for q in m.Layers}
    T = np.array(sum([verts(o.Geometry) for o in m.Objects if L[o.Attributes.LayerIndex] == "Terrains"], [])) + (*MOVE, 0)
    T = near(T[T[:, 2] > T[:, 2].min() + .05], 2 * R)                 # its lowest line is the foot of the block, no ground
    f = LinearNDInterpolator(T[:, :2], T[:, 2])
    s = S[::5]
    r = s[:, 2] - f(s[:, :2])
    s, r = s[~np.isnan(r)], r[~np.isnan(r)]
    out = []
    ts = cKDTree(S[:, :2])
    tr = cKDTree(s[:, :2])
    for k, c in C.items():
        g = np.arange(-R, R + 1, 4)
        x, y = np.meshgrid(g + c[0], g + c[1])
        q = np.c_[x.ravel(), y.ravel()]
        q = q[ts.query(q)[0] > 12]
        dd, ii = tr.query(q, k=60)
        w = 1 / np.maximum(dd, 5) ** 1.5
        z = f(q) + (w * r[ii]).sum(1) / w.sum(1)
        q, z = q[~np.isnan(z)], z[~np.isnan(z)]
        out.append(np.c_[q, z])
        print("%s: %d survey points and contour points, %d lifted from the course model, ground %.0f to %.0f m" % (
            k, (np.abs(S[:, :2] - c) < R).all(1).sum(), len(q), *np.percentile(np.r_[z, S[(np.abs(S[:, :2] - c) < R).all(1), 2]], (0, 100))))
    A = np.concatenate([near(S)] + out)
    np.savez_compressed(os.path.join(HERE, "..", "Data", "node_ground_v1.npz"), points=np.round(A, 2), storeys=near(np.array(st, float)))
    print("RESULT ok: %d points" % len(A))


if __name__ == "__main__":
    main()
