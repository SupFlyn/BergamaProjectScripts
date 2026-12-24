# -*- coding: utf-8 -*-
"""bergama_water_story_v15.py (24 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm): the whole water story in one drawing.
Read from top to bottom, December to November:
  four seasons  one real cut through the Selinos, four times, drawn by the script of the node sections with their assets, colours and true heights
                (water_seasons_scene_v1.json; the depth is calculated here with Manning from four_seasons_v1.json, never below 15 cm)
  twelve months one square per month, area = thousand m3, one scale: what the stream brings, what the fields take, what is missing
                (water_balance_month_thousand_m3.csv)
  the stores    a tank below each of the three buildings (real long cuts, water_tanks_cuts_v2.json), a PROPOSAL. At most = ground floor with
                walls x 3 m of water; rain = roof x 619.6 mm x 0.8 x 0.9 (example of the Turkish ministry's guide). Another 60,000 m3 (Aras 24 Dec) lie right below
                the surfaces that collect the rain: roads, pavings, canopies, quays (sizes proposed). All tanks at most 90 % full; river first, then the fields, town water last.
python bergama_water_story_v15.py --out DIR        writes water_balance.pdf + preview. Works when the log ends with "RESULT ok".
Canopies (24 Dec): a real one (water_canopy_v1.json) on the upper walk of every season; rain on the closed panels of all 17, same factors as the roofs.
Tree pictures and surface textures come from the project files (TREES, TEXTURES below). Needs PyMuPDF, numpy, Pillow, shapely."""
import csv, io, json, math, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image, ImageChops, ImageDraw
from shapely.geometry import LineString, Point, Polygon, box as shape_box
from shapely.ops import unary_union
import bergama_section_look_v1_6 as site

TREES, TEXTURES = "/mnt/project-files/library/trees_real_2026-12-24/", "/mnt/project-files/final_review_2026-12-23/surface_textures/"

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
OUT = os.path.abspath(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else os.path.abspath("water_story")
W, H, MM, CAP = 801.0, 393.0, 72 / 25.4, 0.716
UP = 16.0                                                          # the sheet starts at y 16 and ends at y 409: less sky, more room for the store


def load(n):
    with open(os.path.join(DATA, n), encoding="utf-8") as f:
        return json.load(f)


EL = {e["key"]: e for e in load("element_pens_v7.json")["elements"]}
T = {s["key"]: s["min_mm"] for s in load("text_sizes_v1.json")["sizes"]}
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
fill = lambda k, i=0: rgb(EL[k]["fill"][i])
line = lambda k: rgb(EL[k]["line"])
INK, GREY, WATER, WLINE, WHITE = fill("cut"), line("edge"), fill("water"), line("water"), (1, 1, 1)
FIELD, FLINE, MISS, BACK, STONE = fill("lawn"), line("lawn"), fill("marker"), site.rgb(site.LOOK["fill_proposal"]), site.rgb(site.LOOK["under"]["store"]["wall"])
THIN = site.rgb(site.LOOK["thin_near"])
FONT = {}
for b, names in ((0, ("arial.ttf", "LiberationSans-Regular.ttf")), (1, ("arialbd.ttf", "LiberationSans-Bold.ttf"))):
    FONT[b] = next(os.path.join(d, n) for n in names for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/liberation") if os.path.isfile(os.path.join(d, n)))
FT = {b: fitz.Font(fontfile=p) for b, p in FONT.items()}
LOG = []


def log(s):
    LOG.append(s)
    print(s, flush=True)


doc = fitz.open()
pg = doc.new_page(width=W * MM, height=H * MM)


def poly(pts, f=None, l=None, mm=0.13, close=True, op=1.0, dash=None):
    sh = pg.new_shape()
    sh.draw_polyline([(x * MM, (y - UP) * MM) for x, y in pts])
    sh.finish(fill=f, color=l, width=mm * MM if l else 0, closePath=close, fill_opacity=op, stroke_opacity=1, dashes=dash, lineJoin=0 if dash else 1, lineCap=0 if dash else 1)
    sh.commit()


def lines(segs, l, mm, dash=None):
    sh = pg.new_shape()
    for a, b in segs:
        sh.draw_line((a[0] * MM, (a[1] - UP) * MM), (b[0] * MM, (b[1] - UP) * MM))
    sh.finish(color=l, width=mm * MM, dashes=dash, lineCap=1)
    sh.commit()


def dots(pts, r, f):
    sh = pg.new_shape()
    for x, y in pts:
        sh.draw_circle((x * MM, (y - UP) * MM), r * MM)
    sh.finish(fill=f, color=None, width=0)
    sh.commit()


def box(x0, y0, x1, y1, f=None, l=None, mm=0.13, op=1.0):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], f, l, mm, op=op)


def text(x, y, s, key="drawing_label", bold=0, al="l", col=INK):
    fs = T[key] / CAP * MM
    w = FT[bold].text_length(s, fs) / MM
    x -= {"l": 0, "c": w / 2, "r": w}[al]
    pg.insert_text((x * MM, (y - UP) * MM), s, fontsize=fs, fontname="F%d" % bold, fontfile=FONT[bold], color=col)
    return x + w


_PIC = {}


def cutout(name, x, y, h, tint=None, flip=False):
    """a picture of the project's own set (kit/Data/cutouts), feet at x, y, h mm high; tint = one table colour, light and shade kept"""
    k = (name, tint, flip)
    if k not in _PIC:
        im = Image.open(os.path.join(DATA, "cutouts", name + ".png")).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        im.thumbnail((700, 700))
        if tint:
            a = np.asarray(im).astype(float)
            g = a[..., :3].mean(-1)
            m = g[a[..., 3] > 128].mean()
            q = np.clip(g / m, 0.75, 1.08)[..., None] * np.array(tint) * 255
            im = Image.fromarray(np.dstack([np.clip(q, 0, 255), a[..., 3]]).astype("uint8"))
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        b = io.BytesIO()
        im.save(b, "PNG")
        _PIC[k] = [b.getvalue(), im.width / im.height, 0]
    p = _PIC[k]
    w = h * p[1]
    r = fitz.Rect((x - w / 2) * MM, (y - h - UP) * MM, (x + w / 2) * MM, (y - UP) * MM)
    p[2] = pg.insert_image(r, xref=p[2]) if p[2] else pg.insert_image(r, stream=p[0])


# ------------------------------------------------------------------ figures
CUT = load("four_seasons_v1.json")
CUT["flow"]["manning_n"] = 0.032                                   # rough stone-faced concrete: winter 0.40 m (Aras 24 Dec: 35 to 45 cm); 0.05 was the planted gravel bed
G = np.array(load("water_story_ground_v1.json")["ground"])
D, Z = G[:, 0], G[:, 1]
BED = 46.08                                                        # the new even bed of the master file (full_river/new_shapes3.pkl, 24 Dec), full width
ROWS = ((27.4, 34.3, 49.46), (34.3, 35.2, 48.61), (35.2, 36.2, 48.16), (36.2, 37.1, 47.71),      # three stone rows of the master file
        (37.1, 38.0, 47.26), (38.0, 38.9, 46.81), (38.9, 39.8, 46.36))                          # PROPOSED: the same rows go on down to the bed
Z = np.where((D > 37.05) & (D < 80.6), np.interp(D, (39.8, 70, 72, 74, 76, 78, 80, 80.6), (BED, BED, 46.11, 46.15, 46.81, 47.46, 49.36, 50.05)), Z)
for _a, _b, _z in ROWS:
    Z = np.where((D > _a + 0.01) & (D <= _b + 0.01), _z, Z)


def flow(h):
    """Manning on the real ground line, the wet part around the deepest point"""
    w, i = BED + h, int(np.argmin(Z))
    a = b = i
    while a > 0 and Z[a - 1] < w:
        a -= 1
    while b < len(Z) - 1 and Z[b + 1] < w:
        b += 1
    A = np.clip(w - Z[a:b + 1], 0, None).sum() * 0.1
    P = np.hypot(0.1, np.diff(Z[a:b + 1])).sum()
    return A * (A / max(P, 0.1)) ** (2 / 3) * math.sqrt(CUT["flow"]["slope"]) / CUT["flow"]["manning_n"]


def depth(q):
    lo, hi = 0.0, 6.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if flow(m) < q else (lo, m)
    return lo


MONTHS = ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
ROW = {r["month"]: r for r in csv.DictReader(open(os.path.join(DATA, "water_balance_month_thousand_m3.csv"), encoding="utf-8"))}
STREAM = [float(ROW[m]["stream_middle"]) for m in MONTHS]
NEED = [float(ROW[m]["fields_take_from_stream"]) for m in MONTHS]
J = load("water_balance_results_default.json")
ROOF = {"hub": 1585, "begum": 1611, "n6": 4104}                   # m2 in plan, from the models
FLOOR = {"hub": 1149, "begum": 1111, "n6": 2543}                  # m2 with walls, from the models (wall share estimated)
DEEP = 3.0                                                         # m of water
RAIN = {k: a * 0.6196 * 0.8 * 0.9 for k, a in ROOF.items()}
CANOPY = load("water_canopy_v1.json")
CRAIN = 3427 * 0.6196 * 0.8 * 0.9                                  # m3 a year: closed panels of all canopies, measured in the model; the slats let the rain through
HOLD = {k: a * DEEP for k, a in FLOOR.items()}
LOCAL = (("roads", 11900, 8.0, 140.0), ("pavings", 32380, 150.0, 330.0), ("canopies", 1220, 340.0, 440.0), ("quays", 14500, 462.0, 625.0))
#        m3 of the 60,000: 1 m of water below 70 % of the usable surfaces (3 m wide or more, 5 m from houses, 2.5 m above the bed, 2.5 m from trees), left and right on the sheet
FULL = 0.9                                                         # never fuller, the last tenth waits for rain (Aras 24 Dec)
CUTS = load("water_tanks_cuts_v2.json")
WIN_H = 0.40                                                       # m, winter, held by movable sills 0.45 high every 10 m on the 1 % slope: 35 cm below one sill, 45 cm at the next (Aras 24 Dec)
MIN_H = 0.15                                                       # m, the whole river never falls below this (Aras 24 Dec)
RIV = load("water_river15_v5.json")                                # day by day, mean of 12 cases, January to December, m3
AT = lambda k, m: RIV[k][MONTHS.index(m) - 1 if m != "Dec" else 11] / 1000
EVAP = [AT("evap_m3", m) for m in ("Jul", "Aug", "Sep")]
FROM = [[AT(k, m) for m in ("Jul", "Aug", "Sep")] for k in ("r_stream", "r_store", "r_open")]
FED = [[AT(k, m) for m in ("Jul", "Aug", "Sep")] for k in ("f_stream", "f_store", "f_town")]
YEAR = [sum(RIV[k]) / 1000 for k in ("f_stream", "f_store", "f_town")]
DRY = sum(EVAP)
WINTER = sum(STREAM[:3])                                          # December to February, the winter of the drawing

# ------------------------------------------------------------------ the page
PW = W / 4                                                         # one season
SC = load("water_seasons_scene_v1.json")
KX = (PW - 6.0) / (SC["x"][1] - SC["x"][0])                        # mm for one metre of the cut, lengths and heights alike
YBED = 134.0                                                       # sheet height of the bed
yz = lambda z: YBED - (z - SC["bed"]) * KX
sx = lambda i, x: i * PW + 3.0 + (x - SC["x"][0]) * KX
CW = W / 12
Y_BASE, YG = 246.0, 317.0                                          # line of the months, ground of the buildings
KB = 2.45                                                          # mm for one metre of building
KT = 2 * KB                                                        # depth of the tanks 2 x
YP = 352.0                                                         # ground of the shallow stores
PLACE = (("hub", "Connection Hub", 8.0, 13.0, ((15.0, 39.4), (49.8, 90.3)), "for the stream first"),
         ("begum", "Community Production Center", 221.0, 0.2, ((0.5, 63.7), (67.5, 87.8)), "for garden, toilets and stream"),
         ("n6", "Research + Education Centre", 468.0, 1.0, ((27.5, 131.0),), "for the lab and the stream"))
RAINX = {"hub": 47.5, "begum": 60.0, "n6": 100.0}                  # where the roof lets the rain down, m from the left end
A1 = 60.0 ** 2 / max(STREAM)                                       # mm2 for one thousand m3
side = lambda v: math.sqrt(v * A1)


def tree_file(kind, key):
    """the tree pictures of the node sections: bare in winter, their green in summer; for spring and autumn only the leaves are turned here"""
    if key == "winter":
        return kind + "_0_bare.png", False
    acer = kind.startswith("acer")
    src = kind + ("_0_autumn.png" if acer else "_0_green.png")
    if key == "summer":
        return src, acer
    f = os.path.join(OUT, "%s_%s.png" % (kind, key))
    a = np.asarray(Image.open(os.path.join(TREES, src)).convert("RGBA")).astype(float)
    c = a[..., :3]
    leaf = np.clip((c[..., 0 if acer else 1] - c[..., 2])[..., None] / 40, 0, 1)
    a[..., :3] = c * (1 - leaf) + leaf * c.max(2, keepdims=True) * np.array([1.12, 1.28, 0.55] if key == "spring" else [1.55, 0.92, 0.32])
    Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(f)
    return f, False


def season(i, key, h):
    """one season: a scene for the script of the node sections, laid on the sheet; no part of its look is set here"""
    ppl = []
    for x, who, flip, *z in SC["people"][key]:
        p = {"x": x, "who": who, "flip": bool(flip)}
        if z:                                                      # sitting: the feet on one stone row, the seat on the next
            p["z"], p["k"] = z[0], 0.45 / (0.42 if who == "sit_step_3" else 0.36) / 1.3
        ppl.append(p)
    trees = []
    for t in SC["trees"]:
        f, green = tree_file(t["kind"], key)
        trees.append(dict(t, file=f, green=green))
    zb, zt = SC["bed"] - 5.5, SC["bed"] + 19.0
    sc = {"scale": 1000 / KX, "x": SC["x"], "z": [zb, zt], "season": key, "folder": SC["pictures"], "ground": SC["ground"], "view": [], "images": SC["images"],
          "trees": trees, "people": ppl, "rails": SC["rails"], "labels": [], "under": SC["under"], "reeds": SC["reeds"], "water": {"level": SC["bed"] + h, "x": [22.0, 64.0]}}
    c = site.Section(sc, TREES, TEXTURES)
    c.draw()
    pg.show_pdf_page(fitz.Rect(sx(i, SC["x"][0]) * MM, (yz(zt) - UP) * MM, sx(i, SC["x"][1]) * MM, (yz(zb) - UP) * MM), c.doc, 0)


def mark(x, y, s):
    """name with the small open triangle of the node sections, its point at x, y"""
    m = site.LOOK["mark_m"] * KX
    poly([(x, y), (x - m / 2, y - m), (x + m / 2, y - m)], WHITE, site.rgb("4A4A4A"), 0.18)
    text(x + m / 2, y - m - 1.2, s, "drawing_label", 0, "r")


def tube(paths, f, w=2.6, heads=(), edge=None):
    """pipes that run into each other as one shape with rounded corners; heads = the path numbers that end in an arrow"""
    R, parts = 5.0, []
    for k, p in enumerate(paths):
        q = [np.array(a, float) for a in p]
        if k in heads:
            u = (q[-1] - q[-2]) / np.linalg.norm(q[-1] - q[-2])
            tip, e, v = q[-1], q[-1] - u * 5.0, np.array([-u[1], u[0]])
            parts.append(Polygon([tip, e + v * 3.4, e - v * 3.4]))
            q[-1] = e + u * 0.1
        out = [q[0]]
        for a, b, d in zip(q, q[1:], q[2:]):
            la, ld = np.linalg.norm(a - b), np.linalg.norm(d - b)
            t = min(R, la / 2, ld / 2)
            s0, s1 = b + (a - b) / la * t, b + (d - b) / ld * t
            out += [(1 - g) ** 2 * s0 + 2 * g * (1 - g) * b + g * g * s1 for g in np.linspace(0, 1, 12)]
        parts.append(LineString(out + [q[-1]]).buffer(w / 2, cap_style="flat", join_style="round"))
    g = unary_union(parts).buffer(0.01)
    sh = pg.new_shape()
    for a in getattr(g, "geoms", [g]):
        for ring in [a.exterior, *a.interiors]:
            sh.draw_polyline([(x * MM, (y - UP) * MM) for x, y in ring.coords])
    sh.finish(fill=f, color=edge, width=0.45 * MM if edge else 0, even_odd=True, closePath=True, lineJoin=1)
    sh.commit()


def store(a, b, y0, y1, level):
    """a water store as in the site sections: concrete walls, white room, water; y1 = its floor"""
    box(a, y0, b, y1 + 1.2, STONE, THIN, 0.18)
    box(a + 1.2, y0 + 1.2, b - 1.2, y1, WHITE, THIN, 0.18)
    box(a + 1.2, level, b - 1.2, y1, WATER)
    lines([((a + 1.2, level), (b - 1.2, level))], WLINE, 0.35)


def earth(y0, y1):
    """the earth of the site sections below the buildings, fading downwards"""
    n, m = 4, site.SURF["tile_m"] * 16
    w, h = int(W * n), int((y1 - y0) * n)
    t = np.asarray(Image.open(os.path.join(TEXTURES, "soil.png")).convert("RGB").resize((m, m), Image.LANCZOS))
    t = np.tile(t, (h // m + 1, w // m + 1, 1))[:h, :w]
    rnd = np.random.default_rng(3)
    cloud = sum(k * np.asarray(Image.fromarray(rnd.integers(0, 255, (h // q + 2, w // q + 2), np.uint8)).resize((w, h), Image.BICUBIC)) / 255 for q, k in ((90, 0.6), (20, 0.4)))
    f = np.linspace(1, 0, h)[:, None]
    al = np.clip(0.80 * f ** 0.8 + 0.30 * (cloud - 0.5) * np.sqrt(f), 0, 1)
    b = io.BytesIO()
    Image.fromarray(np.dstack([t, al * 255]).astype("uint8")).save(b, "PNG")
    pg.insert_image(fitz.Rect(0, (y0 - UP) * MM, W * MM, (y1 - UP) * MM), stream=b.getvalue(), keep_proportion=False)


def arrow(x, y0, y1, w, f):
    """from y0 to y1, w mm wide, head at y1"""
    s = 1 if y1 > y0 else -1
    hw, hh = max(w * 0.95, 1.8), max(w * 0.7, 2.6)
    poly([(x - w / 2, y0), (x - w / 2, y1 - s * hh), (x - hw, y1 - s * hh), (x, y1), (x + hw, y1 - s * hh), (x + w / 2, y1 - s * hh), (x + w / 2, y0)], f)


def rings(rs, f):
    sh = pg.new_shape()
    for ring in rs:
        p = [(x * MM, (y - UP) * MM) for x, y in ring]
        sh.draw_polyline(p + p[:1])
    sh.finish(fill=f, color=None, width=0, even_odd=True)
    sh.commit()


def collected(x0, y0, x1, y1):
    """water from our stores"""
    box(x0, y0, x1, y1, WLINE, WLINE, 0.25)


def town(x0, y0, x1, y1):
    """treated town water"""
    box(x0, y0, x1, y1, WHITE, WLINE, 0.35)


def rooms(q, rs):
    """what stands behind the cut: grey below the ceiling, white at the floor (row "room" of the section look)"""
    P = [q(ring) for ring in rs]
    x0, x1, y0, y1 = [f(p[k] for ring in P for p in ring) for k, f in ((0, min), (0, max), (1, min), (1, max))]
    n = 8
    m = Image.new("1", (int((x1 - x0) * n), int((y1 - y0) * n)))
    for ring in P:                                                 # even-odd
        o = Image.new("1", m.size)
        ImageDraw.Draw(o).polygon([((x - x0) * n, (y - y0) * n) for x, y in ring], fill=1)
        m = ImageChops.logical_xor(m, o)
    z = (YG - y0 - (np.arange(m.size[1]) + 0.5) / n) / KB          # height above the ground floor
    t = np.where(z < 3.2, z / 3.2, np.clip((z - 3.4) / 3.6, 0, 1))
    c = np.array([site.rgb(h) for h in site.LOOK["room"]])
    col = np.stack([np.interp(1 - t, (0, 0.5, 1), c[:, j]) for j in range(3)], 1)[:, None]
    a = np.dstack([np.broadcast_to(col * 255, (m.size[1], m.size[0], 3)), np.asarray(m) * 255.0])
    b = io.BytesIO()
    Image.fromarray(a.astype("uint8")).save(b, "PNG")
    pg.insert_image(fitz.Rect(x0 * MM, (y0 - UP) * MM, x1 * MM, (y1 - UP) * MM), stream=b.getvalue(), keep_proportion=False)


def inside(q, cuts, m0, x0):
    """people on both floors, only where the room is free and has a floor"""
    solid = Polygon()
    for ring in cuts["cut"]:
        solid = solid.symmetric_difference(Polygon(ring).buffer(0))
    back = unary_union([Polygon(ring).buffer(0) for ring in cuts["silhouette"]])
    who = ["walk_1", "stand_2", "adult_child_1", "stand_1", "walk_2", "stand_3"]
    k, x1 = 0, back.bounds[2]
    for z, step, first in ((0.0, 13.0, 6.0), (3.5, 17.0, 11.0)):
        for x in np.arange(m0 + first, x1, step):
            for d in (0, 1.2, -1.2, 2.4, -2.4):
                body = shape_box(x + d - 0.6, z + 0.12, x + d + 0.6, z + 2.0)
                floor = z == 0 or solid.contains(Point(x + d, z - 0.15))
                if floor and back.contains(body) and not solid.intersects(body):
                    (px, py), = q([(x + d, z)])
                    cutout(who[k % len(who)], px, py, 1.75 * KB, INK, flip=k % 2 == 1)
                    k += 1
                    break
    log("people inside: %d" % k)


def missing(x0, y0, x1, y1):
    """what is not there: an empty box with a dashed edge"""
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], WHITE, INK, 0.35, dash="[3 2] 0")


def squares(x, y, s, n, c, k=1.0, part=0):
    """stream and need share one corner: season colour = what the stream brings, white furrows = the part for the fields, dashed = missing"""
    a, b = side(s) * k, side(n) * k
    if n > s:
        missing(x, y - b, x + b, y)
    box(x, y - a, x + a, y, c)
    g = min(a, b)
    if n > s:                                                      # the river takes its share first, the furrows are what is left for the fields
        f = a * max(s - (n - part), 0) / s
        lines([((x + t, y - 0.5), (x + t, y - a + 0.5)) for t in np.arange(0.9, f - 0.3, 2.4 if k > 1 else 1.1)], WHITE, 0.3)
    elif g > 2:
        lines([((x + t, y - 0.5), (x + t, y - g + 0.5)) for t in np.arange(0.9, g - 0.3, 2.4 if k > 1 else 1.1)], WHITE, 0.3)
    return a, b


def fed(x, y, a, f, c):
    """the water of the fields as one square of side a: stream below, then tanks, then town water"""
    t = sum(f)
    h = [a * v / t for v in f]
    box(x, y - h[0], x + a, y, WATER, WLINE, 0.25)
    collected(x, y - h[0] - h[1], x + a, y - h[0])
    town(x, y - a, x + a, y - h[0] - h[1])


LIFE = {"winter": ("Walking above the water", "The river takes the bed and the lowest step."),
        "spring": ("Sitting down to the river", "The water falls and gives the lowest step back."),
        "summer": ("Playing in the river bed", "15 cm of water: bed, steps and walk are all in use."),
        "autumn": ("Meeting under the canopies", "Life moves up, the lower steps wait for the river.")}

SEASON = [fill("tree_" + CUT["seasons"][i // 3]["key"]) for i in range(12)]


def main():
    os.makedirs(OUT, exist_ok=True)
    hs = [depth(s["q_m3s"]) for s in CUT["seasons"]]
    log("depth without sills m: " + ", ".join("%.2f" % h for h in hs))
    low = hs[2]
    hs = [max(h, WIN_H if i == 0 else MIN_H) for i, h in enumerate(hs)]
    hf = depth(CUT["flood"]["q_m3s"])
    log("depth m: " + ", ".join("%s %.2f" % (s["key"], h) for s, h in zip(CUT["seasons"], hs)) + ", flood %.2f = level %.2f (lowest terrace row 47.71)" % (hf, BED + hf))
    log("stream Dec-Feb %.0f, fields %.1f, bed July-September %.2f, tanks at most %.2f (%s), rain %.2f thousand m3" % (WINTER, sum(NEED), DRY, sum(HOLD.values()) / 1000, ", ".join("%s %.0f" % v for v in HOLD.items()), sum(RAIN.values()) / 1000))
    # rain and sun
    rn = random.Random(1)
    drops = {0: 330, 1: 150, 2: 0, 3: 170}                         # in the order of the season's rain: 285, 149, 29, 157 mm
    for i, c in drops.items():
        q = [(i * PW + rn.uniform(2, PW - 2), rn.uniform(57, 104)) for _ in range(c)]
        lines([((x, y), (x - 1.4, y + 5)) for x, y in q], site.rgb(site.LOOK["thin_far"]), 0.2)
    cx, cy = 2 * PW + 152, 46
    dots([(cx, cy)], 11, fill("route"))
    lines([((cx + 14 * math.cos(a), cy + 14 * math.sin(a)), (cx + 19 * math.cos(a), cy + 19 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], MISS, 0.35)
    for i, s in enumerate(CUT["seasons"]):
        key, x, xm = s["key"], i * PW + 8, sx(i, 42.5 if i < 3 else 45.0)
        season(i, key, hs[i])
        text(x, 35, s["name"].capitalize(), "board_title", 1)
        text(x, 46.8, LIFE[key][0], "drawing_title", 1)
        text(x, 52.6, LIFE[key][1])
        text(xm, YBED + 9.2, "%d cm deep" % (5 * round(hs[i] * 20)), "drawing_title", 1, "c")
        text(xm, YBED + 14.4, "Selinos, %s water" % key, al="c")
    y = yz(BED + hf)                                               # the flood
    lines([((sx(0, 23.3), y), (sx(0, 62.0), y))], WLINE, 0.35, "[4 3] 0")
    text(sx(0, 59.5), y - 6.4, "Flood, January 2016,", al="r")
    text(sx(0, 59.5), y - 1.6, "covers two stone rows", al="r")
    mark(sx(1, 60.6), yz(47.7), "Stepped terrace")
    y = YBED + 12.5
    xe = sx(1, 66.4)
    text(xe, y, "{:,.0f} m³".format(round(CRAIN, -1)), "drawing_title", 1)
    text(xe, y + 5.4, "rain a year from")
    text(xe, y + 10.2, "all 17 canopies")
    # one square for each month
    text(56, 168.5, "What the stream brings", "heading", 1)
    text(56, 174.8, "thousand m³ a month")
    text(8, 168.5, "Reeds clean", "drawing_title", 1)
    text(8, 174.8, "the stream water")
    for i, m in enumerate(MONTHS):
        x0, a = i * CW, side(STREAM[i])
        x = x0 + (CW - a) / 2
        if i in (7, 8, 9):                                         # the dry months: the fields' water on its own, small on the line and 4 x above
            j, k, yb, x = i - 7, 4.0, Y_BASE - 23, x0 + 9
            f = [v[j] for v in FED]
            b = side(sum(f))
            X, u = x0 + (CW - b * k) / 2, x0 + 32
            lines([((u, Y_BASE - b), (X, yb)), ((u + b, Y_BASE - b), (X + b * k, yb))], GREY, 0.13)
            fed(u, Y_BASE, b, f, SEASON[i])
            fed(X, yb, b * k, f, SEASON[i])
            text(x0 + CW / 2, yb - b * k - 3, "fields need %.0f" % sum(f), "drawing_title", 1, "c")
            box(x, Y_BASE - a, x + a, Y_BASE, SEASON[i])
        else:
            squares(x, Y_BASE, STREAM[i], NEED[i], SEASON[i])
        text(x + a / 2, Y_BASE - a - 3, "{:,.0f}".format(STREAM[i]), "drawing_label", 1, "c")
        text(x0 + 6, Y_BASE + 8, m, "drawing_title")
    # the dry months count the other way: water that goes back to the river hangs below the line
    for j, i in enumerate((7, 8, 9)):
        x, b, y = i * CW + 24, 14.0, Y_BASE                         # same scale as the enlarged squares above
        for k, v in enumerate(FROM):
            a = v[j] * A1 * 16 / b
            if a > 0.05:
                (town if k == 2 else collected if k else box)(x, y, x + b, y + a, *(() if k else (WATER,)))
            y += a
        text(x + b + 2, Y_BASE + 7, "{:,.0f} m³".format(round(EVAP[j] * 1000, -2)), "drawing_label", 1)
        text(x + b + 2, Y_BASE + 12, "evaporates")
    lines([((0, Y_BASE), (W, Y_BASE))], INK, 0.35)
    # the stores below the buildings: a band of place, not of time
    box(0, Y_BASE + 22.5, W, YG, WHITE)
    log("canopies %.0f m3, all rain %.0f m3 = %.0f %% of the full tanks" % (CRAIN, CRAIN + sum(RAIN.values()), 100 * (CRAIN + sum(RAIN.values())) / sum(HOLD.values())))
    earth(YG, 384)
    yt, yb = YG + 2.5, YG + 2.5 + DEEP * KT
    xs, xr = 452.0, 262.0                                          # summer water goes up here, spring water of the river comes down here
    XE, pt = LOCAL[-1][3], YP + 0.5 * KT                            # right end; top of the water room, 0.5 m of paving layers above it
    pb = pt + KT + 0.6
    for k, v, a, b in LOCAL:                                       # each store right below its surface; slot drains and a layer of sand let the rain in
        box(a, YP - 0.6, b, YP + 0.6, INK if k == "roads" else GREY)
        store(a, b, pt - 1.2, pb - 1.2, pt + (1 - FULL) * KT)
        for x in np.arange(a + 11, b - 6, 18):
            if min(abs(x - 210), abs(x - 560)) > 5:
                box(x - 0.9, YP - 0.8, x + 0.9, YP + 0.8, WHITE, INK, 0.2)
                arrow(x, YP + 0.8, pt + 1.4, 0.9, WLINE)
        text(a + 2, 367.6, "{:,.0f} m³".format(v), "drawing_title", 1)
        text(a + 2, 373.6, {"roads": "below our roads, oil filter first", "pavings": "below our pavings, 1 m of water, sand filter above", "canopies": "below the canopies", "quays": "below the quays, above the river bed"}[k])
    yb0, yj = YBED + 0.9, pt + 2.6                                 # under side of the bed; height of the pipe that joins the stores
    tube([[(139, yb0), (139, YBED + 10), (199.9, YBED + 10), (199.9, 271.5), (210, 271.5), (210, pt + 1.6)],       # winter and spring water: one pipe
          [(xr, yb0), (xr, 271.5), (210, 271.5), (210, 300)], [(210, yt + 1), (210, yt + 6), (198.4, yt + 6)], [(210, yt + 1), (210, yt + 6), (220.6, yt + 6)]], WLINE, heads=(0, 2, 3))
    tube([[(560, yb + 1.2), (560, pt + 1.6)]], WLINE, heads=(0,))
    for k, name, x0, m0, spans, use in PLACE:
        q = lambda ring: [(x0 + (x - m0) * KB, YG - max(z, -0.3) * KB) for x, z in ring]
        rooms(q, [ring for ring in CUTS[k]["silhouette"] if max(p[0] for p in ring) > m0])
        inside(q, CUTS[k], m0, x0)
        for part, f in (("glass", fill("glass")), ("cut", INK)):
            rs = [q(ring) for ring in CUTS[k][part] if max(p[0] for p in ring) > m0]
            if rs:
                rings(rs, f)
        sp = [(x0 + (a - m0) * KB, x0 + (b - m0) * KB) for a, b in spans]
        for (a, b), (c, d) in zip(sp, sp[1:]):                      # the two tanks of one building are one water
            box(b, yb - 5, c, yb - 2.6, WLINE)
        for a, b in sp:
            store(a, b, YG + 0.6, yb, yt + (1 - FULL) * (yb - yt))
        a = max(sp, key=lambda p: p[1] - p[0])[0]
        text(x0, 283.5, name, "drawing_title", 1)
        text(a + 6, yt + 7.8, "{:,.0f} m³".format(round(HOLD[k], -2)), "drawing_title", 1)
        text(a + 6, yt + 13, use, "drawing_label")
        xr = x0 + RAINX[k] * KB
        arrow(xr, 279, yt + 3, 2.4, WLINE)
        xr = text(xr + 4, 283.5, "{:,.0f} m³".format(round(RAIN[k], -1)), "drawing_title", 1)
        text(xr + 1.5, 283.5, "rain a year")
    tube([[(669, yb0), (669, yt + 3)]], WLINE, heads=(0,))          # autumn water: down into the tank of the centre
    # the room of the lab, beside its tank
    x0 = PLACE[2][2]
    a, b = x0 + 3 * KB, x0 + 23 * KB
    box(a, YG + 0.6, b, yb + 1.2, STONE, THIN, 0.18)
    box(a + 1.2, YG + 1.8, b - 1.2, yb, WHITE, THIN, 0.18)
    text(a + 3, yt + 4.2, "Enriched water", "drawing_label", 1)
    text(a + 3, yt + 8.8, "for the trial plots")
    for i in range(4):
        box(a + 4 + i * 10, yb - 4.6, a + 10 + i * 10, yb, WATER if i == 3 else FIELD, GREY, 0.25)
    tube([[(b + 11, yb - 6), (b - 0.5, yb - 6)]], WLINE, heads=(0,))
    ROAD = 16545.0                                                 # m2 in the site model
    pavr = (RIV["rain_year_m3"] - CRAIN - sum(RAIN.values())) / RIV["hard_m2"]
    xe = text(10, 346, "{:,.0f} m³".format(round(pavr * ROAD, -2)), "drawing_title", 1)
    text(xe + 1.5, 346, "rain a year from our roads")
    xe = text(218, 346, "{:,.0f} m³".format(round(pavr * (RIV["hard_m2"] - ROAD), -3)), "drawing_title", 1)
    text(xe + 1.5, 346, "rain a year from all pavings and quays")
    # out of the stores: to the river first, then to the croplands; one pipe with the joints between the stores
    for (_, _, _, a), (_, _, b, _) in zip(LOCAL, LOCAL[1:]):
        tube([[(a, yj), (b, yj)]], WATER, 2.6, edge=WLINE)
    tube([[(LOCAL[2][3], yj), (LOCAL[3][2], yj)], [(xs - 6, yj), (xs, yj), (xs, yb0 + 0.2)], [(xs + 6, yj), (xs, yj), (xs, yb0 + 0.2)]], WATER, 2.6, heads=(1, 2), edge=WLINE)
    ytw = 370.5
    tube([[(XE, 358), (794, 358), (794, 189), (782.4, 189)], [(780, ytw), (794, ytw), (794, 340)]], WATER, 2.6, heads=(0,), edge=WLINE)
    for x, y, tx, ty in ((xs, 324.5, xs + 3, 335.5), (752, 358, 758.5, 365)):       # a filter before every use
        box(x - 5, y - 4.5, x + 5, y + 4.5, WHITE, INK, 0.5)
        lines([((x + k, y - 3.2), (x + k, y + 3.2)) for k in (-2.5, 0, 2.5)], WLINE, 0.6)
        text(tx, ty, "Cleaned", "drawing_label", 1)
    text(xs + 5, 346, "1  the river first", "drawing_label", 1)
    text(787, 351, "2  then the croplands", "drawing_label", 1, "r")
    lines([((0, YG + 0.4), (W, YG + 0.4))], INK, 1.15)
    text(10, 380.4, "Autumn, winter and spring fill them, summer empties them. They are 90 % full at most, the last 10 % stays free for the rain. All water is cleaned before use.", "drawing_label", 1)
    got = lambda *m: "{:,.0f} m³".format(round(sum(AT("fill", k) for k in m) * 1000, -2))     # river water into the stores
    text(266, 262.5, got("Mar", "Apr", "May") + " in spring", "drawing_label", 1)
    text(195.5, 262.5, got("Dec", "Jan", "Feb") + " in winter", "drawing_label", 1, "r")
    text(665.5, 264.5, got("Sep", "Oct", "Nov") + " in autumn", "drawing_label", 1, "r")
    text(xs + 6, 166, "{:,.0f} m³".format(round(DRY * 1000, -2)), "drawing_title", 1)
    text(xs + 6, 172, "evaporate from the whole river, July to")
    text(xs + 6, 177, "September, and are given back")
    tot = [sum(v) for v in FROM]
    log("river July-September %.1f thousand m3: stream %.0f %%, tanks %.0f %%, open %.1f; driest case tanks %d m3" % (DRY, 100 * tot[0] / DRY, 100 * tot[1] / DRY, tot[2], RIV["worst"]["r_store"]))
    log("a year: rain %d, river %d, overflow %d, to the river %d, to the fields %d m3" % tuple(round(v) for v in (sum(RIV["rain"]), sum(RIV["fill"]), sum(RIV["spill"]), sum(RIV["r_store"]), sum(RIV["f_store"]))))
    # the summer water, enlarged: 1 mm = 1 cm, split by its sources
    x, y, n = 548, 168, MIN_H * 100 * tot[0] / DRY
    a, v = sx(2, 53.0), YBED
    lines([((a, v), (x, y - MIN_H * 100)), ((a + 5, v), (x + 32, y - MIN_H * 100))], GREY, 0.13)
    collected(x, y - MIN_H * 100, x + 32, y - n)
    box(x, y - n, x + 32, y, WATER, WLINE, 0.25)
    lines([((x - 1.5, y), (x + 33.5, y))], INK, 0.7)
    xe = text(x + 35, y - n - 2, "%.0f %%" % (100 * tot[1] / DRY), "drawing_title", 1)
    text(xe + 1.5, y - n - 2, "collected water")
    xe = text(x + 35, y - 1.6, "%.0f %%" % (100 * tot[0] / DRY), "drawing_title", 1)
    text(xe + 1.5, y - 1.6, "stream")
    text(x, y + 6, "movable sills hold it, higher in winter,")
    text(x, y + 11, "flat in floods, proposed")
    # the fields: one small square = one hectare, filled by its share of the yearly water
    area = J["lands"]["cropland_ha"] + J["lands"]["orchard_ha"]
    back = DRY / (sum(NEED) / area)
    log("fields %.2f ha, %.0f m3 a hectare and year; stream, tanks, town %.0f %.0f %.0f thousand m3; back to the river %.0f m3 = %.2f ha = %.1f %%" % (area, sum(NEED) * 1000 / area, *YEAR, DRY * 1000, back, 100 * DRY / sum(NEED)))
    x, y, c = 684, 171, 6.0
    text(x, 167.5, "%.0f ha of croplands" % area, "heading", 1)
    p = [100 * v / sum(YEAR) for v in YEAR]
    cut = [round(0.36 * p[0]), round(0.36 * (p[0] + p[1]))]
    for k in range(36):
        u, v = 746 + k % 6 * c, y + k // 6 * c
        if k < cut[0]:
            box(u, v, u + c - 0.9, v + c - 0.9, WATER, WLINE, 0.25)
        else:
            (collected if k < cut[1] else town)(u, v, u + c - 0.9, v + c - 0.9)
    X = x
    for k, t in enumerate(("from the stream", "from our stores", "from the town")):
        (box if k == 0 else collected if k == 1 else town)(X, y + 3 + 11 * k, X + 5, y + 8 + 11 * k, *((WATER, WLINE, 0.25) if k == 0 else ()))
        xe = text(X + 7.5, y + 8 + 11 * k, "%.0f %%" % p[k], "drawing_title", 1)
        text(xe + 1.5, y + 8 + 11 * k, t)
    v = y + 6 * c + 4
    for k in range(int(back) + 1):
        box(x + k * c, v, x + k * c + (c - 0.6) * min(back - k, 1), v + c - 0.6, WATER)
    xe = text(x + (int(back) + 1) * c + 1, v + 4.6, "%.1f ha" % back, "drawing_title", 1)
    text(xe + 2, v + 4.6, "1 square = 1 ha")
    text(x, v + 10.2, "of cropland water evaporates from the river")
    xe = text(8, 394, "In a tight concrete bed the river never runs dry", "heading", 1)
    text(xe + 5, 394, "Summer water: %.0f %% stream, %.0f %% our tanks. The croplands come next." % tuple(100 * v / DRY for v in tot[:2]), "drawing_title")
    # treated town water goes from the town's plant straight into the pipe of the croplands
    y = ytw
    box(XE + 9, y - 4.5, XE + 19, y + 4.5, WHITE, INK, 0.5)
    lines([((XE + 9, y + k), (XE + 19, y + k)) for k in (-1.5, 1.5)], INK, 0.25)
    tube([[(XE + 19, y), (783, y)]], WHITE, 2.6, heads=(0,), edge=WLINE)
    text(XE + 23, y - 4, "Treated town water, cleaned again", "drawing_label", 1)
    text(XE + 23, y + 7.6, "up to {:,.0f} m³ a day for the fields, backup for the river".format(round(RIV["town_peak_m3_day"], -2)))
    # key
    x = 8
    for i in range(4):
        box(x + i * 5.6, 402.4, x + 5 + i * 5.6, 407.4, SEASON[3 * i])
    x = text(x + 24, 406.6, "stream water by season") + 9
    box(x, 402.4, x + 5, 407.4, SEASON[6])
    lines([((x + t, 402.9), (x + t, 406.9)) for t in (0.9, 2.0, 3.1, 4.2)], WHITE, 0.3)
    x = text(x + 7, 406.6, "part for the fields") + 9
    box(x, 402.4, x + 5, 407.4, WATER)
    x = text(x + 7, 406.6, "from the stream") + 9
    collected(x, 402.4, x + 5, 407.4)
    x = text(x + 7, 406.6, "from our stores") + 9
    town(x, 402.4, x + 5, 407.4)
    text(x + 7, 406.6, "treated town water")
    text(W - 8, 406.6, "One area scale, July to September also 4 times enlarged. Stream cuts at true heights. Tank depth 2 times. Tanks and pipes proposed.", al="r")
    text(W - 8, 399.8, "The trees are planes and tamarisks: bare in winter, no evergreens.", al="r")
    text(W - 8, 393, "Movable sills in the bed and the three lowest stone rows are proposed. Dry months counted day by day.", al="r")
    doc.save(os.path.join(OUT, "water_balance.pdf"), garbage=4, deflate=True)
    pg.get_pixmap(dpi=100).save(os.path.join(OUT, "water_balance_preview.png"))
    log("RESULT ok")


main()
