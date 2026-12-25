# -*- coding: utf-8 -*-
"""bergama_design_steps_v1.py  (24 Dec 2026): concept sheet A0-2, the row of design steps. Aras on draft v3: "they dont explain
and really poor in the how they are shown". Three steps on ONE map with ONE set of pens (green = planted, sand = paved, blue =
water), so each step can be compared with the one before it; the fourth shows the N6 building before and after. Nothing is
drawn by hand: October = the vector plan of the booklet (page 21, 1:5,000), November = the picture of the Panel II masterplan,
split by colour, December = the masterplan SVG. All three are laid on the survey frame:
  October   building outlines of the page against the survey's (offsets OCT)
  November  similarity fitted on the stream, checked on the monuments, bridges and the study area (NOV)
Prints the planted area of November and December inside the study area, with the range of the colour limit.
python bergama_design_steps_v1.py --booklet SUBMISSION_SON.pdf --basemap basemap_layers.json --svg <masterplan.svg>
  --before n6_two.jpg --after n6_one.jpg --out DIR
Writes step_1_october.pdf .. step_4_n6.pdf. Works when the log ends with "RESULT ok"."""
import io, json, os
import numpy as np
import fitz
from lxml import etree
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import bergama_concept_layers_v1 as C
import bergama_site_maps_v1 as S1
import bergama_section_zones_v1 as Z
from bergama_site_maps_v1 import INK, GREY, MM, Sheet, arg, fr, legend, log, pen, rgb, rings_of

W, H = 192.8, 66.0                                                 # mm, the box without its title
X0, X1, Y0, Y1 = -5.0, 2875.0, 5.0, 535.0                         # m, the part of the survey frame that is shown
K = W / (X1 - X0)                                                  # mm per m
MAP_H = (Y1 - Y0) * K
PT = 5000 * 0.0254 / 72                                            # m per pt on the October page
OCT = [(fitz.Rect(40, 85, 861, 385), (0.5, 0)), (fitz.Rect(40, 419, 861, 720), (1397.5, 0))]        # row on the page, its corner in the frame
MATCH = 1423.0                                                     # m, the match line between both rows
OCT_GREEN = ("D8DCCC", "CED3BF", "C6CCB5", "BEC6AC", "B8C0A3", "B1BC9C", "ACB795")                  # planting gradient, without its two faintest steps
OCT_TREE = ("637F48", "3E6D5E", "AAB98A", "9FA881", "95A77E", "7D9A8B")
NOV = (0.772543099, 0.00232798657, -23.4896379, -9.10345090)       # quarter-size mask px -> quarter-size picture px: scale, turn, shift
PX = 2.0                                                           # masterplan units per px of the November mask
NODES = {"N1": 465, "N2": 1190, "N3": 1700, "N4": 2380, "N5": 3670, "N6": 4705}                     # masterplan x of the six places
SAY = {"step_1_october": ["Planting on both banks ties the stream, the town and the", "monuments into one ecological corridor."],
       "step_2_november": ["Six places open the town to the water. The feedback:", "too much paving, too little green."],
       "step_3_december": ["The six places stay, inside one green landscape: about twice", "the planted ground. Paving is left for paths and squares."],
       "step_4_n6": ["The critique asked for one building instead of two: laboratory,", "education and public wing now meet under one roof."]}


def m2mm(p):
    return (np.asarray(p, float) - (X0, Y0)) * K


def on(p):
    """masterplan units -> mm"""
    return m2mm(fr(np.asarray(p, float) @ Z.M.T + Z.E0))


def polys(gs):
    for g in gs:
        for q in getattr(g, "geoms", [g]):
            if q.geom_type == "Polygon" and not q.is_empty:
                yield q


def sheet(name, study):
    """the town in light grey"""
    s = Sheet(name, W, H)
    win = box(X0, Y0, X1, Y1)
    for q in S1.BASE["layers"]["buildings"]:
        p = fr(q[1]) if q[0] and len(q[1]) > 2 else None
        if p is not None and p[:, 0].max() > X0 and p[:, 0].min() < X1 and p[:, 1].max() > Y0 and p[:, 1].min() < Y1:
            g = Polygon(p).buffer(0).intersection(win)
            for r in polys([g]):
                s.poly([m2mm(r.exterior.coords)], pen("room_public")[0], None)
    return s


def close(s, name, leg, study, marks):
    for c in study:
        s.poly([on(np.array(c.exterior.coords))], None, GREY, 0.13, dash="[3 2] 0")
    if marks:
        for n, x in NODES.items():
            y = unary_union(study).intersection(box(x - 5, -500, x + 5, 3000)).bounds[1]
            a, b = on([(x, y)])[0]
            s.text(a, b - 1.2, n, "drawing_label", bold=True, al="c", halo=True)
    y = MAP_H + 6.0
    legend(s, 0, y, leg, 999)
    for i, w in enumerate(SAY[name]):
        s.text(0, y + 8.5 + 6.0 * i, w, "caption")
    s.save()


def mask(gs, w, h):
    im = Image.new("L", (w, h))
    d = ImageDraw.Draw(im)
    for q in polys(gs):
        d.polygon([tuple(v) for v in np.array(q.exterior.coords)[:, :2] / PX], fill=1)
        for r in q.interiors:
            d.polygon([tuple(v) for v in np.array(r.coords)[:, :2] / PX], fill=0)
    return np.asarray(im) > 0


def picture(s, zone, g, base, colour):
    """the study area in one colour with the planted ground on it, smooth edges"""
    up = lambda m: np.clip((nd.gaussian_filter(np.kron(m, np.ones((3, 3), np.float32)), 2.5) - 0.5) * 4 + 0.5, 0, 1)[..., None]
    a = up(g)
    im = np.concatenate([(np.array(base) * (1 - a) + np.array(colour) * a) * 255, up(zone) * 255], -1).round().astype(np.uint8)
    f = io.BytesIO()
    Image.fromarray(im).save(f, "PNG")
    p, q = on([(0, 0), (g.shape[1] * PX, g.shape[0] * PX)]) * MM
    s.flush()
    s.pg.insert_image(fitz.Rect(p[0], p[1], q[0], q[1]), stream=f.getvalue())


def november(study, water):
    """planted and paved ground of the Panel II picture inside the study area"""
    k, r, tx, ty = NOV
    f = PX / 4 * 4
    w, h = 3614, 722
    im = Image.open(os.path.join(Z.KDATA, "masterplan_november_panel2.png")).convert("RGB")
    im = im.transform((w, h), Image.AFFINE, (k * f, -r * f, tx * 4, r * f, k * f, ty * 4), Image.BICUBIC)
    a = np.asarray(im).astype(np.float32)
    zone, wat = mask(study, w, h), mask(water, w, h)
    inner = nd.binary_erosion(zone, iterations=6)                  # the tint of the town outside bleeds over the line
    light = (a.max(2) + a.min(2)) / 2

    def green(t, d):
        g = inner & ~wat & (a[..., 1] >= a[..., 2] + d) & (light < t) & (a[..., 1] >= a[..., 0] - 14)
        g = nd.binary_opening(nd.binary_closing(g, iterations=2), iterations=1)
        l, n = nd.label(g)
        return np.isin(l, 1 + np.nonzero(nd.sum(g, l, range(1, n + 1)) > 25)[0]) & inner & ~wat
    ha = (PX * Z.U) ** 2 / 1e4
    g = green(195, 6)
    log("November: planted %.1f ha (%.1f to %.1f with other colour limits) of %.1f ha dry ground in the study area" % (
        g.sum() * ha, green(180, 8).sum() * ha, green(205, 6).sum() * ha, (zone & ~wat).sum() * ha))
    return zone, g


def main():
    log("bergama_design_steps_v1")
    os.makedirs(S1.OUT, exist_ok=True)
    root = etree.parse(arg("--svg"), etree.XMLParser(huge_tree=True)).getroot()
    sh = lambda l, a=3, t=None: Z.shapes(root, l, a, t)
    water, pave, green = sh("su_outline", 20), sh("hardscape_general_circulation", 4), Z.lawns(root)
    heritage = sh("tarihi", 10, Z.monument)
    houses = sh("_proposed_buildings", 50, lambda i, f: i.startswith("bina") or i in ("nil", "hub_from_archicad", "begum", "n6_roof"))
    canopy, n6 = sh("kanopi", 4), Polygon(json.load(open(os.path.join(Z.KDATA, "n6_outline_v1.json"), encoding="utf-8"))["outline"])
    inv = np.linalg.inv(Z.M)
    study = [Polygon((np.array(c, float)[:, :2] - Z.E0) @ inv.T) for c in S1.BASE["calisma"]]
    zone = unary_union(study)
    G, D, B, T_ = pen("lawn")[0], pen("deck")[0], pen("water")[0], pen("tree")[0]
    put = lambda s, gs, f, l=None, mm=0.1: [s.poly([on(np.array(r.coords)[:, :2]) for r in [q.exterior] + list(q.interiors)], f, l, mm, True) for q in polys(gs)]
    leg = {"g": ("area", G, None, "Planted"), "d": ("area", D, None, "Paved"), "w": ("area", B, None, "Stream"), "t": ("area", T_, None, "Trees"),
           "h": ("area", *pen("heritage"), "Heritage"), "b": ("area", INK, None, "New buildings"), "c": ("area", pen("marker")[0], None, "Canopies")}

    # ---- October
    s = sheet("step_1_october", study)
    page = fitz.open(arg("--booklet"))[20].get_drawings()
    n = [0, 0]
    for i, (row, o) in enumerate(OCT):
        half = box(X0, Y0, MATCH, Y1) if i == 0 else box(MATCH, Y0, X1, Y1)
        for cols, f in ((OCT_GREEN, G), (("C6D2CF",), B), (OCT_TREE, T_)):
            for q in page:
                if not q["fill"] or "%02X%02X%02X" % tuple(round(255 * v) for v in q["fill"]) not in cols or not row.intersects(q["rect"]) or q["rect"].width > 1.6 * row.width:
                    continue
                gs = [Polygon((np.array(r) - row.tl) * PT + o).buffer(0) for r in rings_of(q["items"]) if len(r) > 2]
                for g in polys([unary_union(gs).intersection(half)]) if gs else []:
                    s.poly([m2mm(r.coords) for r in [g.exterior] + list(g.interiors)], f, None, eo=True)
                n[i] += 1
    log("October: %d and %d shapes in the two rows" % tuple(n))
    put(s, heritage, *pen("heritage"))
    close(s, "step_1_october", [leg[k] for k in "gtwh"], study, False)

    # ---- November
    s = sheet("step_2_november", study)
    picture(s, *november(study, water), D, G)
    put(s, water, B)
    put(s, heritage, *pen("heritage"))
    close(s, "step_2_november", [leg["g"], ("area", D, None, "Paved or built"), leg["w"], leg["h"]], study, True)

    # ---- December
    s = sheet("step_3_december", study)
    lawn = unary_union([q.buffer(0) for q in green])
    dry = lawn.intersection(zone).difference(unary_union([q.buffer(0) for q in water + houses + [n6]]))
    log("December: planted %.1f ha in the study area, buildings taken off; %.1f ha on the whole masterplan" % (dry.area * Z.U ** 2 / 1e4, lawn.area * Z.U ** 2 / 1e4))
    put(s, pave, D)
    put(s, green, G)
    put(s, water, B)
    C.on, C.W, C.H = on, W, H                                     # the masterplan's own trees, laid on this map
    s.flush()
    for q in C.pictures(root, "agac", T_):
        s.pg.insert_image(fitz.Rect(0, 0, W * MM, H * MM), stream=q)
    put(s, canopy, pen("marker")[0])
    put(s, houses + [n6], INK)
    s.flush()
    for q in C.pictures(root, "begum", INK, 1.0, "roof"):             # her house is a picture in the masterplan
        s.pg.insert_image(fitz.Rect(0, 0, W * MM, H * MM), stream=q)
    put(s, heritage, *pen("heritage"))
    close(s, "step_3_december", [leg[k] for k in "gtdbc"], study, True)

    # ---- N6 before and after: the drawing of each model, its white roofs in the pen of new roofs
    s = Sheet("step_4_n6", W, H)
    roof, hgt = np.array(pen("timber")[0]) * 255, 43.0
    for i, (key, word) in enumerate((("--before", "Two buildings"), ("--after", "One building"))):
        a = np.asarray(Image.open(arg(key)).convert("RGB")).astype(np.float32)
        lab, _ = nd.label(a.min(2) > 225)
        out = lab == lab[0, 0]
        a[(lab > 0) & ~out] *= roof / 255
        ys, xs = np.nonzero(a.min(2) < 200)
        a = a[max(ys.min() - 8, 0):ys.max() + 8, max(xs.min() - 8, 0):xs.max() + 8]
        f = io.BytesIO()
        Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f, "JPEG", quality=93)
        w = hgt * a.shape[1] / a.shape[0]
        x = W * (0.25 + 0.5 * i) - w / 2
        s.pg.insert_image(fitz.Rect(x * MM, 0, (x + w) * MM, hgt * MM), stream=f.getvalue())
        s.text(4 if i == 0 else W / 2 - 9, 4.5, word, "drawing_label", bold=True, halo=True)
    s.poly([[(W / 2 - 7, 22), (W / 2 + 5, 22)]], None, INK, 0.35, close=False)
    s.poly([[(W / 2 + 8, 22), (W / 2 + 5, 20.6), (W / 2 + 5, 23.4)]], INK)
    for i, w in enumerate(SAY["step_4_n6"]):
        s.text(0, MAP_H + 14.5 + 6.0 * i, w, "caption")
    s.save()
    log("RESULT ok: 4 steps")


S1.OUT = os.path.abspath(arg("--out", "design_steps"))
if __name__ == "__main__":
    main()
