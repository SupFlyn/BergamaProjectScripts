# -*- coding: utf-8 -*-
"""bergama_town_analysis_v2.py (29 Dec 2026; v2: shops shown per building type again, use of the buildings in the block, clearly different colours, Aras 29 Dec 01:58 UTC): site analysis drawings in the board colours (Aras 29 Dec, 00:03 UTC: "The map on the left was too dark", "get it to our colour palatte everything over here").
python bergama_town_analysis_v2.py --town PAGE02.pdf --booklet SUBMISSION_SON.pdf --out DIR      works when it ends with "RESULT ok"
What it draws, 801 mm wide: the town map 1:12,500, the building key, the ground bar and the 3D block, one PDF each and all on one sheet.
Every shape and every figure comes unchanged from the group's own vector pages (streetuse_zoom_Page02_What_is_there.pdf; SUBMISSION_SON.pdf, page 3); only colours, line widths, lettering and place change.
Lines and dots from element_pens_v7.json; the areas have an own, stronger set (table C), because the board greys lie too close together here. Needs PyMuPDF."""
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
# own colours of this drawing: buildings without a shop in neutral and cool tones, every shop in orange to brown, greens and water stay green and blue
C = {k: rgb(v) for k, v in {"monument": "6B2328", "sacred": "B5605A", "old": "6E6B63", "block": "9A8688", "low": "BFB39B", "small": "DAC6BA", "civic": "566E7B",
     "monument_s": "3E1A1E", "old_s": "8E4A2C", "block_s": "AD6638", "low_s": "CB8B52", "small_s": "E2BB8C", "civic_s": "5E3420",
     "home": "C4B89E", "mixed": "CB8B52", "shop": "984E2C", "public": "9A8688", "work": "566E7B",
     "wood": "89986A", "orchard": "AAB48E", "grass": "CDD2BA", "farm": "E3D9BC", "bare": "E8E3D8", "plot": "C9B48F", "water": "7A9AA6", "bank": "4F6E7B", "side": "A4A096", "ancient": "DDB9B0"}.items()}
FN = {0: arg("--font", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"), 1: arg("--bold", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")}
FT = {k: fitz.Font(fontfile=v) for k, v in FN.items()}
CAP = .716
W = 801.0

# ------------------------------------------------------------------ the town map: colour and line width (mm on paper) of every layer
SCALE = 12500.0
SRC = 50000.0
K = SRC / SCALE                                                    # the source page is 1:50,000
# buildings in five families, light to dark; a shop on the plot = tan
LAYER = {"ground": (C["bare"], 0), "contours": (mix(C["side"], WHITE, .35), .1), "streets_network": (WHITE, 0), "street_outline": (mix(C["side"], WHITE, .2), .08),
         "water": (mix(C["water"], INK, .08), .3), "heritage_walls": (C["monument"], .25), "building_shadows": (None, 0), "buildings_outline": (GREY, .05),
         "buildings_monument": (C["monument"], 0), "buildings_monument_shops": (C["monument_s"], 0), "buildings_sacred": (C["sacred"], 0),
         "buildings_traditional": (C["old"], 0), "buildings_block": (C["block"], 0), "buildings_regular": (C["low"], 0), "buildings_selfbuilt": (C["small"], 0), "buildings_large": (C["civic"], 0),
         "buildings_traditional_shops": (C["old_s"], 0), "buildings_block_shops": (C["block_s"], 0), "buildings_regular_shops": (C["low_s"], 0), "buildings_selfbuilt_shops": (C["small_s"], 0), "buildings_large_shops": (C["civic_s"], 0),
         "bridges": (INK, .5), "trees_osm": (mix(C["wood"], INK, .25), 0), "site_alan": (INK, .5), "study_area": (INK, .25), "map_frame": (GREY, .18),
         "landcover_farmland": (C["farm"], 0), "landcover_grass": (C["grass"], 0), "landcover_shrub": (C["grass"], 0), "landcover_orchard": (C["orchard"], 0), "landcover_trees": (C["wood"], 0),
         "satellite_bare": (C["bare"], 0), "satellite_grass": (C["grass"], 0), "satellite_trees": (mix(C["wood"], INK, .15), 0), "osm_landuse": (C["bare"], 0), "osm_farm": (C["farm"], 0), "osm_wood": (C["wood"], 0), "osm_green": (C["grass"], 0),
         "osm_cemetery": (C["orchard"], 0), "osm_archaeo": (C["ancient"], 0), "osm_grounds": (mix(C["bare"], C["side"], .25), 0), "osm_parking": (mix(C["bare"], C["side"], .25), 0),
         "osm_sport": (C["orchard"], 0), "osm_park": (C["wood"], 0), "osm_water": (C["water"], 0), "parks": (C["wood"], 0)}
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
        col = lambda m, c=c: fmt(C["water"] if n == "water" and m.group(4) == b"rg" else c) + b" " + m.group(4)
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
    G = {"home": ("D6C08E", "BEA365", "937837", "746544 796B47 746643"), "mixed": ("CC9A52", "BA7F2B", "8B5F25", "704F1F"), "shop": ("BC6F45", "B15426", "853C1C", "693517"),
         "public": ("8C7189", "7E5C79", "61405D", "4A3747"), "work": ("6F6B62", "5F5A50", "474138", "383530"), "sacred": ("8B3A40", "851C2C", "67081C", "4B161C"), "monument": ("4C2528", "46171D", "351217", "270E11")}
    one = {x: (C[k], f) for k, v in G.items() for q, f in zip(v, (-.12, 0, .3, .48)) for x in q.split()}
    one.update({"EFEEE7": (C["bare"], 0), "FBFAF3": (WHITE, 0), "DFDED5": (mix(C["side"], WHITE, .5), 0), "D7D7CD": (mix(C["side"], WHITE, .6), 0), "C4C4B8": (mix(C["side"], WHITE, .4), 0),
           "B0AD9D": (C["side"], 0), "847E75": (mix(C["side"], INK, .3), 0), "949182": (GREY, -.4), "8C9A6A": (C["wood"], 0)})
    if h in one:
        c, f = one[h]
        return mix(c, WHITE, -f) if f < 0 else shade(c, f)
    if H > 330 or (H < 25 and S > .3):
        return shade(C["sacred"], max(0, .55 - V))
    if 125 < H < 230:                                              # water and its bank line
        return mix(C["bank"], C["water"], min(1, max(0, (V - .5) / .15)))
    if 57 <= H <= 125 or S < .16 or (45 < H < 57):                 # crowns, their shade on the ground, small greens
        return mix(mix(C["wood"], INK, .45), C["wood"], min(1, max(0, (V - .3) / .45))) if S >= .16 else mix(CONT, WHITE, min(.7, max(0, V - .5)))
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


# share of the built area and the part of it with a shop: key of the group's page "What is there"
KEY = [("Monuments", "monument", "2 %", "< 1 %"), ("Mosques", "sacred", "1 %", "0 %"), ("Old town", "old", "26 %", "4 %"), ("Apartment blocks", "block", "5 %", "2 %"), ("Planned low-rise", "low", "37 %", "2 %"),
       ("Small irregular", "small", "4 %", "< 1 %"), ("Civic and industry", "civic", "24 %", "3 %")]
BAR = [("Built, streets", 36, C["old"]), ("Bare plots outside", 23, C["farm"]), ("Gardens", 18, C["wood"]), ("Bare plots, working area", 10, C["plot"]), ("Other green", 7, C["grass"]), ("Stream", 6, C["water"]), ("Schools, sport, car parks", 1, C["block"])]
# number of buildings by use: key of the booklet page
USE = [("Homes", "home", 3619), ("Shop below, home above", "mixed", 136), ("Shops, market", "shop", 149), ("Civic", "public", 54), ("Workshops, industry", "work", 24), ("Mosques, heritage", "sacred", 39), ("Ancient remains", "monument", 17)]


def draw_key(s, x, y, w):
    s.text(x, y + 5, "Urban fabric", 5, 1); s.text(x + w, y + 5, "share of the built area in the site frame", 3.5, 0, "r", GREY)
    c = w / 3
    for i, (n, k, p, q) in enumerate(KEY):
        a, b = x + c * (i // 3), y + 11 + 8.5 * (i % 3)
        s.rect(a, b, 6, 5, C[k], GREY)
        if k + "_s" in C:
            s.rect(a + 7, b, 6, 5, C[k + "_s"], GREY)
        e = s.text(a + 16, b + 4.3, p, 3.5, 1); e = s.text(e + 2.5, b + 4.3, n); s.text(e + 4, b + 4.3, "shops " + q, 3.5, 0, "l", C["old_s"])
    a, b = x + 2 * c, y + 11 + 8.5
    s.rect(a, b, 6, 5, None, GREY); s.text(a + 16, b + 4.3, "left: no shop")
    b += 8.5; s.rect(a + 7, b, 6, 5, C["low_s"], GREY); s.text(a + 16, b + 4.3, "right: shop, office or workshop")
    return 35


def draw_use(s, x, y):
    s.text(x, y, "Use of the buildings", 5, 1); s.text(x + 72, y, "number in the block", 3.5, 0, "l", GREY)
    for i, (n, k, m) in enumerate(USE):
        a, b = x + 82 * (i // 4), y + 6 + 8 * (i % 4)
        s.rect(a, b, 6, 5, C[k], GREY); e = s.text(a + 9, b + 4.3, format(m, ","), 3.5, 1); s.text(e + 2.5, b + 4.3, n)


def draw_bar(s, x, y, w):
    s.text(x, y + 5, "Ground of the site frame", 5, 1)
    a = x; tot = sum(p for _, p, _ in BAR)
    for n, p, f in BAR:
        q = w * p / tot; s.rect(a, y + 10, q, 14, f, GREY)
        if p >= 6:
            s.text(a + q / 2, y + 18.8, "%d %%" % p, 3.5, 1, "c", WHITE if sum(f) < 1.4 else INK)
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
    rows = [("a", C["wood"], "Woods, parks"), ("a", C["grass"], "Grass, shrubs"), ("a", C["farm"], "Farmland"), ("a", C["ancient"], "Ancient site"), ("a", C["water"], "Stream"),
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
    draw_key(s, R, 2, w); draw_bar(s, R, 45, w); draw_block(s, R, 92, w); draw_use(s, R, 206); draw_foot(s, R, MH - 47); s.text(322, 161, "Selinos", 3.5, 1)
    return s


all_on_one().save("town_analysis")
print("RESULT ok")
