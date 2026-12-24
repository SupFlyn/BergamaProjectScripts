# -*- coding: utf-8 -*-
"""bergama_site_sections_v1.py  (23 Dec 2026): the row of four site sections on the analysis sheet A0-1, in the board colours, 1:500.
The four cuts that cross the stream (S1, S7, S8, S4, upstream to downstream), each 97.5 m wide around the water, all with the bazaar side on the left.
Ground, buildings and trees are the group's own section drawings (booklet SUBMISSION_SON.pdf pages 4 and 5): only colours, scale and window change.
Levels come from kit/Data/bergama_12sectionsRhino_data.py. The booklet drew the bed of S4 at +42.48; that level was replaced by the surveyed +43.59
on 31 Oct, so this script raises the bed there.
The ground is white with one thick line along the terrain (Aras, 23 Dec 2026: "ground terrain as a thick line"), pen "ground" of the table.
python bergama_site_sections_v1.py --booklet SUBMISSION_SON.pdf --basemap basemap_layers.json --out DIR
Works when the log ends with "RESULT ok". Needs PyMuPDF, numpy, opencv, shapely."""
import os
import numpy as np
import cv2
import fitz
from shapely.geometry import LineString, Polygon, box as rect
from shapely.ops import linemerge, unary_union
import bergama_site_maps_v1 as M
from bergama_site_maps_v1 import INK, GREY, MM, T, Sheet, arg, log, pen, rgb, rings_of

SCALE = 500.0
W, H = 195.0, 105.0                                                # mm of one drawing
TOP, LOW = 9.0, 9.0                                              # mm kept for the title above and the words below
GAP = 7.0
BED = 15.0                                                         # mm of ground below the bed line
GROUND_MM = M.EL["ground"]["mm"]["1:500"]
REACH = 25.0                                                       # m beside the channel where the flood level line ends at the latest: it is a level, not a flood map
# name, page, part of the page (pt), booklet scale, stream from-to (pt), bed line (pt), bed level drawn, bed, mean flow, 500-year flood, window moved right (m), words
CUTS = [("S1", 4, (103, 255, 692, 353.5), 2500, 364.60, 384.03, 347.51, 67.80, 67.80, 68.10, 72.51, 0, "Stone walls about 5 m high on both sides"),
        ("S7", 5, (66, 560, 612, 647.5), 1500, 319.52, 357.56, 637.22, 58.06, 58.06, 58.22, 61.39, 12, "Stone walls about 5 m high, a street behind one"),
        ("S8", 5, (66, 745, 612, 814.5), 1500, 321.47, 355.61, 804.52, 55.13, 55.13, 55.30, 59.12, 0, "Earth banks 2.91 m and 8.86 m above the bed"),
        ("S4", 4, (103, 758, 694, 799.5), 2500, 365.71, 404.01, 792.52, 42.48, 43.59, 43.83, 46.19, 0, "Wide bed, earth banks 3.76 m and 2.05 m high")]
GROUND = ("C3A484", "D0B699", "DDC9B0", "E9DDCB")
BEYOND = ("E9E5D4", "E3DFCC", "D3CDBF", "BBB4A7")
FAR = ("CFCAC1", "E6E3DD", "DBD6CE")
NEAR = ("DBBE96", "B3806C", "CE9D87", "D4A286", "C68871", "E6E4DF", "E8E6DF", "F5F6F4", "D1D3D8", "EAECEE", "E9D2CA", "EAE5DA")
OPENING = ("7F6049", "EFE2D0", "7F3C2F", "A09B93")
PLANT = ("9F86BE", "8C8258", "5B9E75", "928954", "64926F", "656759", "8C7189", "5E6456", "A79FAA", "B7AFC4")


def trees(doc, page, box, zoom):
    """outline of the trees, pt: they are small pictures in the booklet, so the green pixels inside those pictures are traced"""
    b, pg = fitz.Rect(box), doc[page - 1]
    px = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=b, alpha=False)
    a = np.frombuffer(px.samples, np.uint8).reshape(px.height, px.width, 3).astype(int)
    here = np.zeros(a.shape[:2], bool)
    for i in pg.get_image_info():
        x0, y0, x1, y1 = [int(round((v - o) * zoom)) for v, o in zip(i["bbox"], (b.x0, b.y0, b.x0, b.y0))]
        if x1 - x0 < 60 * zoom:
            here[max(y0, 0):max(y1 + 1, 0), max(x0, 0):max(x1 + 1, 0)] = True
    m = here & (a[:, :, 1] > a[:, :, 0]) & (a[:, :, 1] > a[:, :, 2] + 10)
    m = cv2.GaussianBlur(m.astype(np.uint8) * 255, (0, 0), zoom * 0.13)
    c, _ = cv2.findContours((m > 115).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return [cv2.approxPolyDP(q, 0.3, True)[:, 0, :] / zoom + (b.x0, b.y0) for q in c if cv2.contourArea(q) > zoom * 1.5]


def draw(doc, sheet, x, cut):
    name, page, box, booklet, s0, s1, bed_y, bed_drawn, bed, mean, flood, move, words = cut
    k = booklet / SCALE / MM                                       # booklet pt -> mm on the sheet
    b = fitz.Rect(box)
    w = Sheet(name, W, H - TOP - LOW)
    base = w.h - BED                                               # mm, where the drawn bed line stands in the window
    mid = (s0 + s1) / 2 + move * 1000 / booklet * MM
    at = lambda q: (np.asarray(q, float) - (mid, bed_y)) * k + (W / 2, base)
    lev = lambda z: base - (z - bed_drawn) * 1000 / SCALE
    by = {}
    for q in M.drawings(doc, page):
        r = q["rect"]
        if r.y0 >= b.y0 and r.y1 <= b.y1 and r.x1 > b.x0 - 6 and r.x0 < b.x1 + 6:
            by.setdefault("%02X%02X%02X" % tuple(round(255 * v) for v in q["fill"]), []).append(q)

    def put(cols, fill, line, mm=0.1):                             # letters of the booklet's own labels are left out
        for q in sorted((q for c in cols for q in by.get(c, []) if not (c == "7F3C2F" and q["rect"].width > 12 and q["rect"].height < 6)), key=lambda q: q["seqno"]):
            w.poly([at(r) for r in rings_of(q["items"])], fill, line, mm, bool(q.get("even_odd")))
    put(BEYOND, pen("paving")[0], None)
    put(FAR, pen("paving")[0], pen("contour")[1])
    T_ = trees(doc, page, box, 10)
    w.poly([at(r) for r in T_], pen("tree")[0], None, eo=True)
    put(NEAR, *pen("existing"))
    put(OPENING, pen("edge")[1], None)
    put(PLANT, pen("lawn")[0], None)
    gx0, gx1 = at((s0, 0))[0], at((s1, 0))[0]
    parts = [Polygon(at(r)).buffer(0.06) for c in GROUND for q in by.get(c, []) for r in rings_of(q["items"]) if len(r) > 2]
    parts.append(rect(-5, base + 5, W + 5, w.h + 5))               # the ground goes on below
    if bed > bed_drawn:                                            # the surveyed bed
        parts.append(rect(gx0 - 32, lev(bed), gx1 + 32, base + 5.5))
    earth = unary_union(parts).buffer(0.15).buffer(-0.15)          # joints of the booklet's hatch closed
    earth = max(getattr(earth, "geoms", [earth]), key=lambda g: g.area)
    fill, line = pen("ground")
    w.poly([np.array(earth.exterior.coords)], fill, None)
    core = earth.buffer(-GROUND_MM / 2, join_style=2)              # the upper edge of the thick line is the terrain
    core = max(getattr(core, "geoms", [core]), key=lambda g: g.area)
    ring = LineString(core.exterior.coords).intersection(rect(0.02, 0, W - 0.02, w.h - 0.02))   # sides and foot of the window stay open
    ring = linemerge(ring) if ring.geom_type != "LineString" else ring
    for g in getattr(ring, "geoms", [ring]):
        w.poly([np.array(g.coords)], None, line, GROUND_MM, close=False)
    w.flush()
    z = 4                                                          # pixels per mm
    px = w.pg.get_pixmap(matrix=fitz.Matrix(z / MM, z / MM), colorspace=fitz.csGRAY)
    solid = np.frombuffer(px.samples, np.uint8).reshape(px.height, px.stride)[:, :px.width] < 45

    def across(level):
        """from the ground on the left to the ground on the right at this level"""
        row, c = solid[int(lev(level) * z)], int((gx0 + gx1) / 2 * z)
        a, b_ = c, c
        while a > 0 and not row[a]:
            a -= 1
        while b_ < len(row) - 1 and not row[b_]:
            b_ += 1
        e = REACH * 1000 / SCALE
        return max(a / z, gx0 - e), min(b_ / z, gx1 + e)
    a, c = across(mean + 0.05)
    w.box(a, lev(mean), c, lev(bed), None, pen("water")[0])
    w.poly([[(a, lev(mean)), (c, lev(mean))]], None, pen("water")[1], 0.25, close=False)
    fa, fc = across(flood)
    w.poly([[(fa, lev(flood)), (fc, lev(flood))]], None, pen("level")[1], 0.25, close=False, dash="[4 2.5] 0")
    w.flush()
    sheet.flush()
    sheet.pg.show_pdf_page(fitz.Rect(x * MM, TOP * MM, (x + W) * MM, (TOP + w.h) * MM), w.doc, 0)
    cx = x + (gx0 + gx1) / 2
    half = M.F[False].text_length("500-year flood %+.2f" % flood, T["drawing_label"] / M.CAP * MM) / MM / 2 + 1
    top = earth.intersection(rect(cx - x - half, 0, cx - x + half, w.h)).bounds[1]                # a wall top under the words lifts them
    sheet.text(cx, TOP + min(lev(flood) - 1.6, top - 1.2), "500-year flood %+.2f" % flood, "drawing_label", halo=True, al="c")
    sheet.text(cx, TOP + lev(bed) + 5.6, "mean water %+.2f" % mean, "drawing_label", al="c")
    sheet.text(cx, TOP + lev(bed) + 11, "bed %+.2f" % bed, "drawing_label", al="c")
    e = sheet.text(x, T["drawing_title"], name, "drawing_title", bold=True)
    sheet.text(e + 4, T["drawing_title"], "1:500", "caption", GREY)
    sheet.text(x + W, T["drawing_title"], words, al="r")
    sheet.text(x, TOP + w.h + 5.5, "Bazaar side")
    sheet.text(x + W, TOP + w.h + 5.5, "Kale side", al="r")
    log("%s: water %.1f m wide at mean flow, %.2f m deep; %d trees traced" % (name, (c - a) * SCALE / 1000, mean - bed, len(T_)))


def main():
    log("bergama_site_sections_v1")
    doc = fitz.open(arg("--booklet"))
    s = Sheet("site_sections_s1_s7_s8_s4", 4 * W + 3 * GAP, H)
    for i, cut in enumerate(CUTS):
        draw(doc, s, i * (W + GAP), cut)
    x, y = 4 * W + 3 * GAP - W / 2 - 20, H - 3.5                  # scale bar under the last drawing
    s.box(x, y - 1.6, x + 20, y, INK, INK)
    s.box(x + 20, y - 1.6, x + 40, y, INK, (1, 1, 1))
    s.text(x - 1.5, y, "0", al="r")
    s.text(x + 41.5, y, "20 m")
    s.save()
    log("RESULT ok: 4 sections")


M.OUT = os.path.abspath(arg("--out", "site_sections"))
if __name__ == "__main__":
    os.makedirs(M.OUT, exist_ok=True)
    main()
