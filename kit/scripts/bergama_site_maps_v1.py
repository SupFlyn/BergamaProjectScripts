# -*- coding: utf-8 -*-
"""bergama_site_maps_v1.py  (23 Dec 2026): the maps of the site analysis sheet A0-1 in the board colours.
What it draws (one PDF per box of board_layout_v2.json, real size, never scaled afterwards):
  urban_fabric, land_use_heritage, public_spaces, walking_crossings (1:7500), corridor_map (1:4000), reading_strips (below it, same length scale).
Where the shapes come from: the group's own booklet SUBMISSION_SON.pdf (pages 6 and 7: every colour there is one class of its legend),
the survey layers basemap_layers.json, and kit/Data (OpenStreetMap extract, plants seen on the 2023 aerial picture, section ends, photo places).
Colours only from element_pens_v7.json, letters only from text_sizes_v1.json.
python bergama_site_maps_v1.py --booklet SUBMISSION_SON.pdf --basemap basemap_layers.json --out DIR
Works when the log ends with "RESULT ok" and names six files. Needs PyMuPDF and numpy."""
import json, os, re, sys, time
import xml.etree.ElementTree as ET
import numpy as np
import fitz

VERSION = "bergama_site_maps_v1"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "Data")
MM = 72 / 25.4
CAP = 0.716                          # Arial: height of a capital / font size
L0, D0 = 2844.97, 529.09             # the analysis frame (site_alan), m
SMALL, BIG = 7500.0, 4000.0
GAP = 9.0                            # mm, title line above a map
BAND = 50.0                          # m beside the water that the reading strips look at
STEP = 25.0                          # m, one reading
SHEET_W = 801.0
SECTIONS = {"S1": (((29552.11, 32345.6), (29945.02, 32700.41)), 67.80),
            "S7": (((30031.85, 31775.78), (30458.68, 32090.31)), 58.06),
            "S8": (((30157.18, 31626.92), (30629.14, 31887.84)), 55.13),
            "S4": (((30901.21, 30743.18), (31333.72, 31050.96)), 43.59)}   # the booklet's cuts that cross the stream: ends (survey m), bed level; from kit/Data/bergama_12sectionsRhino_data.py
PHOTOS = [("1", (29770.11, 32334.38)), ("2", (29808.10, 32265.92)), ("3", (30030.37, 32115.50)), ("4", (29685.49, 32516.00))]   # GPS of the four photos on the sheet, site_photos.tsv
BRIDGES = [("Ulucami Köprüsü", 496), ("Tabak Köprüsü", 738), ("Üç Kemer Köprüsü", 1155), ("Adnan Menderes Bulvarı", 1797)]            # m along the frame, survey layer "bridges"
LOG = []


def log(s):
    LOG.append(s)
    print(s, flush=True)


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def load(n):
    with open(os.path.join(DATA, n), encoding="utf-8") as f:
        return json.load(f)


EL = dict((e["key"], e) for e in load("element_pens_v7.json")["elements"])
T = dict((s["key"], s["min_mm"]) for s in load("text_sizes_v1.json")["sizes"])


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def pen(k):
    """fill, line of one element, always from the table"""
    e = EL[k]
    return (rgb(e["fill"][0]) if e["fill"] else None), (rgb(e["line"]) if e["line"] else None)


INK, GREY = pen("cut")[0], pen("edge")[1]
FONT = {}
for bold, names in ((False, ("arial.ttf", "LiberationSans-Regular.ttf")), (True, ("arialbd.ttf", "LiberationSans-Bold.ttf"))):
    FONT[bold] = next(os.path.join(d, n) for n in names for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/liberation", "/Library/Fonts")
                      if os.path.isfile(os.path.join(d, n)))
F = dict((b, fitz.Font(fontfile=p)) for b, p in FONT.items())

# ------------------------------------------------------------------ places: survey m -> frame m (x along the stream, y down)
BASE = json.load(open(arg("--basemap"), encoding="utf-8"))
_c = np.array(BASE["frame"])
_o, _ux, _uy = _c[3], (_c[1] - _c[0]) / np.linalg.norm(_c[1] - _c[0]), (_c[0] - _c[3]) / np.linalg.norm(_c[0] - _c[3])


def fr(p):
    q = np.asarray(p, float) - _o
    return np.stack([q @ _ux, q @ _uy], -1)


# ------------------------------------------------------------------ the booklet's shapes, by colour
def rings_of(items):
    out, cur, end = [], [], None
    for it in items:
        k = it[0]
        if k == "re":
            r = it[1]
            out.append([(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)])
            continue
        if k == "qu":
            q = it[1]
            out.append([tuple(q.ul), tuple(q.ur), tuple(q.lr), tuple(q.ll)])
            continue
        a, b = it[1], it[-1]
        if end is None or abs(a.x - end.x) + abs(a.y - end.y) > 1e-3:
            if len(cur) > 2:
                out.append(cur)
            cur = [(a.x, a.y)]
        if k == "c":
            p = [np.array(tuple(q)) for q in it[1:5]]
            for t in (0.33, 0.67):
                cur.append(tuple((1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]))
        cur.append((b.x, b.y))
        end = b
    if len(cur) > 2:
        out.append(cur)
    return out


_READ = {}


def drawings(doc, n):
    if n not in _READ:
        _READ[n] = [q for q in doc[n - 1].get_drawings() if q["fill"]]
    return _READ[n]


class Page:
    def __init__(self, doc, n, box, m_per_pt, origin):
        self.k, self.o, self.by = m_per_pt, np.array(origin), {}
        b = fitz.Rect(box) + (-1.5, -1.5, 1.5, 1.5)
        for q in drawings(doc, n):
            if b.contains(q["rect"]):
                h = "%02X%02X%02X" % tuple(round(255 * v) for v in q["fill"])
                self.by.setdefault(h, []).append(q)

    def get(self, *cols):
        """[(rings in frame m, even_odd)] of one or more colours"""
        return [([(np.array(r) - self.o) * self.k for r in rings_of(q["items"])], bool(q.get("even_odd"))) for c in cols for q in self.by.get(c, [])]


# ------------------------------------------------------------------ drawing
class Sheet:
    def __init__(self, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.doc = fitz.open()
        self.pg = self.doc.new_page(width=w * MM, height=h * MM)
        self.ops = []

    def text(self, x, y, s, key="caption", col=INK, bold=False, al="l", halo=False):
        self.flush()
        fs = T[key] / CAP * MM
        w = F[bold].text_length(s, fs) / MM
        x -= {"l": 0, "c": w / 2, "r": w}[al]
        o = dict(fontsize=fs, fontname="FB" if bold else "FR", fontfile=FONT[bold])
        if halo:
            self.pg.insert_text((x * MM, y * MM), s, color=(1, 1, 1), fill=(1, 1, 1), render_mode=2, border_width=0.16, **o)
        self.pg.insert_text((x * MM, y * MM), s, color=col, **o)
        return x + w

    def poly(self, rings, fill=None, line=None, mm=0.1, eo=False, close=True, dash=None):
        """collected as plain PDF drawing commands and written in one go (thousands of single shapes take many minutes)"""
        P, H = [], self.h * MM
        for r in rings:
            if len(r) > (2 if close else 1):
                q = np.asarray(r, float) * MM
                P.append("%.2f %.2f m " % (q[0, 0], H - q[0, 1]) + " ".join("%.2f %.2f l" % (a, H - b) for a, b in q[1:]) + (" h" if close else ""))
        if P and (fill is not None or line is not None):
            o = "f" if line is None else ("S" if fill is None else "B")
            self.ops.append("q 1 j %d J " % (0 if dash else 1) + ("%.3f %.3f %.3f rg " % tuple(fill) if fill is not None else "")
                            + ("%.3f %.3f %.3f RG %.3f w " % (*line, mm * MM) if line is not None else "") + ((dash + " d ") if dash else "")
                            + "\n".join(P) + " " + o + ("*" if eo and o != "S" else "") + " Q")

    def flush(self):
        if self.ops:
            fitz.TOOLS._insert_contents(self.pg, ("\n".join(self.ops) + "\n").encode(), True)
            self.ops = []

    def box(self, x0, y0, x1, y1, line=None, fill=None, mm=0.13):
        self.poly([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], fill, line, mm)

    def dot(self, x, y, r, line=None, fill=None, mm=0.13):
        a = np.linspace(0, 2 * np.pi, 33)[:-1]
        self.poly([np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1)], fill, line, mm)

    def save(self):
        self.flush()
        fp = os.path.join(OUT, self.name + ".pdf")
        self.doc.save(fp, garbage=4, deflate=True)
        self.pg.get_pixmap(dpi=100).save(fp[:-4] + "_preview.png")
        log("%s: %.1f x %.1f mm, %.1f MB" % (self.name, self.w, self.h, os.path.getsize(fp) / 1e6))


class Map:
    """a window of the frame on its own page, so nothing leaves the frame"""
    def __init__(self, scale):
        self.k = 1000.0 / scale
        self.w, self.h = L0 * self.k, D0 * self.k
        self.s = Sheet("map", self.w, self.h)

    def put(self, shapes, key=None, fill=None, line=None, mm=0.1, **o):
        if key:
            fill, line = pen(key)
        for rings, eo in shapes:
            self.s.poly([np.asarray(r) * self.k for r in rings], fill, line, mm, eo, **o)

    def onto(self, sheet, x, y):
        self.s.flush()
        sheet.flush()
        sheet.pg.show_pdf_page(fitz.Rect(x * MM, y * MM, (x + self.w) * MM, (y + self.h) * MM), self.s.doc, 0)
        sheet.box(x, y, x + self.w, y + self.h, GREY)


def one(r):
    return [([r], False)]


def scale_north(s, x, y, scale, m):
    """scale bar of m metres (right end at x) and the true north"""
    k = 1000.0 / scale
    x0 = x - 16 - m * k
    s.box(x0, (y - 1.6), (x0 + m * k / 2), y, INK, INK, 0.13)
    s.box((x0 + m * k / 2), (y - 1.6), (x0 + m * k), y, INK, (1, 1, 1), 0.13)
    s.text(x0 - 1.5, y, "0", al="r")
    s.text(x0 + m * k + 1.5, y, "%d m" % m)
    n = fr(_o + np.array([0, 1.0]))
    n = n / np.linalg.norm(n)
    return x0, n


def north(s, cx, cy, r=5.0):
    n = fr(_o + np.array([0, 1.0]))
    n = n / np.linalg.norm(n)
    p = np.array([-n[1], n[0]])
    c = np.array([cx, cy])
    s.poly([[c + n * r, c - n * r * 0.6 + p * r * 0.45, c - n * r * 0.25, c - n * r * 0.6 - p * r * 0.45]], INK, INK, 0.1)
    s.text(*(c + n * (r + 2.6) + np.array([0, T["caption"] / 2])), "N", al="c", bold=True)


def legend(s, x, y, rows, wmax):
    """swatches in one or two lines"""
    x0 = x
    for kind, fill, line, word in rows:
        w = 9.5 + F[False].text_length(word, T["caption"] / CAP * MM) / MM + 5
        if x + w > x0 + wmax:
            x, y = x0, y + 6.6
        if kind == "area":
            s.box(x, (y - 3.8), (x + 7), (y + 0.2), line, fill, 0.15)
        elif kind == "dot":
            s.dot(x + 3.5, y - 1.9, 1.5, line, fill, 0.3)
        else:
            s.poly([[(x, y - 1.9), (x + 7, y - 1.9)]], None, line, float(kind.split()[1]), close=False, dash=kind.split(" ", 2)[2] if len(kind.split()) > 2 else None)
        s.text(x + 9, y, word)
        x += w
    return y


# ------------------------------------------------------------------ data
def openstreetmap():
    """parks, play and sport grounds, squares, cafes: OSM way/node -> frame m, projection fitted on the 52 bus stops (rest under 0.2 m)"""
    root = ET.parse(os.path.join(DATA, "bergama_osm.osm")).getroot()
    nd = dict((e.get("id"), (float(e.get("lon")), float(e.get("lat")))) for e in root.iter("node"))
    stops = load("bergama_access_heritage.json")["stops"]
    pr = [(nd[str(s["osm_node"])], s["xy"]) for s in stops if str(s["osm_node"]) in nd]
    A = np.array([[a[0] - 27.18, a[1] - 39.12, 1] for a, _ in pr])
    X = np.linalg.lstsq(A, np.array([b for _, b in pr]), rcond=None)[0]
    err = np.abs(A @ X - np.array([b for _, b in pr])).max()
    log("map data fitted on %d bus stops, largest error %.2f m%s" % (len(pr), err, "" if err < 1 else "  FLAG"))
    sv = lambda ids: fr(np.array([[nd[i][0] - 27.18, nd[i][1] - 39.12, 1] for i in ids if i in nd]) @ X)
    R = {"park": [], "play": [], "square": [], "cafe": [], "worship": [], "school": []}
    for e in list(root.iter("way")) + list(root.iter("node")):
        g = dict((t.get("k"), t.get("v")) for t in e.findall("tag"))
        k = ("park" if g.get("leisure") in ("park", "garden") else "play" if g.get("leisure") in ("playground", "pitch", "sports_centre") else
             "square" if g.get("place") == "square" else "cafe" if g.get("amenity") in ("cafe", "restaurant") else None)
        if k:
            p = sv([n.get("ref") for n in e.findall("nd")]) if e.tag == "way" else sv([e.get("id")])
            if len(p):
                R[k].append(p)
    R["stops"] = [fr(s["xy"]) for s in stops]
    return R


def inside(p, m=0):
    c = np.asarray(p).reshape(-1, 2).mean(0)
    return -m < c[0] < L0 + m and -m < c[1] < D0 + m


def mask(shapes):
    """1 m pixels of the frame, True where the shapes are"""
    h = Sheet("mask", round(L0) / MM, round(D0) / MM)             # 1 point = 1 m
    for rings, eo in shapes:
        h.poly([np.asarray(r) / MM for r in rings], (0, 0, 0), None, eo=eo)
    h.flush()
    px = h.pg.get_pixmap(dpi=72, colorspace=fitz.csGRAY)
    return np.frombuffer(px.samples, np.uint8).reshape(px.height, px.stride)[:, :px.width] < 128


def main():
    log("%s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M")))
    os.makedirs(OUT, exist_ok=True)
    doc = fitz.open(arg("--booklet"))
    # page 7, first map (use) and second map (walking), page 6 (edge): 1:10000, the frame is the map's border
    k1 = 10000 * 25.4 / 72 / 1000
    use = Page(doc, 7, (43.4, 99.1, 849.9, 249.1), k1, (43.4, 99.1))
    walk = Page(doc, 7, (43.4, 319.1, 849.9, 469.1), k1, (43.4, 319.1))
    edge = Page(doc, 6, (39.7, 86.3, 846.2, 236.2), k1, (39.7, 86.3))
    others, shops, mixed, civic, sacred = (use.get(c) for c in ("D3D1CC", "BC6F45", "CC9A52", "8C7189", "8B4651"))
    roads, stream = use.get("E2E0DB"), use.get("C6D2CF")
    study = [([fr(BASE["calisma"][0] if len(np.shape(BASE["calisma"][0])) > 1 else BASE["calisma"])], False)]
    heritage = [([fr(q[1])], False) for q in BASE["layers"]["heritage"] if q[0] and len(q[1]) > 2 and inside(fr(q[1]), 30)]
    osm = openstreetmap()
    veg = load("veg2023.json")["rings"]
    trees = [([fr(q)], False) for q in veg["trees"] if inside(fr(q), 20)]
    grass = [([fr(q)], False) for q in veg["grass"] if inside(fr(q), 20)]
    kinds = [("Buildings", "4A3F36", INK, "12 %"), ("Street", "A39984", GREY, "23 %"), ("Walkable", "BC6F45", pen("marker")[0], "2 %"),
             ("Parking", "CC9A52", pen("shadow")[0], "1 %"), ("Loose ground", "D6C08E", (1, 1, 1), "62 %")]             # shares: booklet page 6
    frame_m2 = L0 * D0
    pc = lambda sh: 100.0 * mask(sh).sum() / frame_m2

    def base(m, green=True):
        if green:
            m.put(grass, "lawn", mm=0.05)
            m.put(trees, "tree", mm=0.05)
        m.put(roads, "road", mm=0.08)
        m.put(stream, "water", mm=0.13)

    def strip(name, title, legend_rows, m, note=None):
        s = Sheet(name, 395.5, 94)
        x = s.text(0, T["drawing_title"], title, "drawing_title", bold=True)
        s.text(x + 4, T["drawing_title"], "1:7500", "caption", GREY)
        if note:
            s.text(m.w, T["drawing_title"], note, "caption", al="r")
        m.onto(s, 0, GAP)
        legend(s, 0, GAP + m.h + 6.3, legend_rows, 290)
        scale_north(s, m.w - 4, GAP + m.h + 6.3, SMALL, 400)
        north(s, m.w + 8.5, GAP + 12)
        s.save()

    # 1 urban fabric: how big one building is (calculated from the drawn footprints)
    m = Map(SMALL)
    m.put(roads, "road", mm=0.08)
    m.put(stream, "water", mm=0.13)
    size = lambda q: abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2
    B1 = [q for rs, _ in others + shops + mixed + civic + sacred + heritage for q in map(np.asarray, rs) if size(q) > 8]
    cls = [("under 150 m²", 150, pen("existing")[0]), ("150 to 500 m²", 500, pen("shadow")[0]), ("over 500 m²", 1e9, GREY)]
    lo = 0
    for _, hi, f in cls:
        m.put([(q, False) for q in [[b] for b in B1 if lo < size(b) <= hi]], None, f, GREY, 0.06)
        lo = hi
    built = pc(others + shops + mixed + civic + sacred + heritage)
    med = lambda a, b: np.median([size(q) for q in B1 if a < q[:, 0].mean() < b and 0 < q[:, 1].mean() < D0])
    m.put(study, None, None, INK, 0.25, dash="[4 1.5 1 1.5] 0")
    m1, m2 = med(0, 950), med(1800, L0)
    log("footprints: %d, middle size %.0f m2 up to 950 m, %.0f m2 after 1800 m" % (len(B1), m1, m2))
    strip("urban_fabric", "Urban fabric", [("area", f, GREY, ("Footprint " if k == 0 else "") + n) for k, (n, _, f) in enumerate(cls)] + [("line 0.25 [4 1.5 1 1.5] 0", None, INK, "Study area")], m,
          "Buildings cover %.0f %% of the frame" % built)

    # 2 land use + heritage
    m = Map(SMALL)
    base(m, False)
    m.put(others, "existing", mm=0.06)
    L = [("Homes and others", pen("existing")[0]), ("Shops", pen("marker")[0]), ("Shop below, home above", pen("route")[0]), ("Civic", GREY), ("Heritage and mosques", pen("heritage")[0])]
    for sh, (_, f) in zip((shops, mixed, civic, sacred + heritage), L[1:]):
        m.put(sh, None, f, pen("heritage")[1] if f == pen("heritage")[0] else GREY, 0.06)
    strip("land_use_heritage", "Land use and heritage", [("area", f, GREY, n) for n, f in L], m)

    # 3 public spaces and open ground
    m = Map(SMALL)
    base(m, False)
    ground = edge.get("E9DEC8", "D5D3D0", "F2E6E5")
    m.put(ground, None, pen("paving")[0], GREY, 0.1)
    m.put(others + shops + mixed + civic, "existing", mm=0.06)
    m.put(sacred + heritage, "heritage", mm=0.06)
    m.put([([q], False) for q in osm["park"] if len(q) > 2], "lawn", mm=0.1)
    m.put([([q], False) for q in osm["play"] if len(q) > 2], None, pen("route")[0], pen("route")[1], 0.18)
    pts = [q.mean(0) for q in osm["cafe"] if inside(q)]
    for q in pts:
        m.s.dot(q[0] * m.k, q[1] * m.k, 0.75, None, INK)
    for q in osm["square"]:
        if inside(q):
            m.s.dot(*(q.mean(0) * m.k), 1.8, INK, pen("marker")[0], 0.2)
    og = pc(ground)
    strip("public_spaces", "Public spaces and open ground",
          [("area", pen("lawn")[0], pen("lawn")[1], "Park"), ("area", pen("route")[0], pen("route")[1], "Play and sport"), ("dot", pen("marker")[0], INK, "Square"),
           ("dot", INK, INK, "Café, restaurant"), ("area", pen("paving")[0], GREY, "Open ground")], m, "Open ground: 19 % of the frame")

    # 4 walking + crossings: index of page 7 read back from its colour ramp (its ticks: index = 100 x place^2)
    ramp = [(q["rect"].x0, tuple(q["fill"])) for q in drawings(doc, 7) if 863 < q["rect"].x0 < 990 and 309 < q["rect"].y0 < 311 and q["rect"].width < 5]
    ramp.sort()
    rc, rt = np.array([c for _, c in ramp]), (np.array([x for x, _ in ramp]) + 1.6 - 864.1) / (991.5 - 864.1)
    streets = []
    for h, qs in walk.by.items():
        c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        j = np.abs(rc - c).sum(1).argsort()[:2]
        if np.abs(rc[j[0]] - c).sum() < 0.05 and h not in ("EDE9DA",):
            streets.append((100 * rt[j[0]] ** 2, walk.get(h)))
    streets.sort(key=lambda t: t[0])
    log("walking map: %d street pieces, index %.0f to %.0f" % (sum(len(q) for _, q in streets), streets[0][0], streets[-1][0]))
    m = Map(SMALL)
    base(m, False)
    m.put(others + shops + mixed + civic, "existing", mm=0.06)
    m.put(sacred + heritage, "heritage", mm=0.06)
    tone = [(5, pen("paving")[0], "Few"), (15, pen("route")[0], "Some"), (35, pen("marker")[0], "Many"), (101, INK, "Most")]
    for v, sh in streets:
        m.put(sh, None, next(f for t, f, _ in tone if v < t), None)
    for q in osm["stops"]:
        if inside(q):
            m.s.dot(*(np.asarray(q).reshape(-1, 2)[0] * m.k), 1.0, INK, (1, 1, 1), 0.35)
    S = mask(stream)
    mid = lambda x: float(np.flatnonzero(S[:, min(max(int(x), 0), S.shape[1] - 1)]).mean()) if S[:, min(max(int(x), 0), S.shape[1] - 1)].any() else None
    for i, (n, x) in enumerate(BRIDGES):
        y = mid(x) or mid(x - 12) or mid(x + 12) or 300
        up = i % 2 == 0
        yl = 6 if up else m.h - 2.5
        m.s.poly([[(x * m.k, y * m.k), (x * m.k, yl + (1 if up else -T["caption"] - 1))]], None, INK, 0.18, close=False)
        m.s.box((x * m.k - 1.2), (y * m.k - 3), (x * m.k + 1.2), (y * m.k + 3), INK, (1, 1, 1), 0.3)
        m.s.text(x * m.k, yl, n, al="c", bold=True, halo=True)
    strip("walking_crossings", "Walking and crossings",
          [("area", f, GREY, w + (" everyday walks" if w == "Few" else "")) for _, f, w in tone] + [("area", (1, 1, 1), INK, "Bridge"), ("dot", (1, 1, 1), INK, "Bus stop")], m)

    # 5 corridor map 1:4000
    s = Sheet("corridor_map", SHEET_W, 142)
    m = Map(BIG)
    base(m)
    m.put(others + shops + mixed + civic, "existing", mm=0.08)
    m.put(sacred + heritage, "heritage", mm=0.08)
    m.put(use.get("5D808E"), None, None, pen("water")[1], 0.35)
    bands = dict((n, [(rs, eo) for rs, eo in edge.get(c) if max(np.asarray(q)[:, 1].max() for q in rs) < D0 - 3 or n != "Buildings"]) for n, c, _, _ in kinds)
    for n, _, f, _ in kinds:
        m.put(bands[n], None, f, GREY if n == "Loose ground" else f, 0.18)
    m.put(study, None, None, INK, 0.25, dash="[6 2 1.5 2] 0")
    for i, (ends, bed) in SECTIONS.items():
        e = fr(ends) * m.k
        e = e[e[:, 1].argsort()]
        v = (e[1] - e[0]) / np.linalg.norm(e[1] - e[0])
        for p, g in ((e[0], 1), (e[1], -1)):
            m.s.poly([[p, p + v * g * 14]], None, INK, 0.5, close=False)
        m.s.poly([e], None, INK, 0.18, close=False, dash="[8 2 1 2] 0")
        m.s.text(e[0][0] + 2.5, max(e[0][1], 0) + 7.5, i, "drawing_title", bold=True, halo=True)
        x = float(np.interp(0.5, [0, 1], e[:, 0]))
        m.s.text(x + 5, m.h - 3, "bed +%.2f" % bed, halo=True)
    for n, p in PHOTOS:
        c = fr(p) * m.k
        m.s.dot(c[0], c[1], 3.4, INK, (1, 1, 1), 0.3)
        m.s.text(c[0], c[1] + T["caption"] / 2, n, al="c", bold=True)
    for q, x in (("Selinos", 1500), ("Selinos", 2350)):
        m.s.text(x * m.k, (mid(x) or 300) * m.k + 2, q, col=INK, halo=True, al="c")
    x = s.text(0, T["drawing_title"], "The corridor today", "drawing_title", bold=True)
    s.text(x + 4, T["drawing_title"], "1:4000", "caption", GREY)
    s.text(m.w, T["drawing_title"], "The water flows from left to right", al="r")
    m.onto(s, 0, GAP)
    x0, y = m.w + 7, GAP + 4
    rows = [("area", *pen("water"), "Stream"), ("area", *pen("tree"), "Trees"), ("area", *pen("lawn"), "Grass"), ("area", *pen("existing"), "Building"), ("area", *pen("heritage"), "Heritage and mosques"),
            ("line 0.25 [4 1.5 1 1.5] 0", None, INK, "Study area"), ("dot", (1, 1, 1), INK, "Photo below")]
    for q in rows:
        legend(s, x0, y, [q], 90)
        y += 7
    y += 5
    s.text(x0, y, "Stream edge", bold=True)
    for n, _, f, share in kinds:
        y += 7
        legend(s, x0, y, [("area", f, GREY, "%s  %s" % (n, share))], 90)
    scale_north(s, x0 + 84 - 4, GAP + m.h, BIG, 200)
    north(s, x0 + 76, GAP + 8)
    s.save()

    # 6 reading strips, same length scale as the corridor map
    s = Sheet("reading_strips", SHEET_W, 116)
    B = mask(others + shops + mixed + civic + sacred + heritage)
    G = mask(trees)
    n = int(L0 // STEP)
    rows = {"built": [], "trees": []}
    top, bot = np.full(S.shape[1], np.nan), np.full(S.shape[1], np.nan)
    for x in range(S.shape[1]):
        q = np.flatnonzero(S[:, x])
        if len(q):
            top[x], bot[x] = q[0], q[-1]
    for i in range(n):
        v = {"built": [], "trees": []}
        for x in range(int(i * STEP), int((i + 1) * STEP)):
            if not np.isnan(top[x]):
                for a, b in ((int(max(0, top[x] - BAND)), int(top[x])), (int(bot[x]) + 1, int(min(S.shape[0], bot[x] + 1 + BAND)))):
                    v["built"].append(B[a:b, x])
                    v["trees"].append(G[a:b, x])
        for k in rows:
            rows[k].append(np.concatenate(v[k]).mean() * 100 if v[k] else np.nan)
    im = np.full((2, n), np.nan)                                 # busiest street within the band, by picture of the index
    W = np.zeros(S.shape, np.float32)
    for v, sh in streets:
        M = mask(sh)
        W[M] = np.maximum(W[M], v)
    use_i = []
    for i in range(n):
        q = [W[int(max(0, top[x] - BAND)):int(min(S.shape[0], bot[x] + BAND)), x].max() for x in range(int(i * STEP), int((i + 1) * STEP)) if not np.isnan(top[x])]
        use_i.append(max(q) if q else np.nan)
    k = 1000.0 / BIG
    covered = [i for i in range(n) if np.isnan(rows["built"][i])]

    def strip_axis(y, h, title, vals, top_v, fill, unit):
        s.text(0, y, title, bold=True)
        s.text(n * STEP * k + 3, y + 5, "%g%s" % (top_v, unit))
        s.text(n * STEP * k + 3, y + 3 + h, "0")
        y0 = y + 3 + h
        for i, v in enumerate(vals):
            if not np.isnan(v):
                hh = min(v / top_v, 1) * h
                s.box(i * STEP * k, (y0 - hh), ((i + 1) * STEP * k - 0.5), y0, None, fill, 0.13)
        s.poly([[(0, y0), (n * STEP * k, y0)]], None, INK, 0.18, close=False)

    # edge type by bank from the 4 m readings of page 6
    y = T["caption"]
    s.text(0, y, "What stands at the edge", bold=True)
    M = dict((n_, mask(bands[n_])) for n_, _, _, _ in kinds)
    for r, (bank, line) in enumerate((("bank above", top), ("bank below", bot))):
        yy = y + 3 + r * 8
        run = []
        for x in range(0, S.shape[1], 4):                         # the booklet reads every 4 m
            best = None
            if not np.isnan(line[x]):
                a, b = int(max(0, line[x] - 14)), int(line[x] + 15)
                best = max((M[n_][a:b, x].sum(), n_) for n_ in M)
                best = best[1] if best[0] else None
            if run and run[-1][0] == best:
                run[-1][2] = x + 4
            else:
                run.append([best, x, x + 4])
        for n_, a, b in run:
            if n_:
                f = next(q[2] for q in kinds if q[0] == n_)
                s.box(a * k, yy, b * k, yy + 6.5, GREY if n_ == "Loose ground" else f, f, 0.13)
        s.text(L0 * k + 3, yy + 5.2, bank)
    if covered:                                                   # where the stream runs under the town
        a, b = covered[0] * STEP * k, (covered[-1] + 1) * STEP * k
        s.text((a + b) / 2, y, "under the town", al="c")
        s.poly([[(a, y + 1.6), (b, y + 1.6)]], None, INK, 0.25, close=False)
    strip_axis(y + 27, 25, "Built ground within 50 m of the water", rows["built"], 100, pen("existing")[0], " %")
    strip_axis(y + 62.5, 12.5, "Tree cover within 50 m of the water", rows["trees"], 50, pen("tree")[0], " %")
    strip_axis(y + 86, 18, "Busiest walking street within 50 m of the water (100 = busiest in town)", use_i, 100, pen("marker")[0], "")
    s.save()
    log("RESULT ok: 6 files in %s; built %.1f %%, open ground %.1f %% of the frame (booklet: 19 %%), covered stretch %s m"
        % (OUT, built, og, ("%d-%d" % (covered[0] * STEP, (covered[-1] + 1) * STEP)) if covered else "none"))
    with open(os.path.join(OUT, "site_maps_log.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))


OUT = os.path.abspath(arg("--out", "site_maps"))
if __name__ == "__main__":
    main()
