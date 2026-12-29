# -*- coding: utf-8 -*-
"""bergama_six_nodes_v1.py (29 Dec 2026): the sheet part "Six nodes along the spine" on masterplan layers3000, in the board colours.
python bergama_six_nodes_v1.py --plan PLAN.png --places places_v10.json --blocks DIR --out DIR      works when it ends with "RESULT ok"
PLAN.png = page of master_print_3000_v2.pdf rendered at 1.45; places = the 36 names and spots Aras approved on 26 Dec; blocks = n1_neighbourhoods.pdf ... (sheets_in/A0-2).
801 mm wide. Bus lines and shop buildings = Aras's sheet of 14 Dec, unchanged. Needs PyMuPDF and Pillow."""
import io, json, os, sys, warnings
warnings.filterwarnings("ignore")
import fitz
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
OUT = arg("--out", "."); os.makedirs(OUT, exist_ok=True)
MM, CAP, W = 72 / 25.4, .716, 801.0
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, GREY, WHITE, LINE = rgb("171614"), rgb("7B7C79"), (1, 1, 1), rgb("D7D7D7")
FN = {0: "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 1: "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"}
FT = {k: fitz.Font(fontfile=v) for k, v in FN.items()}
U = 0.45690                                                        # m per masterplan unit
X0, X1, Y0, Y1 = 84.0, 6300.0, 48.0, 1196.0                        # window of the masterplan, plan units
PLACES = [p[:5] for p in json.load(open(arg("--places"), encoding="utf-8"))]
# centre of the block in plan units; ground level in the picture (part of the picture's width); shift of single numbers (same unit)
NODES = [("N1", "Neighbourhoods", "n1_neighbourhoods", (480, 590), "3 bus lines, 4 shop buildings", "Hellenistic embankment, Roman bank wall"),
         ("N2", "Cultural Heritage", "n2_cultural_heritage", (1190, 745), "3 bus lines, heritage loop, 8 shop buildings", "Roman bridge, Ulu Cami 1398/99"),
         ("N3", "Bazaar", "n3_bazaar", (1540, 680), "6 bus lines, heritage loop, 34 shop buildings", "Tanneries, arasta of Hacı Hekim 1513"),
         ("N4", "Archaeological Site", "n4_archaeological_site", (2290, 690), "4 bus lines, heritage loop, 9 shop buildings", "Kızıl Avlu stands over the Selinos"),
         ("N5", "Settled Housing", "n5_settled_housing", (3650, 870), "11 bus lines, 14 shop buildings", "The town meets the plain"),
         ("N6", "Industrial Area", "n6_industrial_area", (4600, 555), "8 bus lines, 6 shop buildings", "Industry, farmland and school meet")]
SPOT = json.load(open(arg("--spots"))) if arg("--spots") else {"9": (-.058, -.02), "off": ["12"]}
HALF = 170 / U / 2


class Sheet:
    def __init__(s, w, h):
        s.doc = fitz.open(); s.pg = s.doc.new_page(width=w * MM, height=h * MM); s.boxes = []
        for k in FN: s.pg.insert_font(fontname="Lib%d" % k, fontfile=FN[k])

    def text(s, x, y, t, cap, b=0, al="l", c=INK, keep=True):
        fs = cap * MM / CAP; w = FT[b].text_length(t, fs) / MM; x -= {"l": 0, "c": w / 2, "r": w}[al]
        s.pg.insert_text((x * MM, y * MM), t, fontname="Lib%d" % b, fontsize=fs, color=c)
        if keep: s.boxes.append((x, y - cap, x + w, y, t))
        return w

    def dot(s, x, y, n):
        s.pg.draw_circle((x * MM, y * MM), 2.9 * MM, color=INK, fill=WHITE, width=.2 * MM); s.text(x, y + 1.25, str(n), 2.5, 1, "c", keep=False)

    def line(s, a, b, w=.25, c=INK): s.pg.draw_line((a[0] * MM, a[1] * MM), (b[0] * MM, b[1] * MM), color=c, width=w * MM)


Q = W / (X1 - X0); PH = (Y1 - Y0) * Q; TOP = 12.0; GAP = 18.0; CW = (W - 2 * GAP) / 3; BW, CH = 152.0, 134.0
MAPY = TOP + 10; CY = MAPY + PH + 14; H = CY + 2 * CH + 4
s = Sheet(W, H)
s.text(0, 8.6, "Six nodes along the spine", 8.1, 1)
im = Image.open(arg("--plan")).convert("RGB"); f = 1.45 * .75
im = im.crop([int(v * f) for v in (X0, Y0, X1, Y1)]); b = io.BytesIO(); im.save(b, "JPEG", quality=93)
s.pg.insert_image(fitz.Rect(0, MAPY * MM, W * MM, (MAPY + PH) * MM), stream=b.getvalue())
P = lambda x, y: ((x - X0) * Q, MAPY + (y - Y0) * Q)
for k, name, *_ in NODES:                                          # which stretch of the corridor belongs to which node
    xs = [P(p[3], 0)[0] for p in PLACES if p[1] == k]; a, e = min(xs) - 5, max(xs) + 5
    s.line((a, MAPY - 2), (e, MAPY - 2), .5); s.text((a + e) / 2 if e - a > 60 else a, MAPY - 4.2, k + (" " + name if e - a > 60 else ""), 3.5, 1, "c" if e - a > 60 else "l")
for n, k, name, x, y in PLACES:
    s.dot(*P(x, y), n)
bar = 500 / U * Q; yb = MAPY + PH + 3.5
s.line((W - bar, yb), (W, yb), .8); s.text(W - bar - 3, yb + 1.2, "0", 3.5, 0, "r"); s.text(W - bar / 2, yb + 4.6, "500 m", 3.5, 0, "c")
# north, 49.9 degrees counter-clockwise from up
import math
a = math.radians(49.9); nx, ny = W - bar - 22, yb + 1.5; d = (-math.sin(a), -math.cos(a)); e = (d[1], -d[0])
s.pg.draw_polyline([((nx + d[0] * 5) * MM, (ny + d[1] * 5) * MM), ((nx - d[0] * 4 + e[0] * 2.4) * MM, (ny - d[1] * 4 + e[1] * 2.4) * MM), ((nx - d[0] * 2) * MM, (ny - d[1] * 2) * MM), ((nx - d[0] * 4 - e[0] * 2.4) * MM, (ny - d[1] * 4 - e[1] * 2.4) * MM)], closePath=True, color=None, fill=INK)
s.text(nx + d[0] * 8.5, ny + d[1] * 8.5 + 1.7, "N", 3.5, 1, "c")
for i, (k, name, fn, (cx, cy), meets, story) in enumerate(NODES):
    x, y = (i % 3) * (CW + GAP), CY + (i // 3) * CH
    s.line((x, y), (x + CW, y), .5); w = s.text(x, y + 8.5, k, 5, 1); s.text(x + w + 4, y + 8.5, name, 5)
    pg = fitz.open(os.path.join(arg("--blocks"), fn + ".pdf")); info = pg[0].get_image_info(xrefs=True)[0]
    raw = pg.extract_image(info["xref"])["image"]; pw, ph = info["width"], info["height"]
    # the picture stands on the same line in every cell
    by = y + 112 - BW * ph / pw; r = (x, by, x + BW, y + 112)
    s.pg.insert_image(fitz.Rect(*[v * MM for v in r]), stream=raw)
    for n, kk, nm, px, py in PLACES:
        dx, dy = px - cx, py - cy; key = str(n)
        if key in SPOT.get("off", []) or max(abs(dx), abs(dy)) > HALF or not (SPOT.get("all") or kk == k): continue
        ox, oy = SPOT.get(key, (0, 0))
        s.dot(x + BW * (.5 + (dx - dy) / (4 * HALF) + ox), y + 112 - BW * (SPOT.get(k, .335) - (dx + dy) / (4 * HALF) * .577 - oy), n)
    s.text(x, y + 120, meets, 3.5, 1); s.text(x, y + 126, story, 3.5, 0, c=GREY)
    lx, ly = x + BW + 8, y + 22
    for n, kk, nm, *_ in PLACES:
        if kk == k:
            s.text(lx + 5.5, ly, str(n), 3.5, 1, "r"); s.text(lx + 8, ly, nm, 3.5); ly += 7.4
bad = [t for t in s.boxes if t[0] < -.01 or t[2] > W + .01 or t[3] > H]
bad += [(p[4], q[4]) for m, p in enumerate(s.boxes) for q in s.boxes[m + 1:] if p[0] < q[2] - .1 and q[0] < p[2] - .1 and p[1] < q[3] - .1 and q[1] < p[3] - .1]
for t in bad: print("FLAG text", t)
s.doc.subset_fonts() if hasattr(s.doc, "subset_fonts") else None
s.doc.save(os.path.join(OUT, "six_nodes.pdf"), garbage=4, deflate=True); s.pg.get_pixmap(dpi=110).save(os.path.join(OUT, "six_nodes.png"))
print("six_nodes %.0f x %.0f mm" % (W, H)); print("RESULT ok" if not bad else "RESULT look at the flags")
