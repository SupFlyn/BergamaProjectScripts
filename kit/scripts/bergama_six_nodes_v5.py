# -*- coding: utf-8 -*-
"""bergama_six_nodes_v5.py (29 Dec 2026; v5: map v3 with muted colours, only town houses take the area colour, no shadows; v4: map bergama_corridor_map_v2.py, all houses coloured, new area colours; v3: upper map drawn new by bergama_corridor_map_v1.py, blocks N2 to N4 of bergama_node_blocks_v3.py; v2: areas coloured, title and more reading, Aras 29 Dec): the sheet part "Backreadings of each node" on masterplan layers3000, in the board colours.
python bergama_six_nodes_v5.py --town town.pkl --corridor corr.png --data kit/Data --places places_v10.json --blocks DIR --out DIR      works when it ends with "RESULT ok"
places = the 36 names and spots Aras approved on 26 Dec; blocks = n1_neighbourhoods.pdf ... (sheets_in/A0-2).
801 mm wide. Bus lines and shop buildings = Aras's sheet of 14 Dec, unchanged. Needs PyMuPDF and Pillow."""
import io, json, os, sys, warnings
warnings.filterwarnings("ignore")
import fitz
import numpy as np
from scipy import ndimage as nd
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
NODES = [("N1", "Neighbourhoods", "n1_neighbourhoods", (480, 590), "3 bus lines, 4 shop buildings", "Hellenistic embankment, Roman bank wall", "Stops: Kozak Cd, Tekkeboğazı Sk", "Steepest houses, slope 22 to 24 %", "Missing: walking hub, heritage loop"),
         ("N2", "Cultural Heritage", "n2_cultural_heritage", (1190, 745), "3 bus lines, heritage loop, 8 shop buildings", "Roman bridge, Ulu Cami 1398/99", "Stop: Camikebir Cd", "Hillside north, flat old town south", "Hub, buses, loop and shops meet"),
         ("N3", "Bazaar", "n3_bazaar", (1540, 680), "6 bus lines, heritage loop, 34 shop buildings", "Tanneries, arasta of Hacı Hekim 1513", "Stops: İstiklal Meydanı, Tabak Köprüsü", "South bank: 39 of 245 buildings are shops", "Hub, buses, loop and shops meet"),
         ("N4", "Archaeological Site", "n4_archaeological_site", (2290, 690), "4 bus lines, heritage loop, 9 shop buildings", "Kızıl Avlu stands over the Selinos", "Stops: Kızıl Avlu, Üç Kemer Köprüsü", "Monuments among old houses", "Hub, buses, loop and shops meet"),
         ("N5", "Settled Housing", "n5_settled_housing", (3650, 870), "11 bus lines, 14 shop buildings", "The town meets the plain", "Stops: Üç Kemer, Akasya, Cumhuriyet Lisesi", "Planned houses north, older mix south", "Missing: walking hub, heritage loop"),
         ("N6", "Industrial Area", "n6_industrial_area", (4600, 555), "8 bus lines, 6 shop buildings", "Industry, farmland and school meet", "Stops: Bergama Sanayi, İlçe Tarım", "Large sheds of the industrial estate", "Missing: heritage loop")]
SPOT = json.load(open(arg("--spots"))) if arg("--spots") else {"9": (-.058, -.02), "10": (.075, .02), "off": ["12"]}
HALF = 170 / U / 2
import bergama_corridor_map_v3 as CM
COL = CM.COL                                                       # the area colours of the map


def houses(raw, col):
    """the grey houses of a block take the colour of their area, light and shade stay"""
    a = np.asarray(Image.open(io.BytesIO(raw)).convert("RGB")).astype(np.float32); lo, hi = a.min(2), a.max(2); m = (hi - lo < 3) & (lo > 95) & (lo < 226)
    m = nd.binary_opening(m, iterations=2) ; m = nd.binary_dilation(m, iterations=1) & (hi - lo < 4) & (lo > 60) & (lo < 232)
    # a town house has a flat roof of one grey (215); shaded walls of our buildings and shadows on paving have none and stay grey
    L, n = nd.label(m); roof = nd.binary_opening(m & (abs(lo - 215) < 5), iterations=3); q = np.bincount(L.ravel(), roof.ravel(), n + 1); t = np.bincount(L.ravel(), minlength=n + 1); m = ((q > 250) & (q > .12 * t))[L] & m
    c = np.array([int(col[i:i + 2], 16) for i in (0, 2, 4)], np.float32); a[m] = (a[m] / 215 * c).clip(0, 255)
    b = io.BytesIO(); Image.fromarray(a.astype(np.uint8)).save(b, "PNG"); return b.getvalue()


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


Q = W / (X1 - X0); PH = (Y1 - Y0) * Q; TOP = 12.0; GAP = 18.0; CW = (W - 2 * GAP) / 3; BW, CH = 152.0, 146.0
MAPY = TOP + 10; CY = MAPY + PH + 14; H = CY + 2 * CH + 4
s = Sheet(W, H)
s.text(0, 8.6, "Backreadings of each node", 8.1, 1)
CM.draw(s.pg, CM.load(arg("--town"), arg("--corridor"), arg("--data")), 0, MAPY * MM, W * MM)
P = lambda x, y: ((x - X0) * Q, MAPY + (y - Y0) * Q)
for k, name, *_ in NODES:                                          # which stretch of the corridor belongs to which node
    xs = [P(p[3], 0)[0] for p in PLACES if p[1] == k]; a, e = min(xs) - 5, max(xs) + 5
    s.line((a, MAPY - 2), (e, MAPY - 2), 1.6, rgb(COL[k])); s.text((a + e) / 2 if e - a > 60 else a, MAPY - 4.6, k + (" " + name if e - a > 60 else ""), 3.5, 1, "c" if e - a > 60 else "l")
for n, k, name, x, y in PLACES:
    s.dot(*P(x, y), n)
bar = 500 / U * Q; yb = MAPY + PH + 3.5
s.line((W - bar, yb), (W, yb), .8); s.text(W - bar - 3, yb + 1.2, "0", 3.5, 0, "r"); s.text(W - bar / 2, yb + 4.6, "500 m", 3.5, 0, "c")
# north, 49.9 degrees counter-clockwise from up
import math
a = math.radians(49.9); nx, ny = W - bar - 22, yb + 1.5; d = (-math.sin(a), -math.cos(a)); e = (d[1], -d[0])
s.pg.draw_polyline([((nx + d[0] * 5) * MM, (ny + d[1] * 5) * MM), ((nx - d[0] * 4 + e[0] * 2.4) * MM, (ny - d[1] * 4 + e[1] * 2.4) * MM), ((nx - d[0] * 2) * MM, (ny - d[1] * 2) * MM), ((nx - d[0] * 4 - e[0] * 2.4) * MM, (ny - d[1] * 4 - e[1] * 2.4) * MM)], closePath=True, color=None, fill=INK)
s.text(nx + d[0] * 8.5, ny + d[1] * 8.5 + 1.7, "N", 3.5, 1, "c")
for i, (k, name, fn, (cx, cy), meets, story, stops, area, missing) in enumerate(NODES):
    x, y = (i % 3) * (CW + GAP), CY + (i // 3) * CH
    s.pg.draw_rect(fitz.Rect(x * MM, y * MM, (x + CW) * MM, (y + 2.2) * MM), color=None, fill=rgb(COL[k]));
    pg = fitz.open(os.path.join(arg("--blocks"), fn + ".pdf")); info = pg[0].get_image_info(xrefs=True)[0]
    raw = pg.extract_image(info["xref"])["image"]; raw = raw if k == "N6" else houses(raw, COL[k]);   # N6: only our own building in the block, no town house
    pw, ph = info["width"], info["height"]
    # the picture stands on the same line in every cell
    by = y + 116 - BW * ph / pw; r = (x, by, x + BW, y + 116)
    s.pg.insert_image(fitz.Rect(*[v * MM for v in r]), stream=raw)
    for n, kk, nm, px, py in PLACES:
        dx, dy = px - cx, py - cy; key = str(n)
        if key in SPOT.get("off", []) or max(abs(dx), abs(dy)) > HALF or not (SPOT.get("all") or kk == k): continue
        ox, oy = SPOT.get(key, (0, 0))
        s.dot(x + BW * (.5 + (dx - dy) / (4 * HALF) + ox), y + 116 - BW * (SPOT.get(k, .335) - (dx + dy) / (4 * HALF) * .577 - oy), n)
    s.text(x, y + 124, meets, 3.5, 1); s.text(x, y + 130.5, stops, 3.5); s.text(x, y + 137, story, 3.5)
    s.text(x + BW + 5, y + 124, area, 3.5); s.text(x + BW + 5, y + 130.5, missing, 3.5, 1 if missing[0] == "M" else 0)
    w = s.text(x, y + 10.5, k, 5, 1); s.text(x + w + 4, y + 10.5, name, 5)
    lx, ly = x + BW + 8, y + 24
    for n, kk, nm, *_ in PLACES:
        if kk == k:
            s.text(lx + 5.5, ly, str(n), 3.5, 1, "r"); s.text(lx + 8, ly, nm, 3.5); ly += 7.4
bad = [t for t in s.boxes if t[0] < -.01 or t[2] > W + .01 or t[3] > H]
bad += [(p[4], q[4]) for m, p in enumerate(s.boxes) for q in s.boxes[m + 1:] if p[0] < q[2] - .1 and q[0] < p[2] - .1 and p[1] < q[3] - .1 and q[1] < p[3] - .1]
for t in bad: print("FLAG text", t)
s.doc.subset_fonts() if hasattr(s.doc, "subset_fonts") else None
s.doc.save(os.path.join(OUT, "six_nodes_v5.pdf"), garbage=4, deflate=True); s.pg.get_pixmap(dpi=110).save(os.path.join(OUT, "six_nodes_v5.png"))
print("six_nodes %.0f x %.0f mm" % (W, H)); print("RESULT ok" if not bad else "RESULT look at the flags")
