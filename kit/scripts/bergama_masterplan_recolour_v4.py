# -*- coding: utf-8 -*-
"""Bergama MASTERPLAN RECOLOUR v4 (24 Dec 2026): a COPY of Aras's masterplan SVG in the pens of the Final Review boards.

Aras 23 Dec 12:25-12:37 UTC: the colours come from his reference board, one fixed colour per element on every sheet, and
"Recolour a copy" of the masterplan. ONLY COLOURS CHANGE: every shape, layer, line width and position stays as he drew it.

v2 (Aras's pins of 23 Dec, 15:23-15:25 UTC):
- "lost the texture of the river": a picture is no longer flattened. It moves as a whole to its element's colour, and every
  light and dark step he drew stays at full strength. Gradients, lawn shades, timber, courts and farm plots likewise.
- the reeds and water plants keep their v1 colours ("the reed beds are more noticable which is always welcome").
- the five existing parks he pinned ("not our designs so they should be something more muted") get one pen of their own,
  lawn and trees; outlines in kit/Data/existing_parks_v1.json.

v3 (Aras 24 Dec, 11:48 and 11:52 UTC): "heritage to same colour with masterplan": the heritage layers keep the red he drew them in.

v4 (Aras 24 Dec, 22:09-22:28 UTC: new masterplan layers124, "the colour changes ... can you do it here aswell"):
- 124 keeps its colours in a style sheet: they are written onto the shapes first, then recoloured as before.
- each export can be shifted against 123-son (124: 3.20, 2.32 units); the shift is read from the file: the park outlines move along, and the ground, tree and level sign pictures, which
  stood 0.8 to 2.4 m off, are put exactly on the plan.
- Kizil Avlu keeps its courts, columns and inner walls: red parts take the heritage red, grey parts a table grey.
- a linked picture that is not in the SVG is read from --pics; if it is not there it is left out and FLAGged.
- the hub (his picture is squeezed) and, once its outline is in the file, N6 are drawn from kit/Data/masterplan_buildings_v1.json.

Every layer is one element of the colour table (kit/Data/element_pens_v7.json):
  flat    the layer gets the element's fill and line colour (see-through parts stay see-through)
  parts   drawn objects with many small tones (plants, stones, furniture): each piece goes to the nearest of 2 or 3
          table colours of its family, by hue and lightness
  picture the texture keeps its pattern, its average colour becomes the element's colour; the edge pixels of the
          proposed roofs turn black (black outline = proposed)
Run:   py -3 bergama_masterplan_recolour_v4.py [--svg <file>] [--out <file>] [--pics <folder>] [--light 3]
       --light 3 = pictures at 1/3 size, a small file to look at quickly
Works: the log ends "colours outside the table: 0" and "shapes in = shapes out".
"""
import base64, collections, io, json, math, os, re, sys, time
from lxml import etree
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageStat

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


SVG = arg("--svg", os.path.join(ROOT, "Assets", "plan_sources", "plan", "B19_setB_layers124 [Recovered2].svg"))
OUT = arg("--out", os.path.join(ROOT, "output", "masterplan", "B19_setB_layers124_recoloured_v1.svg"))
PICS = arg("--pics", os.path.dirname(os.path.abspath(SVG)))
LIGHT = int(arg("--light", 0))
SHIFT = [0.0, 0.0]                                # this file = 123-son + this, SVG units; read from his road shading picture
ROAD_123 = (2000.8810638, 255.6855145)                  # where that picture (8906 px wide) stands in 123-son
MATRIX_123 = (0.294267, -0.349519, -0.349519, -0.294267, 29777.87779, 32932.214745)      # 123-son -> survey m (MasterplanBase v1.25)
TABLE = json.load(open(arg("--table", os.path.join(HERE, "..", "Data", "element_pens_v7.json")), encoding="utf-8"))
EL = dict((e["key"], e) for e in TABLE["elements"])
ALLOWED = set(c["hex"] for c in TABLE["colours"].values())
XL = "{http://www.w3.org/1999/xlink}href"


def F(k):
    return EL[k]["fill"][0]


def L(k):
    return EL[k]["line"]


WHITE, G1, G2, G3 = "FFFFFF", F("paving"), F("existing"), F("shadow")
DARK = L("edge")
# layer id -> (mode, fill, line, picture base).  The deepest named layer wins.
RULES = {
    "backgroung_topography": ("bands", None, L("contour"), G1),
    "_hardscape": ("flat", G1, DARK, G1),
    "araba_yolu": ("flat", F("road"), DARK, F("road")),
    "hardscape_general_circulation": ("flat", F("deck"), DARK, F("deck")),
    "hrdscape_png": ("flat", G1, DARK, G1),
    "iskele_kenari": ("flat", G1, DARK, G1),
    "ev-yol": ("flat", F("road"), DARK, F("road")),
    "existing_buildings": ("flat", F("existing"), L("existing"), F("existing")),
    "evler": ("flat", G3, DARK, G3),
    "su": ("flat", F("water"), L("water"), F("water")),
    "yosun": ("parts", "green", L("tree"), F("lawn")),
    "bitki2": ("parts", "green", L("tree"), F("lawn")),
    "tas": ("parts", "stone", DARK, G2),
    "kaya": ("parts", "stone", DARK, G2),
    "balik_nilufer": ("parts", "object", DARK, F("lawn")),
    "sazlik": ("parts", "green", L("tree"), F("lawn")),
    "Doldurma_renk": ("flat", G1, DARK, G1),
    "tarihi": ("parts", "heritage", L("heritage"), F("heritage")),
    "tarihi_bina_hardscape": ("flat", G1, DARK, G1),
    "kizil_avlu": ("flat", F("heritage"), L("heritage"), F("heritage")),
    "merdiven": ("flat", WHITE, DARK, G1),
    "kotlar": ("flat", WHITE, L("contour"), WHITE),
    "yesil_alan": ("flat", F("lawn"), L("lawn"), F("lawn")),
    "greenary_outline": ("flat", F("lawn"), L("lawn"), F("lawn")),
    "sitting": ("parts", "seat", DARK, F("deck")),
    "yol_kenari_ustune_gelen_duzeltme_su": ("flat", F("water"), L("water"), F("water")),
    "paths": ("parts", "path", DARK, G1),
    "green_edge_sitting": ("parts", "seat", DARK, F("deck")),
    "bisiklet_yolu": ("flat", F("bike"), L("bike"), F("bike")),
    "yol_kenari_duzeltme": ("flat", F("road"), DARK, F("road")),
    "istinaat": ("flat", WHITE, DARK, WHITE),
    "begum_su_merdiven": ("flat", F("deck"), DARK, F("deck")),
    "su_olucak": ("flat", F("water"), L("water"), F("water")),
    "kopruler": ("flat", G1, DARK, G1),
    "road_crossing": ("flat", WHITE, DARK, G2),
    "teras": ("flat", F("deck"), DARK, F("deck")),
    "assets": ("parts", "object", DARK, F("deck")),
    "sera": ("parts", "glasshouse", L("glass"), F("glass")),
    "agac": ("flat", F("tree"), L("tree"), F("tree")),
    "topo_labels": ("flat", L("text"), L("text"), L("text")),
    "kanopi": ("parts", "canopy", DARK, WHITE),
    "_proposed_buildings": ("parts", "proposed", DARK, F("proposed")),
    "Layer_68": ("flat", F("deck"), DARK, F("deck")),
    "merdivem": ("flat", WHITE, DARK, G1),
}
OUTLINE_MM = EL["proposed"]["mm"]["1:1000"]      # black edge of the proposed roofs, painted on the edge pixels of the roof picture
UNIT_M = 0.4569                                   # one masterplan unit in metres (MasterplanBase v1.25)
DEF_IMG = {"image": "kaya", "image-6": "kaya", "image-7": "kaya", "image-8": "kaya", "image-2": "road_crossing",
           "image-3": "assets", "image-4": "teras", "image-5": "kopruler", "image-9": "kaya"}
PARKS = json.load(open(arg("--parks", os.path.join(HERE, "..", "Data", "existing_parks_v1.json")), encoding="utf-8"))["parks"]
BUILDINGS = json.load(open(arg("--buildings", os.path.join(HERE, "..", "Data", "masterplan_buildings_v1.json")), encoding="utf-8"))
KEEP_V1 = ("bitki2", "yosun", "sazlik", "topo_labels", "kaya", "tas")     # reeds, water plants, stones, labels: as in v1
TONES, GRAD = collections.Counter(), {}
LOG, USED, SKIP = [], collections.Counter(), collections.Counter()


def log(s):
    LOG.append(s)
    print(s, flush=True)


def tag(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else "#"


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def parse(c):
    """colour text -> ((r, g, b), alpha), or None for none / a gradient"""
    c = (c or "").strip()
    m = re.match(r"rgba?\(([^)]+)\)", c)
    if m:
        v = [float(x) for x in m.group(1).split(",")]
        return tuple(int(x) for x in v[:3]), (v[3] if len(v) > 3 else 1.0)
    if c.startswith("#"):
        h = c[1:]
        h = "".join(x * 2 for x in h) if len(h) == 3 else h
        return rgb(h), 1.0
    return None


def hue(c):
    r, g, b = [x / 255.0 for x in c]
    mx, mn = max(r, g, b), min(r, g, b)
    if mx == mn:
        return 0.0, 0.0, mx
    d = mx - mn
    h = ((g - b) / d) % 6 if mx == r else ((b - r) / d + 2 if mx == g else (r - g) / d + 4)
    return h * 60.0, d / mx, mx


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def tone(key, c, mean, gain=1.0):
    """the element's colour with the light or dark step of the drawn colour c (mean = the usual brightness of that layer)"""
    d = (lum(c) - mean) * gain
    TONES[key] += 1
    return "%02X%02X%02X" % tuple(max(0, min(255, int(round(v + d)))) for v in rgb(key))


def part(kind, c):
    """nearest table colour of the family, for one small piece of a drawn object"""
    h, s, _ = hue(c)
    y = lum(c)
    green, blue = 55 <= h <= 170 and s > 0.10, 175 <= h <= 260 and s > 0.05
    if kind == "green":
        return F("tree") if y < 150 else F("lawn")
    if kind == "heritage":                            # red parts red, pale parts a lighter step, grey courts and columns grey
        if (h <= 25 or h >= 340) and s > 0.12:
            return F("heritage") if y < 190 else tone(F("heritage"), c, 160)
        return G1 if y > 200 else (G2 if y > 170 else G3)
    if kind == "stone":
        return DARK if y < 95 else (G3 if y < 150 else G2)
    if kind == "glasshouse":                          # farm plots: a lighter lawn tone, dark plot lines stay dark
        return (F("tree") if y < 150 else tone(F("lawn"), c, 172)) if green else (tone(F("glass"), c, 205) if y > 120 else DARK)
    if kind == "canopy":
        return F("glass") if blue or s > 0.02 else WHITE
    if kind == "seat":
        return F("deck") if s > 0.12 and not green else (G3 if y < 100 else WHITE)
    if kind == "proposed":
        return G3 if y < 90 else (F("deck") if s > 0.10 else WHITE)      # dark footprint under the hub roof = its shadow
    if kind == "path":
        return (F("tree") if y < 150 else F("lawn")) if green else G1
    if green:                                          # courts, play areas, planted boxes
        return tone(F("tree"), c, 128) if y < 150 else tone(F("lawn"), c, 190)
    if 8 <= h <= 50 and s > 0.42 and y > 90:           # his orange and red pieces: the one accent
        return tone(F("bike"), c, 170) if y > 150 else tone(F("marker"), c, 120)
    if 8 <= h <= 50 and s > 0.16:                      # timber: tables, benches, stalls
        return tone(F("deck"), c, 170, 0.8)
    return DARK if y < 110 else (G2 if y < 190 else WHITE)


BANDS = [G1, G2, G3]


def size_of(el):
    """masterplan units per picture pixel (scale of the picture and of the groups around it)"""
    k = 1.0
    for a in [el] + list(el.iterancestors()):
        for m in re.finditer(r"(scale|matrix)\(([^)]+)\)", a.get("transform") or ""):
            v = [float(x) for x in re.split(r"[\s,]+", m.group(2).strip())]
            k *= abs(v[0] * v[-1]) ** 0.5 if m.group(1) == "scale" else abs(v[0] * v[3] - v[1] * v[2]) ** 0.5
    return k


def picture(el, base, edge=False, name=""):
    """texture: average colour = base. v2: every step lighter or darker than the average is kept in full, and a third of his own
    warm and cool shifts too; KEEP_V1 layers as in v1 (steps shortened toward white and the line grey)"""
    head, data = el.get(XL).split(",", 1)
    im = Image.open(io.BytesIO(base64.b64decode(data)))
    if LIGHT and im.width > 60:
        im = im.convert("RGBA").resize((max(1, im.width // LIGHT), max(1, im.height // LIGHT)))
    im = im.convert("RGBA")
    if edge:
        px = max(1, int(round(OUTLINE_MM / UNIT_M / size_of(el) / (LIGHT or 1))))
        solid = ImageOps.expand(im.getchannel("A").point(lambda v: 255 if v > 127 else 0), px + 1, 0)
        inner = solid
        for _ in range(px):
            inner = inner.filter(ImageFilter.MinFilter(3))
        rim = ImageOps.crop(ImageChops.subtract(solid, inner), px + 1)
    a = im.getchannel("A")
    if name not in KEEP_V1 and base != L("text"):
        st = ImageStat.Stat(im.convert("RGB"), a.point(lambda v: 255 if v > 40 else 0))
        m3, b = st.mean, rgb(base)
        ml = lum(m3)
        g = im.convert("L")
        ch3 = im.split()[:3]
        out3 = []
        for q in range(3):
            full = g.point([max(0, min(255, int(round(b[q] + v - ml)))) for v in range(256)])
            own = ch3[q].point([max(0, min(255, int(round(b[q] + v - m3[q])))) for v in range(256)])
            out3.append(Image.blend(full, own, 0.33))
        out = Image.merge("RGBA", out3 + [a])
        if name == "agac":
            mute_parks(out, el)
        if edge:
            out.paste(rgb(L("proposed")) + (255,), (0, 0), rim)
        return store(el, out)
    g = im.convert("L")
    hist = g.histogram(a.point(lambda v: 255 if v > 40 else 0))
    n = sum(hist) or 1
    mean = sum(i * v for i, v in enumerate(hist)) / float(n)
    b = rgb(base)
    lo, hi = rgb(DARK), (255, 255, 255)
    k = 0.6 if base != F("tree") else 0.35
    lut = [[], [], []]
    for v in range(256):
        t = (v - mean) / max(255.0 - mean, 60.0) if v >= mean else (mean - v) / max(mean, 60.0)
        end = hi if v >= mean else lo
        for ch in range(3):
            lut[ch].append(int(round(b[ch] + (end[ch] - b[ch]) * min(1.0, t) * k)))
    if base == L("text"):
        # height labels: dark figures stay dark, their light halo stays white
        lut = [[int(round(b[ch] + (255 - b[ch]) * min(1.0, max(0.0, (v - 96) / 140.0)))) for v in range(256)] for ch in range(3)]
    out = Image.merge("RGBA", [g.point(lut[ch]) for ch in range(3)] + [a])
    if edge:
        out.paste(rgb(L("proposed")) + (255,), (0, 0), rim)
    store(el, out)


def store(el, out):
    f = io.BytesIO()
    out.save(f, "PNG", compress_level=4)
    el.set(XL, "data:image/png;base64," + base64.b64encode(f.getvalue()).decode("ascii"))


def mute_parks(out, el):
    """the trees over the existing parks take the park pen; steps at 60 %"""
    m = re.match(r"translate\(([-\d.]+)[ ,]*([-\d.]*)\)", el.get("transform") or "")
    if not m:
        log("FLAG tree picture placed in another way: trees of the existing parks not muted")
        return
    tx, ty, k = float(m.group(1)), float(m.group(2) or 0), size_of(el) * (LIGHT or 1)
    mean, b = lum(rgb(F("tree"))), rgb(EL["park"]["fill"][1])
    for p in PARKS:
        r = [((x - tx) / k, (y - ty) / k) for x, y in p["ring"]]
        pad = int(6 / k)                                # crowns that hang over the edge
        box = (int(min(x for x, y in r)) - pad, int(min(y for x, y in r)) - pad, int(max(x for x, y in r)) + pad, int(max(y for x, y in r)) + pad)
        ms = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
        loc = [(x - box[0], y - box[1]) for x, y in r]
        ImageDraw.Draw(ms).polygon(loc, fill=255)
        ImageDraw.Draw(ms).line(loc + loc[:1], fill=255, width=pad * 2, joint="curve")
        part_ = out.crop(box)
        g = part_.convert("L")
        new = Image.merge("RGBA", [g.point([max(0, min(255, int(round(c + (v - mean) * 0.6)))) for v in range(256)]) for c in b] + [part_.getchannel("A")])
        out.paste(new, box[:2], ms)


def set_colour(e, key, hexv, alpha):
    e.set(key, "#" + hexv)
    USED[hexv] += 1
    if alpha < 1.0:
        e.set(key + "-opacity", "%.3g" % (alpha * float(e.get(key + "-opacity") or 1)))


def paint(e, rule, name=""):
    mode, kind, line, base = rule
    t = tag(e)
    if t == "image":
        if (e.get(XL) or "").startswith("data:"):
            picture(e, base, kind == "proposed", name)
        return
    f, s = e.get("fill"), e.get("stroke")
    if f and f.startswith("url(#"):
        GRAD[f[5:-1]] = base                           # v2: his gradient stays, its stops are recoloured at the end
    elif f and f != "none":
        p = parse(f)
        c, al = p if p else ((200, 200, 200), 1.0)
        if mode == "flat":
            new = tone(kind, c, 200) if name == "yesil_alan" else kind     # v2: his lawn shades (elevation bands) stay
        elif mode == "bands":
            y = lum(c)
            new = G1 if y > 220 else (G2 if y > 195 else G3)
        else:
            new = part(kind, c)
        set_colour(e, "fill", new, al)
    if s and s != "none":
        p = parse(s)
        if kind == "heritage" and p and 175 <= hue(p[0])[0] <= 260:
            line = DARK                                # his blue-grey dashes round Kizil Avlu are a boundary, not a building
        set_colour(e, "stroke", line, p[1] if p else 1.0)


def inline_styles(root):
    """124: fill and stroke sit in a style sheet; write them onto the shapes, leave line widths, masks and the rest there"""
    n = 0
    for st in root.iter("{*}style"):
        css, order = collections.defaultdict(list), 0
        for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", st.text or ""):
            for k, v in re.findall(r"(?:^|;|\s)(fill|stroke)\s*:\s*([^;]+)", body):
                order += 1
                for q in sel.split(","):
                    css[q.strip().lstrip(".")].append((order, k, v.strip()))
        for e in root.iter("{*}*"):
            hit = sorted(x for q in (e.get("class") or "").split() for x in css.get(q, ()))
            for _, k, v in hit:
                e.set(k, v)
            n += bool(hit)
        st.text = re.sub(r"(?<![\w-])(fill|stroke)\s*:\s*[^;}]+;?", "", st.text or "")
    log("colours taken from the style sheet: %d shapes" % n)


def read_shift(root):
    """how far this export is shifted against 123-son (each Illustrator export can have another artboard)"""
    im = next(e for e in root.iter("{*}image") if e.get("width") == "8906" and not any(tag(a) == "defs" for a in e.iterancestors()))
    x, y = [float(v) for v in re.match(r"translate\(([-\d.]+)[ ,]+([-\d.]+)\)", im.get("transform")).groups()]
    SHIFT[:] = [round(x - ROAD_123[0], 4), round(y - ROAD_123[1], 4)]
    log("shift against 123-son: %.4f, %.4f units%s" % (SHIFT[0], SHIFT[1], " FLAG large" if max(map(abs, SHIFT)) > 50 else ""))
    for p in PARKS:
        p["ring"] = [(a + SHIFT[0], b + SHIFT[1]) for a, b in p["ring"]]


def place(root):
    """the three whole-site pictures exactly on the plan"""
    for i in ("greenary_base", "agac", "topo_labels"):
        g = next((e for e in root.iter("{*}g") if e.get("id") == i), None)
        im = next(g.iter("{*}image"), None) if g is not None else None
        if im is None:
            log("FLAG whole-site picture %s not found" % i)
            continue
        k = re.search(r"scale\(([^)]+)\)", im.get("transform"))
        log("picture %s moved from %s" % (i, im.get("transform")))
        im.set("transform", "translate(%s %s) scale(%s)" % (SHIFT[0], SHIFT[1], k.group(1)))


def linked(root):
    """linked pictures: into the file from --pics, or out of the copy"""
    for im in [e for e in root.iter("{*}image") if not (e.get(XL) or "").startswith("data:")]:
        p = os.path.join(PICS, im.get(XL) or "")
        if os.path.isfile(p):
            im.set(XL, "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode("ascii"))
            log("linked picture put into the file: %s" % os.path.basename(p))
        else:
            im.set("display", "none")
            log("FLAG linked picture missing, left out: %s" % im.get(XL))


def buildings(root):
    """hub and N6 from the Archicad outlines: white roof, black edge; a ramp under the roof is dashed, its arrow points up"""
    a, b, c, d, e, f = MATRIX_123
    det = a * d - b * c
    u = lambda p: ((d * (p[0] - e) - c * (p[1] - f)) / det + SHIFT[0], (-b * (p[0] - e) + a * (p[1] - f)) / det + SHIFT[1])
    ns, n = "{http://www.w3.org/2000/svg}", 0
    top = next(q for q in root.iter("{*}g") if q.get("id") == "_proposed_buildings")
    w = "%.3f" % (OUTLINE_MM / UNIT_M)
    for i, layer in (("hub", "nil"), ("n6", "aras")):
        if i not in BUILDINGS:
            log("FLAG no outline yet for %s" % i)
            continue
        g = next(q for q in top.iter("{*}g") if q.get("id") == layer)
        for old in g.iter("{*}image"):
            old.set("display", "none")
        B, box = BUILDINGS[i], etree.SubElement(g, ns + "g", id=i + "_from_archicad")
        for ring in B["roofs"]:
            etree.SubElement(box, ns + "polygon", points=" ".join("%.3f,%.3f" % u(p) for p in ring), fill="#" + F("proposed"),
                             stroke="#" + L("proposed")).set("stroke-width", w)
        n += 1 + len(B["roofs"])
        if "ramp" in B:
            p, q = [u(v) for v in B["ramp_up"]]
            k = math.hypot(q[0] - p[0], q[1] - p[1])
            x, y = (q[0] - p[0]) / k, (q[1] - p[1]) / k
            head = [(q[0] - 5 * x - 2 * y, q[1] - 5 * y + 2 * x), q, (q[0] - 5 * x + 2 * y, q[1] - 5 * y - 2 * x)]
            for pts, dash in ((B["ramp"] and [u(v) for v in B["ramp"] + B["ramp"][:1]], "2 1.2"), ([p, q], "none"), (head, "none")):
                r = etree.SubElement(box, ns + "polyline", points=" ".join("%.3f,%.3f" % v for v in pts), fill="none", stroke="#" + DARK)
                r.set("stroke-width", "%.3f" % (EL["edge"]["mm"]["1:1000"] / UNIT_M))
                r.set("stroke-dasharray", dash)
                n += 1
        log("%s drawn from its Archicad outline: %d roof pieces" % (i, len(B["roofs"])))
    return n


def main():
    t0 = time.time()
    log("masterplan recolour v4  %s" % time.strftime("%Y-%m-%d %H:%M"))
    log("in  %s (%d B)" % (SVG, os.path.getsize(SVG)))
    root = etree.parse(SVG, etree.XMLParser(huge_tree=True)).getroot()
    n_in = sum(1 for e in root.iter() if isinstance(e.tag, str))
    seen = collections.Counter()
    inline_styles(root)
    read_shift(root)
    place(root)
    linked(root)

    def walk(e, rule, name):
        if not isinstance(e.tag, str) or tag(e) in ("defs", "metadata", "clipPath"):
            return
        i = e.get("id") or ""
        if tag(e) == "g" and i in RULES:
            rule, name = RULES[i], i
        if tag(e) != "svg" and rule:
            paint(e, rule, name)
            seen[name] += 1
        elif tag(e) not in ("svg", "g"):
            SKIP[name or "(no layer)"] += 1
        for c in e:
            walk(c, rule, name)

    walk(root, None, "")
    for e in root.iter("{*}image"):                          # shared pictures in <defs>
        r = DEF_IMG.get(e.get("id") or "")
        if r and any(tag(a) == "defs" for a in e.iterancestors()):
            picture(e, RULES[r][3])
            seen[r] += 1
    ids = dict((e.get("id"), e) for e in root.iter("{*}linearGradient", "{*}radialGradient"))
    for i, base in list(GRAD.items()):                 # stops may sit in a gradient that this one points to
        h = (ids[i].get(XL) or "")[1:] if i in ids else ""
        while h in ids and h not in GRAD:
            GRAD[h] = base
            h = (ids[h].get(XL) or "")[1:]
    for i, base in GRAD.items():
        st = [q for q in ids[i].iter("{*}stop")] if i in ids else []
        cs = [parse(q.get("stop-color"))[0] for q in st if parse(q.get("stop-color"))]
        mean = 187 if base == F("water") else (sum(lum(c) for c in cs) / len(cs) if cs else 0)      # 187 = his main water picture
        for q in st:
            p = parse(q.get("stop-color"))
            if p:
                q.set("stop-color", "#" + tone(base, p[0], mean))
    log("gradients kept and recoloured: %d" % len(GRAD))
    lawn = next(e for e in root.iter("{*}g") if e.get("id") == "yesil_alan")
    pg = etree.Element("{http://www.w3.org/2000/svg}g", id="existing_parks")
    for p in PARKS:
        etree.SubElement(pg, "{http://www.w3.org/2000/svg}polygon", id="existing_park_" + p["id"], fill="#" + F("park"), stroke="#" + L("park"),
                         points=" ".join("%s,%s" % tuple(q) for q in p["ring"])).set("stroke-width", ".35")
        log("existing park %s muted: %s, %d m2" % (p["id"], p["name"], p["area_m2"]))
    lawn.addnext(pg)
    n_in += buildings(root)
    n_in += 1 + len(PARKS)                             # the park shapes and the Archicad outlines are the only ones added
    n_out = sum(1 for e in root.iter() if isinstance(e.tag, str))
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    etree.ElementTree(root).write(OUT, encoding="utf-8", xml_declaration=True)
    for k in RULES:
        log("%-38s %6d pieces" % (k, seen[k]) if seen[k] else "FLAG layer %s not found" % k)
    for k, v in SKIP.items():
        log("FLAG %d pieces left in their old colours: %s" % (v, k))
    tones = sum(v for k, v in USED.items() if k not in ALLOWED)
    log("colours used: %s" % ", ".join("%s %d" % x for x in USED.most_common() if x[0] in ALLOWED))
    log("lighter and darker steps of a table colour: %d pieces, %s" % (tones, ", ".join("%s %d" % x for x in TONES.most_common())))
    bad = {} if tones <= sum(TONES.values()) else {"?": tones}
    log("shapes in %d %s shapes out %d" % (n_in, "=" if n_in == n_out else "FLAG not =", n_out))
    log("colours outside the table: %d %s" % (len(bad), bad or ""))
    log("out %s (%d B), %.0f s" % (OUT, os.path.getsize(OUT), time.time() - t0))
    d = os.path.join(ROOT, "logs")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "masterplan_recolour_v4_%s.txt" % time.strftime("%Y%m%d_%H%M%S")), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
