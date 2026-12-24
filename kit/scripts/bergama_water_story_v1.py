# -*- coding: utf-8 -*-
"""bergama_water_story_v1.py (24 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm): the whole water story in one drawing.
Read from top to bottom, December to November:
  four seasons  one real cut through the Selinos, four times (ground = water_story_ground_v1.json, line and flows = four_seasons_v1.json,
                water depth calculated here with Manning; heights 3 x)
  twelve months one square per month, area = thousand m3, one scale: what the stream brings, what the fields take, what is missing
                (water_balance_month_thousand_m3.csv)
  the store     winter water held in the ground, its level through the year, and what goes in and out (water_balance_results_default.json:
                design size, fields, stream bed; filled evenly December to February = design choice). The store is a PROPOSAL.
python bergama_water_story_v1.py --out DIR        writes water_balance.pdf + preview. Works when the log ends with "RESULT ok".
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
BEDW = [J["strip_month_m3"][(i + 11) % 12] / 1000 for i in range(12)]
SIZE = J["design"]["storage_m3"] / 1000
OUTF = [a + b for a, b in zip(NEED, BEDW)]
FILL = [sum(OUTF) / 3 if i < 3 else 0.0 for i in range(12)]
LEVEL = [SIZE - sum(OUTF)]
for a, b in zip(FILL, OUTF):
    LEVEL.append(LEVEL[-1] + a - b)
WINTER = sum(STREAM[:3])                                          # December to February, the winter of the drawing

# ------------------------------------------------------------------ the page
PW = W / 4                                                         # one season
S0, S1 = 95.0, 20.0                                                # the part of the cut that is shown, seen downstream: north bank left
KX = PW / (S0 - S1)
KZ = 3 * KX
Y50 = 108.0                                                        # sheet height of level 50.00
yz = lambda z: Y50 + (50.0 - z) * KZ
CW = W / 12
Y_BASE, Y_FULL, Y_ZERO = 258.0, 302.0, 362.0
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
    log("stream Dec-Feb %.0f, fields %.1f, stream bed %.1f, store %.0f, left %.1f, fill per month %.1f = %.2f %% of Dec-Feb" % (WINTER, sum(NEED), sum(BEDW), SIZE, LEVEL[0], FILL[0], 100 * sum(FILL) / WINTER))
    log("level at month end: " + ", ".join("%s %.0f" % m for m in zip(MONTHS, LEVEL[1:])))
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
    arrow(64, yz(BED) + 14, 198, FILL[0] * 0.1, WLINE)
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
    # the store in the ground
    xs = [i * CW for i in range(13)]
    yl = [Y_ZERO - v / SIZE * (Y_ZERO - Y_FULL) for v in LEVEL]
    box(0, Y_FULL, W, Y_ZERO, STONE)
    poly([(0, Y_ZERO)] + list(zip(xs, yl)) + [(W, Y_ZERO)], WATER)
    rn = random.Random(7)
    q = [(rn.uniform(1, W - 1), rn.uniform(Y_FULL + 1, Y_ZERO - 1)) for _ in range(3000)]
    dots([p for p in q if not (3.45 * CW < p[0] < 5.35 * CW and 318 < p[1] < 341)], 0.45, WHITE)
    
    lines(list(zip(list(zip(xs, yl))[:-1], list(zip(xs, yl))[1:])), WLINE, 0.5)
    lines([((0, Y_ZERO), (W, Y_ZERO)), ((0, Y_FULL), (W, Y_FULL))], INK, 0.35)
    kw = 0.1                                                       # mm for one thousand m3
    for i in range(12):
        xc = (i + 0.5) * CW
        if FILL[i]:
            arrow(xc, Y_BASE + 1, (yl[i] + yl[i + 1]) / 2, FILL[i] * kw, WLINE)
            text(xc + 10, Y_BASE + 20, "%.0f" % FILL[i], "drawing_label", 1)
        if NEED[i] > 1:
            arrow(xc, (yl[i] + yl[i + 1]) / 2, Y_BASE + 1, max(NEED[i] * kw, 0.6), FLINE)
            text(xc + 10, Y_BASE + 20, "%d" % (NEED[i] + 0.5), "drawing_label", 1)
    xb = 7 * CW                                                    # the stream bed first: one arrow for May to October, up into the summer bed
    arrow(xb, yl[7], yz(BED) + 4, sum(BEDW) * kw, WLINE)
    text(xb - 5, 176, "%.0f" % sum(BEDW), "drawing_label", 1, "r")
    text(xb + 5, 176, "keeps the bed wet")
    for x, h in ((6.12, 15), (7.13, 17), (8.05, 16), (8.93, 14), (9.88, 13)):   # the fields that drink
        cutout("olive_1" if h % 2 else "olive_2", x * CW, Y_BASE, h, fill("tree_summer"))
    text(3.5 * CW, 328, "Winter store in the ground", "body", 1)
    text(3.5 * CW, 337, "%.0f thousand m³, proposed" % SIZE, "drawing_title")
    text(8, 374, "%.0f %% of the winter water fills it" % (100 * sum(FILL) / WINTER), "drawing_title", 1)
    text(3.5 * CW, 374, "First the stream bed, %.0f. Then %.0f ha of fields, %.0f." % (sum(BEDW), J["lands"]["cropland_ha"] + J["lands"]["orchard_ha"], sum(NEED)), "drawing_title", 1)
    # key
    x = 8
    for f, w in ((WATER, "stays in the stream"), (FIELD, "goes to the fields"), (MISS, "missing without the store")):
        box(x, 383.4, x + 5, 388.4, f)
        x = text(x + 7, 387.6, w) + 9
    text(W - 8, 387.6, "One area scale for all months, July to September also 4 times enlarged. Heights of the cuts 3 times.", al="r")
    text(W - 8, 374, "Water depth: highest day of the season in an average year.", al="r")
    doc.save(os.path.join(OUT, "water_balance.pdf"), garbage=4, deflate=True)
    pg.get_pixmap(dpi=100).save(os.path.join(OUT, "water_balance_preview.png"))
    log("RESULT ok")


main()
