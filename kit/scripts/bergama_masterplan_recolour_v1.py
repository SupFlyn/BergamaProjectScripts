# -*- coding: utf-8 -*-
"""Bergama MASTERPLAN RECOLOUR v1 (23 Dec 2026): a COPY of Aras's masterplan SVG in the pens of the Final Review boards.

Aras 23 Dec 12:25-12:37 UTC: the colours come from his reference board, one fixed colour per element on every sheet, and
"Recolour a copy" of the masterplan. ONLY COLOURS CHANGE: every shape, layer, line width and position stays as he drew it.

Every layer is one element of the colour table (kit/Data/element_pens_v7.json):
  flat    the layer gets the element's fill and line colour (see-through parts stay see-through)
  parts   drawn objects with many small tones (plants, stones, furniture): each piece goes to the nearest of 2 or 3
          table colours of its family, by hue and lightness
  picture the texture keeps its pattern, its average colour becomes the element's colour; the edge pixels of the
          proposed roofs turn black (black outline = proposed)
Run:   py -3 bergama_masterplan_recolour_v1.py [--svg <file>] [--out <file>] [--light 3]
       --light 3 = pictures at 1/3 size, a small file to look at quickly
Works: the log ends "colours outside the table: 0" and "shapes in = shapes out".
"""
import base64, collections, io, json, os, re, sys, time
from lxml import etree
from PIL import Image, ImageChops, ImageFilter, ImageOps

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


SVG = arg("--svg", os.path.join(ROOT, "Assets", "plan_sources", "plan", "B19_setB_layers123-son.svg"))
OUT = arg("--out", os.path.join(ROOT, "output", "masterplan", "B19_setB_layers123-son_recoloured.svg"))
LIGHT = int(arg("--light", 0))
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
    "tarihi": ("flat", F("existing"), L("existing"), F("existing")),
    "tarihi_bina_hardscape": ("flat", G1, DARK, G1),
    "kizil_avlu": ("flat", F("existing"), L("level"), F("existing")),
    "merdiven": ("flat", WHITE, DARK, G1),
    "kotlar": ("flat", WHITE, L("contour"), WHITE),
    "yesil_alan": ("flat", F("lawn"), L("lawn"), F("lawn")),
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
DEF_IMG = {"image": "kaya", "image-6": "kaya", "image-7": "kaya", "image-8": "kaya", "image-10": "kaya", "image-2": "road_crossing",
           "image-3": "assets", "image-4": "teras", "image-5": "kopruler", "image-9": "kopruler"}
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


def part(kind, c):
    """nearest table colour of the family, for one small piece of a drawn object"""
    h, s, _ = hue(c)
    y = lum(c)
    green, blue = 55 <= h <= 170 and s > 0.10, 175 <= h <= 260 and s > 0.05
    if kind == "green":
        return F("tree") if y < 150 else F("lawn")
    if kind == "stone":
        return DARK if y < 95 else (G3 if y < 150 else G2)
    if kind == "glasshouse":
        return (F("tree") if y < 150 else F("lawn")) if green else (F("glass") if y > 120 else DARK)
    if kind == "canopy":
        return F("glass") if blue or s > 0.02 else WHITE
    if kind == "seat":
        return F("deck") if s > 0.12 and not green else (G3 if y < 100 else WHITE)
    if kind == "proposed":
        return G3 if y < 90 else (F("deck") if s > 0.10 else WHITE)      # dark footprint under the hub roof = its shadow
    if green:
        return F("tree") if y < 150 else F("lawn")
    if kind == "path":
        return G1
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


def picture(el, base, edge=False):
    """texture: same pattern, average colour = base; lighter parts go to white, darker parts to the line grey"""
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
    f = io.BytesIO()
    out.save(f, "PNG")
    el.set(XL, "data:image/png;base64," + base64.b64encode(f.getvalue()).decode("ascii"))


def set_colour(e, key, hexv, alpha):
    e.set(key, "#" + hexv)
    USED[hexv] += 1
    if alpha < 1.0:
        e.set(key + "-opacity", "%.3g" % (alpha * float(e.get(key + "-opacity") or 1)))


def paint(e, rule):
    mode, kind, line, base = rule
    t = tag(e)
    if t == "image":
        if (e.get(XL) or "").startswith("data:"):
            picture(e, base, kind == "proposed")
        return
    f, s = e.get("fill"), e.get("stroke")
    if f and f != "none":
        p = parse(f)
        c, al = p if p else ((200, 200, 200), 1.0)
        if mode == "flat":
            new = kind
        elif mode == "bands":
            y = lum(c)
            new = G1 if y > 220 else (G2 if y > 195 else G3)
        else:
            new = part(kind, c)
        set_colour(e, "fill", new, al)
    if s and s != "none":
        p = parse(s)
        set_colour(e, "stroke", line, p[1] if p else 1.0)


def main():
    t0 = time.time()
    log("masterplan recolour v1  %s" % time.strftime("%Y-%m-%d %H:%M"))
    log("in  %s (%d B)" % (SVG, os.path.getsize(SVG)))
    root = etree.parse(SVG, etree.XMLParser(huge_tree=True)).getroot()
    n_in = sum(1 for e in root.iter() if isinstance(e.tag, str))
    seen = collections.Counter()

    def walk(e, rule, name):
        if not isinstance(e.tag, str) or tag(e) in ("defs", "metadata", "clipPath"):
            return
        i = e.get("id") or ""
        if tag(e) == "g" and i in RULES:
            rule, name = RULES[i], i
        if tag(e) != "svg" and rule:
            paint(e, rule)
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
    n_out = sum(1 for e in root.iter() if isinstance(e.tag, str))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    etree.ElementTree(root).write(OUT, encoding="utf-8", xml_declaration=True)
    for k in RULES:
        log("%-38s %6d pieces" % (k, seen[k]) if seen[k] else "FLAG layer %s not found" % k)
    for k, v in SKIP.items():
        log("FLAG %d pieces left in their old colours: %s" % (v, k))
    bad = dict((k, v) for k, v in USED.items() if k not in ALLOWED)
    log("colours used: %s" % ", ".join("%s %d" % x for x in USED.most_common()))
    log("shapes in %d %s shapes out %d" % (n_in, "=" if n_in == n_out else "FLAG not =", n_out))
    log("colours outside the table: %d %s" % (len(bad), bad or ""))
    log("out %s (%d B), %.0f s" % (OUT, os.path.getsize(OUT), time.time() - t0))
    d = os.path.join(ROOT, "logs")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "masterplan_recolour_v1_%s.txt" % time.strftime("%Y%m%d_%H%M%S")), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
