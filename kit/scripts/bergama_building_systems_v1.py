# -*- coding: utf-8 -*-
"""bergama_building_systems_v1.py (23 Dec 2026): diagrams of a building for the student sheets, from its render model
(<key>.glb, written by bergama_ifc_to_glb from the Archicad file). Runs in the cloud or on a laptop, without Archicad.
  python bergama_building_systems_v1.py --model n6v115.glb --building n6 --what roof --out DIR     -> structure_roof_water.pdf
  python bergama_building_systems_v1.py --model begum.glb --building begum --what sun --out DIR    -> sun_and_shade.pdf
  python bergama_building_systems_v1.py --model X.glb --building n6|begum --what idea --out DIR   -> idea.pdf
  python bergama_building_systems_v1.py --model X.glb --building n6 --what whole --out DIR [--k 1.2]   -> whole_n6.png (design steps)
idea: three steps: the volumes (rooms of rooms_<building>.json, floor by floor), the open ground between them, the finished building. The words
      are Claude's reading of the model, not checked by the group yet.
roof: timber columns under the see-through roof; the closed building; the roof plan 1:1000 with fall, valleys and the rain each valley gathers
      (every quarter metre of the roof is followed down its fall to a valley or an eave; area in plan x average yearly rain,
      water_balance_key_figures.json; no losses taken off).
sun:  the building at solar noon on the longest and the shortest day. Height of the sun = 90 - latitude +- 23.44 degrees, shadows cast by the
      model itself. Trees, court canopy and neighbours are not in the model, so they cast none.
Works when the PDF is written and the log has no FLAG. Needs what bergama_building_axo_v1.py needs."""
import math
import os
import sys
import time

import numpy as np
import pymupdf as fitz
import trimesh
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_building_axo_v1 as A

ROT = {"begum": 321.588, "hub": 310.094, "n6": 325.1244}                                            # degrees counter-clockwise on the site: MB_TABLE of the site model script
LAT = 39.11952                                                      # bergama_environment.json
TILT = 23.44                                                        # degrees, tilt of the earth's axis
MM, CAP = 72 / 25.4, 0.716
T, INK, GREY = A.T, tuple(A.INK / 255), tuple(A.GREY / 255)
FONT = {b: next(os.path.join(d, n) for d, n in ((r"C:\Windows\Fonts", ("arial.ttf", "arialbd.ttf")[b]), ("/usr/share/fonts/truetype/liberation", ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")[b]))
                if os.path.isfile(os.path.join(d, n))) for b in (0, 1)}


def view(az=-45.0):
    """parallel view from 35.264 degrees; az = where the viewer stands, seen from the building"""
    v = np.array((math.cos(math.radians(az)), math.sin(math.radians(az)), 0))
    e = math.radians(35.264)
    return np.array([np.cross((0, 0, 1), v), -math.sin(e) * v + (0, 0, math.cos(e)), math.cos(e) * v + (0, 0, math.sin(e))]), v


# box, columns, drawn mm per m, open ground between the volumes (x0 y0 x1 y1, model m; a ramp also has its height at x0 and x1), words of the three steps
IDEA = {"n6": {"box": (88.25, 105.0), "cols": 1, "k": 0.45, "open": [(51.0, 0.0, 63.0, 18.0)], "h": 3.3, "close": 2,
               "say": ["Public, teaching, labs", "An open way through", "One roof over all"]},
        # court = open ground between the houses; ways = lines from it to the street and to the stream, m; lift = roofs drawn lifted
        "begum": {"box": (341.0, 76.0), "k": 0.98, "h": 2.9, "court": (28.5, 3.5, 56.5, 21.4), "ways": [[(42.5, 12.5), (25.6, 18.5), (25.6, 44.0)], [(42.5, 12.5), (42.5, -14.0)]], "lift": 9.0,
                  "say": ["1  Four houses", "2  They make room for a court", "3  Street and stream meet in it", "4  Folded roofs shelter it all"]},
        # moves: each step shows its own move in the marker colour, the earlier ones pale. split = x between the two blocks; path = way through the gap (x, street end y, stream end y)
        "hub": {"box": (341.0, 76.0), "k": 1.1, "h": 3.2, "split": 45.0, "ramp": (42.2, -2.2, 88.7, 0.2, 0.0, 3.5), "path": (41.0, 46.0, -14.0),
                "lift": 11.0, "drop": [(14.6, 11.4), (49.6, -2.6), (90.5, -2.6), (90.5, 25.4)],   # roof drawn lifted, dashed lines from its corners down
                "say": ["1  A quiet and a lively block", "2  The way in lies between", "3  The ramp is the third part", "4  One roof ties all three"]}}


def width(s, key, bold=0):
    return fitz.Font(fontfile=FONT[bold]).text_length(s, T[key] / CAP * MM) / MM


def text(p, x, y, s, key, bold=0, al="l", col=INK):
    x -= {"l": 0, "c": width(s, key, bold) / 2, "r": width(s, key, bold)}[al]
    p.insert_text((x * MM, y * MM), s, fontsize=T[key] / CAP * MM, fontname="F%d" % bold, fontfile=FONT[bold], color=col)


def put(p, I, x, y, w, h, out, name):
    fp = os.path.join(out, name + ".png")
    Image.fromarray(I.astype(np.uint8)).resize((I.shape[1] // 2, I.shape[0] // 2), Image.BOX).save(fp)
    p.insert_image(fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + h) * MM), filename=fp)


def roof_planes(todo):
    """upper faces of the roof: (outline box x0 y0 x1 y1, fall per metre in x and y, lowest, highest, m2 in plan)"""
    out = {}
    for P, c, _k, _l, _lo, _hi, _f in todo:
        if c != "ROOF" or min(np.ptp(P.reshape(-1, 3)[:, :2], axis=0)) < 2.4:
            continue
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        a = np.linalg.norm(n, axis=1) / 2
        n = n / np.maximum(2 * a, 1e-9)[:, None]
        for t, ar, u in zip(P, a, n):
            if u[2] > 0.3:
                o = out.setdefault(tuple(np.round(u, 2)) + (round(float(t[0] @ u), 1),), [[], 0.0, u])
                o[0].append(t)
                o[1] += ar * u[2]
    rows = []
    for t, ar, u in out.values():
        q = np.concatenate(t)
        b, g = (*q[:, :2].min(0), *q[:, :2].max(0)), A.unary_union([A.Polygon(s[:, :2]).buffer(0.001) for s in t])
        ys = [b[1], b[3]] if g.area > 0.99 * (b[2] - b[0]) * (b[3] - b[1]) else sorted({round(float(y), 2) for y in q[:, 1]})       # an L is cut into rectangles
        for y0, y1 in zip(ys, ys[1:]):
            c = g.intersection(A.rect_of(b[0], y0 + 0.01, b[2], y1 - 0.01)).bounds if len(ys) > 2 else b
            c = (c[0], y0, c[2], y1)
            rows.append({"box": c, "fall": (u[0] / u[2], u[1] / u[2]), "low": q[:, 2].min(), "high": q[:, 2].max(), "m2": ar if len(ys) == 2 else (c[2] - c[0]) * (y1 - y0), "tri": t})
    one = {}                                                        # a roof exported as two or three skins counts once: the upper face
    for r in sorted(rows, key=lambda r: r["high"]):
        k = tuple(round(float(v), 1) for v in r["box"]) + tuple(round(float(v), 2) for v in r["fall"])
        one[k] = dict(r, m2=min(r["m2"], one[k]["m2"]) if k in one else r["m2"])
    return sorted(one.values(), key=lambda r: r["box"][0])


def follow(rows, step=0.25):
    """m2 of roof that drains to each valley (x, high end, low end) and over the eaves"""
    valley, eaves = {}, 0.0
    at = lambda x, y: next((r for r in rows if r["box"][0] - 1e-6 <= x <= r["box"][2] + 1e-6 and r["box"][1] - 1e-6 <= y <= r["box"][3] + 1e-6 and abs(r["fall"][0]) > 0.02), None)
    for r0 in rows:
        b = r0["box"]
        nx, ny = int(round((b[2] - b[0]) / step)), int(round((b[3] - b[1]) / step))
        dm = r0["m2"] / nx / ny
        for i in range(nx):
            for j in range(ny):
                r, x, y = r0, b[0] + (i + .5) * (b[2] - b[0]) / nx, b[1] + (j + .5) * (b[3] - b[1]) / ny
                while True:
                    q, (fx, fy) = r["box"], r["fall"]
                    tx = ((q[2] if fx > 0 else q[0]) - x) / fx if abs(fx) > 1e-3 else 1e9
                    ty = ((q[3] if fy > 0 else q[1]) - y) / fy if abs(fy) > 1e-3 else 1e9
                    x, y = x + fx * min(tx, ty), y + fy * min(tx, ty)
                    n = at(x + math.copysign(0.05, fx), y) if tx < ty else at(x, y + math.copysign(0.05, fy))
                    if n is None:
                        eaves += dm
                        break
                    if n["fall"][0] * fx < 0:
                        lo, hi = max(q[1], n["box"][1]), min(q[3], n["box"][3])
                        k = (round(q[2] if fx > 0 else q[0], 2),) + ((lo, hi) if fy > 0 else (hi, lo))
                        valley[k] = valley.get(k, 0.0) + dm
                        break
                    r = n
    return valley, eaves


def arrow(p, X, Y, a, f, n, mm, col):
    e, q, h = a + f * n, np.array((-f[1], f[0])), 1.2 + 2 * mm
    p.draw_line((X(a[0]) * MM, Y(a[1]) * MM), (X(e[0]) * MM, Y(e[1]) * MM), color=col, width=mm * MM)
    p.draw_polyline([(X(z[0]) * MM, Y(z[1]) * MM) for z in (e + f * h, e + q * h * .55, e - q * h * .55)], color=None, fill=col, closePath=True)


def roof(key, todo, out, px):
    W, H = 136.0, 255.0
    rain = A.load("water_balance_key_figures.json")["climate"]["rain_normal_mm"]
    R, v = view(A.SHEET[key].get("az", -45))
    sun = -v * 0.35 + R[0] * -0.80
    sun = np.array([sun[0], sun[1], math.tan(math.radians(48)) * math.hypot(sun[0], sun[1])])
    sun /= np.linalg.norm(sun)
    k, white = 1.04, A.fill("proposed")
    d = fitz.open()
    p = d.new_page(width=W * MM, height=H * MM)
    one = [(P, white if c == "ROOF" else A.fill(q), False, "glass" if c == "ROOF" else q) for P, c, q, loose, lo, _h, _f in todo
           if c in ("ROOF", "COLUMN", "BEAM") or c == "SLAB" and min(abs(_h - z) for z in A.SHEET[key]["levels"]) < 0.02]
    I, *_ = A.render("structure", [one], R, sun, k, W, 82, px)
    put(p, I, 0, 9, W, 82, out, "_structure")
    two = [(P, A.fill(q), False, q) for P, c, q, loose, lo, _h, _f in todo if not loose]
    I, *_ = A.render("roof", [two], R, sun, k, W, 82, px)
    put(p, I, 0, 97, W, 82, out, "_roof")
    rows = roof_planes(todo)
    top = max(r["high"] for r in rows)
    text(p, 0, 5, "Columns and beams carry the roof", "drawing_label", 1)
    text(p, 0, 93, "One folded roof, up to %.1f m high" % top, "drawing_label", 1)
    y0 = 184.0
    text(p, 0, y0, "The folds gather the rain", "drawing_label", 1)
    x_, y_ = min(r["box"][0] for r in rows), max(r["box"][3] for r in rows)
    X, Y = (lambda x: 2 + x - x_), (lambda y: y0 + 13 + y_ - y)      # 1:1000, 1 m = 1 mm
    tone = {True: tuple(A.fill("room_public") / 255), False: tuple(white / 255)}
    for r in rows:
        b = r["box"]
        p.draw_rect(fitz.Rect(X(b[0]) * MM, Y(b[3]) * MM, X(b[2]) * MM, Y(b[1]) * MM), color=GREY, width=0.1 * MM, fill=tone[r["fall"][0] > 0.02])
    valley, eaves = follow(rows)
    blue = tuple(A.RGB(A.PEN["water"]["line"]) / 255)
    for r in rows:                                                  # fall of each plane
        b = r["box"]
        if b[2] - b[0] > 8:
            f = np.array(r["fall"]) / np.linalg.norm(r["fall"])
            arrow(p, X, Y, np.array(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)) - f * 4, f, 8, 0.25, blue)
    m3 = lambda m2: "{:,.0f} m³".format(m2 * rain / 1000)
    for (x, a, b), m2 in sorted(valley.items()):                    # a, b = high and low end of the valley
        arrow(p, X, Y, np.array((x, a)), np.array((0, 1 if b > a else -1)), abs(b - a) + 1, 0.9, blue)
        text(p, X(x), Y(b) - 6 if b > a else Y(b) + 9, m3(m2), "small_room", 1, "c")
        A.log("valley at x = %.1f m: %.0f m2 in plan, %s a year" % (x, m2, m3(m2)))
    v, e = sum(valley.values()), eaves
    A.log("eaves: %.0f m2, %s; roof %.0f m2, %s at %.1f mm" % (e, m3(e), v + e, m3(v + e), rain))
    if abs(v + e - sum(r["m2"] for r in rows)) > 0.01 * (v + e):
        A.log("FLAG areas do not add up: %.0f followed, %.0f in the planes" % (v + e, sum(r["m2"] for r in rows)))
    yb = Y(min(r["box"][1] for r in rows))
    for i, l in enumerate(("Average rain in a year, %.1f mm" % rain, "Whole roof {:,.0f} m²: {}".format(v + e, m3(v + e)), "%s valleys %s, eaves %s" % (("One", "Two", "Three", "Four")[len(valley) - 1], m3(v), m3(e)))):
        text(p, *((0, yb - 11.5 + 5 * i, l, "small_room") if "az" in A.SHEET[key] else (W, yb - 11.5 + 5 * i, l, "small_room", 0, "r")))
    if yb > H:
        A.log("FLAG the plan ends at %.0f mm, the box at %.0f" % (yb, H))
    d.save(os.path.join(out, "structure_roof_water.pdf"), garbage=4, deflate=True)


def idea(key, todo, out, px):
    O = IDEA[key]
    W, H = O["box"]
    R, v = view(A.SHEET[key].get("az", -45))
    sun = -v * 0.35 + R[0] * -0.80
    sun = np.array([sun[0], sun[1], math.tan(math.radians(48)) * math.hypot(sun[0], sun[1])])
    sun /= np.linalg.norm(sun)
    dx, dy = A.SHEET[key]["shift"]
    rooms = A.load("rooms_%s.json" % key)["rooms"]
    vol = []
    for i, z in enumerate(A.SHEET[key]["levels"]):
        g = A.unary_union([A.rect_of(q["rect"][0] + dx, q["rect"][1] + dy, q["rect"][2] + dx, q["rect"][3] + dy) for q in rooms if q["floor"] == i]).buffer(0.4, join_style=2).buffer(-0.2, join_style=2)
        if i:                                                       # voids over the ground floor belong to the volume
            g = g.buffer(O.get("close", 6), join_style=2).buffer(-O.get("close", 6), join_style=2)
            if O.get("upper") == "roof":                            # small voids or big ones: here the high roofs give the outline
                g = A.unary_union([A.rect_of(*q["box"]) for q in roof_planes(todo) if q["low"] > z + 2]).buffer(-0.3, join_style=2)
        for q in getattr(g, "geoms", [g]):
            q = A.Polygon(q.exterior, [r for r in q.interiors if A.Polygon(r).area > 10])      # gaps between rooms are no courts
            m = trimesh.creation.extrude_polygon(q, O["h"])
            vol.append((np.asarray(m.vertices)[m.faces] + (0, 0, z), A.fill("proposed"), False, "proposed"))
    open_ = [(np.array(((a, b, e), (c, b, f), (c, d, f), (a, d, e)))[[[0, 1, 2], [0, 2, 3]]], A.fill("marker"), True, "court") for a, b, c, d, e, f in (tuple(q) + (0.05, 0.05)[:6 - len(q)] for q in O["open"])]
    done = [(P, A.fill(q), False, q) for P, c, q, loose, lo, _h, _f in todo if not loose]
    q = np.concatenate([P.reshape(-1, 3) for P, *_ in vol + done]) @ R.T
    frame = (q.min(0), q.max(0))
    n = O["cols"]
    w, h = (W - 3 * (n - 1)) / n, H / (3 / n) if n == 1 else 62.0
    d = fitz.open()
    p = d.new_page(width=W * MM, height=H * MM)
    for i, (parts, say) in enumerate(zip((vol, vol + open_, done + open_), O["say"])):
        x, y = (i % n) * (w + 3), (i // n) * h
        side = n == 1                                               # one below the other: words in the empty corner at the right
        a, b, c = (60.0, h - 1, 0) if side else (w, h - 8, 8)
        I, *_ = A.render(say, [parts], R, sun, O["k"], a, b, px, frame=frame)
        put(p, I, x, y + c, a, b, out, "_idea%d" % (i + 1))
        text(p, x + w if side else x, y + (h - 2 if "az" in A.SHEET[key] else 5), say, "drawing_label", 1, "r" if side else "l")
        if width(say, "drawing_label", 1) > w:
            A.log("FLAG the words '%s' are wider than their picture" % say)
    d.save(os.path.join(out, "idea.pdf"), garbage=4, deflate=True)


def height(q, x, y):
    """height of the triangle q above the plan point x, y, None outside it"""
    (a, b, c), M = q, np.column_stack([q[1, :2] - q[0, :2], q[2, :2] - q[0, :2]])
    if abs(np.linalg.det(M)) < 1e-6:
        return None
    s, t = np.linalg.solve(M, (x - a[0], y - a[1]))
    return a[2] + s * (b - a)[2] + t * (c - a)[2] if min(s, t, 1 - s - t) > -1e-6 else None


def moves(key, todo, out, px):
    """the idea as four moves on one row, with the shadow of the sun on the ground"""
    O = IDEA[key]
    W, H = O["box"]
    R, v = view()
    sun = -v * 0.35 + R[0] * -0.80
    sun = np.array([sun[0], sun[1], math.tan(math.radians(48)) * math.hypot(sun[0], sun[1])])
    sun /= np.linalg.norm(sun)
    new, old, white = A.fill("marker"), A.fill("route"), A.fill("proposed")
    quiet, lively = [], []
    for i, z in enumerate(A.SHEET[key]["levels"]):
        g = A.unary_union([A.rect_of(*q["rect"]) for q in A.load("rooms_%s.json" % key)["rooms"] if q["floor"] == i]).buffer(0.4, join_style=2).buffer(-0.2, join_style=2)
        g = g.buffer(1.7, join_style=2).buffer(-1.7, join_style=2)   # halls between the rooms belong to the block
        for q in getattr(g, "geoms", [g]):
            m = trimesh.creation.extrude_polygon(A.Polygon(q.exterior), 3.45 if not i else O["h"])
            (quiet if q.centroid.x < O["split"] else lively).append(np.asarray(m.vertices)[m.faces] + (0, 0, z))
    flat = lambda pts, z: np.array([[(*pts[0], z), (*pts[i], z), (*pts[i + 1], z)] for i in range(1, len(pts) - 1)])
    x, a, b = O["path"]
    path = np.concatenate([flat(q, 0.05) for q in ([(x - 1.6, b), (x + 1.6, b), (x + 1.6, a), (x - 1.6, a)], [(x - 4, b), (x, b - 6), (x + 4, b)], [(x + 4, a), (x, a + 6), (x - 4, a)])])
    c, d, e, f, z0, z1 = O["ramp"]
    rise = lambda t: z0 + (z1 - z0) * (t - c) / (e - c)
    P = [(c, d, z0), (e, d, z1), (e, f, z1), (c, f, z0)]
    under = [(p[0], p[1], max(p[2] - 0.5, 0)) for p in P]
    ramp = np.array([(P[0], P[1], P[2]), (P[0], P[2], P[3])] + [t for i in range(4) for j in [(i + 1) % 4] for t in ((under[i], under[j], P[j]), (under[i], P[j], P[i]))])
    chev = np.concatenate([np.array([((t, d + 0.3, rise(t) + 0.06), (t + 1.8, (d + f) / 2, rise(t + 1.8) + 0.06), (t, f - 0.3, rise(t) + 0.06))]) for t in np.linspace(c + 5, e - 6, 5)])
    roofs = [(P_ + (0, 0, O["lift"]), new, False, "lifted") for P_, k, q, loose, lo, _h, _f in todo if k == "ROOF" and _h > z1 + 0.2]
    solid = lambda L, col: [(q, col, False, "proposed") for q in L]
    S = [solid(quiet, old) + solid(lively, new),
         solid(quiet + lively, white) + [(path, new, True, "court")],
         solid(quiet + lively, white) + [(path, old, True, "court"), (ramp, new, False, "proposed"), (chev, np.full(3, 255.0), True, "court")],
         solid(quiet + lively, old) + roofs + [(ramp, old, False, "proposed"), (chev, np.full(3, 255.0), True, "court")]]
    q = np.concatenate([p.reshape(-1, 3) for s in S for p, *_ in s]) @ R.T
    lo, hi = q.min(0), q.max(0)
    n, gap = len(S), 5.0
    w, h = (W - gap * (n - 1)) / n, H - 9
    doc = fitz.open()
    p = doc.new_page(width=W * MM, height=H * MM)
    A.BOLD = 3.0
    at = lambda q, x: (x + w / 2 + (R[0] @ q - (lo[0] + hi[0]) / 2) * O["k"], 9 + (hi[1] - R[1] @ q) * O["k"])
    for i, (parts, say) in enumerate(zip(S, O["say"])):
        x_ = i * (w + gap)
        I, *_ = A.render(say, [parts], R, sun, O["k"], w, h, px, ground=0.0, frame=(lo, hi))
        put(p, I, x_, 9, w, h, out, "_move%d" % (i + 1))
        text(p, x_, 4.5, say, "caption", 1)
        if width(say, "caption", 1) > w + gap - 2:
            A.log("FLAG the words '%s' are wider than their picture" % say)
        if not i:
            for word, x, y in (("Quiet", 26, 9.0), ("Lively", 66, -2.5)):
                u = at(np.array((x, y, 0.0)), x_)
                text(p, u[0] - 3, u[1] + 5, word, "drawing_label", 0, "r")
        if i == 1:
            t = at(np.array((O["path"][0], b - 6, 0.0)), x_)
            u = at(np.array((O["path"][0], a + 6, 0.0)), x_)
            text(p, u[0] + 2, u[1] + 1, "Street", "drawing_label")
            text(p, t[0], t[1] + 6, "Stream", "drawing_label", 0, "c")
        if i == n - 1:                                              # the roof hangs over what it ties together: dashed lines down to the parts
            T_ = np.concatenate([q for q, *_ in roofs])
            low = np.concatenate(quiet + lively + [ramp])
            for x, y in O["drop"]:
                z = [T_[np.argmin(np.hypot(T_[:, :, 0] - x, T_[:, :, 1] - y).min(1))][:, 2].min()]
                b_ = [z_ for q in low for z_ in [height(q, x, y)] if z_ is not None]
                u, t = at(np.array((x, y, z[0])), x_), at(np.array((x, y, max(b_, default=0.0))), x_)
                p.draw_line((u[0] * MM, u[1] * MM), (t[0] * MM, t[1] * MM), color=(0.45,) * 3, width=0.18 * MM, dashes="[%.2f %.2f] 0" % (1.0 * MM, 0.7 * MM))
    A.log("%.0f x %.0f mm drawn per step, room for %.0f x %.0f" % ((hi - lo)[0] * O["k"], (hi - lo)[1] * O["k"], w, h))
    doc.save(os.path.join(out, "idea.pdf"), garbage=4, deflate=True)


def court(key, todo, out, px):
    """the idea as four moves for houses around a court: houses, court, ways through it, lifted roofs"""
    O = IDEA[key]
    W, H = O["box"]
    R, v = view()
    sun = -v * 0.35 + R[0] * -0.80
    sun = np.array([sun[0], sun[1], math.tan(math.radians(48)) * math.hypot(sun[0], sun[1])])
    sun /= np.linalg.norm(sun)
    new, old, white = A.fill("marker"), A.fill("route"), A.fill("proposed")
    solid = lambda g, h, z: [np.asarray(m.vertices)[m.faces] + (0, 0, z) for q in getattr(g, "geoms", [g]) for m in [trimesh.creation.extrude_polygon(A.Polygon(q.exterior), h)]]
    house = []
    for i, z in enumerate(A.SHEET[key]["levels"]):
        g = A.unary_union([A.rect_of(*q["rect"]) for q in A.load("rooms_%s.json" % key)["rooms"] if q["floor"] == i]).buffer(0.4, join_style=2).buffer(-0.2, join_style=2)
        if i:                                                       # upstairs the high roofs give the outline, their voids belong to the house
            g = A.unary_union([A.rect_of(*q["box"]) for q in roof_planes(todo) if q["low"] > z + 2]).buffer(-0.3, join_style=2)
        else:
            g = g.buffer(1.7, join_style=2).buffer(-1.7, join_style=2)
        house += solid(g, O["h"], z)
    a, b, c, d = O["court"]
    free = A.rect_of(a, b, c, d)
    yard = solid(free, 0.12, 0)
    ways = []
    for w in O["ways"]:
        q, e = np.array(w, float), np.array(w[-1], float)
        u = (q[-1] - q[-2]) / np.linalg.norm(q[-1] - q[-2])
        n = np.array((-u[1], u[0]))
        ways += solid(A.unary_union([A.LineString(w).buffer(1.5, cap_style=2, join_style=2), A.Polygon([e + n * 4, e - n * 4, e + u * 6])]), 0.16, 0)
    roofs = [(P + (0, 0, O["lift"]), new, False, "lifted") for P, k, q, loose, lo, _h, _f in todo if k == "ROOF"]
    tone = lambda L, col, name="proposed": [(q, col, False, name) for q in L]
    S = [tone(house, new), tone(house, white) + tone(yard, new, "court"), tone(house, white) + tone(yard, old, "court") + tone(ways, new, "court"), tone(house, old) + tone(yard, old, "court") + roofs]
    q = np.concatenate([p.reshape(-1, 3) for s in S for p, *_ in s]) @ R.T
    lo, hi = q.min(0), q.max(0)
    n, gap = len(S), 5.0
    w, h = (W - gap * (n - 1)) / n, H - 9
    doc = fitz.open()
    p = doc.new_page(width=W * MM, height=H * MM)
    A.BOLD = 3.0
    k = min(O["k"], w / (hi - lo)[0], h / (hi - lo)[1])
    at = lambda q, x: (x + w / 2 + (R[0] @ q - (lo[0] + hi[0]) / 2) * k, 9 + (hi[1] - R[1] @ q) * k)
    for i, (parts, say) in enumerate(zip(S, O["say"])):
        x_ = i * (w + gap)
        I, *_ = A.render(say, [parts], R, sun, k, w, h, px, ground=0.0, frame=(lo, hi))
        put(p, I, x_, 9, w, h, out, "_move%d" % (i + 1))
        text(p, x_, 4.5, say, "caption", 1)
        if width(say, "caption", 1) > w + gap - 2:
            A.log("FLAG the words '%s' are wider than their picture" % say)
        if i == 2:
            for word, q in (("Street", O["ways"][0]), ("Stream", O["ways"][1])):
                e, f = np.array(q[-1], float), np.array(q[-2], float)
                u = at(np.append(e + (e - f) / np.linalg.norm(e - f) * 6, 0.0), x_)
                text(p, u[0] + (2 if word == "Street" else -2), u[1] + (3 if word == "Street" else 1), word, "drawing_label", 0, "l" if word == "Street" else "r")
    A.log("%.0f x %.0f mm drawn per step, room for %.0f x %.0f" % ((hi - lo)[0] * k, (hi - lo)[1] * k, w, h))
    doc.save(os.path.join(out, "idea.pdf"), garbage=4, deflate=True)


def sun(key, todo, out, px):
    W, H = [float(v) for v in A.arg("--box", "152.2x76").split("x")]
    R, _v = view(A.SHEET[key].get("az", -45))
    a = math.radians(90 - ROT[key])                                 # north in the axes of the building file
    north = np.array((math.cos(a), math.sin(a), 0))
    d = fitz.open()
    p = d.new_page(width=W * MM, height=H * MM)
    parts = [(P, A.fill(q), False, q) for P, c, q, loose, lo, _h, _f in todo if not loose]
    tall = H > W                                                    # a high box: December below June
    w, H = (W, H / 2 - 3) if tall else (W / 2 - 1, H)
    S = [(day, h, -north * math.cos(math.radians(h)) + (0, 0, math.sin(math.radians(h)))) for day, h in (("21 June", 90 - LAT + TILT), ("21 December", 90 - LAT - TILT))]
    q = np.concatenate([P.reshape(-1, 3) for P, *_ in parts])
    q = np.concatenate([q] + [q - s * (q[:, 2:] / s[2]) for _d, _h, s in S]) @ R.T                     # building and both shadows
    frame = (q.min(0), q.max(0))
    k = min(1.6 if tall else 0.80, w / (frame[1] - frame[0])[0], (H - 22) / (frame[1] - frame[0])[1])
    for i, (day, h, s) in enumerate(S):
        I, *_ = A.render(day, [parts], R, s, k, w, H - 22, px, ground=0.0, frame=frame)
        x, y = (0, i * (H + 1)) if tall else (i * (w + 2), 0)
        put(p, I, x, y + 15, w, H - 22, out, "_" + day.replace(" ", "_"))
        text(p, x, y + 5, day, "drawing_label", 1)
        text(p, x, y + 11, "noon, sun %.0f° high" % h, "drawing_label")
        A.log("%s: sun %.1f degrees high, a wall 6 m high casts %.1f m" % (day, h, 6 / math.tan(math.radians(h))))
    text(p, 0, (H + 1 if tall else 0) + min(H - 1, 15 + (frame[1] - frame[0])[1] * k + 8), "Shadows of the building alone, without trees", "small_room")
    d.save(os.path.join(out, "sun_and_shade.pdf"), garbage=4, deflate=True)


def whole(key, todo, out, px):
    """the finished building alone, for the design steps of the concept sheet; --k = mm per m, the same for the pictures that stand side by side;
    --parts 0:100,250:400 = buildings that stand far apart, by x in the file, drawn one under the other"""
    W, H = [float(v) for v in A.arg("--box", "115.5x121").split("x")]
    R, v = view(float(A.arg("--az", -20)))
    sun = -v * 0.35 + R[0] * -0.80
    sun = np.array([sun[0], sun[1], math.tan(math.radians(48)) * math.hypot(sun[0], sun[1])])
    parts = [(P, A.fill(q), False, q) for P, _c, q, loose, _lo, _h, _f in todo if not loose]
    ranges = [[float(v) for v in r.split(":")] for r in A.arg("--parts", "-9999:9999").split(",")]
    cut = lambda P, a, b: P[(P[:, :, 0].mean(1) >= a) & (P[:, :, 0].mean(1) < b)]
    groups = [[(q,) + t[1:] for t in parts for q in [cut(t[0], a, b)] if len(q)] for a, b in ranges]
    shade = [np.concatenate([q, q - sun * (q[:, 2:] + 0.1) / sun[2]]) @ R.T for q in (np.concatenate([P.reshape(-1, 3) for P, *_ in g]) for g in groups)]
    box = [(q.min(0), q.max(0)) for q in shade]                      # building and its shadow
    k = float(A.arg("--k", 0)) or min(min((W - 3) / (b - a)[0] for a, b in box), (H - 4 * len(box)) / sum((b - a)[1] for a, b in box))
    I = [A.render("whole", [g], R, sun / np.linalg.norm(sun), k, W, (b - a)[1] * k + 3, px, ground=-0.1, frame=(a, b))[0] for g, (a, b) in zip(groups, box)]
    A.log("%.2f mm per m, %d building(s), %.0f mm high in all" % (k, len(I), sum(len(q) for q in I) / px))
    if sum(len(q) for q in I) > H * px or max((b - a)[0] for a, b in box) * k > W:
        A.log("FLAG larger than the box of %.0f x %.0f mm" % (W, H))
    P, gap = np.full((int(H * px), int(W * px), 3), 255.0), (int(H * px) - sum(len(q) for q in I)) // (len(I) + 1)
    y = gap
    for q in I:
        P[max(y, 0):max(y, 0) + len(q)] = q[:len(P) - max(y, 0)]
        y += len(q) + gap
    Image.fromarray(P.astype(np.uint8)).resize((P.shape[1] // 2, P.shape[0] // 2), Image.BOX).save(os.path.join(out, "whole_%s.png" % key))


if __name__ == "__main__":
    t0 = time.time()
    key, out = A.arg("--building"), os.path.abspath(A.arg("--out", "building_systems"))
    os.makedirs(out, exist_ok=True)
    todo, _low = A.sort_parts(A.arg("--model"), A.SHEET[key]["levels"])
    {"roof": roof, "sun": sun, "idea": moves if "path" in IDEA.get(key, {}) else court if "ways" in IDEA.get(key, {}) else idea, "whole": whole}[A.arg("--what")](key, todo, out, 2 * float(A.arg("--dpi", 300)) / 25.4)
    A.log("RESULT ok, %.0f s" % (time.time() - t0) if not A.FLAGS else "RESULT %d flags" % len(A.FLAGS))
