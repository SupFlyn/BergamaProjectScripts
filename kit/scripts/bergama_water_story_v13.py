# -*- coding: utf-8 -*-
"""bergama_water_story_v13.py (24 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm): the whole water story in one drawing.
Read from top to bottom, December to November:
  four seasons  one real cut through the Selinos, four times (ground = water_story_ground_v1.json, line and flows = four_seasons_v1.json,
                water depth calculated here with Manning, never below 15 cm; heights 2.6 x,
                9 m of the flat bed left out at the break mark so that the stepped terraces are large)
  twelve months one square per month, area = thousand m3, one scale: what the stream brings, what the fields take, what is missing
                (water_balance_month_thousand_m3.csv)
  the stores    a tank below each of the three buildings (real long cuts, water_tanks_cuts_v2.json), a PROPOSAL. At most = ground floor with
                walls x 3 m of water; rain = roof x 619.6 mm x 0.8 x 0.9 (example of the Turkish ministry's guide). Another 60,000 m3 (Aras 24 Dec) lie right below
                the surfaces that collect the rain: roads, pavings, canopies, quays (sizes proposed). All tanks at most 90 % full; river first, then the fields, town water last.
python bergama_water_story_v13.py --out DIR        writes water_balance.pdf + preview. Works when the log ends with "RESULT ok".
Canopies (24 Dec): a real one (water_canopy_v1.json) on the upper walk of every season; rain on the closed panels of all 17, same factors as the roofs.
The look of every cut (ground line, earth, roots, trees, reeds, canopies, stores) is the look of our site sections: bergama_section_look_v1_5.py + section_look_v1.json.
Tree pictures and surface textures come from the project files (TREES, TEXTURES below). Needs PyMuPDF, numpy, Pillow, shapely."""
import csv, io, json, math, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image
import bergama_section_look_v1_5 as site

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
LOCAL = (("roads", 11900, 8.0, 140.0), ("pavings", 32300, 150.0, 330.0), ("canopies", 1300, 340.0, 440.0), ("quays", 14500, 462.0, 625.0))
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
S0, S1 = 81.5, 25.5                                                # the part of the cut that is shown, seen downstream: north bank left
B0, B1 = 55.0, 46.0                                                # flat bed left out between these two places
KX = PW / (S0 - S1 - (B0 - B1))
KZ = 2.6 * KX
Y50 = 101.0                                                        # sheet height of level 50.00
yz = lambda z: Y50 + (50.0 - z) * KZ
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


def ground_pts(i):
    m = (D >= S1) & (D <= S0) & ((D <= B1) | (D >= B0))
    d, z = D[m][::-1], Z[m][::-1].copy()
    e = 2.0                                                        # the last 2 m of each bank run to one common height, so the four cuts join
    z = np.where(S0 - d < e, 50.0 + (z - 50.0) * (S0 - d) / e, z)
    z = np.where(d - S1 < e, 50.0 + (z - 50.0) * (d - S1) / e, z)
    return [(sx(i, a), yz(b)) for a, b in zip(d, z)]


def water(i, h, op=1.0, f=WATER):
    """the wet part of the bed at water depth h"""
    g = ground_pts(i)
    yw = yz(BED + h)
    w = [p for p in g if p[1] > yw and p[0] < sx(i, 34.4)]
    if w:
        poly([(w[0][0], yw)] + w + [(w[-1][0], yw)], f, None, op=op)
    return (w[0][0], w[-1][0], yw)


def gy(i, d):
    return yz(float(np.interp(d, D, Z)))


def sx(i, d):
    """place on the sheet; the part between B0 and B1 is left out"""
    return i * PW + (S0 - d - min(max(B0 - d, 0), B0 - B1)) * KX


def canopy(i, x0, y0):
    """side view of a real canopy, feet on the upper walk; its rain falls from the low edges onto the paving"""
    q = lambda f: [(x0 + x * KX, y0 - max(z, 0) * 7.6) for x, z in f]
    L = site.LOOK
    col = {"glass": L["canopy_glass"], "roof": L["canopy_fill"], "slat": "D8D6D0", "beam": L["canopy_frame"], "tree": L["canopy_frame"]}
    sh = pg.new_shape()                                            # all faces in one go; first the outline around the whole canopy
    for out in (True, False):
        for t, f in CANOPY["faces"]:
            sh.draw_polyline([(x * MM, (y - UP) * MM) for x, y in q(f)])
            ln = site.rgb(L["canopy_line"] if out or t in ("glass", "roof") else col[t])
            sh.finish(fill=None if out else site.rgb(col[t]), color=ln, width=(0.4 if out else 0.05) * MM, closePath=True, lineJoin=1)
    sh.commit()


class Cut(site.Section):
    """the four cuts on this sheet, drawn by the script of the site sections: 1 unit = one metre along the cut, heights already enlarged"""

    def __init__(self, ground):
        self.s = {"x": [0, W / KX], "ground": [(x / KX, -y / KX) for x, y in ground], "season": "winter"}
        self.trees, self.textures, self.page, self.pics = TREES, TEXTURES, pg, {}
        self.k, self.x0, self.z1, self.thin = KX * MM, 0, -UP / KX, site.LOOK["thin_mm"] * MM

    def season(self, key):
        self.s["season"], self.pics = key, {}


# name, place on the cut (m), height (mm), distance behind the cut: every season has the same three trees, and all of them stay inside its part of the sheet
STAND = (("acer3", 33.0, 40, 60), ("acer5", 29.0, 52, 5), ("acer2", 77.9, 33, 4))


# on this sheet the trees also tell the season: a little stronger than in the site sections, light green, dark green, orange
site.LOOK["tree_near"].update(saturation=1.0, lighten=0.14)
site.LOOK["tree_mid"].update(saturation=0.8, lighten=0.42)
site.LOOK["tree_tint"].update(spring=[1.12, 1.20, 0.78], summer=[0.72, 0.90, 0.62], autumn=[1.30, 0.92, 0.55])


def season(c, i, s, h):
    """one season on the cut"""
    key = s["key"]
    c.season(key)
    for name, d, m, v in STAND:
        c.tree({"x": sx(i, d) / KX, "z": -(gy(i, d) + 0.6) / KX, "h": m / KX, "v": v, "green": key in ("spring", "summer"),
                "file": name + ("_0_bare.png" if key == "winter" else "_0_autumn.png")})
    fl = None
    if key == "winter":
        fl = water(i, depth(CUT["flood"]["q_m3s"]), 0.5)
    a = water(i, h)
    c.reeds({"x": [sx(i, 74.5) / KX, sx(i, 58.5) / KX], "h": 1.75 * KZ / KX})
    return a, fl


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


def pipe(pts, f, w=2.4, start=None):
    """straight runs with an arrow head at the end; start = a point above, joined by one corner"""
    if start:
        pts = [start, (start[0], pts[0][1])] + pts
    (x0, y0), (x1, y1) = pts[-2:]
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    e = (x1 - ux * 4.5, y1 - uy * 4.5)
    sh = pg.new_shape()
    sh.draw_polyline([(x * MM, (y - UP) * MM) for x, y in pts[:-1] + [e]])
    sh.finish(color=f, width=w * MM, closePath=False, lineJoin=0, lineCap=0)
    sh.commit()
    poly([(x1, y1), (e[0] - uy * 3, e[1] + ux * 3), (e[0] + uy * 3, e[1] - ux * 3)], f)


def collected(x0, y0, x1, y1):
    """collected water that stands in the bed: blue with white drops"""
    box(x0, y0, x1, y1, WATER, WLINE, 0.25)
    n, m = max(int((x1 - x0) / 2.6), 1), max(int((y1 - y0) / 2.4), 1)
    dots([(x0 + (k + 0.5 - 0.25 * (-1) ** j) * (x1 - x0) / n, y0 + (j + 0.5) * (y1 - y0) / m) for j in range(m) for k in range(n)], 0.42, WHITE)


def town(x0, y0, x1, y1):
    """treated town water: blue with upright lines"""
    box(x0, y0, x1, y1, WATER, WLINE, 0.25)
    n = max(int((x1 - x0) / 1.6), 2)
    lines([((x0 + k * (x1 - x0) / n, y0), (x0 + k * (x1 - x0) / n, y1)) for k in range(1, n)], WLINE, 0.4)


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
    box(x, y - h[0], x + a, y, c)
    lines([((x + q, y - 0.3), (x + q, y - h[0] + 0.3)) for q in np.arange(0.9, a - 0.3, 2.4 if a > 12 else 1.1)], WHITE, 0.3)
    if a > 12:
        collected(x, y - h[0] - h[1], x + a, y - h[0])
        town(x, y - a, x + a, y - h[0] - h[1])
    else:
        box(x, y - a, x + a, y - h[0], WATER)


LIFE = {"winter": ("Walking above the water", "The river takes the bed and the lowest step."),
        "spring": ("Sitting down to the river", "The water falls and gives the lowest step back."),
        "summer": ("Playing in the river bed", "15 cm of water: bed, steps and walk are all in use."),
        "autumn": ("Meeting under the canopies", "Life moves up, the lower steps wait for the river.")}
USED = {"winter": 49.0, "spring": 46.3, "summer": 46.0, "autumn": 47.7}  # m, people use the steps from this level up; summer also the bed
LIVED = fill("route")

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
        q = [(i * PW + rn.uniform(2, PW - 2), rn.uniform(58, 96)) for _ in range(c)]
        lines([((x, y), (x - 1.4, y + 5)) for x, y in q], WLINE, 0.2)
    cx, cy = 2 * PW + 152, 46
    dots([(cx, cy)], 11, fill("route"))
    lines([((cx + 14 * math.cos(a), cy + 14 * math.sin(a)), (cx + 19 * math.cos(a), cy + 19 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], MISS, 0.35)
    # ground mass, then the seasons on it
    allg = [p for i in range(4) for p in ground_pts(i)]
    marks, c = [], Cut(allg)
    site.LOOK["under"]["earth_m"] = 3.4
    for i, s in enumerate(CUT["seasons"]):
        marks.append(season(c, i, s, hs[i]))
    for i, d, z, who in ((1, 35.2, 48.16, "sit_step_3"), (1, 38.9, 46.36, "sit_step_1"), (1, 37.1, 47.26, "sit_step_3"), (2, 36.2, 47.71, "sit_step_1"), (2, 38.0, 46.81, "sit_step_3"), (3, 35.2, 48.16, "sit_step_3"), (3, 36.2, 47.71, "sit_step_1")):
        h = 0.45 * KZ / (0.42 if who == "sit_step_3" else 0.36)    # the seat of the picture lies in the stone row above
        cutout(who, sx(i, d) + 0.078 * h, yz(z), h, INK, flip=who == "sit_step_1")
    poly([(0, H + UP)] + allg + [(W, H + UP)], WHITE)
    c.earth({"paved": [(sx(i, b) / KX, sx(i, a) / KX, t) for i in range(4) for a, b, t in ((39.8, 72, "riverbed"), (34.3, 39.8, "wall"), (27.4, 34.3, "quay"))]})
    for i, s in enumerate(CUT["seasons"]):
        c.roots({}, sx(i, 77.9) / KX, 33 / KX, "acer2_0_bare.png")
    for i, s in enumerate(CUT["seasons"]):                          # the stone rows: used by people, under water, or left alone
        for a, b, z in ROWS:
            f = LIVED if z > USED[s["key"]] else WATER if z < BED + hs[i] else STONE
            box(sx(i, b), yz(z), sx(i, a - (0 if a < 30 else 0.9)), yz(z - (0.25 if a < 30 else 0.45)), f, THIN, 0.18)
        if s["key"] == "summer":                                    # the bed itself
            box(sx(i, 73), yz(BED) + 1.1, sx(i, 39.8), yz(BED) + 3.2, LIVED)
    c.poly(list(c.under(c.s["ground"]).coords), None, site.LOOK["ground_colour"], site.LOOK["ground_m"] * c.k, close=False)
    for i in range(4):                                              # the break in the flat bed
        x, y = sx(i, B0), yz(float(np.interp(B0, D, Z)))
        poly([(x - 1.7, y + 3), (x - 0.1, y - 3), (x + 1.7, y - 3), (x + 0.1, y + 3)], WHITE)
        lines([((x - 1.7, y + 3), (x - 0.1, y - 3)), ((x + 0.1, y + 3), (x + 1.7, y - 3))], INK, 0.35)
    # the canopies on the upper walk, and the way of their rain to the tanks
    for i in range(4):
        canopy(i, i * PW + 190.0 - 7.53 * KX, gy(i, 31))
        a, b, y = sx(i, 34.3) + 5.5, sx(i, 27.4) - 1.5, gy(i, 31)    # its rain runs through slot drains in the paving into a store right below
        store(a, b, y + 2.6, y + 8.4, y + 5.2)
        for x in (a + 4, (a + b) / 2, b - 4):
            box(x - 0.8, y - 0.7, x + 0.8, y + 0.7, WHITE, INK, 0.2)
            arrow(x, y + 0.7, y + 5.2, 0.8, WLINE)
            if i != 2:                                             # the drips between the columns, not in the dry summer
                lines([((x, y - 29), (x, y - 1.2))], WLINE, 0.35, "[2 3] 0")
    # people: each season on its own level
    P = 17.0
    for i, d, who, k in ((0, 32.4, "walk_1", 1), (0, 29.4, "adult_child_1", 1), (1, 32.3, "walk_2", 1), (1, 29.6, "bike_1", 1), (2, 44.0, "child_play_1", 0.8), (2, 57.3, "adult_child_1", 1),
                         (2, 41.2, "stand_1", 1), (2, 31.0, "walk_1", 1), (3, 30.2, "stand_2", 1), (3, 32.0, "stand_1", 1)):
        cutout(who, sx(i, d), gy(i, d), P * k, INK)
    for i, s in enumerate(CUT["seasons"]):
        x = i * PW + 8
        text(x, 35, s["name"].capitalize(), "board_title", 1)
        text(x, 46.8, LIFE[s["key"]][0], "drawing_title", 1)
        text(x, 52.6, LIFE[s["key"]][1])
        (xa, xb, yw), fl = marks[i]
        lines([((xa, yw), (xb, yw))], WLINE, 0.35)
        t = 5 * round(hs[i] * 20)
        text(sx(i, 61) + (8 if i == 3 else 0), yz(BED) + 9.6, "%d cm deep" % t, "drawing_title", 1, "c")
        if fl:
            lines([((fl[0], fl[2]), (fl[1], fl[2]))], WLINE, 0.35, "[4 3] 0")
            text(sx(i, 38) - 1.5, fl[2] - 2.5, "Flood, January 2016", al="r")
            text(sx(i, 42), yz(BED) + 8.5, "It would cover")
            text(sx(i, 42), yz(BED) + 13.5, "two stone rows")
    text(sx(1, 42), yz(BED) + 8.5, "Stepped terraces", "drawing_title", 1)
    text(sx(1, 42), yz(BED) + 14, "stone rows down to the bed, proposed")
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
    lines([((201, yz(BED) + 1.4), (201, 271.5))], WLINE, 2.4)
    x, y = sx(0, 34.3) + 7, gy(0, 31)
    text(x, y + 14.5, "{:,.0f} m³".format(round(CRAIN, -1)), "drawing_title", 1)
    text(x, y + 19.7, "rain a year from")
    text(x, y + 24.4, "all %d canopies" % CANOPY["canopies"])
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
    for (_, _, _, a), (_, _, b, _) in zip(LOCAL, LOCAL[1:]):        # one pipe joins them
        box(a, pt + 1.4, b, pt + 3.8, WLINE)
    pipe([(xr, 271.5), (210, 271.5), (210, pt + 1.4)], WLINE, start=(xr, yz(BED) + 3))
    lines([((199.8, 271.5), (211, 271.5))], WLINE, 2.4)
    pipe([(560, yb), (560, pt + 1.4)], WLINE)
    pipe([(210, yt + 6), (199, yt + 6)], WLINE)
    pipe([(210, yt + 6), (220, yt + 6)], WLINE)
    for k, name, x0, m0, spans, use in PLACE:
        q = lambda ring: [(x0 + (x - m0) * KB, YG - max(z, -0.3) * KB) for x, z in ring]
        for part, f in (("silhouette", BACK), ("glass", fill("glass")), ("cut", INK)):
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
    # the room of the lab, beside its tank
    x0 = PLACE[2][2]
    a, b = x0 + 3 * KB, x0 + 23 * KB
    box(a, YG + 0.6, b, yb + 1.2, STONE, THIN, 0.18)
    box(a + 1.2, YG + 1.8, b - 1.2, yb, WHITE, THIN, 0.18)
    text(a + 3, yt + 4.2, "Enriched water", "drawing_label", 1)
    text(a + 3, yt + 8.8, "for the trial plots")
    for i in range(4):
        box(a + 4 + i * 10, yb - 4.6, a + 10 + i * 10, yb, WATER if i == 3 else FIELD, GREY, 0.25)
    pipe([(b + 11, yb - 6), (b - 0.5, yb - 6)], WLINE)
    ROAD = 16545.0                                                 # m2 in the site model
    pavr = (RIV["rain_year_m3"] - CRAIN - sum(RAIN.values())) / RIV["hard_m2"]
    xe = text(10, 346, "{:,.0f} m³".format(round(pavr * ROAD, -2)), "drawing_title", 1)
    text(xe + 1.5, 346, "rain a year from our roads")
    xe = text(218, 346, "{:,.0f} m³".format(round(pavr * (RIV["hard_m2"] - ROAD), -3)), "drawing_title", 1)
    text(xe + 1.5, 346, "rain a year from all pavings and quays")
    # to the river first
    for w, f in ((3.3, WLINE), (2.4, WATER)):
        lines([((xs, yz(BED) + 9), (xs, pt + 3.8))], f, w)
        g = 0.45 if w < 3 else 0
        poly([(xs, yz(BED) + 2.4 + 2 * g), (xs - 3.9 + 2 * g, yz(BED) + 8.4 - g), (xs + 3.9 - 2 * g, yz(BED) + 8.4 - g)], f)
        lines([((XE, 358), (794, 358))], f, w)
        lines([((794, 358), (794, 189))], f, w)
        lines([((794, 189), (789, 189))], f, w)
        poly([(782 + 2 * g, 189), (789 - g, 189 - 3.9 + 2 * g), (789 - g, 189 + 3.9 - 2 * g)], f)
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
    y = yz(BED) + 2.6                                              # winter: from the bed below the terraces into the same pipe
    lines([((133, yz(BED) + 0.2), (133, y + 1.2))], WLINE, 2.4)
    pipe([(131.8, y), (199.9, y)], WLINE)
    text(198, y + 7.6, got("Dec", "Jan", "Feb"), "drawing_label", 1, "r")
    text(198, y + 12.4, "in winter", al="r")
    pipe([(669, yz(BED) + 3), (669, yt + 3)], WLINE)               # autumn: down into the tank of the centre
    text(665.5, 264.5, got("Sep", "Oct", "Nov") + " in autumn", "drawing_label", 1, "r")
    text(xs + 6, 166, "{:,.0f} m³".format(round(DRY * 1000, -2)), "drawing_title", 1)
    text(xs + 6, 172, "evaporate from the whole river, July to")
    text(xs + 6, 177, "September, and are given back")
    tot = [sum(v) for v in FROM]
    log("river July-September %.1f thousand m3: stream %.0f %%, tanks %.0f %%, open %.1f; driest case tanks %d m3" % (DRY, 100 * tot[0] / DRY, 100 * tot[1] / DRY, tot[2], RIV["worst"]["r_store"]))
    log("a year: rain %d, river %d, overflow %d, to the river %d, to the fields %d m3" % tuple(round(v) for v in (sum(RIV["rain"]), sum(RIV["fill"]), sum(RIV["spill"]), sum(RIV["r_store"]), sum(RIV["f_store"]))))
    # the summer water, enlarged: 1 mm = 1 cm, split by its sources
    x, y, n = 548, 168, MIN_H * 100 * tot[0] / DRY
    a, v = sx(2, 45.5), yz(BED)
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
            box(u, v, u + c - 0.9, v + c - 0.9, FIELD)
        else:
            (collected if k < cut[1] else town)(u, v, u + c - 0.9, v + c - 0.9)
    X = x
    for k, t in enumerate(("from the stream", "from our stores", "from the town")):
        xe = text(X, y + 8 + 11 * k, "%.0f %%" % p[k], "drawing_title", 1)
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
    y = 370.5
    for w, f in ((3.3, WLINE), (2.4, WATER)):
        lines([((794, 357.6), (794, y + 1))], f, w)
    box(XE + 9, y - 4.5, XE + 19, y + 4.5, WHITE, INK, 0.5)
    lines([((XE + 9, y + k), (XE + 19, y + k)) for k in (-1.5, 1.5)], INK, 0.25)
    town(XE + 19, y - 1.6, 787.6, y + 1.6)
    poly([(792.2, y), (787.6, y - 3), (787.6, y + 3)], WLINE)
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
    x = text(x + 7, 406.6, "from the tanks") + 9
    town(x, 402.4, x + 5, 407.4)
    x = text(x + 7, 406.6, "treated town water") + 9
    box(x, 402.4, x + 5, 407.4, LIVED, GREY, 0.2)
    text(x + 7, 406.6, "used by people in this season")
    text(W - 8, 406.6, "One area scale, July to September also 4 times enlarged. Stream cuts: heights 2.6 times, 9 m of bed left out. Tank depth 2 times. Tanks and pipes proposed.", al="r")
    text(W - 8, 399.8, "The trees are planes and tamarisks: bare in winter, no evergreens.", al="r")
    text(W - 8, 393, "Movable sills in the bed are proposed. Dry months counted day by day.", al="r")
    doc.save(os.path.join(OUT, "water_balance.pdf"), garbage=4, deflate=True)
    pg.get_pixmap(dpi=100).save(os.path.join(OUT, "water_balance_preview.png"))
    log("RESULT ok")


main()
