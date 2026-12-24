# -*- coding: utf-8 -*-
"""bergama_water_story_v2.py (24 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm): the whole water story in one drawing.
Read from top to bottom, December to November:
  four seasons  one real cut through the Selinos, four times (ground = water_story_ground_v1.json, line and flows = four_seasons_v1.json,
                water depth calculated here with Manning; heights 3 x)
  twelve months one square per month, area = thousand m3, one scale: what the stream brings, what the fields take, what is missing
                (water_balance_month_thousand_m3.csv)
  the stores    a tank below each of the three buildings (real long cuts, water_tanks_cuts_v1.json), a PROPOSAL. At most = ground floor with
                walls x 3 m of water; rain = roof x 619.6 mm x 0.8 x 0.9 (example of the Turkish ministry's guide). They serve the stream bed,
                the gardens and the lab, never the fields: what the fields miss stands beside them at the same scale.
python bergama_water_story_v2.py --out DIR        writes water_balance.pdf + preview. Works when the log ends with "RESULT ok".
Only season() draws the sections, so their style can be changed there alone. Needs PyMuPDF, numpy, Pillow."""
import csv, io, json, math, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
OUT = os.path.abspath(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else os.path.abspath("water_story")
W, H, MM, CAP = 801.0, 393.0, 72 / 25.4, 0.716


def load(n):
    with open(os.path.join(DATA, n), encoding="utf-8") as f:
        return json.load(f)


EL = {e["key"]: e for e in load("element_pens_v7.json")["elements"]}
T = {s["key"]: s["min_mm"] for s in load("text_sizes_v1.json")["sizes"]}
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
fill = lambda k, i=0: rgb(EL[k]["fill"][i])
line = lambda k: rgb(EL[k]["line"])
INK, GREY, WATER, WLINE, WHITE = fill("cut"), line("edge"), fill("water"), line("water"), (1, 1, 1)
FIELD, FLINE, MISS, SOIL, STONE = fill("lawn"), line("lawn"), fill("marker"), fill("paving"), fill("existing")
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
    sh.draw_polyline([(x * MM, y * MM) for x, y in pts])
    sh.finish(fill=f, color=l, width=mm * MM if l else 0, closePath=close, fill_opacity=op, stroke_opacity=1, dashes=dash, lineJoin=0 if dash else 1, lineCap=0 if dash else 1)
    sh.commit()


def lines(segs, l, mm, dash=None):
    sh = pg.new_shape()
    for a, b in segs:
        sh.draw_line((a[0] * MM, a[1] * MM), (b[0] * MM, b[1] * MM))
    sh.finish(color=l, width=mm * MM, dashes=dash, lineCap=1)
    sh.commit()


def dots(pts, r, f):
    sh = pg.new_shape()
    for x, y in pts:
        sh.draw_circle((x * MM, y * MM), r * MM)
    sh.finish(fill=f, color=None, width=0)
    sh.commit()


def box(x0, y0, x1, y1, f=None, l=None, mm=0.13, op=1.0):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], f, l, mm, op=op)


def text(x, y, s, key="drawing_label", bold=0, al="l", col=INK):
    fs = T[key] / CAP * MM
    w = FT[bold].text_length(s, fs) / MM
    x -= {"l": 0, "c": w / 2, "r": w}[al]
    pg.insert_text((x * MM, y * MM), s, fontsize=fs, fontname="F%d" % bold, fontfile=FONT[bold], color=col)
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
    r = fitz.Rect((x - w / 2) * MM, (y - h) * MM, (x + w / 2) * MM, y * MM)
    p[2] = pg.insert_image(r, xref=p[2]) if p[2] else pg.insert_image(r, stream=p[0])


# ------------------------------------------------------------------ figures
CUT = load("four_seasons_v1.json")
G = np.array(load("water_story_ground_v1.json")["ground"])
D, Z = G[:, 0], G[:, 1]
BED = Z[380:780].min()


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
DRY = sum(J["strip_month_m3"][6:9]) / 1000                          # stream bed July to September
ROOF = {"hub": 1585, "begum": 1611, "n6": 4104}                   # m2 in plan, from the models
FLOOR = {"hub": 1149, "begum": 1111, "n6": 2543}                  # m2 with walls, from the models (wall share estimated)
DEEP = 3.0                                                         # m of water
RAIN = {k: a * 0.6196 * 0.8 * 0.9 for k, a in ROOF.items()}
HOLD = {k: a * DEEP for k, a in FLOOR.items()}
CUTS = load("water_tanks_cuts_v1.json")
WINTER = sum(STREAM[:3])                                          # December to February, the winter of the drawing

# ------------------------------------------------------------------ the page
PW = W / 4                                                         # one season
S0, S1 = 95.0, 20.0                                                # the part of the cut that is shown, seen downstream: north bank left
KX = PW / (S0 - S1)
KZ = 3 * KX
Y50 = 108.0                                                        # sheet height of level 50.00
yz = lambda z: Y50 + (50.0 - z) * KZ
CW = W / 12
Y_BASE, YG = 258.0, 317.0                                          # line of the months, ground of the buildings
KB = 2.45                                                          # mm for one metre of building
KT = 3 * KB                                                        # depth of the tanks 3 x, like the cuts of the stream
PLACE = (("hub", "Connection Hub", 8.0, 13.0, ((15.0, 39.4), (49.8, 90.3)), "for the stream first"),
         ("begum", "Community Production Center", 221.0, 0.2, ((0.5, 63.7), (67.5, 87.8)), "for garden, toilets and stream"),
         ("n6", "Research + Education Centre", 468.0, 1.0, ((27.5, 131.0),), "for the lab and the stream"))
RAINX = {"hub": 47.5, "begum": 60.0, "n6": 100.0}                  # where the roof lets the rain down, m from the left end
A1 = 60.0 ** 2 / max(STREAM)                                       # mm2 for one thousand m3
side = lambda v: math.sqrt(v * A1)


def ground_pts(i):
    m = (D >= S1) & (D <= S0)
    d, z = D[m][::-1], Z[m][::-1].copy()
    e = 5.0                                                        # the last 5 m of each bank run to one common height, so the four cuts join
    z = np.where(S0 - d < e, 50.0 + (z - 50.0) * (S0 - d) / e, z)
    z = np.where(d - S1 < e, 50.0 + (z - 50.0) * (d - S1) / e, z)
    return [(i * PW + (S0 - a) * KX, yz(b)) for a, b in zip(d, z)]


def water(i, h, op=1.0, f=WATER):
    """the wet part of the bed at water depth h"""
    g = ground_pts(i)
    yw = yz(BED + h)
    w = [p for p in g if p[1] > yw and p[0] - i * PW < (S0 - 34) * KX]
    if w:
        poly([(w[0][0], yw)] + w + [(w[-1][0], yw)], f, None, op=op)
    return (w[0][0], w[-1][0], yw)


def gy(i, d):
    return yz(float(np.interp(d, D, Z)))


def sx(i, d):
    return i * PW + (S0 - d) * KX


def reeds(i, a, b, key, h):
    rnd = random.Random(i)
    segs, heads = [], []
    for d in np.arange(a, b, 0.22):
        x, y = sx(i, d), gy(i, d)
        t = h * rnd.uniform(0.7, 1.1)
        k = rnd.uniform(-1.6, 1.6)
        segs.append(((x, y), (x + k, y - t)))
        heads.append(((x + k, y - t), (x + k * 1.15, y - t - 2.2)))
    lines(segs, fill(key), 0.3)
    lines(heads, fill(key), 0.9)


def season(i, s, h):
    """one season on the cut; the only place that knows the look of the sections"""
    key = s["key"]
    # trees behind
    tint = fill("tree_" + key)
    for name, d, m in (("plane_2", 90.5, 52), ("tamarisk_1", 85.0, 34), ("plane_3", 23.5, 48)):
        if key == "winter":
            bare(sx(i, d), gy(i, d), m, tint)
        else:
            cutout(name, sx(i, d), gy(i, d) + 0.3, m, tint)
    fl = None
    if key == "winter":
        fl = water(i, depth(CUT["flood"]["q_m3s"]), 0.5)
    a = water(i, h)
    reeds(i, 57.0, 77.3, "reed_" + key, 13)
    return a, fl


BARE = load("assets_hires.json")["lib"]["plane_bare"]


def bare(x, y, h, col):
    sh = pg.new_shape()
    for r in BARE["parts"][0]["fill"] if isinstance(BARE["parts"][0]["fill"][0][0], list) else [p["fill"] for p in BARE["parts"] if p.get("fill")]:
        q = [((x + p[0] * h) * MM, (y - p[1] * h) * MM) for p in r]
        if len(q) > 2:
            sh.draw_polyline(q)
    sh.finish(fill=col, color=None, width=0, even_odd=True)
    sh.commit()


def arrow(x, y0, y1, w, f):
    """from y0 to y1, w mm wide, head at y1"""
    s = 1 if y1 > y0 else -1
    hw, hh = max(w * 0.95, 1.8), max(w * 0.7, 2.6)
    poly([(x - w / 2, y0), (x - w / 2, y1 - s * hh), (x - hw, y1 - s * hh), (x, y1), (x + hw, y1 - s * hh), (x + w / 2, y1 - s * hh), (x + w / 2, y0)], f)


def rings(rs, f):
    sh = pg.new_shape()
    for ring in rs:
        p = [(x * MM, y * MM) for x, y in ring]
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
    sh.draw_polyline([(x * MM, y * MM) for x, y in pts[:-1] + [e]])
    sh.finish(color=f, width=w * MM, closePath=False, lineJoin=0, lineCap=0)
    sh.commit()
    poly([(x1, y1), (e[0] - uy * 3, e[1] + ux * 3), (e[0] + uy * 3, e[1] - ux * 3)], f)


def squares(x, y, s, n, k=1.0, furrow=False):
    """stream and need share one corner: blue = stays in the stream, green = fields served, orange = missing"""
    a, b = side(s) * k, side(n) * k
    if n > s:
        box(x, y - b, x + b, y, MISS)
        box(x, y - a, x + a, y, FIELD)
    else:
        box(x, y - a, x + a, y, WATER)
        if n > 0:
            box(x, y - b, x + b, y, FIELD)
    if furrow:
        g = min(a, b)
        lines([((x + t, y - 0.6), (x + t, y - g + 0.6)) for t in np.arange(2.0, g - 0.8, 2.4)], FLINE, 0.2)
    return a, b


def main():
    os.makedirs(OUT, exist_ok=True)
    hs = [depth(s["q_m3s"]) for s in CUT["seasons"]]
    hf = depth(CUT["flood"]["q_m3s"])
    log("depth m: " + ", ".join("%s %.2f" % (s["key"], h) for s, h in zip(CUT["seasons"], hs)) + ", flood %.2f = level %.2f (lowest terrace row 47.71)" % (hf, BED + hf))
    log("stream Dec-Feb %.0f, fields %.1f, bed July-September %.2f, tanks at most %.2f (%s), rain %.2f thousand m3" % (WINTER, sum(NEED), DRY, sum(HOLD.values()) / 1000, ", ".join("%s %.0f" % v for v in HOLD.items()), sum(RAIN.values()) / 1000))
    assert DRY < sum(HOLD.values()) / 1000
    # sky: winter grey to summer light, in steps
    cs = np.array([fill("sky"), fill("sky", 1), WHITE, fill("sky", 1)])
    t = (np.arange(1602) + 0.5) / 1602 * 4 - 0.5
    row = np.stack([np.interp(t, range(4), cs[:, j]) for j in range(3)], 1)
    b = io.BytesIO()
    Image.fromarray((np.repeat(row[None], 8, 0) * 255).round().astype("uint8")).save(b, "PNG")
    pg.insert_image(fitz.Rect(0, 0, W * MM, 150 * MM), stream=b.getvalue(), keep_proportion=False)
    # hills far behind
    rnd = random.Random(4)
    r1 = [(x, 84 - 26 * math.sin(x / 801 * 9.4 + 0.6) * (1 - x / 1300) + rnd.uniform(-3, 3)) for x in range(0, 802, 16)]
    poly([(0, Y50)] + r1 + [(801, Y50)], fill("hill"), op=0.28)
    box(0, Y50, W, 150, WHITE, op=0.6)
    # rain and sun
    rn = random.Random(1)
    drops = {0: 330, 1: 150, 2: 0, 3: 170}                         # in the order of the season's rain: 285, 149, 29, 157 mm
    for i, c in drops.items():
        q = [(i * PW + rn.uniform(2, PW - 2), rn.uniform(26, 96)) for _ in range(c)]
        lines([((x, y), (x - 1.4, y + 5)) for x, y in q], WLINE, 0.2)
    cx, cy = 2.5 * PW + 22, 40
    dots([(cx, cy)], 11, fill("route"))
    lines([((cx + 14 * math.cos(a), cy + 14 * math.sin(a)), (cx + 19 * math.cos(a), cy + 19 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], MISS, 0.35)
    # ground mass, then the seasons on it
    allg = [p for i in range(4) for p in ground_pts(i)]
    marks = []
    for i, s in enumerate(CUT["seasons"]):
        marks.append(season(i, s, hs[i]))
    poly([(0, H)] + allg + [(W, H)], SOIL)
    poly(allg, None, INK, 0.7, close=False)
    # people: in the bed only when it is dry
    P = 12.0
    for i, d, who, up in ((0, 83, "walk_1", 0), (0, 30.5, "stand_1", 0), (1, 32, "walk_2", 0), (1, 34.8, "sit_step_2", 0), (1, 44, "child_play_1", 0),
                          (2, 34.8, "sit_step_2", 0), (2, 54, "child_play_1", 0), (2, 48, "adult_child_1", 0), (2, 41, "walk_1", 0), (2, 31, "bike_1", 0),
                          (3, 44, "walk_1", 0), (3, 30.5, "stand_3", 0), (3, 83, "bike_1", 0)):
        cutout(who, sx(i, d), gy(i, d), P * (0.8 if who in ("sit_step_1", "sit_step_2", "child_play_1") else 1))
    for i, s in enumerate(CUT["seasons"]):
        x = i * PW + 8
        text(x, 14, s["name"].capitalize(), "heading", 1)
        (xa, xb, yw), fl = marks[i]
        lines([((xa, yw), (xb, yw))], WLINE, 0.35)
        t = {"winter": 80, "spring": 35, "summer": 10, "autumn": 25}[s["key"]]
        assert abs(t - hs[i] * 100) < 2.6
        text(sx(i, 57), yz(BED) + 8.5, "%d cm" % t, "drawing_title", 1, "c")
        if fl:
            lines([((fl[0], fl[2]), (fl[1], fl[2]))], WLINE, 0.35, "[4 3] 0")
            text(sx(i, 39.5), fl[2] - 2.5, "Flood, January 2016", al="r")
    # one square for each month
    text(92, 178, "What the stream brings", "drawing_title", 1)
    text(92, 185, "thousand m³ a month")
    text(8, 178, "Reeds clean", "drawing_title", 1)
    text(8, 185, "the winter water")
    for i, m in enumerate(MONTHS):
        x0, a = i * CW, side(STREAM[i])
        big = i in (7, 8, 9)
        x = x0 + (CW - max(a, side(NEED[i]))) / 2
        squares(x, Y_BASE, STREAM[i], NEED[i])
        if big:
            k, yb = 4.0, Y_BASE - 21
            A, B = side(STREAM[i]) * k, side(NEED[i]) * k
            X = x0 + (CW - max(A, B)) / 2
            lines([((x, Y_BASE - max(a, side(NEED[i]))), (X, yb)), ((x + max(a, side(NEED[i])), Y_BASE - max(a, side(NEED[i]))), (X + max(A, B), yb))], GREY, 0.13)
            squares(X, yb, STREAM[i], NEED[i], k, True)
            miss = NEED[i] - STREAM[i]
            if miss > 0:
                text(x0 + CW / 2, yb - max(A, B) - 3, "%.0f missing" % miss, "drawing_title", 1, "c")
            else:
                text(x0 + CW / 2, yb - max(A, B) - 3, "%.0f" % STREAM[i], "drawing_label", 1, "c")
        else:
            text(x0 + CW / 2, Y_BASE - a - 3, "{:,.0f}".format(STREAM[i]), "drawing_label", 1, "c")
        text(x0 + 6, Y_BASE + 8, m, "drawing_title")
    lines([((0, Y_BASE), (W, Y_BASE))], INK, 0.35)
    # the stores below the buildings: a band of place, not of time
    box(0, Y_BASE + 11, W, YG, WHITE)
    box(0, YG, W, 364, STONE)
    yt, yb = YG + 2.5, YG + 2.5 + DEEP * KT
    xw, xs = 210.0, 452.0                                          # winter water comes down here, summer water goes up here
    pipe([(xw, 271.5), (xw, 349), (187, 349), (187, yb - 1)], WLINE, start=(57, yz(BED) + 3))
    pipe([(xw, 349), (232, 349), (232, yb - 1)], WLINE)
    pipe([(232, 349), (536, 349), (536, yb - 1)], WLINE)
    for k, name, x0, m0, spans, use in PLACE:
        q = lambda ring: [(x0 + (x - m0) * KB, YG - max(z, -0.3) * KB) for x, z in ring]
        for part, f in (("silhouette", SOIL), ("glass", fill("glass")), ("cut", INK)):
            rs = [q(ring) for ring in CUTS[k][part] if max(p[0] for p in ring) > m0]
            if rs:
                rings(rs, f)
        sp = [(x0 + (a - m0) * KB, x0 + (b - m0) * KB) for a, b in spans]
        for (a, b), (c, d) in zip(sp, sp[1:]):                      # the two tanks of one building are one water
            box(b, yb - 5, c, yb - 2.6, WLINE)
        for a, b in sp:
            poly([(a, YG + 0.7), (b, YG + 0.7), (b, yb + 1.2), (a, yb + 1.2)], WHITE, INK, 0.5, dash="[6 3] 0")
            box(a + 1.2, yt, b - 1.2, yb, WATER)
            lines([((a + 1.2, yt), (b - 1.2, yt))], WLINE, 0.35)
        a = max(sp, key=lambda p: p[1] - p[0])[0]
        text(x0, 283.5, name, "body", 1)
        xe = text(a + 6, yt + 10, "%.1f" % (HOLD[k] / 1000), "body", 1)
        text(xe + 3, yt + 10, "at most", "drawing_label")
        text(a + 6, yt + 16.5, use, "drawing_label")
        xr = x0 + RAINX[k] * KB
        arrow(xr, 279, yt + 3, 2.4, WLINE)
        text(xr + 4, 283.5, "%.1f" % (RAIN[k] / 1000), "drawing_title", 1)
        text(xr + 15, 283.5, "rain")
    # the room of the lab, beside its tank
    x0 = PLACE[2][2]
    a, b = x0 + 3 * KB, x0 + 23 * KB
    poly([(a, YG + 0.7), (b, YG + 0.7), (b, yb + 1.2), (a, yb + 1.2)], WHITE, INK, 0.5, dash="[6 3] 0")
    text(a + 3, yt + 4.6, "Enriched water", "drawing_label", 1)
    text(a + 3, yt + 9.6, "for the trial plots")
    for i in range(4):
        box(a + 4 + i * 10, yb - 8, a + 10 + i * 10, yb, WATER if i == 3 else FIELD, GREY, 0.25)
    pipe([(b + 11, yb - 4), (b - 0.5, yb - 4)], WLINE)
    # summer: from all tanks up into the dry bed
    lines([((170, 356.5), (560, 356.5))], WLINE, 3.3)
    for x in (170, 420, 560):
        lines([((x, yb + 1.5), (x, 356.5))], WLINE, 3.3)
    box(xs - 1.65, yz(BED) + 7, xs + 1.65, 356.5, WLINE)
    poly([(xs, yz(BED) + 2.4), (xs - 3.9, yz(BED) + 8.4), (xs + 3.9, yz(BED) + 8.4)], WLINE)
    lines([((170, 356.5), (560, 356.5))], WATER, 2.4)
    for x in (170, 420, 560):
        lines([((x, yb + 1.5), (x, 356.5))], WATER, 2.4)
    box(xs - 1.2, yz(BED) + 7, xs + 1.2, 356.5, WATER)
    poly([(xs, yz(BED) + 3.4), (xs - 3, yz(BED) + 8), (xs + 3, yz(BED) + 8)], WATER)
    lines([((0, YG), (W, YG))], INK, 0.7)
    text(8, 350.5, "Winter fills them", "drawing_title", 1)
    text(8, 358, "Summer empties them", "drawing_title", 1)
    text(580, 358, "Proposed, not yet in the buildings. Tanks and rain in thousand m³.")
    text(xs + 6, 172, "%.0f" % DRY, "drawing_title", 1)
    text(xs + 6, 178, "keeps the bed wet,")
    text(xs + 6, 183, "July to September")
    # what the tanks can not do, at the scale of the enlarged months
    miss = sum(max(n - s, 0) for n, s in zip(NEED, STREAM))
    hold = sum(HOLD.values()) / 1000
    a, b, x = side(miss) * 4, side(hold) * 4, 680
    text(x, 172, "The tanks cannot water the fields", "drawing_title", 1)
    box(x, 206 - a, x + a, 206, MISS)
    box(x + 52, 206 - b, x + 52 + b, 206, WATER)
    text(x + a + 3, 199, "%.0f" % miss, "drawing_title", 1)
    text(x + a + 3, 205, "missing")
    text(x + 55 + b, 199, "%.0f" % hold, "drawing_title", 1)
    text(x + 55 + b, 205, "in all tanks")
    text(x, 214, "Fields take %.0f a year. Source for the rest: open." % sum(NEED))
    for x, h in ((6.12, 15), (7.13, 17), (8.05, 16), (8.93, 14), (9.88, 13)):   # the fields that drink
        cutout("olive_1" if h % 2 else "olive_2", x * CW, Y_BASE, h, fill("tree_summer"))
    text(8, 374, "Full tanks hold enough to keep a 4 m strip of the stream bed wet from July to September. That is about %.1f %% of the winter water." % (100 * hold / WINTER), "drawing_title", 1)
    # key
    x = 8
    for f, w in ((WATER, "stays in the stream"), (FIELD, "goes to the fields"), (MISS, "missing")):
        box(x, 383.4, x + 5, 388.4, f)
        x = text(x + 7, 387.6, w) + 9
    text(W - 8, 387.6, "One area scale for all months, July to September also 4 times enlarged. Stream heights and tank depth 3 times.", al="r")
    text(W - 8, 374, "Water depth: highest day of the season in an average year.", al="r")
    doc.save(os.path.join(OUT, "water_balance.pdf"), garbage=4, deflate=True)
    pg.get_pixmap(dpi=100).save(os.path.join(OUT, "water_balance_preview.png"))
    log("RESULT ok")


main()
