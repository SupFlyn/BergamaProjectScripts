# -*- coding: utf-8 -*-
"""bergama_water_tanks_v1.py (24 Dec 2026): the tanks below the three buildings, the stream and the lab in one drawing, 801 x 306 mm. A PROPOSAL.
Upper row: hub and workshop building, lower row: lab building with trial plots and fields. Buildings = real long cuts at one scale
(water_tanks_cuts_v1.json); stream, pipes and fields are diagrams. Orange numbers = open points, waiting for the research answers.
Figures calculated here: rain that reaches a tank = roof x 619.6 mm x 0.8 x 0.9 (worked example of the Turkish ministry's guide),
largest tank = ground floor with walls x 3 m of water, August loss of the stream bed from water_balance_results_default.json.
python bergama_water_tanks_v1.py --out DIR        writes water_tanks.pdf + preview. Works when the log ends with "RESULT ok".
Needs PyMuPDF, numpy, Pillow."""
import io, json, math, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
OUT = os.path.abspath(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else os.path.abspath("water_tanks")
W, H, MM, CAP = 801.0, 306.0, 72 / 25.4, 0.716
K = 4.0                                                            # mm for one metre of building
RAIN, PART = 0.6196, 0.8 * 0.9
ROOF = {"hub": 1585, "begum": 1611, "n6": 4104}                   # m2 in plan, from the models
FLOOR = {"hub": 1149, "begum": 1111, "n6": 2543}                  # m2 with walls, from the models (wall share estimated)
DEEP = 3.0                                                         # m of water


def load(n):
    with open(os.path.join(DATA, n), encoding="utf-8") as f:
        return json.load(f)


EL = {e["key"]: e for e in load("element_pens_v7.json")["elements"]}
T = {s["key"]: s["min_mm"] for s in load("text_sizes_v1.json")["sizes"]}
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
fill = lambda k, i=0: rgb(EL[k]["fill"][i])
line = lambda k: rgb(EL[k]["line"])
INK, GREY, WATER, WLINE, WHITE = fill("cut"), line("edge"), fill("water"), line("water"), (1, 1, 1)
FIELD, FLINE, OPEN, SOIL, BACK = fill("lawn"), line("lawn"), fill("marker"), fill("existing"), fill("paving")
FONT = {}
for b, names in ((0, ("arial.ttf", "LiberationSans-Regular.ttf")), (1, ("arialbd.ttf", "LiberationSans-Bold.ttf"))):
    FONT[b] = next(os.path.join(d, n) for n in names for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/liberation") if os.path.isfile(os.path.join(d, n)))
FT = {b: fitz.Font(fontfile=p) for b, p in FONT.items()}
doc = fitz.open()
pg = doc.new_page(width=W * MM, height=H * MM)


def poly(rings, f=None, l=None, mm=0.13, close=True, dash=None):
    """one ring, or several (holes stay open)"""
    sh = pg.new_shape()
    for r in (rings if isinstance(rings[0][0], (list, tuple)) else [rings]):
        q = [(x * MM, y * MM) for x, y in r]
        sh.draw_polyline(q + (q[:1] if close else []))
    sh.finish(fill=f, color=l, width=mm * MM if l else 0, closePath=False, even_odd=True, dashes=dash, lineJoin=0 if dash else 1, lineCap=0 if dash else 1)
    sh.commit()


def box(x0, y0, x1, y1, f=None, l=None, mm=0.13, dash=None):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], f, l, mm, dash=dash)


def lines(segs, l, mm):
    sh = pg.new_shape()
    for a, b in segs:
        sh.draw_line((a[0] * MM, a[1] * MM), (b[0] * MM, b[1] * MM))
    sh.finish(color=l, width=mm * MM, lineCap=1)
    sh.commit()


def text(x, y, s, key="drawing_label", bold=0, al="l", col=INK):
    fs = T[key] / CAP * MM
    w = FT[bold].text_length(s, fs) / MM
    x -= {"l": 0, "c": w / 2, "r": w}[al]
    pg.insert_text((x * MM, y * MM), s, fontsize=fs, fontname="F%d" % bold, fontfile=FONT[bold], color=col)
    return x + w


def pipe(pts, w, f, edge=True):
    """a flow: straight runs, w mm wide, arrow head at the end"""
    (x0, y0), (x1, y1) = pts[-2:]
    if f == WATER and edge:                                        # the light colour gets a darker edge on the ground
        pipe(pts, w + 0.9, WLINE)
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    h = max(2.2 * w, 4)
    e = (x1 - ux * h, y1 - uy * h)
    sh = pg.new_shape()
    sh.draw_polyline([(x * MM, y * MM) for x, y in pts[:-1] + [e]])
    sh.finish(color=f, width=w * MM, closePath=False, lineJoin=0, lineCap=0)
    sh.commit()
    v = 1.25 * w
    poly([(x1, y1), (e[0] - uy * v, e[1] + ux * v), (e[0] + uy * v, e[1] - ux * v)], f)


_PIC = {}


def cutout(name, x, y, h, tint=None):
    k = (name, tint)
    if k not in _PIC:
        im = Image.open(os.path.join(DATA, "cutouts", name + ".png")).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        im.thumbnail((500, 500))
        if tint:
            a = np.asarray(im).astype(float)
            g = a[..., :3].mean(-1)
            q = np.clip(g / g[a[..., 3] > 128].mean(), 0.75, 1.08)[..., None] * np.array(tint) * 255
            im = Image.fromarray(np.dstack([np.clip(q, 0, 255), a[..., 3]]).astype("uint8"))
        b = io.BytesIO()
        im.save(b, "PNG")
        _PIC[k] = [b.getvalue(), im.width / im.height, 0]
    p = _PIC[k]
    r = fitz.Rect((x - h * p[1] / 2) * MM, (y - h) * MM, (x + h * p[1] / 2) * MM, y * MM)
    p[2] = pg.insert_image(r, xref=p[2]) if p[2] else pg.insert_image(r, stream=p[0])


def mark(x, y, n):
    pg.draw_circle((x * MM, y * MM), 3.6 * MM, color=None, fill=OPEN, width=0)
    text(x, y + 1.75, str(n), "drawing_label", 1, "c")


CUTS = load("water_tanks_cuts_v1.json")
LOSS = load("water_balance_results_default.json")["strip_month_m3"][7]
got = {k: a * RAIN * PART for k, a in ROOF.items()}
most = {k: a * DEEP for k, a in FLOOR.items()}
num = lambda v, r=1: "{:,.0f}".format(round(v / r) * r)


def building(k, x0, m0, yg, spans, name, w, room=None):
    """cut with its left end m0 (metres) at x0, ground floor at sheet height yg; spans = where the tank lies, metres"""
    q = lambda r: [(x0 + (x - m0) * K, yg - max(z, -0.3) * K) for x, z in r]
    c = CUTS[k]
    keep = lambda rs: [q(r) for r in rs if max(p[0] for p in r) > m0]
    poly(keep(c["silhouette"]), BACK)
    if c["glass"]:
        poly(keep(c["glass"]), fill("glass"))
    poly(keep(c["cut"]), INK)
    yt, yb = yg + 0.9 * K, yg + (0.9 + DEEP) * K                  # water level and floor of the tank
    for a, b in spans:
        a, b = x0 + (a - m0) * K, x0 + (b - m0) * K
        box(a, yg + 0.3 * K, b, yb + 1.2, WHITE, INK, 0.5, "[6 3] 0")
        box(a + 1.2, yt, b - 1.2, yb, WATER)
        lines([((a + 1.2, yt), (b - 1.2, yt))], WLINE, 0.35)
        lines([((x, yt - 1.2), (x, yb)) for x in np.arange(a + 24, b - 12, 24)], GREY, 0.25)      # columns in the water
    text(x0, yg - 57, name, "heading", 1)
    return yt, yb


def rain(x0, x1, y0, y1, n, seed, free=()):
    """free = (from, to) in x kept empty for a label"""
    r = random.Random(seed)
    lines([((x, y), (x - 1.4, y + 5)) for x, y in ((r.uniform(x0, x1), r.uniform(y0, y1)) for _ in range(n)) if not any(a < x < b for a, b in free)], WLINE, 0.2)


def stream(x0, yg, w):
    """diagram of the stream bed: steep bank left, terraces right; winter water, summer water, reeds"""
    y = lambda d: yg + d
    pts = [(x0, yg), (x0 + 5, y(22)), (x0 + w * 0.45, y(22)), (x0 + w * 0.5, y(17)), (x0 + w - 12, y(17)), (x0 + w - 12, y(11.4)), (x0 + w - 6, y(11.4)), (x0 + w - 6, y(5.7)), (x0 + w, y(5.7)), (x0 + w, yg)]
    poly(pts, WHITE)
    a = lambda d: x0 + 5 * d / 22
    poly([(a(13), y(13)), (x0 + 5, y(22)), (x0 + w * 0.45, y(22)), (x0 + w * 0.5, y(17)), (x0 + w - 12, y(17)), (x0 + w - 12, y(13))], WATER)
    r = random.Random(int(x0))
    s = [(x0 + 7 + i * 1.1, r.uniform(9, 13)) for i in range(int((w * 0.45 - 8) / 1.1))]
    lines([((x, y(22)), (x + r.uniform(-1, 1), y(22 - h))) for x, h in s], fill("reed_summer"), 0.35)
    lines([((a(13), y(13)), (x0 + w - 12, y(13)))], WLINE, 0.35)
    poly([(x0 + 4.4, y(19.6)), (x0 + w * 0.47, y(19.6))], None, WLINE, 0.35, False, "[4 3] 0")
    poly(pts, None, INK, 0.7, False)


def main():
    os.makedirs(OUT, exist_ok=True)
    box(0, 0, W, H, WHITE)
    for k in ROOF:
        print("%-6s roof %5d m2, rain on it %6.0f, reaches the tank %6.0f m3 a year, tank at most %6.0f m3" % (k, ROOF[k], ROOF[k] * RAIN, got[k], most[k]))
    print("all: rain %.0f, tanks at most %.0f m3 = %.0f August days of the stream bed (%.0f m3 a day)" % (sum(got.values()), sum(most.values()), sum(most.values()) / (LOSS / 31), LOSS / 31))
    Y1, Y2 = 74.0, 206.0                                           # ground of the two rows
    for y, b in ((Y1, 128.0), (Y2, 266.0)):
        box(0, y, W, b, SOIL)
    # upper row
    rain(8, 320, 22, 32, 90, 1, ((194, 244),))
    rain(420, 730, 22, 32, 90, 2, ((528, 580),))
    XH, XW = 10.0, 402.0
    yt, yb = building("hub", XH, 13.0, Y1, ((15.0, 39.4), (49.8, 90.3)), "Hub", 0)
    building("begum", XW, 0.2, Y1, ((0.5, 63.7), (67.5, 87.8)), "Workshops", 0)
    stream(332, Y1, 62)
    stream(W - 48, Y1, 60)
    for a, b in ((XH + (39.4 - 13) * K, XH + (49.8 - 13) * K), (XW + 63.5 * K, XW + 67.3 * K)):    # the two tanks of one building are one water
        box(a, yb - 4, b, yb - 1.5, WLINE)
    lines([((0, Y1), (XH + 1.4 * K, Y1)), ((XH + 77.6 * K, Y1), (332, Y1)), ((394, Y1), (XW, Y1))], INK, 0.7)
    for k, x, xr in (("hub", XH, XH + 47.5 * K), ("begum", XW, XW + 33 * K)):
        pipe([(xr, 34), (xr, yt + 3)], 2.4, WLINE)
        text(xr + 5, 31, "Rain %s m³" % num(got[k]), "drawing_title", 1)
        text(x + 12 if k == "begum" else XH + 43 * K, yt + 7.4, "at most %s m³" % num(most[k], 100), "drawing_title", 1)
    # stream and tanks: winter in, summer out
    pipe([(340, Y1 + 28), (340, Y1 + 33), (300, Y1 + 33), (300, yb - 1)], 2.4, WLINE)
    text(262, Y1 + 34.3, "Winter: extra stream water in", al="r")
    pipe([(268, yb + 1), (268, Y1 + 43), (358, Y1 + 43), (358, Y1 + 23)], 2.4, WATER)
    text(262, Y1 + 44.3, "Summer: back to the stream", al="r")
    pipe([(W - 40, Y1 + 28), (W - 40, Y1 + 33), (738, Y1 + 33), (738, yb - 1)], 2.4, WLINE)
    pipe([(720, yb + 1), (720, Y1 + 43), (W - 28, Y1 + 43), (W - 28, Y1 + 23)], 2.4, WATER)
    text(714, Y1 + 44.3, "The whole stream bed loses %s m³ a day in August" % num(LOSS / 31), al="r")
    mark(326, Y1 + 33, 1)
    mark(XH + 32 * K, yt + 5.6, 2)
    # lower row: fields, plots, lab, stream
    XL = 214.0
    rain(XL + 40, XL + 530, Y2 - 60, Y2 - 50, 140, 3, ((XL + 348, XL + 408),))
    yt, yb = building("n6", XL, 1.0, Y2, ((26.0, 131.0),), "Lab", 0)
    # the room below the lab wing
    a, b, c = XL + 4 * K, XL + 23 * K, Y2 + 3.9 * K
    box(a, Y2 + 0.3 * K, b, c + 1.2, WHITE, INK, 0.5, "[6 3] 0")
    for i, (w, f) in enumerate(((7, WATER), (7, WATER), (5, FIELD), (5, FIELD), (5, FIELD))):
        x = b - 15 - i * 11
        box(x, c - 7.5, x + w, c, f, GREY, 0.25)
    cutout("stand_1", a + 7, c + 0.4, 1.7 * K)
    text(a, c + 8, "Pumps, filters, nutrients", "drawing_title", 1)
    text(a, c + 14, "a room people can enter")
    pipe([(XL + 26.3 * K, yb - 4), (b - 0.6, yb - 4)], 2.4, WLINE)
    for i in range(3):
        cutout("stand_3" if i % 2 else "stand_1", XL + (8 + 5 * i) * K, Y2, 1.7 * K)
    text(XL, Y2 - 50, "finds the mix", "drawing_title")
    pipe([(XL + 100 * K, Y2 - 47), (XL + 100 * K, yt + 3)], 3.4, WLINE)
    text(XL + 100 * K - 5, Y2 - 49, "Rain %s m³" % num(got["n6"]), "drawing_title", 1, "r")
    text(XL + 30 * K, yt + 7.4, "at most %s m³" % num(most["n6"], 100), "drawing_title", 1)
    stream(W - 48, Y2, 60)
    lines([((XL + 131.0 * K, Y2), (W - 48, Y2))], INK, 0.7)
    pipe([(W - 40, Y2 + 28), (W - 40, Y2 + 33), (700, Y2 + 33), (700, yb - 1)], 2.4, WLINE)
    text(694, Y2 + 34.3, "Winter", al="r")
    pipe([(660, yb + 1), (660, Y2 + 43), (W - 28, Y2 + 43), (W - 28, Y2 + 23)], 2.4, WATER)
    text(654, Y2 + 44.3, "Summer", al="r")
    mark(W - 54, Y2 + 33, 1)
    mark(XL + 58 * K, yt + 5.6, 2)
    mark(a + 82, c - 9.5, 3)
    # fields and plots
    box(0, Y2, 128, Y2 + 2.5, FLINE)
    box(140, Y2, XL - 4, Y2 + 2.5, FLINE)
    lines([((0, Y2), (XL + 4 * K, Y2))], INK, 0.7)
    for i, x in enumerate(range(12, 126, 19)):
        cutout("olive_1" if i % 2 else "olive_2", x, Y2 + 0.4, 17 + 2 * (i % 3), fill("tree_summer"))
    lines([((x, Y2), (x + s, Y2 - 5)) for x in np.arange(143, XL - 6, 3.2) for s in (-1.3, 0, 1.3)], fill("tree_summer"), 0.5)
    text(8, Y2 - 57, "Fields", "heading", 1)
    text(8, Y2 - 49, "36 ha, 340,000 m³ a year", "drawing_title")
    text(174, Y2 - 15, "Trial plots", "drawing_title", 1, "c")
    text(174, Y2 - 9, "ready mixed", al="c")
    pipe([(a - 0.6, c - 9), (174, c - 9), (174, Y2 + 3.2)], 2.4, FLINE)
    pipe([(a - 0.6, c - 3), (66, c - 3), (66, Y2 + 3.2)], 1.4, FLINE)
    text(70, c + 2.8, "a little concentrate,")
    text(70, c + 8, "thinned at the fields")
    pipe([(2, Y2 + 30), (30, Y2 + 30), (30, Y2 + 3.2)], 5, WLINE)
    text(8, Y2 + 39, "Water for the fields")
    text(8, Y2 + 44.2, "comes from elsewhere")
    mark(48, Y2 + 30, 4)
    # key
    y = H - 24
    x = 8
    for f, s in ((WLINE, "winter and rain, into the tank"), (WATER, "summer, out to the stream"), (FLINE, "enriched water, never into the stream")):
        box(x, y - 3.8, x + 5, y + 0.2, f)
        x = text(x + 7, y, s) + 9
    text(W - 8, y, "Proposed, not yet in the buildings. Rain in a year. At most = 3 m of water below the whole ground floor. Stream and fields not to scale.", al="r")
    y, x = H - 9, 8
    for n, s in ((1, "Who allows it, and how much must stay in the stream?"), (2, "How deep is the groundwater, what lies in the soil?"), (3, "Which mix, how strong?"), (4, "Which store for the fields?")):
        mark(x + 3.6, y - 1.7, n)
        x = text(x + 9.5, y, s, "drawing_title") + 11
    doc.save(os.path.join(OUT, "water_tanks.pdf"), garbage=4, deflate=True)
    pg.get_pixmap(dpi=100).save(os.path.join(OUT, "water_tanks_preview.png"))
    print("last text ends at %.0f of %.0f mm" % (x, W))
    print("RESULT ok" if x < W else "FLAG text too wide")


main()
