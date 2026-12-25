# -*- coding: utf-8 -*-
"""bergama_water_blocks_v1.py (25 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm), draft B = seven blocks.
Top row, left to right: the wet season, four places collect water, the store of each hangs below it (same plan, depth = volume).
Bottom row, right to left: the dry season, the water is cleaned, runs in the stream and reaches the croplands.
python bergama_water_blocks_v1.py [--out DIR]     writes water_blocks.pdf + water_blocks_130dpi.jpg; works when it ends with "RESULT ok".
Blocks: UE = approved Unreal renders; BL = renders of bergama_water_blocks_scene_v1.py. Needs PyMuPDF, numpy, Pillow, scipy."""
import io, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else os.path.join(HERE, "out")
UE, BL = "/mnt/project-files/final_review_2026-12-23/edge_blocks/renders/final/", os.path.join(HERE, "out", "")
W, H, MM, CAP = 801.0, 393.0, 72 / 25.4, 0.716
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, GREY, STREAM, SLINE = rgb("171614"), rgb("7B7C79"), rgb("A9C3CF"), rgb("7D9AA7")
STORE, STORE2, TOP, WHITE = rgb("4F6B78"), rgb("3E5662"), rgb("7F99A5"), (1, 1, 1)
FONT = {}
for b, names in ((0, ("LiberationSans-Regular.ttf", "arial.ttf")), (1, ("LiberationSans-Bold.ttf", "arialbd.ttf"))):
    FONT[b] = next(os.path.join(d, n) for n in names for d in ("/usr/share/fonts/truetype/liberation", r"C:\Windows\Fonts") if os.path.isfile(os.path.join(d, n)))
FT = {b: fitz.Font(fontfile=p) for b, p in FONT.items()}
doc = fitz.open()
pg = doc.new_page(width=W * MM, height=H * MM)
rnd = random.Random(3)
ISO = 0.57735


def poly(p, f=None, l=None, mm=0.13, close=True, dash=None, join=0):
    sh = pg.new_shape()
    sh.draw_polyline([(x * MM, y * MM) for x, y in p])
    sh.finish(fill=f, color=l, width=mm * MM if l else 0, closePath=close, dashes=dash, lineJoin=join, lineCap=0)
    sh.commit()


def text(x, y, s, cap=3.5, bold=0, al="c", col=INK):
    fs = cap / CAP * MM
    w = FT[bold].text_length(s, fs) / MM
    pg.insert_text(((x - {"l": 0, "c": w / 2, "r": w}[al]) * MM, y * MM), s, fontsize=fs, fontname="F%d" % bold, fontfile=FONT[bold], color=col)


def pipe(p, w=1.8, f=STORE, edge=None, head=True):
    """one pipe of constant width, sharp corners, a small head at its end"""
    p = [np.array(q, float) for q in p]
    u = (p[-1] - p[-2]) / np.linalg.norm(p[-1] - p[-2])
    v, tip = np.array([-u[1], u[0]]), p[-1]
    k = max(w * 0.95, 2.4)
    q = p[:-1] + [tip - u * k * 1.1] if head else p
    if edge:
        poly(q, None, edge, w + 0.7, False)
    if head:
        poly([tip, tip - u * k * 1.25 + v * k, tip - u * k * 1.25 - v * k], f, edge, 0.35)
    poly(q[:-1] + [q[-1] - u * (0.3 if edge and head else 0)] if edge else q, None, f, w, False)


# ---------------------------------------------------------------- the blocks
SC = 186 / 1464                                    # mm of paper per pixel of a render (block of 24 m = 186 mm wide)
A, B = 197.0, 340.0                                # height of the lowest corner of the blocks, top row and bottom row
XT, XB = (101, 301, 500, 700), (201, 401, 600)


def block(path, x, y):
    im = Image.open(path)
    a = np.asarray(im.convert("RGBA")).copy()
    if im.mode == "RGB":                           # white ground of the Unreal picture -> transparent, edge kept soft
        lo = a[..., :3].min(-1)
        g, _ = ndimage.label(lo > 247)
        edge = np.unique(np.r_[g[0], g[-1], g[:, 0], g[:, -1]])
        bg = ndimage.binary_opening(np.isin(g, edge[edge > 0]), iterations=1)
        a[..., 3] = np.where(bg, 0, 255)
        a[:6], a[-6:], a[:, :6], a[:, -6:] = 0, 0, 0, 0
        g, n = ndimage.label(a[..., 3] > 0)        # specks away from the block go
        s = ndimage.sum(np.ones(g.shape), g, range(1, n + 1))
        a[..., 3] = np.where(np.isin(g, 1 + np.flatnonzero(s > 400)), a[..., 3], 0)
    q = Image.fromarray(a)
    x0, y0, x1, y1 = q.getchannel("A").point(lambda v: 255 if v > 100 else 0).getbbox()
    buf = io.BytesIO()
    q.crop((x0, y0, x1, y1)).save(buf, "PNG")
    pg.insert_image(fitz.Rect((x + (x0 - 960) * SC) * MM, (y - (y1 - y0) * SC) * MM, (x + (x1 - 960) * SC) * MM, y * MM), stream=buf.getvalue())


# ---------------------------------------------------------------- rain, behind everything
for x in XT:
    for _ in range(95):
        dx = rnd.uniform(-88, 88)
        y = rnd.uniform(50, 74 + abs(dx) * ISO)
        poly([(x + dx, y), (x + dx, y + rnd.uniform(4, 9))], None, STREAM, 0.3, False)

# ---------------------------------------------------------------- stores: same plan, depth = volume
VOL = (("14,500 m³", 14.5), ("1,200 m³", 1.22), ("44,300 m³", 44.28), ("14,400 m³", 14.409))
R, DROP, D = 40.0, 27.0, 0.55                      # half width of a store, gap below the block, mm of depth per 1,000 m3
C = [(x, A + DROP - R * ISO) for x in XT]          # centre of the top face
for (x, y), (t, v) in zip(C, VOL):
    h = v * D
    for dx, dy in ((-R, 0), (0, R * ISO), (R, 0)):
        poly([(x + dx, y + dy), (x + dx, y + dy - DROP - 6)], None, GREY, 0.25, False, "[2 2] 0")
APEX = [(a + b) / 2 for a, b in zip(XT, XT[1:])]
ym = C[0][1] + 1.2                                 # pipes leave at the side corners
for (x0, _), (x1, _) in zip(C, C[1:]):
    xm = (x0 + x1) / 2
    top = ym - (xm - x0 - R + 1) * ISO
    pipe([(x0 + R - 1, ym), (xm, top), (x1 - R + 1, ym)], head=False)
    pipe([(xm, top), (xm, 217 if xm == APEX[1] else 211 if xm == APEX[0] else 208)])
for (x, y), (t, v) in zip(C, VOL):
    h = v * D
    b = (x, y + R * ISO)
    poly([(x - R, y), b, (b[0], b[1] + h), (x - R, y + h)], STORE, STORE, 0.13)
    poly([(x + R, y), b, (b[0], b[1] + h), (x + R, y + h)], STORE2, STORE2, 0.13)
    poly([(x - R, y), (x, y - R * ISO), (x + R, y), b], TOP, WHITE, 0.35)
    text(x - (5 if v < 2 else 0), b[1] + h + 7, t, 5.0, 1)

# ---------------------------------------------------------------- top row
for n, x in zip((UE + "b1_seating_steps.png", UE + "f1_timber_deck.png", BL + "street.png", BL + "house.png"), XT):
    block(n, x, A)
for x, a, b in zip(XT, ("Quay steps", "Canopies", "Roads and paving", "Buildings"),
                   ("the stream, 40 cm deep", "rain on the canopies", "rain in slot drains", "rain on the roofs")):
    text(x, 33.5, a, 5.0, 1)
    text(x, 40.5, b)

# ---------------------------------------------------------------- bottom row, the three sources of the croplands (width = share)
Y0 = B - 20 - 93 * ISO                             # side corners of the blocks
pipe([(XB[1] - 60, Y0 + 14), (XB[0] + 94, Y0 + 14)], 45 * .2, STREAM)
pipe([(-2, Y0 + 14), (XB[0] - 95, Y0 + 14)], 46 * .2, WHITE, GREY)
pipe([(XB[2] - 60, Y0 + 14), (XB[1] + 95, Y0 + 14)], 45 * .2, STREAM)
for n, x in zip((BL + "fields.png", BL + "summer.png", UE + "e1_reed_bank.png"), XB):
    block(n, x, B)
for x, a, b in zip(XB, ("Croplands", "The stream in summer", "Reed bank"), ("cotton and olives, water from three sources", "15 cm deep", "reeds clean the water")):
    text(x, B + 11, a, 5.0, 1)
    text(x, B + 18, b)
text(12, Y0 + 2, "46 %", 5.0, 1, "l")
text(12, Y0 + 28, "treated", 3.5, 0, "l")
text(12, Y0 + 34, "town water", 3.5, 0, "l")
text(301, Y0 + 28, "45 %", 5.0, 1)
text(301, Y0 + 34, "stream")
text(APEX[0] + 4, 190, "9 %", 5.0, 1, "l")
text(APEX[0] + 4, 196, "stores", 3.5, 0, "l")
text(789, 296, "74,400 m³", 8.1, 1, "r")
text(789, 303.5, "in all stores together", 3.5, 0, "r")


# ---------------------------------------------------------------- the two seasons
def arrow(x0, x1, y, col, s):
    u = 1 if x1 > x0 else -1
    poly([(x0, y), (x1 - 6 * u, y)], None, col, 1.4, False)
    poly([(x1, y), (x1 - 7 * u, y - 3.6), (x1 - 7 * u, y + 3.6)], col)


arrow(12, 789, 19, STORE, 1)
text(12, 13, "Wet season, November to April: the stores fill", 5.0, 1, "l", STORE)
arrow(789, 12, 373, STORE, 1)
text(789, 384, "Dry season, June to October: the stores empty", 5.0, 1, "r", STORE)

os.makedirs(OUT, exist_ok=True)
doc.save(os.path.join(OUT, "water_blocks.pdf"), deflate=True, garbage=4)
px = pg.get_pixmap(dpi=130)
Image.frombytes("RGB", (px.width, px.height), px.samples).save(os.path.join(OUT, "water_blocks_130dpi.jpg"), quality=90)
print("RESULT ok", pg.rect.width / MM, pg.rect.height / MM)
