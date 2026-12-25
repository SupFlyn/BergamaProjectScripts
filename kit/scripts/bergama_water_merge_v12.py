# -*- coding: utf-8 -*-
"""bergama_water_merge_v12.py (25 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm): merge of the long cut block (A), the four season blocks (B) and the year of version 18.
python bergama_water_merge_v12.py BLOCK.png SEASONS_DIR OUTDIR      works when it ends with "RESULT ok"
BLOCK.png + .json: bergama_water_longblock_scene_v4.py; SEASONS_DIR: renders of bergama_water_seasonblocks_scene_v1.py.
Route (Aras 25 Dec): stream and rain go into the stores, from there to the lab, the lab enriches the water for the croplands. Treated town water goes straight to the lab and never mixes with the stores (research answer 4, Q2 a12). Water back to the stream is only cleaned.
The bed counts as watertight, no loss (Aras 25 Dec 2026, 08:48 UTC: "we'll assume no loss").
Figures: water_river15_v7.json (mean of 12 cases; N6 v122 and the 14 canopies of masterplan 125; provisional). Stores flat, right below their surface, area = what each holds (Aras 25 Dec, version 2)."""
import io, json, math, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = HERE if os.path.isfile(os.path.join(HERE, "bergama_water_story_v17.py")) else "/home/user/bergamaprojectscripts/kit/scripts"
PIC, SEAS, OUT = (os.path.abspath(p) for p in sys.argv[1:4])
RIV = json.load(open(os.path.join(KIT, "..", "Data", "water_river15_v7.json"), encoding="utf-8"))
W, H, MM, CAP = 801.0, 393.0, 72 / 25.4, 0.716
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, GREY, STREAM, SLINE, STORE, WHITE, AIR = rgb("171614"), rgb("7B7C79"), rgb("A9C3CF"), rgb("5C7A86"), rgb("5C7A86"), (1, 1, 1), rgb("EDE8DE")
ENR = rgb("89986A")
FONT = {b: next(os.path.join(d, n) for n in ns for d in ("/usr/share/fonts/truetype/liberation", r"C:\\Windows\\Fonts") if os.path.isfile(os.path.join(d, n)))
        for b, ns in ((0, ("LiberationSans-Regular.ttf", "arial.ttf")), (1, ("LiberationSans-Bold.ttf", "arialbd.ttf")))}
FT = {b: fitz.Font(fontfile=p) for b, p in FONT.items()}
doc = fitz.open()
pg = doc.new_page(width=W * MM, height=H * MM)
rnd = random.Random(3)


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
        v, tip, k = np.array([-u[1], u[0]]), p[-1], max(w * 0.95, 2.4)
        G.append(LineString(p[:-1] + [tip - u * k * 1.1] if hd else p).buffer(w / 2, cap_style=2, join_style=2))
        if hd:
            G.append(Polygon([tip, tip - u * k * 1.25 + v * k, tip - u * k * 1.25 - v * k]))
    g = unary_union(G)
    for q in getattr(g, "geoms", [g]):
        poly(list(q.exterior.coords)[:-1], f, edge, .35)


# ---------------------------------------------------------------- the four seasons
th = lambda v: "{:,.0f} m³".format(round(v / 100) * 100)
SEA = {"winter": (11, 0, 1), "spring": (2, 3, 4), "summer": (5, 6, 7), "autumn": (8, 9, 10)}
IN = {k: th(sum(RIV["fill"][m] + RIV["f_stream"][m] for m in q)) for k, q in SEA.items()}
BACK = {k: th(sum(RIV["r_store"][m] for m in SEA[k])) for k in ("summer", "autumn")}
SC = 108 / 1464
X, A = (130, 328, 526, 724), 114.5
KEYS = ("winter", "spring", "summer", "autumn")
WORD = {"winter": "walk above", "spring": "sit by the water", "summer": "play in the bed", "autumn": "under the canopies"}
for x, n in zip(X, (110, 55, 0, 55)):
    for _ in range(n):
        dx = rnd.uniform(-54, 54)
        y = rnd.uniform(12, 24 + abs(dx) * .577)
        poly([(x + dx, y), (x + dx, y + rnd.uniform(3, 6))], None, STREAM, 0.3, False)
for x, k in zip(X, KEYS):
    f = os.path.join(SEAS, k + ".png")
    f, s = (f, SC) if os.path.isfile(f) else (os.path.join(SEAS, "t_" + k + ".png"), SC * 2)
    q = Image.open(f).convert("RGBA")
    b = q.getchannel("A").point(lambda v: 255 if v > 100 else 0).getbbox()
    buf = io.BytesIO()
    q.crop(b).save(buf, "PNG")
    pg.insert_image(fitz.Rect((x + (b[0] - q.width / 2) * s) * MM, (A - (b[3] - b[1]) * s) * MM, (x + (b[2] - q.width / 2) * s) * MM, A * MM), stream=buf.getvalue())
    a, c = A - 42.5, A - 26.5
    if k in ("summer", "autumn"):
        pipe([(x + 40, a - 9.5), (x + 40, c - 6.5)], 1.5, STREAM, SLINE)
    pipe([(x + 28, c + 3), (x + 28, a)] if k in ("summer", "autumn") else [(x + 28, a - 3), (x + 28, c)], 1.5, STORE if k in ("summer", "autumn") else STREAM, WHITE if k in ("summer", "autumn") else SLINE)
    x0 = x - 122
    text(x0, 22, k.capitalize(), 8.1, 1)
    text(x0, 29.5, WORD[k] + (", 40 cm" if k == "winter" else ", 15 cm"))

# ---------------------------------------------------------------- the long block
J = json.load(open(PIC[:-4] + ".json"))
az, el, S = math.radians(J["az"]), math.radians(J["el"]), 4.85
CX, CY = 401.0, 214.0
R_, U_ = np.array([math.cos(az), math.sin(az), 0]), np.array([-math.sin(az) * math.sin(el), math.cos(az) * math.sin(el), math.cos(el)])
P = lambda x, y, z: (CX + (np.array([x, y, z]) - J["mid"]) @ R_ * S, CY - (np.array([x, y, z]) - J["mid"]) @ U_ * S)
F = lambda x, z: P(x, 0, z)
w_, h_ = J["ortho"] * S, J["ortho"] * S * J["px"][1] / J["px"][0]
for x0, x1, z in ((2, 26, 7), (28, 37, 1), (44, 68, 12), (72, 83, 3), (84, 98, 7)):
    for _ in range(int((x1 - x0) * 2)):
        a = P(rnd.uniform(x0, x1), rnd.uniform(4, 27), z + rnd.uniform(0, 5))
        poly([a, (a[0], a[1] + 5)], None, STREAM, .3, False)
im = np.asarray(Image.open(PIC).convert("RGBA")).copy()
j = np.where(im[..., 3].max(1) > 0)[0]
buf = io.BytesIO()
Image.fromarray(im[j[0]:j[-1] + 1]).save(buf, "PNG")
mm = h_ / im.shape[0]
pg.insert_image(fitz.Rect((CX - w_ / 2) * MM, (CY - h_ / 2 + j[0] * mm) * MM, (CX + w_ / 2) * MM, (CY - h_ / 2 + (j[-1] + 1) * mm) * MM), stream=buf.getvalue())
L = J["line"]                                                      # the soil paler, so that words and pipes read
sh = pg.new_shape()
sh.draw_polyline([fitz.Point(*F(x, z - .36)) * MM for x, z in L] + [fitz.Point(*F(L[-1][0], -10.5)) * MM, fitz.Point(*F(L[0][0], -10.5)) * MM])
sh.finish(fill=WHITE, color=None, fill_opacity=.35, closePath=True)
sh.commit()
mixc = lambda a, b, t: tuple(p * (1 - t) + q * t for p, q in zip(a, b))
LIGHT, MID, DARK = mixc(STORE, WHITE, .3), STORE, mixc(STORE, INK, .3)
ALL = RIV["all_tanks_m3"]
RF = .6196 * .72                                                   # m of rain a year, losses of the Turkish ministry's guide
HARV = {"Roads": 5500, "Buildings": (1585 + 1611 + 3322) * RF, "Pavings and quays": 28000, "Canopies": 3704 * RF}      # rain harvested, m3 a year
RAIN = sum(HARV.values())
assert abs(RAIN - sum(RIV["rain"])) < 100, (RAIN, sum(RIV["rain"]))
HELD = {"Roads": 11900, "Buildings": 13422, "Pavings": 33600, "Quays": 14500}      # what each store holds, m3
assert abs(sum(HELD.values()) - ALL) < 1, (sum(HELD.values()), ALL)
ST = (("Roads", 28.4, 37.4), ("Buildings", 43.5, 67), ("Pavings", 71.5, 83.0), ("Quays", 94.0, 101.2))      # none below the canopies (Aras 25 Dec)


def clean(q):
    a, b = q
    poly([(a - 3, b - 3.6), (a + 3, b - 3.6), (a + 3, b + 3.6), (a - 3, b + 3.6)], WHITE, STORE, .4)
    for t in (-1.8, 0, 1.8):
        poly([(a - 3, b + t), (a + 3, b + t)], None, STORE, .35, False)


BED, KA, ZP = -3.38, 1.9 / 1000, -9.0                               # KA: m2 on the cut face for one m3 held; ZP: level of the pipe
quad = lambda a, b, z0, z1, f, l=None, m=.2: poly([F(a, z0), F(b, z0), F(b, z1), F(a, z1)], f, l, m)
top = lambda n: -2.05 if n == "Quays" else -.75
dep = {n: HELD[n] * KA / (b - a) / .9 for n, a, b in ST}           # at most 90 % full
# flat stores right below their surface, joined by one pipe (Aras 25 Dec 09:11 UTC on version 2: "this 2D verrsion")
pipe([F(118, BED - 1), F(118, ZP), F(56, ZP), F(56, -6.6)], 2.6, STORE)      # to the lab
pipe([F(37.3, -1.35), F(43.6, -1.35)], 2.2, STORE, None, False)      # roads into the store below the building
for n, a, b in ST[1:]:
    m = 60.4 if dep[n] < 1.9 else (a + b) / 2
    pipe([F(m, top(n) - dep[n] + .1), F(m, ZP)], 2.2, STORE, None, False)
pipe([F(88.5, -.3), F(88.5, -2.6), F(83.0, -2.6)], 2.0, STREAM, SLINE)      # canopy rain runs sideways into the store below the pavings
for n, a, b in ST:
    d, z = dep[n], top(n)
    quad(a, b, z, z - d, WHITE, STORE, .35)
    quad(a, b, z - .1 * d, z - d, STORE)
    big = d > 1.9
    x, y = F(a + .6, z - .1 * d) if big else F(61.4, z - d)
    c = WHITE if big else INK
    text(x, y + (5.4 if big else 6.6), n, 3.5, 1, "l", c)
    text(x, y + (10.4 if big else 12), th(HELD[n]), 3.5, 0, "l", c)
pipe([F(118, ZP), F(118, BED)], 2.2, STORE)                        # back to the stream in summer
pipe([F(130, BED), F(130, -7.7), F(99.4, -7.7), F(99.4, top("Quays") - dep["Quays"])], 2.6, STREAM, SLINE)      # stream to the stores
clean(F(118, -5.6)); clean(F(130, -5.6)); clean(F(64, ZP))
q = F(117, -4.75); text(q[0], q[1], th(sum(RIV["r_store"])), 5.0, 1, "r", STORE); text(q[0], q[1] + 5.6, "back to the stream", 3.5, 0, "r")
q = F(131.6, -5.6); text(q[0], q[1], th(sum(RIV["fill"]) + sum(RIV["f_stream"])), 5.0, 1, "l", STORE); text(q[0], q[1] + 5.6, "stream to stores")
q = F(43.5, ZP)
x = text(q[0], q[1] + 14, "{:,.0f} m³".format(round(RAIN, -2)), 8.1, 1, "l", STORE) + 3
text(x, q[1] + 14, "rain harvested in a year"); text(q[0], q[1] + 20.5, "stores hold " + th(ALL))
# stores to the lab, the lab to the croplands
# treated town water straight to the lab
pipe([F(-6, -6.1), F(43.4, -6.1)], 2.6, WHITE, GREY)
poly([F(43.5, -2.9), F(59, -2.9), F(59, -6.6), F(43.5, -6.6)], WHITE, INK, .45)
for i in range(4):
    a = 44.5 + (3 - i) * 3.6
    poly([F(a, -3.8), F(a + 2.7, -3.8), F(a + 2.7, -5.7), F(a, -5.7)], mixc(STORE, ENR, i / 3), None)
pipe([F(43.5, -4.3), F(20, -4.3), F(20, -.1)], 2.6, ENR)
q = F(20, -.1); text(q[0] - 3, q[1] + 9.5, th(sum(sum(RIV[k]) for k in ("f_stream", "f_store", "f_town"))), 5.0, 1, "r", ENR); text(q[0] - 3, q[1] + 15.1, "enriched water", 3.5, 0, "r")
fs = sum(RIV["f_town"]) / sum(sum(RIV[k]) for k in ("f_stream", "f_store", "f_town"))
q = F(3, -6.1); text(q[0], q[1] + 8, "Treated town water", 3.5, 1)
# how the croplands are fed: 36 ha = 36 squares
SHARE = [sum(RIV["f_stream"]) + sum(RIV["f_store"]), sum(RIV["f_town"])]      # stream water passes through the stores: one share (Aras 25 Dec)
PCT = [100 * v / sum(SHARE) for v in SHARE]
for i in range(36):
    u, v = (5 - i // 6) * 5.4, (5 - i % 6) * 5.4
    f = STORE if i < round(PCT[0] * .36) else WHITE
    p = lambda a, b, z: (46 + (a - b) * .866, 306 - (a + b) * .5 - z)
    e = 4.8
    poly([p(u, v, 0), p(u + e, v, 0), p(u + e, v, 1.4), p(u, v, 1.4)], mixc(f, INK, .25), GREY, .15)
    poly([p(u, v, 0), p(u, v + e, 0), p(u, v + e, 1.4), p(u, v, 1.4)], mixc(f, INK, .12), GREY, .15)
    poly([p(u, v, 1.4), p(u + e, v, 1.4), p(u + e, v + e, 1.4), p(u, v + e, 1.4)], f, GREY, .15)
text(82, 276, "Croplands fed by", 3.5, 1)
for y, p, n, f in ((285.5, PCT[0], "our stores", STORE), (295, PCT[1], "treated town water", WHITE)):
    poly([(82, y - 4.2), (86.2, y - 4.2), (86.2, y), (82, y)], f, GREY, .2)
    text(text(89, y, "%.0f %%" % p, 5.0, 1) + 2.5, y, n)

q = P(4, 28, 8); text(text(8, q[1] - 4, "Croplands", 8.1, 1) + 3, q[1] - 4, "36 ha", 5.0)
text(text(254, 137.5, "Lab", 8.1, 1) + 2.5, 137.5, "enriches")
q = P(108, 28, BED); text(q[0], q[1] - 22, "Selinos", 8.1, 1)
text(text(q[0], q[1] - 12, th(sum(RIV["evap_m3"][6:9])), 5.0, 1, "l", STORE) + 2, q[1] - 12, "evaporate, July to September")
e, a, c = (sum(RIV[k][6:9]) for k in ("evap_m3", "r_stream", "r_store"))
text(q[0], q[1] - 5, "replaced in full: %.0f %% stream, %.0f %% stores" % (100 * a / e, 100 * c / e), 3.5, 1)
for x, y0, y1, v, n, al in ((P(31.6, 14, 0)[0], 119, P(31.6, 14, .1)[1], HARV["Roads"], "roads", "l"), (P(58, 14, 0)[0], 119, P(58, 14, 9.6)[1], HARV["Buildings"], "roofs", "l"), (P(76.2, 2, 0)[0], 119, P(76.2, 2, .1)[1], HARV["Pavings and quays"], "pavings and quays", "l"), (P(92.3, 16, 0)[0], 119, P(92.3, 16, 6)[1], HARV["Canopies"], "canopies", "l")):
    share = "%.0f %%" % (100 * v / RAIN)
    pipe([(x, y0), (x, y1)], 2.0, STREAM, SLINE)
    if al == "l":
        text(text(x + 3, y0 + 5, th(v) if v > 2000 else "{:,.0f} m³".format(round(v / 10) * 10), 5.0, 1, "l", STORE) + 2, y0 + 5, n); text(x + 3, y0 + 12.5, share, 5.0, 1, "l", STORE)
    else:
        text(x - 3, y0 + 5, n, 3.5, 0, "r"); text(x - 3, y0 + 12.5, share, 5.0, 1, "r", STORE); text(x - 6 - FT[0].text_length(n, 3.5 / CAP * MM) / MM, y0 + 5, th(v), 5.0, 1, "r", STORE)
p, q = F(107, BED + 1.16), F(142, BED + 1.16)
poly([p, q], None, STORE, .3, False, "[4 3] 0")
text(F(120, 0)[0], F(120, BED + 1.16)[1] - 2, "flood 2016")

# ---------------------------------------------------------------- the year in 3D: two columns a month, into the stores above, out of them below, all cubes at one scale
ORD = (11, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
C3, S3 = math.cos(math.pi / 6), .5
FED = [RIV["f_stream"][m] + RIV["f_store"][m] + RIV["f_town"][m] for m in range(12)]
KC = 12.1 / max(FED) ** (1 / 3)                                    # mm of side for a cube of 1 m3
YI, YB, YO = 340.5, 342.6, 358.2                                   # foot of the cubes above, top of the store bar, top of the cubes below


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


num = lambda v: "{:,.0f}".format(round(v / 100) * 100)
TOPS = {"Pavings and quays": rgb("E3D8C3"), "Roads": rgb("8E8F8A"), "Buildings": rgb("DDB98F"), "Canopies": WHITE}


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


CROP_ = rgb("A9B884")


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


# greenhouses: two of 14 x 17.7 m in masterplan 125 = about 500 m2, 1,000 l per m2 a year (Nederhoff and Stanghellini 2010, p. 56), spread over the months like the reference evaporation of Bergama (TAGEM/DSI 2017)
ETO = [34, 42, 71, 101, 152, 190, 218, 197, 136, 84, 41, 30]
GHW = [500 * v / sum(ETO) for v in ETO]
ten = lambda v: "%d" % (round(v / 10) * 10)

# m3 a year of crop water met by rain held in the soil: fields_month_m3.json, FAO-56 daily balance, 34-year mean
RAINF = [310, 404, 679, 8721, 22086, 4231, 0, 1044, 2160, 11491, 418, 286]
for x, k in zip(X, KEYS):                                          # the seasons as drawings, same scale and colours as the months
    x0, M = x - 122, SEA[k]
    tot = lambda *q: sum(RIV[n][m] for n in q for m in M)
    v = tot("fill", "f_stream")
    y = cube(x0 + 13, 64, v) - 2
    text(x0 + 13, y, num(v), 3.5, 1, "c")
    v = tot("rain")
    y = rainset(x0 + 47, 64, v) - 2
    text(x0 + 47, y, num(v), 3.5, 1, "c")
    poly([(x0, 65.6), (x0 + 64, 65.6), (x0 + 64, 71.4), (x0, 71.4)], STORE)
    text(x0 + 2, 70.2, "stores", 3.5, 1, "l", WHITE)
    runs = []
    for cx, v, f, n in ((x0 + 8, tot("r_store"), STREAM, "Selinos"), (x0 + 28, tot("f_stream", "f_store"), STORE, "croplands"), (x0 + 53, tot("f_town"), WHITE, "town")):
        if v < 50 and n == "croplands":
            v = sum(RAINF[m] for m in M)
            y = rainfed(cx, 78, v)
        elif v < 50:
            continue
        else:
            a = KC * v ** (1 / 3)
            y = crops(cx, 78, v) if n == "croplands" else cube(cx, 78 + 2 * a, v, ((1, f),)) + 2 * a
            if f != WHITE:
                runs.append(([(cx, 71.3), (cx, 78 + a * .5)], True))
        text(cx, y + 5.2, num(v), 3.5, 1, "c")
    if k in ("winter", "spring"):
        text(x0 + 8, glasshouse(x0 + 8, 78) + 5.2, ten(sum(GHW[m] for m in M)), 3.5, 1, "c")
        runs.append(([(x0 + 8, 71.3), (x0 + 8, 78.4)], True))
    for q in runs:
        pipe(q[0], 2.0, STORE, WHITE)
    if k == "spring":                                              # March and April: the croplands live on rain alone
        v = RAINF[2] + RAINF[3]
        text(x0 + 47, rainfed(x0 + 47, 78, v) + 5.2, num(v), 3.5, 1, "c")
    if k in BACK:                                                  # what the sun takes from the stream, refilled by the stream itself and by the stores
        e, g, h = tot("evap_m3"), tot("r_stream"), tot("r_store")
        assert abs(g + h - e) < 5
        poly([(x0, 101), (x0 + 15 * g / e, 101), (x0 + 15 * g / e, 105), (x0, 105)], STREAM)
        poly([(x0 + 15 * g / e, 101), (x0 + 15, 101), (x0 + 15, 105), (x0 + 15 * g / e, 105)], STORE)
        text(x0 + 7.5, 110.6, "100 %", 3.5, 1, "c")
X0, DX = 66.0, (W - 8 - 66.0) / 12
for n, (m, i) in enumerate(zip(("Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"), ORD)):
    x = X0 + n * DX
    cr, cs = x + 14, x + 43
    v = RIV["fill"][i] + RIV["f_stream"][i]
    if v >= 50:
        text(cr, cube(cr, YI, v) - 2, num(v), 3.5, 1, "c")
    v = RIV["rain"][i]
    text(cs, rainset(cs, YI, v) - 2, num(v), 3.5, 1, "c")
    # the stores: a long box with its water at the end of the month
    b0, b1, lv = x + 1, x + DX - 17, RIV["level_end_of_month"][i] / ALL
    e = b0 + (b1 - b0) * lv
    poly([(b0, YB + 2), (b1, YB + 2), (b1 + 2.5, YB), (b0 + 2.5, YB)], WHITE, STORE, .2)
    poly([(b1, YB + 2), (b1 + 2.5, YB), (b1 + 2.5, YB + 6), (b1, YB + 8)], WHITE, STORE, .2)
    poly([(b0, YB + 2), (b1, YB + 2), (b1, YB + 8), (b0, YB + 8)], WHITE, STORE, .2)
    poly([(b0, YB + 2), (e, YB + 2), (e, YB + 8), (b0, YB + 8)], MID)
    poly([(b0, YB + 2), (e, YB + 2), (e + 2.5, YB), (b0 + 2.5, YB)], LIGHT)
    text(b0 + 2 if lv > .4 else e + 2, YB + 6.8, "%.0f %%" % (100 * lv), 3.5, 1, "l", WHITE if lv > .4 else INK)
    text(b1 + 4, YB + 6.8, m, 3.5, 1)
    # out of the stores: an arrow from the bar into every cube it fills; town water stands apart, without an arrow
    own, runs = RIV["f_stream"][i] + RIV["f_store"][i], []
    for cx, v, f in ((x + 10, RIV["r_store"][i], STREAM), (x + 28.5, own, STORE), (x + 48, RIV["f_town"][i], WHITE)):
        if v >= 50:
            a = KC * v ** (1 / 3)
            crops(cx, YO, v) if f == STORE else cube(cx, YO + 2 * a, v, ((1, f),))
            if f != WHITE:
                runs.append(([(x + 4, YB + 8), (x + 4, YB + 10.6), (cx, YB + 10.6), (cx, YO + a * .5)], True))
            text(cx, YO + 2 * a + 5.2, num(v), 3.5, 1, "c")
    if RIV["r_store"][i] < 50:                                     # November to May: the greenhouses drink from the stores
        text(x + 10, glasshouse(x + 10, YO) + 5.2, ten(GHW[i]), 3.5, 1, "c")
        runs.insert(0, ([(x + 4, YB + 8), (x + 4, YB + 10.6), (x + 10, YB + 10.6), (x + 10, YO + .4)], True))
    if own < 50:
        text(x + 28.5, rainfed(x + 28.5, YO, RAINF[i]) + 5.2, num(RAINF[i]), 3.5, 1, "c")
    if runs:                                                       # one pipe out of the filled end of the bar, branching
        pipe(*runs[0][:1], 2.0, STORE, WHITE, True, runs[1:])
text(8, 321, "Into the stores", 3.5, 1)
for f, px_, py_, t in ((STREAM, 8, 328, "Selinos"), (STREAM, 8, 370, "Selinos"), (STORE, 34, 370, "croplands"), (WHITE, 8, 376.5, "town"), (ENR, 34, 376.5, "rain alone"), (mixc(ENR, WHITE, .6), 8, 383, "greenhouses")):
    poly([(px_, py_ - 3.4), (px_ + 3.4, py_ - 3.4), (px_ + 3.4, py_), (px_, py_)], f, GREY, .2)
    text(px_ + 5, py_, t)
text(34, 328, "rain on:")
for (k, f), (px_, py_), t in zip(TOPS.items(), ((8, 336.5), (34, 336.5), (8, 342.5), (34, 342.5)), ("pavings", "roads", "roofs", "canopies")):
    poly([(px_, py_ - 3.4), (px_ + 3.4, py_ - 3.4), (px_ + 3.4, py_), (px_, py_)], f, GREY, .2)
    text(px_ + 5, py_, t)
text(8, YB + 7, "Stores", 5.0, 1, "l", STORE); text(32, YB + 7, "how full")
text(8, 363, "Out of the stores", 3.5, 1)
text(8, 391.4, "100 %: evaporation of Selinos refilled. Bed assumed watertight.")
text(W - 8, 391.4, "Amounts in m³. Boxes below the section: what each store holds. Stores and pipes are proposed, amounts provisional.", 3.5, 0, "r")
os.makedirs(OUT, exist_ok=True)
doc.save(os.path.join(OUT, "water_merge_v12.pdf"), deflate=True, garbage=4)
px = pg.get_pixmap(dpi=130)
Image.frombytes("RGB", (px.width, px.height), px.samples).save(os.path.join(OUT, "water_merge_v12.jpg"), quality=90)
print("RESULT ok")
