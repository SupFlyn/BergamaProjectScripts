# -*- coding: utf-8 -*-
"""bergama_water_one_v2.py (25 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm), drawn anew as ONE composition (Aras 25 Dec, 09:19 UTC).
python bergama_water_one_v2.py BLOCK.png SEASONS_DIR OUTDIR      works when it ends with "RESULT ok"
BLOCK.png + .json: bergama_water_longblock_scene_v5.py; SEASONS_DIR: renders of bergama_water_seasonblocks_scene_v1.py.
Above: the way of the water. Below: the year, each season standing over its three months, all on one store.
Rules: stream and rain go into the stores, then to the lab, which enriches the water for the croplands; treated town water goes straight to the lab; water back to the stream is only cleaned; no store below the canopies; the roads exist already, so no rain is caught there and no store lies below them; bed counts as watertight (Aras 25 Dec 2026).
One scale each: cubes (volume = m3), wide pipes of the section (width = m3 a year), stores of the section (area = m3 held).
Figures: water_river15_v8.json (mean of 12 cases, provisional)."""
import io, json, math, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import binary_dilation, gaussian_filter
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = next(p for p in (os.path.join(HERE, "..", "Data"), "/home/user/bergamaprojectscripts/kit/Data") if os.path.isdir(p))
PIC, SEAS, OUT = (os.path.abspath(p) for p in sys.argv[1:4])
RIV = json.load(open(os.path.join(DATA, "water_river15_v8.json"), encoding="utf-8"))
W, H, MM, CAP = 801.0, 393.0, 72 / 25.4, 0.716
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
mixc = lambda a, b, t: tuple(p * (1 - t) + q * t for p, q in zip(a, b))
INK, GREY, STREAM, STORE, ENR, CROP_, WHITE = rgb("171614"), rgb("7B7C79"), rgb("A9C3CF"), rgb("5C7A86"), rgb("89986A"), rgb("A9B884"), (1, 1, 1)
SLINE, LIGHT = STORE, mixc(STORE, WHITE, .3)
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
HARV = {"Pavings and quays": 28000, "Buildings": (1585 + 1611 + 3322) * RF, "Canopies": 3704 * RF}      # rain harvested a year
RAIN = sum(HARV.values())
HELD = {"Buildings": 13422, "Pavings": 45500, "Quays": 14500}                                            # what each store holds
assert abs(RAIN - S_("rain")) < 100 and abs(sum(HELD.values()) - ALL) < 1
ETO = [34, 42, 71, 101, 152, 190, 218, 197, 136, 84, 41, 30]       # greenhouses: two of 14 x 17.7 m in masterplan 125 = about 500 m2, 1,000 l per m2 a year (Nederhoff and Stanghellini 2010, p. 56), spread like the reference evaporation of Bergama (TAGEM/DSI 2017)
GHW = [500 * v / sum(ETO) for v in ETO]
RAINF = [310, 404, 679, 8721, 22086, 4231, 0, 1044, 2160, 11491, 418, 286]      # crop water met by rain in the soil: fields_month_m3.json, FAO-56 daily balance, 34-year mean
KC = 12.1 / max(RIV["f_stream"][m] + RIV["f_store"][m] + RIV["f_town"][m] for m in range(12)) ** (1 / 3)      # mm of side for a cube of 1 m3
KP = 11 / FIELD                                                    # mm of pipe for 1 m3 a year
C3, S3 = math.cos(math.pi / 6), .5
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
            prism(x, y, a, z, z + a * t, f if f == WHITE else mixc(f, STORE if f == STREAM else INK, .15), rgb("E4E4E0") if f == WHITE else mixc(f, STORE if f == STREAM else INK, .38), top or f, e)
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
    KW, C, D, WD = .15 / 1000, 262.0, 273.5, 68.0                 # mm of width for 1 m3; roof, floor and length of the chamber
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
    # in: Selinos, and rain in one strand for each surface
    v = su("fill") + su("f_stream"); w = wd(v); c = x0 + max(13, w / 2 + 4)
    ribbon(c - 3, c, 251.5, lv(c) + .3, w, STREAM, STORE, f0=1.2 + w * .06, f1=.8)
    text(c - 3, 249.5, num(v), 3.5, 1, "c")
    v = su("rain"); c = x0 + 50; ws = [max(.3, wd(v) * HARV[k] / RAIN) for k in TOPS]; e = c - sum(ws) / 2; g = 2.6
    u = c - (sum(ws) + g * (len(ws) - 1)) / 2
    for k, q in zip(TOPS, ws):
        ribbon(u + q / 2, e + q / 2, 251.5, C + 1, q, mixc(TOPS[k], INK, .12) if TOPS[k] != WHITE else rgb("CFCFCB"), STORE, f0=.7)
        u += q + g; e += q
    ribbon(c, c, C - .4, lv(c) + .3, sum(ws), STORE, f1=.6)
    text(c, 249.5, num(v), 3.5, 1, "c")
    # out: Selinos or the greenhouses, then the croplands; town water and rain alone do not pass the stores
    T_, own_, oth = 288.0, su("f_stream") + su("f_store"), su("f_town")
    v = su("r_store")
    if v >= 50:
        ribbon(x0 + 11, x0 + 9, D - 1, T_ + 2.5, wd(v), STORE, STREAM, f0=1.2)
        slab(x0, T_, 13, ((1, STREAM),))
        text(x0 + 8, T_ + 12.2, num(v), 3.5, 1, "c")
    else:
        ribbon(x0 + 11, x0 + 9, D - 1, T_ + .3, .5, STORE, f0=1.2)
        text(x0 + 9, glasshouse(x0 + 9, T_) + 5.2, ten(sum(GHW[i] for i in mo)), 3.5, 1, "c")
    f, b = WHITE, wd(oth)
    if oth < 50:
        f, oth = ENR, sum(RAINF[i] for i in mo if RIV["f_stream"][i] + RIV["f_store"][i] < 50); b = wd(oth)
    a = wd(own_) if own_ >= 50 else 0
    n = max(36, a + b + 8); x = x0 + 23
    if a:
        p = min(.8, max(.32, (a + 4) / (a + b + 8)))
        slab(x, T_, n, ((p, STORE), (1 - p, f)), True)
        c = x + n * p / 2 + 2.2
        ribbon(c - 1 if a > 10 else c + 3, c, D - 1, T_ + 2.6, a, STORE, f0=1 + a * .06, f1=.6)
        text(c - 2, T_ + 12.2, num(own_), 3.5, 1, "c")
    else:
        p = 0
        slab(x, T_, n, ((1, f),), True)
    c = x + n * (1 + p) / 2 + 2.2
    if f == WHITE:                                                 # from the town: starts beside the stores, not in them
        ribbon(c - 2, c, D + 3.5, T_ + 2.6, b, WHITE, f1=.6, edge=GREY)
        poly([(c - 2 - b / 2, D + 3.5), (c - 2 + b / 2, D + 3.5)], None, GREY, .3, False)
    else:
        for i in range(-3, 4):
            poly([(c + i * 2.6, D + 5 + abs(i) * .8), (c + i * 2.6, D + 9 + abs(i) * .8)], None, STREAM, .35, False)
        ribbon(c, c, D + 5, T_ + 2.6, b, ENR, f1=.6)
    text(c - 2, T_ + 12.2, num(oth), 3.5, 1, "c")


# ================================================================ above: the way of the water
J = json.load(open(PIC[:-4] + ".json"))
az, el, S = math.radians(J["az"]), math.radians(J["el"]), 4.85
CX, CY = 401.0, 91.5
R_, U_ = np.array([math.cos(az), math.sin(az), 0]), np.array([-math.sin(az) * math.sin(el), math.cos(az) * math.sin(el), math.cos(el)])
P = lambda x, y, z: (CX + (np.array([x, y, z]) - J["mid"]) @ R_ * S, CY - (np.array([x, y, z]) - J["mid"]) @ U_ * S)
F = lambda x, z: P(x, 0, z)
ZM = 1 / (math.cos(el) * S)                                        # m of depth for 1 mm on the sheet
w_, h_ = J["ortho"] * S, J["ortho"] * S * J["px"][1] / J["px"][0]
for x0, x1, z in ((2, 26, 7), (28, 37, 1), (44, 68, 12), (72, 83, 3), (84, 98, 7)):
    for _ in range(int((x1 - x0) * 2)):
        a = P(rnd.uniform(x0, x1), rnd.uniform(4, 27), z + rnd.uniform(0, 4))
        if not (a[0] < 90 and a[1] < 17):                          # not through the title
            poly([a, (a[0], a[1] + 5)], None, STREAM, .3, False)
im = np.asarray(Image.open(PIC).convert("RGBA")).copy()
e = np.asarray(Image.open(PIC[:-4] + "_edges.png").convert("RGBA")).astype(np.int16)      # the drawn lines: where two faces meet; plants and people have none
n, d = binary_dilation((e[..., :3].max(-1) < 60) & (e[..., 3] > 40), iterations=3), np.zeros(e.shape[:2], bool)
for ax in (0, 1):
    q, m = np.abs(np.diff(e, axis=ax)).max(-1) > 40, n
    k = [slice(None)] * 2; k[ax] = slice(0, -1)
    d[tuple(k)] |= q & ~m[tuple(k)]
d = np.clip(gaussian_filter(d.astype(np.float32), .9) * 1.15, 0, 1) * .72
o = np.maximum(im[..., 3] / 255, d)
c = im[..., :3] * (1 - d[..., None]) + np.array([40, 38, 35]) * d[..., None]
c = np.where((im[..., 3] < 40)[..., None], np.array([40, 38, 35]), c)
im = np.dstack([c, o * 255]).astype(np.uint8)
j = np.where(im[..., 3].max(1) > 0)[0]
buf = io.BytesIO()
Image.fromarray(im[j[0]:j[-1] + 1]).save(buf, "PNG")
mm = h_ / im.shape[0]
pg.insert_image(fitz.Rect((CX - w_ / 2) * MM, (CY - h_ / 2 + j[0] * mm) * MM, (CX + w_ / 2) * MM, (CY - h_ / 2 + (j[-1] + 1) * mm) * MM), stream=buf.getvalue())
L, B_ = J["line"], -13                                            # the block is cut off hard, with a line
poly([F(L[0][0], 0), F(L[0][0], B_), F(L[-1][0], B_), P(L[-1][0], 28, B_), P(L[-1][0], 28, L[-1][1])], None, INK, .45, False)
poly([F(L[-1][0], B_), F(*L[-1])], None, INK, .45, False)

BED, KA, ZP = -3.38, 1.5 / 1000, -9.6                              # KA: m2 on the cut face for 1 m3 held; ZP: level of the pipe
ST = (("Buildings", 43.5, 67), ("Pavings", 71.5, 84.0), ("Quays", 95.2, 101.2))
top = lambda n: -2.05 if n == "Quays" else -.75
dep = {n: HELD[n] * KA / (b - a) / .9 for n, a, b in ST}           # at most 90 % full
quad = lambda a, b, z0, z1, f, l=None, m=.2: poly([F(a, z0), F(b, z0), F(b, z1), F(a, z1)], f, l, m)


def clean(q):
    """filter"""
    a, b = q
    poly([(a - 3, b - 4), (a + 3, b - 4), (a + 3, b + 4), (a - 3, b + 4)], WHITE, STORE, .4)
    for t in (-2, 0, 2):
        poly([(a - 3, b + t), (a + 3, b + t)], None, STORE, .35, False)


def chev(a, b, w, c=WHITE):
    """direction sign in a wide stream"""
    a, b = np.array(a), np.array(b); g = (b - a) / np.linalg.norm(b - a); m, z = np.array([-g[1], g[0]]), w * .24
    poly([a + m * z - g * z * .6, a + g * z * .6, a - m * z - g * z * .6], None, c, .6, False)


own, back, take, town = S_("f_stream", "f_store"), S_("r_store"), S_("fill", "f_stream"), S_("f_town")
SH = .5                                                            # wall of a store, m
for n, a, b in ST:                                                 # a store: walls, air, columns, water and its level
    d, z = dep[n], top(n)
    k = .22 if n == "Buildings" else .32
    quad(a - k, b + k, z + .1, z - d - k, INK)
    quad(a, b, z - .12, z - d, rgb("F6F3EC"))
    quad(a, b, z - .12 - .1 * d, z - d, STORE)
    quad(a, b, z - .12 - .1 * d, z - .12 - .1 * d - .16, STREAM)
    m = max(2, round((b - a) / 2.3))
    for i in range(1, m):
        x = a + (b - a) * i / m
        quad(x - .09, x + .09, z - .12, z - d, mixc(STORE, WHITE, .3))
qb = top("Quays") - dep["Quays"] + .5
flow([F(100.1, qb), F(100.1, ZP + .4), F(131, ZP + .4), F(131, BED + 1.9)], max(1.7, back * KP), STORE, r=9, f0=1.6, head=True)      # back to the stream in summer
flow([F(97.2, qb), F(97.2, ZP), F(56.9, ZP), F(56.9, -6.4)], own * KP, STORE, r=11, f0=1.6)                                                             # stores to the lab
for x, z, w in ((63, top("Buildings") - dep["Buildings"], 3), (77.8, top("Pavings") - dep["Pavings"], 4)):                              # side streams run into it
    flow([F(x, z + (.3 if x == 63 else .7)), F(x, ZP + .15), F(x - (4.5 if x == 63 else 7), ZP + .15)], w, STORE, r=12, f0=1.6)
flow([F(113, BED + .25), F(113, -5.2), F(100.4, -5.2)], take * KP, STREAM, STORE, r=11, f0=3.2, f1=1.2)                               # stream to the stores
flow([F(86.7, .12), F(86.7, -3.4), F(83.4, -3.4)], 2.2, STREAM, STORE, r=12, f0=1.8, f1=1.6)                                          # canopy rain runs sideways into the store below the pavings
q = own * KP
for x in (92, 88.5, 72.5, 69):
    a, b = F(x, ZP), F(x - .5, ZP)
    chev(a, b, q)
a, b = F(104.6, -5.2), F(104.1, -5.2); chev(a, b, take * KP)
clean(F(107.4, -5.2)); clean(F(131, -5.9)); clean(F(65, ZP))
q = F(115.5, -5.7); text(q[0], q[1] + 1, th(take), 5.0, 1, "l", STORE); text(q[0], q[1] + 7, "stream to stores")
q = F(132.6, -5.4); text(q[0], q[1] + 1, th(back), 5.0, 1, "l", STORE); text(q[0], q[1] + 7, "back to the stream")
# the lab: stores and town water in, enriched water out, pipes as wide as their water
B0, B1, BT, BB = 43.5, 59.5, -3.0, -6.8
quad(B0 - .32, B1 + .32, BT + .32, BB - .32, INK)
quad(B0, B1, BT, BB, rgb("F6F3EC"))
flow([F(-8, ZP), F(52.8, ZP), F(52.8, -6.4)], town * KP, WHITE, r=11, edge=GREY)
WL, n = BT - .5, 60
for i in range(n):                                                 # the water turns from store water to enriched water on its way through the lab
    a = B1 - (B1 - B0) * i / n
    quad(a - (B1 - B0) / n - (.03 if i < n - 1 else 0), a, WL, BB, mixc(STORE, ENR, min(1, max(0, (i / n - .15) / .7))))
for i in range(1, 7):                                              # baffles: the water winds over and under them
    x = B0 + (B1 - B0) * i / 7
    quad(x - .1, x + .1, *((BT, BB + .9) if i % 2 else (WL - .9, BB)), INK)
flow([F(B0 + .5, -4.9), F(20, -4.9), F(20, 1.1)], FIELD * KP, ENR, r=17, f0=0, head=True)
flow([F(56.9, -7.4), F(56.9, -6.4)], own * KP, STORE)
flow([F(52.8, -7.4), F(52.8, -6.5)], town * KP, WHITE, edge=GREY)
for x in (36, 32):
    chev(F(x, -4.9), F(x - .5, -4.9), FIELD * KP); chev(F(x - 4, ZP), F(x - 3.5, ZP), town * KP, GREY)
q = F(17.6, -.4); text(q[0], q[1] + 11, th(FIELD), 5.0, 1, "r", ENR); text(q[0], q[1] + 16.8, "enriched water", 3.5, 0, "r")
q = F(3, ZP); y = q[1] + 11.5; text(text(q[0], y, th(town), 5.0, 1) + 2.5, y, "treated town water")
q = F(45.5, ZP); y = q[1] + 11.5; text(text(q[0], y, th(own), 5.0, 1, "l", STORE) + 2.5, y, "from our stores")

# names, and the rain as cubes over the surface that catches it
text(text(8, 16, "Croplands", 8.1, 1) + 3, 16, "36 ha", 5.0)
q = P(43.5, 28, 9.5); text(q[0] - 3, q[1] - 1, "Lab", 8.1, 1, "r")
q = P(107.5, 28, BED); text(q[0], q[1] - 5, "Selinos", 8.1, 1)
# how much of the irrigation our stores cover: 36 ha = 36 squares
e, g = 7.6, 8.5
p = lambda a, b, z: (612 + (a - b) * C3, 66 - (a + b) * S3 - z)
for i in range(36):
    u, v = (5 - i // 6) * g, (5 - i % 6) * g
    f = STORE if i < round(36 * own / FIELD) else WHITE
    poly([p(u, v, 0), p(u + e, v, 0), p(u + e, v, 2), p(u, v, 2)], mixc(f, INK, .25), GREY, .15)
    poly([p(u, v, 0), p(u, v + e, 0), p(u, v + e, 2), p(u, v, 2)], mixc(f, INK, .12), GREY, .15)
    poly([p(u, v, 2), p(u + e, v, 2), p(u + e, v + e, 2), p(u, v + e, 2)], f, GREY, .15)
    if f == STORE:                                                 # crop rows
        for t in (.25, .5, .75):
            poly([p(u + e * t, v + .8, 2), p(u + e * t, v + e - .8, 2)], None, CROP_, .5, False)
text(668, 20, "Croplands fed by", 3.5, 1)
for y, v, n, f in ((32, own, "our stores", STORE), (44, town, "treated town water", INK)):
    text(text(668, y, "%.0f %%" % (100 * v / FIELD), 8.1, 1, "l", f) + 2.5, y, n)
for q, c, ls in ((F(63.8, -2.6), INK, ("Buildings", th(HELD["Buildings"]), "%.0f %% of the rain" % (100 * HARV["Buildings"] / RAIN))),
                 (F(72.2, -2.15), WHITE, ("Pavings", th(HELD["Pavings"]), "%.0f %% of the rain," % (100 * HARV["Pavings and quays"] / RAIN), "with the quays")),
                 (F(95.6, -3.15), WHITE, ("Quays", th(HELD["Quays"]))),
                 (F(87.7, -1.5), INK, ("Canopies", "%.0f %% of the rain" % (100 * HARV["Canopies"] / RAIN)))):
    for i, t in enumerate(ls):
        text(q[0], q[1] + 4 + 5.2 * i, t, 3.5, i == 0, "l", c)
q = F(74, ZP); text(text(q[0], q[1] + 11.5, th(RAIN), 5.0, 1, "l", STORE) + 2, q[1] + 11.5, "rain harvested in a year")

# ================================================================ below: the year, seasons over their months over one store
SEA = {"winter": (11, 0, 1), "spring": (2, 3, 4), "summer": (5, 6, 7), "autumn": (8, 9, 10)}
WORD = {"winter": "walk above, 40 cm", "spring": "sit by the water, 15 cm", "summer": "play in the bed, 15 cm", "autumn": "under the canopies, 15 cm"}
X0, DX = 8.0, (W - 16) / 12
A, SC, YB, HB = 311.0, 108 / 1464, 335.0, 15.0                     # foot of the season pictures, their scale, top and height of the store
YI, YO = YB - 2, YB + HB + 6.5
for s, (k, n) in enumerate(zip(SEA, (90, 45, 0, 45))):
    x0 = X0 + 3 * DX * s
    x = x0 + 127
    for _ in range(n):
        dx = rnd.uniform(-54, 54)
        y = A - 102.5 + rnd.uniform(0, 12 + abs(dx) * .577)
        poly([(x + dx, y), (x + dx, y + rnd.uniform(3, 6))], None, STREAM, 0.3, False)
    q = Image.open(os.path.join(SEAS, k + ".png")).convert("RGBA")
    b = q.getchannel("A").point(lambda v: 255 if v > 100 else 0).getbbox()
    buf = io.BytesIO()
    q.crop(b).save(buf, "PNG")
    pg.insert_image(fitz.Rect((x + (b[0] - q.width / 2) * SC) * MM, (A - (b[3] - b[1]) * SC) * MM, (x + (b[2] - q.width / 2) * SC) * MM, A * MM), stream=buf.getvalue())
    a, c = A - 42.5, A - 26.5
    if k in ("summer", "autumn"):
        pipe([(x + 40, a - 9.5), (x + 40, c - 6.5)], 1.5, STREAM, SLINE); pipe([(x + 28, c + 3), (x + 28, a)], 1.5, STORE, WHITE)
    else:
        pipe([(x + 28, a - 3), (x + 28, c)], 1.5, STREAM, SLINE)
    text(x0, 232, k.capitalize(), 8.1, 1); text(x0, 239.5, WORD[k])
    e = RIV["level_end_of_month"]
    season(x0, SEA[k], [e[i] / ALL for i in ((SEA[k][0] - 1) % 12, *SEA[k])])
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
    text(x + 16, cube(x + 16, YI, v) - 2, num(v), 3.5, 1, "c")
    v = RIV["rain"][i]
    text(x + 45, rainset(x + 45, YI, v) - 2, num(v), 3.5, 1, "c")
    s, r = "%.0f %%" % (100 * LV[n + 1]), x + DX - 1.5
    l = r - FT[1].text_length(s, 3.5 / CAP * MM) / MM
    text(r, max(yl(l), yl(r)) + 5 if LV[n + 1] > .42 else min(yl(l), yl(r)) - 1.3, s, 3.5, 1, "r", WHITE if LV[n + 1] > .42 else INK)
    text(x + (0 if n == 0 else 1.2), YB + HB + 6, m, 3.5, 1)
    # out of the store by a pipe; town water and rain alone stand apart, without a pipe
    own_ = RIV["f_stream"][i] + RIV["f_store"][i]
    for cx, v, f in ((x + 19, RIV["r_store"][i], STREAM), (x + 35, own_, STORE), (x + 53.5, RIV["f_town"][i], WHITE)):
        if v >= 50:
            a = KC * v ** (1 / 3)
            crops(cx, YO, v) if f == STORE else cube(cx, YO + 2 * a, v, ((1, f),))
            if f != WHITE:
                flow([(cx, YB + HB - .2), (cx, YO + a * .5)], 2, STORE, f0=1.5, head=True)
            text(cx, YO + 2 * a + 5, num(v), 3.5, 1, "c")
    if RIV["r_store"][i] < 50:                                     # November to May: the greenhouses drink from the stores
        text(x + 19, glasshouse(x + 19, YO) + 5, ten(GHW[i]), 3.5, 1, "c")
        flow([(x + 19, YB + HB - .2), (x + 19, YO + .4)], 2, STORE, f0=1.5, head=True)
    if own_ < 50:
        text(x + 35, rainfed(x + 35, YO + 1, RAINF[i]) + 5, num(RAINF[i]), 3.5, 1, "c")

text(lx[5] + 3, YB + 9.5, "Stores " + th(ALL), 3.5, 1, "l", WHITE)

# key and notes
x, y = 8, 391.2
for hd, items in (("Into the stores", ((STREAM, "Selinos"), (TOPS["Pavings and quays"], "pavings and quays"), (TOPS["Buildings"], "roofs"), (WHITE, "canopies"))),
                  ("Out", ((STREAM, "Selinos"), (STORE, "croplands"), (mixc(ENR, WHITE, .6), "greenhouses"))), ("Apart", ((WHITE, "town water"), (ENR, "rain alone")))):
    x = text(x, y, hd, 3.5, 1) + 3
    for f, t in items:
        poly([(x, y - 3.4), (x + 3.4, y - 3.4), (x + 3.4, y), (x, y)], f, GREY, .2)
        x = text(x + 4.6, y, t) + 3.5
    x += 5
text(W - 8, y, "Amounts in m³. Bed assumed watertight. Stores and pipes proposed, amounts provisional.", 3.5, 0, "r")
print("key ends at %.0f mm" % x)
os.makedirs(OUT, exist_ok=True)
doc.save(os.path.join(OUT, "water_one_v2.pdf"), deflate=True, garbage=4)
px = pg.get_pixmap(dpi=130)
Image.frombytes("RGB", (px.width, px.height), px.samples).save(os.path.join(OUT, "water_one_v2.jpg"), quality=90)
print("RESULT ok")
