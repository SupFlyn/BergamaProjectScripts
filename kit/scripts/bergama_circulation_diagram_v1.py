# -*- coding: utf-8 -*-
"""bergama_circulation_diagram_v1.py (29 Dec 2026): how people move through the three buildings, first draft: ways on each floor, stairs and lifts, ramp.
  python bergama_circulation_diagram_v1.py --hub hub_v08.glb --begum community_v11_context.glb --n6 Guideline_N6_v18.glb --out DIR      (.rooms.json beside each)
Ways = zones named corridor, passage, landing, entrance hall, entry, foyer, and every floor area without a zone (found from the slabs). Entrances are not marked yet.
Works when the log ends with RESULT ok."""
import json
import math
import os
import re
import sys

import numpy as np
import pymupdf as fitz
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_building_axo_v1 as A
import bergama_building_systems_v1 as B
from bergama_structure_diagrams_v1 import parts

WAY = re.compile(r"corridor|passage|landing|entrance hall|entrance room|^entry|^foyer \+ info", re.I)
UP = re.compile(r"stair", re.I)
# name, first floor level m, az of the viewer, further stairs + lifts that have no zone (x0 y0 x1 y1)
SET = {"hub": ("Connection hub", 3.5, -45, []), "begum": ("Community building", 3.0, -45, [(41.3, 5.8, 48.1, 10.3), (48.5, 6.6, 50.2, 8.9)]), "n6": ("N6", 3.5, -135, [])}


def prism(g, z, h):
    out = []
    for q in getattr(g, "geoms", [g]):
        if q.geom_type == "Polygon" and q.area > .5:
            m = trimesh.creation.extrude_polygon(q, h)
            out.append(np.asarray(m.vertices)[m.faces] + (0, 0, z))
    return out


def build(key, path):
    name, z1, az, more = SET[key]
    J = json.load(open(path[:-4] + ".rooms.json", encoding="utf-8"))["rooms"]
    new, light, white = A.fill("marker"), A.fill("route"), A.fill("proposed")
    todo, lay, area = parts(path), [], []
    for z in (z1, 0.0):
        R = [(r["long"], Polygon(r["poly"]).buffer(0)) for r in J if abs(r["z0"] - z) < .3]
        slab = unary_union([Polygon(t[:, :2]).buffer(.005) for P, c, k, _l, lo, hi, _f in todo if c == "SLAB" and abs(hi - z) < .12 for t in P[(np.abs(P[:, :, 2] - P.reshape(-1, 3)[:, 2].max()) < .02).all(1)] if Polygon(t[:, :2]).area > .001])
        zones = unary_union([g for _n, g in R])
        solid = unary_union([box(*P.reshape(-1, 3)[:, :2].min(0), *P.reshape(-1, 3)[:, :2].max(0)) for P, c, k, _l, lo, hi, _f in todo if c == "WALL" and lo < z + .5 < hi and min(np.ptp(P.reshape(-1, 3)[:, :2], axis=0)) < .6])
        free = slab.difference(zones.buffer(.12)).difference(solid).buffer(-.55, join_style=2).buffer(.55, join_style=2)
        up = unary_union([g for n, g in R if UP.search(n)] + [box(*m) for m in more])
        way = unary_union([g for n, g in R if WAY.search(n) and not UP.search(n)] + [free]).difference(up)
        rooms = [g for n, g in R if not WAY.search(n) and not UP.search(n)]
        L = [(P, white, False, "proposed") for g in rooms for P in prism(g.buffer(-.05), z, 1.2)] + [(P, light, False, "proposed") for P in prism(way, z, .12)]
        L += [(P, new, False, "proposed") for P in prism(up, z, 3.0)]
        if not z:                                                   # ramps
            L += [(P, light, False, "proposed") for P, c, k, _l, lo, hi, _f in todo if c == "ROOF" and hi < z1 + .2 and 2 < min(np.ptp(P.reshape(-1, 3)[:, :2], axis=0)) < 2.6] if key == "hub" else []
        lay.append(L)
        area.append((round(way.area), round(free.area), round(up.area), round(sum(g.area for g in rooms))))
    A.log("%s: first floor, ground floor: ways, of it without a zone, stairs + lifts, rooms m2: %s" % (name, area))
    return name, az, lay


def main(out):
    W, H, w = 420.0, 152.0, 134.0
    d = fitz.open()
    p = d.new_page(width=W * B.MM, height=H * B.MM)
    for i, key in enumerate(("hub", "begum", "n6")):
        name, az, lay = build(key, A.arg("--" + key))
        R, v = B.view(az)
        sun = -v * .35 + R[0] * -.8
        sun = np.array([sun[0], sun[1], math.tan(math.radians(48)) * math.hypot(sun[0], sun[1])])
        sun /= np.linalg.norm(sun)
        span = lambda L: np.concatenate([q[0] for q in L]).reshape(-1, 3) @ R.T
        a, b = span(lay[0]), span(lay[1])
        lift = max(0, b[:, 1].max() - a[:, 1].min()) * .62
        a, b = a[:, :3], b - (0, lift, 0)
        q = np.concatenate([a, b])
        fr = (q.min(0), q.max(0))
        k = min(w / (fr[1] - fr[0])[0], (H - 34) / (fr[1] - fr[0])[1]) * .985
        I, *_ = A.render(name, lay, R, sun, k, w, H - 34, 2 * 300 / 25.4, lift=lift, frame=fr)
        x = i * (w + 9)
        B.put(p, I, x, 12, w, H - 34, out, "_c_" + key)
        os.remove(os.path.join(out, "_c_%s.png" % key))
        B.text(p, x, 6, name, "caption", 1)
        for t, y in (("First floor", 17), ("Ground floor", H - 26)):
            B.text(p, x + w if t[0] == "F" and key != "n6" else x, y, t, "drawing_label", 0, "r" if t[0] == "F" and key != "n6" else "l")
    x = 0.0
    for t, c in (("Ways", "route"), ("Stairs and lifts", "marker"), ("Rooms", "proposed")):
        p.draw_rect(fitz.Rect(x * B.MM, (H - 9) * B.MM, (x + 7) * B.MM, (H - 4) * B.MM), color=B.GREY, fill=tuple(A.fill(c) / 255), width=.1 * B.MM)
        B.text(p, x + 9, H - 4.6, t, "drawing_label")
        x += 20 + B.width(t, "drawing_label")
    n = os.path.join(out, "circulation_three_buildings")
    d.save(n + ".pdf", garbage=4, deflate=True)
    d[0].get_pixmap(dpi=130).save(n + ".png")


if __name__ == "__main__":
    o = os.path.abspath(A.arg("--out", "."))
    os.makedirs(o, exist_ok=True)
    main(o)
    A.log("RESULT ok" if not A.FLAGS else "RESULT %d flags" % len(A.FLAGS))
