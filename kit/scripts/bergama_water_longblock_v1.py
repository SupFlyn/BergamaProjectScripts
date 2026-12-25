# -*- coding: utf-8 -*-
"""bergama_water_longblock_v1.py (25 Dec 2026): water diagram, alternative A1 (801 x 393 mm): one long cut block, the stores and pipes pulled out below it in the same projection.
python bergama_water_longblock_v1.py BLOCK.png OUTDIR        BLOCK.png + BLOCK.json come from bergama_water_longblock_scene_v1.py
Figures: water_river15_v5.json (mean of 12 cases, m3 a year); stores = sizes proposed. Store depths are drawn at the scale of the block."""
import json, math, os, sys
import numpy as np
import pymupdf as fitz
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = HERE if os.path.isfile(os.path.join(HERE, "bergama_water_story_v17.py")) else "/home/user/bergamaprojectscripts/kit/scripts"
PIC, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path.insert(0, KIT)
src = open(os.path.join(KIT, "bergama_water_story_v17.py"), encoding="utf-8").read()
sys.argv = [os.path.join(KIT, "bergama_water_story_v17.py"), "--out", os.path.join(OUT, "tmp")]
V = {"__file__": sys.argv[0], "__name__": "v17"}
exec(compile(src[:src.rindex("main()")], sys.argv[0], "exec"), V)       # its fonts, pens, text sizes, figures and the four river cuts
os.makedirs(V["OUT"], exist_ok=True)
MM, W, H, RIV = V["MM"], 801.0, 393.0, V["RIV"]
INK, GREY, WATER, WLINE, WHITE = V["INK"], V["GREY"], V["WATER"], V["WLINE"], (1, 1, 1)
for i, k in enumerate(V["DEEP"]):
    V["season"](i, k, V["DEEP"][k])
seasons = V["doc"]
doc = fitz.open()
pg = V["pg"] = doc.new_page(width=W * MM, height=H * MM)                  # from here the tools of v17 draw on this page
text, poly, lines = V["text"], V["poly"], V["lines"]
J = json.load(open(PIC[:-4] + ".json"))
AZ, EL, S = math.radians(J["az"]), math.radians(J["el"]), 5.12          # mm on the sheet for one metre
C, CX, CY = np.array(J["mid"]), 400.0, 160.0
R_, U_ = np.array([math.cos(AZ), math.sin(AZ), 0]), np.array([-math.sin(AZ) * math.sin(EL), math.cos(AZ) * math.sin(EL), math.cos(EL)])


def P(x, y, z):
    v = np.array([x, y, z]) - C
    return CX + v @ R_ * S, CY - v @ U_ * S


STEP = lambda z: 100 + 5.5 * -z / 3.38                                  # where a level meets the steps and the far bank
BANK = lambda z: 140.67 + (z + 3.38) * 1.5
ZT = -24.0                                                             # level of the pulled-out stores
mixc = lambda a, b, t: tuple(p * (1 - t) + q * t for p, q in zip(a, b))
LIGHT, DARK = mixc(WLINE, WATER, 0.55), mixc(WLINE, INK, 0.28)


def tray(x0, x1, y0, y1, d):
    """a store: water with its two front faces, thin walls standing over it"""
    z1 = ZT
    a = lambda z: [P(x0, y0, z), P(x1, y0, z), P(x1, y1, z), P(x0, y1, z)]
    t, w, b = a(z1), a(z1 - 0.35 - 0.05 * d), a(z1 - d)
    poly([w[0], w[1], b[1], b[0]], WLINE)
    poly([w[1], w[2], b[2], b[1]], DARK)
    poly(w, LIGHT)
    for p, q, r, s in ((t[0], t[1], w[1], w[0]), (t[1], t[2], w[2], w[1])):
        poly([p, q, r, s], WHITE, WLINE, 0.18, op=0.6)
    poly(t, None, WLINE, 0.35)


def pipe(pts, w, f, head=True, edge=None):
    V["tube"]([[P(*p) for p in pts]], f, w, heads=(0,) if head else (), edge=edge)


def drop(x, y, z0, z1):
    lines([(P(x, y, z0), P(x, y, z1))], GREY, 0.25, "[1.6 1.6] 0")


num = V["num"]


def soft():
    """the leaves a little paler"""
    import io
    from PIL import Image
    a = np.asarray(Image.open(PIC).convert("RGBA")).astype(float)
    g = (a[..., 1] >= a[..., 0]) & (a[..., 1] > a[..., 2] + 4)
    a[..., :3][g] = a[..., :3][g] * 0.78 + np.array([188, 200, 172]) * 0.22 + 4
    b = io.BytesIO()
    Image.fromarray(a.clip(0, 255).astype("uint8")).save(b, "PNG")
    return b.getvalue()


STORES = (("Roads", 28.4, 34.8, 1, 27, 1, "roads"), ("Building", 41, 69, 1, 27, 3, None), ("Pavings", 71.5, 82.5, 1, 27, 1, "pavings"), ("Canopies", 84, 98, 15, 27, 1, "canopies"), ("Quays", 84, 98, 1, 13, 1, "quays"))
im = fitz.open(PIC)
w_, h_ = J["ortho"] * S, J["ortho"] * S * J["px"][1] / J["px"][0]
# pipes that lie lower or farther back are drawn first
BAND = 5000.0                                                          # m3 a year for one mm of pipe
zs = ZT - 6
s_, o_, t_ = (sum(RIV[k]) for k in ("f_stream", "f_store", "f_town"))
for a, b in ((34.8, 41), (69, 71.5), (82.5, 84)):
    pipe([(a, 14 if b < 80 else 21, ZT - .5), (b, 14 if b < 80 else 21, ZT - .5)], 1.6, WLINE, False)
pipe([(82.5, 6, ZT - .5), (84, 6, ZT - .5)], 1.6, WLINE, False)
for n, x0, x1, y0, y1, d, k in STORES:
    tray(x0, x1, y0, y1, d)
pg.insert_image(fitz.Rect((CX - w_ / 2) * MM, (CY - h_ / 2) * MM, (CX + w_ / 2) * MM, (CY + h_ / 2) * MM), stream=soft())
for n, x0, x1, y0, y1, d, k in STORES:
    for x in (x0, x1):
        if y0 < 5:
            drop(x, y0, 0, ZT)
# the pipes that rise do so on the cut face, in front of the earth
def clean(x, y, z):
    """filter mark: a small barred box on the pipe"""
    a, b = P(x, y, z)
    poly([(a - 3, b - 4), (a + 3, b - 4), (a + 3, b + 4), (a - 3, b + 4)], WHITE, WLINE, 0.35)
    lines([((a - 3, b + t), (a + 3, b + t)) for t in (-2, 0, 2)], WLINE, 0.35)


pipe([(134, 1, -3.4), (134, 1, ZT - 8), (15, 1, ZT - 8), (15, 1, -0.3)], 2.4, WATER, True, WLINE)       # stream straight to the croplands
pipe([(28.4, 1, ZT - .5), (20.5, 1, ZT - .5), (20.5, 1, -0.3)], 2.4, WLINE)                             # stores to the croplands
pipe([(98, 1, ZT - .5), (118, 1, ZT - .5), (118, 1, -3.4)], 2.4, WLINE)                                 # stores to the river, summer
pipe([(126, 3, -3.4), (126, 3, ZT + 5), (92, 3, ZT + 5), (92, 3, ZT - .3)], 2.4, WATER, True, WLINE)      # river to the stores, winter
for x, z in ((15, -17), (20.5, -11), (118, -12), (126, -12)):
    clean(x, 3 if x == 126 else 1, z)
# levels at the cut
for z, a, b, d in ((-2.98, STEP(-2.98), BANK(-2.98), None), (-2.22, STEP(-2.22), BANK(-2.22), "[2 1.4] 0")):
    lines([(P(a, 0, z), P(b, 0, z))], INK if d else WLINE, 0.35, d) if d else lines([(P(a, 0, z), P(b, 0, z))], WLINE, 0.35)
# rain on everything that collects it
for x0, x1, y, z in ((29, 34, 24, 7), (45, 66, 20, 16), (72, 82, 24, 15), (86, 96, 22, 11)):
    for i, x in enumerate(np.arange(x0, x1, 1.7)):
        a, b = P(x, y, z + (i * 7 % 4) * 1.1), P(x, y, z + 3.2 + (i * 7 % 4) * 1.1)
        lines([(a, b)], WLINE, 0.28)


def label(x, y, a, b="", al="l", bold=1):
    text(x, y, a, "drawing_title", bold, al)
    if b:
        text(x, y + 5.6, b, "drawing_label", 0, al)


for n, x0, x1, y0, y1, d, k in STORES:
    x, y = P(x0, y0, ZT - d)
    v = V["HOLD"]["hub"] + V["HOLD"]["begum"] + V["HOLD"]["n6"] if k is None else V["HOLD"][k]
    if n == "Canopies":
        x, y = P(x1, y1, ZT)
        label(x + 3, y + 1, n, num(v, -2))
    else:
        label(x + 1, y + 12.5, "Buildings" if k is None else n, num(v, -2))
T = lambda x, y, z, *a, **k: label(*P(x, y, z), *a, **k)
fld = P(0, 0, 0)
label(12, 30, "Croplands", "36 ha")
label(*(np.array(P(118, 1, -21.6)) + (-4, 0)), "Summer", num(sum(RIV["r_store"])), "r")
label(*(np.array(P(126, 3, -17)) + (4, 0)), "Autumn to spring", num(sum(RIV["fill"])))
x, y = P(20.5, 0, -17)
label(x + 4, y, "Stores", "%.0f %%" % (100 * o_ / (s_ + o_ + t_)))
x, y = P(15, 0, -23)
label(x - 4, y, "Stream", "%.0f %%" % (100 * s_ / (s_ + o_ + t_)), "r")
x, y = P(4, 0, -0.3)
V["tube"]([[(0, y + 52), (x, y + 52), (x, y)]], WHITE, 3.4, heads=(0,), edge=WLINE)
label(8, y + 63, "Town water", "treated, %.0f %%" % (100 * t_ / (s_ + o_ + t_)))
label(*(np.array(P(55, 20, 24)) + (0, -2)), "Rain", num(sum(RIV["rain"])), "c")
text(*P(136.5, 0, -7), "Flood 2016", "drawing_label")
# four river cuts, small
k = 0.44
for i, key in enumerate(V["DEEP"]):
    x0, y0 = 432 + i * 90, 14
    r = fitz.Rect(i * V["PW"] * MM, 38 * MM, (i + 1) * V["PW"] * MM, 108 * MM)
    pg.show_pdf_page(fitz.Rect(x0 * MM, y0 * MM, (x0 + V["PW"] * k) * MM, (y0 + 70 * k) * MM), seasons, 0, clip=r)
    label(x0 + 2, y0 - 2, key.capitalize())
    text(x0 + V["PW"] * k * 0.52, y0 + 37, "%.0f cm" % (V["DEEP"][key] * 100), "drawing_label", 0, "c")
label(W - 10, H - 14, "Stores together " + num(74409, -2), "stores and pipes proposed", "r")
doc.save(os.path.join(OUT, "water_longblock_a1.pdf"), garbage=4, deflate=True)
pg.get_pixmap(dpi=130).save(os.path.join(OUT, "water_longblock_a1.jpg"), jpg_quality=90)
print("RESULT ok")
