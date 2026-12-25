# -*- coding: utf-8 -*-
"""bergama_water_merge_v2.py (25 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm): merge of the long cut block (A), the four season blocks (B) and the year of version 18.
python bergama_water_merge_v2.py BLOCK.png SEASONS_DIR OUTDIR      works when it ends with "RESULT ok"
BLOCK.png + .json: bergama_water_longblock_scene_v1.py (AZ 9, EL 22, BASE -11.5, FADE -8, PXH 1250, ORTHO 158); SEASONS_DIR: renders of bergama_water_seasonblocks_scene_v1.py.
Figures: water_river15_v6.json (mean of 12 cases), with the roof and ground floor of N6 v122, provisional. The area of a store on the cut face follows its volume."""
import io, json, math, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = HERE if os.path.isfile(os.path.join(HERE, "bergama_water_story_v17.py")) else "/home/user/bergamaprojectscripts/kit/scripts"
PIC, SEAS, OUT = (os.path.abspath(p) for p in sys.argv[1:4])
RIV = json.load(open(os.path.join(KIT, "..", "Data", "water_river15_v6.json"), encoding="utf-8"))
W, H, MM, CAP = 801.0, 393.0, 72 / 25.4, 0.716
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, GREY, STREAM, SLINE, STORE, WHITE, AIR = rgb("171614"), rgb("7B7C79"), rgb("A9C3CF"), rgb("5C7A86"), rgb("5C7A86"), (1, 1, 1), rgb("EDE8DE")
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


def pipe(p, w=2.0, f=STORE, edge=None, head=True):
    """one pipe of constant width with a small head at its end"""
    p = [np.array(q, float) for q in p]
    u = (p[-1] - p[-2]) / np.linalg.norm(p[-1] - p[-2])
    v, tip, k = np.array([-u[1], u[0]]), p[-1], max(w * 0.95, 2.4)
    q = p[:-1] + [tip - u * k * 1.1] if head else p
    if edge:
        poly(q, None, edge, w + 0.7, False)
    if head:
        poly([tip, tip - u * k * 1.25 + v * k, tip - u * k * 1.25 - v * k], f, edge, 0.35)
    poly(q, None, f, w, False)


# ---------------------------------------------------------------- the four seasons
SC = 108 / 1464
X, A = (130, 328, 526, 724), 114.5
KEYS = ("winter", "spring", "summer", "autumn")
WORD = {"winter": "walk above", "spring": "sit by the water", "summer": "play in the bed", "autumn": "meet under the canopies"}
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
    pipe([(x + 28, c + 3), (x + 28, a)] if k == "summer" else [(x + 28, a - 3), (x + 28, c)], 1.5, STORE if k == "summer" else STREAM, WHITE if k == "summer" else SLINE)
    x0 = x - 122
    text(x0, 60, k.capitalize(), 8.1, 1)
    text(x0, 67.5, WORD[k])
    text(x0, 91, {"winter": "8,400 m³", "spring": "9,400 m³", "summer": "28,100 m³", "autumn": "5,100 m³"}[k], 5.0, 1, "l", STORE)
    text(x0, 97.5, "stores to stream" if k == "summer" else "stream to stores")
    if k == "summer":
        text(x0, 104, "June to October")
    text(x0, 74, "40 cm" if k == "winter" else "15 cm")

# ---------------------------------------------------------------- the long block
J = json.load(open(PIC[:-4] + ".json"))
az, el, S = math.radians(J["az"]), math.radians(J["el"]), 5.08
CX, CY = 401.0, 203.0
R_, U_ = np.array([math.cos(az), math.sin(az), 0]), np.array([-math.sin(az) * math.sin(el), math.cos(az) * math.sin(el), math.cos(el)])
P = lambda x, y, z: (CX + (np.array([x, y, z]) - J["mid"]) @ R_ * S, CY - (np.array([x, y, z]) - J["mid"]) @ U_ * S)
F = lambda x, z: P(x, 0, z)
w_, h_ = J["ortho"] * S, J["ortho"] * S * J["px"][1] / J["px"][0]
for x0, x1, z in ((28, 37, 1), (42, 68, 10), (72, 83, 3), (84, 98, 7)):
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
sh.draw_polyline([fitz.Point(*F(x, z - .36)) * MM for x, z in L] + [fitz.Point(*F(L[-1][0], -11.5)) * MM, fitz.Point(*F(0, -11.5)) * MM])
sh.finish(fill=WHITE, color=None, fill_opacity=.45, closePath=True)
sh.commit()
quad = lambda a, b, z0, z1, f, l=None, m=.2: poly([F(a, z0), F(b, z0), F(b, z1), F(a, z1)], f, l, m)
KA, ZP = 1.9 / 1000, -8.2                                          # m2 on the cut face for one m3; level of the pipe
ST = (("Roads", 28.4, 37.4, 11900), ("Buildings", 41, 69, 13400), ("Pavings", 71.5, 83.0, 32380), ("Canopies", 85.0, 92.6, 1220), ("Quays", 94.0, 101.2, 14500))
top = lambda n: -2.05 if n == "Quays" else -.75
pipe([F(20.5, ZP), F(118, ZP)], 2.2, STORE, None, False)
for n, a, b, v in ST:
    d = v * KA / (b - a) / .9
    z = top(n)
    m = b - .8 if d < 1.9 else (a + b) / 2
    pipe([F(m, z - d), F(m, ZP)], 2.2, STORE, None, False)
for n, a, b, v in ST:
    d = v * KA / (b - a) / .9
    z = top(n)
    quad(a, b, z, z - d, AIR, STORE, .35)
    quad(a, b, z - .1 * d, z - d, STORE)
    big = d > 1.9
    x, y = F(a + .6, z - .1 * d) if big else F(a, z - d)
    c = WHITE if big else INK
    text(x, y + (5.4 if big else 6.6), n, 3.5, 1, "l", c)
    text(x, y + (10.4 if big else 12), "{:,} m³".format(v), 3.5, 0, "l", c)


def clean(x, z):
    a, b = F(x, z)
    poly([(a - 3, b - 3.6), (a + 3, b - 3.6), (a + 3, b + 3.6), (a - 3, b + 3.6)], WHITE, STORE, .4)
    for t in (-1.8, 0, 1.8):
        poly([(a - 3, b + t), (a + 3, b + t)], None, STORE, .35, False)
    return a, b


BED = -3.38
pipe([F(20.5, ZP), F(20.5, -.1)], 2.2, STORE)                          # stores to the croplands
pipe([F(118, ZP), F(118, BED)], 2.2, STORE)                            # stores to the river
pipe([F(126, BED), F(126, -7), F(99.4, -7), F(99.4, top("Quays") - 14500 * KA / 7.2 / .9)], 2.2, STREAM, SLINE)      # river to the stores
pipe([F(134, BED), F(134, -9.7), F(13, -9.7), F(13, -.1)], 2.2, STREAM, SLINE)                                     # stream to the croplands
pipe([F(-3, -3.7), F(5.6, -3.7), F(5.6, -.1)], 2.2, WHITE, GREY)                                                    # treated town water
for x, z in ((13, -5.4), (20.5, -5.4), (118, -6), (126, -5.4)):
    clean(x, z)
for x, z, a, b in ((7, -4.6, "46 %", "town"), (14.2, -7.6, "45 %", "stream"), (21.7, -6.4, "9 %", "stores")):
    p = F(x, z)
    text(p[0], p[1] - .5, a, 5.0, 1); text(p[0], p[1] + 5, b)
p = F(117.2, -5.6); text(p[0], p[1], "Summer", 3.5, 1, "r")
p = F(119.3, -8.75); text(p[0], p[1], "Autumn to spring", 3.5, 1)
p, q = F(107, BED + 1.16), F(142, BED + 1.16)
poly([p, q], None, STORE, .3, False, "[4 3] 0")
text(F(108, 0)[0], F(108, BED + 1.16)[1] - 2, "flood 2016")
text(text(8, 131, "Croplands", 8.1, 1) + 3, 131, "36 ha", 5.0)
p = P(108, 28, BED)
text(p[0], p[1] - 21, "Selinos", 8.1, 1)
text(text(p[0], p[1] - 13, "59,400 m³", 5.0, 1, "l", STORE) + 2, p[1] - 13, "evaporate, July to September")
p = P(41, 28, 9)
text(text(p[0], p[1] - 13, "38,000 m³", 5.0, 1, "l", STORE) + 2, p[1] - 13, "rain")

# ---------------------------------------------------------------- the year: stream above the line, level of the stores below it
ST12 = [1101, 7072, 4507, 3692, 2320, 917, 428, 154, 39, 38, 208, 513]                 # thousand m3, as in version 16
LV = [RIV["level_end_of_month"][i] for i in (11, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)]
YB, K = 361.0, 40 / math.sqrt(7072)
x = 66.0
GAP = (W - 8 - x - sum(max(K * math.sqrt(v), 17) for v in ST12)) / 11
poly([(8, YB), (W - 8, YB)], None, INK, .35, False)
text(8, YB - 11, "Selinos", 5.0, 1); text(8, YB - 5, "thousand m³")
text(8, YB + 11, "Stores", 5.0, 1, "l", STORE); text(8, YB + 17, "end of month")
for m, v, l in zip(("Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"), ST12, LV):
    s = K * math.sqrt(v); b = max(s, 17)
    poly([(x, YB), (x + s, YB), (x + s, YB - s), (x, YB - s)], STREAM)
    text(x, YB - s - 1.8, "{:,}".format(v), 3.5, 1)
    h = 12
    poly([(x, YB + 3), (x + 17, YB + 3), (x + 17, YB + 3 + h), (x, YB + 3 + h)], WHITE, STORE, .3)
    y = YB + 3 + h * (1 - l / RIV["all_tanks_m3"])
    poly([(x, y), (x + 17, y), (x + 17, YB + 3 + h), (x, YB + 3 + h)], STORE)
    text(x, YB + 3 + h + 6, m, 3.5, 1)
    x += b + GAP
text(W - 8, 390, "Stores, pipes and movable sills are proposed. Provisional: rain, building stores and season amounts, until the Research + Education Centre is fixed.", 3.5, 0, "r")
os.makedirs(OUT, exist_ok=True)
doc.save(os.path.join(OUT, "water_merge_v2.pdf"), deflate=True, garbage=4)
px = pg.get_pixmap(dpi=130)
Image.frombytes("RGB", (px.width, px.height), px.samples).save(os.path.join(OUT, "water_merge_v2.jpg"), quality=90)
print("RESULT ok")
