# -*- coding: utf-8 -*-
"""bergama_valley_view_v1.py  (23 Dec 2026): the big view on the analysis sheet A0-1, in the board colours.
It is the group's own axonometric "Heights and enclosure" (booklet SUBMISSION_SON.pdf page 3, 117,000 shapes: survey ground, real building heights,
mapped tree crowns). No shape is moved: each colour of its legend gets the board pen of the same element, the number dots are replaced by names.
python bergama_valley_view_v1.py --booklet SUBMISSION_SON.pdf --basemap basemap_layers.json --out DIR
Works when the log ends with "RESULT ok". Needs PyMuPDF and numpy."""
import os
import numpy as np
import fitz
import bergama_site_maps_v1 as M
from bergama_site_maps_v1 import INK, GREY, T, Sheet, arg, legend, log, pen, rgb, rings_of

W, H = 520.0, 255.0                                                # mm, the box on the sheet
AXO = fitz.Rect(63, 160, 1128, 670)                                # pt, the drawing on the booklet page
K = W / AXO.width                                                  # mm per pt


def mix(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


HOME, SHOP, MIXED, CIVIC, OLD = pen("existing")[0], pen("marker")[0], pen("route")[0], GREY, INK                 # heritage black as on the maps, its walls lighter than the roof
# booklet colours of one building class: top, second top, side in light, side in shade
CLASS = [(("D6C08E", "BEA365", "937837", "746544"), HOME), (("CC9A52", "BA7F2B", "8B5F25", "704F1F"), MIXED), (("BC6F45", "B15426", "853C1C", "693517"), SHOP),
         (("8C7189", "7E5C79", "61405D", "4A3747"), CIVIC), (("6F6B62", "5F5A50", "474138", "383530"), CIVIC),
         (("8B3A40", "851C2C", "67081C", "46171D"), OLD), (("4C2528", "4B161C", "351217", "270E11"), OLD)]
LIGHT, DARK = pen("shadow")[0], pen("edge")[1]                     # wall in light, wall in shade
COL = {}
for (top, top2, side, shade), f in CLASS:
    light, dark = (LIGHT, DARK) if f == HOME else (mix(f, (1, 1, 1), 0.3), mix(f, (1, 1, 1), 0.16)) if f == OLD else (mix(f, INK, 0.22), mix(f, INK, 0.42))
    COL.update({top: f, top2: f, side: light, shade: dark})
TONES = [INK, GREY, pen("shadow")[0], pen("existing")[0], pen("paving")[0], (1, 1, 1)]
COL.update({"EFEEE7": pen("paving")[0], "FBFAF3": (1, 1, 1), "FFFFFF": (1, 1, 1), "B0AD9D": INK, "847E75": INK, "949182": pen("contour")[1],
            "5D808E": pen("water")[0], "91ADB4": pen("water")[0], "88A1A4": pen("water")[0], "4D727A": pen("water")[1], "C1D4DC": pen("water")[0], "8C9A6A": pen("lawn")[0]})
NAMES = [("Ulu Cami", (279, 288), (330, 178)), ("Ulucami bridge", (270.5, 303), (125, 192)), ("Red Hall", (446, 349), (470, 245)), ("Üç Kemer bridge", (494, 388), (560, 285)),
         ("Old town", None, (440, 212)), ("Industrial area", None, (800, 655))]


def colour(h):
    if h in COL:
        return COL[h]
    r, g, b = rgb(h)
    if g >= r and g > b:                                           # crowns: the dark and the light green of the table
        return pen("lawn")[0] if g > 0.56 else pen("tree")[0]
    v = 0.3 * r + 0.59 * g + 0.11 * b                              # anything else: the nearest grey of the table
    return min(TONES, key=lambda t: abs(t[1] - v))


def main():
    log("bergama_valley_view_v1")
    doc = fitz.open(arg("--booklet"))
    s = Sheet("big_view_of_the_valley", W, H)
    at = lambda q: (np.asarray(q, float) - (AXO.x0, AXO.y0)) * K
    n, dots, other = 0, 0, {}
    for q in M.drawings(doc, 3):
        r = q["rect"]
        if not AXO.contains(r):
            continue
        h = "%02X%02X%02X" % tuple(round(255 * v) for v in q["fill"])
        if q["seqno"] > 116900 and 10 < r.width < 12 and 11 < r.height < 15:   # the page draws its number dots last, each with a white ring
            dots += 1
            continue
        s.poly([at(v) for v in rings_of(q["items"])], colour(h), None, eo=bool(q.get("even_odd")))
        n += 1
        if h not in COL:
            other[h] = other.get(h, 0) + 1
    log("%d shapes, %d number dots left out, %d colours without an own class" % (n, dots, len(other)))
    s.flush()
    for name, p, t in NAMES:
        x, y = at(t)
        if p:
            a = at(p)
            s.poly([[(x, y + 1.2), tuple(a)]], None, INK, 0.25, close=False)
            s.dot(a[0], a[1], 1.0, INK, INK)
        s.text(x, y, name, "caption", bold=True, al="c", halo=True)
    y = H - 27
    s.text(0, y, "The Selinos through Bergama", "drawing_title", bold=True)
    legend(s, 0, y + 9, [("area", HOME, GREY, "Homes and others"), ("area", SHOP, GREY, "Shops"), ("area", MIXED, GREY, "Shop below, home above"), ("area", CIVIC, GREY, "Civic, industry"),
                         ("area", OLD, INK, "Heritage and worship"), ("area", *pen("water"), "Stream"), ("area", pen("tree")[0], pen("tree")[1], "Trees")], 190)
    s.save()
    log("RESULT ok: valley view")


M.OUT = os.path.abspath(arg("--out", "valley_view"))
if __name__ == "__main__":
    os.makedirs(M.OUT, exist_ok=True)
    main()
