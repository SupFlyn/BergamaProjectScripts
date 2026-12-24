# -*- coding: utf-8 -*-
"""bergama_zone_plans_v1.py (24 Dec 2026): zone diagram of a whole building, floor by floor: every room as a plain coloured area with its name
and m2, no furniture, no people, no dimensions; legend with the area of each group, north arrow, river side.
Rooms with "changed" in the data get an orange line, and the legend shows the change against "before"; --clean leaves both out.
  python bergama_zone_plans_v1.py --data zone_plans_n6_v23.json --out DIR      -> <name>_zones.pdf (A2 landscape, 1:250) + <name>_zones.png
Colours = the six zone colours of 13 Dec 2026 (palette_final_2026-12-13/v4/zone_interior_v4_roles.png);
halls are white as on the 1:200 plans, because E2E1DC can hardly be told from the public DED9D2. Letters 2.5 mm or bigger.
Works when the log ends with "RESULT ok". Needs PyMuPDF and shapely."""
import json
import math
import os
import sys

import pymupdf as fitz
from shapely.geometry import box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SRC = arg("--data", "zone_plans_n6_v23.json")
D = json.load(open(SRC if os.path.isfile(SRC) else os.path.join(HERE, "..", "Data", SRC), encoding="utf-8"))
OUT = arg("--out", ".")
if "--clean" in sys.argv:                                          # the plan alone, without the marks of what changed
    D.pop("before", None)
    for r in D["rooms"]:
        r.pop("changed", None)
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
ROLE = [("calm", "Public", "DED9D2"), ("active", "Conference", "D0BFBF"), ("quiet", "Teaching, workshops", "BAC5BF"),
        ("controlled", "Labs, offices, staff", "B9C2C9"), ("circ", "Halls, corridors, stairs", "FFFFFF"), ("service", "Service, WC, stores", "CCCAC4")]
COL = {k: rgb(h) for k, _, h in ROLE}
INK, LINE, WATER, MARK = rgb("171614"), rgb("64665B"), rgb("BAC9CE"), rgb("C8602B")
W, H, K = 594.0, D.get("sheet_h", 420.0), 4.0                                        # A2 sheet, mm per m (1:250)
MM, CAP = 72 / 25.4, 0.716
FONT = [next(p for n in ns for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/liberation", "/Library/Fonts") for p in [os.path.join(d, n)] if os.path.isfile(p))
        for ns in (("arial.ttf", "LiberationSans-Regular.ttf"), ("arialbd.ttf", "LiberationSans-Bold.ttf"))]
F = [fitz.Font(fontfile=f) for f in FONT]
FLAGS = []
doc = fitz.open()
pg = doc.new_page(width=W * MM, height=H * MM)


def width(s, mm, b=0):
    return F[b].text_length(s, mm / CAP * MM) / MM


def text(x, y, s, mm, b=0, al="l", c=INK):
    x -= {"l": 0, "c": width(s, mm, b) / 2, "r": width(s, mm, b)}[al]
    pg.insert_text((x * MM, y * MM), s, fontsize=mm / CAP * MM, fontname="F%d" % b, fontfile=FONT[b], color=c)


def shape(g, fill, line, w, dash=None):
    for q in getattr(g, "geoms", [g]):
        s = pg.new_shape()
        for r in [q.exterior] + list(q.interiors):
            s.draw_polyline([(x * MM, y * MM) for x, y in r.coords])
        s.finish(fill=fill, color=line, width=w * MM, dashes=dash, closePath=True, even_odd=True, lineJoin=0)
        s.commit()


def wrap(words, w, mm):
    rows = [words[0]]
    for q in words[1:]:
        if width(rows[-1] + " " + q, mm) <= w:
            rows[-1] += " " + q
        else:
            rows.append(q)
    return rows if max(width(r, mm) for r in rows) <= w else None


def label(rects, name, area, big=4.0, edge=1.0):
    """name and m2 in the largest letters that fit into one rectangle of the room; upright rooms may be read from the right"""
    glue = lambda s: "".join("\u00a0" + c if c.isdigit() or (c in "AB" and i + 1 == len(s)) else c for i, c in enumerate(s)).replace(" \u00a0", "\u00a0").replace(" + ", " +\u00a0")
    words, m2 = glue(name).split(" "), [area.replace(" ", "\u00a0")] if area else []
    for mm, k in [(m, k) for k in (2, 1.5) for m in (4.0, 3.5, 3.0, 2.5) if m <= big]:      # k: how upright a room must be before its name is turned
        pad, step = (3.0 if mm > 3.2 else 1.0), mm * 1.5
        for turned in (0, 1):
            for x0, y0, x1, y1 in sorted(rects, key=lambda r: -(r[2] - r[0]) * (r[3] - r[1])):
                w, h = (x1 - x0, y1 - y0) if not turned else (y1 - y0, x1 - x0)
                if turned and w < k * h:
                    continue
                for rows in ((wrap(words, w - pad, mm) or [None]) + m2, wrap(words + m2, w - pad, mm) or [None]):
                    if None in rows or width(rows[-1], mm) > w - pad or (len(rows) - 1) * step + mm > h - max(pad, edge):
                        continue
                    for i, r in enumerate(q.replace("\u00a0", " ") for q in rows):
                        off = (i - (len(rows) - 1) / 2) * step + mm / 2
                        if turned:
                            pg.insert_text((((x0 + x1) / 2 + off) * MM, ((y0 + y1) / 2 + width(r, mm) / 2) * MM), r, fontsize=mm / CAP * MM, fontname="F0", fontfile=FONT[0], color=INK, rotate=90)
                        else:
                            text((x0 + x1) / 2, (y0 + y1) / 2 + off, r, mm, 0, "c")
                    return
    if area:                                                       # a very small room: its name alone
        print("NOTE %s: only the name fits, %s left out" % (name, area))
        return label(rects, name, "", big, edge)
    FLAGS.append("no room for the name %s" % name)


def floor(f, X, Y):
    """X, Y = place of the building's 0, 0 on the sheet"""
    pt = lambda x, y: (X + x * K, Y - y * K)
    R = lambda r: (X + r[0] * K, Y - r[3] * K, X + r[2] * K, Y - r[1] * K)
    for o in [o for o in D["open"] if o["floor"] == f]:
        shape(box(*R(o["rect"])), None, LINE, 0.18)
        label([R(o.get("label", o["rect"]))], o["name"], "", o.get("big", 3.0))
    for o in [o for o in D["void"] if o["floor"] == f]:
        shape(box(*R(o["rect"])), None, LINE, 0.18, "[4 3] 0")
        if o["name"]:
            label([R(o["rect"])], o["name"], "", 3.0)
    rooms = [r for r in D["rooms"] if r["floor"] == f]
    for r in rooms:
        shape(unary_union([box(*R(q)) for q in r["rects"]]).buffer(0.01, join_style=2), COL[r["role"]], INK, 0.25)
    shape(unary_union([box(*R(q)) for r in rooms for q in r["rects"]]).buffer(0.02, join_style=2), None, INK, 0.7)
    for w in [w for w in D.get("walls", []) if w["floor"] == f]:                      # inside walls that are thicker than the others
        (x0, y0), (x1, y1) = pt(*w["line"][:2]), pt(*w["line"][2:])
        pg.draw_line((x0 * MM, y0 * MM), (x1 * MM, y1 * MM), color=INK, width=0.5 * MM)
    for r in [r for r in rooms if r.get("changed")]:
        shape(unary_union([box(*R(q)) for q in r["rects"]]).buffer(-0.8, join_style=2), None, MARK, 0.7)
    for r in rooms:
        label([R(q) for q in r.get("label", r["rects"])], r["name"], "%.0f m²" % r["area"], 4.0, 2.6 if r.get("changed") else 1.0)
    for n, a, b in D["parts"]:
        x0, x1, y = X + a * K + 1, X + b * K - 1, Y - 18 * K - 6
        pg.draw_line((x0 * MM, y * MM), (x1 * MM, y * MM), color=INK, width=0.35 * MM)
        text(x0, y - 2.5, n, 4.0, 1)
    if f == 0:
        for d in D["doors"]:
            x, y = pt(*d["at"])
            a = d.get("out") or ((0, 1) if d["at"][1] == 0 else (1, 0))              # outside of the door: below, or to the right
            q = [(x + a[0], y + a[1]), (x + a[0] * 6 - a[1] * 3, y + a[1] * 6 - a[0] * 3), (x + a[0] * 6 + a[1] * 3, y + a[1] * 6 + a[0] * 3)]
            pg.draw_polyline([(u * MM, v * MM) for u, v in q], color=INK, fill=None if d.get("small") else INK, width=0.8 if d.get("small") else 0.1, closePath=True)


XM = D.get("x_min", -12)                                           # left end of the building with its terrace
X0 = (W - (117 - XM) * K) / 2 - XM * K                              # XM .. 117 in the middle of the sheet
Y0 = [30 + 18 * K, 30 + 48 * K + 36 + 18 * K]
for i, fl in enumerate(D["floors"]):
    floor(i, X0, Y0[i])
    text(X0 + 117 * K, Y0[i] - 18 * K - 8.5 - D.get("title_up", 0), "%s  1:250   %s" % (fl["name"], fl["level"]), 5.0, 1, "r")

# legend: group, m2, bar in the same scale; under the ground floor, right of the lab
lx, ly, tot = X0 + D.get("legend_x", 16) * K, Y0[0] + 28, sum(r["area"] for r in D["rooms"])
s = {k: sum(r["area"] for r in D["rooms"] if r["role"] == k) for k, _, _ in ROLE}
for i, (k, n, _) in enumerate(ROLE):
    y = ly + i * 11.0
    shape(box(lx, y, lx + 12, y + 7.5), COL[k], INK, 0.25)
    text(lx + 16, y + 5.7, n, 4.0)
    text(lx + 104, y + 5.7, "{:,.0f} m²".format(s[k]), 4.0, 0, "r")
    if "before" in D:
        d = round(s[k]) - round(D["before"][k])
        text(lx + 124, y + 5.7, ("+%d" % d if d > 0 else "\u2212%d" % -d) if d else "0", 4.0, 0, "r", MARK if d else INK)
    shape(box(lx + 131, y, lx + 131 + s[k] / 14.0, y + 7.5), COL[k], INK, 0.25)
y = ly + 6 * 11.0 + 5.7
text(lx + 16, y, "All rooms, both floors", 4.0, 1)
text(lx + 104, y, "{:,.0f} m²".format(tot), 4.0, 1, "r")
if "before" in D:
    d = round(tot) - round(sum(D["before"].values()))
    text(lx + 124, y, ("+%d" % d if d > 0 else "\u2212%d" % -d) if d else "0", 4.0, 1, "r", MARK if d else INK)
    shape(box(lx, y + 5.3, lx + 12, y + 12.8), None, MARK, 0.7)
    text(lx + 16, y + 11, "Changed room; the orange figures compare with version 115", 4.0)
# signs: entrance, north, river side
sx = lx + 68 * K
pg.draw_polyline([(u * MM, v * MM) for u, v in ((sx, ly), (sx - 3, ly + 5), (sx + 3, ly + 5))], color=INK, fill=INK, width=0.1, closePath=True)
text(sx + 8, ly + 5, "Entrance", 4.0)
if any(d.get("small") for d in D["doors"]):
    pg.draw_polyline([(u * MM, v * MM) for u, v in ((sx + 40, ly), (sx + 37, ly + 5), (sx + 43, ly + 5))], color=INK, width=0.8, closePath=True)
    text(sx + 48, ly + 5, "Emergency exit", 4.0)
a = math.radians(90 - D["turn"])                                   # north seen from the building's own x axis
n, c = (math.cos(a), -math.sin(a)), (sx, ly + 27)
q = [(c[0] + 9 * n[0], c[1] + 9 * n[1])] + [(c[0] + 7 * math.cos(math.atan2(n[1], n[0]) + t), c[1] + 7 * math.sin(math.atan2(n[1], n[0]) + t)) for t in (2.6, -2.6)]
pg.draw_circle((c[0] * MM, c[1] * MM), 9 * MM, color=INK, width=0.25 * MM)
pg.draw_polyline([(u * MM, v * MM) for u, v in (q[0], q[1], c, q[2])], color=INK, fill=INK, width=0.1, closePath=True)
text(sx + 14, c[1] + 2, "North", 4.0)
r = ly + 47
pg.draw_line((sx * MM, r * MM), (sx * MM, (r + 8) * MM), color=INK, width=0.5 * MM)
pg.draw_polyline([(u * MM, v * MM) for u, v in ((sx, r + 13), (sx - 3, r + 7), (sx + 3, r + 7))], color=INK, fill=INK, width=0.1, closePath=True)
shape(box(sx - 9, r + 14.5, sx + 9, r + 18.5), WATER, None, 0)
text(sx + 14, r + 12, "River side", 4.0)

for r in D["rooms"]:
    print("%-6s %-28s %6.1f m2  %s" % (D["floors"][r["floor"]]["name"][:6], r["name"], r["area"], r["role"]))
print("sums", {k: round(v, 1) for k, v in s.items()}, round(tot, 1))
name = os.path.basename(SRC).replace("zone_plans_", "").split("_v")[0]
os.makedirs(OUT, exist_ok=True)
doc.subset_fonts()
doc.save(os.path.join(OUT, name + "_zones.pdf"), garbage=4, deflate=True)
pg.get_pixmap(dpi=150).save(os.path.join(OUT, name + "_zones.png"))
for t in FLAGS:
    print("FLAG", t)
print("RESULT ok" if not FLAGS else "RESULT %d flags" % len(FLAGS))
