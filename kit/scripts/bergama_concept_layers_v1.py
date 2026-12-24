# -*- coding: utf-8 -*-
"""bergama_concept_layers_v1.py  (23 Dec 2026): concept sheet A0-2, the four layer diagrams "Water", "Public life", "Access",
"Landscape and heritage" (brief p2: how water, public use, access, landscape and heritage connect). Runs outside Archicad.
One view for all four: the group's own axonometric "Heights and enclosure" (booklet SUBMISSION_SON.pdf page 3) in very light
grey. On it the MASTERPLAN itself, layer by layer, laid onto the same view: every shape is read from the masterplan SVG and
carried over survey -> analysis frame -> page (the page view was fitted on the booklet's own stream, see AX below).
python bergama_concept_layers_v1.py --booklet SUBMISSION_SON.pdf --basemap basemap_layers.json --svg <masterplan.svg> --out DIR [--only water,access]
--svg = the recoloured copy (or the one with the new N6): nothing else changes when the masterplan changes.
Writes water.pdf, public_life.pdf, access.pdf, landscape_heritage.pdf (file name = box of the layout). Works when the log
ends with "RESULT ok". Needs PyMuPDF, numpy, shapely, lxml, svgpathtools, Pillow, scipy."""
import io, json, os
import numpy as np
import fitz
from lxml import etree
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import LineString
from shapely.ops import unary_union

import bergama_site_maps_v1 as S1
import bergama_section_zones_v1 as Z
from bergama_site_maps_v1 import INK, GREY, T, Sheet, arg, fr, legend, log, pen, rgb, rings_of, MM

W, H = 192.8, 91.0                                                 # mm, the box on the sheet without the 9 mm of its title, which the sheet prints
AXO = fitz.Rect(63, 160, 1128, 670)                                # pt, the drawing on the booklet page
K = W / AXO.width                                                  # mm per pt
AX = dict(o=(191.743, 202.870), ux=(0.3283785, 0.13054478), uy=(-0.24034094, 0.17836665), a=-27.0, b=12.0)     # frame m -> page pt
WHITE = (1, 1, 1)
NODES = [("N1", 0), ("N2", 0), ("N3", 0), ("N4", 0), ("N5", 0), ("N6", 0)]
SAY = {"water": ("Water", ["The edge steps down to the stream,", "so the water can rise in winter", "and drop in summer."]),
       "public_life": ("Public life", ["Six places by the water, each with", "what its part of town lacks."]),
       "access": ("Access", ["One walking and cycling route", "follows the stream and joins", "all six places."]),
       "landscape_heritage": ("Landscape and heritage", ["Planting from wet to dry ground.", "The monuments stay where they are."])}


def view(p):
    """frame m -> mm on the sheet"""
    p = np.asarray(p, float)
    q = np.array(AX["o"]) + p[:, :1] * AX["ux"] + p[:, 1:] * AX["uy"]
    q[:, 1] += AX["a"] + AX["b"] * p[:, 0] / S1.L0
    return (q - (AXO.x0, AXO.y0)) * K


def on(p):
    """masterplan units -> mm on the sheet"""
    return view(fr(np.asarray(p, float) @ Z.M.T + Z.E0))


LEFT = {"access": 72}                                               # mm from the right edge to the legend
TAGS = {"public_life": [("Connection Hub", (465, 476), (14, -7), "l"), ("Community Production Center", (3670, 825), (12, -17), "l"), ("Research + Education Centre", (4800, 350), (0, -9), "l")],
        "landscape_heritage": [("Kızıl Avlu", (2190, 700), (16, -8), "l"), ("Ulu Cami", (1140, 640), (13, -9), "l")]}


def bank_to_bank(g, stream):
    """the part of a drawn bridge between the two banks, 3 m further at each end; None = a texture line, not a deck"""
    if g.area < 300:
        return None
    r = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]
    e = [np.hypot(*(r[(i + 1) % 4] - r[i])) for i in range(2)]
    i = int(np.argmax(e))
    a, b, w = (r[i] + r[(i + 3) % 4]) / 2, (r[i + 1] + r[(i + 2) % 4]) / 2, min(e)
    near = stream.buffer(max(w, 12)).intersection(LineString([a, b]))        # the water shape stops under some decks
    wet = near if not near.is_empty else LineString([a, b])
    u = (b - a) / np.hypot(*(b - a))
    t = [np.dot(np.array(p) - a, u) for q in getattr(wet, "geoms", [wet]) for p in q.coords]
    t0, t1 = min(t) + max(w, 12) - 6.6, max(t) - max(w, 12) + 6.6
    if t1 - t0 < 10:
        t0, t1 = min(t), max(t)
    return LineString([a + u * t0, a + u * t1]).buffer(w / 2, cap_style=2)


def gap(stream):
    """ends of the stretch where the stream runs under the town"""
    g = sorted((q for q in getattr(stream, "geoms", [stream]) if q.area > 2000), key=lambda q: q.bounds[0])
    i = max(range(len(g) - 1), key=lambda k: g[k + 1].bounds[0] - g[k].bounds[2])
    a, b = np.array(g[i].exterior.coords), np.array(g[i + 1].exterior.coords)
    return a[a[:, 0] > a[:, 0].max() - 8].mean(0), b[b[:, 0] < b[:, 0].min() + 8].mean(0)


def rings(gs):
    out = []
    for g in gs:
        for q in getattr(g, "geoms", [g]):
            if q.geom_type == "Polygon" and not q.is_empty:
                out.append(([on(np.array(r.coords)[:, :2]) for r in [q.exterior] + list(q.interiors)], True))
    return out


def ghost():
    """the valley in very light grey as one picture, used by all four"""
    doc = fitz.open(arg("--booklet"))
    s = Sheet("ghost", W, H)
    at = lambda q: (np.asarray(q, float) - (AXO.x0, AXO.y0)) * K
    n = 0
    for q in S1.drawings(doc, 3):
        r = q["rect"]
        if not AXO.contains(r) or (q["seqno"] > 116900 and 10 < r.width < 12 and 11 < r.height < 15):
            continue
        h = "%02X%02X%02X" % tuple(round(255 * v) for v in q["fill"])
        c = rgb(h)
        if h in ("5D808E", "91ADB4", "88A1A4", "4D727A", "C1D4DC"):
            f = (0.90, 0.925, 0.93)
        elif h in ("B0AD9D", "847E75"):                            # the two cut sides of the block
            f = (0.80, 0.80, 0.79)
        elif c[1] >= c[0] and c[1] > c[2]:                         # mapped trees
            f = (0.90, 0.91, 0.895)
        else:
            v = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
            f = (1, 1, 1) if v > 0.97 else (0.955,) * 3 if v > 0.62 else (0.90,) * 3 if v > 0.42 else (0.85,) * 3
        s.poly([at(v) for v in rings_of(q["items"])], f, None, eo=bool(q.get("even_odd")))
        n += 1
    s.flush()
    log("valley view: %d shapes" % n)
    return s.pg.get_pixmap(dpi=500).tobytes("jpg", jpg_quality=90)


def pictures(root, layer, colour, strength=0.95, pick=None):
    """the pictures of a masterplan layer (trees, timber decks) in one colour, laid onto the view -> list of PNGs"""
    return [picture(e, colour, strength, pick) for g in root.iter() if isinstance(g.tag, str) and g.get("id") == layer
            for e in g.iter() if isinstance(e.tag, str) and etree.QName(e).localname == "image"]


def picture(e, colour, strength, pick):
    """pick "tan" = only the timber tones of the picture, "roof" = only its white roofs"""
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(io.BytesIO(Z.base64.b64decode(e.get(Z.XL).split(",", 1)[1]))).convert("RGBA")
    m = Z.matrix(e)
    k = m[0, 0] * float(e.get("width")) / im.width
    d = max(1, int(1.0 / k))
    im = im.resize((im.width // d, im.height // d), Image.BOX)
    k = m[0, 0] * float(e.get("width")) / im.width
    a = np.asarray(im).copy()
    c = a.astype(int)
    if pick == "tan":
        a[..., 3] = np.where(c[..., 0] - c[..., 2] > 22, a[..., 3], 0)
    elif pick == "roof":
        m_ = nd.binary_opening((c[..., :3].min(2) > 246) & (c[..., 3] > 200), iterations=max(1, int(3 / Z.U / k / 2)))
        a[..., 3] = np.where(nd.binary_dilation(m_, iterations=2), 255, 0)
    px = 500 / 25.4                                                # px per mm
    w, h = int(W * px), int(H * px)
    o, dx, dy = on([m[:2, 2], m[:2, 2] + (k, 0), m[:2, 2] + (0, k)])
    A = np.array([dx - o, dy - o]).T
    x0, y0 = 0, 0
    Ai = np.linalg.inv(A)
    Y, X = np.mgrid[0:h, 0:w] / px
    sx = Ai[0, 0] * (X - o[0]) + Ai[0, 1] * (Y - o[1])
    sy = Ai[1, 0] * (X - o[0]) + Ai[1, 1] * (Y - o[1])
    al = nd.map_coordinates(nd.gaussian_filter(a[..., 3].astype(np.float32), 1.0), [sy, sx], order=1)
    f = [int(v * 255) for v in colour]
    out = np.dstack([np.full(al.shape, v, np.uint8) for v in f] + [np.clip(al * strength, 0, 255).astype(np.uint8)])
    b = io.BytesIO()
    Image.fromarray(out, "RGBA").save(b, "PNG")
    return b.getvalue()


def main():
    log("bergama_concept_layers_v1")
    os.makedirs(S1.OUT, exist_ok=True)
    root = etree.parse(arg("--svg"), etree.XMLParser(huge_tree=True)).getroot()
    sh = lambda l, a=3, t=None: Z.shapes(root, l, a, t)
    water, bike, pave, road = sh("su_outline", 20), sh("bisiklet_yolu", 2), sh("hardscape_general_circulation", 4), sh("araba_yolu", 20)
    from shapely.geometry import Polygon
    green, houses = Z.lawns(root), sh("_proposed_buildings", 50, lambda i, f: i.startswith("bina") or i in ("nil", "begum", "n6_roof"))
    n6 = Polygon(json.load(open(os.path.join(Z.KDATA, "n6_outline_v1.json"), encoding="utf-8"))["outline"])       # one building; the masterplan still draws the two older ones
    houses.append(n6)
    canopy, bridge = sh("kanopi", 4), sh("kopruler", 10)
    drawn = lambda i, f: f not in (None, "none")                   # the court of the Red Hall is an outline without a fill
    heritage = sh("heritage", 10, drawn) + sh("kizil_avlu", 10, drawn)
    plots, steps, courts = sh("sera", 4), sh("begum_su_merdiven", 3), sh("sport_courts", 150) + sh("oyun_ve_spor_alani", 30) + sh("tea_area", 30) + sh("pazar", 60)
    parks = json.load(open(os.path.join(Z.KDATA, "existing_parks_v1.json"), encoding="utf-8"))["parks"]
    parks = unary_union([Polygon(p["ring"]).buffer(4) for p in parks])
    ours = [g for g in green if not parks.contains(g.representative_point())]
    walk = unary_union(pave).buffer(0).difference(unary_union([g.buffer(0.05) for g in green] + houses + water).buffer(0))
    log("masterplan: %d lawns (%d existing parks), %d buildings, %d canopy pieces, %d heritage pieces" % (len(green), len(green) - len(ours), len(houses), len(canopy), len(heritage)))
    base, trees, decks = ghost(), pictures(root, "agac", pen("tree")[0]), sum([pictures(root, q, pen("deck")[0], 1.0, "tan") for q in ("teraslar", "iskele_kenari", "mediven_areas", "nil")], [])
    roofs = sum([pictures(root, q, INK, 1.0, "roof") for q in ("begum",)], [])
    over = lambda s, pics: (s.flush(), [s.pg.insert_image(fitz.Rect(0, 0, W * MM, H * MM), stream=q) for q in pics])
    j = json.load(open(os.path.join(Z.KDATA, "section_lines.json"), encoding="utf-8"))["nodes"]
    # node marks: on the stream line at each node, the name above it
    marks = {}
    stream = unary_union(water)
    # a bridge reaches from bank to bank: 3 m past the water at each end, no ramps
    spans = unary_union(bridge).buffer(0)
    spans = [q for g in getattr(spans, "geoms", [spans]) for q in [bank_to_bank(g, stream)] if q is not None]
    for n, v in j.items():
        if n in dict(NODES):
            c = np.linalg.inv(Z.M) @ (np.array(v["pin"], float) - Z.E0)
            cut = LineString([(c[0], c[1] - 900), (c[0], c[1] + 900)]).intersection(stream)
            y = cut.centroid.y if not cut.is_empty else c[1]
            marks[n] = on([(c[0], y)])[0]
    marks["N6"] = on([(n6.centroid.x - 60, n6.bounds[3] + 14)])[0]       # beside its building (Aras 24 Dec)
    only = arg("--only", "").split(",") if arg("--only") else None
    for name, (title, words) in SAY.items():
        if only and name not in only:
            continue
        s = Sheet(name, W, H)
        s.pg.insert_image(fitz.Rect(0, 0, W * MM, H * MM), stream=base)
        put = lambda gs, f, l=None, mm=0.1: [s.poly(r, f, l, mm, eo) for r, eo in rings(gs)]
        wf, wl = pen("water")
        if name == "water":
            put(water, wf, wl, 0.15)
            over(s, decks)
            put(steps, pen("deck")[0], None)
            g0, g1 = gap(stream)
            s.poly([[on([g0])[0], on([g1])[0]]], None, wl, 0.6, close=False, dash="[4 3] 0")
            leg = [("area", wf, wl, "Stream in winter"), ("area", pen("deck")[0], None, "Steps and decks"), ("line 0.6 [4 3] 0", None, wl, "Under the town")]
        elif name == "public_life":
            put(water, tuple(0.45 + 0.55 * v for v in wf))
            put(courts + plots, pen("lawn")[0], None)
            over(s, decks)
            put(steps, pen("deck")[0], None)
            put(canopy, pen("marker")[0], None)
            put(houses, INK, INK, 0.2)
            over(s, roofs)
            leg = [("area", INK, None, "New buildings"), ("area", pen("marker")[0], None, "Canopies"), ("area", pen("deck")[0], None, "Steps and decks"),
                   ("area", pen("lawn")[0], None, "Courts and plots")]
        elif name == "access":
            put(water, tuple(0.45 + 0.55 * v for v in wf))
            put([walk], pen("bike")[0], None)
            put(road, pen("existing")[0], None)
            put(bike, pen("marker")[0], pen("marker")[0], 0.45)
            put(spans, INK, INK, 0.2)
            leg = [("area", pen("marker")[0], None, "Cycle and walking route"), ("area", pen("bike")[0], None, "Paths"), ("area", INK, None, "Bridges")]
        else:
            put(water, tuple(0.45 + 0.55 * v for v in wf))
            put(ours, pen("lawn")[0], None)
            over(s, trees)
            put(heritage, *pen("heritage"), 0.15)
            leg = [("area", pen("lawn")[0], None, "New green"), ("area", pen("tree")[0], None, "Trees"), ("area", *pen("heritage"), "Heritage")]
        for n, (x, y) in marks.items():
            s.poly([[(x, y), (x, y - 11)]], None, INK, 0.2, close=False)
            s.dot(x, y, 0.7, None, INK)
            s.text(x, y - 12, n, "drawing_label", bold=True, al="c", halo=True)
        for t_, (a, b), (dx, dy), al in TAGS.get(name, []):           # names at the thing itself, short leader
            x, y = on([(a, b)])[0]
            s.poly([[(x, y), (x + dx, y + dy)]], None, INK, 0.15, close=False)
            s.text(x + dx + (0.8 if al == "l" else -0.8 if al == "r" else 0), y + dy + (1.2 if al != "c" else -0.8 if dy < 0 else 4.2), t_, "small_room", al=al, halo=True)
        if name == "water":                                        # the way the water runs: along the stream below N5
            a, b = on([(4300, 700), (4850, 640)]) + (0, 9)
            d = (b - a) / np.hypot(*(b - a))
            n_ = np.array([-d[1], d[0]])
            s.poly([[a, b]], None, wl, 0.5, close=False)
            s.poly([[b + d * 2.2, b + n_ * 1.1, b - n_ * 1.1]], wl)
        y = H - 25
        for i, w in enumerate(words):
            s.text(0, y + 7 + 5.6 * i, w, "caption")
        y = 6
        for r in leg:                                              # legend: upper right corner, one row each
            legend(s, W - LEFT.get(name, 66), y, [r], 999)
            y += 6.2
        s.save()
    log("RESULT ok: %d diagrams" % len(only or SAY))


S1.OUT = os.path.abspath(arg("--out", "concept_layers"))
if __name__ == "__main__":
    main()
