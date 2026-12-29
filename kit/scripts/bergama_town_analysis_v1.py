# -*- coding: utf-8 -*-
"""bergama_town_analysis_v1.py (29 Dec 2026): site analysis drawings in the board colours (Aras 29 Dec, 00:03 UTC: "The map on the left was too dark", "get it to our colour palatte everything over here").
python bergama_town_analysis_v1.py --town PAGE02.pdf --booklet SUBMISSION_SON.pdf --out DIR      works when it ends with "RESULT ok"
What it draws, 801 mm wide: the town map 1:12,500, the building key, the ground bar and the 3D block, one PDF each and all on one sheet.
Every shape and every figure comes unchanged from the group's own vector pages (streetuse_zoom_Page02_What_is_there.pdf; SUBMISSION_SON.pdf, page 3); only colours, line widths, lettering and place change.
Colours only from element_pens_v7.json. Needs PyMuPDF."""
import colorsys, json, os, re, sys, warnings
warnings.filterwarnings("ignore")
import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
OUT = arg("--out", "."); os.makedirs(OUT, exist_ok=True)
PENS = {e["key"]: e for e in json.load(open(arg("--pens", os.path.join(os.path.dirname(HERE), "Data", "element_pens_v7.json")), encoding="utf-8"))["elements"]}
MM = 72 / 25.4
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
F_, L_ = lambda k, n=0: rgb(PENS[k]["fill"][n]), lambda k: rgb(PENS[k]["line"])
mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
INK, GREY, WHITE = F_("cut"), L_("edge"), (1.0, 1.0, 1.0)
WATER, WLINE, TREE, LAWN, PARK = F_("water"), L_("water"), F_("tree"), F_("lawn"), F_("park")
OLD, PLAN, SHOP, MIXED, HER, HERL, CIVIC = F_("shadow"), F_("existing"), F_("marker"), F_("route"), F_("heritage"), L_("heritage"), mix(GREY, WHITE, .15)
CONT = F_("shadow")
FN = {0: arg("--font", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"), 1: arg("--bold", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")}
FT = {k: fitz.Font(fontfile=v) for k, v in FN.items()}
CAP = .716
W = 801.0

# ------------------------------------------------------------------ the town map: colour and line width (mm on paper) of every layer
SCALE = 12500.0
SRC = 50000.0
K = SRC / SCALE                                                    # the source page is 1:50,000
# buildings in five families, light to dark; a shop on the plot = tan
LAYER = {"ground": (mix(PARK, WHITE, .72), 0), "contours": (mix(CONT, WHITE, .35), .1), "streets_network": (WHITE, 0), "street_outline": (mix(CONT, WHITE, .3), .08),
         "water": (mix(WLINE, WATER, .65), .3), "heritage_walls": (HERL, .25), "building_shadows": (None, 0), "buildings_outline": (GREY, .05),
         "buildings_monument": (HER, 0), "buildings_monument_shops": (HER, 0), "buildings_sacred": (HER, 0),
         "buildings_traditional": (OLD, 0), "buildings_block": (mix(OLD, PLAN, .5), 0), "buildings_regular": (PLAN, 0), "buildings_selfbuilt": (mix(PLAN, WHITE, .5), 0),
         "buildings_large": (CIVIC, 0), "buildings_large_shops": (SHOP, 0), "buildings_traditional_shops": (SHOP, 0), "buildings_block_shops": (SHOP, 0),
         "buildings_regular_shops": (SHOP, 0), "buildings_selfbuilt_shops": (SHOP, 0), "bridges": (INK, .5), "trees_osm": (TREE, 0), "site_alan": (INK, .5),
         "study_area": (INK, .25), "map_frame": (GREY, .18),
         "landcover_farmland": (mix(PARK, WHITE, .4), 0), "landcover_grass": (mix(LAWN, WHITE, .62), 0), "landcover_shrub": (mix(LAWN, WHITE, .5), 0),
         "landcover_orchard": (mix(LAWN, WHITE, .25), 0), "landcover_trees": (LAWN, 0), "satellite_bare": (mix(PARK, WHITE, .72), 0), "satellite_grass": (mix(LAWN, WHITE, .5), 0),
         "satellite_trees": (mix(TREE, LAWN, .55), 0), "osm_landuse": (mix(PARK, WHITE, .55), 0), "osm_farm": (mix(PARK, WHITE, .4), 0), "osm_wood": (LAWN, 0), "osm_green": (mix(LAWN, WHITE, .45), 0),
         "osm_cemetery": (mix(LAWN, WHITE, .3), 0), "osm_archaeo": (mix(HER, WHITE, .78), 0), "osm_grounds": (F_("paving"), 0), "osm_parking": (F_("paving"), 0),
         "osm_sport": (mix(LAWN, WHITE, .3), 0), "osm_park": (LAWN, 0), "osm_water": (WATER, 0), "parks": (LAWN, 0)}
DROP = {"building_shadows", "corner_block", "title", "key", "ring", "map_frame"}
fmt = lambda c: ("%.4f %.4f %.4f" % tuple(c)).encode()


def town(path):
    """the vector page with new colours; nothing is moved"""
    doc = fitz.open(path); pg = doc[0]
    names = {("oc%d" % k): v["name"] for k, v in doc.get_ocgs().items()}
    s = pg.read_contents(); unit = float(s.split(None, 1)[0])
    parts = re.split(rb"(/OC /oc\d+ BDC\n)", s); out = [parts[0]]; missing = set()
    for head, body in zip(parts[1::2], parts[2::2]):
        n = names[head.split()[1][1:].decode()]
        if n in DROP:
            tail = body[body.rfind(b"EMC"):]; out += [head, tail]; continue
        if n not in LAYER:
            missing.add(n)
        c, w = LAYER.get(n, (GREY, .1))
        w_ = w * MM / K / unit
        col = lambda m, c=c: fmt(WATER if n == "water" and m.group(4) == b"rg" else c) + b" " + m.group(4)
        body = re.sub(rb"(?<![\w.])([\d.]+) ([\d.]+) ([\d.]+) (rg|RG)\b", col, body)
        body = re.sub(rb"/P\d+ scn", fmt(c) + b" rg", body); body = body.replace(b"/Pattern cs", b"")
        if w:
            body = re.sub(rb"(?<![\w.])([\d.]+) w\b", b"%.5f w" % w_, body)
        out += [head, body]
    doc.update_stream(pg.get_contents()[0], b"".join(out))
    if missing:
        print("FLAG layers without a colour:", missing)
    return doc, unit


# ------------------------------------------------------------------ the 3D block: colour families of the booklet page -> board colours
def shade(top, f):
    return mix(top, INK, f)


def family(h):
    r, g, b = rgb(h); H, S, V = colorsys.rgb_to_hsv(r, g, b); H *= 360
    if h == "FFFFFF":
        return WHITE
    one = {"D6C08E": (PLAN, -.35), "BEA365": (PLAN, .04), "937837": (OLD, .06), "746544": (GREY, 0), "796B47": (GREY, 0), "746643": (GREY, 0),
           "CC9A52": (MIXED, 0), "BA7F2B": (MIXED, .14), "8B5F25": (MIXED, .28), "704F1F": (MIXED, .5),
           "BC6F45": (SHOP, 0), "B15426": (SHOP, .14), "853C1C": (SHOP, .28), "693517": (SHOP, .5),
           "8C7189": (CIVIC, 0), "7E5C79": (CIVIC, .14), "61405D": (CIVIC, .3), "4A3747": (CIVIC, .5),
           "6F6B62": (CIVIC, 0), "5F5A50": (CIVIC, .14), "474138": (CIVIC, .3), "383530": (CIVIC, .5),
           "8B3A40": (HER, 0), "851C2C": (HER, .14), "67081C": (HER, .28), "4B161C": (HER, .5), "4C2528": (HERL, 0), "46171D": (HERL, .1), "351217": (HERL, .3), "270E11": (HERL, .5),
           "EFEEE7": (mix(PARK, WHITE, .72), 0), "FBFAF3": (WHITE, 0), "DFDED5": (mix(CONT, WHITE, .5), 0), "D7D7CD": (mix(CONT, WHITE, .6), 0), "C4C4B8": (mix(CONT, WHITE, .4), 0),
           "B0AD9D": (PLAN, 0), "847E75": (OLD, 0), "949182": (GREY, -.4), "8C9A6A": (LAWN, 0)}
    if h in one:
        c, f = one[h]
        return mix(c, WHITE, -f) if f < 0 else shade(c, f)
    if H > 330 or (H < 25 and S > .3):
        return shade(HER, max(0, .55 - V))
    if 125 < H < 230:                                              # water and its bank line
        return mix(WLINE, WATER, min(1, max(0, (V - .5) / .15)))
    if 57 <= H <= 125 or S < .16 or (45 < H < 57):                 # crowns, their shade on the ground, small greens
        return mix(TREE, LAWN, min(1, max(0, (V - .3) / .45))) if S >= .16 else mix(CONT, WHITE, min(.7, max(0, V - .5)))
    return GREY


DOTS = {}


def block(path):
    doc = fitz.open(path); doc.select([2]); pg = doc[0]
    dr = pg.get_drawings(); fills = ["%02X%02X%02X" % tuple(round(v * 255) for v in g["fill"]) for g in dr]
    gone = [(g["rect"].x0 > 980 and g["rect"].y1 < 290) for g in dr]      # the page's own list of numbers
    for w in pg.get_text("words"):
        x_, y_ = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
        if w[4].isdigit() and 1 <= int(w[4]) <= 12 and x_ < 1110 and 170 < y_ < 640 and not (x_ > 980 and y_ < 290):
            DOTS[int(w[4])] = (x_, y_)
    s = pg.read_contents(); out, n, pos, cur = [], 0, 0, None
    tok = re.compile(rb"(?<![\w.])(?:[\d.]+ ){4}k(?=\s)|(?<=\s)f\*?(?=\s)|BT\s.*?ET(?=\s)", re.S)
    # every fill gets its colour right before it; letters of the page are left out
    last = 0; head = None
    for m in tok.finditer(s):
        t = m.group()
        if t.startswith(b"BT"):
            out.append(s[last:m.start()]); last = m.end()
        elif t.endswith(b"k"):
            out.append(s[last:m.start()]); last = m.end(); head = len(out); out.append(b"")
        else:
            c = fmt(family(fills[n])) + b" rg"; n += 1
            if head is not None and out[head] in (b"", c):
                out[head] = c
            elif head is not None:
                print("FLAG two colours under one colour order"); break
            if gone[n - 1]:
                out.append(s[last:m.start()] + b"n"); last = m.end()
    out.append(s[last:]); assert n == len(fills), (n, len(fills))
    x = pg.get_contents(); doc.update_stream(x[0], b"".join(out))
    for k in x[1:]:
        doc.update_stream(k, b" ")
    return doc


# ------------------------------------------------------------------ the sheet
class Sheet:
    def __init__(s, w, h):
        s.doc = fitz.open(); s.pg = s.doc.new_page(width=w * MM, height=h * MM); s.w, s.h = w, h

    def rect(s, x, y, w, h, f=None, l=None, mm=.1):
        s.pg.draw_rect(fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + h) * MM), color=l, fill=f, width=mm * MM if l else 0)

    def line(s, a, b, c=INK, mm=.18):
        s.pg.draw_line(fitz.Point(a[0] * MM, a[1] * MM), fitz.Point(b[0] * MM, b[1] * MM), color=c, width=mm * MM)

    def text(s, x, y, t, cap=3.5, bold=0, al="l", c=INK):
        fs = cap / CAP * MM; w = FT[bold].text_length(t, fs) / MM
        x0 = x - {"l": 0, "c": w / 2, "r": w}[al]
        s.pg.insert_text((x0 * MM, y * MM), t, fontsize=fs, fontname="Lib%d" % bold, fontfile=FN[bold], color=c)
        return x0 + w

    def dot(s, x, y, r, f, l=None):
        s.pg.draw_circle(fitz.Point(x * MM, y * MM), r * MM, color=l, fill=f, width=.2 * MM if l else 0)

    def north(s, x, y, r=7.0, turn=49.9):                          # north arrow 49.9 degrees to the left
        import math
        d = lambda a, q: fitz.Point((x + q * math.sin(math.radians(a - turn))) * MM, (y - q * math.cos(math.radians(a - turn))) * MM)
        s.pg.draw_polyline([d(0, r), d(150, r), d(180, r * .45), d(210, r)], color=INK, fill=INK, closePath=True, width=.1)
        q = d(0, r + 4); s.text(q.x / MM, q.y / MM + 1.7, "N", 3.5, 1, "c")

    def scale(s, x, y, m, scale):
        L = m * 1000 / scale / 2
        s.rect(x, y, L, 1.6, INK, INK); s.rect(x + L, y, L, 1.6, WHITE, INK)
        s.text(x, y - 1.8, "0"); s.text(x + 2 * L, y - 1.8, "%d m" % m, al="r")

    def save(s, n):
        s.doc.save(os.path.join(OUT, n + ".pdf"), deflate=True, garbage=4)
        z = arg("--dpi", "110"); p = s.pg.get_pixmap(dpi=int(z)); p.save(os.path.join(OUT, n + ".png"))
        print("%s %.0f x %.0f mm" % (n, s.w, s.h))


T, UNIT = town(arg("--town"))
B = block(arg("--booklet"))
FRAME = fitz.Rect(10 * UNIT, 0, 100.956 * UNIT, 0)
PH = T[0].rect.height
fr = fitz.Rect(10 * UNIT, 26.318 * UNIT, 100.956 * UNIT, 104.157 * UNIT)
clip = fitz.Rect(fr.x0, PH - fr.y1, fr.x1, PH - fr.y0)
MW, MH = clip.width / MM * K, clip.height / MM * K


def draw_map(s, x, y):
    s.pg.show_pdf_page(fitz.Rect(x * MM, y * MM, (x + MW) * MM, (y + MH) * MM), T, 0, clip=clip)
    s.rect(x, y, MW, MH, None, INK, .25)


KEY = [("Monuments and mosques", HER, "3 %"), ("Old town", OLD, "26 %"), ("Apartment blocks", mix(OLD, PLAN, .5), "5 %"), ("Planned low-rise", PLAN, "37 %"),
       ("Small irregular", mix(PLAN, WHITE, .5), "4 %"), ("Civic and industry", CIVIC, "24 %")]
BAR = [("Built, streets", 36, OLD), ("Bare plots outside", 23, F_("paving")), ("Gardens", 18, LAWN), ("Bare plots, working area", 10, PLAN), ("Other green", 7, mix(LAWN, WHITE, .5)), ("Stream", 6, WATER), ("Schools, sport, car parks", 1, GREY)]


def draw_key(s, x, y, w):
    s.text(x, y + 5, "Urban fabric", 5, 1); s.text(x + w, y + 5, "share of the built area in the site frame", 3.5, 0, "r", GREY)
    c = w / 3
    for i, (n, f, p) in enumerate(KEY):
        a, b = x + c * (i // 2), y + 12 + 9 * (i % 2)
        s.rect(a, b, 6, 5, f, GREY); e = s.text(a + 9, b + 4.3, p, 3.5, 1); s.text(e + 2.5, b + 4.3, n)
    b = y + 30
    s.rect(x, b, 6, 5, SHOP, GREY); s.text(x + 9, b + 4.3, "With a shop, office or workshop on the plot")
    return 35


def draw_bar(s, x, y, w):
    s.text(x, y + 5, "Ground of the site frame", 5, 1)
    a = x; tot = sum(p for _, p, _ in BAR)
    for n, p, f in BAR:
        q = w * p / tot; s.rect(a, y + 10, q, 14, f, GREY)
        if p >= 6:
            s.text(a + q / 2, y + 18.8, "%d %%" % p, 3.5, 1, "c")
        a += q
    a, b = x, y + 30
    for n, p, f in BAR:
        L = FT[0].text_length(n + (" 1 %" if p == 1 else ""), 3.5 / CAP * MM) / MM + 7
        if a + L > x + w:
            a, b = x, b + 7.5
        s.rect(a, b, 4.5, 4, f, GREY); a = s.text(a + 6.5, b + 3.8, n + (" 1 %" if p == 1 else "")) + 7
    return b + 5 - y


NAMES = {1: "Most enclosed, sky view 50 %", 2: "Ulucami Bridge", 3: "Ulu Cami", 4: "Enclosed, sky view 50 %", 5: "Boutique hotel, historic", 6: "Boutique hotel, historic", 7: "Enclosed, sky view 45 %",
         8: "Kızıl Avlu, 19 m high", 9: "Yabets Synagogue", 10: "Üç Kemer Bridge", 11: "Emir Sultan Mosque", 12: "Open, sky view 95 %"}      # as listed on the booklet page
KIND = {**{k: WLINE for k in (1, 4, 7, 12)}, **{k: INK for k in (2, 10)}, **{k: HERL for k in (3, 5, 6, 8, 9, 11)}}


def draw_block(s, x, y, w):
    c = fitz.Rect(55, 150, 1140, 678); h = w * c.height / c.width
    s.pg.show_pdf_page(fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + h) * MM), B, 0, clip=c)
    q = w / c.width
    for k, (a, b) in DOTS.items():
        a, b = x + (a - c.x0) * q, y + (b - c.y0) * q
        s.dot(a, b, 2.9, KIND[k], WHITE); s.text(a, b + 1.25, str(k), 2.6, 1, "c", WHITE)
    for i, k in enumerate(sorted(NAMES)):
        a, b = x + w - 76, y + 4 + 8 * i
        s.dot(a, b, 2.9, KIND[k]); s.text(a, b + 1.25, str(k), 2.6, 1, "c", WHITE); s.text(a + 6, b + 1.7, NAMES[k])
    return h


R = MW + 22
print("numbers found", sorted(DOTS))


def draw_foot(s, x, y):
    """key of the map ground, scale and north"""
    rows = [("a", LAWN, "Woods, parks"), ("a", mix(LAWN, WHITE, .62), "Grass, shrubs"), ("a", mix(PARK, WHITE, .4), "Farmland"), ("a", mix(HER, WHITE, .78), "Ancient site"), ("a", WATER, "Stream"),
            ("f", INK, "Site frame"), ("l", INK, "Study area")]
    s.text(x, y, "Town map", 5, 1); s.text(x + 42, y, "1:12,500", 3.5, 0, "l", GREY)
    for i, (k, f, n) in enumerate(rows):
        a, b = x + 45 * (i % 3), y + 6 + 8 * (i // 3)
        if k == "a":
            s.rect(a, b, 6, 5, f, GREY)
        elif k == "f":
            s.rect(a, b, 6, 5, None, INK, .5)
        else:
            s.line((a, b + 2.5), (a + 6, b + 2.5), INK, .25)
        s.text(a + 9, b + 4.3, n)
    s.scale(x, y + 40, 1000, SCALE); s.north(x + 115, y + 38)


def all_on_one():
    s = Sheet(W, MH); draw_map(s, 0, 0); w = W - R
    draw_key(s, R, 2, w); draw_bar(s, R, 45, w); draw_block(s, R, 92, w); draw_foot(s, R, MH - 47); s.text(322, 161, "Selinos", 3.5, 1)
    return s


all_on_one().save("town_analysis")
print("RESULT ok")
