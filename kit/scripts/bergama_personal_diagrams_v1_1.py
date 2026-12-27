# -*- coding: utf-8 -*-
"""Personal board diagrams (Set C, Panel Review III), v1 (13 Dec 2026). N6 first (--who n6). No Archicad needed.

Reads
  Downloads\\Bergama\\cached\\personal_boards\\<who>_export.json      (bergama_personal_board_export_v1.py on the pln)
  the masterplan print + matrix the urban board script cached (cached\\bergama_urban_board\\master_print.pdf,
  cached\\bergama_masterplanbase\\masterplan.json) and the masterplan SVG itself (layers paths, hardscape_general_circulation,
  bisiklet_yolu, bisiklet_parki, araba_yolu) for the circulation overlay
  UEBAN_AST.svg (Aras's people) for the users strip
Writes Downloads\\Bergama\\output\\personal_boards\\<who>\\diagrams\\ : site.png (1:500 + circulation, ex1), corridor.png (ex7),
  idea.png (ex4 rule sketches), zones.png (ex6 abstract zones), zone_axo.png (ex5 / ex8), users.png (ex2); a PDF beside each.
Hand-drawn look: jittered double lines + Segoe Print / Ink Free (Windows fonts). Colours = Aras's palette 13 Dec.
Every shape comes from the export / masterplan; the rule sketches (ex4) are schematic and carry the rule text in RULES.
Run:  py -3 bergama_personal_diagrams_v1.py --who n6      Log: Downloads\\Bergama\\logs\\personal_diagrams_<who>_<time>.txt
"""
import json, math, os, random, re, sys, time

VERSION = "v1.7b"
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
PT = 72.0 / 25.4
DPI = 300
H = lambda h: tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
C = {"calm": H("DED9D2"), "quiet": H("BAC5BF"), "active": H("D0BFBF"), "controlled": H("B9C2C9"), "service": H("CCCAC4"),
     "circ": H("E2E1DC"), "deck": H("D6A49A"), "green": H("A6A69D"), "water": H("A3B1C6"), "ped": H("D6A49A"),
     "bike": H("C8A7A1"), "car": H("BFBAB2"), "line": H("4D4D4D"), "title": H("c8a7a1"), "white": (1, 1, 1)}
ROLE_NAME = {"calm": u"calm public", "quiet": u"quiet", "active": u"active", "controlled": u"controlled",
             "service": u"service + core", "circ": u"circulation"}
MATRIX0 = [0.294267, -0.34952, -0.34952, -0.294267, 29777.8778, 32932.2147]   # MasterplanBase v1.25 fit (fallback, FLAG)
NODES = [("N1", (29765.68, 32609.39)), ("N2", (29837.03, 32320.73)), ("N3", (29996.78, 32215.35)),
         ("N4", (30215.83, 31892.75)), ("N5", (30541.72, 31403.05)), ("N6", (31244.93, 30881.12))]   # urban board v1.13
WHO = {
    "n6": {
        # file frame -> survey: turned rot deg CCW about 0,0, moved to origin (AcBuild v2.20co MB_TABLE "N6")
        "origin": (31029.782, 31148.855), "rot": 310.090, "node": "N6",
        "mp_layer": "aras",
        "site_break": None,            # v1.7b (Aras 23:27 "keep it two separated"): two windows, each centred on its building; was 0.62 with break (Aras 23:24 "one zoomed in site plan, same size, maybe a break line"): one frame, lab | public, break line            # v1.6 (Aras 13 Dec 23:22 card "Centre on masterplan"): windows aim at N6 as drawn on the masterplan
        "cats": {u"N6 Public + exhibition": "calm", u"N6 Conference": "active", u"N6 Teaching": "quiet", u"N6 Research": "controlled",
                 u"N6 Offices + admin": "controlled", u"N6 Staff": "controlled", u"N6 Services": "service", u"N6 Circulation": "circ"},
        # users at the 2050 peak hour: research/research_center_program_2026-12-04/N6_room_program_DRAFT_v1_2026-12-04.md section 1
        "users": [(u"researchers + technicians", 18), (u"visiting researchers + students", 25), (u"farmers", 63),
                  (u"school groups", 86), (u"public (exhibition)", 60), (u"staff", 22)],
        "users_note": u"peak hour 2050, design occupancy ~350  |  1 figure = 10 people",
        # ex4 sketches: (kind, caption); sources: N6 room programme draft 4 Dec, rules section 3
        "rules": [("flood", u"nothing inhabited below flood level + 1.50 m"),
                  ("split", u"public body open to all, lab body controlled"),
                  ("greenhouse", u"labs beside the greenhouses, one corridor"),
                  ("axis", u"two bodies on one axis")],
        "bodies": [u"LAB BODY", u"PUBLIC BODY"],
    },
    # v1.2 (Aras 13 Dec 13:21): Nil's hub (N1) and Begum's community building (N5); placement = AcBuild MB_TABLE
    "hub": {
        "origin": (29695.203, 32668.687), "rot": 310.094, "node": "N1", "cats": {},
        # Aras 13 Dec 13:45 UTC: user groups + their rooms; head counts not sourced yet (None = no number shown)
        "users": [(u"students + readers", None, u"reading room + library, 2 quiet study rooms, co-working"),
                  (u"wellbeing users", None, u"yoga studio, dance + movement studio, changing rooms"),
                  (u"youth", None, u"youth + gaming lounge"),
                  (u"children + parents", None, u"kids play room"),
                  (u"residents + makers", None, u"swap + repair room, multipurpose event hall"),
                  (u"visitors + passers-by", None, u"exhibition hall, foyer, cafe + lounge")],
        "users_note": u"links the upper and lower neighbourhoods; a social gathering place",
        # community_hub/rev4/HANDOVER_hub_rev4_2026-12-09.md section 1
        "rules": [("split", u"quiet and noisy split by building end, stacked like over like"),
                  ("text", u"8 m core band (stair, lift, WCs) = sound buffer"),
                  ("text", u"sloped terrace links west GF to east upper floor"),
                  ("text", u"west building = the quiet pavilion")],
        "bodies": [u"HUB"], "split_labels": (u"quiet", u"noisy", u"core = buffer"),
    },
    "begum": {
        "origin": (30523.937, 31516.079), "rot": 321.588, "node": "N5",
        "cats": {u"BEG calm public": "calm", u"BEG quiet": "quiet", u"BEG active": "active", u"BEG service": "service",
                 u"BEG circulation": "circ"},
        "users": [], "users_note": u"", "rules": [],        # no source yet (ask Aras)
        "bodies": [u"COMMUNITY BUILDING"],
    },
}
LOG = []
CFGD = {}


def log(s):
    LOG.append(s)
    try:
        print(s)
    except Exception:
        print(s.encode("ascii", "replace").decode())


try:
    import pymupdf as fitz
except ImportError:
    import fitz

FONT = None
for f_ in (r"C:\Windows\Fonts\segoepr.ttf", r"C:\Windows\Fonts\Inkfree.ttf"):
    if os.path.isfile(f_):
        FONT = f_
        break


class Sheet(object):
    """one diagram page, w x h mm; drawing in mm from the top-left"""

    def __init__(self, w, h, seed=1):
        self.doc = fitz.open()
        self.pg = self.doc.new_page(width=w * PT, height=h * PT)
        self.w, self.h = w, h
        self.rnd = random.Random(seed)
        if FONT:
            self.pg.insert_font(fontname="hand", fontfile=FONT)

    def _jit(self, pts, amp):
        out = []
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 4.0))
            for j in range(n):
                f = j / float(n)
                out.append((x0 + (x1 - x0) * f + self.rnd.uniform(-amp, amp), y0 + (y1 - y0) * f + self.rnd.uniform(-amp, amp)))
        out.append(pts[-1])
        return out

    def line(self, pts, col=C["line"], w=0.35, closed=False, fill=None, fo=1.0, dash=None, hand=True, so=1.0):
        pts = [tuple(p) for p in pts]
        if closed and pts[0] != pts[-1]:
            pts = pts + [pts[0]]
        if len(pts) < 2:
            return
        if fill is not None:
            sh = self.pg.new_shape()
            sh.draw_polyline([fitz.Point(x * PT, y * PT) for x, y in pts])
            sh.finish(color=None, fill=fill, fill_opacity=fo, closePath=True, width=0)
            sh.commit()
        passes = 2 if hand else 1
        for k in range(passes):
            q = self._jit(pts, 0.25) if hand else pts
            sh = self.pg.new_shape()
            sh.draw_polyline([fitz.Point(x * PT, y * PT) for x, y in q])
            sh.finish(color=col, width=w * PT * (1.0 if k == 0 else 0.6), dashes=dash, stroke_opacity=so * (1.0 if k == 0 else 0.6), closePath=False)
            sh.commit()

    def arrow(self, a, b, col=C["line"], w=0.4, head=2.2, hand=True):
        self.line([a, b], col, w, hand=hand)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        p1 = (b[0] - head * math.cos(ang - 0.45), b[1] - head * math.sin(ang - 0.45))
        p2 = (b[0] - head * math.cos(ang + 0.45), b[1] - head * math.sin(ang + 0.45))
        self.line([p1, b, p2], col, w, closed=True, fill=col, hand=False)

    def text(self, x, y, s, size=3.0, col=C["line"], bold=False):
        """x, y mm = left baseline; size = cap height mm"""
        fs = size * PT / 0.7
        if FONT:
            self.pg.insert_text(fitz.Point(x * PT, y * PT), s, fontsize=fs, fontname="hand", color=col)
        else:
            self.pg.insert_text(fitz.Point(x * PT, y * PT), s, fontsize=fs, fontname="hebo" if bold else "helv", color=col)

    def tw(self, s, size):
        fs = size * PT / 0.7
        try:
            return fitz.Font(fontfile=FONT).text_length(s, fontsize=fs) / PT if FONT else fitz.get_text_length(s, fontsize=fs) / PT
        except Exception:
            return len(s) * size * 0.6

    def save(self, folder, name):
        os.makedirs(folder, exist_ok=True)
        self.doc.save(os.path.join(folder, name + ".pdf"))
        pix = self.pg.get_pixmap(dpi=DPI, alpha=False)
        pix.save(os.path.join(folder, name + ".png"))
        log("written %s.png (%d x %d px, %.0f x %.0f mm)" % (name, pix.width, pix.height, self.w, self.h))


# ---------------- data ----------------
def load_export(who):
    p = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "cached", "personal_boards")) else ()), "cached", "personal_boards", "%s_export.json" % who)
    if not os.path.isfile(p):
        raise SystemExit("STOP: %s missing: run bergama_personal_board_export_v1.py on the %s pln first" % (p, who))
    d = json.load(open(p, encoding="utf-8"))
    log("export: %s (%s), %d zones, %d slabs, %d doors" % (p, d.get("made"), len(d["zones"]), len(d["slabs"]), len(d["doors"])))
    return d


def role_of(z, cats):
    if z.get("category") in cats:
        return cats[z["category"]]
    n = (z.get("name") or "").lower()
    for role, keys in (("circ", ("corridor", "circulation", "stair", "lift", "hall", "foyer", "landing", "lobby")),
                       ("service", ("wc", "toilet", "store", "plant", "riser", "server", "janitor", "cleaning", "waste", "changing", "kitchen")),
                       ("controlled", ("lab", "research", "seed", "chemical", "growth", "sample", "instrument", "office", "director", "archive")),
                       ("active", ("conference", "workshop", "hall", "canteen", "multipurpose", "dance", "sport", "gaming", "kids", "play")),
                       ("quiet", ("class", "seminar", "library", "reading", "study", "teaching", "yoga", "co-working")),
                       ("calm", ("cafe", "exhibition", "entrance", "shop", "lounge", "info"))):
        if any(k in n for k in keys):
            return role
    return "service"


def body_groups(slabs, story=0):
    """slab outlines of one story grouped into bodies (> 30 m apart); largest first: [(x0, y0, x1, y1, [polys])]"""
    gs = []
    for s in [s for s in slabs if s["story"] == story] or slabs:
        xs, ys = [p[0] for p in s["polygon"]], [p[1] for p in s["polygon"]]
        b = [min(xs), min(ys), max(xs), max(ys), [s["polygon"]]]
        for g in gs:
            if b[0] <= g[2] + 30 and b[2] >= g[0] - 30 and b[1] <= g[3] + 30 and b[3] >= g[1] - 30:
                g[0], g[1], g[2], g[3] = min(g[0], b[0]), min(g[1], b[1]), max(g[2], b[2]), max(g[3], b[3])
                g[4] += b[4]
                break
        else:
            gs.append(b)
    gs.sort(key=lambda g: -(g[2] - g[0]) * (g[3] - g[1]))
    return gs


def to_survey(p, cfg):
    c, s = math.cos(math.radians(cfg["rot"])), math.sin(math.radians(cfg["rot"]))
    return (cfg["origin"][0] + p[0] * c - p[1] * s, cfg["origin"][1] + p[0] * s + p[1] * c)


# ---------------- masterplan (print, matrix, SVG layers) ----------------
def find_file(name, extra=()):
    for p in extra:
        if p and os.path.isfile(p):
            return p
    for base in (ROOT, os.path.dirname(ROOT)):
        for d, ds, fs in os.walk(base):
            if name in fs:
                return os.path.join(d, name)
            ds[:] = [x for x in ds if x.lower() not in ("cached", "logs", "$recycle.bin")]
    return None


def master():
    """(print pdf page, viewbox, matrix) or None"""
    cdir = os.path.join(ROOT, "cached", "bergama_urban_board")
    pdf, stp = os.path.join(cdir, "master_print.pdf"), os.path.join(cdir, "master_print.stamp")
    if not (os.path.isfile(pdf) and os.path.isfile(stp)):
        log("FLAG masterplan print not cached (%s): run the urban board SVG script once; site + corridor drawn without the masterplan" % pdf)
        return None
    vb = json.load(open(stp)).get("viewbox")
    mtx = None
    try:
        with open(os.path.join(ROOT, "cached", "bergama_masterplanbase", "masterplan.json"), "rb") as f:
            head = f.read(4000000).decode("utf-8", "ignore")
        m = re.search(r'"matrix"\s*:\s*\[([^\]]+)\]', head)
        mtx = [float(v) for v in m.group(1).split(",")]
    except Exception:
        pass
    if not mtx or len(mtx) != 6:
        log("FLAG matrix: using the stored MasterplanBase v1.25 fit")
        mtx = MATRIX0
    return fitz.open(pdf), vb, mtx


def s2v_f(mtx):
    a, b, c, d, e, f = mtx
    det = a * d - b * c

    def s2v(p):
        x, y = p[0] - e, p[1] - f
        return ((d * x - c * y) / det, (-b * x + a * y) / det)
    return s2v, math.sqrt(abs(det))


NUM = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def parse_tf(s):
    m = [1, 0, 0, 1, 0, 0]
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in NUM.findall(args)]
        if name == "matrix" and len(v) == 6:
            n = v
        elif name == "translate":
            n = [1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0]
        elif name == "scale":
            n = [v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0]
        elif name == "rotate":
            r = math.radians(v[0])
            n = [math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0, 0]
            if len(v) == 3:
                m = mul(m, [1, 0, 0, 1, v[1], v[2]])
                m = mul(m, n)
                n = [1, 0, 0, 1, -v[1], -v[2]]
        else:
            continue
        m = mul(m, n)
    return m


def mul(m, n):
    a, b, c, d, e, f = m
    A, B, Cc, D, E, F = n
    return [a * A + c * B, b * A + d * B, a * Cc + c * D, b * Cc + d * D, a * E + c * F + e, b * E + d * F + f]


def app(m, p):
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def path_pts(d):
    """SVG path -> list of polylines (curves sampled)"""
    out, cur, pos, start, cmd = [], [], (0.0, 0.0), (0.0, 0.0), None
    toks = re.findall(r"[MmLlHhVvCcSsQqTtAaZz]|" + NUM.pattern, d)
    i = 0

    def nums(n):
        nonlocal i
        v = [float(x) for x in toks[i:i + n]]
        i += n
        return v
    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                if cur:
                    cur.append(start)
                    out.append(cur)
                    cur = []
                pos = start
                continue
        if cmd is None or i >= len(toks):
            break
        rel = cmd.islower()
        U = cmd.upper()
        try:
            if U == "M":
                x, y = nums(2)
                pos = (pos[0] + x, pos[1] + y) if rel else (x, y)
                if cur:
                    out.append(cur)
                cur, start = [pos], pos
                cmd = "l" if rel else "L"
            elif U == "L" or U == "T":
                x, y = nums(2)
                pos = (pos[0] + x, pos[1] + y) if rel else (x, y)
                cur.append(pos)
            elif U == "H":
                x, = nums(1)
                pos = (pos[0] + x if rel else x, pos[1])
                cur.append(pos)
            elif U == "V":
                y, = nums(1)
                pos = (pos[0], pos[1] + y if rel else y)
                cur.append(pos)
            elif U in "CSQ":
                n = {"C": 6, "S": 4, "Q": 4}[U]
                v = nums(n)
                pts = [(pos[0] + v[k], pos[1] + v[k + 1]) if rel else (v[k], v[k + 1]) for k in range(0, n, 2)]
                p0 = pos
                ctrl = pts[:-1]
                end = pts[-1]
                for s in (0.25, 0.5, 0.75):
                    if len(ctrl) == 2:
                        c1, c2 = ctrl
                        x = (1 - s) ** 3 * p0[0] + 3 * (1 - s) ** 2 * s * c1[0] + 3 * (1 - s) * s * s * c2[0] + s ** 3 * end[0]
                        y = (1 - s) ** 3 * p0[1] + 3 * (1 - s) ** 2 * s * c1[1] + 3 * (1 - s) * s * s * c2[1] + s ** 3 * end[1]
                    else:
                        c1 = ctrl[0]
                        x = (1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * c1[0] + s * s * end[0]
                        y = (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * c1[1] + s * s * end[1]
                    cur.append((x, y))
                pos = end
                cur.append(pos)
            elif U == "A":
                v = nums(7)
                pos = (pos[0] + v[5], pos[1] + v[6]) if rel else (v[5], v[6])
                cur.append(pos)
            else:
                i += 1
        except (ValueError, IndexError):
            break
    if cur:
        out.append(cur)
    return [p for p in out if len(p) >= 2]


def svg_layers(svg, ids):
    """{id: [(points, closed)]} in SVG user units, transforms applied (layer + inner groups + elements)"""
    raw = open(svg, "r", encoding="utf-8", errors="ignore").read()
    res = {}
    for gid in ids:
        m = re.search(r'<g\b[^>]*\bid="%s"[^>]*>' % re.escape(gid), raw)
        if not m:
            log("FLAG SVG layer %s not found" % gid)
            res[gid] = []
            continue
        stack = [parse_tf(re.search(r'transform="([^"]*)"', m.group(0)).group(1)) if 'transform="' in m.group(0) else [1, 0, 0, 1, 0, 0]]
        shapes = []
        for tm in re.finditer(r"<(/?)(g|path|polygon|polyline|line|rect|circle|ellipse|image|use)\b([^>]*?)(/?)>", raw[m.end():]):
            close, tag, at, selfc = tm.groups()
            if tag == "g":
                if close:
                    stack.pop()
                    if not stack:
                        break
                else:
                    tr = re.search(r'transform="([^"]*)"', at)
                    stack.append(mul(stack[-1], parse_tf(tr.group(1))) if tr else stack[-1])
                    if selfc:
                        stack.pop()
                continue
            if close:
                continue
            A = dict(re.findall(r'([\w:-]+)="([^"]*)"', at))
            tmx = mul(stack[-1], parse_tf(A["transform"])) if "transform" in A else stack[-1]
            g = lambda k: float(A.get(k, 0) or 0)
            polys = []
            if tag == "path":
                for p in path_pts(A.get("d", "")):
                    polys.append((p, p[0] == p[-1]))
            elif tag in ("polygon", "polyline"):
                v = [float(x) for x in NUM.findall(A.get("points", ""))]
                p = list(zip(v[0::2], v[1::2]))
                polys.append((p, tag == "polygon"))
            elif tag == "line":
                polys.append(([(g("x1"), g("y1")), (g("x2"), g("y2"))], False))
            elif tag in ("rect", "image", "use"):
                x, y, w, h = g("x"), g("y"), g("width"), g("height")
                polys.append(([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True))
            elif tag in ("circle", "ellipse"):
                rx = g("r") or g("rx")
                ry = g("r") or g("ry")
                polys.append(([(g("cx") + rx * math.cos(a / 8.0 * math.pi), g("cy") + ry * math.sin(a / 8.0 * math.pi)) for a in range(17)], True))
            for p, cl in polys:
                shapes.append(([app(tmx, q) for q in p], cl, tag))
        res[gid] = shapes
        log("SVG layer %s: %d shapes" % (gid, len(shapes)))
    return res


def underlay(sh, mst, cv, scale, L, T, R, B):
    """masterplan print at 1:scale, SVG point cv in the middle of box L,T,R,B (mm); returns svg -> mm"""
    src, vb, mtx = mst
    u = s2v_f(mtx)[1]
    mmu = u * 1000.0 / scale
    hw, hh = (R - L) / 2.0 / mmu, (B - T) / 2.0 / mmu
    x0, y0 = cv[0] - hw, cv[1] - hh
    sp = src[0].rect
    kx, ky = sp.width / vb[2], sp.height / vb[3]
    clip = fitz.Rect(x0 * kx, y0 * ky, (cv[0] + hw) * kx, (cv[1] + hh) * ky) & sp
    if clip.is_empty:
        log("FLAG window outside the masterplan artboard")
        return lambda p: (L + (p[0] - x0) * mmu, T + (p[1] - y0) * mmu)
    L2, T2 = L + (clip.x0 / kx - x0) * mmu, T + (clip.y0 / ky - y0) * mmu
    sh.pg.show_pdf_page(fitz.Rect(L2 * PT, T2 * PT, (L2 + clip.width / kx * mmu) * PT, (T2 + clip.height / ky * mmu) * PT), src, 0, clip=clip, keep_proportion=False)
    # v1.4 (Aras 13 Dec 20:18 "do not change the masterplan"): no white wash, the masterplan print shows as it is
    return lambda p: (L + (p[0] - x0) * mmu, T + (p[1] - y0) * mmu)


# ---------------- diagrams ----------------
def d_site(cfg, ex, mst, out):
    """v1.1 (Aras 13 Dec 12:29 "both building needs to have separated plan and sections"; the N6 bodies stand ~350 m apart):
    one 1:500 window PER BODY, side by side, each centred on its body"""
    W, Hh = 801.0, 163.0
    sh = Sheet(W, Hh, 11)
    gs = body_groups(ex["slabs"])[:2]
    n_ = len(gs)
    wins = [(i * (W + 9.0) / n_, (i + 1) * (W + 9.0) / n_ - 9.0) for i in range(n_)]
    brk = cfg.get("site_break") if n_ == 2 else None
    if brk:                                                    # v1.7: no gap, one frame cut by a break line
        wins = [(0.0, W * brk), (W * brk, W)]
    svg = lay = None
    if mst:
        s2v, u = s2v_f(mst[2])
        svg = find_file("B19_setB_layers130svg.svg", [os.path.join(ROOT, "Assets", "plan_sources", "plan", "B19_setB_layers130svg.svg")]) or \
            find_file("B19_setB_layers123-son.svg", [os.path.join(ROOT, "Assets", "plan_sources", "plan", "B19_setB_layers123-son.svg")])
        lay = svg_layers(svg, ["araba_yolu", "paths", "hardscape_general_circulation", "bisiklet_yolu", "bisiklet_parki"]) if svg else {}
        if not svg:
            log("FLAG masterplan SVG not found: no circulation overlay")
    mpc = []                                                   # v1.6: building clusters of the person's masterplan layer (SVG units)
    if mst and svg and cfg.get("mp_layer"):
        shp = svg_layers(svg, [cfg["mp_layer"]]).get(cfg["mp_layer"], [])
        gap = 30.0 / u
        for pts, cl, tag in shp:
            b = [min(x for x, y in pts), min(y for x, y in pts), max(x for x, y in pts), max(y for x, y in pts)]
            for c_ in mpc:
                if b[0] <= c_[2] + gap and b[2] >= c_[0] - gap and b[1] <= c_[3] + gap and b[3] >= c_[1] - gap:
                    c_[0], c_[1], c_[2], c_[3] = min(c_[0], b[0]), min(c_[1], b[1]), max(c_[2], b[2]), max(c_[3], b[3])
                    break
            else:
                mpc.append(b)
        mpc.sort(key=lambda c_: -(c_[2] - c_[0]) * (c_[3] - c_[1]))
        log("site: masterplan layer %s: %d building clusters, sizes (m) %s" % (cfg["mp_layer"], len(mpc),
            ", ".join("%.0fx%.0f" % ((c_[2] - c_[0]) * u, (c_[3] - c_[1]) * u) for c_ in mpc[:4])))
        if len(mpc) < len(gs):
            log("FLAG masterplan layer %s has %d clusters for %d bodies: model centres used for the rest" % (cfg["mp_layer"], len(mpc), len(gs)))
    nent = 0
    for gi, (g, (L, R)) in enumerate(zip(gs, wins)):
        sv_pts = [to_survey(p, cfg) for P in g[4] for p in P]
        if mst:
            vpts = [s2v(p) for p in sv_pts]
            cv = ((min(p[0] for p in vpts) + max(p[0] for p in vpts)) / 2, (min(p[1] for p in vpts) + max(p[1] for p in vpts)) / 2)
            if gi < len(mpc):                                  # v1.6: largest body -> largest masterplan cluster, and so on
                c_ = mpc[gi]
                log("site body %d: centred on masterplan cluster (model centre was %.0f m off)" % (gi + 1,
                    math.hypot((c_[0] + c_[2]) / 2 - cv[0], (c_[1] + c_[3]) / 2 - cv[1]) * u))
                cv = ((c_[0] + c_[2]) / 2, (c_[1] + c_[3]) / 2)
                if (c_[3] - c_[1]) * u * 2 > Hh - 6:
                    log("FLAG site body %d: masterplan building %.0f m tall, window %.0f m" % (gi + 1, (c_[3] - c_[1]) * u, (Hh - 6) / 2))
            span = (max(p[0] for p in vpts) - min(p[0] for p in vpts)) * u
            if span * 1000.0 / 500 > R - L - 10:
                log("FLAG body %d spans %.0f m along the sheet: more than its 1:500 window (%.0f m)" % (gi + 1, span, (R - L - 10) * 0.5))
            fm = underlay(sh, mst, cv, 500, L, 0, R, Hh)
            tomm = (lambda f: (lambda p: f(s2v(p))))(fm)
            inwin = (lambda L_, R_: (lambda q: L_ - 5 <= q[0] <= R_ + 5 and -5 <= q[1] <= Hh + 5))(L, R)
            for gid, col, w, dash, fo in (("araba_yolu", C["car"], 0.25, None, 0.0), ("hardscape_general_circulation", C["ped"], 0.9, None, 0.18),
                                          ("paths", C["ped"], 0.35, "[2 1.2] 0", 0.0), ("bisiklet_yolu", C["bike"], 0.5, "[3 1.5] 0", 0.0)):
                n = 0
                for pts, cl, tag in lay.get(gid, []):
                    q = [fm(p) for p in pts]
                    if not any(inwin(x) for x in q):
                        continue
                    q = [(min(max(x, L), R), min(max(y, 0), Hh)) for x, y in q]          # keep inside this window
                    sh.line(q, col, w, closed=cl, fill=col if (fo and cl) else None, fo=fo, dash=dash, hand=False)
                    n += 1
                log("site body %d: %s %d shapes in the window" % (gi + 1, gid, n))
            n = 0
            for pts, cl, tag in lay.get("bisiklet_parki", []):
                q = [fm(p) for p in pts]
                cx_, cy_ = sum(x for x, y in q) / len(q), sum(y for x, y in q) / len(q)
                if L + 3 <= cx_ <= R - 3 and 3 <= cy_ <= Hh - 3:
                    n += 1
                    bike_icon(sh, cx_, cy_)
            log("site body %d: bike parks in the window: %d" % (gi + 1, n))
        else:
            xs, ys = [p[0] for p in sv_pts], [p[1] for p in sv_pts]
            k = 1000.0 / 500
            tomm = (lambda cx, cy, L_, R_: (lambda p: ((L_ + R_) / 2 + (p[0] - cx) * k, Hh / 2 - (p[1] - cy) * k)))(
                (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, L, R)
        inb = lambda q: g[0] - 1 <= q[0] <= g[2] + 1 and g[1] - 1 <= q[1] <= g[3] + 1
        if mst:                                                # v1.4: on the masterplan nothing of the model is drawn over it
            continue                                           # (buildings keep the masterplan's own colours)
        for z in [z for z in ex["zones"] if z["story"] == 0 and inb(z["polygon"][0])]:
            sh.line([tomm(to_survey(p, cfg)) for p in z["polygon"]], C["line"], 0.08, closed=True, fill=C[role_of(z, cfg["cats"])], hand=False)
        for P in g[4]:
            sh.line([tomm(to_survey(p, cfg)) for p in P], C["line"], 0.35, closed=True)
        for d in [d for d in ex["doors"] if d["story"] == 0 and d.get("exterior") and inb(d["centre"])]:
            x, y = tomm(to_survey(d["centre"], cfg))
            sh.line([(x - 1.6, y + 1.4), (x + 1.6, y + 1.4), (x, y - 1.4)], C["ped"], 0.2, closed=True, fill=C["ped"], hand=False)
            nent += 1
        if gi:
            sh.line([(L - 4.5, 4), (L - 4.5, Hh - 4)], C["line"], 0.25, hand=False)                 # window divider
    if brk:                                                    # v1.7: white strip + zig-zag break line at the seam
        xb = W * brk
        sh.pg.draw_rect(fitz.Rect((xb - 1.2) * PT, 0, (xb + 1.2) * PT, Hh * PT), color=None, fill=(1, 1, 1), overlay=True)
        zz = [(xb, 0), (xb, Hh / 2 - 6), (xb - 3, Hh / 2 - 3), (xb + 3, Hh / 2 + 3), (xb, Hh / 2 + 6), (xb, Hh)]
        sh.line(zz, C["line"], 0.3, hand=False)
        log("site: one frame with a break line at %.0f mm" % xb)
    log("site: %d windows, entrances %d" % (len(gs), nent))
    if mst:
        north(sh, W - 14, 18, 8, mst[2])
    legend(sh, 6, Hh - 22, [("ped", "pedestrian lines + paths", None), ("bike", "bike lanes + bike parks", "[3 1.5] 0"),
                            ("car", "car road (behind)", None)], ent=True)
    sh.save(out, "site")


def bike_icon(sh, x, y):
    sh.line([(x + 1.6 * math.cos(a / 6.0 * math.pi), y + 1.6 * math.sin(a / 6.0 * math.pi)) for a in range(13)], C["bike"], 0.2, closed=True, fill=C["white"], hand=False)
    for dx in (-0.65, 0.65):
        sh.line([(x + dx + 0.45 * math.cos(a / 4.0 * math.pi), y + 0.3 + 0.45 * math.sin(a / 4.0 * math.pi)) for a in range(9)], C["bike"], 0.15, hand=False)
    sh.line([(x - 0.65, y + 0.3), (x - 0.1, y - 0.5), (x + 0.65, y + 0.3)], C["bike"], 0.15, hand=False)


def north(sh, cx, cy, r, mtx):
    s2v, u = s2v_f(mtx)
    a, b = s2v((mtx[4], mtx[5])), s2v((mtx[4], mtx[5] + 1.0))
    nd = (b[0] - a[0], b[1] - a[1])
    ln = math.hypot(*nd) or 1.0
    nd = (nd[0] / ln, nd[1] / ln)
    tip, tail = (cx + nd[0] * r, cy + nd[1] * r), (cx - nd[0] * r, cy - nd[1] * r)
    sd = (-nd[1] * r * 0.35, nd[0] * r * 0.35)
    sh.line([tip, (tail[0] + sd[0], tail[1] + sd[1]), (cx, cy), (tail[0] - sd[0], tail[1] - sd[1])], C["title"], 0.25, closed=True, fill=C["title"], hand=False)
    sh.text(tip[0] + nd[0] * 4 - 1.2, tip[1] + nd[1] * 4 + 1.5, "N", 3.0, C["title"])


def legend(sh, x, y, rows, ent=False):
    for i, (k, s, dash) in enumerate(rows):
        yy = y + i * 5.0
        sh.line([(x, yy), (x + 9, yy)], C[k], 0.6, dash=dash, hand=False)
        sh.text(x + 11, yy + 1.0, s, 2.4)
    if ent:
        yy = y + len(rows) * 5.0
        sh.line([(x + 2.9, yy + 1.2), (x + 6.1, yy + 1.2), (x + 4.5, yy - 1.4)], C["ped"], 0.2, closed=True, fill=C["ped"], hand=False)
        sh.text(x + 11, yy + 1.0, "entrances", 2.4)


def d_corridor(cfg, ex, mst, out):
    W, Hh = 261.0, 43.0
    sh = Sheet(W, Hh, 12)
    if not mst:
        sh.text(4, 20, "masterplan print not cached", 3.0)
        sh.save(out, "corridor")
        return
    s2v, u = s2v_f(mst[2])
    vs = [s2v(c) for k, c in NODES]
    x0, x1 = min(v[0] for v in vs) - 130 / u, max(v[0] for v in vs) + 130 / u
    y0, y1 = min(v[1] for v in vs) - 70 / u, max(v[1] for v in vs) + 70 / u
    scale = max((x1 - x0) * u * 1000 / W, (y1 - y0) * u * 1000 / Hh)
    fm = underlay(sh, mst, ((x0 + x1) / 2, (y0 + y1) / 2), scale, 0, 0, W, Hh)
    hb = 115.0 / u
    for k, c in NODES:
        v = s2v(c)
        me = k == cfg["node"]
        a, b = fm((v[0] - hb, v[1] - 50 / u)), fm((v[0] + hb, v[1] + 50 / u))
        sh.line([a, (b[0], a[1]), b, (a[0], b[1])], C["ped"] if me else C["line"], 0.6 if me else 0.25, closed=True,
                fill=C["ped"] if me else None, fo=0.25)
        sh.text(a[0] + 0.8, a[1] - 1.0, k, 2.6 if me else 2.0, C["title"] if me else C["line"])
    log("corridor: 6 nodes at 1:%.0f, %s highlighted" % (scale, cfg["node"]))
    sh.save(out, "corridor")


def d_zones(cfg, ex, out):
    """ex6: one marker blob per role per body, size by area, placed at the role's area centroid; arrows between roles
    whose rooms touch (within 0.6 m)"""
    W, Hh = 261.0, 143.0
    sh = Sheet(W, Hh, 13)
    gs = body_groups(ex["slabs"])
    try:
        from shapely.geometry import Polygon
    except ImportError:
        Polygon = None
        log("FLAG shapely missing: zone touches read from boxes")
    nb = max(1, min(2, len(gs)))
    colw = W / nb
    for bi, g in enumerate(gs[:nb]):
        inb = [z for z in ex["zones"] if all(g[0] - 1 <= p[0] <= g[2] + 1 and g[1] - 1 <= p[1] <= g[3] + 1 for p in z["polygon"][:1])]
        roles = {}
        for z in inb:
            r = role_of(z, cfg["cats"])
            xs, ys = [p[0] for p in z["polygon"]], [p[1] for p in z["polygon"]]
            a = z["area"]
            q = roles.setdefault(r, [0.0, 0.0, 0.0, []])
            q[0] += a
            q[1] += a * sum(xs) / len(xs)
            q[2] += a * sum(ys) / len(ys)
            q[3].append(z)
        if not roles:
            continue
        sx, sy = (colw - 30) / max(1.0, g[2] - g[0]), (Hh - 45) / max(1.0, g[3] - g[1])
        k = min(sx, sy)
        ox, oy = bi * colw + (colw - (g[2] - g[0]) * k) / 2, 18 + (Hh - 45 - (g[3] - g[1]) * k) / 2
        P = lambda x, y: (ox + (x - g[0]) * k, oy + (g[3] - y) * k)
        tot = sum(v[0] for v in roles.values())
        cen = {}
        for r, (a, mx, my, zz) in sorted(roles.items(), key=lambda kv: -kv[1][0]):
            cx_, cy_ = P(mx / a, my / a)
            rad = max(6.0, math.sqrt(a / tot) * min(colw, Hh) * 0.42)
            # v1.5 (Aras 13 Dec 17:44 "dont cut it off half"): blob stays whole inside its body column and the page
            rad = min(rad, (colw - 6) / (2 * 1.25 * 1.12), (Hh - 40) / (2 * 0.85 * 1.12))
            hx, hy = rad * 1.25 * 1.12, rad * 0.85 * 1.12
            cx_ = min(max(cx_, bi * colw + 3 + hx), (bi + 1) * colw - 3 - hx)
            cy_ = min(max(cy_, 16 + hy), Hh - 22 - hy)
            pts = [(cx_ + rad * (1 + sh.rnd.uniform(-0.12, 0.12)) * math.cos(t_ / 14.0 * math.pi) * 1.25,
                    cy_ + rad * (1 + sh.rnd.uniform(-0.12, 0.12)) * math.sin(t_ / 14.0 * math.pi) * 0.85) for t_ in range(28)]
            sh.line(pts, C["line"], 0.3, closed=True, fill=C[r], fo=0.75)
            cen[r] = (cx_, cy_)
            s1, s2 = ROLE_NAME[r], u"%d m2" % round(a)
            sh.text(cx_ - sh.tw(s1, 2.6) / 2, cy_, s1, 2.6, C["line"])
            sh.text(cx_ - sh.tw(s2, 2.2) / 2, cy_ + 3.6, s2, 2.2, C["line"])
        pairs = set()
        rl = list(roles.items())
        for i in range(len(rl)):
            for j in range(i + 1, len(rl)):
                hit = False
                for za in rl[i][1][3]:
                    for zb in rl[j][1][3]:
                        if za["story"] != zb["story"]:
                            continue
                        if Polygon:
                            try:
                                hit = Polygon(za["polygon"]).buffer(0).distance(Polygon(zb["polygon"]).buffer(0)) <= 0.6
                            except Exception:
                                hit = False
                        else:
                            ax = [p[0] for p in za["polygon"]]; ay = [p[1] for p in za["polygon"]]
                            bx = [p[0] for p in zb["polygon"]]; by = [p[1] for p in zb["polygon"]]
                            hit = min(ax) <= max(bx) + 0.6 and min(bx) <= max(ax) + 0.6 and min(ay) <= max(by) + 0.6 and min(by) <= max(ay) + 0.6
                        if hit:
                            break
                    if hit:
                        break
                if hit:
                    pairs.add((rl[i][0], rl[j][0]))
        for a_, b_ in pairs:
            pa, pb = cen[a_], cen[b_]
            d = math.hypot(pb[0] - pa[0], pb[1] - pa[1]) or 1.0
            ux, uy = (pb[0] - pa[0]) / d, (pb[1] - pa[1]) / d
            sh.arrow((pa[0] + ux * 5, pa[1] + uy * 5), (pb[0] - ux * 5, pb[1] - uy * 5), C["ped"], 0.35, 1.8)
        bn = cfg.get("bodies") or cfg.get("body_names") or []
        sh.text(bi * colw + 4, 10, bn[bi] if bi < len(bn) else u"body %d" % (bi + 1), 3.2, C["title"])   # v1.4: no N6 names on other boards
        log("zones: body %d roles %s, %d touching pairs" % (bi + 1, ", ".join("%s %d m2" % (r, v[0]) for r, v in roles.items()), len(pairs)))
    if len(gs) > 1:
        sh.arrow((colw - 10, Hh - 12), (colw + 10, Hh - 12), C["ped"], 0.5, 2.2)
        dist = math.hypot((gs[0][0] + gs[0][2]) / 2 - (gs[1][0] + gs[1][2]) / 2, (gs[0][1] + gs[0][3]) / 2 - (gs[1][1] + gs[1][3]) / 2)
        s = u"%d m apart" % round(dist)
        sh.text(colw - sh.tw(s, 2.4) / 2, Hh - 15, s, 2.4)
    sh.text(4, Hh - 4, u"blob = all rooms of one role, size by area  |  arrow = rooms of the two roles touch", 2.2)
    sh.save(out, "zones")


def bodyname(i):
    """body label for the diagrams (largest first, as the board script's fallback order)"""
    nm = CFGD.get("bodies") or []
    return nm[i] if i < len(nm) else u"BODY %d" % (i + 1)


def d_axo(cfg, ex, out):
    """ex5 / ex8: floors pulled apart, zones in role colours, stairs + lifts as dashed links; largest body"""
    W, Hh = 193.5, 190.0
    sh = Sheet(W, Hh, 14)
    gs = body_groups(ex["slabs"])[:2]
    nb = len(gs)
    stories = sorted(set(z["story"] for z in ex["zones"]))
    ang = math.radians(30)
    iso = lambda x, y, lvl: ((x - y) * math.cos(ang), (x + y) * math.sin(ang) + lvl)          # v1.1: upper floors drawn higher
    bh = (Hh - 30.0) / nb
    for gi, g in enumerate(gs):
        top = 18 + gi * bh + 8
        sh.text(8, top - 3, bodyname(gi), 2.8, C["title"])
        sel = lambda z: g[0] - 1 <= z["polygon"][0][0] <= g[2] + 1 and g[1] - 1 <= z["polygon"][0][1] <= g[3] + 1
        # v1.5 (Aras 13 Dec: axo drawn tiny): only this body's floors, smaller lift between them -> fills its box
        stories = sorted(set(z["story"] for z in ex["zones"] if sel(z))) or [0]
        gap = max(g[2] - g[0], g[3] - g[1]) * 0.28
        allp = [iso(x, y, i * gap) for i, s in enumerate(stories) for x, y in ((g[0], g[1]), (g[2], g[1]), (g[2], g[3]), (g[0], g[3]))]
        xs, ys = [p[0] for p in allp], [p[1] for p in allp]
        k = min((W - 16) / (max(xs) - min(xs)), (bh - 14) / (max(ys) - min(ys)))
        T = (lambda mx, my, k_, top: (lambda p: (8 + (p[0] - mx) * k_, top + (my - p[1]) * k_)))(min(xs), max(ys), k, top)
        for i, s in enumerate(stories):
            for z in sorted([z for z in ex["zones"] if z["story"] == s and sel(z)], key=lambda z: -sum(p[0] + p[1] for p in z["polygon"]) / len(z["polygon"])):
                sh.line([T(iso(x, y, i * gap)) for x, y in z["polygon"]], C["line"], 0.15, closed=True, fill=C[role_of(z, cfg["cats"])], fo=0.92, hand=False)
            sn = next((st["name"] for st in ex["stories"] if st["index"] == s), "floor %d" % s)
            p = T(iso(g[0], g[3], i * gap))
            sh.text(p[0] - 2, p[1] + 6, sn, 2.6, C["title"])
        for v in ex.get("vertical", []):
            b = v["box"]
            if not (g[0] - 1 <= b[0] <= g[2] + 1 and g[1] - 1 <= b[1] <= g[3] + 1):
                continue
            cx_, cy_ = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            if len(stories) > 1:
                sh.line([T(iso(cx_, cy_, 0)), T(iso(cx_, cy_, (len(stories) - 1) * gap))], C["ped"], 0.5, dash="[1.5 1] 0", hand=False)
    roles = sorted(set(role_of(z, cfg["cats"]) for z in ex["zones"]), key=list(ROLE_NAME).index)
    for i, r in enumerate(roles):
        x, y = 8 + (i % 3) * 62, Hh - 12 + (i // 3) * 5
        sh.line([(x, y - 2), (x + 5, y - 2), (x + 5, y + 1), (x, y + 1)], C["line"], 0.1, closed=True, fill=C[r], hand=False)
        sh.text(x + 7, y + 0.8, ROLE_NAME[r], 2.2)
    sh.text(8, 8, u"floors pulled apart  |  dashed = stairs + lifts", 2.4)
    log("zone axo: %d bodies, %d floors, %d roles" % (nb, len(stories), len(roles)))
    sh.save(out, "zone_axo")


def people_clips():
    """standing people from UEBAN_AST.svg: the bottom-left block of single figures, found by blank rows / columns"""
    ast = find_file("UEBAN_AST.svg", [os.path.join(ROOT, "Assets", "plan_sources", "UEBAN_AST.svg")])
    if not ast:
        log("FLAG UEBAN_AST.svg not found under Downloads: users drawn as counts only")
        return None, []
    d = fitz.open(ast)
    pdf = fitz.open("pdf", d.convert_to_pdf())
    pg = pdf[0]
    R = pg.rect
    blk = fitz.Rect(0, R.height * 0.61, R.width * 0.24, R.height)          # bottom-left figure block (13 Dec file)
    z = 0.5
    pix = pg.get_pixmap(matrix=fitz.Matrix(z, z), clip=blk, alpha=False)
    w, h, sa = pix.width, pix.height, pix.samples
    dark = lambda x, y: sa[(y * w + x) * 3] < 90
    rows, inr, y0 = [], False, 0
    for y in range(h):
        on = any(dark(x, y) for x in range(0, w, 2))
        if on and not inr:
            inr, y0 = True, y
        elif not on and inr:
            inr = False
            if y - y0 > 15:
                rows.append((y0, y))
    figs = []
    for (a, b) in rows:
        inc, x0 = False, 0
        for x in range(w):
            on = any(dark(x, y) for y in range(a, b, 2))
            if on and not inc:
                inc, x0 = True, x
            elif not on and inc:
                inc = False
                if x - x0 > 4:
                    figs.append(fitz.Rect(blk.x0 + x0 / z, blk.y0 + a / z, blk.x0 + x / z, blk.y0 + b / z))
    log("people: %d figures found in UEBAN_AST.svg" % len(figs))
    return pdf, figs


def d_users(cfg, out):
    W, Hh = 261.0, 143.0
    sh = Sheet(W, Hh, 15)
    rows = cfg["users"]
    if not rows:
        log("FLAG users: no user groups for this building yet (ask Aras): no users diagram")
        return
    pdf, figs = people_clips()
    rh = (Hh - 22) / len(rows)
    fi = 0
    for i, row in enumerate(rows):
        nm, n = row[0], row[1]
        y = 10 + i * rh
        if n is None:                                   # v1.3: group + its rooms, no head count (not sourced)
            sh.text(4, y + rh * 0.45, nm, 2.8, C["title"])
            sh.text(4, y + rh * 0.85, row[2] if len(row) > 2 else u"", 2.2, C["line"])
            nf, x = 2, 200
        else:
            sh.text(4, y + rh * 0.62, nm, 2.8, C["line"])
            s = u"%d" % n
            sh.text(78 - sh.tw(s, 3.4), y + rh * 0.62, s, 3.4, C["title"])
            nf = int(math.ceil(n / 10.0))
            x = 84
        for j in range(nf):
            if figs:
                r = figs[fi % len(figs)]
                fi += 1
                hmm = rh * 0.85
                wmm = hmm * r.width / r.height
                sh.pg.show_pdf_page(fitz.Rect(x * PT, (y + rh - hmm) * PT, (x + wmm) * PT, (y + rh) * PT), pdf, 0, clip=r)
                x += wmm + 1.2
            else:
                sh.line([(x, y + rh * 0.3), (x, y + rh)], C["line"], 0.6)
                x += 4
    sh.text(4, Hh - 4, cfg["users_note"], 2.2)
    log("users: %d groups, %d people" % (len(rows), sum(r[1] or 0 for r in rows)))
    sh.save(out, "users")


def d_idea(cfg, out):
    """ex4: four small hand sketches, each one rule + its caption (RULES)"""
    W, Hh = 261.0, 143.0
    sh = Sheet(W, Hh, 16)
    cw, ch = W / 2, Hh / 2
    if not cfg["rules"]:
        log("FLAG idea: no rules for this building yet (ask Aras): no idea diagram")
        return
    for i, (kind, cap) in enumerate(cfg["rules"]):
        ox, oy = (i % 2) * cw, (i // 2) * ch
        L, T, R, B = ox + 10, oy + 8, ox + cw - 10, oy + ch - 16
        mx, gy = (L + R) / 2, B - 6
        if kind == "flood":
            sh.line([(L, gy), (R, gy)], C["line"], 0.4)
            wy = gy - 6
            sh.line([(L + 2 + k * 4, wy + (1 if k % 2 else -1)) for k in range(12)], C["water"], 0.5)
            sh.line([(L, gy - 14), (R, gy - 14)], C["water"], 0.3, dash="[2 1.5] 0")
            sh.text(L, gy - 15.5, "flood level", 2.2, C["water"])
            sh.arrow((R - 30, gy - 14), (R - 30, gy - 22), C["ped"], 0.35, 1.5)
            sh.text(R - 28, gy - 17, "+1.50 m", 2.2, C["ped"])
            sh.line([(R - 26, gy - 22), (R - 2, gy - 22), (R - 2, gy - 40), (R - 26, gy - 40)], C["line"], 0.45, closed=True, fill=C["controlled"], fo=0.8)
            sh.line([(R - 24, gy), (R - 24, gy - 22)], C["line"], 0.3)
            sh.line([(R - 4, gy), (R - 4, gy - 22)], C["line"], 0.3)
        elif kind == "split":
            sh.line([(L + 4, T + 10), (L + 44, T + 10), (L + 44, T + 34), (L + 4, T + 34)], C["line"], 0.45, closed=True, fill=C["calm"], fo=0.85)
            sh.line([(R - 44, T + 8), (R - 4, T + 8), (R - 4, T + 36), (R - 44, T + 36)], C["line"], 0.45, closed=True, fill=C["controlled"], fo=0.85)
            sl = cfg.get("split_labels") or (u"public", u"lab")
            sh.text(L + 8, T + 23, sl[0], 2.6)
            sh.text(R - 38, T + 23, sl[1], 2.6)
            for k_ in range(3):
                sh.arrow((L - 6, T + 14 + k_ * 7), (L + 3, T + 16 + k_ * 7), C["ped"], 0.3, 1.4)
            sh.line([(R - 49, T + 6), (R - 49, T + 38)], C["title"], 0.6, dash="[1.5 1] 0")
            sh.text(R - 56, T + 44, sl[2] if len(sl) > 2 else u"controlled", 2.2, C["title"])
        elif kind == "greenhouse":
            sh.line([(L + 4, T + 12), (L + 40, T + 12), (L + 40, T + 36), (L + 4, T + 36)], C["line"], 0.45, closed=True, fill=C["controlled"], fo=0.85)
            sh.line([(L + 40, T + 21), (R - 44, T + 21), (R - 44, T + 27), (L + 40, T + 27)], C["line"], 0.3, closed=True, fill=C["circ"])
            for k_ in range(3):
                x0 = R - 44 + k_ * 14
                sh.line([(x0, T + 36), (x0, T + 20), (x0 + 6, T + 13), (x0 + 12, T + 20), (x0 + 12, T + 36)], C["green"], 0.4, fill=C["green"], fo=0.25, closed=True)
            sh.text(L + 12, T + 26, "labs", 2.6)
            sh.text(R - 40, T + 42, "greenhouses", 2.2, C["green"])
        elif kind == "axis":
            sh.line([(L, (T + B) / 2), (R, (T + B) / 2)], C["title"], 0.3, dash="[3 2] 0")
            sh.line([(L + 2, T + 12), (L + 46, T + 12), (L + 46, T + 38), (L + 2, T + 38)], C["line"], 0.45, closed=True, fill=C["controlled"], fo=0.85)
            sh.line([(R - 34, T + 18), (R - 2, T + 18), (R - 2, T + 32), (R - 34, T + 32)], C["line"], 0.45, closed=True, fill=C["calm"], fo=0.85)
            sh.arrow((L + 50, T + 25), (R - 38, T + 25), C["ped"], 0.4, 1.8)
        sh.text(L, oy + ch - 6, cap, 2.6, C["title"])
        sh.text(L - 6, T + 2, "%d" % (i + 1), 3.4, C["title"])
    log("idea sketches: %d (%s)" % (len(cfg["rules"]), "; ".join(c for k, c in cfg["rules"])))
    sh.save(out, "idea")


def main():
    who = sys.argv[sys.argv.index("--who") + 1].lower() if "--who" in sys.argv else "n6"
    if who not in WHO:
        raise SystemExit("STOP: --who must be one of %s" % ", ".join(WHO))
    cfg = WHO[who]
    CFGD.update(cfg)
    log("Bergama personal diagrams %s  %s  who %s  font %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S"), who, FONT or "FLAG none (Helvetica)"))
    out = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "personal_boards")) else ()), "output", "personal_boards", who, "diagrams")
    ex = load_export(who)
    mst = master()
    for nm, fn in (("site", lambda: d_site(cfg, ex, mst, out)), ("corridor", lambda: d_corridor(cfg, ex, mst, out)),
                   ("idea", lambda: d_idea(cfg, out)), ("zones", lambda: d_zones(cfg, ex, out)),
                   ("zone_axo", lambda: d_axo(cfg, ex, out)), ("users", lambda: d_users(cfg, out))):
        try:
            fn()
        except Exception as e_:
            import traceback
            log("FLAG %s not made: %s" % (nm, traceback.format_exc()[-600:]))
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    with open(os.path.join(ROOT, "logs", "personal_diagrams_%s_%s.txt" % (who, time.strftime("%Y-%m-%d_%H%M"))), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
    print("FLAG lines: %d   output: %s" % (sum(1 for x in LOG if "FLAG" in x), out))


if __name__ == "__main__":
    main()
