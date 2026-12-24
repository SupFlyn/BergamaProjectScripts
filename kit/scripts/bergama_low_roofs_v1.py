# -*- coding: utf-8 -*-
"""bergama_low_roofs_v1.py: the roofs of the one-storey parts as seen from above -> kit/Data/low_roofs_v1.json
bergama_building_drawings_v1.py (stage post) puts them on the first floor plan in place of the hatched roof cut.
Read from the building model (glb of bergama_ifc_to_glb), nothing drawn by hand. Coordinates = Archicad file, m.
Run:  python3 bergama_low_roofs_v1.py n6=PATH.glb begum=PATH.glb
Works: one line per roof and the log ends "RESULT ok"."""
import os, sys, json
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_building_axo_v1 as axo

SHIFT = {"n6": (17.0, 33.0), "begum": (-54.0, 77.0), "hub": (-14.0, -1.0)}      # model = file + shift
LIMIT = {"hub": (3.0, 3.4)}      # lowest and highest point of a low roof above the first floor, m; the reading wing of the hub is a high single storey


def main():
    f = os.path.join(axo.DATA, "low_roofs_v1.json")
    D = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {
        "what": "Roofs of the one-storey parts from above, m in the Archicad file's axes, from the building models (bergama_low_roofs_v1.py). top = highest point above the ground floor, m."}
    for a in sys.argv[1:]:
        name, path = a.split("=", 1)
        lev, s = axo.SHEET[name]["levels"], np.array(SHIFT[name])
        rows = []
        for P, c, _k, _l, lo, hi, _f in axo.sort_parts(path, lev)[0]:
            if c != "ROOF" or lo > lev[1] + LIMIT.get(name, (1, 2.6))[0] or hi > lev[1] + LIMIT.get(name, (1, 2.6))[1] or hi < lev[1] + 0.1:       # below: the plates of a ramp
                continue
            n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            u = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
            up = np.abs(u[:, 2]) > 0.5
            if not up.any():
                continue
            faces = {}
            for t, q in zip(P[up], u[up]):
                q = q if q[2] > 0 else -q
                faces.setdefault(tuple(np.round(q, 2)), []).append(Polygon(t[:, :2]).buffer(0.004, join_style=2))
            G = [unary_union(v) for v in faces.values()]
            whole = unary_union(G).buffer(-0.004, join_style=2)
            for w in getattr(whole, "geoms", [whole]):
                if w.area < 5:
                    continue
                folds = []
                for i in range(len(G)):
                    for j in range(i):
                        q = G[i].intersection(G[j]).intersection(w)
                        if q.area < 1 and not q.is_empty:
                            x0, y0, x1, y1 = q.bounds
                            if max(x1 - x0, y1 - y0) > 2:       # the folds run along the building's axes
                                folds.append([[x0, (y0 + y1) / 2], [x1, (y0 + y1) / 2]] if x1 - x0 > y1 - y0 else [[(x0 + x1) / 2, y0], [(x0 + x1) / 2, y1]])
                r = lambda p: [round(float(p[0] - s[0]), 2), round(float(p[1] - s[1]), 2)]
                rows.append({"outline": [r(p) for p in w.simplify(0.02).exterior.coords[:-1]], "folds": [[r(p) for p in q] for q in folds], "top": round(float(hi), 2)})
                axo.log("%s: roof %.1f m², top %.2f m, %d folds, %s" % (name, w.area, hi, len(folds), rows[-1]["outline"]))
        if not rows:
            axo.log("FLAG %s: no roof over a one-storey part found" % name)
        D[name] = rows
    with open(f, "w", encoding="utf-8") as h:
        json.dump(D, h, ensure_ascii=False, indent=1)
    axo.log("RESULT ok" if not axo.FLAGS else "RESULT %d flags" % len(axo.FLAGS))


if __name__ == "__main__":
    main()
