# -*- coding: utf-8 -*-
"""bergama_water_seasonblocks_v1.py (25 Dec 2026): concept sheet A0-2, box "Water balance" (801 x 393 mm), draft B2 = one place four times.
Winter, spring, summer, autumn: the same block, the store below it open and filled to the real level at the end of a month.
python bergama_water_seasonblocks_v1.py [--pics DIR] [--out DIR]     writes water_blocks_b2.pdf + water_blocks_b2.jpg (130 dpi); works when it ends with "RESULT ok".
Pictures: renders of bergama_water_seasonblocks_scene_v1.py (winter.png ... crop_autumn.png). Needs PyMuPDF, numpy, Pillow."""
import io, os, random, sys
import numpy as np
import pymupdf as fitz
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
opt = lambda k: os.path.abspath(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else os.path.join(HERE, "out")
OUT, PICS = opt("--out"), opt("--pics")
PRE = "t_" if "--test" in sys.argv else ""
W, H, MM, CAP = 801.0, 393.0, 72 / 25.4, 0.716
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, GREY, STREAM, SLINE, STORE, WHITE = rgb("171614"), rgb("7B7C79"), rgb("A9C3CF"), rgb("7D9AA7"), rgb("4F6B78"), (1, 1, 1)
FONT = {}
for b, names in ((0, ("LiberationSans-Regular.ttf", "arial.ttf")), (1, ("LiberationSans-Bold.ttf", "arialbd.ttf"))):
    FONT[b] = next(os.path.join(d, n) for n in names for d in ("/usr/share/fonts/truetype/liberation", r"C:\Windows\Fonts") if os.path.isfile(os.path.join(d, n)))
FT = {b: fitz.Font(fontfile=p) for b, p in FONT.items()}
doc = fitz.open()
pg = doc.new_page(width=W * MM, height=H * MM)
rnd = random.Random(3)
ISO = 0.57735


def poly(p, f=None, l=None, mm=0.13, close=True):
    sh = pg.new_shape()
    sh.draw_polyline([(x * MM, y * MM) for x, y in p])
    sh.finish(fill=f, color=l, width=mm * MM if l else 0, closePath=close, lineJoin=0, lineCap=0)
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


SC = 186 / 1464                                    # mm of paper per pixel of a render (block of 24 m = 186 mm wide)
X = (101, 301, 500, 700)
A = 238.0                                          # lowest corner of the blocks
SIDE = A - 93 * ISO                                # lowest point of their side corners
C = 337.0                                          # lowest corner of the fields


def block(name, x, y):
    q = Image.open(os.path.join(PICS, PRE + name + ".png")).convert("RGBA")
    s = SC * (2 if PRE else 1)
    x0, y0, x1, y1 = q.getchannel("A").point(lambda v: 255 if v > 100 else 0).getbbox()
    buf = io.BytesIO()
    q.crop((x0, y0, x1, y1)).save(buf, "PNG")
    m = q.width / 2
    pg.insert_image(fitz.Rect((x + (x0 - m) * s) * MM, (y - (y1 - y0) * s) * MM, (x + (x1 - m) * s) * MM, y * MM), stream=buf.getvalue())


# ---------------------------------------------------------------- rain, behind everything
for x, n in zip(X, (190, 90, 0, 90)):
    for _ in range(n):
        dx = rnd.uniform(-90, 90)
        y = rnd.uniform(46, 72 + abs(dx) * ISO)
        poly([(x + dx, y), (x + dx, y + rnd.uniform(4, 9))], None, STREAM, 0.3, False)

# ---------------------------------------------------------------- the pipe that links the stores, and the pipes to the fields
V = 11.0                                           # the pipe runs parallel below the blocks
pts = [(X[0] - 100, A + V - 100 * ISO)]
for x, x1 in zip(X, X[1:] + (X[3] + 200,)):
    pts += [(x, A + V), ((x + x1) / 2, A + V - (x1 - x) / 2 * ISO)]
pts[-1] = (800, A + V - 100 * ISO)
pipe([(X[0], A - 1)] + pts[1:-1] + [(X[3], A - 1)], 1.8, head=False)
for x in X[1:3]:
    pipe([(x, A - 1), (x, A + V)], 1.8, head=False)

# ---------------------------------------------------------------- the fields in summer: three sources, width = share
S = X[2]
YS = 354.0
pipe([(-2, YS), (S - 12, YS), (S - 12, C - 26)], 45 * .16, STREAM)
pipe([(803, YS), (S + 52, YS), (S + 52, C - 8)], 46 * .16, WHITE, GREY)
pipe([(S, A + V), (S, C - 62.5)], 9 * .16 + .4)
for n, x in zip(("winter", "spring", "summer", "autumn"), X):
    block("crop_" + n, x, C)
    block(n, x, A)

# ---------------------------------------------------------------- stream to store in the wet seasons, store to stream in summer
for x, up in zip(X, (0, 0, 1, 0)):
    x += 46
    a, b = A - 70.5, A - 44
    if up:
        pipe([(x, b + 5), (x, a)], 1.8, STORE, WHITE)
    else:
        pipe([(x, a - 5), (x, b)], 1.8, STREAM, SLINE)

# ---------------------------------------------------------------- words
for x, a, b, n, m, f in zip(X, ("Winter", "Spring", "Summer", "Autumn"),
                            ("40 cm deep, walk above", "15 cm, sit by the water", "15 cm, play in the bed", "15 cm, meet under the canopies"),
                            ("8,600 m³", "9,500 m³", "28,100 m³", "5,200 m³"),
                            ("stream to stores", "stream to stores", "stores to stream, June to October", "stream to stores"),
                            ("cotton rests", "cotton is sown", "cotton is watered", "cotton is picked")):
    text(x, 14, a, 5.0, 1)
    text(x, 21, b)
    dx = 5
    text(x + dx, A + V + 9, n, 5.0, 1, "l", STORE)
    text(x + dx, A + V + 15.5, m, 3.5, 0, "l")
    text(x - 62, C - 24, f, 3.5, 0, "l")
text(12, YS - 7, "45 %", 5.0, 1, "l")
text(29.5, YS - 7, "stream", 3.5, 0, "l")
text(789, YS - 7, "46 %", 5.0, 1, "r")
text(771, YS - 7, "treated town water", 3.5, 0, "r")
text(S - 5, A + V + 9, "9 %", 5.0, 1, "r")
text(S - 5, A + V + 15.5, "stores", 3.5, 0, "r")
text(12, C - 70, "Croplands", 5.0, 1, "l")
text(12, 381, "74,400 m³", 8.1, 1, "l", STORE)
text(70, 381, "in all stores together", 3.5, 0, "l")

os.makedirs(OUT, exist_ok=True)
doc.save(os.path.join(OUT, "water_blocks_b2.pdf"), deflate=True, garbage=4)
px = pg.get_pixmap(dpi=130)
Image.frombytes("RGB", (px.width, px.height), px.samples).save(os.path.join(OUT, "water_blocks_b2.jpg"), quality=90)
print("RESULT ok", round(pg.rect.width / MM), round(pg.rect.height / MM))
