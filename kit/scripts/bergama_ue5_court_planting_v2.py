# -*- coding: utf-8 -*-
"""Bergama: low planting and flowers in a building's court for the renders (24 Dec 2026). Reads only; writes ifc/<key>_court.json for the render script.
Additions, not in Archicad: beds along solid walls, round the feet of the posts and one group at the front of the picture. Number and places are drawing choices.
Kept free: paving, doors (1.2 m beside, 2.5 m in front), benches, tables and pots (0.6 m), people of the picture (1.0 m), 3 m before the camera.
Run: python bergama_ue5_court_planting_v2.py begum_paved"""
import json
import math
import os
import random
import re
import sys

import numpy as np
import shapely

import bergama_ue5_people_v4 as P

# region x0 y0 x1 y1 (building frame, m), front group: middle and half sizes along / across the view, camera of the picture
COURTS = {"begum_paved": {"view": "C1", "box": (26.0, 11.0, 42.0, 27.0), "front": [(-3.6, 5.8, 1.5, 0.9), (-1.7, 4.7, 1.0, 0.5)], "floor": 0.10}}
STEP, WALL_D, POST_D, SITE_GAP, FOLK_GAP = 0.13, (0.18, 1.25), 0.95, 0.45, 0.9      # v2: denser and wider beds


def flat(T):
    """area of triangles seen from above, as one shape"""
    return shapely.union_all(shapely.buffer(shapely.convex_hull(shapely.multipoints(T[..., :2])), 0.01)) if len(T) else shapely.Point(999, 999)      # upright faces = lines


def main(key):
    C = COURTS[key]
    x0, y0, x1, y1 = C["box"]
    v = P.VIEWS[key][C["view"]]
    cx, cy = v["pos"][:2]
    d = math.hypot(v["to"][0] - cx, v["to"][1] - cy)
    ux, uy = (v["to"][0] - cx) / d, (v["to"][1] - cy) / d
    near = lambda T: T[(T[..., 0].max(1) > x0 - 3) & (T[..., 0].min(1) < x1 + 3) & (T[..., 1].max(1) > y0 - 3) & (T[..., 1].min(1) < y1 + 3)]
    B = {n: near(T) for n, T in P.tris(os.path.join(P.IFC, key + ".glb")).items()}
    S = {n: near(T) for n, T in P.tris(os.path.join(P.IFC, key + "_site.glb")).items()}
    low = lambda T, a, b: T[(T[..., 2].max(1) > a) & (T[..., 2].min(1) < b)]
    wall = flat(np.vstack([low(T, 0.25, 0.9) for n, T in B.items() if n.startswith("WALL") or n.startswith("BUILDINGELEMENT") and re.search("plaster|block|insulation|concrete", n)]))
    post = flat(np.vstack([low(T, 0.02, 0.5) for n, T in list(B.items()) + list(S.items()) if ("Ta" in n and n.startswith("BUILDINGELEMENTPROXY")) or n.startswith("COLUMN") or "Canopy-COLUMN" in n]))
    door = flat(np.vstack([low(T, 0.25, 0.9) for n, T in B.items() if n.startswith(("DOOR", "WINDOW", "CURTAIN")) or "lass" in n or "Cam" in n]))
    seat = flat(np.vstack([low(T, 0.0, 1.8) for n, T in list(S.items()) + list(B.items()) if "OBJECT" in n or "urnitu" in n or n.startswith(("OBJECT", "FURN"))]))
    folk = [(q["x"], q["y"]) for q in json.load(open(os.path.join(P.IFC, key + "_people.json"), encoding="utf-8"))["views"][C["view"]]]
    print("areas m2: walls %.1f, posts %.1f, doors and glass %.1f, seats and objects %.1f" % tuple(q.area for q in (wall, post, door, seat)))
    rnd, out = random.Random(24), []
    nx, ny = int((x1 - x0) / STEP), int((y1 - y0) / STEP)
    drift = lambda x, y: math.sin(x * 1.7 + 0.6 * y) + math.sin(y * 2.1 - 0.4 * x)      # changes the kind every 1.5 - 2 m
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (i + rnd.random()) * STEP, y0 + (j + rnd.random()) * STEP
            p = shapely.Point(x, y)
            f, s = (x - cx) * ux + (y - cy) * uy, (x - cx) * uy - (y - cy) * ux
            dw, dp = wall.distance(p), post.distance(p)
            fr = any(((s - a) / w) ** 2 + ((f - b) / e) ** 2 < 0.75 + 0.35 * rnd.random() for a, b, w, e in C["front"])
            at_wall, at_post = WALL_D[0] < dw < WALL_D[1] * (0.75 + 0.25 * math.sin(1.3 * (x + y))), 0.12 < dp < POST_D
            if not (fr or at_wall or at_post) or f < 3.0 or seat.distance(p) < SITE_GAP or door.distance(p) < (1.2 if at_wall else 0.6):
                continue
            if any(math.hypot(x - a, y - b) < FOLK_GAP for a, b in folk):
                continue
            t = drift(x, y)
            edge = at_wall and dw > 0.6 or at_post and dp > 0.45
            kind = "flower" if edge and t > -0.4 or fr and rnd.random() < 0.45 else "low" if edge or fr and rnd.random() < 0.5 else "small" if t > 0.2 else "tall"
            h = {"flower": (0.18, 0.32), "low": (0.20, 0.38), "small": (0.40, 0.80), "tall": (0.35, 0.65)}[kind]
            if rnd.random() < {"flower": 0.80, "low": 0.55, "small": 0.16, "tall": 0.45}[kind]:
                out.append([round(x, 3), round(y, 3), kind, round(rnd.uniform(*h), 2), "front" if fr else "wall" if at_wall else "post"])
    G, ok = json.load(open(os.path.join(P.IFC, key + "_ground.json"), encoding="utf-8")), []
    for q in out:                                            # only on the lawn, at its height
        a, b = int((q[0] - G["x0"]) / G["cell"]), int((q[1] - G["y0"]) / G["cell"])
        lawn = lambda i, j: G["z"][i][j] is not None and G["z"][i][j] > C["floor"] and "rass" in G["names"][G["k"][i][j]]
        w = max(1, int(round(0.25 / G["cell"])))
        if all(lawn(a + i, b + j) for i in (-w, 0, w) for j in (-w, 0, w)):          # 0.25 m from paving and steps
            ok.append(q)
    n = lambda k, a: sum(q[k] == a for q in ok)
    print("%s: %d plants: %s; %s" % (key, len(ok), ", ".join("%d %s" % (n(2, a), a) for a in ("flower", "low", "small", "tall")), ", ".join("%d at %s" % (n(4, a), a) for a in ("wall", "post", "front"))))
    if not all(n(4, a) for a in ("wall", "post", "front")):
        print("FLAG %s: a group without plants" % key)
    json.dump({"box": C["box"], "plants": ok}, open(os.path.join(P.IFC, key + "_court.json"), "w"))


if __name__ == "__main__":
    for k in sys.argv[1:] or list(COURTS):
        main(k)
