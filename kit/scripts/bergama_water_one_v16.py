# -*- coding: utf-8 -*-
"""bergama_water_one_v16.py (28 Dec 2026, 97 of 212 ha served, real crop mix, Aras 28 Dec 21:22 UTC: "these numbers are fine"): concept sheet A0-2, box "Water balance" (801 x 393 mm), drawn anew as ONE composition (Aras 25 Dec, 09:19 UTC).
python bergama_water_one_v16.py BLOCK.png SEASONS_DIR OUTDIR      works when it ends with "RESULT ok"
BLOCK.png + .json: bergama_water_longblock_scene_v14.py; SEASONS_DIR: renders of bergama_water_seasonblocks_scene_v8.py (pictures by Octane).
Above: the way of the water. Below: each season with its own tank (whole season, widths = m3), then the year month by month on one store, cubes = one month; every figure has its name (Aras 28 Dec, 10:00 UTC: "add these back again", tank and month strip).
Rules: stream and rain go into the stores, then to the lab, which enriches the water for the croplands; treated town water: all of it enters at the top of the Selinos, runs down once and goes through the stores to the lab (Aras 28 Dec, 20:44 and 23:57 UTC); no pump back up; water back to the stream is only cleaned; no store below the canopies; the roads exist already, so no rain is caught there and no store lies below them; bed counts as watertight (Aras 25 Dec 2026).
v16: no pipe from the canopies to a store, their rain drops through the permeable paving into the store right below it; the paving store is drawn wider and flatter, same m3 (Aras 2 Jan 2027, 12:37 UTC: "No below the pavement we got our storages remember"); all values unchanged ("Dont change the values", 12:36 UTC).
Below the cut line everything is drawn, nothing rendered: flat colours, thin lines, pale walls (Aras 25 Dec, 12:16 UTC: "the below of here looks too much AI still").
One scale each: cubes (volume = m3), wide pipes of the section (width = m3 a year), stores of the section (area = m3 held).
Figures: water_river15_v16_97ha_all_through_river.json (mean of 12 cases, provisional)."""
import io, json, math, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image, ImageChops, ImageDraw
from scipy.interpolate import PchipInterpolator
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
try:
    import bergama_water_underground_v1 as UG
except ImportError:
    import under8 as UG
DATA = next(p for p in (os.path.join(HERE, "..", "Data"), "/home/user/bergamaprojectscripts/kit/Data") if os.path.isdir(p))
PIC, SEAS, OUT = (os.path.abspath(p) for p in sys.argv[1:4])
RIV = json.load(open(os.path.join(DATA, "water_river15_v16_97ha_all_through_river.json"), encoding="utf-8"))
W, H, MM, CAP = 801.0, 393.0, 72 / 25.4, 0.716
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
mixc = lambda a, b, t: tuple(p * (1 - t) + q * t for p, q in zip(a, b))
INK, GREY, STREAM, STORE, ENR, CROP_, WHITE = rgb("171614"), rgb("7B7C79"), rgb("A9C3CF"), rgb("5C7A86"), rgb("89986A"), rgb("A9B884"), (1, 1, 1)
SLINE, LIGHT = STORE, mixc(STORE, WHITE, .3)
WALL_, LINE_C = (0xC9 / 255, 0xC3 / 255, 0xBC / 255), (.5, .5, .5)                # store walls of the node sections
FONT = {b: next(os.path.join(d, n) for n in ns for d in ("/usr/share/fonts/truetype/liberation", r"C:\Windows\Fonts") if os.path.isfile(os.path.join(d, n)))
        for b, ns in ((0, ("LiberationSans-Regular.ttf", "arial.ttf")), (1, ("LiberationSans-Bold.ttf", "arialbd.ttf")))}
FT = {b: fitz.Font(fontfile=p) for b, p in FONT.items()}
doc = fitz.open()
pg = doc.new_page(width=W * MM, height=H * MM)
rnd = random.Random(3)
num = lambda v: "{:,.0f}".format(round(v / 100) * 100)
th = lambda v: num(v) + " m³"
ten = lambda v: "%d" % (round(v / 10) * 10)

# ---------------------------------------------------------------- figures, m3
S_ = lambda *k: sum(sum(RIV[n]) for n in k)
ALL, FIELD = RIV["all_tanks_m3"], S_("f_stream", "f_store", "f_town")
RF = .6196 * .72                                                   # m of rain a year, losses of the Turkish ministry's guide
HARV = {"Pavings and quays": 28000, "Buildings": (1819 + 1605 + 3322) * RF, "Canopies": 4738.5 * RF}      # rain harvested a year
RAIN = sum(HARV.values())
HELD = {"Buildings": 13422, "Pavings": 50400, "Quays": 14500}                                            # what each store holds
assert abs(RAIN - S_("rain")) < 100 and abs(sum(HELD.values()) - ALL) < 1
ETO = [34, 42, 71, 101, 152, 190, 218, 197, 136, 84, 41, 30]       # greenhouses: two of 14 x 17.7 m in masterplan 125 = about 500 m2, 1,000 l per m2 a year (Nederhoff and Stanghellini 2010, p. 56), spread like the reference evaporation of Bergama (TAGEM/DSI 2017)
GHW = [500 * v / sum(ETO) for v in ETO]
RAINF = json.load(open(os.path.join(DATA, "fields_rain_97ha_2026-12-28.json"), encoding="utf-8"))["rain_used"]      # crop water of the 97 ha given by the rain
BACK = [a + b for a, b in zip(RIV["r_store"], RIV["spill"])]          # out of the stores to the Selinos: for its evaporation, and the overflow
KC = 10.2 / max(max(RIV[k]) for k in ("f_stream", "f_store", "f_town", "fill")) ** (1 / 3)      # mm of side for a cube of 1 m3
HA, HA_ALL = RIV["served_ha"], int(RIV["analysed_area_ha"])            # croplands served, all farmland of our analyzed area
KP = 11 / FIELD                                                    # mm of pipe for 1 m3 a year
C3, S3 = math.cos(math.pi / 6), .5
THRU = mixc(STREAM, WHITE, .62)                                    # town water that runs down the stream first
TOPS = {"Pavings and quays": rgb("E3D8C3"), "Buildings": rgb("DDB98F"), "Canopies": WHITE}


def poly(p, f=None, l=None, mm=0.13, close=True, dash=None):
    sh = pg.new_shape()
    sh.draw_polyline([(x * MM, y * MM) for x, y in p])
    sh.finish(fill=f, color=l, width=mm * MM if l else 0, closePath=close, lineJoin=0, lineCap=0, dashes=dash)
    sh.commit()


def text(x, y, s, cap=3.5, bold=0, al="l", col=INK):
    fs = cap / CAP * MM
    w = FT[bold].text_length(s, fs) / MM
    pg.insert_text(((x - {"l": 0, "c": w / 2, "r": w}[al]) * MM, y * MM), s, fontsize=fs, fontname="F%d" % bold, fontfile=FONT[bold], color=col)
    return x + w


def pipe(p, w=2.0, f=STORE, edge=None, head=True, more=()):
    """pipe and arrow head as ONE closed shape; more = further runs that belong to the same fill"""
    G = []
    for p, hd in ((p, head), *more):
        p = [np.array(q, float) for q in p]
        u = (p[-1] - p[-2]) / np.linalg.norm(p[-1] - p[-2])
        v, tip, k = np.array([-u[1], u[0]]), p[-1], min(max(w * 0.95, 2.4), w / 2 + 2.6)
        G.append(LineString(p[:-1] + [tip - u * k * 1.1] if hd else p).buffer(w / 2, cap_style=2, join_style=2))
        if hd:
            G.append(Polygon([tip, tip - u * k * 1.25 + v * k, tip - u * k * 1.25 - v * k]))
    g = unary_union(G)
    for q in getattr(g, "geoms", [g]):
        poly(list(q.exterior.coords)[:-1], f, edge, .35)


def prism(x, y, a, z0, z1, l, r, t, line=None):
    """square prism in isometric view: x, y = its lowest front corner at height 0, a = side, heights in mm"""
    p = lambda u, v, z: (x + (u - v) * C3, y - (u + v) * S3 - z)
    poly([p(0, 0, z0), p(0, a, z0), p(0, a, z1), p(0, 0, z1)], l, line, .2)
    poly([p(0, 0, z0), p(a, 0, z0), p(a, 0, z1), p(0, 0, z1)], r, line, .2)
    poly([p(0, 0, z1), p(a, 0, z1), p(a, a, z1), p(0, a, z1)], t, line, .2)
    return p


def cube(x, y, v, parts=((1, STREAM),), top=None):
    """cube of v m3, cut into layers from the bottom; returns the height of its top"""
    a, z = KC * v ** (1 / 3), 0
    for t, f in parts:
        if t > .004:
            e = GREY if f == WHITE else None
            prism(x, y, a, z, z + a * t, f if f == WHITE else mixc(f, STORE if f in (STREAM, THRU) else INK, .15), rgb("E4E4E0") if f == WHITE else mixc(f, STORE if f in (STREAM, THRU) else INK, .38), top or f, e)
            z += a * t
    return y - 2 * a


def rainset(cx, y, v):
    """rain of one month or season, one cube for each surface; returns the height of the tallest top"""
    w = [2 * C3 * KC * (v * HARV[k] / RAIN) ** (1 / 3) for k in TOPS]
    u = cx - (sum(w) + .9 * 3) / 2
    for k, q in zip(TOPS, w):
        a = q / 2 / C3
        prism(u + q / 2, y, a, 0, a, mixc(TOPS[k], INK, .08), mixc(TOPS[k], INK, .2), TOPS[k], GREY)
        u += q + .9
    return y - w[0] / C3


def crops(cx, y, v, f=STORE):
    """water for the croplands: a cube with crop rows on its top"""
    a = KC * v ** (1 / 3)
    cube(cx, y + 2 * a, v, ((1, f),), LIGHT if f == STORE else None)
    if a > 2.4:
        for t in (.14, .38, .62, .86):
            p = lambda u, w: (cx + (u - w) * a * C3, y + a - (u + w) * a * S3)
            poly([p(t, .08), p(t, .92)], None, CROP_ if f == STORE else mixc(ENR, INK, .35), max(.3, a * .09), False)
    return y + 2 * a


def rainfed(cx, y, v):
    """croplands living on rain alone: green cube, rain over it, no pipe"""
    a = KC * v ** (1 / 3)
    for d in (-3.2, -1.1, 1.1, 3.2):
        poly([(cx + d, y - 5.5 + abs(d) * .4), (cx + d, y - 2.2 + abs(d) * .4)], None, STREAM, .35, False)
    return crops(cx, y, v, ENR)


def glasshouse(cx, y):
    """sign for the greenhouses (not to scale); returns its foot"""
    f, l = mixc(ENR, WHITE, .6), mixc(ENR, INK, .35)
    for i in (0, 1):
        a = cx - 5 + i * 5
        poly([(a, y + 7), (a, y + 2.4), (a + 2.5, y), (a + 5, y + 2.4), (a + 5, y + 7)], f, l, .3)
        poly([(a + 2.5, y), (a + 2.5, y + 7)], None, l, .15, False); poly([(a, y + 2.4), (a + 5, y + 2.4)], None, l, .15, False)
    return y + 7


def solid(cx, y, v, f):
    """one plain cube standing on y; returns the height of its top"""
    a = KC * v ** (1 / 3)
    prism(cx, y, a, 0, a, mixc(f, INK, .08), mixc(f, INK, .2), f, GREY)
    return y - 2 * a


def flow(p, w, c0=STORE, c1=None, r=8, f0=0, f1=0, head=False, marks=0, edge=None, mark=WHITE, w0=None):
    """water in a soft bend: p = corner points, r = radius of the bends, c0 to c1 = colour from start to end, f0 and f1 = flare at the ends, marks = direction signs in the stream"""
    p, C = [np.array(q, float) for q in p], []
    C.append(p[0])
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        k = min(r, np.linalg.norm(a - b) * .5 if a is not p[0] else np.linalg.norm(a - b) * .95, np.linalg.norm(c - b) * .5 if c is not p[-1] else np.linalg.norm(c - b) * .95)
        s, e = b + u * k, b + v * k
        C += [s * (1 - t) ** 3 + 3 * (b + u * k * .45) * t * (1 - t) ** 2 + 3 * (b + v * k * .45) * t * t * (1 - t) + e * t ** 3 for t in np.linspace(0, 1, 24)]
    C.append(p[-1])
    l = LineString(C)
    n = max(24, int(l.length / .5))
    T = np.linspace(0, l.length, n)
    X = np.array([l.interpolate(t).coords[0] for t in T])
    hd = min(w * 1.1, w / 2 + 3.4) if head else 0                  # half width of the head
    stop = l.length - hd * 1.25
    G = np.gradient(X, axis=0)
    G /= np.linalg.norm(G, axis=1)[:, None]
    N = np.c_[-G[:, 1], G[:, 0]]
    B = np.full(n, w / 2) if w0 is None else np.interp(T, [0, l.length], [w0 / 2, w / 2])
    B = B + f0 * np.exp(-T / max(.8, f0 * .9)) + (f1 * np.exp(-(l.length - T) / max(.8, f1 * .9)) if not head else 0)
    k = T <= stop if head else T >= 0
    a, b, t = (X + N * B[:, None])[k], (X - N * B[:, None])[k], T[k] / l.length
    if c1 is None:
        poly(list(a) + list(b[::-1]), c0)
    else:
        for i in range(len(a) - 1):
            j = min(i + 2, len(a) - 1)
            poly([a[i], a[j], b[j], b[i]], mixc(c0, c1, min(1, max(0, (t[i] - .15) / .7))))
    if edge:
        poly(list(a), None, edge, .35, False); poly(list(b), None, edge, .35, False)
    if head:
        q = X[k][-1]; g = G[-1]; m = np.array([-g[1], g[0]])
        h = Polygon([X[-1], q + m * hd - g * .1, q + g * hd * .22, q - m * hd - g * .1]).buffer(-.25).buffer(.25)
        poly(list(h.union(Polygon([q + m * w / 2 - g * .4, q + m * w / 2 + g * hd * .5, q - m * w / 2 + g * hd * .5, q - m * w / 2 - g * .4])).exterior.coords)[:-1], c1 or c0)
    for i in range(marks):                                         # direction signs
        t = l.length * (i + 1) / (marks + 1)
        q, g = np.array(l.interpolate(t).coords[0]), np.array(l.interpolate(t + .3).coords[0]) - np.array(l.interpolate(t - .3).coords[0])
        g /= np.linalg.norm(g); m = np.array([-g[1], g[0]]); z = w * .26
        poly([q + m * z - g * z * .7, q + g * z * .7, q - m * z - g * z * .7], None, mark, .55, False)


def ribbon(a, b, y0, y1, w, c0, c1=None, f0=0, f1=0, edge=None):
    """water falling in a soft S from (a, y0) to (b, y1): w = width in mm = amount, f0 and f1 = flare at the ends"""
    t = np.linspace(0, 1, 60); y = y0 + (y1 - y0) * t; k = t * t * (3 - 2 * t)
    x = a + (b - a) * k
    h = w / 2 + f0 * np.exp(-(y - y0) / max(.6, f0 * .8)) + f1 * np.exp(-(y1 - y) / max(.6, f1 * .8))
    l, r = list(zip(x - h, y)), list(zip(x + h, y))
    if c1 is None:
        poly(l + r[::-1], c0)
    else:
        for i in range(59):
            j = min(i + 2, 59)
            poly([l[i], l[j], r[j], r[i]], mixc(c0, c1, min(1, max(0, (t[i] - .1) / .7))))
    if edge:
        poly(l, None, edge, .3, False); poly(r, None, edge, .3, False)


def slab(x, y, w, parts, rows=False):
    """flat piece of ground or water seen from above: parts = (share, colour)"""
    d, k, h = 5.5, 4.5, 1.5
    for t, f in parts:
        u = w * t
        l = GREY if f == WHITE else None
        poly([(x, y + d), (x + u, y + d), (x + u, y + d + h), (x, y + d + h)], mixc(f, INK, .28 if f != WHITE else .1), l, .2)
        poly([(x + k, y), (x + k + u, y), (x + u, y + d), (x, y + d)], f, l, .2)
        n = int(u / 2.4)
        for i in range(n if rows else 0):
            c = x + u * (i + .5) / n
            poly([(c + k * .86, y + d * .14), (c + k * .14, y + d * .86)], None, CROP_ if f == STORE else mixc(ENR, INK, .3) if f == ENR else mixc(ENR, WHITE, .3), .7, False)
        x += u
    poly([(x, y + d), (x + k, y), (x + k, y + h), (x, y + d + h)], mixc(f, INK, .4 if f != WHITE else .2), GREY if f == WHITE else None, .2)


def season(x0, mo, lev):
    """one season through the stores: every stream is as wide as its water"""
    KW, C, D, WD = .087 / 1000, 237.0, 249.5, 82.0                 # mm of width for 1 m3; roof, floor and length of the chamber
    su = lambda k: sum(RIV[k][i] for i in mo)
    wd = lambda v: max(.5, v * KW)
    soft = PchipInterpolator([x0 + WD * n / 3 for n in range(4)], lev)     # level at the end of each month
    lv = lambda x: D - .9 - (D - C - 1.8) * float(soft(x))
    poly([(x0, C), (x0 + WD, C), (x0 + WD, D), (x0, D)], rgb("F6F3EC"))
    X = np.linspace(x0 + .5, x0 + WD - .5, 80)
    poly([(x, lv(x)) for x in X] + [(X[-1], D - .5), (X[0], D - .5)], STORE)
    for i in range(1, 6):
        x = x0 + WD * i / 6
        poly([(x, C + .5), (x, D - .5)], None, mixc(STORE, WHITE, .45), .45, False)
    poly([(x0 + .5, C + .5), (x0 + WD - .5, C + .5), (x0 + WD - .5, D - .5), (x0 + .5, D - .5)], None, INK, 1.0)
    text(x0 + WD, C - 2, "%.0f %% full" % (100 * lev[-1]), 3.5, 1, "r")
    # in: Selinos, and rain in one strand for each surface
    v = su("fill") + su("f_stream"); w = wd(v); c = x0 + max(13, w / 2 + 6)
    ribbon(c - 3, c, 226.5, lv(c) + .3, w, STREAM, STORE, f0=1.2 + w * .06, f1=.8)
    text(c - 3, 219, num(v), 3.5, 1, "c"); text(c - 3, 224.3, "Selinos", 3.5, 0, "c")
    v = su("rain"); c = x0 + 47; ws = [max(.3, wd(v) * HARV[k] / RAIN) for k in TOPS]; e = c - sum(ws) / 2; g = 2.6
    u = c - (sum(ws) + g * (len(ws) - 1)) / 2
    for k, q in zip(TOPS, ws):
        ribbon(u + q / 2, e + q / 2, 226.5, C + 1, q, mixc(TOPS[k], INK, .12) if TOPS[k] != WHITE else rgb("CFCFCB"), STORE, f0=.7)
        u += q + g; e += q
    ribbon(c, c, C - .4, lv(c) + .3, sum(ws), STORE, f1=.6)
    text(c, 219, num(v), 3.5, 1, "c"); text(c, 224.3, "rain", 3.5, 0, "c")
    # out: Selinos or the greenhouses, then the croplands; town water and rain alone do not pass the stores
    T_, own_, oth = 263.5, su("f_stream") + su("f_store"), su("f_town")
    v = sum(BACK[i] for i in mo)
    if v >= 50:
        ribbon(x0 + 16, x0 + 14, D - 1, T_ + 2.5, wd(v), STORE, STREAM, f0=1.2)
        slab(x0 + 5, T_, 13, ((1, STREAM),))
        text(x0 + 13, T_ + 12.2, num(v), 3.5, 1, "c"); text(x0 + 13, T_ + 17.5, "to Selinos" if own_ >= 50 else "Selinos", 3.5, 0, "c")
    f, b = THRU if su("through") > oth / 2 else WHITE, wd(oth)      # in the colour of the larger part
    if oth < 50:
        f, oth = ENR, sum(RAINF[i] for i in mo if RIV["f_stream"][i] + RIV["f_store"][i] < 50); b = wd(oth)
    a = wd(own_) if own_ >= 50 else 0
    n = max(48, a + b + 8); x = x0 + 31
    if not a:                                                      # winter: only the greenhouses drink from the stores
        ribbon(x0 + 37, x0 + 37, D - 1, T_ + .3, .5, STORE, f0=1.2)
        text(x0 + 37, glasshouse(x0 + 37, T_) + 5.2, ten(sum(GHW[i] for i in mo)), 3.5, 1, "c"); text(x0 + 37, T_ + 17.5, "greenhouses", 3.5, 0, "c")
        n = 28; x = x0 + 52
    if a:
        p = min(.8, max(.32, (a + 4) / (a + b + 8)))
        slab(x, T_, n, ((p, STORE), (1 - p, f)), True)
        c = x + n * p / 2 + 2.2
        ribbon(c - 1 if a > 10 else c + 3, c, D - 1, T_ + 2.6, a, STORE, f0=1 + a * .06, f1=.6)
        text(c - 2, T_ + 12.2, num(own_), 3.5, 1, "c"); text(c - 2, T_ + 17.5, "croplands", 3.5, 0, "c")
    else:
        p = 0
        slab(x, T_, n, ((1, f),), True)
    c = x + n * (1 + p) / 2 + 2.2
    if f in (WHITE, THRU):                                         # from the town: starts beside the stores, not in them
        ribbon(c - 2, c, D + 3.5, T_ + 2.6, b, f, f1=.6, edge=GREY)
        poly([(c - 2 - b / 2, D + 3.5), (c - 2 + b / 2, D + 3.5)], None, GREY, .3, False)
    else:
        for i in range(-3, 4):
            poly([(c + i * 2.6, D + 5 + abs(i) * .8), (c + i * 2.6, D + 9 + abs(i) * .8)], None, STREAM, .35, False)
        ribbon(c, c, D + 5, T_ + 2.6, b, ENR, f1=.6)
    text(c - 2, T_ + 12.2, num(oth), 3.5, 1, "c"); text(c - 2, T_ + 17.5, "town water" if f in (WHITE, THRU) else "rain alone", 3.5, 0, "c")


# ================================================================ above: the way of the water
J = json.load(open(PIC[:-4] + ".json"))
az, el, S = math.radians(J["az"]), math.radians(J["el"]), 4.85
CX, CY = 401.0, 91.5
R_, U_ = np.array([math.cos(az), math.sin(az), 0]), np.array([-math.sin(az) * math.sin(el), math.cos(az) * math.sin(el), math.cos(el)])
P = lambda x, y, z: (CX + (np.array([x, y, z]) - J["mid"]) @ R_ * S, CY - (np.array([x, y, z]) - J["mid"]) @ U_ * S)
F = lambda x, z: P(x, 0, z)
ZM = 1 / (math.cos(el) * S)                                        # m of depth for 1 mm on the sheet
w_, h_ = J["ortho"] * S, J["ortho"] * S * J["px"][1] / J["px"][0]
LINE_ = [q for q in J["line"]]
plate = lambda g, at, to: (lambda i, b: (lambda f: (i.save(f, "PNG"), pg.insert_image(fitz.Rect(*[v * MM for v in b]), stream=f.getvalue())))(io.BytesIO()))(*UG.put(g, at, to))
AC = "acer1_0_green.png"
plate(*UG.layer(LINE_, -9.5, 4.6, [(2.8, 7.5, AC), (8.0, 7.5, AC), (40.2, 7.8, AC), (147.6, 9.5, AC)], [(0, 27.85), (27.85, 42.9), (42.9, LINE_[-1][0])],
      [(28.4, 34.8, "asphalt"), (35.05, 37.4, "cycle"), (67.4, 71.2, "quay"), (84.3, 105.5, "quay"), (105.5, 140.6, "riverbed")], [(18.4, 21.6), (43.2, 67.3), (71.2, 84.3), (94.9, 101.5)]), F)
XE_, YE_ = LINE_[-1][0], 28.0
e_ = UG.layer([[0, LINE_[-1][1]], [YE_, LINE_[-1][1]]], -6, 4.6, planted=[(0, YE_)])
plate(*e_, lambda y, z: P(XE_, y, z))


def rings(g, f, l, m):
    """flat pieces of the cut with their openings"""
    for piece in g:
        sh = pg.new_shape()
        for q in piece:
            sh.draw_polyline([fitz.Point(*(v * MM for v in F(*p))) for p in q])
        sh.finish(fill=mixc(f, f, 0) if f else None, color=mixc(l, l, 0), width=m * MM, even_odd=True, closePath=True); sh.commit()


G_ = .3                                                            # black cut line below everything that lies on the ground
g_ = [tuple(q) for q in LINE_]
sh = pg.new_shape()
sh.draw_polyline([fitz.Point(*(v * MM for v in F(x, z - G_ / 2))) for x, z in g_]); sh.finish(color=(0, 0, 0), width=G_ * S * MM, closePath=False, lineCap=0, lineJoin=0); sh.commit()
a, b = P(XE_, 0, LINE_[-1][1] - G_ / 2), P(XE_, YE_, LINE_[-1][1] - G_ / 2); poly([a, b], None, (0, 0, 0), G_ * S, False)
pic = Image.open(PIC).convert("RGBA")
px_ = pic.width / (J["ortho"] * S)                                 # points of the render for 1 mm
at_ = lambda q: ((q[0] - CX + J["ortho"] * S / 2) * px_, (q[1] - CY + J["ortho"] * S * J["px"][1] / J["px"][0] / 2) * px_)
mask = Image.new("L", (pic.width, pic.height), 255)                # below the cut line everything is drawn, nothing rendered
ImageDraw.Draw(mask).polygon([at_(F(x, z - .02)) for x, z in LINE_] + [at_(P(XE_, YE_, LINE_[-1][1] - .02)), (pic.width + 9, pic.height * 2), (-9, pic.height * 2)], fill=0)
pic.putalpha(ImageChops.multiply(pic.getchannel("A"), mask))
im = np.asarray(pic).copy()
j = np.where(im[..., 3].max(1) > 0)[0]
buf = io.BytesIO()
Image.fromarray(im[j[0]:j[-1] + 1]).save(buf, "PNG")
mm = h_ / im.shape[0]
pg.insert_image(fitz.Rect((CX - w_ / 2) * MM, (CY - h_ / 2 + j[0] * mm) * MM, (CX + w_ / 2) * MM, (CY - h_ / 2 + (j[-1] + 1) * mm) * MM), stream=buf.getvalue())
BED, KA, ZP = -3.38, 1.5 / 1000, -9.6                              # KA: m2 on the cut face for 1 m3 held; ZP: level of the pipe
ST = (("Buildings", 43.5, 67), ("Pavings", 71.5, 91.0), ("Quays", 95.2, 101.2))
top = lambda n: -2.05 if n == "Quays" else -.75
dep = {n: HELD[n] * KA / (b - a) / .9 for n, a, b in ST}           # at most 90 % full
quad = lambda a, b, z0, z1, f, l=None, m=.2: poly([F(a, z0), F(b, z0), F(b, z1), F(a, z1)], f, l, m)


def chev(a, b, w, c=WHITE):
    """direction sign in a wide stream"""
    a, b = np.array(a), np.array(b); g = (b - a) / np.linalg.norm(b - a); m, z = np.array([-g[1], g[0]]), max(w * .24, .75)
    poly([a + m * z - g * z * .6, a + g * z * .6, a - m * z - g * z * .6], None, c, .6, False)


own, back, take, town, thru = S_("f_stream", "f_store"), sum(BACK), S_("fill", "f_stream"), S_("f_town"), S_("through")
assert town == thru, "all town water runs down the Selinos first (Aras 28 Dec, 23:57 UTC)"
q = own * KP


def way(p, r):
    """middle line of a pipe with round bends"""
    p, C = [np.array(v, float) for v in p], []
    C.append(p[0])
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)      # right angles only
        m = b + u * r + v * r
        C += [m - v * r * math.cos(t) - u * r * math.sin(t) for t in np.linspace(0, math.pi / 2, 24)]
    return LineString(C + [p[-1]])


g_at = lambda x: float(np.interp(x, [a for a, _ in LINE_], [b for _, b in LINE_])) - G_
LB = (43.5, 59.5, -3.0, -6.8)
FL = {n: top_ - dep[n] for n, top_ in (("Buildings", -1.15), ("Pavings", -1.85), ("Quays", -2.05))}      # floors of the stores
TP = {"Buildings": -1.15, "Pavings": -1.85, "Quays": -2.05}
wd = lambda v: max(v * KP / S, .34)                                # pipe as wide as its water, m
o_, i_, b_, h_t = wd(own + thru), wd(take + thru), wd(back), wd(thru)
PIPES = [(STREAM, way([(113, g_at(113) + G_), (113, -5.2), (101.2, -5.2)], 1.5), i_),
         (STORE, way([(97.2, FL["Quays"]), (97.2, ZP), (56.9, ZP), (56.9, LB[3])], 1.7), o_), (STORE, LineString([(63, FL["Buildings"]), (63, ZP)]), .7), (STORE, LineString([(77.8, FL["Pavings"]), (77.8, ZP)]), .9),
         (STORE, way([(100.2, FL["Quays"]), (100.2, ZP + .3), (131, ZP + .3), (131, g_at(131) + G_)], 1.2), b_),
         (ENR, way([(LB[0], -4.9), (20, -4.9), (20, g_at(20) + G_)], 2.2), wd(FIELD))]
W_ = [(c, l.buffer(w / 2, cap_style="flat")) for c, l, w in PIPES]
side_ = lambda l, w, k: l.offset_curve(k * (w - h_t) / 2).buffer(h_t / 2, cap_style="flat")
TINT = [side_(PIPES[0][1], i_, 1), side_(PIPES[1][1], o_, 1)]      # town water that ran down the stream, beside the stream water in the same pipes
FILT = [(107.4, -5.2, i_), (65.6, ZP, o_), (131, -6.2, b_)]
bx = lambda a, b, z0, z1: Polygon([(a, z0), (b, z0), (b, z1), (a, z1)])
ROOM = [bx(a, b, FL[n], TP[n]) for n, a, b in ST] + [bx(LB[0], LB[1], LB[3], LB[2])]
CH = [bx(x - .75, x + .75, z - w / 2 - .35, z + w / 2 + .35) for x, z, w in FILT]
wet = unary_union([g for _, g in W_] + ROOM + CH)
wall = unary_union([unary_union([g for _, g in W_] + CH).buffer(.16, join_style="mitre"), unary_union(ROOM).buffer(.28, join_style="mitre")]).difference(wet)
wall = wall.intersection(Polygon([(-.0, -20)] + [(x, z - G_ / 2) for x, z in LINE_] + [(XE_, -20)]))


def flat(g, f, l=None, m=.18):
    """a flat piece of the cut with its openings"""
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon":
            continue
        sh = pg.new_shape()
        for k in [p.exterior] + list(p.interiors):
            sh.draw_polyline([fitz.Point(*(v * MM for v in F(*c))) for c in k.coords])
        sh.finish(fill=f, color=l, width=m * MM if l else 0, even_odd=True, closePath=True); sh.commit()


line = lambda p, c=LINE_C, m=.18: poly([F(*v) for v in p], None, c, m, False)
WL = mixc(STORE, INK, .35)
under_ = Polygon([(0, -20)] + [(x, z - G_) for x, z in LINE_] + [(XE_, -20)])
for c in (STREAM, WHITE, ENR, STORE):                              # water, one flat colour for each kind
    flat(unary_union([g for k, g in W_ if k == c]).difference(unary_union(ROOM)).intersection(unary_union([under_, bx(112, 114, -4, BED), bx(130, 132, -4, BED), bx(18, 22, -4, 0)])), c)
for g in TINT:
    flat(g.difference(unary_union(ROOM)).intersection(unary_union([under_, bx(110, 116, -4, BED)])), THRU, WALL_, .12)
for g, (x, z, w) in zip(CH, FILT):                                 # filters: chamber with three screens
    flat(g, STORE)
    for d in (-.38, 0, .38):
        up_ = z == -6.2
        line([(x - .75, z + d), (x + .75, z + d)] if up_ else [(x + d, z - w / 2 - .35), (x + d, z + w / 2 + .35)], WHITE, .35)
for (n, a, b), g in zip(ST, ROOM):                                 # stores: air, water to 90 %, water line
    flat(g, WHITE)
    z = TP[n] - .1 * dep[n]
    flat(bx(a, b, FL[n], z), STORE); line([(a, z), (b, z)], WL, .35)
a, b, zt, zb = LB                                                  # the lab: seven basins, from store water to enriched water
flat(ROOM[-1], WHITE)
for i in range(7):
    u, v = a + (b - a) * i / 7, a + (b - a) * (i + 1) / 7
    flat(bx(u, b, zb, zt - .5), mixc(ENR, STORE, i / 6))
line([(a, zt - .5), (b, zt - .5)], WL, .35)
for i in range(1, 7):
    x = a + (b - a) * i / 7
    flat(bx(x - .11, x + .11, *((zb + .9, zt) if i % 2 else (zb, zt - 1.3))), WALL_, LINE_C, .18)
flat(wall, WALL_, LINE_C, .18)
for i, x in enumerate(np.arange(72.1, 90.7, .5)):                   # rain drops through the permeable paving into the store right below it
    a, b = g_at(x) - .1, TP["Pavings"] - .1 * dep["Pavings"]
    for u, v in ((.0, .3), (.42, .66), (.8, 1)) if i % 2 else ((.16, .46), (.6, .86)):
        line([(x, a + (b - a) * u), (x, a + (b - a) * v)], STORE, .55)
CH_ = h_t / 2                                                      # signs in the middle of the store water
for x in (92, 88.5, 73, 70):
    a, b = F(x, ZP + CH_), F(x - .5, ZP + CH_)
    chev(a, b, q)
a, b = F(104.6, -5.2 + CH_), F(104.1, -5.2 + CH_); chev(a, b, take * KP)
q = F(115.5, -5.7); text(q[0], q[1] + 1, th(take), 5.0, 1, "l", mixc(STORE, INK, .35)); text(q[0], q[1] + 7, "stream to stores", 3.5, 0, "l", INK)
q = F(132.6, -5.4); text(q[0], q[1] + 1, th(back), 5.0, 1, "l", mixc(STORE, INK, .35)); text(q[0], q[1] + 7, "back to the stream", 3.5, 0, "l", INK)
# the lab: stores and town water in, enriched water out, pipes as wide as their water
for x in (36, 32):
    chev(F(x, -4.9), F(x - .5, -4.9), FIELD * KP)
q = F(17.6, -.4); text(q[0], q[1] + 11, th(FIELD), 5.0, 1, "r", mixc(ENR, INK, .5)); text(q[0], q[1] + 16.8, "enriched water", 3.5, 0, "r", INK)
q = F(45.5, ZP); y = q[1] + 13.5; text(text(q[0], y, th(own), 5.0, 1, "l", STORE) + 2.5, y, "from our stores", 3.5, 0, "l", INK)
y += 7; text(text(q[0], y, th(thru), 5.0, 1, "l", INK) + 2.5, y, "town water, out of the Selinos", 3.5, 0, "l", INK)
for x in (92, 88.5, 73, 70):
    chev(F(x, ZP - o_ / 2 + h_t / 2), F(x - .5, ZP - o_ / 2 + h_t / 2), thru * KP * .7, STORE)

# names, and the rain as cubes over the surface that catches it
text(text(8, 16, "Croplands", 8.1, 1) + 3, 16, "%d ha" % HA, 5.0)
q = P(43.5, 28, 9.5); text(q[0] - 3, q[1] - 1, "Lab", 8.1, 1, "r")
q = P(107.5, 28, BED); text(q[0] + 121, q[1] + 3, "Selinos", 8.1, 1)      # right of the town water
# all treated town water: enters at the top of the stream and runs down it to the intake
a, hw = 113.6, thru * KP / S / 2
hw = max(hw, .3)
top_quad = lambda x0, x1, y0, y1, z=BED + .2: [P(x0, y0, z), P(x1, y0, z), P(x1, y1, z), P(x0, y1, z)]
poly(top_quad(a - hw - .16, a + hw + .16, 28, 39), WALL_, LINE_C, .18)
poly(top_quad(a - hw, a + hw, 4.5, 39), THRU, None)
c_ = [P(a - hw * 2.4, 4.5, BED + .2), P(a + hw * 2.4, 4.5, BED + .2), P(a, 0.4, BED + .2)]
poly(c_, THRU, None)
q = P(a + 1.5, 36, BED); text(q[0], q[1], th(thru), 5.0, 1, "l", INK); text(q[0], q[1] + 5.8, "town water, down the stream first", 3.5, 0, "l", INK)
# how much of the irrigation our stores cover: 36 ha = 36 squares
e, g = 2.85, 3.35
p = lambda a, b, z: (598 + (a - b) * C3, 64 - (a + b) * S3 - z)
SQ = sorted(((a, b) for a in range(15) for b in range(15)), key=lambda q: (max(q), q[0] - q[1]))[:HA_ALL]      # served fields first, all others around them
OWN = round(HA * own / FIELD)
for (a, b), n in sorted(zip(SQ, range(HA_ALL)), key=lambda q: -q[0][0] - q[0][1]):
    u, v = a * g, b * g
    if n >= HA:
        poly([p(u, v, 0), p(u + e, v, 0), p(u + e, v + e, 0), p(u, v + e, 0)], None, GREY, .15)
        continue
    f = STORE if n < OWN else THRU
    poly([p(u, v, 0), p(u + e, v, 0), p(u + e, v, 1), p(u, v, 1)], mixc(f, INK, .25), GREY, .1)
    poly([p(u, v, 0), p(u, v + e, 0), p(u, v + e, 1), p(u, v, 1)], mixc(f, INK, .12), GREY, .1)
    poly([p(u, v, 1), p(u + e, v, 1), p(u + e, v + e, 1), p(u, v + e, 1)], f, GREY, .1)
    poly([p(u + e / 2, v + .4, 1), p(u + e / 2, v + e - .4, 1)], None, CROP_ if f == STORE else ENR, .4, False)
text(652, 17, "Croplands served", 3.5, 1)
text(text(652, 29, "%d ha" % HA, 8.1, 1) + 2.5, 29, "of %d ha in our analyzed area" % HA_ALL)
for y, v, n, f in ((41, own, "stream and our stores", STORE), (53, town, "treated town water", INK)):
    text(text(652, y, "%.0f %%" % (100 * v / FIELD), 8.1, 1, "l", f) + 2.5, y, n)
for q, c, ls in ((F(63.9, -2.6), INK, ("Buildings", th(HELD["Buildings"]), "%.0f %% of the rain" % (100 * HARV["Buildings"] / RAIN))),
                 (F(72.6, -2.75), WHITE, ("Pavings " + th(HELD["Pavings"]), "%.0f %% of the rain," % (100 * HARV["Pavings and quays"] / RAIN), "with the quays")),
                 (F(95.6, -3.15), WHITE, ("Quays", th(HELD["Quays"]))),
                 (F(83.8, -2.75), WHITE, ("Canopies", "%.0f %% of the rain" % (100 * HARV["Canopies"] / RAIN)))):
    for i, t in enumerate(ls):
        text(q[0], q[1] + 4 + 5.2 * i, t, 3.5, i == 0, "l", c)
q = F(71.5, ZP); text(text(q[0], q[1] + 14.5, th(RAIN), 5.0, 1, "l", STORE) + 2, q[1] + 14.5, "rain harvested in a year", 3.5, 0, "l", INK)

# ================================================================ below: the year, seasons over their months over one store
SEA = {"winter": (11, 0, 1), "spring": (2, 3, 4), "summer": (5, 6, 7), "autumn": (8, 9, 10)}
WORD = {"winter": "walk above, 40 cm", "spring": "sit by the water, 15 cm", "summer": "play in the bed, 15 cm", "autumn": "under the canopies, 15 cm"}
X0, DX = 8.0, (W - 16) / 12
A, SC, YB, HB = 296.0, 101 / 1464, 331.0, 13.0                     # foot of the season pictures, their scale, top and height of the store
YI, YO = YB - 2, YB + HB + 6.5
for s, (k, n) in enumerate(zip(SEA, (90, 45, 0, 45))):
    x0 = X0 + 3 * DX * s
    x = x0 + 137
    for _ in range(n):
        dx = rnd.uniform(-48, 48)
        y = A - 92 + rnd.uniform(0, 12 + abs(dx) * .577)
        poly([(x + dx, y), (x + dx, y + rnd.uniform(3, 6))], None, STREAM, 0.3, False)
    c_ = json.load(open(os.path.join(SEAS, k + "_cut.json")))
    m_, H_, z_ = 101 / 1464 * 1920 / 44.6258, c_["H"], c_["floor"] - .8     # mm for 1 m; half width; foot of the block
    I_ = lambda X, Y, Z: (x + (X + Y) / 2 ** .5 * m_, A - ((Y - X + 2 * (Z - z_)) / 6 ** .5 + 2 * H_ / 6 ** .5) * m_)
    lines = []
    for face, to in ((c_["side"], lambda u, z: I_(H_, u, z)), (c_["front"], lambda u, z: I_(u, -H_, z))):
        face = [[-H_, face[0][1]]] + face[1:-1:6] + [[H_, face[-1][1]]]
        plate(*UG.layer(face, z_ - 1.5, 15.5, planted=[(-H_, H_)]), to)
        a, b = c_["room"]; a, b = (a, H_) if to(0, 0)[0] < x else (-H_, b)
        f_, t_ = c_["floor"], c_["floor"] + c_["high"]
        poly([to(a - .3 * (a > -H_), f_ - .3), to(b + .3 * (b < H_), f_ - .3), to(b + .3 * (b < H_), t_ + .3), to(a - .3 * (a > -H_), t_ + .3)], WALL_, LINE_C, .15)
        poly([to(a, f_), to(b, f_), to(b, t_), to(a, t_)], WHITE, LINE_C, .15)
        lines.append([to(u, z - .15) for u, z in face])
    q = Image.open(os.path.join(SEAS, k + ".png")).convert("RGBA")
    buf = io.BytesIO(); q.save(buf, "PNG")
    w_, h_, y_ = 1560 * 101 / 1464, 1920 * 101 / 1464, I_(0, 0, 45.6)[1]
    pg.insert_image(fitz.Rect((x - w_ / 2) * MM, (y_ - h_ / 2) * MM, (x + w_ / 2) * MM, (y_ + h_ / 2) * MM), stream=buf.getvalue())
    for p in lines:                                                # cut line over the picture, whose ground edge would hide it
        poly(p, None, (0, 0, 0), .3 * m_, False)
    a, c = A - 38.2, A - 23.8
    if RIV["level_end_of_month"][SEA[k][2]] < RIV["level_end_of_month"][(SEA[k][0] - 1) % 12] - 1500:
        pipe([(x + 25.2, c + 3), (x + 25.2, a)], 1.5, STORE, WHITE)                                   # one direction in each season (Aras 25 Dec, 10:26 UTC)
    else:
        pipe([(x + 25.2, a - 3), (x + 25.2, c)], 1.5, STREAM, SLINE)
    text(x0, 199, k.capitalize(), 8.1, 1); text(x0, 206.5, WORD[k])
    e = RIV["level_end_of_month"]
    season(x0, SEA[k], [e[i] / ALL for i in ((SEA[k][0] - 1) % 12, *SEA[k])])
    if s:
        poly([(x0 - 3, 192), (x0 - 3, YB - 1)], None, GREY, .2, False); poly([(x0 - 3, YB + HB + 1), (x0 - 3, 384)], None, GREY, .2, False)
# one store for the whole year, with its level from month to month
ORD = (11, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
LV = [RIV["level_end_of_month"][i] / ALL for i in (10,) + ORD]
lx = [X0 + n * DX for n in range(13)]
SL = [(LV[1] - LV[0])] + [0 if (b - a) * (c - b) <= 0 else 2 * (b - a) * (c - b) / (c - a) for a, b, c in zip(LV, LV[1:], LV[2:])] + [LV[-1] - LV[-2]]


def yl(x):
    """level of the store: a soft line through the values at the end of each month"""
    n = min(11, max(0, int((x - X0) / DX))); t = (x - lx[n]) / DX
    v = (2 * t ** 3 - 3 * t * t + 1) * LV[n] + (t ** 3 - 2 * t * t + t) * SL[n] + (3 * t * t - 2 * t ** 3) * LV[n + 1] + (t ** 3 - t * t) * SL[n + 1]
    return YB + HB * (1 - v)



poly([(X0, YB), (W - 8, YB), (W - 8, YB + HB), (X0, YB + HB)], WHITE, None)
poly([(x, yl(x)) for x in np.linspace(X0, W - 8, 400)] + [(W - 8, YB + HB), (X0, YB + HB)], STORE)
for n in range(1, 12):
    poly([(lx[n], YB), (lx[n], YB + HB)], None, GREY, .5 if n % 3 == 0 else .15, False)
poly([(X0, YB), (W - 8, YB), (W - 8, YB + HB), (X0, YB + HB)], None, INK, .6)
for n, (m, i) in enumerate(zip(("Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"), ORD)):
    x = lx[n]
    # into the store: Selinos, and rain by surface
    v = RIV["fill"][i] + RIV["f_stream"][i]
    if v >= 50:
        y = cube(x + 16, YI, v) - 2; text(x + 16, y - 5.2, num(v), 3.5, 1, "c"); text(x + 16, y, "Selinos", 3.5, 0, "c")
    v = RIV["rain"][i]
    y = rainset(x + 45, YI, v) - 2; text(x + 45, y - 5.2, num(v), 3.5, 1, "c"); text(x + 45, y, "rain", 3.5, 0, "c")
    text(x + (0 if n == 0 else 1.2), YB + HB + 6, m, 3.5, 1)
    # out of the store by a pipe; town water and rain alone stand apart, without a pipe
    own_ = RIV["f_stream"][i] + RIV["f_store"][i]
    for cx, v, f, name in ((x + (14 if own_ >= 50 else 15), BACK[i], STREAM, "Selinos"), (x + 33, own_, STORE, "croplands"), (x + 53.4, RIV["f_town"][i], WHITE, "town")):
        t_h = RIV["through"][i] / v if f == WHITE and v >= 50 else 0
        if v >= 50:
            a = KC * v ** (1 / 3)
            crops(cx, YO, v) if f == STORE else cube(cx, YO + 2 * a, v, ((1 - t_h, f), (t_h, THRU)) if t_h > .01 else ((1, f),))
            if f != WHITE:
                flow([(cx, YB + HB - .2), (cx, YO + a * .5)], 2, STORE, f0=1.5, head=True)
            text(cx, YO + 2 * a + 5, num(v), 3.5, 1, "c"); text(cx, YO + 2 * a + 10.2, name, 3.5, 0, "c")
    if own_ < 50:                                                  # November to February: only the greenhouses drink from the stores
        y = glasshouse(x + 35.5, YO) + 5; text(x + 35.5, y, ten(GHW[i]), 3.5, 1, "c")      # the winter tank above gives the name
        flow([(x + 35.5, YB + HB - .2), (x + 35.5, YO + .4)], 2, STORE, f0=1.5, head=True)
    if own_ < 50:
        y = rainfed(x + 54.5, YO + 1, RAINF[i]) + 5; text(x + 54.5, y, num(RAINF[i]), 3.5, 1, "c"); text(x + 54.5, y + 5.2, "rain", 3.5, 0, "c")

text(lx[1] + 24, YB + 9.6, "Our stores " + th(ALL), 3.5, 1, "l", WHITE)
# how full: start, highest, lowest and end of the year (Aras 28 Dec, 10:01 UTC)
hi, lo = max(range(13), key=lambda n: (round(LV[n], 3), n)), min(range(13), key=lambda n: LV[n])
print("highest", hi, round(LV[hi], 3), "lowest", lo, round(LV[lo], 3))
for n, a, d, al, wd_ in ((0, WHITE, 2, "l", ""), (hi, WHITE, -3, "r", "highest, "), (lo, INK, -3, "r", "lowest, "), (12, INK, -2, "r", "")):
    t = wd_ + "%.0f %% full" % (100 * LV[n])
    in_ = n in (0, 12) and LV[n] > .5                              # full enough: the words stand in the water
    text(lx[n] + d, yl(lx[n] - 6) + 6.2 if n == hi else yl(lx[n]) + 7.5 if in_ else min(yl(max(lx[n] - 22, X0)), yl(min(lx[n] + (22 if n == 0 else 0), lx[12]))) - 1.5, t, 3.5, 1, al, WHITE if n == hi or in_ else INK)
    if n in (hi, lo):
        q = [(lx[n] + 1.3 * math.cos(k * math.pi / 12), yl(lx[n]) + 1.3 * math.sin(k * math.pi / 12)) for k in range(24)]
        poly(q, WHITE, INK, .4)

# key and notes
x, y = 8, 391.2
for hd, items in (("Rain from", ((TOPS["Pavings and quays"], "pavings and quays"), (TOPS["Buildings"], "roofs"), (WHITE, "canopies"))),
                  ("Town water", ((THRU, "down the Selinos first"),))):
    x = text(x, y, hd, 3.5, 1) + 3
    for f, t in items:
        poly([(x, y - 3.4), (x + 3.4, y - 3.4), (x + 3.4, y), (x, y)], f, GREY, .2)
        x = text(x + 4.6, y, t) + 3.5
    x += 5
text(W - 8, y, "Above: into the stores. Below: out. Tank beside each picture: whole season. Amounts in m³. Bed assumed watertight. Stores and pipes proposed, amounts provisional.", 3.5, 0, "r")
print("key ends at %.0f mm" % x)
os.makedirs(OUT, exist_ok=True)
doc.save(os.path.join(OUT, "water_one_v16.pdf"), deflate=True, garbage=4)
px = pg.get_pixmap(dpi=130)
Image.frombytes("RGB", (px.width, px.height), px.samples).save(os.path.join(OUT, "water_one_v16.jpg"), quality=90)
print("RESULT ok")
