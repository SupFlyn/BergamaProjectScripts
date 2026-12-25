# -*- coding: utf-8 -*-
"""bergama_water_model_v1.py (25 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm), draft A2 = one long white model, only water has colour.
The stores, pipes and arrows are drawn as lines and areas on the cut face of the render (bergama_water_model_scene_v1.py), so they stay sharp in print.
python bergama_water_model_v1.py [--out DIR]     reads block.png/json and s_SEASON.png in DIR, writes water_longblock_a2.pdf + .jpg; works when it ends with "RESULT ok".
Depth of the stores is drawn 2 times. Needs PyMuPDF, numpy, Pillow."""
import io, json, os, sys
import numpy as np
import pymupdf as fitz
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else os.path.join(HERE, "out")
W, H, MM, CAP = 801.0, 393.0, 72 / 25.4, 0.716
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, GREY, STREAM, STORE, LINE, WHITE, WALL = rgb("171614"), rgb("7B7C79"), rgb("A9C3CF"), rgb("5F7681"), rgb("2F4A57"), (1, 1, 1), rgb("F4F3F0")
FONT = {b: next(os.path.join(d, n) for n in ns for d in ("/usr/share/fonts/truetype/liberation", r"C:\Windows\Fonts") if os.path.isfile(os.path.join(d, n)))
        for b, ns in ((0, ("LiberationSans-Regular.ttf", "arial.ttf")), (1, ("LiberationSans-Bold.ttf", "arialbd.ttf")))}
FT = {b: fitz.Font(fontfile=p) for b, p in FONT.items()}
doc = fitz.open()
pg = doc.new_page(width=W * MM, height=H * MM)


def poly(p, f=None, l=None, mm=0.13, close=True, dash=None):
    sh = pg.new_shape()
    sh.draw_polyline([(x * MM, y * MM) for x, y in p])
    sh.finish(fill=f, color=l, width=mm * MM if l else 0, closePath=close, dashes=dash, lineJoin=1)
    sh.commit()


def text(x, y, s, cap=3.5, bold=0, al="l", col=INK):
    fs = cap / CAP * MM
    w = FT[bold].text_length(s, fs) / MM
    pg.insert_text(((x - {"l": 0, "c": w / 2, "r": w}[al]) * MM, y * MM), s, fontsize=fs, fontname="F%d" % bold, fontfile=FONT[bold], color=col)
    return w


def arrow(p, w=0.7, col=LINE, dash=None, head=True):
    """thin line with a small head at its end"""
    p = [np.array(q, float) for q in p]
    u = (p[-1] - p[-2]) / np.linalg.norm(p[-1] - p[-2])
    v = np.array([-u[1], u[0]])
    poly([*p[:-1], p[-1] - (u * 2.4 if head else 0)], None, col, w, False, dash)
    if head:
        poly([p[-1], p[-1] - u * 3.4 + v * 1.35, p[-1] - u * 3.4 - v * 1.35], col)


def place(name, k, x0, y0):
    """a render on the page, k mm a metre, upper left corner x0, y0; gives back the projection of its scene"""
    j = json.load(open(os.path.join(OUT, name + ".json")))
    pg.insert_image(fitz.Rect(x0 * MM, y0 * MM, (x0 + j["w"] * k) * MM, (y0 + j["h"] * k) * MM), filename=os.path.join(OUT, name + ".png"), keep_proportion=False)
    u, v = np.array(j["u"]), np.array(j["v"])
    P = lambda x, y, z: (x0 + ((x, y, z) @ u - j["mu"] + j["w"] / 2) * k, y0 + (j["h"] / 2 - (x, y, z) @ v + j["mv"]) * k)
    return j, P


J, P = place("block", 4.42, 8.5, 26)
D, BASE, BED, RIVER = J["D"], J["BASE"], J["BED"], J["RIVER"]
F = lambda x, z: P(x, -D, z)                                       # on the cut face
XE = RIVER[-1][0]
# edges of the block
L = [(0, 0), (30, 0), (30, -.1), (37.5, -.1), (37.5, 0), *RIVER]
poly([F(*q) for q in L], None, INK, 0.5, False)
poly([F(0, 0), F(0, BASE), F(XE, BASE), F(XE, RIVER[-1][1])], None, GREY, 0.2, False)
poly([F(XE, BASE), P(XE, D, BASE), P(XE, D, RIVER[-1][1]), F(XE, RIVER[-1][1])], None, GREY, 0.2, False)

# stores: name, from, to, top of the water room, depth in m (drawn 2 times), m3
KD, PIPE = 2.0, -9.3
ST = (("Roads", 30.6, 37.0, -.7, 1, "11,900"), ("Buildings", 43.0, 80.2, -.5, 3, "14,400"), ("Pavings", 82.6, 94.0, -.7, 1, "32,380"), ("Canopies", 96.0, 106.6, -.7, 1, "1,220"), ("Quays", 108.8, 118.0, -.7, 1, "14,500"))
R = lambda a, z0, b, z1, f, l=None, mm=.15: poly([F(a, z0), F(b, z0), F(b, z1), F(a, z1)], f, l, mm)
for n, a, b, z, h, v in ST:
    z1 = z - h * KD
    R(a, z, b, z1, WALL, GREY, .25)
    R(a, z - .1 * h * KD, b, z1, STORE)
    m = {"Buildings": 74, "Roads": b - .7}.get(n, (a + b) / 2)
    arrow([F(m, z1), F(m, PIPE)], .7, STORE, None, False)
poly([F(24, PIPE), F(137, PIPE)], None, STORE, 1.9, False)
# back to the river, on to the croplands: a filter at each end
for x, z, c in ((137, BED, "river"), (24, -.2, "fields")):
    arrow([F(x, PIPE - .22), F(x, z - .15)], 1.9, STORE, None, False)
    q = F(x, z)
    poly([(q[0], q[1] - 3.4), (q[0] - 2.6, q[1] + 1.6), (q[0] + 2.6, q[1] + 1.6)], STORE)
    zf = -6.6
    R(x - 1.1, zf + .7, x + 1.1, zf - .7, WHITE, INK, .35)
    for i in (-.55, 0, .55):
        poly([F(x + i, zf + .5), F(x + i, zf - .5)], None, INK, .25, False)
arrow([F(120, PIPE), F(112, PIPE)], .5, WHITE)
arrow([F(66, PIPE), F(58, PIPE)], .5, WHITE)
arrow([F(124, PIPE), F(132, PIPE)], .5, WHITE)
# the wet months: river water into the quay store
arrow([F(127.5, BED + .1), F(127.5, -6.6), F(113.4, -6.6), F(113.4, -2.9)], 1.2, STREAM)
# treated town water from outside the site
q0, q1 = F(0, -4.2), F(12, -4.2)
u = (np.array(q1) - q0) / np.linalg.norm(np.array(q1) - q0)
poly([tuple(np.array(q0) - u * 13), q1, F(12, -1.0)], None, GREY, 2.3, False)
poly([tuple(np.array(q0) - u * 13), q1, F(12, -1.0)], None, WHITE, 1.7, False)
q = F(12, -.1)
poly([(q[0], q[1] - 2.4), (q[0] - 2.8, q[1] + 3), (q[0] + 2.8, q[1] + 3)], WHITE, GREY, .3)

# rain on every surface that collects it
rng = np.random.default_rng(4)
for x0, x1, z in ((31, 37, 0), (44, 80, 9.5), (84, 94, 8.5), (96, 107, 5), (109, 119, 0)):
    for _ in range(int((x1 - x0) * 1.5)):
        x, y, t = rng.uniform(x0, x1), rng.uniform(-6, 9), rng.uniform(1.5, 10)
        a = P(x, y, z + t)
        poly([a, (a[0], a[1] + 5)], None, rgb("9DB6C2"), .22, False)

# stations of the water: number at the place, one word
def named(x, y, n, s, c=INK, cn=STORE):
    text(x + text(x, y, str(n), 5.0, 1, "l", cn) + 2.2, y, s, 5.0, 1, "l", c)


def station(n, p, s, sub=None, up=26, al="l"):
    x, y = p
    poly([(x, y), (x, y - up)], None, INK, .18, False)
    named(x, y - up - 1.8 - (5.6 if sub else 0), n, s)
    if sub:
        text(x, y - up - 1.8, sub, 3.5, 0, al)


YL = lambda x, y, z: P(x, y, z)
station(1, YL(61, 2, 5.6), "Rain", "roofs, roads, pavings, canopies, quays", 56)
station(6, YL(9, 6, .9), "Croplands", "36 ha", 22)
station(5, YL(142, 8, BED + .4), "Selinos", "winter 40 cm, otherwise 15 cm", 60)
station(2, YL(113, 3, 0), "Collect", None, 74)
for n, a, b, z, h, v in ST:
    z1 = z - h * KD
    if n == "Buildings":
        x, y = F(a + 1, z1 + .5)
        named(x + 1, y - 7, 3, "Store", WHITE, WHITE)
        text(x + 1, y - 1.2, v + " m³", 3.5, 0, "l", WHITE)
    else:
        x, y = F(a, z1)
        text(x, y + 6.4, v, 3.5)
x, y = F(24, PIPE)
named(x + 7, F(25.6, -6.6)[1] + 2.4, 4, "Filter")
x, y = F(139, -6.6)
named(x, y + 2, 4, "Filter")
x, y = F(1, -7.6)
named(x, y, 7, "Town water")
text(x, y + 5.6, "treated", 3.5)
# level of the flood of January 2016, on the cut face
a, b = F(129, BED + 1.16), F(159, BED + 1.16)
poly([a, b], None, LINE, .3, False, "[4 3] 0")
text(F(147, 0)[0], F(147, BED + 1.16)[1] - 1.6, "flood 2016", 3.5)

# the same river in the four seasons
k = 2.52
# (name, river, stores, share of the store drawn full: a sketch, not a calculated level)
for i, (key, lv, st, full) in enumerate((("winter", "40 cm", "stores fill", .6), ("spring", "15 cm", "stores full", .95), ("summer", "15 cm", "stores empty", .35), ("autumn", "15 cm", "stores fill", .3))):
    x0 = 8 + i * 198
    j, Q = place("s_" + key, k, x0, 290)
    G = lambda x, z: Q(x, -j["D"], z)
    poly([G(x, z) for x, z in j["RIVER"]], None, INK, .4, False)
    for z, f, l in ((-.7, WALL, GREY), (-2.9 + 2.2 * full, STORE, None)):
        poly([G(109.4, z), G(118, z), G(118, -2.9), G(109.4, -2.9)], f, l, .25)
    p = [G(127, BED), G(127, -5.0), G(113.7, -5.0), G(113.7, -2.9)]
    if key == "summer":
        arrow([*p[::-1][:-1], (p[0][0], p[0][1] + .3)], 1.0, STORE)
    elif key != "spring":
        arrow(p, 1.0, STREAM)
    text(x0 + 6, 372, key.capitalize(), 5.0, 1)
    text(x0 + 6, 378.5, lv + ", " + st, 3.5)
doc.save(os.path.join(OUT, "water_longblock_a2.pdf"), garbage=4, deflate=True)
pg.get_pixmap(dpi=130).save(os.path.join(OUT, "water_longblock_a2.jpg"), jpg_quality=90)
print("RESULT ok")
