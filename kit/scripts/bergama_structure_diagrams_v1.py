# -*- coding: utf-8 -*-
"""bergama_structure_diagrams_v1.py (29 Dec 2026): structure, roof and rain of the hub and the community building, first draft, the partner of the N6 diagram
(bergama_building_systems_v1.py --what roof). Three pictures in a row: what carries the roof, the roof, the rain each valley gathers.
  python bergama_structure_diagrams_v1.py --building hub|begum --model X.glb --out DIR
Rain = roof area in plan x average yearly rain (water_balance_key_figures.json), no losses taken off; ramps, small entrance roofs and the deck canopies are left out.
Works when the log ends with RESULT ok."""
import math
import os
import re
import sys

import numpy as np
import pymupdf as fitz
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_building_axo_v1 as A
import bergama_building_systems_v1 as B

SAY = {"hub": ("Walls and leaning columns", "One folded roof ties both blocks"), "begum": ("Walls and columns", "Folded roofs, house by house")}


def parts(path):
    """bodies of the building as (triangles, class, pen, loose, lowest, highest, outline); site, furniture and canopies are left out"""
    s, out = trimesh.load(path, process=False), []
    for n in s.graph.nodes_geometry:
        c, rest = n.split("@", 1)
        if re.search(r"^Site|Canopy|Furnitur|Mobilya|N6 Slab", rest) or c not in ("WALL", "WINDOW", "DOOR", "SLAB", "ROOF", "COLUMN", "STAIR", "RAILING"):
            continue
        M, g = s.graph[n]
        m = s.geometry[g].copy()
        m.apply_transform(M)
        k = "glass" if re.search(r"glass|cam\b", rest.split("__")[1], re.I) else "timber" if c == "COLUMN" else "furniture" if c == "RAILING" else "proposed"
        for P in A.bodies(m):
            q = P.reshape(-1, 3)
            out.append((P, c, k, False, q[:, 2].min(), q[:, 2].max(), None))
    return out


def main(key, model, out):
    W, H, w = 400.0, 128.0, 124.0
    todo = parts(model)
    R, v = B.view()
    sun = -v * 0.35 + R[0] * -0.80
    sun = np.array([sun[0], sun[1], math.tan(math.radians(48)) * math.hypot(sun[0], sun[1])])
    sun /= np.linalg.norm(sun)
    big = lambda P: np.ptp(P.reshape(-1, 3)[:, 0]) > 4 and np.ptp(P.reshape(-1, 3)[:, 1]) > 4
    roof = [t for t in todo if t[1] == "ROOF" and big(t[0])]
    white, pale = A.fill("proposed"), A.fill("room_public")
    one = [(P, A.fill("marker") if c == "COLUMN" else white if c != "WALL" else pale, False, "timber" if c == "COLUMN" else "proposed") for P, c, k, *_ in todo if c in ("WALL", "COLUMN", "SLAB")]
    two = [(P, A.fill("marker") if c == "ROOF" else A.fill(k), False, k) for P, c, k, *_ in todo if c != "ROOF" or big(P)]
    q = np.concatenate([p for p, *_ in one + two]).reshape(-1, 3) @ R.T
    fr = (q.min(0), q.max(0))
    k = min(w / (fr[1] - fr[0])[0], (H - 14) / (fr[1] - fr[0])[1]) * .99
    d = fitz.open()
    p = d.new_page(width=W * B.MM, height=H * B.MM)
    for i, L in enumerate((one, two)):
        I, *_ = A.render("part %d" % (i + 1), [L], R, sun, k, w, H - 14, 2 * 300 / 25.4, frame=fr)
        B.put(p, I, i * (w + 6), 12, w, H - 14, out, key + "_s%d" % i)
        B.text(p, i * (w + 6), 5, "%d  %s" % (i + 1, SAY[key][i]), "caption", 1)
        os.remove(os.path.join(out, key + "_s%d.png" % i))
    rain = A.load("water_balance_key_figures.json")["climate"]["rain_normal_mm"]
    rows = [r for r in B.roof_planes(roof) if r["m2"] > 60]
    x_, x1 = min(r["box"][0] for r in rows), max(r["box"][2] for r in rows)
    y_ = max(r["box"][3] for r in rows)
    m, x0 = (W - 2 * (w + 6) - 2) / (x1 - x_), 2 * (w + 6)
    X, Y = (lambda x: x0 + (x - x_) * m), (lambda y: 34 + (y_ - y) * m)
    B.text(p, x0, 5, "3  The folds gather the rain", "caption", 1)
    for r in rows:
        b = r["box"]
        p.draw_rect(fitz.Rect(X(b[0]) * B.MM, Y(b[3]) * B.MM, X(b[2]) * B.MM, Y(b[1]) * B.MM), color=B.GREY, width=.1 * B.MM, fill=tuple((pale if r["fall"][0] > .02 else white) / 255))
    blue = tuple(A.RGB(A.PEN["water"]["line"]) / 255)
    valley, eaves = B.follow(rows)
    for r in rows:
        b, f = r["box"], np.array(r["fall"]) / np.linalg.norm(r["fall"])
        B.arrow(p, X, Y, np.array(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)) - f * 2.5, f, 5, .25, blue)
    m3 = lambda a: "{:,.0f} m³".format(a * rain / 1000)
    join = {}
    for (x, a, b), s in valley.items():
        j = next((q for q in join if abs(q - x) < .7 and min(join[q][1], max(a, b)) - max(join[q][0], min(a, b)) > 1), None)   # both sides of one valley
        if j is None:
            join[x + 1e-6 * len(join)] = [min(a, b), max(a, b), s]
        else:
            join[j] = [min(join[j][0], a, b), max(join[j][1], a, b), join[j][2] + s]
    for x, (a, b, s) in sorted(join.items()):
        p.draw_line((X(x) * B.MM, Y(a) * B.MM), (X(x) * B.MM, Y(b) * B.MM), color=blue, width=.9 * B.MM)
        up = not any(r["box"][0] < x < r["box"][2] and b + .5 < r["box"][1] < b + 9 for r in rows)          # another roof stands right above
        B.text(p, X(x), Y(b) - 3 if up else Y(a) + 7, m3(s), "drawing_label", 1, "c")
        A.log("valley x %.1f, y %.1f to %.1f: %.0f m2, %s" % (x, a, b, s, m3(s)))
    v_ = sum(valley.values())
    plan = sum(r["m2"] for r in rows)
    A.log("roof %.0f m2, valleys %.0f, eaves %.0f" % (plan, v_, eaves))
    if abs(v_ + eaves - plan) > .01 * plan:
        A.log("FLAG areas do not add up")
    yb = Y(min(r["box"][1] for r in rows))
    for i, l in enumerate(("Average rain in a year, %.1f mm" % rain, ("Whole roof" if key == "hub" else "Four roofs") + " {:,.0f} m²: {}".format(plan, m3(plan)), "Valleys %s, eaves %s" % (m3(v_), m3(eaves)))):
        B.text(p, x0, yb + 11 + 6 * i, l, "drawing_label")
    n = os.path.join(out, "structure_roof_water_%s" % {"hub": "hub", "begum": "community"}[key])
    d.save(n + ".pdf", garbage=4, deflate=True)
    d[0].get_pixmap(dpi=130).save(n + ".png")


if __name__ == "__main__":
    o = os.path.abspath(A.arg("--out", "."))
    os.makedirs(o, exist_ok=True)
    main(A.arg("--building"), A.arg("--model"), o)
    A.log("RESULT ok" if not A.FLAGS else "RESULT %d flags" % len(A.FLAGS))
