# -*- coding: utf-8 -*-
"""Bergama: glass panes of the doors in ifc/<key>.glb -> ifc/<key>_doors.json, so the render script can add handles (Aras 24 Dec: doors look like holes).
Only places and sizes from the file; the handles are drawn by bergama_ue5_render_v1_78.py. Run: python -I -X utf8 bergama_ue5_doors_v1.py"""
import json, os, sys
import numpy as np
from bergama_ue5_people_v1 import tris, IFC

for key in sys.argv[1:] or ("hub", "n6v115b", "begum_slim"):
    p, rows = os.path.join(IFC, key + ".glb"), []
    for n, T in tris(p).items():
        if not n.startswith("DOOR__Glass"):
            continue
        V, inv = np.unique(np.round(T.reshape(-1, 3), 3), axis=0, return_inverse=True)
        inv, r = inv.ravel().reshape(-1, 3), list(range(len(V)))

        def root(a):
            while r[a] != a:
                r[a] = r[r[a]]
                a = r[a]
            return a
        for a, b, c in inv:
            r[root(b)] = root(a)
            r[root(c)] = root(a)
        k = np.array([root(i) for i in range(len(V))])
        for g in np.unique(k):
            v = V[k == g]
            c = v[:, :2].mean(0)
            d = np.linalg.svd(v[:, :2] - c, full_matrices=False)[2][0]
            s = (v[:, :2] - c) @ d
            a, b = c + d * s.min(), c + d * s.max()
            z0, z1, w = v[:, 2].min(), v[:, 2].max(), float(np.ptp(s))
            if w < 0.35 or z1 - z0 < 1.5:
                continue
            if tuple(b) < tuple(a):
                a, b = b, a
            twin = next((q for q in rows if np.hypot(q[0] - a[0], q[1] - a[1]) < 0.08 and abs(q[4] - z0) < 0.05), None)
            if not twin:                                    # a pane is stored as two faces about 2 cm apart
                rows.append([round(float(x), 3) for x in (*a, *b, z0, z1)])
    json.dump({"note": "x0 y0 x1 y1 lower and upper edge of the glass, m, building frame", "size": os.path.getsize(p), "rows": rows}, open(os.path.join(IFC, key + "_doors.json"), "w"), indent=0)
    print(key, len(rows), "door panes; wider than 1.5 m:", sum(np.hypot(q[2] - q[0], q[3] - q[1]) > 1.5 for q in rows), "; widths", sorted(round(float(np.hypot(q[2] - q[0], q[3] - q[1])), 2) for q in rows))
