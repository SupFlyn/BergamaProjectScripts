# -*- coding: utf-8 -*-
"""bergama_river_link_v1.py (23 Dec 2026): "Link to the river" for a student sheet: the way from the street over the court to the stream, on the masterplan.
  python bergama_river_link_v1.py --building begum --model begum.glb --svg <masterplan.svg> --print master_print.pdf --basemap basemap_layers.json --out DIR
--print = the masterplan as PDF, written by bergama_urban_board_svg (cached\\bergama_urban_board\\master_print.pdf); --svg = the same masterplan.
The masterplan stays as drawn, only paler. The ways are measured, not drawn by hand: shortest way over the paving of the masterplan, kept to the
middle of the path; street = where the paving ends at the town side. Closed = rooms of the ground
floor (rooms_<building>.json) at the place of MB_TABLE, so one may walk under a bridge.
Works when link_to_the_river.pdf is written and the log has no FLAG. Needs PyMuPDF, numpy, scipy, shapely, lxml, svgpathtools, trimesh."""
import heapq
import io
import math
import os
import sys

import numpy as np
import pymupdf as fitz
from lxml import etree
from PIL import Image
from scipy import ndimage as nd
from shapely import contains_xy
from shapely.geometry import Point, Polygon, box
from shapely.ops import nearest_points, unary_union

import bergama_building_axo_v1 as A
import bergama_building_systems_v1 as B
import bergama_section_zones_v1 as Z
import bergama_site_maps_v1 as S1
from bergama_site_maps_v1 import INK, MM, T, Sheet, arg, log, pen

W, H = 152.2, 76.0
VB = Z.PLAN["artboard"][0]                                                   # width of the masterplan drawing in its units
# place on the site (MB_TABLE of the site model script), offset of the render model, court (or another starting point: say = its name; at = its place in the window, win = width of the window in m) in model m
PLACE = {"begum": {"origin": (30523.937, 31516.079), "rot": 321.588, "offset": (54, -77), "court": (44.0, 10.0), "file": "link_to_the_river", "at": (0.5, 0.40), "win": 230.0, "left": ("stream",),
                   # views = cameras of the pictures on the sheet (place, looks to)
                   "levels": [("±0.00 = +54.48", (76.0, 38.0))], "views": [("Title", (92.4, -67.7), (90.1, -63.4)), ("1", (-24.1, -46.1), (-11.2, -30.9))]},
         # N6: zone plan v27, model v122 in building metres; the place is a proposal, floor 0.00 = +50.20 (Aras 25 Dec 09:48 UTC: "make the building sit on 50.2"). 1:1000 in a box of 177 x 150 mm
         "n6": {"origin": (30887.153, 31207.937), "rot": 325.1244, "offset": (0, 0), "court": (57.0, -2.0), "say": "Entrance", "at": (0.52, 0.40), "win": 152.2, "file": "site_plan_1_1000", "title": "Site plan 1:1000",
                "levels": [("±0.00 = +50.20", (80.0, 26.0))],
                # the cameras (n6_whole, n6_fields of the outdoor renders) stand outside the window, (-45, -92) and (175, -34): the marks sit on their lines of sight
                "views": [("Title", (-1.8, -50.6), (51.0, 0.0)), ("3", (129.1, -3.4), (121.0, 2.0))]},
         "hub": {"origin": (29695.203, 32668.687), "rot": 310.094, "offset": (14, 1), "court": (44.5, 18.5), "say": "Entrance", "street_dx": 12, "street_dy": 5.5, "at": (0.58, 0.315), "win": 261.0, "file": "link_to_the_river",
                 # two ways in, drawn as one figure: the space between the blocks and the ramp that starts there and runs along the stream front; the way to the stream is measured from the foot of the ramp
                 "figure": [(39.6, 14.0, 49.6, 28.0), (39.45, -2.2, 42.2, 21.0), (42.2, -2.2, 88.7, 0.2)], "tip": ((88.7, -1.0), (93.2, -1.0)), "from": {"stream": (40.8, -4.0)}, "under": ("Ramp up", (90.0, -5.5)),
                 # places around the building; levels as the masterplan writes them, floor 0 = PLACE of the render script; views = cameras of the pictures on the sheet (place, looks to)
                 "names": [("Market square", (-32.0, 44.0)), ("Play area", (117.0, 8.0)), ("River walk", (66.0, -57.5))],
                 "levels": [("+89.22", (-17.0, 61.0)), ("+76.59", (50.0, -49.5)), ("±0.00 = +81.92", (85.0, 27.5))],
                 "views": [("Title", (32, -31), (48.7, 15.4)), ("1", (-8, -27), (28.4, 6.6)), ("2", (40, 71), (45.9, 22.8))]}}
CELL = 0.5                                                          # m, raster of the ways


def way(free, start, goal, cost):
    """cheapest way over the raster from start to the first goal cell"""
    D, back, q = {start: 0.0}, {}, [(0.0, start)]
    while q:
        d, c = heapq.heappop(q)
        if goal[c]:
            out = [c]
            while c in back:
                c = back[c]
                out.append(c)
            return out[::-1]
        if d > D[c]:
            continue
        for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            n = (c[0] + a, c[1] + b)
            if 0 <= n[0] < free.shape[0] and 0 <= n[1] < free.shape[1] and free[n]:
                e = d + math.hypot(a, b) * cost[n]
                if e < D.get(n, 1e18):
                    D[n], back[n] = e, c
                    heapq.heappush(q, (e, n))
    return None


def smooth(p, n=9):
    k = np.pad(np.asarray(p, float), ((n, n), (0, 0)), "edge")
    return np.stack([np.convolve(k[:, i], np.ones(2 * n + 1) / (2 * n + 1), "valid") for i in (0, 1)], 1)


def main():
    global W, H
    P = PLACE[arg("--building")]
    w0, (W, H) = W, [float(v) for v in arg("--box", "152.2x76").split("x")]
    WIN = float(arg("--win", 0)) or P.get("win", 210.0) * W / w0                              # m, width of the window; another box: same scale, another piece of the plan

    r = math.radians(P["rot"])
    R = np.array(((math.cos(r), -math.sin(r)), (math.sin(r), math.cos(r))))
    inv = np.linalg.inv(Z.M)
    plan = lambda q: ((np.asarray(q, float) + P["offset"]) @ R.T + P["origin"] - Z.E0) @ inv.T            # model m -> masterplan units
    todo, _low = A.sort_parts(arg("--model"), A.SHEET[arg("--building")]["levels"])
    roofs = [Polygon(plan(np.array(box(*q["box"]).exterior.coords))) for q in B.roof_planes(todo)]
    house = unary_union([q.buffer(0.4) for q in roofs]).buffer(-0.4)
    ground = unary_union([Polygon(plan(np.array(box(*q["rect"]).exterior.coords))) for q in A.load("rooms_%s.json" % arg("--building"))["rooms"] if q["floor"] == 0]).buffer(0.5 / Z.U)
    court = plan([P["court"]])[0]
    k = W / WIN                                                     # mm per m
    fx, fy = P.get("at", (0.5, 0.46))                                 # place of the starting point in the window
    x0, y0 = court[0] - WIN / Z.U * fx, court[1] - H / k / Z.U * fy
    win = box(x0, y0, x0 + WIN / Z.U, y0 + H / k / Z.U)
    on = lambda p: (np.asarray(p, float) - (x0, y0)) * Z.U * k      # masterplan units -> mm
    root = etree.parse(arg("--svg"), etree.XMLParser(huge_tree=True)).getroot()
    pick = lambda layer, mina=2: unary_union([q for q in Z.shapes(root, layer, mina, None) if q.intersects(win)])
    lawn = unary_union([q for q in Z.lawns(root) if q.intersects(win)])
    water, paving, bike = pick("su_outline", 20), pick("hardscape_general_circulation"), pick("bisiklet_yolu")
    c = CELL / Z.U
    nx, ny = int(WIN / CELL), int(H / k / CELL)
    X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * c, y0 + (np.arange(ny) + .5) * c)
    on_ = lambda g: contains_xy(g, X, Y)
    grey = on_(paving)
    lab, _n = nd.label(nd.binary_opening(~(grey | on_(lawn) | on_(house) | on_(water) | on_(bike)), iterations=2))
    town = np.argmax(np.bincount(lab[:ny // 3][lab[:ny // 3] > 0])) if lab[:ny // 3].any() else -1
    free = ~(on_(lawn) | on_(ground) | on_(water) | (lab == town))  # one may walk under the bridge of the first floor
    room = nd.distance_transform_edt(free) * CELL                   # m to the next edge
    cost = 1 + 2.0 / np.maximum(room, 0.25)
    start = (int((court[1] - y0) / c), int((court[0] - x0) / c))
    if not free[start]:
        log("FLAG the court point is not on paving")
    street = nd.binary_dilation(lab == town, iterations=4) & grey
    s = Sheet(P["file"], W, H)
    pdf = fitz.open(arg("--print"))[0]
    u = pdf.rect.width / VB
    pic = pdf.get_pixmap(clip=fitz.Rect(x0 * u, y0 * u, (x0 + WIN / Z.U) * u, (y0 + H / k / Z.U) * u), matrix=fitz.Matrix(300 / 72 * W * MM / (WIN / Z.U * u), 300 / 72 * W * MM / (WIN / Z.U * u)))
    im = np.frombuffer(pic.samples, np.uint8).reshape(pic.height, pic.width, 3).astype(np.float32)
    PX, PY = np.meshgrid(x0 + (np.arange(pic.width) + .5) * WIN / Z.U / pic.width, y0 + (np.arange(pic.height) + .5) * H / k / Z.U / pic.height)
    veil = np.where(contains_xy(house.buffer(1.8 / Z.U), PX, PY), 0.0, 0.45)[:, :, None]                  # paler everywhere but on the building
    b = io.BytesIO()
    Image.fromarray((im * (1 - veil) + 255 * veil).astype(np.uint8)).save(b, "JPEG", quality=90, dpi=(300, 300))
    s.pg.insert_image(s.pg.rect, stream=b.getvalue())
    ring = lambda g: [[on(np.array(e.coords)[:, :2]) for e in [q.exterior] + list(q.interiors)] for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and not q.is_empty]
    for g in ring(bike.intersection(win)):
        s.poly(g, *pen("bike"), 0.1, True)
    mark = pen("marker")[0]
    ends = {}
    for name, goal in (("street", street & free), ("stream", on_(bike.buffer(1.5).intersection(water.buffer(40 / Z.U))))):
        first = start
        if name in P.get("from", {}):
            f = plan([P["from"][name]])[0]
            first = (int((f[1] - y0) / c), int((f[0] - x0) / c))
            near = nd.label(free)[0] == nd.label(free)[0][start]        # the paving one can reach from the court
            step, spot = nd.distance_transform_edt(~near, return_indices=True)
            log("start to the %s moved %.1f m to the nearest paving" % (name, step[first] * CELL))
            if step[first] * CELL > 3:
                log("FLAG the starting point to the %s is not on paving" % name)
            first = tuple(int(v) for v in spot[:, first[0], first[1]])
        q = way(free | goal, first, goal, cost)
        if q is None:
            log("FLAG no way over the paving to the %s" % name)
            continue
        p = smooth([(x0 + (i + .5) * c, y0 + (j + .5) * c) for j, i in q])
        m = np.linalg.norm(np.diff(p, axis=0), axis=1).sum() * Z.U
        m_ = on(p)
        s.poly([m_], None, mark, 1.2, close=False)
        d = m_[-1] - m_[-8]
        d /= np.linalg.norm(d)
        s.poly([[m_[-1] + d * 3.2, m_[-1] + (-d[1] * 2, d[0] * 2), m_[-1] - (-d[1] * 2, d[0] * 2)]], mark)
        ends[name] = (p, m)
        log("start to %s: %.0f m along the paving" % ("the street" if name == "street" else "the cycle path at the stream", m))
    if "stream" in ends:
        a = Point(ends["stream"][0][-1])
        b = nearest_points(a, water)[1]
        log("from there to the water's edge: %.0f m; house to water, straight: %.0f m" % (a.distance(b) * Z.U, house.distance(water) * Z.U))
    q = on([court])[0]
    if "figure" in P:
        g = unary_union([Polygon(on(plan(np.array(box(*b).exterior.coords)))) for b in P["figure"]])
        s.poly([list(g.exterior.coords)], mark, INK, 0.25)
        a, b = on(plan(P["tip"]))
        n = np.array((-(b - a)[1], (b - a)[0])) / np.linalg.norm(b - a) * 2.2
        s.poly([[a + n, b, a - n]], mark, INK, 0.25)
        t = on(plan([P["under"][1]]))[0]
        s.text(t[0], t[1] + 1.5, P["under"][0], "drawing_label", bold=True, al="c", halo=True)
        q = (q[0], on(plan([(44.5, 28.0)]))[0][1] + 1.5)
    else:
        s.dot(*q, 2.2, INK, mark, 0.25)
    s.text(q[0], q[1] - 4, P.get("say", "Court"), "drawing_label", bold=True, al="c", halo=True)
    for name, (p, m) in ends.items():
        i = len(p) // 2 if name == "stream" else len(p) * 4 // 5
        t = on(p[i:i + 1])[0]
        s.text(t[0] + (3 if name == "stream" else -3), t[1] + 1.5, "%.0f m" % m, "drawing_label", al="l" if name == "stream" else "r", halo=True)
        t = on(p[-1:])[0]
        left = name in P.get("left", ())
        s.text(t[0] + (-4 if left else 4) + (P.get("street_dx", 0) if name == "street" else 0), t[1] + (4.5 if name == "stream" else P.get("street_dy", 2.5)), "Stream" if name == "stream" else "Street", "drawing_label", bold=True, al="r" if left else "l", halo=True)
    if "title" in P:
        s.text(3, H - 3, P["title"], "drawing_title", halo=True)
    for t, p in P.get("names", []):
        x, y = on(plan([p]))[0]
        s.text(x, y, t, "drawing_label", al="c", halo=True)
    for t, p in P.get("levels", []):
        x, y = on(plan([p]))[0]
        s.text(x, y, t, "small_room", al="c", halo=True)
    for t, p, to in P.get("views", []) if arg("--views", "1") == "1" else []:                             # eye point with its opening, number of the picture beside it
        a, b = on(plan([p, to]))
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array((-d[1], d[0]))
        s.poly([[a, a + d * 7 + n * 3.6, a + d * 7 - n * 3.6]], INK)
        s.dot(*a, 1.0, INK, INK)
        q = a - d * 3.6
        s.text(q[0], q[1] + 1.75, t, "drawing_label", bold=True, al="c", halo=True)
        if not (3 < q[0] < W - 3 and 3 < q[1] < H - 1):
            log("FLAG viewpoint %s is outside the window" % t)
    s.box(0, 0, W, H, pen("edge")[1])
    S1.scale_north(s, W - 2, H - 3, WIN * 1000 / W, 20)
    S1.north(s, W - 8, 11)
    s.save()
    log("RESULT ok")


if __name__ == "__main__":
    S1.OUT = os.path.abspath(arg("--out", "river_link"))
    os.makedirs(S1.OUT, exist_ok=True)
    main()
