# -*- coding: utf-8 -*-
"""Begum's community building board v1, from N6 board v9 / hub rev4 v2 board.

Archicad 30 + Tapir, run on the COPY Downloads\\Bergama\\output\\begum_community\\Begum_community_board.pln
(her original in original_do_not_edit is never opened). Begum's design is not changed: the script only adds
zones, views, 2D figures + trees in views, the roof plan display and the A0 board layout.
Every extent and level is read LIVE from the model; nothing the model holds is hard-coded.

Stages (py -3 bergama_begum_board_v1.py [zones] [views] [figures] [roofs] [layout] [pdf] [--port N]; no stage = all):
  zones   - one zone per enclosed room per story (wall faces polygonized), named from the furniture in it,
            numbered G01.. / F01.., in 5 new BEG categories (hub colours); only where rooms have no zone yet
  views   - pen set "12 Bergama board 200" (v9 pen_widths), Section A-A (long, x) / B-B (short, y, tallest part),
            elevations S N E W 5 m outside the bounding box, View Map views 1:200
  figures - 2D "Silhouette People" on floors only (sections) / on the ground (elevations) + 2D trees beside
            the building in the elevations
  roofs   - roof planes shown on the top story (roof plan), as v9
  layout  - A0 landscape layout "BEG-01 board", hub arrangement; STOPS (no rescale) if a view does not fit at 1:200
  pdf     - Downloads\\Bergama\\output\\begum_community\\Bergama_Begum_board_A0.pdf, one A0 page (PyMuPDF)
Log: Downloads\\Bergama\\logs\\begum_board_<time>.txt   (FLAG lines = something to check; ASSUMED = a guess)
"""
import json, math, os, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT_DIR = os.path.join(ROOT, *(("Archicad", "04_buildings", "Begum") if os.path.isdir(os.path.join(ROOT, "Archicad", "04_buildings", "Begum", "begum_community")) else ("output",)), "begum_community")
TAG = "begum_board"       # state files: logs\\<TAG>_<project name>_*.json
LOG_DIR = os.path.join(ROOT, "logs")
PEN_SET = u"12 Bergama board 200"
SCALE = 200
LAYOUT = u"BEG-01 board"
SHEET = (1189.0, 841.0)                    # A0 landscape, mm
PDF_NAME = "Bergama_Begum_board_A0.pdf"
SOURCE_NAME = "Begum_community_v5-29"      # the file Begum sent (Aras's upload, 12 Dec 2026)
RED = {"red": 0.75, "green": 0.22, "blue": 0.17}
# zone categories: same colours as the hub board (HUB-1..5), new names, codes BEG-1..5
ZCAT = [("quiet", u"BEG quiet", "A2C3C9"), ("calm", u"BEG calm public", "E8DDB5"), ("active", u"BEG active", "E3A497"),
        ("service", u"BEG service", "C9C7C8"), ("circ", u"BEG circulation", "FFFFFF")]
ELEV_OFF = 5.0           # elevation lines this far outside the bounding box
ELEV_DEPTH = 60.0
MARGIN_LONG = 8.0        # horizontal room either side of the building in long views (trees stand in it)
MARGIN_SHORT = 5.0       # same for E / W elevations
MARGIN_SECT = 3.0        # sections (no trees)
PLAN_MARGIN = 2.0
LOG = []


def log(s):
    LOG.append(s)
    try:
        print(s)
    except Exception:
        print(s.encode("ascii", "replace").decode())


def _post(body, timeout=900.0):
    req = urllib.request.Request(URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as f:
        return json.loads(f.read().decode("utf-8"))


def t(name, params=None, timeout=900.0):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
    if params is not None:
        p["addOnCommandParameters"] = params
    r = _post({"command": "API.ExecuteAddOnCommand", "parameters": p}, timeout)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
    if isinstance(rr, dict) and rr.get("error"):
        raise RuntimeError("Tapir %s: %s" % (name, json.dumps(rr["error"])[:300]))
    return rr


def tf(name, params=None, what=""):
    """Tapir call that never stops the job: a failure is a FLAG line and returns None"""
    try:
        return t(name, params)
    except Exception as ex:
        log("FLAG %s%s: %s" % (name, (" (" + what + ")") if what else "", str(ex)[:300]))
        return None


def api(name, params=None):
    b = {"command": name}
    if params is not None:
        b["parameters"] = params
    r = _post(b)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    return r.get("result") or {}


def find_port():
    ports = [int(sys.argv[sys.argv.index("--port") + 1])] if "--port" in sys.argv else range(19723, 19744)
    for p in ports:
        try:
            global URL
            URL = "http://127.0.0.1:%d" % p
            if _post({"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                pi = t("GetProjectInfo")
                if "begum" in (pi.get("projectName") or "").lower():
                    return p
        except Exception:
            continue
    raise RuntimeError("STOP: no Archicad with a Begum_community model on ports 19723-19743")


URL = None
PROJ = ["?"]


def sf(kind):
    return os.path.join(LOG_DIR, "%s_%s_%s.json" % (TAG, PROJ[0], kind))


def tree(kind):
    out = []

    def walk(n, path):
        ni = n.get("navigatorItem", n)
        out.append((path + [ni.get("name")], ni))
        for c in ni.get("children", []) or []:
            walk(c, path + [ni.get("name")])
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": kind}})["navigatorTree"]["rootItem"], [])
    return out


def asc(s):
    return (s or "").encode("ascii", "replace").decode()


# ---------------- live model reads ----------------
_CACHE = {}


def els(ty):
    try:
        return t("GetElementsByType", {"elementType": ty}).get("elements") or []
    except Exception as ex:
        log("FLAG GetElementsByType %s: %s" % (ty, str(ex)[:200]))
        return []


def details(e_):
    out = []
    for i in range(0, len(e_), 400):
        part = e_[i:i + 400]
        try:
            out += t("GetDetailsOfElements", {"elements": part})["detailsOfElements"]
        except Exception as ex:
            log("FLAG GetDetailsOfElements: %s" % str(ex)[:200])
            out += [{}] * len(part)
    return out


def bboxes(e_):
    out = []
    for i in range(0, len(e_), 400):
        part = e_[i:i + 400]
        try:
            out += [(q.get("boundingBox3D") or q) for q in t("Get3DBoundingBoxes", {"elements": part})["boundingBoxes3D"]]
        except Exception as ex:
            log("FLAG Get3DBoundingBoxes: %s" % str(ex)[:200])
            out += [{}] * len(part)
    return out


def model(ty):
    """[(element, details, bbox)] of one element type, read once per run"""
    if ty not in _CACHE:
        # GetElementsByType answers nothing while a section / elevation / layout window is in front: read from a plan
        tf("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0}, "plan window for reading the model")
        e_ = els(ty)
        _CACHE[ty] = list(zip(e_, details(e_), bboxes(e_))) if e_ else []
    return _CACHE[ty]


def stories():
    if "stories" not in _CACHE:
        st = []
        try:
            r = t("GetStories")
            st = [(s_.get("index", i), s_.get("level", 0.0), s_.get("uName") or s_.get("name") or "")
                  for i, s_ in enumerate(r.get("stories") or [])]
        except Exception as ex:
            log("FLAG GetStories: %s" % str(ex)[:200])
        if not st:
            try:
                r = api("API.GetStories") if False else {}
            except Exception:
                r = {}
        st.sort(key=lambda x: x[1])
        _CACHE["stories"] = st
    return _CACHE["stories"]


def pt2(p):
    return (float(p["x"]), float(p["y"]))


def building_box():
    """x0, y0, z0, x1, y1, z1 of the building (walls, slabs, roofs, columns, stairs, railings)"""
    if "bb" not in _CACHE:
        b = [9e9, 9e9, 9e9, -9e9, -9e9, -9e9]
        for ty in ("Wall", "Slab", "Roof", "Column", "Stair", "Railing"):
            for e, d, q in model(ty):
                if q.get("xMin") is None:
                    continue
                for i, k in enumerate(("xMin", "yMin", "zMin")):
                    b[i] = min(b[i], q[k])
                for i, k in enumerate(("xMax", "yMax", "zMax")):
                    b[3 + i] = max(b[3 + i], q[k])
        _CACHE["bb"] = b
        log("building box (live, walls/slabs/roofs/columns/stairs/railings): x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f" %
            (b[0], b[3], b[1], b[4], b[2], b[5]))
    return _CACHE["bb"]


def wall_shapes():
    """[(footprint polygon, zMin, zMax)] for every wall: the 3D box for walls along x / y (exact faces whatever the
    reference line side), the reference line buffered by half the thickness for slanted walls"""
    from shapely.geometry import box, LineString
    out, slanted = [], 0
    for e, d, q in model("Wall"):
        if q.get("xMin") is None:
            continue
        dd = d.get("details") or {}
        b_, e2 = dd.get("begCoordinate"), dd.get("endCoordinate")
        th = float(dd.get("begThickness") or 0.2)
        if b_ and e2 and abs(b_["x"] - e2["x"]) > 0.05 and abs(b_["y"] - e2["y"]) > 0.05:
            fp = LineString([pt2(b_), pt2(e2)]).buffer(th / 2.0, cap_style=2, join_style=2)
            slanted += 1
        else:
            fp = box(q["xMin"], q["yMin"], q["xMax"], q["yMax"])
        out.append((fp, q["zMin"], q["zMax"]))
    _CACHE["slanted_walls"] = slanted
    return out


def poly_of(dd):
    from shapely.geometry import Polygon
    o = dd.get("polygonOutline") or dd.get("polygonCoordinates") or []
    if len(o) < 3:
        return None
    holes = [[pt2(p) for p in (h.get("polygonOutline") or h.get("polygonCoordinates") or [])] for h in dd.get("holes") or []]
    try:
        p = Polygon([pt2(p) for p in o], [h for h in holes if len(h) >= 3]).buffer(0)
        return p if not p.is_empty else None
    except Exception:
        return None


def slab_shapes():
    """[(polygon, top z)] of every slab"""
    out = []
    for e, d, q in model("Slab"):
        p = poly_of(d.get("details") or {})
        if p is not None and q.get("zMax") is not None:
            out.append((p, q["zMax"]))
    return out


# ---------------- stage: zones ----------------
F = {"chair": [u"Sandalye"], "round": [u"Yuvarlak Masa"], "dining": [u"Yemek Masas"], "office": [u"Ofis Masas", u"Ofis Sandalye"],
     "books": [u"Kitapl"], "stool": [u"Bar Taburesi"], "lounge": [u"Koltuk", u"Kanepe", u"Sehpa"], "cab": [u"Dolap"],
     "wc": [u"WC Kabini", u"Pisuvar", u"Lavabo", u"Klozet"], "lift": [u"Asans"], "bench": [u"Park Bank", u"Bankl"]}
PEOPLE = (u"Oturan", u"Adam", u"Kadın")      # Begum's 3D people (Turkish library names)


def ftype(lib):
    for k, keys in F.items():
        if any(lib.startswith(x) for x in keys):
            return k
    if lib.startswith(PEOPLE):
        return "people"
    return "other"


def name_room(c, area, poly, has_stair):
    """(name, category key, sure?, why) from what stands in the room (inventory library names, Turkish template)"""
    why = ", ".join("%s %d" % (k, v) for k, v in sorted(c.items()) if v and k != "people") or "no furniture"
    if has_stair:
        why += ", stair in the room"
    if c.get("wc") and area < 40.0:
        return "WC", "service", True, "WC fixtures (%s)" % why
    furn = sum(v for k, v in c.items() if k not in ("people", "other", "lift", "wc"))
    if (has_stair or c.get("lift")) and (area < 45.0 or furn < 10):
        if area < 45.0:
            return "Stair core", "circ", has_stair, ("stair" if has_stair else "lift") + " in a small room (%s)" % why
        return "Hall + stair", "circ", False, "stair / lift in a large room (%s)" % why
    if c.get("chair", 0) >= 40 and c.get("chair", 0) > 10 * (c.get("round", 0) + c.get("dining", 0)):
        return "Event hall", "active", False, "rows of chairs, no tables (%s)" % why
    if c.get("round", 0) >= 2:
        return "Cafe", "active", False, "round tables + chairs (%s)" % why
    if c.get("office", 0) >= 2:
        return "Office / study", "quiet", False, "office desks + office chairs (%s)" % why
    if c.get("books", 0) >= 4 and c.get("books", 0) >= c.get("dining", 0):
        return "Library / reading", "quiet", False, "bookcases (%s)" % why
    if c.get("dining", 0) >= 2:
        return "Workshop", "active", False, "long tables + chairs (%s)" % why
    if c.get("stool", 0) >= 4:
        return "Cafe bar", "active", False, "bar stools (%s)" % why
    if c.get("lounge"):
        return "Lounge", "calm", False, "sofa / armchairs (%s)" % why
    if c.get("cab") and area < 15.0:
        return "Storage", "service", False, "cabinets in a small room (%s)" % why
    real = sum(v for k, v in c.items() if k not in ("people", "other"))
    if not real:
        mrr = poly.minimum_rotated_rectangle
        xs = list(mrr.exterior.coords)
        sides = sorted([math.hypot(xs[i + 1][0] - xs[i][0], xs[i + 1][1] - xs[i][1]) for i in range(2)])
        if area < 10.0:
            return "Store / technical", "service", False, "small empty room %.1f m2" % area
        if sides[0] < 3.0 and sides[1] / max(sides[0], 0.1) > 2.5:
            return "Corridor", "circ", False, "long narrow empty room %.1f x %.1f m" % (sides[1], sides[0])
        return "Foyer / open hall", "calm", False, "large empty room %.1f m2" % area
    return "Multi-purpose room", "calm", False, "mixed furniture (%s)" % why


def zone_cats():
    have = {}
    for ty in ("ZoneCategory", "ZoneCategories"):
        try:
            have = dict((a.get("name"), a.get("attributeId") or {"guid": a.get("guid")}) for a in
                        (t("GetAttributesByType", {"attributeType": ty}).get("attributes") or []))
            break
        except Exception:
            continue
    return have


def hex_rgb(h):
    return dict((k, round(int(h[i:i + 2], 16) / 255.0, 4)) for k, i in (("red", 0), ("green", 2), ("blue", 4)))


def stage_zones():
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    st = stories()
    log("stories (live): " + ", ".join("%d %s @%.2f" % (i, asc(n), lv) for i, lv, n in st))
    walls = wall_shapes()
    cols = [(__import__("shapely.geometry", fromlist=["box"]).box(q["xMin"], q["yMin"], q["xMax"], q["yMax"]), q["zMin"], q["zMax"])
            for e, d, q in model("Column") if q.get("xMin") is not None]
    log("walls %d (%d slanted, buffered from the reference line), columns %d" % (len(walls), _CACHE.get("slanted_walls", 0), len(cols)))
    stairs = [q for e, d, q in model("Stair") if q.get("xMin") is not None]
    objs = []
    for e, d, q in model("Object"):
        dd = d.get("details") or {}
        lib = (dd.get("libPart") or {}).get("name") or ""
        o = dd.get("origin")
        if o:
            objs.append((d.get("floorIndex"), Point(o["x"], o["y"]), ftype(lib)))
    # re-run: this script's own zones from the last run are removed first (state file), other zones are kept
    zf = sf("zone_ids")
    mine = json.load(open(zf)) if os.path.exists(zf) else []
    if mine:
        tf("DeleteElements", {"elements": [{"elementId": g} for g in mine]}, "zones of the last run")
        log("zones of the last run removed: %d" % len(mine))
        _CACHE.pop("Zone", None)
    mg_ = set(g["guid"].upper() for g in mine)
    slabs = slab_shapes()
    # existing zones: a room keeps its zone (only rooms with no zone get one)
    old = []
    for e, d, q in model("Zone"):
        if e["elementId"]["guid"].upper() in mg_:
            continue
        if q.get("xMin") is not None:
            old.append((d.get("floorIndex"), Point((q["xMin"] + q["xMax"]) / 2, (q["yMin"] + q["yMax"]) / 2)))
    log("zones already in the model: %d" % len(old))
    t("CreateZoneCategories", {"overwriteExisting": True, "zoneCategoryDataArray": [
        {"name": n, "categoryCode": "BEG-%d" % (i + 1), "color": hex_rgb(h)} for i, (k, n, h) in enumerate(ZCAT)]})
    have = zone_cats()
    cat = dict((k, have.get(n)) for k, n, h in ZCAT)
    log("zone categories: " + ", ".join("%s %s %s" % (n, h, "ok" if cat[k] else "FLAG missing") for k, n, h in ZCAT))
    GAP = 0.06
    from shapely.geometry.polygon import orient
    Z, rows, GEO = [], [], []
    for si, (idx, lv, sname) in enumerate(st):
        top = st[si + 1][1] if si + 1 < len(st) else lv + 3.0
        hgt = top - lv
        zc = lv + 1.0
        fps = [fp for fp, z0, z1 in walls + cols if z0 <= zc <= z1]
        if not fps:
            log("story %d %s: no walls cross +1.00 m, no rooms" % (idx, asc(sname)))
            continue
        u = unary_union([fp.buffer(GAP, join_style=2) for fp in fps])
        rooms = []
        for g in (getattr(u, "geoms", None) or [u]):
            for ring in g.interiors:
                r_ = Polygon(ring).buffer(GAP, join_style=2)
                if r_.area >= 2.0:
                    rooms.append(r_)
        rooms.sort(key=lambda r_: (round(r_.centroid.x, 0), -r_.centroid.y))
        pre = "G" if abs(lv - st[0][1]) < 0.01 else ("F" if si == 1 else "L%d" % si)
        n = 0
        for r_ in rooms:
            rp = r_.representative_point()
            # a room needs a floor: slabs with their top at this story level under at least half of it (walls of a
            # tall single-storey hall or under a pitched roof also enclose spaces on the stories above)
            fl_ = sum(r_.intersection(p).area for p, z in slabs if abs(z - lv) < 0.35)
            if fl_ < 0.5 * r_.area:
                log("  space at %.1f, %.1f on %s (%.1f m2): no floor at %+.2f under it (%.0f %%), no zone" %
                    (rp.x, rp.y, asc(sname), r_.area, lv, 100.0 * fl_ / r_.area))
                continue
            if any(fi == idx and r_.contains(p) for fi, p in old):
                log("  room at %.1f, %.1f on %s already has a zone: kept" % (rp.x, rp.y, asc(sname)))
                continue
            c = {}
            for fi, p, k in objs:
                if fi == idx and r_.contains(p):
                    c[k] = c.get(k, 0) + 1
            hs = any(q["zMin"] <= zc + 0.5 and q["zMax"] >= lv - 0.5 and
                     r_.contains(Point((q["xMin"] + q["xMax"]) / 2, (q["yMin"] + q["yMax"]) / 2)) for q in stairs)
            nm, ck, sure, why = name_room(c, r_.area, r_, hs)
            n += 1
            num = "%s%02d" % (pre, n)
            geo = r_ if r_.geom_type == "Polygon" else max(r_.geoms, key=lambda g_: g_.area)
            ext = [{"x": round(x, 4), "y": round(y, 4)} for x, y in list(geo.exterior.coords)[:-1]]
            hol = [{"polygonCoordinates": [{"x": round(x, 4), "y": round(y, 4)} for x, y in list(h.coords)[:-1]]}
                   for h in geo.interiors]
            z_ = {"name": nm, "numberStr": num, "floorIndex": idx, "height": round(hgt, 3), "floorThickness": 0.0,
                  "relativeTopStory": 0, "topOffset": 0.0, "bottomOffset": 0.0,
                  "geometry": dict({"polygonCoordinates": ext}, **({"holes": hol} if hol else {})),
                  "stampPosition": {"x": round(rp.x, 3), "y": round(rp.y, 3)}}
            if cat.get(ck):
                z_["categoryAttributeId"] = cat[ck]
            Z.append(z_)
            GEO.append(geo)
            rows.append((num, nm, dict((k, n_) for k, n_, h in ZCAT)[ck], geo.area, why, sure))
    made = []
    if Z:
        r = tf("CreateZones", {"zonesData": Z}, "zones")
        res = (r or {}).get("elements") or []
        made = [e for e in res if isinstance(e, dict) and e.get("elementId")]
        log("zones made: %d of %d" % (len(made), len(Z)) + ("" if len(made) == len(Z) else "  FLAG"))
        for z_, e, geo in zip(Z, res, GEO):
            if isinstance(e, dict) and e.get("elementId"):
                continue
            # retry: outline cleaned (0.02 m simplify, oriented), column holes left out
            g2 = orient(geo.simplify(0.02, preserve_topology=True).buffer(0))
            g2 = g2 if g2.geom_type == "Polygon" else max(g2.geoms, key=lambda g_: g_.area)
            z_["geometry"] = {"polygonCoordinates": [{"x": round(x, 4), "y": round(y, 4)} for x, y in list(g2.exterior.coords)[:-1]]}
            r2 = tf("CreateZones", {"zonesData": [z_]}, "zone %s retry" % z_["numberStr"])
            e2 = ((r2 or {}).get("elements") or [{}])[0]
            if isinstance(e2, dict) and e2.get("elementId"):
                made.append(e2)
                log("zone %s %s made on retry (outline simplified 0.02 m, %d column holes left out)" %
                    (z_["numberStr"], z_["name"], len(geo.interiors)))
            else:
                log("FLAG zone %s %s refused: %s" % (z_["numberStr"], z_["name"], json.dumps(e)[:200]))
                rows = [r_ for r_ in rows if r_[0] != z_["numberStr"]]
        json.dump([e["elementId"] for e in made], open(zf, "w"))
    for num, nm, cn, a, why, sure in rows:
        log("ZONE %-4s %-20s %-16s %7.1f m2  %s  -- %s" % (num, nm, cn, a, "" if sure else "ASSUMED", why))
    cnt = {}
    for row in rows:
        cnt[row[2]] = cnt.get(row[2], 0) + 1
    log("zones by category: " + ", ".join("%s %d" % (n, cnt.get(n, 0)) for k, n, h in ZCAT))
    json.dump([list(r_) for r_ in rows], open(sf("zones"), "w"))


# ---------------- stage: views ----------------
def pen_widths():
    """grayscale template pens re-weighted for 1:200: cut 0.50 / non-structural cut 0.25 / outlines 0.13 /
    furniture + objects 0.10 grey / zones 0.10; annotation markers red (the board's one accent)  (= v9)"""
    P = []
    for i in (21, 22, 27, 28, 29, 31, 32, 33, 36):
        P.append({"index": i, "width": 0.50})
    for i in (7, 8):
        P.append({"index": i, "width": 0.35})
    for i in range(41, 58):
        P.append({"index": i, "width": 0.25})
    for i in (1, 2, 3, 9, 10, 11, 12, 13, 81, 82, 86, 87, 88, 89, 90, 91, 92, 93, 96):
        P.append({"index": i, "width": 0.13})
    for i in (4, 24, 44, 64, 84, 104):
        P.append({"index": i, "width": 0.10, "color": {"red": 0.55, "green": 0.55, "blue": 0.55}})
    for i in (14, 34, 54, 74, 94, 114, 83):
        P.append({"index": i, "width": 0.10})
    for i in (25, 45):
        P.append({"index": i, "width": 0.25, "color": RED})
    for i, w in ((5, 0.18), (65, 0.13), (85, 0.13), (105, 0.10)):     # template annotation pens are blue: make them grey
        P.append({"index": i, "width": w, "color": {"red": 0.35, "green": 0.35, "blue": 0.35}})
    return P


def view_lines():
    """section + elevation lines from the live model: [(id, name, start, end, depth, kind, margin)]"""
    from shapely.geometry import LineString, box
    x0, y0, z0, x1, y1, z1 = building_box()
    slabs = slab_shapes()
    walls = wall_shapes()
    stairs = [box(q["xMin"], q["yMin"], q["xMax"], q["yMax"]) for e, d, q in model("Stair") if q.get("xMin") is not None]
    # A-A: the y that cuts the most floor length (all stories) and a stair, not running along a wall face
    best = None
    y = y0 + 1.0
    while y <= y1 - 1.0:
        ln = LineString([(x0 - 1, y), (x1 + 1, y)])
        near = any(fp.bounds[3] - fp.bounds[1] < 1.0 and fp.bounds[2] - fp.bounds[0] > 2.0 and
                   fp.bounds[1] - 0.6 < y < fp.bounds[3] + 0.6 for fp, a, b in walls)
        if not near:
            sc = sum(ln.intersection(p).length for p, z in slabs) + (30.0 if any(ln.intersects(s_) for s_ in stairs) else 0.0)
            if best is None or sc > best[0]:
                best = (sc, y)
        y += 0.25
    ya = best[1] if best else (y0 + y1) / 2
    log("Section A-A: y %.2f chosen (score %.1f = floor length cut on all stories + 30 if a stair is cut)" % (ya, best[0] if best else 0))
    # B-B: through the tallest roof, nudged off walls running along y
    rq = max((q for e, d, q in model("Roof") if q.get("zMax") is not None), key=lambda q: q["zMax"], default=None)
    xb = (rq["xMin"] + rq["xMax"]) / 2 if rq else (x0 + x1) / 2
    for dx in [0.0] + [s_ * k * 0.25 for k in range(1, 13) for s_ in (1, -1)]:
        xx = xb + dx
        if not any(fp.bounds[2] - fp.bounds[0] < 1.0 and fp.bounds[3] - fp.bounds[1] > 2.0 and
                   fp.bounds[0] - 0.6 < xx < fp.bounds[2] + 0.6 for fp, a, b in walls):
            xb = xx
            break
    log("Section B-B: x %.2f (tallest roof top z %.2f, roof x %.2f..%.2f)" % (xb, rq["zMax"] if rq else 0, rq["xMin"] if rq else 0, rq["xMax"] if rq else 0))
    M, m, ms, o = MARGIN_LONG, MARGIN_SHORT, MARGIN_SECT, ELEV_OFF
    L = [("A", "Section A-A (long, looking north)", (x0 - ms, ya), (x1 + ms, ya), round(y1 - ya + 1.0, 2), "S", ms),
         ("B", "Section B-B (across, looking west)", (xb, y0 - ms), (xb, y1 + ms), round(xb - x0 + 1.0, 2), "S", ms),
         ("S", "South elevation", (x0 - M, y0 - o), (x1 + M, y0 - o), ELEV_DEPTH, "E", M),
         ("N", "North elevation", (x1 + M, y1 + o), (x0 - M, y1 + o), ELEV_DEPTH, "E", M),
         ("E", "East elevation", (x1 + o, y0 - m), (x1 + o, y1 + m), ELEV_DEPTH, "E", m),
         ("W", "West elevation", (x0 - o, y1 + m), (x0 - o, y0 - m), ELEV_DEPTH, "E", m)]
    return [(i, n, (round(a[0], 3), round(a[1], 3)), (round(b[0], 3), round(b[1], 3)), dp, k, mg) for i, n, a, b, dp, k, mg in L]


def pick(names, *tests):
    for tst in tests:
        for n in names:
            if n and tst(n):
                return n
    return None


def stage_views():
    pts = dict((a["name"], a) for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"])
    srcn = pick(list(pts), lambda n: u"◩" in n, lambda n: "Gri Tonlama" in n or "Grayscale" in n)
    pd = {"name": PEN_SET, "pens": pen_widths()}
    if srcn:
        pd["sourceAttributeId"] = {"attributeId": pts[srcn]["attributeId"]}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [pd]})
    log("pen set: %s from %r (Turkish = 11 Grayscale; same pen numbers as the INT template ASSUMED)" % (PEN_SET, asc(srcn)))
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    lines = view_lines()
    for i, nm, a, b, dp, k, mg in lines:
        log("LINE %s %-36s (%.2f, %.2f) -> (%.2f, %.2f)  depth %.1f" % (i, nm, a[0], a[1], b[0], b[1], dp))
    json.dump(lines, open(sf("lines"), "w"))
    have = [p[-1] for p, ni in tree("ProjectMap") if ni.get("type") in ("SectionItem", "ElevationItem")]
    det = {"linePenIndex": 25, "textPenIndex": 25, "storyHandleAppearance": "All", "useElementPens": True,
           "effectVectorShadow": False, "transparent": False}
    sd = [{"startCoordinate": {"x": a[0], "y": a[1]}, "endCoordinate": {"x": b[0], "y": b[1]}, "depth": dp,
           "name": nm, "id": i, "floorIndex": 0, "details": dict(det, horizontalRange="Limited")}
          for i, nm, a, b, dp, k, mg in lines if k == "S" and nm not in have]
    if sd:
        tf("CreateSections", {"sectionsData": sd}, "sections")
    ed = [{"startCoordinate": {"x": a[0], "y": a[1]}, "endCoordinate": {"x": b[0], "y": b[1]}, "depth": dp,
           "name": nm, "id": i, "floorIndex": 0, "details": dict(det, horizontalRange="Limited")}
          for i, nm, a, b, dp, k, mg in lines if k == "E" and nm not in have]
    if ed:
        r_ = tf("CreateElevations", {"elevationsData": ed}, "elevations") or {}
        bad = [e for e in r_.get("elements", []) if isinstance(e, dict) and e.get("error")]
        if bad:
            log("FLAG elevations refused: %s" % json.dumps(bad)[:300])
    log("sections %d + elevations %d made" % (len(sd), len(ed)))
    vm = tree("ViewMap")
    root = next(ni for p, ni in vm if ni.get("type") == "FolderItem" and len(p) == 2)
    pm = tree("ProjectMap")
    want = [ni for p, ni in pm if ni.get("type") in ("StoryItem", "SectionItem", "ElevationItem") or
            (ni.get("type") in ("Axonometry3DItem", "AxonometryItem") and "Generic" in (ni.get("name") or ""))]
    # the template's own model view option: read it off its floor-plan views (Kat Planlari) in the View Map
    mvo = None
    kp = [ni for p, ni in vm if ni.get("type") == "StoryItem" and len(p) >= 3 and "Kat Planlar" in (p[-2] or "")]
    if kp:
        r = tf("GetViewSettings", {"navigatorItemIds": [{"navigatorItemId": ni["navigatorItemId"]} for ni in kp[:1]]},
               "model view option of the template's floor plans")
        for v in (r or {}).get("viewSettings", []) or []:
            mvo = (v.get("viewSettings") or v).get("modelViewOptions") or mvo
    lcs = [a["name"] for a in t("GetAttributesByType", {"attributeType": "LayerCombination"})["attributes"]]
    lc = pick(lcs, lambda n: n.startswith("02 "), lambda n: "izim" in n or "Drafting" in n)
    log("Turkish template names used: model view option %r (from %r), layer combination %r (v9: 02 Drafting)" %
        (asc(mvo), asc(kp[0].get("name")) if kp else None, asc(lc)))
    vf = sf("views")
    views = json.load(open(vf)) if os.path.exists(vf) else {}
    for ni in want:
        nm = ni.get("name")
        if nm in views:
            continue
        try:
            r = t("CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                   "parentNavigatorItemId": root["navigatorItemId"]})
        except Exception:
            r = api("API.CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                         "parentNavigatorItemId": root["navigatorItemId"]})
        views[nm] = r.get("createdNavigatorItemId") or r.get("navigatorItemId") or r
    log("board views: " + ", ".join(sorted(asc(v) for v in views)))
    vs = {"penSetName": PEN_SET, "drawingScale": SCALE, "graphicOverrideCombination": "No Overrides"}
    if mvo:
        vs["modelViewOptions"] = mvo
    if lc:
        vs["layerCombination"] = lc
    items = [{"navigatorItemId": v} for v in views.values() if isinstance(v, dict) and v.get("guid")]
    for drop in ([], ["graphicOverrideCombination"], ["graphicOverrideCombination", "modelViewOptions"]):
        v_ = dict((k, x) for k, x in vs.items() if k not in drop)
        try:
            r = t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [dict(i, viewSettings=v_) for i in items]})
            log("view settings %s on %d views%s: %s" % (json.dumps(v_, ensure_ascii=True), len(items),
                                                       ("  FLAG dropped " + ", ".join(drop)) if drop else "", json.dumps(r)[:200]))
            break
        except Exception as ex:
            log("FLAG SetViewSettings %s refused: %s" % (json.dumps(v_, ensure_ascii=True), str(ex)[:200]))
    json.dump(views, open(sf("views"), "w"))


# ---------------- stage: figures ----------------
# 2D silhouettes (Archicad "Silhouette People ..." parts, pose = iSymbolType), same parts and pose codes as v9 FIGS
SIL = {"A": "Silhouette People Activities", "S": "Silhouette People Sitting and Reclining",
       "T": "Silhouette People Standing", "M": "Silhouette People Moving", "I": "Silhouette People Interacting"}
CODES = {"T": [2903, 2908, 2910, 2912, 2915, 2905, 2913, 2917, 2918, 2920, 2921],
         "S": [2203, 2204, 2205, 2206, 2207, 2216],
         "M": [2801, 2807, 2811, 2812, 2802, 2804, 2808, 2815, 2816, 2819, 2820],
         "I": [2305, 2303, 2310, 2311, 2312], "A": [2405, 2406]}
WID = {"T": 0.8, "S": 1.1, "M": 1.0, "I": 2.0, "A": 1.8}     # room each pose needs along the view, m (ASSUMED widths)
MIX_IN = "TSIMTSMT"           # v9 mix indoors: standing, sitting, groups, moving
MIX_OUT = "MTIAMTIT"          # outdoors: moving, standing, groups, cyclist / parent with kids
STEP = {"S": 6.0, "E": 9.0}   # one figure per this many metres of free floor (v9: A-A 14 in 84 m on two floors)
TREE = "2D Tree Silhouette Side View"   # Archicad 30 library, 6.36 x 10.00 m (laptop list 10 Dec)
CLEAR = 0.45                  # figures keep this far from walls, stairs, columns


def _ivals_minus(iv, cuts):
    out = list(iv)
    for c0, c1 in cuts:
        nxt = []
        for a, b in out:
            if c1 <= a or c0 >= b:
                nxt.append((a, b))
                continue
            if c0 > a:
                nxt.append((a, c0))
            if c1 < b:
                nxt.append((c1, b))
        out = nxt
    return out


def _s_ivals(geom, p0, u):
    out = []
    for g in (getattr(geom, "geoms", None) or [geom]):
        if g.is_empty or g.geom_type not in ("LineString", "LinearRing"):
            continue
        ss = [(x - p0[0]) * u[0] + (y - p0[1]) * u[1] for x, y in g.coords]
        out.append((min(ss), max(ss)))
    return out


def libname(int_name):
    """the loaded library's own name of an INT part (Begum's template loads the libpacks with Turkish names,
    e.g. 'Silhouette People Standing.gsm' = 'Siluet Insanlar Ayakta Duran'); found by file name, live"""
    if "libmap" not in _CACHE:
        mp = {}
        try:
            for p in t("GetAvailableLibraryParts").get("libraryParts") or []:
                fn = p.get("fileName") or ""
                if fn.lower().endswith(".gsm"):
                    mp[fn[:-4]] = p.get("documentName") or fn[:-4]
        except Exception as ex:
            log("FLAG GetAvailableLibraryParts: %s" % str(ex)[:200])
        _CACHE["libmap"] = mp
    n = _CACHE["libmap"].get(int_name)
    if not n:
        log("FLAG library part %r not found by file name: INT name used" % int_name)
    return n or int_name


def stage_figures():
    from shapely.geometry import LineString, Point, box
    from shapely.ops import unary_union
    views = json.load(open(sf("views")))
    lines = json.load(open(sf("lines")))
    for ty in ("Wall", "Slab", "Roof", "Column", "Stair", "Railing", "Object"):
        model(ty)                     # read everything from a plan window before the view windows open
    building_box()
    sil = dict((k, libname(v)) for k, v in SIL.items())
    tree_n = libname(TREE)
    log("library names (live): " + ", ".join("%s = %s" % (v, asc(sil[k])) for k, v in SIL.items()) + ", %s = %s" % (TREE, asc(tree_n)))
    st = stories()
    zg = st[0][1] if st else 0.0
    slabs = slab_shapes()
    walls = wall_shapes()
    solid = walls + [(box(q["xMin"], q["yMin"], q["xMax"], q["yMax"]), q["zMin"], q["zMax"])
                     for ty in ("Column", "Stair") for e, d, q in model(ty) if q.get("xMin") is not None]
    foot = unary_union([p for p, z in slabs if abs(z - zg) < 0.6]) if slabs else None
    people = []
    for e, d, q in model("Object"):
        dd = d.get("details") or {}
        lib = (dd.get("libPart") or {}).get("name") or ""
        if lib.startswith(PEOPLE) and dd.get("origin"):
            people.append((dd["origin"]["x"], dd["origin"]["y"], q.get("zMin", 0.0)))
    log("ground (outside) taken as the lowest story level %.2f: the model has no terrain mesh  ASSUMED" % zg)
    fp = sf("figures")
    old = json.load(open(fp)) if os.path.exists(fp) else {}
    made = {}
    for vid, vn, a, b, dp, kind, mg in lines:
        if vn not in views:
            log("FLAG view %s missing: no figures" % vn)
            continue
        p0 = (a[0], a[1])
        ln_ = math.hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / ln_, (b[1] - a[1]) / ln_)
        s0 = p0[0] * u[0] + p0[1] * u[1]                 # view x of the line start (view x = model point . u)
        line = LineString([a, b])
        vleft = (-u[1], u[0])                              # the view looks to the left of its line
        runs = []                                          # (a, b, z, indoor) in metres from the line start
        trees = []
        if kind == "S":
            levels = sorted(set(round(z, 2) for p, z in slabs))
            for z in [zg] + [z for z in levels if z > zg + 0.6]:
                if abs(z - zg) < 0.01:
                    base = [(0.0, ln_)]
                else:
                    base = []
                    for p, zz in slabs:
                        if abs(zz - z) < 0.01:
                            base += _s_ivals(line.intersection(p), p0, u)
                cuts = []
                for f_, z0, z1 in solid:
                    if z0 <= z + 0.5 <= z1 or (z0 <= z + 1.6 <= z1):
                        for c0, c1 in _s_ivals(line.intersection(f_), p0, u):
                            cuts.append((c0 - CLEAR, c1 + CLEAR))
                for x, y, zz in people:                    # Begum's 3D people near the cut stay clear
                    dist = (x - p0[0]) * vleft[0] + (y - p0[1]) * vleft[1]
                    if 0.0 <= dist <= 3.0 and abs(zz - z) < 0.6:
                        sx = (x - p0[0]) * u[0] + (y - p0[1]) * u[1]
                        cuts.append((sx - 0.7, sx + 0.7))
                for r0, r1 in _ivals_minus(base, cuts):
                    if r1 - r0 >= 1.2:
                        mid = (r0 + r1) / 2
                        pm = Point(p0[0] + u[0] * mid, p0[1] + u[1] * mid)
                        indoor = z > zg + 0.6 or (foot is not None and foot.contains(pm))
                        runs.append((r0, r1, z, indoor))
        else:
            x0, y0, z0_, x1, y1, z1_ = building_box()
            cs = [(cx - p0[0]) * u[0] + (cy - p0[1]) * u[1] for cx in (x0, x1) for cy in (y0, y1)]
            b0, b1 = min(cs), max(cs)
            off = 4.0 if mg >= MARGIN_LONG else 1.6       # tree centre outside the building's end
            trees = [b0 - off, b1 + off]
            cuts = [(c - 1.2, c + 1.2) for c in trees]
            for x, y, zz in people:
                if foot is None or not foot.contains(Point(x, y)):
                    sx = (x - p0[0]) * u[0] + (y - p0[1]) * u[1]
                    cuts.append((sx - 0.7, sx + 0.7))
            for r0, r1 in _ivals_minus([(b0 - 2.0, b1 + 2.0)], cuts):
                if r1 - r0 >= 1.2:
                    runs.append((r0, r1, zg, False))
        figs, ni, no = [], 0, 0
        for r0, r1, z, indoor in runs:
            L = r1 - r0
            n = int(L // STEP[kind]) or (1 if L >= 2.5 else 0)
            for i in range(n):
                c = r0 + L * (i + 0.5) / n
                room = L / n - 0.5
                if indoor:
                    k = MIX_IN[ni % len(MIX_IN)]
                    ni += 1
                else:
                    k = MIX_OUT[no % len(MIX_OUT)]
                    no += 1
                if WID[k] > room:
                    k = "T" if WID["T"] <= room else None
                if not k:
                    continue
                code = CODES[k][(len(figs)) % len(CODES[k])]
                figs.append((round(s0 + c, 3), round(z, 3), code, k))
        t("ChangeWindow", {"navigatorItemId": views[vn]})
        if old.get(vn):
            try:
                t("DeleteElements", {"elements": [{"elementId": g} for g in old[vn]]})
            except Exception as ex:
                log("old figures in %s not deleted: %s" % (vn, ex))
        objs = [{"libraryPartName": sil[k], "coordinates": {"x": x, "y": z, "z": 0.0}, "angle": 0.0,
                 "parameters": [{"name": "iSymbolType", "value": c}]} for x, z, c, k in figs]
        objs += [{"libraryPartName": tree_n,"coordinates": {"x": round(s0 + c, 3), "y": round(zg, 3), "z": 0.0}, "angle": 0.0}
                 for c in trees]
        r = tf("CreateObjects", {"objectsData": objs}, "figures in " + vn) if objs else {}
        res = (r or {}).get("elements", [])
        made[vn] = [e["elementId"] for e in res if isinstance(e, dict) and e.get("elementId")]
        ntree = sum(1 for e in res[len(figs):] if isinstance(e, dict) and e.get("elementId"))
        mix = {}
        for f_ in figs:
            mix[f_[3]] = mix.get(f_[3], 0) + 1
        log("figures: %-36s %d people (%s) + %d of %d trees, %d floor runs" % (
            vn, len(figs), " ".join("%s%d" % kv for kv in sorted(mix.items())), ntree, len(trees), len(runs)) +
            ("" if len(made[vn]) == len(objs) else "  FLAG %d of %d made, first error %s" % (
                len(made[vn]), len(objs), json.dumps(next((e for e in res if isinstance(e, dict) and e.get("error")), {}))[:160])))
    log("2D tree part %r: the hub / v9 scripts place no tree part, this one is ASSUMED to match the hub elevations" % TREE)
    json.dump(made, open(fp, "w"))


# ---------------- stage: roofs ----------------
def stage_roofs():
    """roof plan: every roof plane shows its outline + cover fill on the stories above its home story (= v9)"""
    st = stories()
    top = st[-1][0] if st else 0
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": top})
    rf = t("GetElementsByType", {"elementType": "Roof"})["elements"]
    vis = {"showOnHome": True, "showAllAbove": True}
    lts = t("GetAttributesByType", {"attributeType": "Line"})["attributes"]
    sl = next((a for a in lts if a["name"] in ("Solid", u"Düz", u"Kesiksiz", u"Sürekli", u"Düz Çizgi")),
              None) or min(lts, key=lambda a: a.get("index", 99))
    solid = sl["attributeId"]
    log("solid line type: %r" % asc(sl["name"]))
    d_ = dict(displayOption="AbstractAll", viewDepthLimitation="EntireElement", isAutoOnStoryVisibility=False,
              visibility=vis, fillVisibility=vis, aboveViewLinePen=47, aboveViewLineTypeId=solid)
    try:
        r = t("ModifyRoofs", {"roofsWithDetails": [dict(e, **d_) for e in rf]})
    except Exception as ex:
        # this PC's Tapir: ModifyRoofs takes geometry only; the display fields are RoofDetails of SetDetailsOfElements
        log("ModifyRoofs takes no display fields here (%s): SetDetailsOfElements instead" % str(ex)[:120])
        r = None
        for drop in ([], ["aboveViewLinePen", "aboveViewLineTypeId"]):
            dd_ = dict((k, v) for k, v in d_.items() if k not in drop)
            try:
                r = t("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": e["elementId"], "details": {
                    "typeSpecificDetails": dd_}} for e in rf]})
                if drop:
                    log("FLAG roof overhead line pen / type not set (refused)")
                break
            except Exception as ex2:
                log("SetDetailsOfElements roofs %s refused: %s" % (sorted(dd_), str(ex2)[:200]))
        r = r or {}
    ok = sum(1 for x in r.get("executionResults", []) if x.get("success"))
    log("roof plan display: %d of %d roofs shown on the stories above (top story %d)" % (ok, len(rf), top) + ("" if ok == len(rf) else "  FLAG"))


# ---------------- stage: layout ----------------
PEN_RULE = (u"PEN RULE 1/200   cut structure 0.50  |  cut partitions 0.25  |  projection + outlines 0.13  |  "
            u"furniture, fixtures 0.10 grey  |  zones: pale fills  |  red: section + elevation markers only")
LM, GAPX, GAPY, TITLE_H = 15.0, 20.0, 14.0, 100.0     # mm: sheet margin, column gap, row gap (incl. view title), title block


def slots():
    """hub arrangement, every size from the live model at 1:200; STOP (no rescale) if it does not fit"""
    x0, y0, z0, x1, y1, z1 = building_box()
    lines = json.load(open(sf("lines")))
    st = stories()
    k = 1000.0 / SCALE                                          # model m -> sheet mm
    pc = (x0 - PLAN_MARGIN, x1 + PLAN_MARGIN, y0 - PLAN_MARGIN, y1 + PLAN_MARGIN)
    pw, ph = (pc[1] - pc[0]) * k, (pc[3] - pc[2]) * k
    zlo, zhi = min(z0, st[0][1] if st else 0.0) - 0.5, max(z1, 10.0) + 0.8     # 10 m = tree height
    by = dict((i, (nm, a, b)) for i, nm, a, b, dp, kd, mg in lines)

    def vclip(i):
        nm, a, b = by[i]
        ln_ = math.hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / ln_, (b[1] - a[1]) / ln_)
        s0 = a[0] * u[0] + a[1] * u[1]
        return nm, (s0, s0 + ln_, zlo, zhi)
    S = []
    names = [n for i, lv, n in st]
    lvl = dict((n, lv) for i, lv, n in st)
    top = SHEET[1] - LM
    yb = top
    for n in names:
        yb -= GAPY + ph
        title = u"%s PLAN  %+.2f" % (asc(n).upper(), lvl[n]) if n != names[-1] else u"ROOF PLAN  %+.2f" % lvl[n]
        S.append((n, pc, LM, yb, title.replace("FLOOR PLAN", "FLOOR PLAN")))
    if yb < LM + TITLE_H:
        raise RuntimeError("STOP: plans do not fit at 1:200: 3 x %.0f mm + gaps reach %.0f mm, title block needs %.0f mm" % (ph, yb, LM + TITLE_H))
    xr = LM + pw + GAPX
    yr = top
    for i in ("A", "S", "N"):
        nm, c = vclip(i)
        h = (c[3] - c[2]) * k
        yr -= GAPY + h
        S.append((nm, c, xr, yr, asc(nm).upper().replace("(", " ").replace(")", "")))
        if xr + (c[1] - c[0]) * k > SHEET[0] - LM:
            raise RuntimeError("STOP: %s is %.0f mm wide at 1:200, right column has %.0f mm" % (nm, (c[1] - c[0]) * k, SHEET[0] - LM - xr))
    xx, hrow = xr, 0.0
    for i in ("B", "E", "W"):
        nm, c = vclip(i)
        w, h = (c[1] - c[0]) * k, (c[3] - c[2]) * k
        hrow = max(hrow, h)
        S.append((nm, c, xx, yr - GAPY - h, asc(nm).upper().replace("(", " ").replace(")", "")))
        xx += w + 12.0
    if xx - 12.0 > SHEET[0] - LM:
        raise RuntimeError("STOP: B-B + E + W are %.0f mm wide at 1:200, right column has %.0f mm" % (xx - 12.0 - xr, SHEET[0] - LM - xr))
    axo = (xr, LM, SHEET[0] - LM, yr - GAPY - hrow - GAPY)
    if axo[3] - axo[1] < 120:
        raise RuntimeError("STOP: axonometry box only %.0f mm high" % (axo[3] - axo[1]))
    log("layout at 1:200: plans %.0f x %.0f mm, long views %.0f mm wide, row B-B/E/W %.0f mm, axo box %.0f x %.0f mm" %
        (pw, ph, (vclip("A")[1][1] - vclip("A")[1][0]) * k, xx - 12.0 - xr, axo[2] - axo[0], axo[3] - axo[1]))
    return S, axo


def stage_layout():
    views = json.load(open(sf("views")))
    SL, AXO = slots()
    fp = sf("layout")
    st = json.load(open(fp)) if os.path.exists(fp) else {}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [{"name": PEN_SET, "isActiveForLayout": True}]})
    found = [d for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name") == LAYOUT]
    if found and not st.get("db"):
        st = {"db": found[0]["databaseId"], "els": []}
    if not st.get("db"):
        base = {"layoutName": LAYOUT, "paperWidth": SHEET[0], "paperHeight": SHEET[1], "position": "last",
                "layoutParameters": {"leftMargin": 10, "rightMargin": 10, "topMargin": 10, "bottomMargin": 10,
                                     "doNotIncludeInNumbering": True}}
        masters = [ni.get("name") for p, ni in tree("LayoutBook") if ni.get("type") == "MasterLayoutItem"]
        r = None
        for mst in [u"Bergama A0 board"] + [None] + masters:
            if mst is not None and mst != u"Bergama A0 board" and mst not in masters:
                continue
            try:
                r = t("CreateLayout", {"layoutsData": [dict(base, **({"masterLayoutName": mst} if mst else {}))]})
                log("layout master: %r" % asc(mst) + ("  FLAG (Begum's Turkish master)" if mst in masters else ""))
                break
            except Exception as ex:
                log("CreateLayout with master %r refused: %s" % (asc(mst), str(ex)[:160]))
        if r is None:
            raise RuntimeError("STOP: CreateLayout refused with every master")
        log("CreateLayout answer: %s" % json.dumps(r)[:300])
        lay = (r.get("databases") or r.get("layouts") or [r])[0]
        st = {"db": lay.get("databaseId"), "nav": lay.get("navigatorItemId"), "els": []}
        if not st["db"]:
            raise RuntimeError("STOP: layout made but no databaseId returned")
        log("layout: %s A0 %dx%d" % (LAYOUT, SHEET[0], SHEET[1]))
    elif st.get("els"):
        t("ChangeWindow", {"databaseId": st["db"]})
        tf("DeleteElements", {"elements": [{"elementId": g} for g in st["els"]]}, "old layout elements")
        st["els"] = []
    db = st["db"]
    k = 0.001 / SCALE * 1000.0                                  # model m -> layout m
    dd = []
    for vn, (x0, x1, y0, y1), L, B, title in SL:
        if vn not in views:
            log("FLAG view %s missing on the layout" % vn)
            continue
        L, B = L / 1000.0, B / 1000.0
        w, h = (x1 - x0) * k, (y1 - y0) * k
        dd.append({"navigatorItemId": views[vn], "layoutDatabaseId": db, "name": title, "scale": 1.0, "angle": 0.0,
                   "position": {"x": L - x0 * k, "y": B - y0 * k},
                   "clipPolygon": [{"x": L, "y": B}, {"x": L + w, "y": B}, {"x": L + w, "y": B + h}, {"x": L, "y": B + h}]})
    r = t("CreateDrawings", {"drawingsData": dd})
    ids = [e.get("elementId") for e in r.get("elements", []) if isinstance(e, dict)]
    st["els"] += [i for i in ids if i]
    log("drawings: %d of %d placed" % (len([i for i in ids if i]), len(dd)) + ("" if all(ids) else "  FLAG " + json.dumps(r)[:300]))
    pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
    dr = [i for i in ids if i]
    # this PC's Archicad places a new drawing by its content box, not by the view origin: anchor every drawing at its
    # own origin so 'position' puts model / view (0, 0) where v9's arithmetic expects it
    tf("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": i, "details": {"typeSpecificDetails": {
        "penTableUsageMode": "OwnPenTable", "penTableIndex": pti, "titleLibraryPartIndex": 0,
        "useOwnOriginAsAnchor": True, "pos": d_["position"]}}} for i, d_ in zip(ids, dd) if i]}, "drawing pen set + origin anchor")
    t("ChangeWindow", {"databaseId": db})
    tf("UpdateDrawings", {"elements": [{"elementId": i} for i in dr]}, "update drawings")
    # axonometry: the 3D window fitted to the building, placed as a drawing of the 3D view, scaled to its box (n.t.s.);
    # this PC's Tapir has no CreatePictures. The 3D window is also saved as a PNG (artifact / check).
    ax0, ay0, ax1, ay1 = [v / 1000.0 for v in AXO]
    pax = next((ni for p, ni in tree("ProjectMap") if ni.get("type") in ("Axonometry3DItem", "AxonometryItem")
                and "Generic" in (ni.get("name") or "")), None)
    axk = None
    if pax:
        # a 3D drawing shows its view's stored camera, not the window zoom: fit the Project Map axonometry to the
        # building, then clone it into the View Map (the clone keeps that camera) and place the clone
        zel = [e for ty in ("Roof", "Wall") for e, d, q in model(ty)]
        t("ChangeWindow", {"navigatorItemId": pax["navigatorItemId"]})
        tf("ZoomToElements", {"elements": zel}, "axonometry fit")
        tf("RebuildView")
        tf("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(OUT_DIR, "begum_board_%s_axo.png" % PROJ[0])}, "axonometry image")
        if not views.get("Board axonometry"):
            root = next(ni for p, ni in tree("ViewMap") if ni.get("type") == "FolderItem" and len(p) == 2)
            r = api("API.CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": pax["navigatorItemId"],
                                                         "parentNavigatorItemId": root["navigatorItemId"]})
            views["Board axonometry"] = r.get("createdNavigatorItemId") or r
            json.dump(views, open(sf("views"), "w"))
            log("axonometry view cloned with the fitted camera")
        axk = "Board axonometry"
    if axk:
        t("ChangeWindow", {"databaseId": db})
        r = tf("CreateDrawings", {"drawingsData": [{"navigatorItemId": views[axk], "layoutDatabaseId": db, "name": "AXONOMETRY",
                                                     "scale": 1.0, "angle": 0.0, "position": {"x": ax0, "y": ay0}}]}, "axonometry drawing") or {}
        ax = [e for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        if ax:
            st["els"] += [e["elementId"] for e in ax]
            bd = t("GetDetailsOfElements", {"elements": ax})["detailsOfElements"][0]["details"]["bounds"]
            w, h = bd["xMax"] - bd["xMin"], bd["yMax"] - bd["yMin"]
            f = min((ax1 - ax0) / w, (ay1 - ay0) / h) * 0.90     # 0.98 let the roofs touch the frame (PDF check)
            tf("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": ax[0]["elementId"], "details": {"typeSpecificDetails": {
                "ratio": f, "pos": {"x": (ax0 + ax1) / 2 - w * f / 2, "y": (ay0 + ay1) / 2 - h * f / 2}, "titleLibraryPartIndex": 0,
                "penTableUsageMode": "OwnPenTable", "penTableIndex": pti}}}]}, "axonometry fit in its box")
            tf("UpdateDrawings", {"elements": ax}, "update axonometry")
            log("axonometry drawing %.0f x %.0f mm at ratio 1, enlarged x%.2f into its box" % (w * 1000, h * 1000, f))
    else:
        log("FLAG no Generic Axonometry view: no axonometry")
    t("ChangeWindow", {"databaseId": db})
    tx = [{"coordinate": {"x": LM / 1000.0, "y": 0.085, "z": 0}, "text": u"BERGAMA COMMUNITY BUILDING, Begum Arslan", "height": 14.0,
           "pen": 6, "style": {"bold": True, "anchor": "LeftBottom"}},
          {"coordinate": {"x": LM / 1000.0, "y": 0.062, "z": 0},
           "text": u"%s | plans, sections, elevations 1/200 | %s" % (SOURCE_NAME, time.strftime("%d %b %Y").lstrip("0")),
           "height": 5.0, "pen": 6, "style": {"anchor": "LeftBottom"}},
          {"coordinate": {"x": LM / 1000.0, "y": 0.030, "z": 0}, "text": PEN_RULE, "height": 3.2, "pen": 6,
           "style": {"anchor": "LeftBottom"}},
          {"coordinate": {"x": LM / 1000.0, "y": 0.018, "z": 0},
           "text": u"Model north is up (real site north not verified). Room names read from the furniture in each room.",
           "height": 3.2, "pen": 6, "style": {"anchor": "LeftBottom"}}]
    for vn, (x0, x1, y0, y1), L, B, title in SL:
        tx.append({"coordinate": {"x": L / 1000.0, "y": (B + (y1 - y0) * k * 1000 + 3) / 1000.0, "z": 0}, "text": title + u"   1/200",
                   "height": 3.5, "pen": 6, "style": {"bold": True, "anchor": "LeftBottom"}})
    tx.append({"coordinate": {"x": ax0, "y": ay1 + 0.003, "z": 0}, "text": u"AXONOMETRY   n.t.s.", "height": 3.5, "pen": 6,
               "style": {"bold": True, "anchor": "LeftBottom"}})
    g = SL[0]                                               # N mark: above the top-right corner of the first plan
    tx.append({"coordinate": {"x": (g[2] + (g[1][1] - g[1][0]) * k * 1000 - 4) / 1000.0, "y": (g[3] + (g[1][3] - g[1][2]) * k * 1000 + 11) / 1000.0, "z": 0},
               "text": u"N", "height": 8.0, "pen": 6, "style": {"bold": True, "anchor": "MiddleTop", "justification": "Center"}})
    r = t("CreateTexts", {"textsData": tx, "databaseId": db})
    st["els"] += [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
    log("layout texts: %d" % len(tx))
    json.dump(st, open(fp, "w"))
    t("ChangeWindow", {"databaseId": db})
    tf("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(OUT_DIR, "begum_board_%s_preview.png" % PROJ[0]), "entireDrawing": True},
       "layout preview")


# ---------------- stage: pdf ----------------
def stage_pdf():
    st = json.load(open(sf("layout")))
    out = os.path.join(OUT_DIR, PDF_NAME)
    import fitz
    done = False
    try:
        sets = [s.get("name") for s in t("GetPublisherSets").get("publisherSets", [])]
        ps, sel = None, []
        for s_ in sets:          # the set whose tree holds the board layout (Turkish template: "1 - Paftalar")
            pub = []

            def walk(n):
                ni = n.get("navigatorItem", n)
                pub.append(ni)
                for c in ni.get("children", []) or []:
                    walk(c)
            walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": "PublisherSets", "name": s_}})["navigatorTree"]["rootItem"])
            sel = [ni["navigatorItemId"] for ni in pub if ni.get("type") == "LayoutItem" and ni.get("name") == LAYOUT]
            if sel:
                ps = s_
                break
        if not sel:
            raise RuntimeError("layout %s is in no publisher set (%s)" % (LAYOUT, ", ".join(asc(s_) for s_ in sets)))
        t0 = time.time() - 2
        r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT_DIR,
                                      "selectedNavigatorItemIds": [{"navigatorItemId": sel[0]}]}, timeout=1800.0)
        log("published %r -> %s: %s" % (asc(ps), OUT_DIR, json.dumps(r)[:300]))
        new = [p for p in r.get("writtenFiles", []) if p.lower().endswith(".pdf")]
        for root_, ds_, fs_ in os.walk(OUT_DIR):     # this Tapir returns no file list: take the PDFs written just now
            if "original_do_not_edit" in root_:
                continue
            new += [os.path.join(root_, x) for x in fs_ if x.lower().endswith(".pdf") and x != PDF_NAME and
                    os.path.getmtime(os.path.join(root_, x)) >= t0 and os.path.join(root_, x) not in new]
        log("PDFs written by the publisher: %s" % ", ".join(asc(os.path.basename(p)) for p in new))
        for fpdf in new:
            d = fitz.open(fpdf)
            pg = [i for i, p in enumerate(d) if p.rect.width > 3000]
            if pg:
                o = fitz.open()
                o.insert_pdf(d, from_page=pg[0], to_page=pg[0])
                o.save(out)
                o.close()
                done = True
            d.close()
            if pg:
                os.remove(fpdf)
    except Exception as ex:
        log("FLAG publisher route: %s" % str(ex)[:300])
    if not done:
        # fallback: the layout window saved as an image, placed on one A0 page (raster, not vector)
        png = os.path.join(OUT_DIR, "begum_board_%s_preview.png" % PROJ[0])
        t("ChangeWindow", {"databaseId": st["db"]})
        tf("SaveCurrentWindowAsImage", {"imageFilePath": png, "entireDrawing": True}, "layout image for the PDF")
        o = fitz.open()
        pg = o.new_page(width=SHEET[0] / 25.4 * 72, height=SHEET[1] / 25.4 * 72)
        pg.insert_image(pg.rect, filename=png, keep_proportion=True)
        o.save(out)
        o.close()
        log("FLAG board PDF made from the layout IMAGE (raster), the layout is in no publisher set")
    d = fitz.open(out)
    p = d[0]
    pix = p.get_pixmap(matrix=fitz.Matrix(2400.0 / p.rect.width, 2400.0 / p.rect.width))
    pix.save(os.path.join(OUT_DIR, "Bergama_Begum_board_A0_2400.png"))
    log("board PDF: %s  %d page(s), %.0f x %.0f mm, %d bytes; preview PNG %dx%d" % (
        out, len(d), p.rect.width / 72 * 25.4, p.rect.height / 72 * 25.4, os.path.getsize(out), pix.width, pix.height))
    d.close()


STAGES = ("zones", "views", "figures", "roofs", "layout", "pdf")


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    lf = os.path.join(LOG_DIR, "begum_board_%s.txt" % time.strftime("%Y-%m-%d_%H%M"))
    try:
        find_port()
        st = [a for a in sys.argv[1:] if a in STAGES] or list(STAGES)
        log("Begum community board v1  %s  stages %s  port %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), st, URL))
        pi = t("GetProjectInfo")
        PROJ[0] = os.path.splitext(pi.get("projectName"))[0]
        if "original_do_not_edit" in (pi.get("projectPath") or ""):
            raise RuntimeError("STOP: the open file is Begum's original")
        log("project: %s  (%s)" % (PROJ[0], pi.get("projectPath")))
        tf("SetDialogAutoClose", {"enabled": True})
        for s in st:
            try:
                globals()["stage_" + s]()
            except Exception as ex:
                log("FLAG stage %s stopped: %s" % (s, str(ex)[:400]))
                if str(ex).startswith("STOP"):
                    break
            if tf("SaveProject", None, "save after " + s) is not None:
                log("saved after %s" % s)
    finally:
        with open(lf, "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))
        print("log: " + lf)


if __name__ == "__main__":
    main()
