# -*- coding: utf-8 -*-
"""bergama_water_story_v17.py (25 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm). New composition, written from zero.
One drawing, the year runs from left (December) to right (November) on the whole sheet:
  the river      one real cut through the Selinos in four seasons, drawn by the script of the node sections (water_seasons_scene_v1.json)
  the ground     everything that collects rain stands on one line, each surface with its own store below it (water_tanks_cuts_v2.json, water_canopy_v1.json)
  the stores     all of them together as one long tank, water level month by month (level_end_of_month in water_river15_v5.json)
  the stream     hangs below its line, depth = m3 a month (water_balance_month_thousand_m3.csv)
  the croplands  one strip; stream and stores come from above, treated town water from below
Every pipe and band has one scale: 1 mm of width = 3,000 m3 a year. Rain = thin lines, stream = light, our stores = dark, town = white.
python bergama_water_story_v17.py --out DIR        writes water_balance.pdf + preview. Works when the log ends with "RESULT ok".
Tree pictures and surface textures come from the project files (TREES, TEXTURES below). Needs PyMuPDF, numpy, Pillow, shapely."""
import csv, io, json, os, random, sys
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
UP = 0.0


def load(n):
    with open(os.path.join(DATA, n), encoding="utf-8") as f:
        return json.load(f)


EL = {e["key"]: e for e in load("element_pens_v7.json")["elements"]}
T = {s["key"]: s["min_mm"] for s in load("text_sizes_v1.json")["sizes"]}
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
fill = lambda k, i=0: rgb(EL[k]["fill"][i])
line = lambda k: rgb(EL[k]["line"])
INK, GREY, WATER, WLINE, WHITE = fill("cut"), line("edge"), fill("water"), line("water"), (1, 1, 1)
FIELD, FLINE, STONE = fill("lawn"), line("lawn"), site.rgb(site.LOOK["under"]["store"]["wall"])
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
    sh.finish(color=l, width=mm * MM, dashes=dash, lineCap=1, closePath=False)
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
MONTHS = ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
ROW = {r["month"]: r for r in csv.DictReader(open(os.path.join(DATA, "water_balance_month_thousand_m3.csv"), encoding="utf-8"))}
STREAM = [float(ROW[m]["stream_middle"]) * 1000 for m in MONTHS]
RIV = load("water_river15_v5.json")                                # day by day, mean of 12 cases, January to December, m3
year = lambda k: [RIV[k][11]] + RIV[k][:11]                        # December first
LAND = load("water_balance_results_default.json")["lands"]
ROOF = {"hub": 1585, "begum": 1611, "n6": 4104}                    # m2 in plan, from the models
RAIN = {k: a * 0.6196 * 0.8 * 0.9 for k, a in ROOF.items()}
RAIN["canopies"] = 3427 * 0.6196 * 0.8 * 0.9                       # closed panels of all 17 canopies, measured in the model
ROAD = 16545.0                                                     # m2 in the site model
HARD = RIV["rain_year_m3"] - sum(RAIN.values())
RAIN["roads"] = HARD * ROAD / RIV["hard_m2"]
RAIN["pavings"] = HARD - RAIN["roads"]                             # pavings and quays together
HOLD = {"hub": 1149 * 3, "begum": 1111 * 3, "n6": 2543 * 3, "roads": 11900, "pavings": 32380, "canopies": 1220, "quays": 14500}
#       below the buildings 3 m of water, below the surfaces 1 m (70 % of the usable places); all proposed
CUTS = load("water_tanks_cuts_v2.json")
CANOPY = load("water_canopy_v1.json")
SC = load("water_seasons_scene_v1.json")
DEEP = {"winter": 0.40, "spring": 0.15, "summer": 0.15, "autumn": 0.15}      # m of water, held by movable sills (Aras 24 Dec)
FLOOD = 1.16                                                       # m above the bed, January 2016 (Manning, script v16)

# ------------------------------------------------------------------ the page
PW, CW = W / 4, W / 12                                             # one season, one month
KX = (PW - 6.0) / (SC["x"][1] - SC["x"][0])                        # mm for one metre of the river cut, lengths and heights alike
YBED = 98.0                                                        # bed of the river
yz = lambda z: YBED - (z - SC["bed"]) * KX
sx = lambda i, x: i * PW + 3.0 + (x - SC["x"][0]) * KX
YG, KB, KT = 171.0, 1.7, 5.1                                       # ground of the collecting surfaces, mm for one metre, stores 3 x as deep
BAND = 3000.0                                                      # m3 a year for one mm of width
YT, TK = 213.0, 1600.0                                             # roof of the long tank, m3 for one mm of its height
YF = YT + sum(HOLD.values()) / TK                                  # its floor
YS, SK = YF + 9.0, 125000.0                                        # line of the stream, m3 a month for one mm of depth
YC, HC, YW = 337.0, 13.0, 372.0                                    # croplands: top and height; town water starts here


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


def tube(paths, f, w=2.6, heads=(), edge=None):
    """pipes that run into each other as one shape with rounded corners; heads = the path numbers that end in an arrow"""
    R, parts = 6.0, []
    for k, p in enumerate(paths):
        q = [np.array(a, float) for a in p]
        if k in heads:
            u = (q[-1] - q[-2]) / np.linalg.norm(q[-1] - q[-2])
            tip, e, v = q[-1], q[-1] - u * max(w * 0.6, 2.2), np.array([-u[1], u[0]])
            parts.append(Polygon([tip, e + v * max(w / 2 + min(w * 0.35, 3), 1.3), e - v * max(w / 2 + min(w * 0.35, 3), 1.3)]))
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


def rings(rs, f):
    sh = pg.new_shape()
    for ring in rs:
        p = [(x * MM, (y - UP) * MM) for x, y in ring]
        sh.draw_polyline(p + p[:1])
    sh.finish(fill=f, color=None, width=0, even_odd=True)
    sh.commit()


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


def rain(x, y0, y1, m3, gap=0.75):
    """falling rain as fine lines; the bundle is as wide as its water"""
    w = m3 / BAND
    n = max(int(round(w / gap)), 1)
    xs = [x] if n == 1 else np.linspace(x - w / 2, x + w / 2, n)
    lines([((u, y0 + (k % 3) * 2.2), (u, y1)) for k, u in enumerate(xs)], WLINE, 0.35)


def filt(x, y, w):
    """a filter: a short bed of sand across the pipe"""
    box(x - w / 2 - 2, y - 2, x + w / 2 + 2, y + 2, WHITE, INK, 0.35)
    lines([((x - w / 2 - 1 + k, y + 1.2), (x - w / 2 + k, y - 1.2)) for k in np.arange(0, w + 1.1, 1.3)], INK, 0.2)


num = lambda v, d=-2: "{:,.0f} m³".format(round(v, d))


def pair(x, y, a, b, al="l"):
    """bold amount and its plain name on one line"""
    if al == "r":
        x -= (FT[1].text_length(a, T["drawing_label"] / CAP * MM) + FT[0].text_length(b, T["drawing_label"] / CAP * MM)) / MM + 1.5
    return text(text(x, y, a, "drawing_label", 1) + 1.5, y, b)


def soil(y0, y1):
    """the earth of the site sections, fading downwards"""
    n, m = 4, site.SURF["tile_m"] * 16
    w, h = int(W * n), int((y1 - y0) * n)
    t = np.asarray(Image.open(os.path.join(TEXTURES, "soil.png")).convert("RGB").resize((m, m), Image.LANCZOS))
    t = np.tile(t, (h // m + 1, w // m + 1, 1))[:h, :w]
    al = 0.75 * np.linspace(1, 0, h)[:, None] ** 0.8 * np.ones((1, w))
    b = io.BytesIO()
    Image.fromarray(np.dstack([t, al * 255]).astype("uint8")).save(b, "PNG")
    pg.insert_image(fitz.Rect(0, y0 * MM, W * MM, y1 * MM), stream=b.getvalue(), keep_proportion=False)


def store(a, b, y0, y1):
    """one store in the ground, nine tenths full"""
    box(a - 1, y0 - 1, b + 1, y1 + 1, STONE, THIN, 0.18)
    box(a, y0, b, y1, WHITE)
    box(a, y0 + 0.1 * (y1 - y0), b, y1, WLINE)


LIFE = {"winter": "walk above", "spring": "sit by the water", "summer": "play in the bed", "autumn": "meet under the canopies"}


def river():
    rn = random.Random(1)
    for i, c in {0: 330, 1: 150, 3: 170}.items():                  # in the order of the season's rain: 285, 149, 29, 157 mm
        q = [(i * PW + rn.uniform(3, PW - 2), rn.uniform(26, 68)) for _ in range(c)]
        lines([((x, y), (x - 1.4, y + 5)) for x, y in q], site.rgb(site.LOOK["thin_far"]), 0.2)
    for i, key in enumerate(DEEP):
        season(i, key, DEEP[key])
        x = text(i * PW + 8, 14, key.capitalize(), "heading", 1)
        text(x + 4, 14, LIFE[key], "drawing_title")
        text(sx(i, (49, 44, 44, 33)[i]), YBED + 9, "%.0f cm" % (DEEP[key] * 100), "drawing_title", 1, "c")
    y = yz(SC["bed"] + FLOOD)
    lines([((sx(0, 23.3), y), (sx(0, 62.0), y))], WLINE, 0.35, "[4 3] 0")
    text(sx(0, 59.5), y - 1.6, "flood, January 2016", al="r")


GROUND = (("hub", "Connection Hub", 9.0, 13.0, ((15.0, 39.4), (49.8, 90.3)), 0.62),
          ("pavings", "Pavings", 154.0, 253.0, None, 0.5),
          ("begum", "Community Production Center", 270.0, 0.2, ((0.5, 63.7), (67.5, 87.8)), 0.70),
          ("roads", "Roads", 422.5, 447.0, None, 0.95),
          ("n6", "Research + Education Centre", 466.0, 1.0, ((27.5, 131.0),), 0.62),
          ("canopies", "Canopies", 703.0, 735.0, None, 0.70),
          ("quays", "Quays", 744.0, 792.0, None, 0.6))


def ground():
    """what collects the rain, on one line, with its store and the pipe down to the long tank"""
    soil(YG, YT)
    who = ["walk_1", "adult_child_1", "stand_2", "walk_2", "stand_1", "stand_3"]
    share = HOLD["pavings"] / (HOLD["pavings"] + HOLD["quays"])    # their rain is known together only; the bundles are split like their stores
    down = {}
    for k, name, x0, m0, spans, at in GROUND:
        if spans:
            q = lambda ring: [(x0 + (x - m0) * KB, YG - max(z, -0.3) * KB) for x, z in ring]
            keep = lambda part: [q(r) for r in CUTS[k][part] if max(p[0] for p in r) > m0]
            x1 = x0 + (spans[-1][1] - m0) * KB
            xr = x0 + (x1 - x0) * at
            roof = min(y for r in keep("cut") for (xa, ya), (xb, yb) in zip(r, r[1:] + r[:1]) if min(xa, xb) - 0.01 <= xr <= max(xa, xb) + 0.01 for y in [ya + (yb - ya) * ((xr - xa) / (xb - xa) if xb != xa else 0)])
            rain(xr, 137, roof, RAIN[k])
            rooms(q, [r for r in CUTS[k]["silhouette"] if max(p[0] for p in r) > m0])
            inside(q, CUTS[k], m0, x0)
            for part, f in (("glass", fill("glass")), ("cut", INK)):
                if keep(part):
                    rings(keep(part), f)
            sp = [(x0 + (a - m0) * KB, x0 + (b - m0) * KB) for a, b in spans]
            for (a, b), (c, d) in zip(sp, sp[1:]):
                box(b, YG + 12, c, YG + 13.6, WLINE)
            y0, y1 = YG + 2.4, YG + 2.4 + 3 * KT
            a, b = max(sp, key=lambda p: p[1] - p[0])
        else:
            a, b = x0, m0
            sp, y0, y1 = [(a + 1, b - 1)], YG + 0.5 * KT, YG + 1.5 * KT
            v = RAIN["pavings"] * share if k == "pavings" else RAIN["pavings"] * (1 - share) if k == "quays" else RAIN[k]
            xr, top = a + (b - a) * at, YG
            if k == "canopies":
                f = CANOPY["faces"]
                lo = min(p[0] for _, r in f for p in r)
                s = (b - a) / (max(p[0] for _, r in f for p in r) - lo)
                sh = pg.new_shape()
                for _, r in f:
                    p = [((a + (x - lo) * s) * MM, (YG - z * s) * MM) for x, z in r]
                    sh.draw_polyline(p + p[:1])
                sh.finish(fill=site.rgb(site.LOOK["canopy_fill"]), color=site.rgb(site.LOOK["canopy_line"]), width=0.1 * MM, even_odd=False)
                sh.commit()
                top = YG - max(p[1] for _, r in f for p in r) * s
            rain(xr, 137, top - 0.4, v)
            box(a, YG, b, YG + 1.1, INK if k == "roads" else GREY)
            for j, x in enumerate(np.arange(a + 6, b - 3, 11)):
                if abs(x - xr) > v / BAND / 2 + 2:
                    cutout(who[(j + len(k)) % 6], x, YG, 1.75 * KB, INK, flip=j % 2 == 1)
        for u, v1 in sp:
            store(u, v1, y0, y1)
        if spans:
            text(a + 3, y1 - 3.6, num(HOLD[k]), "drawing_title", 1, col=WHITE)
            v = RAIN[k]
        else:
            text(a, y1 + 6.4, num(HOLD[k], -2 if HOLD[k] > 5000 else -1), "drawing_label", 1)
        box(xr - max(v / BAND, 0.35) / 2, y1 + 1, xr + max(v / BAND, 0.35) / 2, YT + 2, WLINE)
        text(x0, 128, name, "drawing_title", 1 if spans else 0)
    pair(xr0("hub"), 134, num(RAIN["hub"], -1), "rain a year")
    pair(154, 134, num(RAIN["pavings"], -3), "rain, with the quays")
    pair(xr0("begum"), 134, num(RAIN["begum"], -1), "rain")
    text(422.5, 134, num(RAIN["roads"]), "drawing_label", 1)
    pair(xr0("n6"), 134, num(RAIN["n6"], -1), "rain")
    text(703, 134, num(RAIN["canopies"], -1), "drawing_label", 1)
    box(0, YG, W, YG + 0.9, INK)


xr0 = lambda k: next(g[2] for g in GROUND if g[0] == k)


def tank():
    """all stores together; the water level is the real one of the mean year"""
    lev = year("level_end_of_month")
    box(-2, YT, W + 2, YF, WHITE)
    pts = [(0, YF - (RIV["level_end_of_month"][10] / TK))] + [((i + 1) * CW, YF - v / TK) for i, v in enumerate(lev)]
    poly(pts + [(W, YF), (0, YF)], WLINE)
    box(-2, YT - 1.2, W + 2, YT, STONE, THIN, 0.18)
    box(-2, YF, W + 2, YF + 1.2, STONE, THIN, 0.18)
    y = YF - 0.9 * sum(HOLD.values()) / TK
    lines([((0, y), (W, y))], INK, 0.2, "[3 2] 0")
    return pts


def taps():
    """river water into the stores, store water back into the river"""
    f = year("fill")
    y0 = YBED + 1
    for x, v, t in ((146.5, sum(f[:3]), "winter"), (261.5, sum(f[3:6]), "spring"), (694, sum(f[9:]), "autumn")):
        tube([[(x, y0), (x, YT + 9)]], WATER, v / BAND, heads=(0,), edge=WLINE)
        pair(x + 4, 118, num(v), "from the river")
    x, v = 455, sum(RIV["r_store"])
    tube([[(x, YT + 15), (x, y0)]], WLINE, v / BAND, heads=(0,))
    filt(x, 192, v / BAND)
    pair(x + 8, 118, num(v), "back to the river")
    pair(566, 118, num(sum(RIV["evap_m3"][6:9])), "evaporate, July to September")
    log("into the stores from the river %d, back %d" % (sum(f), v))


def stream():
    pts = [(0, YS)]
    for i, v in enumerate(STREAM):
        pts += [(i * CW, YS + v / SK), ((i + 1) * CW, YS + v / SK)]
    poly(pts + [(W, YS)], WATER)
    lines(list(zip(pts[1:], pts[2:])), WLINE, 0.35)
    lines([((0, YS), (W, YS))], WLINE, 0.35)
    for i, m in enumerate(MONTHS):
        text(i * CW + 2, YS - 2.2, m, "drawing_label")
        d = STREAM[i] / SK
        text(i * CW + 2, YS + d + 5 if d < 9 else YS + d - 2, "{:,.0f}".format(round(STREAM[i], -3)), "drawing_label", 1)


def lands():
    s, o, t = year("f_stream"), year("f_store"), year("f_town")
    box(0, YC, W, YC + HC, FIELD)
    lines([((x, YC + HC), (x + 3, YC)) for x in np.arange(0, W, 3)], WHITE, 0.25)
    for i in range(12):
        x = i * CW + 24
        for v, y0, y1, f, e in ((o[i], YF - 0.5, YC, WLINE, None), (s[i], YS + STREAM[i] / SK - 0.3, YC, WATER, WLINE)):
            w = v / BAND
            if w > 0.2:
                if v == o[i]:
                    tube([[(x + w / 2, y0), (x + w / 2, y1)]], f, w, heads=(0,), edge=e)
                    x += w + max(w * 0.7, 3)
                else:
                    tube([[(x + w / 2, y0), (x + w / 2, y1)]], f, w, heads=(0,), edge=e)
        w = t[i] / BAND
        if w > 0.2:
            u = i * CW + 24 + 14
            tube([[(u, YW), (u, YC + HC)]], WHITE, w, heads=(0,), edge=WLINE)
    lines([((5 * CW, YW), (W, YW))], WLINE, 0.6)
    p = [sum(v) for v in (s, o, t)]
    x = text(8, YC + 8.8, "Croplands", "drawing_title", 1)
    text(x + 2, YC + 8.8, "%.0f ha" % (LAND["cropland_ha"] + LAND["orchard_ha"]), "drawing_title")
    x = 8
    for n, v, f in zip(("stream", "our stores", "treated town water"), p, (WATER, WLINE, WHITE)):
        w = v / sum(p) * 320
        box(x, YC + HC + 6, x + w, YC + HC + 13, f, WLINE, 0.35)
        text(x, YC + HC + 19, "%.0f %%" % (100 * v / sum(p)), "drawing_title", 1)
        text(x, YC + HC + 24.5, n)
        x += w
    text(W - 8, YW + 5.5, num(p[2]) + " treated town water a year", al="r")
    log("croplands: stream %.0f, stores %.0f, town %.0f m3" % tuple(p))


def main():
    os.makedirs(OUT, exist_ok=True)
    river()
    tank()
    ground()
    taps()
    stream()
    lands()
    x = text(9.05 * CW, YT + 16, "All stores", "heading", 1)
    text(x + 3, YT + 16, num(sum(HOLD.values())), "drawing_title")
    text(9.05 * CW, YT + 22, "water level through the year, 90 % at most")
    text(3 * CW + 4, YS + 50, "Selinos", "heading", 1)
    text(3 * CW + 4, YS + 56, "m³ a month")
    # key
    x = 8
    y = 388
    for v in (10000,):
        box(x, y - 4, x + v / BAND, y, WLINE)
        x = text(x + v / BAND + 2, y, "band as wide as its water: 10,000 m³") + 8
    text(W - 8, y, "Proposed: stores, pipes, movable sills, three lowest stone rows. All water is cleaned before use. Depth of the stores 3 times.", al="r")
    doc.save(os.path.join(OUT, "water_balance.pdf"), garbage=4, deflate=True)
    pg.get_pixmap(dpi=100).save(os.path.join(OUT, "water_balance_preview.png"))
    log("RESULT ok")


main()
