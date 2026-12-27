# -*- coding: utf-8 -*-
"""Bergama building drawings v1 (23 Dec 2026): the 1:200 set of one personal building for the Final Review sheet.

Works on ONE open Archicad with a COPY of the building file (its name must hold "_final_review"):
  1. stage "archicad": pen set from pen_master_v7.json, one plan view per floor with zones, section A-A (long) and B-B
     (across), four elevations, all 1:200, each on its own scratch layout; SaveProject (the copy), UpdateDrawings, one
     publish; <name>_raw.pdf + <name>_drawings.json. Nothing is deleted; no zone, wall or other element is changed.
  2. stage "post": one PDF per drawing at true 1:200 with room names, dimensions, levels, section marks, title, scale bar
     and north arrow in the sizes of text_sizes_v1.json; all numbers are read from the model (storeys, zones, walls, columns).
     Colours: archicad_colours_v1.json turns the file's colours into the board's pens; a colour it does not know is told.

python bergama_building_drawings_v1.py --port P --project <exact file name without .pln> --name hub [--rot 310.094]
       [--out DIR] [--cut-a M] [--cut-b M] [--reach M] [--mvo NAME] [--layers NAME] [--layers-cut NAME] [--overrides NAME] [--post-only] [--compact] [--left M] [--right M]
--compact (with --post-only): the same drawings with margins as narrow as the marks allow, for a full sheet.
--reach: plans and elevations show M more on the left of the plan (low x), for a ramp or terrace far past the walls.
--left (with --compact): left edge of the plans in file m, for a ramp or terrace that reaches far past the walls.
--low (with --compact): lowest thing in the plans in file m, for a ramp in front of the walls; the long dimension then comes from bergama_sheet_notes_v1.py.
--right (with --compact): metres right of the building in the plans (4 without it), for trees that stand there.
Parts published one by one (plans, cuts, elevations): give each its own folder; in the plans' json the sections carry "elsewhere": true, only their marks are drawn.
--layers-cut = another layer combination for sections and elevations (one without the zones: their colour blocks hide what stands behind).
--rot = rotation of the building on the site (deg, counter-clockwise): gives north and the real names of the elevations.
--cut-a / --cut-b = position of the cut (model y for the long one along x, model x for the other); without them the cut
goes through a stair and the most rooms, never along a wall.
"""
import colorsys
import json
import math
import os
import re
import sys
import time
import urllib.request

VERSION = "building_drawings v1"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
SCALE = 200
PEN_SET = u"14 Bergama final review 200"
POS = (20.0, 330.0)          # mm on the scratch layout: above an A3 master's own frame
CTX_PLAN = 7.0               # m of surroundings kept round the plan (section marks and dimensions sit in it)
CTX_CUT = 7.0                # m kept beside the building in sections and elevations
MM = 72.0 / 25.4
LOG = []
URL = [None]


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


NAME = arg("--name", "building")
OUT = arg("--out", os.path.join(ROOT, "output", "final_review", NAME))
ROT = float(arg("--rot")) if arg("--rot") else None
TIGHT = "--compact" in sys.argv


def log(s):
    LOG.append(s)
    print(s, flush=True)


def data(*rel):
    p = os.path.join(HERE, "..", *rel)
    if not os.path.exists(p):
        raise SystemExit("STOP: %s not found beside the script's kit folder" % os.path.join(*rel))
    return json.load(open(p, encoding="utf-8"))


# ---------------- Archicad ----------------
def _post(body, timeout=900.0):
    req = urllib.request.Request(URL[0], json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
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
    try:
        return t(name, params)
    except Exception as ex:
        log("FLAG %s (%s): %s" % (what or name, name, str(ex)[:200]))
        return None


def api(name, params=None):
    b = {"command": name}
    if params is not None:
        b["parameters"] = params
    r = _post(b)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    return r.get("result") or {}


def tree(kind, name=None):
    out = []
    nt = {"type": kind}
    if name:
        nt["name"] = name

    def walk(n, path):
        ni = n.get("navigatorItem", n)
        out.append((path + [ni.get("name")], ni))
        for c in ni.get("children", []) or []:
            walk(c, path + [ni.get("name")])
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": nt})["navigatorTree"]["rootItem"], [])
    return out


def connect():
    if not arg("--port") or not arg("--project"):
        raise SystemExit("STOP: give --port and --project (the exact name of the copy). Nothing sent.")
    URL[0] = "http://127.0.0.1:%d" % int(arg("--port"))
    nm = (t("GetProjectInfo").get("projectName") or "").strip()
    if nm.lower().split(".pln")[0] != arg("--project").lower().split(".pln")[0] or "_final_review" not in nm.lower():
        raise SystemExit("STOP: port %s has %r open, not the _final_review copy asked for. Nothing changed." % (arg("--port"), nm))
    log("project: %s" % nm)
    return nm


def _box(o):
    """first box found in a Tapir answer: x0, y0, x1, y1"""
    if isinstance(o, dict):
        ks = dict((k_.lower(), v) for k_, v in o.items())
        if all(isinstance(ks.get(q), (int, float)) for q in ("xmin", "ymin", "xmax", "ymax")):
            return ks["xmin"], ks["ymin"], ks["xmax"], ks["ymax"]
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            r = _box(v)
            if r:
                return r
    return None


def boxes(ty):
    """3D boxes of all elements of one type, model m: x0, x1, y0, y1, z0, z1"""
    try:
        e_ = t("GetElementsByType", {"elementType": ty}).get("elements") or []
    except Exception as ex:
        log("FLAG %s: %s" % (ty, str(ex)[:160]))
        return []
    out = []
    for i in range(0, len(e_), 300):
        r = tf("Get3DBoundingBoxes", {"elements": e_[i:i + 300]}, "boxes " + ty) or {}
        for q in r.get("boundingBoxes3D") or []:
            q = (q or {}).get("boundingBox3D") or q or {}
            if "xMin" in q:
                out.append(tuple(float(q[k]) for k in ("xMin", "xMax", "yMin", "yMax", "zMin", "zMax")))
    return out


def poly_area(p):
    return abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2.0


def measure():
    """storeys, zones, building box, walls and columns, all from the open model"""
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    M = {"stories": sorted([{"index": s.get("index", i), "level": float(s.get("level", 0.0)), "name": s.get("uName") or s.get("name") or ""}
                            for i, s in enumerate(t("GetStories").get("stories") or [])], key=lambda s: s["level"])}
    e_ = t("GetElementsByType", {"elementType": "Zone"}).get("elements") or []
    zs = []
    for i in range(0, len(e_), 300):
        for d in t("GetDetailsOfElements", {"elements": e_[i:i + 300]}).get("detailsOfElements") or []:
            dd = d.get("details") or {}
            po = lambda h: [(round(float(p["x"]), 3), round(float(p["y"]), 3))
                            for p in (h.get("polygonOutline") or h.get("polygonCoordinates") or []) if "x" in p]
            p = po(dd)
            if len(p) >= 3:
                holes = [h for h in (po(x) for x in dd.get("holes") or []) if len(h) >= 3]
                zs.append({"name": (dd.get("name") or "").strip(), "story": d.get("floorIndex", 0), "poly": p, "holes": holes,
                           "area": round(poly_area(p) - sum(poly_area(h) for h in holes), 1)})
    if not zs:
        raise SystemExit("STOP: no zones in this file, so the building cannot be told from its surroundings")
    M["zones"] = zs
    X = [p[0] for z in zs for p in z["poly"]]
    Y = [p[1] for z in zs for p in z["poly"]]
    zb = (min(X), max(X), min(Y), max(Y))
    near = lambda b: zb[0] - 3 <= (b[0] + b[1]) / 2 <= zb[1] + 3 and zb[2] - 3 <= (b[2] + b[3]) / 2 <= zb[3] + 3
    fits = lambda b: b[1] - b[0] <= (zb[1] - zb[0]) * 1.4 + 6 and b[3] - b[2] <= (zb[3] - zb[2]) * 1.4 + 6
    M["walls"] = [b for b in boxes("Wall") if near(b)]
    M["columns"] = [b for b in boxes("Column") if near(b)]
    M["column_feet"] = []                                # foot of each column (x, y, z0, z1): a leaning column's box middle is no axis
    e_ = t("GetElementsByType", {"elementType": "Column"}).get("elements") or []
    for i in range(0, len(e_), 300):
        bs = (t("Get3DBoundingBoxes", {"elements": e_[i:i + 300]}).get("boundingBoxes3D") or [])
        for d, q in zip(t("GetDetailsOfElements", {"elements": e_[i:i + 300]}).get("detailsOfElements") or [], bs):
            o_, q = (d.get("details") or {}).get("origin"), (q or {}).get("boundingBox3D") or q or {}
            if o_ and "xMin" in q and near([q[k] for k in ("xMin", "xMax", "yMin", "yMax")]):
                M["column_feet"].append([round(float(o_["x"]), 3), round(float(o_["y"]), 3), q["zMin"], q["zMax"]])
    M["stairs"] = [b for b in boxes("Stair") if near(b)]
    body = M["walls"] + M["columns"] + [b for b in boxes("Roof") + boxes("Slab") if near(b) and fits(b)]
    w = M["walls"] or [zb + (0.0, 0.0)]
    M["box"] = [min(b[0] for b in w), max(b[1] for b in w), min(b[2] for b in w), max(b[3] for b in w),
                min(b[4] for b in body or w), max(b[5] for b in body or w)]
    log("building (walls): x %.2f..%.2f  y %.2f..%.2f, everything z %.2f..%.2f; %d zones, %d walls, %d columns, %d stairs" % (
        tuple(M["box"]) + (len(zs), len(M["walls"]), len(M["columns"]), len(M["stairs"]))))
    log("storeys: " + ", ".join("%s %+.2f" % (s["name"], s["level"]) for s in M["stories"]))
    return M


def cut_at(M, along):
    """best position of a cut running along x or y: through a stair and the longest run of rooms, never along a wall,
    seldom through a column, near the middle"""
    x0, x1, y0, y1 = M["box"][:4]
    lo, hi = (y0, y1) if along == "x" else (x0, x1)
    i, j = (2, 3) if along == "x" else (0, 1)            # box index across the cut
    k, m = (0, 1) if along == "x" else (2, 3)            # box index along the cut
    mid, best = (lo + hi) / 2, None
    n = int((hi - lo) * 0.7 / 0.25)
    for q in range(n + 1):
        c = lo + (hi - lo) * 0.15 + q * 0.25
        rooms = 0.0
        for z in M["zones"]:
            p = [(a, b) if along == "x" else (b, a) for a, b in z["poly"]]
            hit = sorted(p[r][0] + (c - p[r][1]) * (p[r - 1][0] - p[r][0]) / (p[r - 1][1] - p[r][1])
                         for r in range(len(p)) if (p[r][1] > c) != (p[r - 1][1] > c))
            rooms += sum(b - a for a, b in zip(hit[::2], hit[1::2]))
        stair = any(b[i] + 0.2 < c < b[j] - 0.2 for b in M["stairs"])
        wall = any(b[i] - 0.05 <= c <= b[j] + 0.05 and b[j] - b[i] < 0.7 and b[m] - b[k] > 1.5 for b in M["walls"])
        cols = sum(1 for b in M["columns"] if b[i] - 0.02 <= c <= b[j] + 0.02)
        s = rooms + (20 if stair else 0) - (200 if wall else 0) - 2 * cols - 0.3 * abs(c - mid)
        if best is None or s > best[0]:
            best = (s, c, stair, wall)
    if best[3]:
        log("FLAG cut along %s: every position runs along a wall, the best of them is used" % along)
    log("cut along %s at %.2f (middle %.2f)%s" % (along, best[1], mid, ", through a stair" if best[2] else ""))
    return round(best[1], 2)


def compass(nx, ny):
    """name of the direction the facade looks to; plan directions when the rotation is not given"""
    if ROT is None:
        return {(0, -1): "South", (0, 1): "North", (1, 0): "East", (-1, 0): "West"}[(nx, ny)] + " (plan direction)"
    brg = (90.0 - (math.degrees(math.atan2(ny, nx)) + ROT)) % 360
    return ["North", "North-east", "East", "South-east", "South", "South-west", "West", "North-west"][int((brg + 22.5) // 45) % 8]


def drawings_plan(M):
    x0, x1, y0, y1, z0, z1 = M["box"]
    D = []
    for s in M["stories"]:
        if any(z["story"] == s["index"] for z in M["zones"]):
            D.append({"key": "plan_%d" % len(D), "kind": "plan", "story": s["index"], "title": s["name"] or "Plan", "level": s["level"]})
    long_x = (x1 - x0) >= (y1 - y0)
    at = {"A": arg("--cut-a"), "B": arg("--cut-b")}
    for ch, al in (("A", "x" if long_x else "y"), ("B", "y" if long_x else "x")):
        c = float(at[ch]) if at[ch] else cut_at(M, al)
        if al == "x":
            a, b, dep = (x0 - CTX_CUT, c), (x1 + CTX_CUT, c), y1 - c + CTX_CUT
        else:
            a, b, dep = (c, y0 - CTX_CUT), (c, y1 + CTX_CUT), c - x0 + CTX_CUT
        D.append({"key": "section_" + ch, "kind": "section", "letter": ch, "along": al, "at": c, "a": a, "b": b, "depth": dep,
                  "title": "Section %s-%s" % (ch, ch)})
    o, far = CTX_CUT + 1.0, float(arg("--reach", 0))
    for nx, ny, a, b, dep in ((0, -1, (x0 - o - far, y0 - o), (x1 + o, y0 - o), y1 - y0 + 2 * o), (0, 1, (x1 + o, y1 + o), (x0 - o - far, y1 + o), y1 - y0 + 2 * o),
                              (1, 0, (x1 + o, y0 - o), (x1 + o, y1 + o), x1 - x0 + 2 * o + far), (-1, 0, (x0 - o - far, y1 + o), (x0 - o - far, y0 - o), x1 - x0 + 2 * o + far)):
        nm = compass(nx, ny)
        D.append({"key": "elevation_" + nm.split(" (")[0].lower().replace("-", ""), "kind": "elevation", "a": a, "b": b, "depth": dep,
                  "title": nm + " elevation"})
    for d in D:
        if d["kind"] == "plan":
            d["body"] = [x0, y0, x1, y1]
            d["zoom"] = [x0 - CTX_PLAN - far, y0 - CTX_PLAN, x1 + CTX_PLAN, y1 + CTX_PLAN]
        else:                                            # section window: horizontal = along the line, vertical = height
            L = math.hypot(d["b"][0] - d["a"][0], d["b"][1] - d["a"][1])
            u = ((d["b"][0] - d["a"][0]) / L, (d["b"][1] - d["a"][1]) / L)
            h = sorted([x * u[0] + y * u[1] for x in (x0, x1) for y in (y0, y1)])
            d["body"] = [h[0], z0, h[-1], z1]
            more = far if d["kind"] == "elevation" else 0.0
            d["zoom"] = [h[0] - CTX_CUT - (more if u[0] > 0.5 else 0), z0 - 1.5, h[-1] + CTX_CUT + (more if u[0] < -0.5 else 0), z1 + 2.0]
    return D


def find_db(o):
    if isinstance(o, dict):
        if o.get("databaseId"):
            return o["databaseId"]
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            f = find_db(x)
            if f:
                return f
    return None


def layout_db(nm, page):
    ld = {"layoutName": nm, "paperWidth": page[0], "paperHeight": page[1], "position": "last",
          "layoutParameters": {"leftMargin": 0, "rightMargin": 0, "topMargin": 0, "bottomMargin": 0, "doNotIncludeInNumbering": True}}
    ms = [ni.get("name") for p, ni in tree("LayoutBook") if ni.get("type") == "MasterLayoutItem"]
    ms.sort(key=lambda m: ("a3" not in m.lower(), "land" not in m.lower() and "yatay" not in m.lower(), "a4" not in m.lower()))
    for m in ms + [None]:
        try:
            r = t("CreateLayout", {"layoutsData": [dict(ld, masterLayoutName=m) if m else ld]})
            if find_db(r):
                return find_db(r)
        except Exception as ex:
            log("layout with master %s: %s" % (m, str(ex)[:140]))
    raise SystemExit("STOP: CreateLayout refused with every master layout")


def stage_archicad():
    t0 = time.time()
    nm = connect()
    tf("SetDialogAutoClose", {"enabled": True}, "dialogs")
    M = measure()
    D = drawings_plan(M)
    only = arg("--only")
    if only:
        D = [d for d in D if d["key"] in only.split(",")]
    pens = data("inputs", "pen_master", "pen_master_v7.json")
    P = [{"index": int(i), "width": float(p["w"]), "color": dict((c, int(p["hex"][k:k + 2], 16) / 255.0) for c, k in (("red", 0), ("green", 2), ("blue", 4)))}
         for i, p in sorted(pens.items(), key=lambda q: int(q[0]))]
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [{"name": PEN_SET, "pens": P}]})
    pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
    log("pen set %s: %d pens" % (PEN_SET, len(P)))
    vs = {"penSetName": PEN_SET, "drawingScale": SCALE, "graphicOverrideCombination": arg("--overrides", "No Overrides"),
          "modelViewOptions": arg("--mvo", "03 Building Plans"), "layerCombination": arg("--layers", "02 Drafting")}
    rid = time.strftime("%H%M%S")
    det = {"linePenIndex": 25, "textPenIndex": 25, "storyHandleAppearance": "None", "useElementPens": True,
           "effectVectorShadow": False, "transparent": False, "horizontalRange": "Limited"}
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    for kind, cmd, key in (("section", "CreateSections", "sectionsData"), ("elevation", "CreateElevations", "elevationsData")):
        sd = []
        for d in [q for q in D if q["kind"] == kind]:
            d["nav"] = u"FR %s %s" % (rid, d["key"])
            sd.append({"startCoordinate": {"x": d["a"][0], "y": d["a"][1]}, "endCoordinate": {"x": d["b"][0], "y": d["b"][1]},
                       "depth": d["depth"], "name": d["nav"], "id": d.get("letter") or "E", "floorIndex": 0,
                       "details": dict(det, markedDistantArea=False) if kind == "elevation" else det})   # far wings of an elevation keep their colours
        if sd:
            r = t(cmd, {key: sd})
            bad = [e for e in r.get("elements") or [] if isinstance(e, dict) and e.get("error")]
            log("%s: %d made%s" % (cmd, len(sd) - len(bad), ("  not made: " + json.dumps(bad)[:300]) if bad else ""))
            new = lambda: (dict((q["databaseId"]["guid"], q["databaseId"]) for q in t("GetDatabases", {"types": [kind.capitalize()]}).get("databases") or []),
                           dict((json.dumps(q["navigatorItemId"]), q) for p, q in tree("ProjectMap") if q.get("type") == kind.capitalize() + "Item"))
            for d, one, e in zip([q for q in D if q["kind"] == kind], sd, r.get("elements") or []):
                if not (isinstance(e, dict) and e.get("error")):
                    continue                             # some files refuse a name: made without one, found again as the new item
                was = new()
                t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
                r1 = t(cmd, {key: [dict((k, v) for k, v in one.items() if k not in ("name", "id"))]})
                now = new()
                dn, nn = [now[0][k] for k in now[0] if k not in was[0]], [now[1][k] for k in now[1] if k not in was[1]]
                if len(dn) == 1 and len(nn) == 1:
                    d["db"], d["item"] = dn[0], nn[0]
                    log("%s: made without a name of its own" % d["key"])
                else:
                    log("FLAG %s: not made without a name either: %s" % (d["key"], json.dumps(r1)[:200]))
    pm = tree("ProjectMap")
    root = next(ni for p, ni in tree("ViewMap") if ni.get("type") == "FolderItem" and len(p) == 2)
    dbs = dict((d.get("name"), d["databaseId"]) for ty in ("Section", "Elevation")
               for d in t("GetDatabases", {"types": [ty]}).get("databases") or [] if d.get("name"))
    sidx = dict((s["index"], s["name"]) for s in M["stories"])
    need = max(max(d["zoom"][2] - d["zoom"][0], 0) for d in D) * 1000.0 / SCALE + 60
    high = max(d["zoom"][3] - d["zoom"][1] for d in D) * 1000.0 / SCALE + POS[1] + 30
    page = (max(1000.0, round(need)), max(1000.0, round(high)))
    placed = []

    def view_and_drawing(d, ni, tag, fit=False):
        """zoom the window, clone the view, place it once: element id, content box, box on paper"""
        if d["kind"] == "plan":
            t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": d["story"]})
        else:
            db_ = d.get("db") or next((v for k, v in dbs.items() if d["nav"] in k), None)
            t("ChangeWindow", {"databaseId": db_} if db_ else {"navigatorItemId": ni["navigatorItemId"]})
        z = d["zoom"]
        if fit:
            tf("FitInWindow", {}, "fit " + d["key"])
        else:
            tf("SetZoom", {"zoomBox": {"xMin": z[0], "yMin": z[1], "xMax": z[2], "yMax": z[3]}}, "zoom " + d["key"])
        q = {"projectMapNavigatorItemId": ni["navigatorItemId"], "parentNavigatorItemId": root["navigatorItemId"]}
        try:
            r = t("CloneProjectMapItemToViewMap", q)
        except Exception:
            r = api("API.CloneProjectMapItemToViewMap", q)
        v = r.get("createdNavigatorItemId") or r.get("navigatorItemId") or r
        vs_ = dict(vs, layerCombination=arg("--layers-cut", vs["layerCombination"])) if d["kind"] != "plan" else vs
        for k in list(vs_):                              # one setting at a time: a missing name is told, not fatal
            try:
                r = t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [{"navigatorItemId": v, "viewSettings": {k: vs_[k]}}]})
                bad = [e for e in r.get("executionResults") or [] if isinstance(e, dict) and e.get("success") is False]
                if bad:
                    raise RuntimeError(json.dumps(bad)[:160])
            except Exception as ex:
                log("FLAG view setting %s = %s not taken by %s: %s" % (k, vs_[k], d["key"], str(ex)[:160]))
        lay = u"ZZ FR%s %s" % (rid, tag)
        db = layout_db(lay, page)
        t("ChangeWindow", {"databaseId": db})
        r = t("CreateDrawings", {"drawingsData": [{"navigatorItemId": v, "layoutDatabaseId": db, "name": tag, "scale": 1.0, "angle": 0.0,
                                                   "position": {"x": POS[0] / 1000.0, "y": POS[1] / 1000.0}}]})
        ids = [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        if not ids:
            log("FLAG drawing %s refused: %s" % (tag, json.dumps(r)[:200]))
            return None
        tf("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": ids[0], "details": {"typeSpecificDetails": {
            "penTableUsageMode": "OwnPenTable", "penTableIndex": pti, "titleLibraryPartIndex": 0}}}]}, "drawing pens")
        tf("UpdateDrawings", {"elements": [{"elementId": ids[0]}]}, "update " + tag)
        cb = _box(tf("GetDrawingContentBoxes", {"elements": [{"elementId": ids[0]}]}, "content box"))
        bb = _box(tf("Get2DBoundingBoxes", {"elements": [{"elementId": ids[0]}]}, "paper box"))
        tf("CreateTexts", {"textsData": [{"coordinate": {"x": 0.005, "y": 0.005, "z": 0}, "text": tag, "height": 3.0, "pen": 1,
                                          "style": {"anchor": "LeftBottom"}}], "databaseId": db}, "page tag")
        return {"id": ids[0], "cb": cb, "bb": bb, "layout": lay, "tag": tag}

    def covers(d, r):
        b, c = d["body"], r and r["cb"]
        tol = 0.6 if d["kind"] == "plan" else 1.0
        return bool(c) and c[0] <= b[0] + tol and c[2] >= b[2] - tol and c[3] >= b[3] - tol

    for n, d in enumerate(D):
        ni = d.pop("item", None) or next((q for p, q in pm if (q.get("type") == "StoryItem" and d["kind"] == "plan" and (q.get("name") == sidx[d["story"]] or (not sidx[d["story"]] and q.get("prefix") == "%d." % d["story"]))) or
                   (d["kind"] != "plan" and d["nav"] in (q.get("name") or ""))), None)
        if not ni:
            log("FLAG %s: not in the Project Map, left out" % d["key"])
            continue
        r = view_and_drawing(d, ni, "ZZFR%02d" % n)
        if not covers(d, r) and d["kind"] != "plan":
            log("%s: the zoomed view does not hold the whole building (%s, wanted %s): once more with the full window" % (d["key"], r and r["cb"], d["body"]))
            r = view_and_drawing(d, ni, "ZZFR%02dF" % n, fit=True) or r
            d["full_window"] = True
        if not covers(d, r):
            log("FLAG %s: building not fully in the view, content %s, building %s" % (d["key"], r and r["cb"], d["body"]))
        if r:
            d.update(cb=r["cb"], bb=r["bb"], layout=r["layout"], tag=r["tag"])
            placed.append(r["id"])
            log("%s: content %s" % (d["key"], ["%.1f" % v for v in r["cb"]] if r["cb"] else None))
    t1 = time.time()
    if tf("SaveProject", {}, "save the copy") is not None:
        log("copy saved before the publish")
    tf("UpdateDrawings", {"elements": [{"elementId": e} for e in placed]}, "update all")
    t2 = time.time()
    os.makedirs(OUT, exist_ok=True)
    sets = [s.get("name") for s in t("GetPublisherSets").get("publisherSets", [])]
    names = set(d.get("layout") for d in D if d.get("layout"))
    ps, sel = None, []
    for s in sorted(sets, key=lambda s: ("layout" not in (s or "").lower() and "pafta" not in (s or "").lower())):
        sel = [ni["navigatorItemId"] for p, ni in tree("PublisherSets", s) if ni.get("name") in names]
        if sel:
            ps = s
            break
    if not sel:
        raise SystemExit("STOP: the scratch layouts are in no publisher set (%s)" % sets)
    r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT, "selectedNavigatorItemIds": [{"navigatorItemId": x} for x in sel]}, timeout=3600.0)
    got = [p for p in (r or {}).get("writtenFiles", []) or [] if p.lower().endswith(".pdf")]
    if not got:
        for r_, _d, fs in os.walk(OUT):
            got += [os.path.join(r_, x) for x in fs if x.lower().endswith(".pdf") and os.path.getmtime(os.path.join(r_, x)) >= t2 - 5]
    t3 = time.time()
    log("published %d layouts through %r: %s" % (len(sel), ps, ", ".join(os.path.basename(p) for p in got) or "FLAG no PDF"))
    log("time: views %.0f s, save + update %.0f s, publish %.0f s" % (t1 - t0, t2 - t1, t3 - t2))
    J = {"version": VERSION, "project": nm, "scale": SCALE, "rot": ROT, "raw": [os.path.basename(p) for p in got],
         "raw_dirs": [os.path.relpath(os.path.dirname(p), OUT) for p in got], "model": M, "drawings": D}
    json.dump(J, open(os.path.join(OUT, NAME + "_drawings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


# ---------------- on the published PDF ----------------
def inside(p, poly):
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
            c = not c
    return c


def spot(z, w, h):
    """centre of a w x h m label that lies fully in the room, nearest to the middle of the room; None if it does not fit"""
    P = z["poly"]
    x0, x1 = min(p[0] for p in P), max(p[0] for p in P)
    y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
    if w > x1 - x0 or h > y1 - y0:
        return None
    edge = []
    for ring in [P] + z["holes"]:
        for i in range(len(ring)):
            a, b = ring[i - 1], ring[i]
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.25))
            edge += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    gx, gy = (x0 + x1) / 2, (y0 + y1) / 2
    best = None
    st = max(0.2, min(x1 - x0, y1 - y0) / 24)
    for i in range(int((x1 - x0 - w) / st) + 1):
        for j in range(int((y1 - y0 - h) / st) + 1):
            cx, cy = x0 + w / 2 + i * st, y0 + h / 2 + j * st
            q = (cx - gx) ** 2 + (cy - gy) ** 2
            if best and q >= best[0]:
                continue
            if not inside((cx, cy), P) or any(inside((cx, cy), h_) for h_ in z["holes"]):
                continue
            if any(abs(e[0] - cx) < w / 2 and abs(e[1] - cy) < h / 2 for e in edge):
                continue
            best = (q, cx, cy)
    return best and best[1:]


def grid_lines(vals, lo, hi, least):
    """column axes: middles closer than 0.3 m are one axis; an axis closer than `least` to the last one is left out"""
    vals = sorted(vals)
    cl = []
    for v in vals:
        if cl and v - cl[-1][-1] < 0.3:
            cl[-1].append(v)
        else:
            cl.append([v])
    top = lambda c: max(sorted(set(round(v, 2) for v in c)), key=[round(v, 2) for v in c].count)      # the most common value, no average
    ax = [top(c) for c in cl if len(c) >= 2 and lo - 0.5 <= top(c) <= hi + 0.5]
    out, left = [], 0
    for v in ax:
        if out and v - out[-1] < least:
            left += 1
        else:
            out.append(v)
    return out, left


def stage_post():
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    J = json.load(open(os.path.join(OUT, NAME + "_drawings.json"), encoding="utf-8"))
    global ROT
    ROT = J.get("rot") if ROT is None else ROT
    M = J["model"]
    T = dict((s["key"], s["min_mm"]) for s in data("Data", "text_sizes_v1.json")["sizes"])
    E = dict((e["key"], e) for e in data("Data", "element_pens_v7.json")["elements"])
    rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    INK, DIM = rgb(E["sign"]["line"]), rgb(E["dim"]["line"])
    wd = lambda k: E[k]["mm"]["1:200"] * MM
    ff = next((p for p in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf") if os.path.exists(p)), None)
    if not ff:
        raise SystemExit("STOP: arial.ttf not found")
    AC, strange = data("Data", "archicad_colours_v1.json"), {}
    AC["fills"].update(AC.get("by_building", {}).get(NAME, {}))
    LOW = data("Data", "low_roofs_v1.json").get(NAME, [])
    try:
        from shapely.geometry import Polygon, box
        from shapely.ops import unary_union
    except ImportError:
        LOW = []
        log("FLAG shapely is not installed here: low roofs keep the hatch, finish this drawing in the cloud")

    def recolour(doc, key, rooms):
        """the file's fill colours -> the board's pens, in the drawing's own code; rooms = (name, width, height on paper in mm, pen) of rooms with a pen of their own"""
        face = AC.get("by_building", {}).get(NAME + "_elevation", {}) if key.startswith("elevation") else {}
        def new(m):
            c = [float(v) for v in m.group(1).split()]
            h = "%02X%02X%02X" % tuple(int(round(v * 255)) for v in c)
            pen, k = face.get(h) or AC["fills"].get(h), 1.0
            if rooms and (pen or "").startswith("room_"):
                q = [tuple(map(float, v)) for v in re.findall(rb"([\d.-]+) ([\d.-]+) [ml]\b", m.string[m.end():m.end() + 4000].split(b"f")[0])]
                for r in list(rooms):
                    if q and max(abs(max(v[i] for v in q) - min(v[i] for v in q) - r[1 + i]) for i in (0, 1)) < 0.5:
                        pen = r[3]
                        rooms.remove(r)
            if not pen and h not in AC["leave"] and max(c) > 0 and (max(c) - min(c)) / max(c) > 0.1:
                hue = colorsys.rgb_to_hsv(*c)[0] * 360
                pen = next((q for a, b, q in AC["families"] if a <= hue < b), None)
                k = min(1.0, max(0.72, max(c) * 255 / 218)) if pen != "people" else 1.0
                if not pen:
                    strange.setdefault(h, set()).add(key)
            elif not pen and h not in AC["leave"] and max(c) > 0.45 and (max(c) - min(c)) / max(c) > 0.025:      # nearly grey parts of furniture and fittings
                pen = "furniture"
            return ("%.4f %.4f %.4f rg" % tuple(min(1.0, v * k) for v in rgb(E[pen]["fill"][0]))).encode() if pen else m.group(0)
        for x in doc[0].get_contents():
            doc.update_stream(x, re.sub(rb"(?<![\d.])([\d.]+ [\d.]+ [\d.]+) rg\b", new, doc.xref_stream(x)))

    F = fitz.Font(fontfile=ff)
    CAP = 0.716
    pt = lambda key: T[key] / CAP * MM                    # font size whose capitals are the table's height

    def text(pg, x, y, s, size, col=INK, al="c", halo=True, rot=0):
        """x, y in page pt; y = middle of the capitals"""
        w = F.text_length(s, size)
        dx = {"l": 0.0, "c": -w / 2, "r": -w}[al]
        c = CAP * size / 2
        p = fitz.Point(x + dx, y + c) if not rot else fitz.Point(x + c, y - dx)
        if halo:
            pg.insert_text(p, s, fontsize=size, fontname="ar", fontfile=ff, color=(1, 1, 1), fill=(1, 1, 1), render_mode=2, border_width=0.14, rotate=rot)
        pg.insert_text(p, s, fontsize=size, fontname="ar", fontfile=ff, color=col, rotate=rot)
        return w

    raw = []
    for f, d_ in zip(J["raw"], J.get("raw_dirs") or ["."] * len(J["raw"])):
        raw.append(fitz.open(os.path.join(OUT, d_, f)))
    pages = {}
    for d in raw:
        for i, pg in enumerate(d):
            for w in pg.get_text("words"):
                if w[4].startswith("ZZFR"):
                    pages[w[4]] = (d, i)
    numbers, removed, sizes = {}, set(), {}
    mpm = 1000.0 / J["scale"]                             # paper mm per model m
    for d in J["drawings"]:
        if d.get("elsewhere"):
            continue
        if d.get("tag") not in pages or not d.get("cb") or not d.get("bb"):
            log("FLAG %s: no page in the published PDF" % d["key"])
            continue
        src, i = pages[d["tag"]]
        H = src[i].rect.height
        cb, bb = d["cb"], d["bb"]
        if not d.get("full_window"):                     # the frame on paper is the zoom window widened to the screen's shape, same middle
            q, fw, fh = d["zoom"], (bb[2] - bb[0]) * 1000.0 / mpm, (bb[3] - bb[1]) * 1000.0 / mpm
            cb = [(q[0] + q[2] - fw) / 2, (q[1] + q[3] - fh) / 2, (q[0] + q[2] + fw) / 2, (q[1] + q[3] + fh) / 2]
        for a, b in ((0, 2), (1, 3)):
            if abs((cb[b] - cb[a]) * mpm - (bb[b] - bb[a]) * 1000.0) > 1.0:
                log("FLAG %s: paper size %.1f mm is not the content at 1:%d (%.1f mm)" % (d["key"], (bb[b] - bb[a]) * 1000, J["scale"], (cb[b] - cb[a]) * mpm))
        z = cb if d.get("full_window") else [max(d["zoom"][0], cb[0]), max(d["zoom"][1], cb[1]), min(d["zoom"][2], cb[2]), min(d["zoom"][3], cb[3])]
        if d["kind"] == "plan":
            z = d["zoom"]
        low = d["body"][1]                                # the dimensions stand clear of columns in front of the walls
        if d["kind"] == "plan":
            low = min([low] + [c[1] - 0.4 for c in M["column_feet"] if d["body"][0] < c[0] < d["body"][2] and d["body"][1] - 4 < c[1]])
            low = float(arg("--low", low))
        if TIGHT:                                         # m left, below, right, above the building
            q = [d["body"][0], low] + d["body"][2:] if d["kind"] == "plan" else [d["cb"][0], min(0.0, d["cb"][1]), d["cb"][2], d["cb"][3]]
            m = (5.0, 1.2 if arg("--low") else 3.1, 4.0, 4.0) if d["kind"] == "plan" else (0.2, 0.4, 0.2, 1.0)
            z = [q[0] - m[0], q[1] - m[1], q[2] + m[2], q[3] + m[3]]
            if d["kind"] == "plan" and arg("--left"):
                z[0] = float(arg("--left"))
            if d["kind"] == "plan" and arg("--right"):       # m right of the building, when trees stand there
                z[2] = q[2] + float(arg("--right"))
        sx = lambda x: (bb[0] * 1000 + (x - cb[0]) * mpm) * MM
        sy = lambda y: H - (bb[1] * 1000 + (y - cb[1]) * mpm) * MM
        clip = fitz.Rect(sx(z[0]), sy(z[3]), sx(z[2]), sy(z[1]))
        on = fitz.Rect(max(clip.x0, sx(cb[0])), max(clip.y0, sy(cb[3])), min(clip.x1, sx(cb[2])), min(clip.y1, sy(cb[1])))
        if on.x0 < -1 or on.y0 < -1 or on.x1 > src[i].rect.width + 1 or on.y1 > H + 1:
            log("FLAG %s: larger than its published page (%.0f x %.0f mm)" % (d["key"], src[i].rect.width / MM, H / MM))
        # the file's own texts go (zone stamps, step numbers, door marks): they are written again in the table's sizes
        one = fitz.open()
        one.insert_pdf(src, from_page=i, to_page=i)
        for w in one[0].get_text("words"):
            if fitz.Rect(w[:4]).intersects(clip):
                removed.add(w[4])
                one[0].add_redact_annot(fitz.Rect(w[:4]), fill=False, cross_out=False)
        one[0].apply_redactions(images=0, graphics=0, text=0)
        own = [(q["name"], (max(p[0] for p in q["poly"]) - min(p[0] for p in q["poly"])) * mpm, (max(p[1] for p in q["poly"]) - min(p[1] for p in q["poly"])) * mpm, by[q["name"]])
               for by in [AC.get("by_room", {}).get(NAME, {})] if d["kind"] == "plan" for q in M["zones"] if q["story"] == d["story"] and q["name"] in by]
        recolour(one, d["key"], own)
        for q in own:
            log("FLAG %s: room %s keeps the file's colour, its fill was not found" % (d["key"], q[0]))
        lm = 30 * MM if d["kind"] != "plan" else 0.0      # room for the levels
        strip = (12 if d["kind"] == "plan" else 10) * MM if TIGHT else 24 * MM
        # rooms that take a number instead of a name
        labels, legend = [], []
        if d["kind"] == "plan":
            lh = 1.75
            for q in [q for q in M["zones"] if q["story"] == d["story"] and q["name"]]:
                done = None
                nm, ar = q["name"], u"%.1f m²" % q["area"]
                wds = nm.split()
                two = min(([" ".join(wds[:k]), " ".join(wds[k:])] for k in range(1, len(wds))),
                          key=lambda s: max(F.text_length(v, 10) for v in s)) if len(wds) > 1 else [nm]
                for sk in ("drawing_label", "small_room"):
                    fs = pt(sk)
                    for ln in ([nm, ar], two + [ar], [nm], two):
                        w = max(F.text_length(s, fs) for s in ln) / MM / mpm + 0.3
                        h = (len(ln) - 1) * T[sk] * lh / mpm + T[sk] / mpm + 0.4
                        c = q.get("label") or spot(q, w, h)      # "label" = middle of the name, set by hand in the json
                        if c:
                            done = (c, ln, fs, T[sk] * lh)
                            break
                    if done:
                        break
                if not done:
                    n = numbers.setdefault(nm, len(numbers) + 1)
                    c = spot(q, 0.6, 0.6) or (sum(p[0] for p in q["poly"]) / len(q["poly"]), sum(p[1] for p in q["poly"]) / len(q["poly"]))
                    done = (c, [str(n)], pt("small_room"), 0.0)
                    if (n, nm) not in legend:
                        legend.append((n, nm))
                labels.append(done)
        legend.sort()
        rows, x_ = [[]], 0.0
        for n, nm in legend:
            w = F.text_length("%d  %s" % (n, nm), pt("caption")) + 8 * MM
            if x_ + w > clip.width and rows[-1]:
                rows.append([])
                x_ = 0.0
            rows[-1].append((x_, "%d  %s" % (n, nm)))
            x_ += w
        extra = 0 if TIGHT else len([r for r in rows if r]) * T["caption"] * 1.8 * MM
        o = fitz.open()
        pg = o.new_page(width=clip.width + lm, height=clip.height + strip + extra)
        got = clip & one[0].rect                          # only what lies on the page, put at its own place: the scale stays true
        pg.show_pdf_page(fitz.Rect(got.x0 - clip.x0 + lm, got.y0 - clip.y0, got.x1 - clip.x0 + lm, got.y1 - clip.y0), one, 0, clip=got)
        X = lambda x: lm + sx(x) - clip.x0
        Y = lambda y: sy(y) - clip.y0
        line = lambda a, b, col=DIM, w=None: pg.draw_line(a, b, color=col, width=w or wd("dim"))
        if d["kind"] == "plan" and d["story"] == 1:       # one-storey parts: their roof from above instead of the hatched roof cut
            tall = unary_union([box(w[0], w[2], w[1], w[3]) for w in M["walls"] if w[5] > d["level"] + 1.5 and w[4] > d["level"] - 0.5]
                               + [Polygon(q["poly"]) for q in M["zones"] if q["story"] == 1 and len(q["poly"]) > 2])
            big = lambda g: max(getattr(g, "geoms", [g]), key=lambda q: q.area).exterior.coords
            for col, fil, out in ((None, (1, 1, 1), 0.08), (rgb(E["edge"]["line"]), None, 0.0)):       # white grounds first, then the outlines
                for r in LOW:
                    g = big(Polygon(r["outline"]).buffer(out, join_style=2).difference(tall.buffer(0.02 - 1.2 * out)))
                    pg.draw_polyline([fitz.Point(X(x), Y(y)) for x, y in g], color=col, fill=fil, width=wd("edge") if col else 0, closePath=True)
        fl, fd = pt("drawing_label"), pt("drawing_title")
        b = d["body"]
        if d["kind"] == "plan":
            for (cx, cy), ln, fs, step in labels:
                for k, s in enumerate(ln):
                    text(pg, X(cx), Y(cy) + (k - (len(ln) - 1) / 2.0) * step * MM, s, fs)
            zp = [p for q in M["zones"] if q["story"] == d["story"] for p in q["poly"]]
            lv = d["level"]
            ws = [w for w in M["walls"] if w[4] - 0.3 <= lv + 1.0 <= w[5]] or M["walls"]
            fx0, fx1 = min(w[0] for w in ws), max(w[1] for w in ws)
            fy0, fy1 = min(w[2] for w in ws), max(w[3] for w in ws)
            if min(p[0] for p in zp) < fx0 - 1 or max(p[0] for p in zp) > fx1 + 1:
                log("note %s: rooms reach past the walls (open areas); the overall dimension is over the walls" % d["key"])
            cs = [c for c in M["column_feet"] if c[2] - 0.3 <= lv + 1.0 <= c[3]]
            tick = 1.2 * MM
            for ax, lo, hi, vals in (("x", fx0, fx1, [c[0] for c in cs]), ("y", fy0, fy1, [c[1] for c in cs])):
                if ax == "x" and arg("--low"):
                    continue
                ax_, left = grid_lines(vals, lo, hi, 2.6)
                if left:
                    log("note %s: %d column axes closer than 2.6 m left out of the %s dimensions" % (d["key"], left, ax))
                for off, pos in ((1.0 if TIGHT and ax == "x" else 1.7, ax_), (2.5 if TIGHT and ax == "x" else 3.3, [lo, hi])):
                    if len(pos) < ((5 if ax == "x" else 4) if TIGHT and pos is ax_ else 2):       # a few loose columns are no grid
                        continue
                    if ax == "x":
                        q = Y(low - off)
                        line((X(pos[0]), q), (X(pos[-1]), q))
                        for v in pos:
                            line((X(v), q - tick), (X(v), q + tick))
                        for u, v in zip(pos, pos[1:]):
                            text(pg, (X(u) + X(v)) / 2, q - 2.7 * MM, "%.2f" % (v - u), fl)
                    else:
                        q = X(b[0] - off)
                        line((q, Y(pos[0])), (q, Y(pos[-1])))
                        for v in pos:
                            line((q - tick, Y(v)), (q + tick, Y(v)))
                        for u, v in zip(pos, pos[1:]):
                            m = (Y(u) + Y(v)) / 2
                            m -= 14 * MM if any(s["kind"] == "section" and s["along"] == "x" and abs(Y(s["at"]) - m) < 11 * MM for s in J["drawings"]) and off > 2 else 0
                            m += (Y(u) - Y(v)) / 4 if arg("--left") and off > 2 else 0       # clear of the ramp
                            text(pg, q - 2.7 * MM, m, "%.2f" % (v - u), fl, rot=90)
            # level of the floor, bottom right of the building
            level = ("%+.2f" % lv) if abs(lv) > 0.004 else u"±0.00"
            if not TIGHT:
                text(pg, X(b[2] + 0.5), Y(low - 1.0), level, fl, al="l")
            for s in [s for s in J["drawings"] if s["kind"] == "section"]:
                for sg in (-1, 1):                        # thick line, letter and arrow at both ends of the cut
                    e0, e1 = (4.3, 5.7) if not TIGHT else (2.4, 3.3) if sg > 0 else (0.7, 1.6) if s["along"] == "y" and arg("--low") else (2.8, 3.7) if s["along"] == "y" else (3.6, 4.5)
                    if s["along"] == "x":
                        xs = [X((b[0] if sg < 0 else b[2]) + sg * e) for e in (e0, e1)]
                        p0, p1, tipd = (xs[0], Y(s["at"])), (xs[1], Y(s["at"])), (0, -1)
                    else:
                        ys = [Y((low if sg < 0 else b[3]) + sg * e) for e in (e0, e1)]
                        p0, p1, tipd = (X(s["at"]), ys[0]), (X(s["at"]), ys[1]), (1 if s.get("looks") == "right" else -1, 0)
                    line(p0, p1, INK, wd("cut"))
                    k = 2.2 * MM
                    if tipd[1]:
                        tri = [(p1[0] - k, p1[1]), (p1[0] + k, p1[1]), (p1[0], p1[1] - 1.6 * k)]
                        tx = (p1[0], p1[1] + 4.6 * MM)
                    else:
                        tri = [(p1[0], p1[1] - k), (p1[0], p1[1] + k), (p1[0] + tipd[0] * 1.6 * k, p1[1])]
                        tx = (p1[0] - tipd[0] * 4.6 * MM, p1[1])
                    pg.draw_polyline([fitz.Point(*q) for q in tri + tri[:1]], color=INK, fill=INK, width=0.1)
                    text(pg, tx[0], tx[1], s["letter"], fd)
        else:
            if not (cb[1] - 0.5 <= 0 <= cb[3] + 0.5):
                log("FLAG %s: heights of the window (%.1f..%.1f) do not hold level 0: check the levels" % (d["key"], cb[1], cb[3]))
            lv, last = [(s["level"], "") for s in M["stories"] if b[1] - 0.05 <= s["level"] <= b[3] - 0.5] + [(min(b[3], d["cb"][3]) if d["kind"] == "section" else b[3], " top")], None
            for v, nt in lv:
                y = Y(v)
                if last is not None and last - y < (T["drawing_label"] + 1.5) * MM:
                    log("note %s: level %+.2f left out, too close to the one below" % (d["key"], v))
                    continue
                last = y
                line((lm - 12 * MM, y), (X(b[0]) - 1 * MM, y), INK, wd("dim"))
                k = 1.5 * MM
                pg.draw_polyline([fitz.Point(lm - 10 * MM - k, y - 1.4 * k), fitz.Point(lm - 10 * MM + k, y - 1.4 * k), fitz.Point(lm - 10 * MM, y),
                                  fitz.Point(lm - 10 * MM - k, y - 1.4 * k)], color=INK, width=wd("dim"))
                text(pg, lm - 13 * MM, y - 2.2 * MM, ("%+.2f" % v) if abs(v) > 0.004 else u"±0.00", fl, al="r", halo=False)
        # strip: title, scale bar 0-5-10-20 m, north
        ty = clip.height + (5 if TIGHT else 9) * MM
        w = text(pg, lm, ty, "%s  1:%d" % (d["title"], J["scale"]), fd, al="l", halo=False)
        if TIGHT and d["kind"] == "plan":                 # level and small rooms in the same line
            more, tx = "   ".join([level] + [v for r in rows for _x, v in r]), lm + w + 6 * MM
            for q in [q for q in J["drawings"] if q["kind"] == "section" and q["along"] == "y"]:
                if tx - 6 * MM < X(q["at"]) < tx + F.text_length(more, pt("caption")) + 8 * MM:       # behind a section mark in this line
                    tx = X(q["at"]) + 9 * MM
            text(pg, tx, ty, more, pt("caption"), al="l", halo=False)
        bx, by = pg.rect.width - (20 * mpm + 26) * MM, ty + 2 * MM
        for q in [q for q in J["drawings"] if TIGHT and d["kind"] == "plan" and q["kind"] == "section" and q["along"] == "y"]:
            if bx - 6 * MM < X(q["at"]) < bx + 20 * mpm * MM + 12 * MM:       # the lower section mark stands in the same line
                bx = X(q["at"]) - (20 * mpm + 20) * MM
        if bx > lm + F.text_length(d["title"] + "  1:200", fd) + 6 * MM:
            for k, (u, v) in enumerate(((0, 5), (5, 10), (10, 20))):
                pg.draw_rect(fitz.Rect(bx + u * mpm * MM, by - 1 * MM, bx + v * mpm * MM, by), color=INK, fill=None if k % 2 else INK, width=wd("dim"))
            for v in (0, 5, 10, 20):
                text(pg, bx + v * mpm * MM, by - 4 * MM, "%d%s" % (v, " m" if v == 20 else ""), pt("caption"), halo=False)
        else:
            log("note %s: too narrow for its own scale bar" % d["key"])
        if d["kind"] == "plan" and ROT is not None:
            a = math.radians(ROT)
            nx, ny = math.sin(a), math.cos(a)              # survey north seen in the building's own axes
            cx, cy, r = pg.rect.width - (7 if TIGHT else 12) * MM, ty, (5 if TIGHT else 6) * MM
            pg.draw_circle((cx, cy), r, color=INK, width=wd("dim"))
            pg.draw_line((cx - nx * r, cy + ny * r), (cx + nx * r, cy - ny * r), color=INK, width=wd("sign"))
            pg.draw_polyline([fitz.Point(cx + nx * r, cy - ny * r), fitz.Point(cx - ny * 1.6 * MM, cy - nx * 1.6 * MM),
                              fitz.Point(cx + ny * 1.6 * MM, cy + nx * 1.6 * MM), fitz.Point(cx + nx * r, cy - ny * r)], color=INK, fill=INK, width=0.1)
        for k, r in enumerate([r for r in rows if r and not TIGHT]):
            for x, s in r:
                text(pg, lm + x, clip.height + strip + (k + 0.5) * T["caption"] * 1.8 * MM, s, pt("caption"), al="l", halo=False)
        f = os.path.join(OUT, "%s_%s_1to%d.pdf" % (NAME, d["key"], J["scale"]))
        o.save(f, garbage=3, deflate=True)
        sizes[d["key"]] = {"file": os.path.basename(f), "title": d["title"], "mm": [round(pg.rect.width / MM, 1), round(pg.rect.height / MM, 1)],
                           "building_mm": [round(v / MM, 1) for v in (X(b[0]), Y(b[3]), X(b[2]), Y(b[1]))], "rooms_by_number": legend}
        log("%s: %.0f x %.0f mm%s" % (os.path.basename(f), pg.rect.width / MM, pg.rect.height / MM,
                                      ", %d rooms by number" % len(legend) if legend else ""))
        o.close()
        one.close()
    J["files"], J["texts_taken_out"] = sizes, sorted(removed)
    json.dump(J, open(os.path.join(OUT, NAME + "_drawings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    log("%d of %d drawings written to %s" % (len(sizes), len(J["drawings"]), OUT))
    for h, k in sorted(strange.items()):
        log("FLAG colour %s is not in archicad_colours_v1.json (%s)" % (h, ", ".join(sorted(k))))
    if ROT is None:
        log("FLAG no --rot: no north arrow, elevations named by plan direction")


if __name__ == "__main__":
    log("%s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")))
    try:
        if "--post-only" not in sys.argv:
            stage_archicad()
        stage_post()
    finally:
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "%s_drawings_log_%s.txt" % (NAME, time.strftime("%Y-%m-%d_%H%M"))), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))
