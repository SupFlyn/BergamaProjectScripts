# -*- coding: utf-8 -*-
"""Bergama four-season cut v1 (23 Dec 2026), made from zero: ONE Archicad section through the stepped terrace and the
reed bed, shown in winter, spring, summer and autumn, plus the same cut at true heights with all levels together.

Aras 23 Dec 2026: "i want four season cut that shows the height difference between seasons, also trees should change
colours, style is the archicad section style we can update the style for all of our sections at one go"; "you can
exaggarate the heights"; "one season at least it should overflow to the stepped terraces"; "make the water act realistic".

Works ONLY in a COPY of the proposal file whose name holds "four_seasons" (its own Archicad window). The master and its
linked files are never touched.
  py -3 bergama_four_seasons_v1.py --port N            everything: read ground, levels, plants, sections, PDF
  py -3 bergama_four_seasons_v1.py --port N --lines    only the clean lines per season for the water diagram (geometry.json + SVG, changes nothing)
  py -3 bergama_four_seasons_v1.py --port N --probe    only prints the plants on the cut and their settings (changes nothing)
  py -3 bergama_four_seasons_v1.py --port N --only winter    only this cut (winter, spring, summer, autumn, true), the others stay as published
  py -3 bergama_four_seasons_v1.py --sheet             only puts the published cuts together again (no Archicad)
Running it again removes what the last run made and makes it new.

How it works
 1 ground line = the highest cut edge of the model's meshes, slabs, stairs and walls on the line, read from the open file
 2 real water level per season = Manning on that ground line, flow from kit/Data/four_seasons_v1.json
 3 drawn level = bed + depth x factor (one factor for all seasons, written on the drawing); the true cut has no factor
 4 water = one flat level, filling everything lower that is joined to the deepest point of the river
 5 plants near the cut are copied once per season on their own layer, with that season's colour; the originals are hidden
 6 colours and line thickness come from kit/Data/element_pens_v7.json, pen set and view options from kit/Data/section_view.json
Out: Downloads/Bergama/output/four_seasons/ (one PDF per cut, the A0 sheet, a PNG, METHODS.txt, levels.json)"""
import bisect, json, math, os, re, sys, time, urllib.request

VERSION = "v1"
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT = os.path.join(ROOT, "output", "four_seasons")
LOGD = os.path.join(ROOT, "logs")
STATE = os.path.join(OUT, "state.json")
PRE = u"FS "                                  # every name this script makes starts with it
MASTER = u"Bergama blank four seasons"
PAGE = (1300.0, 900.0)                        # scratch layout, mm
STEP = 0.02                                   # m, spacing of the ground line
HIDE = ("BGA Water -", "BGA Greenery", "BGA SEO", "BG reg", "BGA ?", "BGA People")   # layers off in these sections
HIDE_IN = ("Ground view", "Excavation", "Marker")
NOT_GROUND = HIDE + ("BGA Proposal - canopies",)
MARK = {"red": 1.0, "green": 0.0, "blue": 1.0}    # two marks above the picture tell where the drawing lies on its page
LOG, URL = [], [None]


def log(s):
    LOG.append(s)
    print(s, flush=True)


# ------------------------------------------------------------------ Archicad
def _post(body, timeout=1800.0):
    req = urllib.request.Request(URL[0], json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as f:
        return json.loads(f.read().decode("utf-8"))


def t(name, params=None, timeout=7200.0):
    r = _post({"command": "API.ExecuteAddOnCommand", "parameters": {"addOnCommandId": {
        "commandNamespace": "TapirCommand", "commandName": name}, "addOnCommandParameters": params or {}}}, timeout)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
    if isinstance(rr, dict) and rr.get("error"):
        raise RuntimeError("Tapir %s: %s" % (name, json.dumps(rr["error"])[:300]))
    return rr


def tf(name, params=None, what=""):
    try:
        return t(name, params)
    except Exception as ex:
        log("FLAG %s (%s): %s" % (what or name, name, str(ex)[:250]))
        return None


def api(name, params=None):
    r = _post(dict({"command": name}, **({"parameters": params} if params is not None else {})))
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    return r.get("result") or {}


def tree(kind, name=None):
    out = []

    def walk(n, depth):
        ni = n.get("navigatorItem", n)
        out.append((depth, ni))
        for c in ni.get("children", []) or []:
            walk(c, depth + 1)
    nt = dict({"type": kind}, **({"name": name} if name else {}))
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": nt})["navigatorTree"]["rootItem"], 0)
    return out


def ids_of(r):
    return [e["elementId"] for e in (r or {}).get("elements", []) if isinstance(e, dict) and e.get("elementId")]


def chunks(a, n):
    for i in range(0, len(a), n):
        yield a[i:i + n]


def attrs(ty):
    return dict((a.get("name"), a) for a in t("GetAttributesByType", {"attributeType": ty}).get("attributes") or [])


def connect():
    if "--port" not in sys.argv:
        raise SystemExit("STOP: give --port of the Archicad window that holds the four_seasons copy")
    URL[0] = "http://127.0.0.1:%d" % int(sys.argv[sys.argv.index("--port") + 1])
    nm = (t("GetProjectInfo").get("projectName") or "").strip()
    if "four_seasons" not in nm.lower():
        raise SystemExit("STOP: this port has %r open, not the four_seasons copy" % nm)
    log("open file: %s" % nm)
    tf("SetDialogAutoClose", {"enabled": True}, "dialogs close themselves")
    return nm


# ------------------------------------------------------------------ data
def data(name):
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, "..", "Data", name), os.path.join(here, name), os.path.join(ROOT, "kit", "Data", name)):
        if os.path.exists(p):
            return json.load(open(p, encoding="utf-8"))
    raise SystemExit("STOP: kit/Data/%s not found beside the script" % name)


def origin(C):
    for p in (os.path.join(ROOT, "cached", "linked_buildings", "master_links.json"),
              os.path.join(ROOT, "cached", "linked_buildings", "master_links.json")):
        if os.path.exists(p):
            o = json.load(open(p, encoding="utf-8")).get("origin")
            if o:
                return tuple(o)
    log("FLAG master_links.json not found: origin %s used" % C["origin_fallback"])
    return tuple(C["origin_fallback"])


class Line(object):
    """the cut in model metres. d = metres from its left end in the picture; px(d) = Archicad's own x in the section window"""
    def __init__(self, C, O):
        a, b = [tuple(p[i] - O[i] for i in (0, 1)) for p in (C["line"]["north"], C["line"]["south"])]
        ux, uy = b[0] - a[0], b[1] - a[1]
        look = C["line"]["look"]
        if (-uy * look[0] + ux * look[1]) <= 0:       # Archicad looks to the left of start -> end
            a, b = b, a
        self.a, self.b = a, b
        self.L = math.hypot(b[0] - a[0], b[1] - a[1])
        self.u = ((b[0] - a[0]) / self.L, (b[1] - a[1]) / self.L)
        self.n = (-self.u[1], self.u[0])
        self.x0 = a[0] * self.u[0] + a[1] * self.u[1]
        self.depth = C["line"]["depth_m"]

    def at(self, x, y):
        dx, dy = x - self.a[0], y - self.a[1]
        return dx * self.u[0] + dy * self.u[1], dx * self.n[0] + dy * self.n[1]

    def px(self, d):
        return self.x0 + d

    def point(self, d):
        return self.a[0] + self.u[0] * d, self.a[1] + self.u[1] * d


def _box3(o):
    if isinstance(o, dict):
        k = dict((a.lower(), v) for a, v in o.items())
        if all(isinstance(k.get(q), (int, float)) for q in ("xmin", "ymin", "xmax", "ymax")):
            return k["xmin"], k["ymin"], k["xmax"], k["ymax"]
        for v in o.values():
            r = _box3(v)
            if r:
                return r
    return None


def ground(LN):
    """height of the built ground every STEP m along the line"""
    lay = dict((a["index"], n) for n, a in attrs("Layer").items())
    hit = []
    for ty in ("Mesh", "Slab", "Stair", "Wall"):
        el = t("GetElementsByType", {"elementType": ty}).get("elements", [])
        n = 0
        for part in chunks(el, 500):
            bx = t("Get3DBoundingBoxes", {"elements": part}).get("boundingBoxes3D") or []
            near = []
            for e, b in zip(part, bx):
                b = _box3(b)
                if not b:
                    continue
                q = [LN.at(x, y) for x in (b[0], b[2]) for y in (b[1], b[3])]
                if min(v for _d, v in q) <= 0 <= max(v for _d, v in q) and max(d for d, _v in q) >= 0 and min(d for d, _v in q) <= LN.L:
                    near.append(e)
            if near:
                for e, dt in zip(near, t("GetDetailsOfElements", {"elements": near}).get("detailsOfElements") or []):
                    L = lay.get(dt.get("layerIndex"), "")
                    if not L.startswith(NOT_GROUND) and not any(s in L for s in HIDE_IN):
                        hit.append(e)
                        n += 1
        log("ground: %-5s %5d in the file, %3d on the line" % (ty, len(el), n))
    N = int(round(LN.L / STEP)) + 1
    D = [i * STEP for i in range(N)]
    Z = [None] * N
    for part in chunks(hit, 20):
        for g in t("Get3DGeometryOfElements", {"elements": part}).get("geometries3D") or []:
            for b in (g or {}).get("bodies") or []:
                V = [LN.at(v["x"], v["y"]) + (v["z"],) for v in b["vertices"]]
                if not V or min(v[1] for v in V) > 0 or max(v[1] for v in V) < 0:
                    continue
                for p in b.get("polygons") or b.get("faces") or []:
                    X = []
                    for ring in [p["vertexIds"]] + [h["vertexIds"] for h in p.get("holes") or []]:
                        for i in range(len(ring)):
                            q, r = V[ring[i - 1]], V[ring[i]]
                            if (q[1] <= 0) != (r[1] <= 0):
                                f = q[1] / (q[1] - r[1])
                                X.append((q[0] + f * (r[0] - q[0]), q[2] + f * (r[2] - q[2])))
                    X.sort()
                    for (d0, z0), (d1, z1) in zip(X[::2], X[1::2]):
                        for i in range(max(0, int(math.ceil((d0 - 1e-6) / STEP))), min(N - 1, int((d1 + 1e-6) / STEP)) + 1):
                            z = z0 if d1 - d0 < 1e-6 else z0 + (z1 - z0) * min(1.0, max(0.0, (D[i] - d0) / (d1 - d0)))
                            if Z[i] is None or z > Z[i]:
                                Z[i] = z
    miss = [D[i] for i in range(N) if Z[i] is None]
    if len(miss) > N * 0.2:
        raise RuntimeError("STOP: the model has no ground on %.0f %% of the line" % (100.0 * len(miss) / N))
    if miss:
        log("FLAG ground: no built ground at %.1f m of the line (first at %.1f m from the left): joined straight across" % (len(miss) * STEP, miss[0]))
        ok = [i for i in range(N) if Z[i] is not None]
        for i in range(N):
            if Z[i] is None:
                k = bisect.bisect(ok, i)
                a, b = ok[max(0, k - 1)], ok[min(k, len(ok) - 1)]
                Z[i] = Z[a] if a == b else (Z[a] + (Z[b] - Z[a]) * (i - a) / float(b - a) if a < i < b else Z[a])
    return D, Z


def outline(D, Z, tol=0.006):
    """the ground line with true vertical risers and only the points it needs"""
    P = [(D[0], Z[0])]
    for i in range(1, len(D)):
        if abs(Z[i] - Z[i - 1]) > 0.04:
            m = (D[i] + D[i - 1]) / 2.0
            P += [(m, Z[i - 1]), (m, Z[i])]
        P.append((D[i], Z[i]))

    out, stack, keep = [], [(0, len(P) - 1)], {0, len(P) - 1}
    while stack:
        a, b = stack.pop()
        (xa, ya), (xb, yb) = P[a], P[b]
        L = math.hypot(xb - xa, yb - ya) or 1e-9
        w, k = 0.0, None
        for i in range(a + 1, b):
            e = abs((P[i][0] - xa) * (yb - ya) - (P[i][1] - ya) * (xb - xa)) / L
            if e > w:
                w, k = e, i
        if k is not None and w > tol:
            keep.add(k)
            stack += [(a, k), (k, b)]
    return [P[i] for i in sorted(keep)]


# ------------------------------------------------------------------ water
def wet(D, Z, i0, h):
    """first and last wet point: everything under h that is joined to the deepest point i0"""
    a = b = i0
    while a > 0 and Z[a - 1] < h:
        a -= 1
    while b < len(Z) - 1 and Z[b + 1] < h:
        b += 1
    return a, b


def manning(D, Z, i0, h, n, S):
    a, b = wet(D, Z, i0, h)
    A = sum(h - Z[i] for i in range(a, b + 1)) * STEP
    P = sum(math.hypot(STEP, min(h, Z[i]) - min(h, Z[i - 1])) for i in range(max(1, a), min(len(Z), b + 2)))
    return A * (A / P) ** (2.0 / 3.0) * S ** 0.5 / n if A > 0 else 0.0


def levels(C, D, Z):
    r = C["river_part_m"]
    i0 = min((i for i in range(len(D)) if r[0] <= D[i] <= r[1]), key=lambda i: Z[i])
    bed, W = Z[i0], []
    for s in C["seasons"] + [dict(C["flood"], key="flood")]:
        lo, hi = bed, bed + 6.0
        for _ in range(45):
            m = (lo + hi) / 2.0
            lo, hi = (m, hi) if manning(D, Z, i0, m, C["flow"]["manning_n"], C["flow"]["slope"]) < s["q_m3s"] else (lo, m)
        dp = hi - bed
        W.append(dict(s, depth=dp, level=hi, drawn=bed + dp * C["factor"]))
    low = next(w for w in W if w["key"] == "summer")
    for w in W:
        w["above_summer"] = w["level"] - low["level"]
        a, b = wet(D, Z, i0, w["drawn"])
        log("water %-7s flow %7.2f m3/s  level +%.2f  depth %.2f m  drawn +%.2f, %.1f m wide" % (
            w["key"], w["q_m3s"], w["level"], w["depth"], w["drawn"], D[b] - D[a]))
    return i0, bed, W


def water_ring(D, Z, i0, h):
    a, b = wet(D, Z, i0, h)
    P = outline(D[a:b + 1], Z[a:b + 1])
    return [(D[a], h)] + P + [(D[b], h)]


# ------------------------------------------------------------------ drawing in a section window (sizes in printed mm)
def rgb(h):
    return {"red": int(h[0:2], 16) / 255.0, "green": int(h[2:4], 16) / 255.0, "blue": int(h[4:6], 16) / 255.0}


def mix(h, k):
    """colour h, k = share kept, the rest white"""
    return "".join("%02X" % int(round(255 - (255 - int(h[i:i + 2], 16)) * k)) for i in (0, 2, 4))


def text_w(s, h, bold=False):          # printed width, measured on the canopy board PDF
    return sum(0.3 if c == " " else (0.85 if c.isupper() or c.isdigit() else 0.7) for c in s) * h * (1.08 if bold else 1.0)


class Pen(object):
    def __init__(self, LN, scale):
        self.LN, self.k, self.h, self.tx = LN, scale / 1000.0, [], []      # k = metres per printed mm

    def poly(self, pts, col):
        self.h.append({"showArea": False, "contourPenIndex": 0, "drawIndex": 14, "coordinates": [{"x": self.LN.px(d), "y": z} for d, z in pts],
                       "foregroundColor": col if isinstance(col, dict) else rgb(col),
                       "backgroundColor": col if isinstance(col, dict) else rgb(col)})

    def line(self, a, b, col, mm, cap=False):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-6:
            return
        w = mm * self.k / 2.0
        ex, ey = (b[0] - a[0]) / L * w, (b[1] - a[1]) / L * w
        c = 1.0 if cap else 0.0
        a, b = (a[0] - ex * c, a[1] - ey * c), (b[0] + ex * c, b[1] + ey * c)
        self.poly([(a[0] - ey, a[1] + ex), (b[0] - ey, b[1] + ex), (b[0] + ey, b[1] - ex), (a[0] + ey, a[1] - ex)], col)

    def dash(self, a, b, col, mm, on=6.0, off=3.0):
        n = max(1, int((b[0] - a[0]) / ((on + off) * self.k)))
        for i in range(n + 1):
            d0 = a[0] + i * (on + off) * self.k
            d1 = min(b[0], d0 + on * self.k)
            if d1 > d0:
                self.line((d0, a[1]), (d1, a[1]), col, mm)

    def text(self, d, z, s, mm, bold=False, align="left"):
        """z = foot of the letters; with the anchor LeftBottom they stand 0.343 heights above the given point (measured in the winter PDF)"""
        w = text_w(s, mm, bold) * self.k
        d -= {"left": 0.0, "center": w / 2.0, "right": w}[align]
        self.tx.append({"coordinate": {"x": self.LN.px(d), "y": z - 0.343 * mm * self.k, "z": 0}, "text": s, "height": mm,
                        "pen": 1, "drawIndex": 14, "style": {"bold": bold, "anchor": "LeftBottom"}})


class Look(object):
    """colours and thickness by element from the table all sections share"""
    def __init__(self):
        self.e = dict((x["key"], x) for x in data("element_pens_v7.json")["elements"])

    def fill(self, k):
        return self.e[k]["fill"][0]

    def line(self, k):
        return self.e[k]["line"]

    def mm(self, k):
        return self.e[k]["mm"].get("1:200") or 0.18


def base_drawing(p, C, K, D, Z, zr, span):
    """white under the ground, the two position marks; the ground line itself is drawn last"""
    G = [q for q in outline(D, Z)]
    p.poly([(D[0] - 1.0, 20.0), (D[0] - 1.0, G[0][1])] + G + [(D[-1] + 1.0, G[-1][1]), (D[-1] + 1.0, 20.0)], K.fill("ground"))
    for d in span:
        p.poly([(d - 0.5, zr[1] + 4.0), (d + 0.5, zr[1] + 4.0), (d + 0.5, zr[1] + 5.0), (d - 0.5, zr[1] + 5.0)], MARK)
    return G


def ground_line(p, K, G):
    for a, b in zip(G, G[1:]):
        p.line(a, b, K.line("ground"), K.mm("ground"), cap=True)


def arrow(p, d, z0, z1, col):
    p.line((d, z0), (d, z1), col, 0.35)
    for z in (z0, z1):
        p.line((d - 1.6 * p.k, z), (d + 1.6 * p.k, z), col, 0.6)


def draw_season(p, C, K, D, Z, i0, bed, W, w):
    s, T, k, ink = C["strip"], C["text_mm"], p.k, K.line("text")
    G = base_drawing(p, C, K, D, Z, s["z"], (2.0, D[-1] - 2.0))
    R = water_ring(D, Z, i0, w["drawn"])
    p.poly(R, K.fill("water"))
    ground_line(p, K, G)
    p.line(R[0], R[-1], K.line("level"), 0.5)
    low = next(x for x in W if x["key"] == "summer")
    sky = max(Z) + 1.0
    d1, d2 = s["channel_m"]
    zb = Z[int(round(d2 / STEP))]
    # left of the river: how much higher than summer; over the reeds: level and depth
    if w is not low:
        p.dash(*[(D[j], low["drawn"]) for j in wet(D, Z, i0, low["drawn"])], K.line("level"), 0.35)
        arrow(p, d1, low["drawn"], w["drawn"], ink)
        p.line((d1, w["drawn"]), (d1, sky), ink, 0.18)
        p.text(d1 - 2.5 * k, sky, u"+%.2f m above summer" % w["above_summer"], T["body"], False, "right")
    else:
        p.text(d1 - 2.5 * k, sky, u"lowest of the four seasons", T["body"], False, "right")
    arrow(p, d2, zb, w["drawn"], ink)
    p.line((d2, w["drawn"]), (d2, sky), ink, 0.18)
    p.text(d2 + 2.5 * k, sky + 11.0 * k, u"+%.2f m" % w["level"], T["level"], True)
    p.text(d2 + 2.5 * k, sky, u"%.2f m deep" % w["depth"], T["body"])
    dt, zt = s["title_at_m"], s["title_z"]
    p.text(dt, zt, w["name"], T["season"], True, "center")
    p.text(dt, zt - 11.0 * k, w["months"], T["body"], False, "center")
    p.text(dt, zt - 19.0 * k, u"highest water of an average %s; depth drawn %g times, figures are real" % (w["key"], C["factor"]), T["caption"], False, "center")
    for q in C["labels"]:
        z = min(Z[max(0, int((q["at_m"] - 4) / STEP)):int((q["at_m"] + 4) / STEP)])
        p.text(q["at_m"], z - 11.0 * k, q["text"], T["title"], False, "center")


def draw_true(p, C, K, D, Z, i0, bed, W):
    s, T, k, ink = C["true"], C["text_mm"], p.k, K.line("text")
    f0, f1 = s["from_to_m"]
    G = base_drawing(p, C, K, D, Z, s["z"], (f0 + 1.0, f1 - 1.0))
    S = sorted([w for w in W if w["key"] != "flood"], key=lambda w: -w["level"])
    for i, w in enumerate(S):                          # highest first, each lower one a little darker
        p.poly(water_ring(D, Z, i0, w["level"]), mix(K.fill("water"), 0.45 + 0.55 * i / max(1, len(S) - 1)))
    ground_line(p, K, G)
    for j, w in enumerate(sorted(W, key=lambda w: w["level"])):
        a, b = wet(D, Z, i0, w["level"])
        if w["key"] == "flood":
            p.dash((D[a], w["level"]), (D[b], w["level"]), K.line("level"), 0.5)
        else:
            p.line((D[a], w["level"]), (D[b], w["level"]), K.line("level"), 0.35)
        d = min(max(s["labels_m"][j], D[a] + 0.3), D[b] - 0.3)
        z = s["label_z"]
        p.line((d, w["level"]), (d, z), ink, 0.18)
        p.poly([(d + 1.1 * k * math.cos(q * math.pi / 6), w["level"] + 1.1 * k * math.sin(q * math.pi / 6)) for q in range(12)], ink)
        p.text(d + 2.0 * k, z - 5.0 * k, w["name"], T["title"], True)
        p.text(d + 2.0 * k, z - 11.5 * k, u"+%.2f m" % w["level"], T["title"])
        p.text(d + 2.0 * k, z - 17.5 * k, u"%.2f m deep" % w["depth"], T["caption"])
        if w["key"] == "flood":
            p.text(d + 2.0 * k, z - 23.5 * k, w["months"], T["caption"])


def put(p, layer):
    """the 2D parts into the open section window, in order: fills first, texts last"""
    fill = next((a["attributeId"] for n, a in attrs("Fill").items() if n in (u"Foreground", u"Solid Fill", u"Solid")), None)
    made = []
    for part in chunks([dict(h, **({"fillId": fill} if fill else {})) for h in p.h], 400):
        made += ids_of(t("CreateHatches", {"hatchesData": part}))
    nh = len(made)
    made += ids_of(t("CreateTexts", {"textsData": p.tx}))
    if nh != len(p.h) or len(made) - nh != len(p.tx):
        log("FLAG 2D: fills %d of %d, texts %d of %d" % (nh, len(p.h), len(made) - nh, len(p.tx)))
    if made:
        tf("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": e, "details": {"layerIndex": layer}} for e in made]}, "layer of the 2D parts")
    return made


# ------------------------------------------------------------------ plants per season
def plants_near(LN):
    lay = dict((a["index"], n) for n, a in attrs("Layer").items())
    out = []
    for part in chunks(t("GetElementsByType", {"elementType": "Object"}).get("elements", []), 500):
        for e, d in zip(part, t("GetDetailsOfElements", {"elements": part}).get("detailsOfElements") or []):
            q = d.get("details") or {}
            if lay.get(d.get("layerIndex")) != u"BGA Greenery" or "libPart" not in q:
                continue
            o, dim = q.get("origin") or {}, q.get("dimensions") or {}
            s, v = LN.at(o["x"], o["y"])
            r = max(dim.get("x", 0), dim.get("y", 0)) / 2.0
            if -r < s < LN.L + r and -r < v < LN.depth:
                out.append({"e": e, "lib": q["libPart"].get("name") or "", "o": o, "dim": dim, "angle": q.get("angle") or 0.0})
    n = {}
    for x in out:
        n[x["lib"]] = n.get(x["lib"], 0) + 1
    log("plants near the cut: %s" % (", ".join("%s %d" % kv for kv in sorted(n.items())) or "FLAG none"))
    return out


def params_of(e):
    r = t("GetGDLParametersOfElements", {"elements": [e]}).get("gdlParametersOfElements") or [{}]
    return (r[0] or {}).get("parameters") or []


def surface_value(p, a):
    """a surface in the form this Archicad gives surfaces back: name, guid or number"""
    v = p.get("value")
    if isinstance(v, str) and not v.isdigit():
        return a["attributeId"]["guid"] if re.match(r"^[0-9A-Fa-f-]{36}$", v) else a["name"]
    return int(a["index"])


def season_surfaces(C, K):
    want = [(c, s["key"]) for c in sorted(set(q.get("colour") for q in C["plants"].values() if q.get("colour"))) for s in C["seasons"]]
    t("CreateSurfaces", {"overwriteExisting": True, "surfaceDataArray": [
        dict(name=u"%s%s %s" % (PRE, c, s), materialType="Matte", surfaceColor=rgb(K.fill("%s_%s" % (c, s))), transparency=0,
             ambientReflection=60, diffuseReflection=80, specularReflection=0) for c, s in want]})
    sf = attrs("Surface")
    return dict(((c, s), sf[u"%s%s %s" % (PRE, c, s)]) for c, s in want)


REED = u"""RESOL 3
MATERIAL "%s"
nn = 14
FOR ii = 1 TO nn
aa = ii * 137.508
rr = A / 2 * SQR(ii / nn)
hh = ZZYZX * (0.78 + 0.02 * (ii MOD 10))
ADD rr * COS(aa), rr * SIN(aa), 0
ROTZ aa
ROTY ((ii MOD 7) - 3) * 2
CONE hh, 0.007, 0.002, 90, 90
IF (ii MOD 2) = 0 THEN
ADDZ hh * 0.84
CONE hh * 0.14, 0.016, 0.003, 90, 90
DEL 1
ENDIF
DEL 3
NEXT ii
"""                                            # the same reed clump as AcBuild's BGA Reed, only its surface changes


def season_parts(C):
    """the reed clump once per season (its colour is written inside the part)"""
    av = set(x.get("documentName") for x in t("GetAvailableLibraryParts", {}).get("libraryParts") or [])
    par = next((n for n in (u"Model Element", u"General Object") if n in av), u"Model Element")
    r = t("CreateLibraryParts", {"overwriteExisting": True, "libraryParts": [
        dict(name=u"%sReed %s" % (PRE, s["key"]), parentName=par, path=u"FS/%sReed %s.gsm" % (PRE, s["key"]),
             script3D=REED % (u"%sreed %s" % (PRE, s["key"])), script2D=u"CIRCLE2 0, 0, A / 2\n") for s in C["seasons"]]})
    bad = [x for x in r.get("libraryParts") or [] if isinstance(x, dict) and x.get("error")]
    if bad:
        log("FLAG reed parts: %s" % json.dumps(bad)[:300])


def probe(C, P):
    for lib in sorted(set(x["lib"] for x in P)):
        ps = params_of(next(x["e"] for x in P if x["lib"] == lib))
        log("== %s: %d settings" % (lib, len(ps)))
        for q in ps:
            if isinstance(q.get("value"), list):
                continue
            tx = "%s %s" % (q.get("name", ""), q.get("displayName", ""))
            if re.search("mater|surf", str(q.get("type", "")), re.I) or re.search("leaf|leaves|foliage|crown|dens|season|surf|mat|type|detail", tx, re.I):
                log("   %-28s %-34s %-14s %s" % (q.get("name"), q.get("displayName"), q.get("type"), str(q.get("value"))[:60]))


def season_plants(C, K, P, LAY):
    S = season_surfaces(C, K)
    season_parts(C)
    known = {}
    for lib in sorted(set(x["lib"] for x in P)):
        q = C["plants"].get(lib) or {}
        if not q.get("colour"):
            log("plants: %s keeps its own colour in every season" % lib)
        elif not q.get("own_part"):
            ps = dict((a.get("name"), a) for a in params_of(next(x["e"] for x in P if x["lib"] == lib)))
            need = q["leaf_surfaces"] + list(q.get("always", {})) + list(q.get("winter", {}))
            miss = [n for n in need if n not in ps]
            known[lib] = ps
            log("plants: %s, %d of %d settings found%s" % (lib, len(need) - len(miss), len(need), ("  FLAG missing " + ", ".join(miss)) if miss else ""))
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    made = []
    for s in C["seasons"]:
        data_ = []
        for x in P:
            q = C["plants"].get(x["lib"]) or {}
            o = dict(libraryPartName=x["lib"], coordinates=x["o"], dimensions=x["dim"], angle=x["angle"])
            if q.get("own_part"):
                o["libraryPartName"] = u"%sReed %s" % (PRE, s["key"])
            elif x["lib"] in known:
                ps = known[x["lib"]]
                pr = [{"name": n, "value": surface_value(ps[n], S[(q["colour"], s["key"])])} for n in q["leaf_surfaces"] if n in ps]
                pr += [{"name": n, "value": v} for n, v in dict(q.get("always", {}), **(q.get("winter", {}) if s["key"] == "winter" else {})).items() if n in ps]
                if pr:
                    o["parameters"] = pr
            data_.append(o)
        got = []
        for part in chunks(data_, 200):
            got += ids_of(t("CreateObjects", {"objectsData": part}))
        if got:
            t("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": e, "details": {"layerIndex": LAY["plants " + s["key"]]}} for e in got]})
        log("plants %s: %d of %d%s" % (s["key"], len(got), len(data_), "" if len(got) == len(data_) else "  FLAG"))
        made += got
    return made


# ------------------------------------------------------------------ clean lines for the water diagram
def treads(D, Z, i1):
    """the terrace rows above the river bed: level stretches of 0.4 to 3 m between two steps of 0.2 m or more"""
    out, a = [], None
    for i in range(i1, len(D) - 1):
        if abs(Z[i + 1] - Z[i]) >= 0.2:
            if a is not None and 0.4 <= D[i] - D[a] <= 3.0:
                out.append({"from_m": round(D[a], 2), "to_m": round(D[i], 2), "level": round(Z[i], 2)})
            a = i + 1
    return out


def lines_out(C, K, LN, D, Z, i0, bed, W, P, src):
    """geometry.json + an SVG with one group per season and one layer per kind of line; no styling"""
    G = [(round(d, 3), round(z, 3)) for d, z in outline(D, Z)]
    T = treads(D, Z, i0)
    plants = []
    for x in P:
        d, v = LN.at(x["o"]["x"], x["o"]["y"])
        kind = (C["plants"].get(x["lib"]) or {}).get("colour") or "other"
        plants.append({"kind": kind, "part": x["lib"], "at_m": round(d, 2), "behind_m": round(v, 2), "foot": round(x["o"]["z"], 2),
                       "height": round(x["dim"].get("z", 0), 2), "width": round(max(x["dim"].get("x", 0), x["dim"].get("y", 0)), 2)})
    plants.sort(key=lambda q: -q["behind_m"])
    S = []
    for w in W:
        a, b = wet(D, Z, i0, w["level"])
        q = {k: w[k] for k in ("key", "name", "months", "q_m3s", "source")}
        q.update(level=round(w["level"], 3), depth=round(w["depth"], 3), above_summer=round(w["above_summer"], 3), wet_from_to_m=[round(D[a], 2), round(D[b], 2)],
                 water=[[round(d, 3), round(z, 3)] for d, z in water_ring(D, Z, i0, w["level"])])
        if w["key"] != "flood":
            q.update(drawn_level=round(w["drawn"], 3), water_drawn=[[round(d, 3), round(z, 3)] for d, z in water_ring(D, Z, i0, w["drawn"])],
                     tree_colour=K.fill("tree_" + w["key"]), reed_colour=K.fill("reed_" + w["key"]))
        S.append(q)
    json.dump({"source": src, "made": time.strftime("%Y-%m-%d %H:%M"),
               "axes": "first number = metres along the cut from its left (north) end, second = height above sea level in metres; view looks downstream",
               "cut_survey": {"left": C["line"]["north"], "right": C["line"]["south"]}, "length_m": round(LN.L, 2), "bed": round(bed, 3),
               "depth_factor_of_drawn_levels": C["factor"], "ground": G, "terrace_rows": T, "seasons": S, "plants": plants},
              open(os.path.join(OUT, "geometry.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    m = 10.0                                              # SVG units (mm) per metre = 1:100
    top, high = C["strip"]["z"][1], (C["strip"]["z"][1] - C["strip"]["z"][0]) * 10.0 + 10.0
    ln = [s for s in S if s["key"] != "flood"]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">' % (LN.L * m, high * len(ln), LN.L * m, high * len(ln))]
    for n, s in enumerate(ln):
        def pt(q, n=n):
            return "%.2f,%.2f" % (q[0] * m, (top - q[1]) * m + n * high)

        def path(id_, pts, fill, line, mm):
            return '<polyline id="%s" points="%s" fill="%s" stroke="%s" stroke-width="%g" stroke-linejoin="round"/>' % (
                id_, " ".join(pt(q) for q in pts), fill, line, mm)
        k = s["key"]
        o.append('<g id="%s">' % k)
        for kind in ("tree", "reed"):
            c = s[kind + "_colour"]
            o.append('<g id="%s_%ss" fill="none" stroke="#%s" stroke-width="0.18">' % (k, kind, c))
            for q in plants:
                if q["kind"] != kind:
                    continue
                x, z0, h, r_ = q["at_m"], q["foot"], q["height"], q["width"] / 2.0
                if kind == "tree":
                    zc, ry = z0 + h * 0.6, h * 0.4
                    a, b = pt((x, zc)).split(",")
                    o.append('<g><polyline points="%s %s"/><ellipse cx="%s" cy="%s" rx="%.2f" ry="%.2f"/></g>' % (pt((x, z0)), pt((x, z0 + h * 0.3)), a, b, r_ * m, ry * m))
                else:
                    o.append('<polyline points="%s %s"/>' % (pt((x, z0)), pt((x, z0 + h))))
            o.append("</g>")
        o.append(path(k + "_water_drawn", s["water_drawn"], "#" + K.fill("water"), "none", 0))
        o.append(path(k + "_level_drawn", [s["water_drawn"][0], s["water_drawn"][-1]], "none", "#" + K.line("level"), 0.5))
        o.append(path(k + "_water_true", s["water"], "none", "#" + K.line("level"), 0.18))
        o.append(path(k + "_ground", G, "none", "#" + K.line("ground"), 0.5))
        if T:
            a, b = T[0]["from_m"], T[-1]["to_m"]
            o.append(path(k + "_terraces", [q for q in G if a - 0.05 <= q[0] <= b + 0.05], "none", "#" + K.line("ground"), 0.5))
        o.append("</g>")
    o.append("</svg>")
    open(os.path.join(OUT, "four_seasons_lines.svg"), "w", encoding="utf-8").write("\n".join(o))
    log("lines: %d ground points, terrace rows %s, %d trees, %d reeds" % (
        len(G), ", ".join("+%.2f" % q["level"] for q in T) or "FLAG none", sum(q["kind"] == "tree" for q in plants), sum(q["kind"] == "reed" for q in plants)))


# ------------------------------------------------------------------ layers, sections, views
def layers(C):
    want = ["drawing"] + ["plants " + s["key"] for s in C["seasons"]]
    t("CreateLayers", {"overwriteExisting": False, "layerDataArray": [{"name": PRE + n} for n in want]})
    A = attrs("Layer")

    def off(n, s):
        if n.startswith(PRE):
            return n != PRE + "drawing" and n != PRE + "plants " + s
        return n.startswith(HIDE) or any(x in n for x in HIDE_IN)
    t("CreateLayerCombinations", {"overwriteExisting": True, "layerCombinationDataArray": [
        dict(name=PRE + s["key"], layers=[dict(attributeId=a["attributeId"], isHidden=off(n, s["key"]), isLocked=False, isWireframe=False,
                                               intersectionGroupNr=1 if n.startswith("BGA Buildings") else 0) for n, a in A.items()])
        for s in C["seasons"]]})
    log("layers: 4 combinations; switched off: %s" % ", ".join(sorted(n for n in A if off(n, "winter") and not n.startswith(PRE))))
    return dict((n, int(A[PRE + n]["index"])) for n in want)


def clean():
    """remove what the last run made in this copy"""
    st = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    gone = [ni["navigatorItemId"] for kind in ("ViewMap", "LayoutBook") for _d, ni in tree(kind) if (ni.get("name") or "").startswith(PRE)]
    if gone:
        tf("DeleteNavigatorItems", {"navigatorItemIds": [{"navigatorItemId": x} for x in gone]}, "old views and layouts")
    A = attrs("Layer")
    if any(n.startswith(PRE) for n in A):
        t("CreateLayerCombinations", {"overwriteExisting": True, "layerCombinationDataArray": [dict(name=PRE + "all", layers=[
            dict(attributeId=a["attributeId"], isHidden=False, isLocked=False, isWireframe=False, intersectionGroupNr=1) for a in A.values()])]})
        t("ActivateLayerCombination", {"attributeId": attrs("LayerCombination")[PRE + "all"]["attributeId"]})
        mine = set(int(a["index"]) for n, a in A.items() if n.startswith(PRE))

        def old():
            out = []
            for ty in ("Object", "CutPlane"):
                for part in chunks(t("GetElementsByType", {"elementType": ty}).get("elements", []), 500):
                    for e, d in zip(part, t("GetDetailsOfElements", {"elements": part}).get("detailsOfElements") or []):
                        if d.get("layerIndex") in mine or (ty == "CutPlane" and str((d.get("details") or {}).get("name", "")).startswith(PRE)):
                            out.append(e)
            return out
        O = old()
        for part in chunks(O, 400):
            tf("DeleteElements", {"elements": part}, "old sections and plants")
        left = len(old()) if O else 0
        log("old sections and plants: %d removed%s" % (len(O) - left, "  FLAG %d still there" % left if left else ""))
    if os.path.exists(STATE):
        os.remove(STATE)


def find_id(o, key):
    if isinstance(o, dict):
        if o.get(key):
            return o[key]
        o = list(o.values())
    for x in o if isinstance(o, list) else []:
        r = find_id(x, key)
        if r:
            return r
    return None


def cuts(C, LN, every=False):
    """name -> scale, season of the plants, part of the line in m, height range"""
    s, q = C["strip"], C["true"]
    K = [(x["key"], dict(scale=s["scale"], plants=x["key"], span=(0.0, LN.L), z=s["z"])) for x in C["seasons"]]
    K.append(("true heights", dict(scale=q["scale"], plants="summer", span=tuple(q["from_to_m"]), z=q["z"])))
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv and not every else None
    return [k for k in K if not only or k[0].split()[0] in only]


def make_sections(C, LN):
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    det = {"linePenIndex": 25, "textPenIndex": 25, "storyHandleAppearance": "All", "useElementPens": True,     # as the node sections N1-N5
           "effectVectorShadow": False, "transparent": False, "horizontalRange": "Limited"}
    sd = []
    for n, c in cuts(C, LN):
        a, b = LN.point(c["span"][0]), LN.point(c["span"][1])
        sd.append({"startCoordinate": {"x": a[0], "y": a[1]}, "endCoordinate": {"x": b[0], "y": b[1]}, "depth": LN.depth,
                   "name": PRE + n, "id": "FS", "floorIndex": 0, "details": det})
    els = ids_of(t("CreateSections", {"sectionsData": sd}))
    log("sections: %d of %d, looking downstream, %.0f m deep" % (len(els), len(sd), LN.depth))
    return els


def layout(nm):
    ld = {"layoutName": nm, "paperWidth": PAGE[0], "paperHeight": PAGE[1], "position": "last", "masterLayoutName": MASTER,
          "layoutParameters": {"leftMargin": 0, "rightMargin": 0, "topMargin": 0, "bottomMargin": 0, "doNotIncludeInNumbering": True}}
    return find_id(t("CreateLayout", {"layoutsData": [ld]}), "databaseId")


def views(C, LN, K, D, Z, i0, bed, W, LAY):
    pm = dict((ni.get("name"), ni) for _d, ni in tree("ProjectMap") if ni.get("type") == "SectionItem")
    root = next(ni for d, ni in tree("ViewMap") if ni.get("type") == "FolderItem" and d == 1)
    VW = dict((k, v) for k, v in data("section_view.json").items() if k != "note")     # the same look as the node sections
    dr = []
    for n, c in cuts(C, LN):
        ni = pm.get(PRE + n)
        if not ni:
            log("FLAG section %s is not in the Project Map" % n)
            continue
        t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
        t("ActivateLayerCombination", {"attributeId": attrs("LayerCombination")[PRE + c["plants"]]["attributeId"]})     # only this season's plants
        t0 = time.time()
        t("ChangeWindow", {"navigatorItemId": ni["navigatorItemId"]})
        log("section window %s: %.0f s" % (n, time.time() - t0))
        p = Pen(LN, c["scale"])
        w = next((x for x in W if x["key"] == n), None)
        if w:
            draw_season(p, C, K, D, Z, i0, bed, W, w)
        else:
            j0, j1 = [int(round(d / STEP)) for d in c["span"]]       # only this part of the line
            draw_true(p, C, K, D[j0:j1 + 1], Z[j0:j1 + 1], i0 - j0, bed, W)
        put(p, LAY["drawing"])
        t("SetZoom", {"zoomBox": {"xMin": LN.px(c["span"][0]) - 12, "yMin": 15, "xMax": LN.px(c["span"][1]) + 12, "yMax": c["z"][1] + 12}})
        r = t("CloneProjectMapItemToViewMap", {"viewsData": [{"navigatorItemId": ni["navigatorItemId"], "parentNavigatorItemId": root["navigatorItemId"]}]})
        v = find_id(r, "navigatorItemId")
        if not v:
            raise RuntimeError("view %s refused: %s" % (n, json.dumps(r)[:300]))
        t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [{"navigatorItemId": v, "viewSettings": dict(
            VW, drawingScale=c["scale"], layerCombination=PRE + c["plants"])}]})
        db = layout(PRE + n)
        t("ChangeWindow", {"databaseId": db})
        e = ids_of(t("CreateDrawings", {"drawingsData": [{"navigatorItemId": v, "layoutDatabaseId": db, "name": PRE + n, "scale": 1.0, "angle": 0.0,
                                                          "position": {"x": 0.1, "y": 0.05}}]}))
        if not e:
            log("FLAG drawing %s refused" % n)
            continue
        tf("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": e[0], "details": {"typeSpecificDetails": {"titleLibraryPartIndex": 0}}}]}, "drawing title off")
        t("UpdateDrawings", {"elements": [{"elementId": e[0]}]})
        dr += e
        log("view %s: 1:%d, %d fills, %d texts" % (n, c["scale"], len(p.h), len(p.tx)))
    if dr:
        tf("UpdateDrawings", {"elements": [{"elementId": e} for e in dr]}, "update before the publish")


# ------------------------------------------------------------------ PDF
def pymupdf():
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    return fitz


def publish(C, LN):
    fitz = pymupdf()
    names = [n for n, _c in cuts(C, LN)]
    ps_ = [s.get("name") for s in t("GetPublisherSets").get("publisherSets", [])]
    ps = next((s for s in ps_ if "layout" in (s or "").lower()), ps_[0])
    sel = dict((ni.get("name"), ni["navigatorItemId"]) for _d, ni in tree("PublisherSets", ps))
    for n in names:
        if PRE + n not in sel:
            log("FLAG %s is not in publisher set %r" % (n, ps))
            continue
        t0 = time.time()
        r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT, "selectedNavigatorItemIds": [{"navigatorItemId": sel[PRE + n]}]}, 3600.0)
        got = [f for f in r.get("writtenFiles") or [] if f.lower().endswith(".pdf")]
        if not got:
            got = [os.path.join(a, f) for a, _b, fs in os.walk(OUT) for f in fs if f.lower().endswith(".pdf") and os.path.getmtime(os.path.join(a, f)) >= t0 - 3]
        if not got:
            log("FLAG %s: no PDF written" % n)
            continue
        raw = os.path.join(OUT, "raw_%s.pdf" % n.replace(" ", "_"))
        d = fitz.open(got[0])
        o = fitz.open()
        o.insert_pdf(d, from_page=0, to_page=0)
        d.close()
        o.save(raw)
        o.close()
        for f in got:
            if os.path.abspath(f) != os.path.abspath(raw):
                os.remove(f)
        log("published %s in %.0f s" % (n, time.time() - t0))


def clip_of(pg, c, L):
    """where the wanted part of the cut lies on its page, from the two magenta marks"""
    fitz = pymupdf()
    m = [g["rect"] for g in pg.get_drawings() if g.get("fill") and len(g["fill"]) == 3 and g["fill"][0] > .97 and g["fill"][1] < .03 and g["fill"][2] > .97]
    if len(m) < 2:
        return None
    a, b = min(m, key=lambda r: r.x0), max(m, key=lambda r: r.x0)
    in_ = 2.0 if c["span"][1] - c["span"][0] > L - 1 else 1.0
    k = (b.x0 - a.x0) / (c["span"][1] - c["span"][0] - 2 * in_)            # points per metre
    want = 72.0 / 25.4 * 1000.0 / c["scale"]
    if abs(k / want - 1) > 0.002:
        log("FLAG scale: %.3f points per metre, 1:%d needs %.3f" % (k, c["scale"], want))
    x = (a.x0 + a.x1) / 2.0 - in_ * k
    y = a.y1 + (c["z"][1] + 4.0) * k                                       # page height of level 0
    return fitz.Rect(x, y - c["z"][1] * k, x + (c["span"][1] - c["span"][0]) * k, y - c["z"][0] * k)


def sheet(C, LN):
    fitz = pymupdf()
    MM = 72.0 / 25.4
    out = fitz.open()
    pg = out.new_page(width=1189 * MM, height=841 * MM)
    for i, (n, c) in enumerate(cuts(C, LN, True)):
        raw = os.path.join(OUT, "raw_%s.pdf" % n.replace(" ", "_"))
        if not os.path.exists(raw):
            log("FLAG %s is missing on the sheet" % n)
            continue
        d = fitz.open(raw)
        q = clip_of(d[0], c, LN.L)
        if q is None:
            log("FLAG %s: position marks not found, left out" % n)
            continue
        one = fitz.open()
        o = one.new_page(width=q.width, height=q.height)
        o.show_pdf_page(o.rect, d, 0, clip=q)
        one.save(os.path.join(OUT, "four_seasons_%s.pdf" % n.replace(" ", "_")))
        k = MM * 1000.0 / c["scale"]
        x = (1189 * MM - q.width) / 2.0
        top = (841 - (668 - 163 * i)) * MM - (c["z"][1] - 50.0) * k if i < 4 else (841 - 25) * MM - (c["z"][1] - 46.0) * k
        pg.show_pdf_page(fitz.Rect(x, top, x + q.width, top + q.height), d, 0, clip=q)
        one.close()
        d.close()
    s = C["true"]
    pg.insert_text(fitz.Point(330 * MM, 34 * MM), "THE SELINOS IN FOUR SEASONS", fontsize=16.2 * 3.96, fontname="hebo")
    pg.insert_text(fitz.Point(330 * MM, 46 * MM), "one cut through the stepped terrace and the reed bed, looking downstream, 1:%d" % C["strip"]["scale"], fontsize=6.1 * 3.96, fontname="helv")
    pg.insert_text(fitz.Point(94.5 * MM, 828 * MM), "the same cut at true heights, 1:%d" % s["scale"], fontsize=5.0 * 3.96, fontname="helv")
    f = os.path.join(OUT, "four_seasons_A0.pdf")
    out.save(f, garbage=3, deflate=True)
    pg.get_pixmap(dpi=110).save(os.path.join(OUT, "four_seasons_A0.png"))
    log("sheet: %s" % f)


def methods(C, LN, bed, W, nm):
    T = [u"Four-season cut %s, %s, from %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M"), nm), u"",
         u"Cut: survey %s to %s, %.1f m, looking %s" % (C["line"]["north"], C["line"]["south"], LN.L, C["line"]["look"]),
         u"Ground: read from the open model every %.2f m. Deepest point of the river +%.2f m." % (STEP, bed),
         u"Level: calculated with Manning, Q = A R^(2/3) S^(1/2) / n, n = %s, S = %s (%s)." % (C["flow"]["manning_n"], C["flow"]["slope"], C["flow"]["slope_source"]),
         u"Drawn depth in the four seasons = real depth x %s (drawing choice, written on the drawing). True cut: no factor." % C["factor"], u""]
    for w in W:
        T += [u"%s (%s): flow %.2f m3/s, level +%.2f m, depth %.2f m, drawn level +%.2f m" % (w["name"], w["months"], w["q_m3s"], w["level"], w["depth"], w["drawn"]),
              u"   flow from: %s" % w["source"]]
    open(os.path.join(OUT, "METHODS.txt"), "w", encoding="utf-8").write(u"\n".join(T))
    json.dump({"bed": bed, "levels": W, "line": {"a": LN.a, "b": LN.b}}, open(os.path.join(OUT, "levels.json"), "w"), indent=1)


def main():
    for f in (OUT, LOGD):
        os.makedirs(f, exist_ok=True)
    log("Bergama four-season cut %s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")))
    C, K = data("four_seasons_v1.json"), Look()
    LN = Line(C, origin(C))
    try:
        if "--sheet" in sys.argv:
            sheet(C, LN)
            return
        nm = connect()
        pymupdf()                                      # stops here, before anything is made, when it is missing
        if "--probe" in sys.argv:
            probe(C, plants_near(LN))
            return
        if "--lines" not in sys.argv:
            clean()
        D, Z = ground(LN)
        i0, bed, W = levels(C, D, Z)
        methods(C, LN, bed, W, nm)
        P = plants_near(LN)
        lines_out(C, K, LN, D, Z, i0, bed, W, P, nm)
        if "--lines" in sys.argv:
            return
        LAY = layers(C)
        made = season_plants(C, K, P, LAY)
        json.dump({"elements": made}, open(STATE, "w"))
        made += make_sections(C, LN)
        json.dump({"elements": made}, open(STATE, "w"))
        views(C, LN, K, D, Z, i0, bed, W, LAY)
        publish(C, LN)
        sheet(C, LN)
        tf("SaveProject", {}, "save the copy")
    finally:
        fl = [x for x in LOG if "FLAG" in x]
        log("done, %d FLAG line(s)" % len(fl))
        with open(os.path.join(LOGD, "four_seasons_%s_%s.txt" % (VERSION, time.strftime("%Y-%m-%d_%H%M"))), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
