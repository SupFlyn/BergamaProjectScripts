# -*- coding: utf-8 -*-
"""bergama_water_one_v1.py (25 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm), drawn anew as ONE composition (Aras 25 Dec, 09:19 UTC).
python bergama_water_one_v1.py BLOCK.png SEASONS_DIR OUTDIR      works when it ends with "RESULT ok"
BLOCK.png + .json: bergama_water_longblock_scene_v4.py; SEASONS_DIR: renders of bergama_water_seasonblocks_scene_v1.py.
Above: the way of the water. Below: the year, each season standing over its three months, all on one store.
Rules: stream and rain go into the stores, then to the lab, which enriches the water for the croplands; treated town water goes straight to the lab; water back to the stream is only cleaned; no store below the canopies; the roads exist already, so no rain is caught there and no store lies below them; bed counts as watertight (Aras 25 Dec 2026).
One scale each: cubes (volume = m3), wide pipes of the section (width = m3 a year), stores of the section (area = m3 held).
Figures: water_river15_v8.json (mean of 12 cases, provisional)."""
import io, json, math, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image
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


# ================================================================ above: the way of the water
J = json.load(open(PIC[:-4] + ".json"))
az, el, S = math.radians(J["az"]), math.radians(J["el"]), 4.85
CX, CY = 401.0, 103.0
R_, U_ = np.array([math.cos(az), math.sin(az), 0]), np.array([-math.sin(az) * math.sin(el), math.cos(az) * math.sin(el), math.cos(el)])
P = lambda x, y, z: (CX + (np.array([x, y, z]) - J["mid"]) @ R_ * S, CY - (np.array([x, y, z]) - J["mid"]) @ U_ * S)
F = lambda x, z: P(x, 0, z)
ZM = 1 / (math.cos(el) * S)                                        # m of depth for 1 mm on the sheet
w_, h_ = J["ortho"] * S, J["ortho"] * S * J["px"][1] / J["px"][0]
for x0, x1, z in ((2, 26, 7), (28, 37, 1), (44, 68, 12), (72, 83, 3), (84, 98, 7)):
    for _ in range(int((x1 - x0) * 2)):
        a = P(rnd.uniform(x0, x1), rnd.uniform(4, 27), z + rnd.uniform(0, 4))
        poly([a, (a[0], a[1] + 5)], None, STREAM, .3, False)
im = np.asarray(Image.open(PIC).convert("RGBA"))
j = np.where(im[..., 3].max(1) > 0)[0]
buf = io.BytesIO()
Image.fromarray(im[j[0]:j[-1] + 1]).save(buf, "PNG")
mm = h_ / im.shape[0]
pg.insert_image(fitz.Rect((CX - w_ / 2) * MM, (CY - h_ / 2 + j[0] * mm) * MM, (CX + w_ / 2) * MM, (CY - h_ / 2 + (j[-1] + 1) * mm) * MM), stream=buf.getvalue())
L = J["line"]                                                      # the soil paler, so that words and pipes read
sh = pg.new_shape()
sh.draw_polyline([fitz.Point(*F(x, z - .36)) * MM for x, z in L] + [fitz.Point(*F(L[-1][0], -10.5)) * MM, fitz.Point(*F(L[0][0], -10.5)) * MM])
sh.finish(fill=WHITE, color=None, fill_opacity=.4, closePath=True)
sh.commit()

BED, KA, ZP = -3.38, 1.5 / 1000, -8.0                              # KA: m2 on the cut face for 1 m3 held; ZP: level of the pipe
ST = (("Buildings", 43.5, 67), ("Pavings", 71.5, 84.0), ("Quays", 94.0, 101.2))
top = lambda n: -2.05 if n == "Quays" else -.75
dep = {n: HELD[n] * KA / (b - a) / .9 for n, a, b in ST}           # at most 90 % full
quad = lambda a, b, z0, z1, f, l=None, m=.2: poly([F(a, z0), F(b, z0), F(b, z1), F(a, z1)], f, l, m)


def clean(q):
    """filter"""
    a, b = q
    poly([(a - 3, b - 4), (a + 3, b - 4), (a + 3, b + 4), (a - 3, b + 4)], WHITE, STORE, .4)
    for t in (-2, 0, 2):
        poly([(a - 3, b + t), (a + 3, b + t)], None, STORE, .35, False)


own, back, take, town = S_("f_stream", "f_store"), S_("r_store"), S_("fill", "f_stream"), S_("f_town")
pipe([F(97, ZP), F(136, ZP), F(136, BED)], max(1.2, back * KP), STORE)                       # back to the stream in summer
pipe([F(98, ZP), F(59, ZP)], own * KP, STORE)                                               # stores to the lab
for n, a, b in ST:
    m = 63 if n == "Buildings" else (a + b) / 2
    pipe([F(m, top(n) - dep[n] + .1), F(m, ZP)], 3, STORE, None, False)
pipe([F(112, BED), F(112, -4.65), F(101.2, -4.65)], take * KP, STREAM, SLINE)                # stream to the stores
pipe([F(88.5, -.3), F(88.5, -2.6), F(84.0, -2.6)], 2, STREAM, SLINE)                         # canopy rain runs sideways into the store below the pavings
for n, a, b in ST:
    d, z = dep[n], top(n)
    quad(a, b, z, z - d, WHITE, STORE, .35)
    quad(a, b, z - .1 * d, z - d, STORE)
    big = d > 1.9
    x, y = F(a + .6, z - .1 * d) if big else F(64.3, z - d)
    c = WHITE if big else INK
    text(x, y + (5.4 if big else 6.6), n, 3.5, 1, "l", c)
    text(x, y + (10.4 if big else 12), th(HELD[n]), 3.5, 0, "l", c)
clean(F(106.4, -4.65)); clean(F(136, -5.9)); clean(F(67, ZP))
q = F(115.5, -5.5); text(q[0], q[1] + 1, th(take), 5.0, 1, "l", STORE); text(q[0], q[1] + 7, "stream to stores")
q = F(137.5, -5.4); text(q[0], q[1] + 1, th(back), 5.0, 1, "l", STORE); text(q[0], q[1] + 7, "back to the stream")
# the lab: stores and town water in, enriched water out, pipes as wide as their water
B0, B1, BT, BB = 43.5, 59.0, -3.0, -8.9
pipe([F(-8, -7.75), F(B0, -7.75)], town * KP, WHITE, GREY)
pipe([F(B0, -5.2), F(20, -5.2), F(20, -.1)], FIELD * KP, ENR)
quad(B0, B1, BT, BB, WHITE, INK, .45)
for i in range(4):
    a = 44.5 + (3 - i) * 3.6
    quad(a, a + 2.7, -4.5, -7.4, mixc(STORE, ENR, i / 3))
q = F(17.6, -.4); text(q[0], q[1] + 11, th(FIELD), 5.0, 1, "r", ENR); text(q[0], q[1] + 16.8, "enriched water", 3.5, 0, "r")
q = F(3, -7.75); y = q[1] + 14; text(text(q[0], y, "%.0f %%" % (100 * town / FIELD), 8.1, 1) + 2.5, y, "treated town water")
q = F(60, ZP); y = q[1] + 14; text(text(q[0], y, "%.0f %%" % (100 * own / FIELD), 8.1, 1, "l", STORE) + 2.5, y, "from our stores")

# names, and the rain as cubes over the surface that catches it
text(text(8, 16, "Croplands", 8.1, 1) + 3, 16, "36 ha", 5.0)
q = P(43.5, 28, 9.5); text(q[0] - 3, q[1] - 1, "Lab", 8.1, 1, "r")
q = P(108, 28, BED); text(q[0], q[1] - 26, "Selinos", 8.1, 1)
e, a, c = (sum(RIV[k][6:9]) for k in ("evap_m3", "r_stream", "r_store"))
assert abs(a + c - e) < 5
text(text(q[0], q[1] - 17, th(e), 5.0, 1, "l", STORE) + 2, q[1] - 17, "evaporate, July to September")
x, y, w = q[0], q[1] - 13, 84
poly([(x, y), (x + w * a / e, y), (x + w * a / e, y + 4), (x, y + 4)], STREAM)
poly([(x + w * a / e, y), (x + w, y), (x + w, y + 4), (x + w * a / e, y + 4)], STORE)
text(x, y + 9.4, "%.0f %% stream" % (100 * a / e), 3.5, 1); text(x + w * a / e, y + 9.4, "%.0f %% stores" % (100 * c / e), 3.5, 1); text(x + w + 2, y + 3.7, "refilled: 100 %", 3.5, 1)
for k, n, q, foot in (("Buildings", "roofs", P(58, 14, 9.6), 24), ("Pavings and quays", "pavings and quays", P(76.2, 2, .1), 24), ("Canopies", "canopies", P(92.3, 16, 6), 24)):
    a = KC * HARV[k] ** (1 / 3)
    pipe([(q[0], foot - a), (q[0], q[1])], 1.6, STREAM, SLINE)
    solid(q[0], foot, HARV[k], TOPS[k])
    x = q[0] + a * C3 + 2.5
    text(text(x, foot - 5.5, "%.0f %%" % (100 * HARV[k] / RAIN), 5.0, 1, "l", STORE) + 2, foot - 5.5, n)
    text(x, foot, th(HARV[k]) if HARV[k] > 2000 else "{:,.0f} m³".format(round(HARV[k] / 10) * 10))
x = 560; text(text(x, 18.5, th(RAIN), 8.1, 1, "l", STORE) + 3, 18.5, "rain harvested in a year")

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
# one store for the whole year, with its level from month to month
ORD = (11, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
LV = [RIV["level_end_of_month"][i] / ALL for i in (10,) + ORD]
lx = [X0 + n * DX for n in range(13)]
yl = lambda x: YB + HB * (1 - float(np.interp(x, lx, LV)))
poly([(X0, YB), (W - 8, YB), (W - 8, YB + HB), (X0, YB + HB)], WHITE, None)
poly([(x, yl(x)) for x in lx] + [(W - 8, YB + HB), (X0, YB + HB)], STORE)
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
                pipe([(cx, YB + HB - .1), (cx, YO + a * .5)], 2, STORE, WHITE)
            text(cx, YO + 2 * a + 5, num(v), 3.5, 1, "c")
    if RIV["r_store"][i] < 50:                                     # November to May: the greenhouses drink from the stores
        text(x + 19, glasshouse(x + 19, YO) + 5, ten(GHW[i]), 3.5, 1, "c")
        pipe([(x + 19, YB + HB - .1), (x + 19, YO + .4)], 2, STORE, WHITE)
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
doc.save(os.path.join(OUT, "water_one_v1.pdf"), deflate=True, garbage=4)
px = pg.get_pixmap(dpi=130)
Image.frombytes("RGB", (px.width, px.height), px.samples).save(os.path.join(OUT, "water_one_v1.jpg"), quality=90)
print("RESULT ok")
