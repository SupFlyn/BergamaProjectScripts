# -*- coding: utf-8 -*-
"""Bergama site canopies: A2 landscape design board in Archicad 30 + Tapir, v2.2 (13 Dec 2026).

NEW IN v2.2 (laptop run of v2.1, 13 Dec): ZoomToElements does nothing on hotlinked elements, so all 3D pictures showed
the whole site -> each picture now sets its own perspective camera from the elements' coordinates (aerial for whole
canopies, low for tree studies); preview PNG taken from the layout window (by navigator item); PDF found on disk when
PublishPublisherSet returns no file list.

NEW IN v2.1 (laptop run of v2: "Archicad does not have ... TapirCommand.CreatePictures", Tapir 2.0.0): when CreatePictures
is missing the board goes on (texts, pdf) and each 3D box carries the name of its PNG in output\\canopy_board.


NEW IN v2 (Aras 12 Dec 23:03 UTC: layout like the Behance board, "there should be allignment and layout"; 13 Dec
01:23 UTC on wireframe v3: "2 sec 2elev is enough", no reflected ceiling plan, no key plan): layout stage only, on a
12-column grid (12 mm margins, 6 mm gutters): title + concept + studies left, hero 3D top right, ground plan of C12
1:250 turned along its long axis, sections B + C 1:250, elevations C + G 1:500, 3D of B1 / C12 / G11 at the bottom.
find / views / figures as v1.1 (the third section and elevation stay in the file, unplaced).


NEW IN v1.1 (laptop run on Bergama_AC_canopy_board.pln, 12 Dec 23:1x UTC: "no Roof / Column on a layer whose name holds
'canop'"): canopy elements are found by their hotlink: details hotlinkId (top level) = the instance elementId of the
hotlink whose file name holds "_canopies" (1,046 roofs + 322 columns there; the hub and N6 links share the layers
Shell - Roof / Structural - Bearing, so a layer filter would take them too). A file without that hotlink (the canopies
file itself) takes every Roof + Column. Run it on a COPY of the master (Bergama_AC_canopy_board.pln, Aras 23:00 UTC).

Aras 12 Dec 19:36-19:47 UTC: a design board for the site canopies like the Behance "Tree Structure" board (gallery
174076239); "A2 landscape, like the N6 and hub boards"; all canopies share one pattern, the board shows the USAGE TYPES
applied in the masterplan (bazaar, canal, social gathering near the proposal buildings) in sections, elevations and
diagrams; Archicad 3D views. His marked masterplan (B / C / G on each canopy, 19:46 UTC) is the TYPES table below.

Run on the MASTER model (Bergama_AC_v2.20*.pln, the one that hotlinks proposal + context + canopies), after the canopy
build. Same method as bergama_n6_board_v9.py: views, figures, layout, pdf.
  py -3 bergama_canopy_board_v1.py [find] [views] [figures] [layout] [pdf] [--port N]   (no stage = all)
  find    - canopy roofs + columns (layer name holds "canop"), grouped into canopies, matched to the masterplan list
  views   - pen set, per type one section through a tree (1:200) + one long elevation (1:500), plan + key plan views
  figures - 2D silhouette people in the three section windows (standing / sitting / groups per use); nothing is
            drawn on the plan or in 3D (MASTER = LINKS ONLY): the B1 / C2 / G6 ... labels go on the layout
  layout  - A2 landscape layout "CAN-01 board": system row, three type columns, key plan, titles
  pdf     - publish -> Downloads\\Bergama\\output\\canopy_board\\<project>_canopy_board_A2.pdf
Log: Downloads\\Bergama\\logs\\canopy_board_<time>.txt
"""
import glob, json, math, os, re, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT_DIR = os.path.join(ROOT, "output", "canopy_board")
LOG_DIR = os.path.join(ROOT, "logs")
TAG = "canopy_board"
PEN_SET = u"13 Bergama board canopy"
LAYOUT = u"CAN-01 board"
SHEET = (594.0, 420.0)                     # A2 landscape, mm
RED = {"red": 0.545, "green": 0.176, "blue": 0.176}    # palette 8B2D2D: the one accent (markers)

# Masterplan canopies (B19_setB_layers123-son.svg, layer kanopi: 646 triangles joined into 14 outlines, numbered west ->
# east; centres = outline centroid through the svg -> survey matrix [0.294267, -0.34952, -0.34952, -0.294267,
# 29777.8778, 32932.2147] (MasterplanBase v1.25). Type = Aras's marked masterplan, 12 Dec 19:46 UTC.
TYPES = {"B": u"BAZAAR", "C": u"CANAL", "G": u"SOCIAL GATHERING"}
USE = {"B": u"stall rows + walking lanes under the roof",
       "C": u"water edge, steps, shade beside the canal",
       "G": u"seating + meeting beside the proposal buildings"}
MP = [(1, "B", 29709.3, 32707.9), (2, "C", 29672.0, 32612.5), (3, "C", 29717.9, 32539.5), (4, "C", 29779.7, 32382.4),
      (5, "C", 29800.7, 32290.8), (6, "G", 29985.1, 32256.2), (7, "G", 30228.3, 31892.9), (8, "C", 30418.4, 31474.8),
      (9, "C", 30450.0, 31416.0), (10, "G", 30557.9, 31399.9), (11, "G", 31011.4, 31179.1), (12, "C", 31038.6, 30899.2),
      (13, "G", 31220.4, 30909.5), (14, "C", 31296.6, 30765.8)]
REP = {"B": 1, "C": 12, "G": 11}           # the canopy drawn for each type (largest of its type: 12; 11 = beside N6)
FIG = {"B": (2903, 2305, 2807, 2915), "C": (2204, 2903, 2206, 2405), "G": (2305, 2206, 2915, 2310)}
MATCH_M = 60.0                             # a group farther than this from every masterplan centre is not a canopy
LINK_M = 9.0                               # roofs / columns closer than this belong to one canopy (6 m modules)

# layout, mm from the sheet's bottom-left
# v2 layout (Aras 13 Dec 01:23 UTC on wireframe v3: "2 sec 2 elev is enough", no reflected ceiling plan, no key plan):
# 12-column grid, 12 mm margins, 6 mm gutters; every box on column edges, shared row lines (mm from bottom-left)
GM, GG = 12.0, 6.0
GW = (SHEET[0] - 2 * GM - 11 * GG) / 12.0


def gx(c):
    return GM + c * (GW + GG)


def gr(c):
    return gx(c) + GW


HERO = (4, 11, 300.0, 408.0)               # cols, bottom, top: 3D of the plan canopy
STUDY = [(0, 1, 214.0, 256.0), (2, 3, 214.0, 256.0), (0, 3, 140.0, 200.0)]   # tree X, edge tree, panels
PLAN = (4, 11, 140.0, 292.0, 250)          # ground plan of the plan canopy, turned along its long axis
SECS = [("B", 0, 5), ("C", 6, 11)]         # sections 1:250 (bazaar, canal)
ELES = [("C", 0, 5), ("G", 6, 11)]         # elevations 1:500 (canal, gathering): every use appears at least once
ROW_SEC = (96.0, 128.0, 250)
ROW_ELE = (62.0, 84.0, 500)
ROW_3D = (12.0, 50.0)                      # 3D of B1 | C12 | G11 in thirds
PLAN_CAN = "C"                             # the plan + hero canopy: the canal type's drawn canopy (C12, the largest)
LOG = []


def log(s):
    LOG.append(s)
    print(s)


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


def api(name, params=None):
    b = {"command": name}
    if params is not None:
        b["parameters"] = params
    r = _post(b)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    return r.get("result") or {}


URL = [None]
PROJ = ["?"]


def find_port():
    ports = [int(sys.argv[sys.argv.index("--port") + 1])] if "--port" in sys.argv else range(19723, 19744)
    for p in ports:
        try:
            URL[0] = "http://127.0.0.1:%d" % p
            if _post({"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                return p
        except Exception:
            continue
    raise RuntimeError("no Archicad on ports 19723-19743")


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


def chunks(a, n=500):
    for i in range(0, len(a), n):
        yield a[i:i + n]


# ---------------- build values, read live from the newest AcBuild script ----------------
def build_values():
    pats = [os.path.join(ROOT, "scripts", "bergama_acbuild_v*.py"), os.path.join(ROOT, "scripts", "bergama_acbuild_v*.py")]
    fs = sorted([f for p in pats for f in glob.glob(p)], key=os.path.getmtime)
    if not fs:
        log("FLAG build values: no bergama_acbuild_v*.py in Project Files\\scripts: the value box stays empty")
        return None, {}
    src = open(fs[-1], encoding="utf-8", errors="ignore").read()
    v = {}
    for k in ("CAN_SQ_M", "CAN_SQ_COL_D", "CAN_TREE_SPLIT_M", "CAN_TREE_BR_W", "CAN_TREE_SLAT_SP", "CAN_MAX_DEG", "CAN_SQ_FR_H"):
        m = re.search(r"^%s\s*=\s*([0-9.]+)" % k, src, re.M)
        if m:
            v[k] = float(m.group(1))
    m = re.search(r"^CAN_SLAT_SP,\s*CAN_SLAT_W,\s*CAN_SLAT_H\s*=\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.]+)", src, re.M)
    if m:
        v["CAN_SLAT_W"], v["CAN_SLAT_H"] = float(m.group(2)), float(m.group(3))
    log("build values from %s: %s" % (os.path.basename(fs[-1]), json.dumps(v)))
    return os.path.basename(fs[-1]), v


# ---------------- stage: find ----------------
def stage_find():
    inst = set()                          # v1.1: instances of the hotlinked canopies file
    try:
        for h in t("GetHotlinks").get("hotlinks", []) or []:
            if "_canopies" in (h.get("name") or h.get("location") or "").lower():
                inst.update((i.get("elementId") or {}).get("guid") for i in h.get("instances", []) or [])
    except Exception as ex:
        log("GetHotlinks: %s" % str(ex)[:150])
    inst.discard(None)
    own = not inst and "_canopies" in PROJ[0].lower()
    log("canopy elements by hotlink instance %s" % ", ".join(sorted(inst)) if inst else
        ("canopies file open: every Roof + Column" if own else "FLAG no _canopies hotlink"))
    els = []
    for ty in ("Roof", "Column"):
        e_ = t("GetElementsByType", {"elementType": ty}).get("elements", [])
        for part in chunks(e_):
            dd = t("GetDetailsOfElements", {"elements": part}).get("detailsOfElements") or []
            bb = t("Get3DBoundingBoxes", {"elements": part}).get("boundingBoxes3D") or []
            for e, d, b in zip(part, dd, bb):
                hl = ((d.get("hotlinkId") or {}).get("guid") if isinstance(d, dict) else None)
                q = (b or {}).get("boundingBox3D") or b or {}
                if (own or hl in inst) and "xMin" in q:
                    els.append((ty, e["elementId"], q))
    if not els:
        raise RuntimeError("STOP: no Roof / Column of the hotlinked _canopies file (open a copy of the master model)")
    log("canopy elements: %d roofs, %d columns" % (sum(1 for x in els if x[0] == "Roof"), sum(1 for x in els if x[0] == "Column")))
    # group: union-find on plan centres within LINK_M (grid buckets)
    cx = [((q["xMin"] + q["xMax"]) / 2.0, (q["yMin"] + q["yMax"]) / 2.0) for _, _, q in els]
    par = list(range(len(els)))

    def fnd(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    grid = {}
    for i, (x, y) in enumerate(cx):
        grid.setdefault((int(x // LINK_M), int(y // LINK_M)), []).append(i)
    for (gx, gy), ids in grid.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in grid.get((gx + dx, gy + dy), []):
                    for i in ids:
                        if i < j and math.hypot(cx[i][0] - cx[j][0], cx[i][1] - cx[j][1]) <= LINK_M:
                            par[fnd(i)] = fnd(j)
    groups = {}
    for i in range(len(els)):
        groups.setdefault(fnd(i), []).append(i)
    groups = [g for g in groups.values() if sum(1 for i in g if els[i][0] == "Roof") >= 2]
    gc = [(sum(cx[i][0] for i in g) / len(g), sum(cx[i][1] for i in g) / len(g)) for g in groups]
    # model origin: the shift that brings the groups onto the masterplan centres (tried from every pair)
    best = None
    for a in gc:
        for _, _, sx, sy in MP:
            ox, oy = sx - a[0], sy - a[1]
            dd_ = [min(math.hypot(c[0] + ox - m[2], c[1] + oy - m[3]) for m in MP) for c in gc]
            s = (-sum(1 for x in dd_ if x < 30.0), sum(x for x in dd_ if x < 30.0))   # most groups on a centre, then closest
            if best is None or s < best[0]:
                best = (s, ox, oy)
    _, ox, oy = best
    log("model origin = survey (%.1f, %.1f) (fitted on %d groups; AcBuild's usual 30300, 31800)" % (ox, oy, len(groups))
        + ("" if math.hypot(ox - 30300, oy - 31800) < 50 else "  FLAG far from 30300, 31800"))
    can = {}
    for g, c in zip(groups, gc):
        d, m = min((math.hypot(c[0] + ox - m[2], c[1] + oy - m[3]), m) for m in MP)
        if d > MATCH_M:
            log("group at model %.0f, %.0f (%d elements) is %.0f m from every masterplan canopy: left out" % (c[0], c[1], len(g), d))
            continue
        k = str(m[0])
        r = can.setdefault(k, {"n": m[0], "type": m[1], "mp": [m[2] - ox, m[3] - oy], "roofs": [], "cols": []})
        for i in g:
            ty, eid, q = els[i]
            (r["roofs"] if ty == "Roof" else r["cols"]).append({"id": eid, "x": cx[i][0], "y": cx[i][1],
                                                                 "z0": q["zMin"], "z1": q["zMax"]})
    for k, r in can.items():
        pts = [(e["x"], e["y"]) for e in r["roofs"] + r["cols"]]
        mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        sxx = sum((p[0] - mx) ** 2 for p in pts)
        syy = sum((p[1] - my) ** 2 for p in pts)
        sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
        a = 0.5 * math.atan2(2 * sxy, sxx - syy)          # long axis
        u = (math.cos(a), math.sin(a))
        v = (-u[1], u[0])
        al = [(p[0] - mx) * u[0] + (p[1] - my) * u[1] for p in pts]
        ac = [(p[0] - mx) * v[0] + (p[1] - my) * v[1] for p in pts]
        r.update(c=[mx, my], u=u, v=v, L=[min(al) - 3.0, max(al) + 3.0], S=[min(ac) - 3.0, max(ac) + 3.0],
                 z0=min(e["z0"] for e in r["roofs"] + r["cols"]), z1=max(e["z1"] for e in r["roofs"] + r["cols"]))
    for k in sorted(can, key=int):
        r = can[k]
        log("canopy %s%-2s %-16s roofs %4d  columns %3d  %5.1f x %4.1f m  levels %.2f..%.2f" % (
            r["type"], k, TYPES[r["type"]], len(r["roofs"]), len(r["cols"]), r["L"][1] - r["L"][0], r["S"][1] - r["S"][0], r["z0"], r["z1"]))
    for ty, n in REP.items():
        if str(n) not in can:
            raise RuntimeError("STOP: masterplan canopy %s%d (drawn for %s) not found in the model" % (ty, n, TYPES[ty]))
    miss = [m for m in MP if str(m[0]) not in can]
    if miss:
        log("FLAG masterplan canopies with no model canopy: %s" % ", ".join("%s%d" % (m[1], m[0]) for m in miss))
    json.dump({"origin": [ox, oy], "canopies": can}, open(sf("canopies"), "w"))


# ---------------- stage: views ----------------
def pen_widths():
    """as the N6 board v9: cut 0.50 / 0.25, outlines 0.13, furniture 0.10 grey, markers in the accent colour"""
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
    for i, w in ((5, 0.18), (65, 0.13), (85, 0.13), (105, 0.10)):
        P.append({"index": i, "width": w, "color": {"red": 0.35, "green": 0.35, "blue": 0.35}})
    return P


def lines_for(ty, r):
    """section: across the canopy through the column nearest its centre, looking along the long axis;
    elevation: along the long side, standing off the canopy, looking at it (Archicad looks left of start -> end)"""
    c, u, v = r["c"], r["u"], r["v"]
    col = min(r["cols"], key=lambda e: math.hypot(e["x"] - c[0], e["y"] - c[1])) if r["cols"] else {"x": c[0], "y": c[1]}
    p = (col["x"], col["y"])
    s0, s1 = r["S"][0] - 12.0, r["S"][1] + 12.0
    sec = ((p[0] + v[0] * s0, p[1] + v[1] * s0), (p[0] + v[0] * s1, p[1] + v[1] * s1), 3.0)
    off = r["S"][0] - 15.0
    l0, l1 = r["L"][0] - 8.0, r["L"][1] + 8.0
    e0 = (c[0] + u[0] * l0 + v[0] * off, c[1] + u[1] * l0 + v[1] * off)
    e1 = (c[0] + u[0] * l1 + v[0] * off, c[1] + u[1] * l1 + v[1] * off)
    ele = (e0, e1, (r["S"][1] - r["S"][0]) + 30.0)
    return {"sec": (u"Section %s-%s (%s)" % (ty, ty, TYPES[ty].lower()), ty + "1") + sec,
            "ele": (u"Elevation %s (%s)" % (ty, TYPES[ty].lower()), ty + "E") + ele, "col": p}


def stage_views():
    can = json.load(open(sf("canopies")))["canopies"]
    pts = dict((a["name"], a) for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"])
    src = pts.get(u"11 Grayscale ◩")
    pd = {"name": PEN_SET, "pens": pen_widths()}
    if src:
        pd["sourceAttributeId"] = {"attributeId": src["attributeId"]}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [pd]})
    log("pen set: %s" % PEN_SET)
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    have = [p[-1] for p, ni in tree("ProjectMap") if ni.get("type") in ("SectionItem", "ElevationItem")]
    det = {"linePenIndex": 25, "textPenIndex": 25, "storyHandleAppearance": "All", "useElementPens": True,
           "effectVectorShadow": False, "transparent": False, "horizontalRange": "Limited"}
    sd, ed, geo = [], [], {}
    for ty, n in REP.items():
        L = lines_for(ty, can[str(n)])
        nm, i_, a, b, dp = L["sec"]
        geo[nm] = {"a": a, "b": b, "type": ty, "kind": "sec"}
        if nm not in have:
            sd.append({"startCoordinate": {"x": a[0], "y": a[1]}, "endCoordinate": {"x": b[0], "y": b[1]}, "depth": dp,
                       "name": nm, "id": i_, "floorIndex": 0, "details": det})
        nm, i_, a, b, dp = L["ele"]
        geo[nm] = {"a": a, "b": b, "type": ty, "kind": "ele"}
        if nm not in have:
            ed.append({"startCoordinate": {"x": a[0], "y": a[1]}, "endCoordinate": {"x": b[0], "y": b[1]}, "depth": dp,
                       "name": nm, "id": i_, "floorIndex": 0, "details": det})
    if sd:
        t("CreateSections", {"sectionsData": sd})
    if ed:
        r_ = t("CreateElevations", {"elevationsData": ed})
        bad = [e for e in r_.get("elements", []) if isinstance(e, dict) and e.get("error")]
        if bad:
            log("FLAG elevations refused: %s" % json.dumps(bad)[:300])
    log("sections %d + elevations %d made (%d already there)" % (len(sd), len(ed), 6 - len(sd) - len(ed)))
    vm = tree("ViewMap")
    root = next(ni for p, ni in vm if ni.get("type") == "FolderItem" and len(p) == 2)
    pm = tree("ProjectMap")
    vf = sf("views")
    views = json.load(open(vf)) if os.path.exists(vf) else {}
    story0 = next(ni for p, ni in pm if ni.get("type") == "StoryItem")
    axo = next((ni for p, ni in pm if ni.get("type") == "Axonometry3DItem"), None)
    want = [(nm, ni) for p, ni in pm for nm in [ni.get("name")] if nm in geo]
    want += [(u"Board plan 1000", story0), (u"Board key 5000", story0)] + ([(u"Board 3D", axo)] if axo else [])
    for nm, ni in want:
        if nm in views:
            continue
        try:
            r = t("CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                   "parentNavigatorItemId": root["navigatorItemId"]})
        except Exception:
            r = api("API.CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                         "parentNavigatorItemId": root["navigatorItemId"]})
        views[nm] = r.get("createdNavigatorItemId") or r.get("navigatorItemId") or r
    miss = [nm for nm in geo if nm not in views]
    if miss:
        log("FLAG views not found in the Project Map: %s" % ", ".join(miss))
    scale = {u"Board plan 1000": 1000, u"Board key 5000": 5000}
    for nm, g in geo.items():
        scale[nm] = ROW_SEC[2] if g["kind"] == "sec" else ROW_ELE[2]
    items = []
    for nm, v in views.items():
        if isinstance(v, dict) and v.get("guid") and nm in scale:
            items.append({"navigatorItemId": v, "viewSettings": {"penSetName": PEN_SET, "drawingScale": scale[nm],
                                                                 "modelViewOptions": "03 Building Plans",
                                                                 "layerCombination": "02 Drafting",
                                                                 "graphicOverrideCombination": "No Overrides"}})
    try:
        t("SetViewSettings", {"navigatorItemIdsWithViewSettings": items})
        log("view settings on %d views" % len(items))
    except Exception as ex:               # a template without those combinations: pen set + scale only
        for it in items:
            it["viewSettings"] = {"penSetName": PEN_SET, "drawingScale": it["viewSettings"]["drawingScale"]}
        t("SetViewSettings", {"navigatorItemIdsWithViewSettings": items})
        log("view settings (pen set + scale only; %s) on %d views" % (str(ex)[:120], len(items)))
    json.dump(views, open(vf, "w"))
    json.dump(geo, open(sf("geo"), "w"))


# ---------------- stage: figures ----------------
SIL = {22: "Silhouette People Sitting and Reclining", 23: "Silhouette People Interacting",
       24: "Silhouette People Activities", 28: "Silhouette People Moving", 29: "Silhouette People Standing"}


def stage_figures():
    """people under each type's section canopy: beside every tree column within the section depth, on its foot level;
    drawing x = model point . (unit start -> end), as on the N6 board"""
    can = json.load(open(sf("canopies")))["canopies"]
    views, geo = json.load(open(sf("views"))), json.load(open(sf("geo")))
    fp = sf("figures")
    old = json.load(open(fp)) if os.path.exists(fp) else {}
    made = {}
    for nm, g in geo.items():
        if g["kind"] != "sec" or nm not in views:
            continue
        r = can[str(REP[g["type"]])]
        a, b = g["a"], g["b"]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        d = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
        n_ = (-d[1], d[0])
        cols = [e for e in r["cols"] if abs((e["x"] - a[0]) * n_[0] + (e["y"] - a[1]) * n_[1]) < 4.0]
        codes = FIG[g["type"]]
        figs = []
        for k, e in enumerate(sorted(cols, key=lambda e: e["x"] * d[0] + e["y"] * d[1])):
            x = e["x"] * d[0] + e["y"] * d[1]
            figs += [(x - 1.6, e["z0"], codes[k % 4]), (x + 2.4, e["z0"], codes[(k + 1) % 4])]
        t("ChangeWindow", {"navigatorItemId": views[nm]})
        if old.get(nm):
            try:
                t("DeleteElements", {"elements": [{"elementId": x} for x in old[nm]]})
            except Exception as ex:
                log("old figures in %s not deleted: %s" % (nm, ex))
        if not figs:
            log("FLAG figures: no tree column within 4 m of %s" % nm)
            continue
        objs = [{"libraryPartName": SIL[c // 100], "coordinates": {"x": round(x, 3), "y": round(z, 3), "z": 0.0},
                 "angle": 0.0, "parameters": [{"name": "iSymbolType", "value": c}]} for x, z, c in figs]
        rr = t("CreateObjects", {"objectsData": objs})
        made[nm] = [e["elementId"] for e in rr.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        log("figures: %s %d of %d" % (nm, len(made[nm]), len(objs)) + ("" if len(made[nm]) == len(objs) else "  FLAG"))
    json.dump(made, open(fp, "w"))


# ---------------- stage: layout ----------------
def _png_size(png):
    with open(png, "rb") as f:
        hd = f.read(24)
    return int.from_bytes(hd[16:20], "big"), int.from_bytes(hd[20:24], "big")


def stage_layout():
    data = json.load(open(sf("canopies")))
    can = data["canopies"]
    views, geo = json.load(open(sf("views"))), json.load(open(sf("geo")))
    fp = sf("layout")
    st = json.load(open(fp)) if os.path.exists(fp) else {}
    os.makedirs(OUT_DIR, exist_ok=True)
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [{"name": PEN_SET, "isActiveForLayout": True}]})
    found = [d for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name") == LAYOUT]
    if found and not st.get("db"):
        st = {"db": found[0]["databaseId"], "els": []}
    if not st.get("db"):
        ld = {"layoutName": LAYOUT, "paperWidth": SHEET[0], "paperHeight": SHEET[1], "position": "last",
              "layoutParameters": {"leftMargin": 10, "rightMargin": 10, "topMargin": 10, "bottomMargin": 10,
                                   "doNotIncludeInNumbering": True}}
        try:
            r = t("CreateLayout", {"layoutsData": [dict(ld, masterLayoutName=u"Bergama A0 board")]})
        except Exception:
            r = t("CreateLayout", {"layoutsData": [ld]})
        lay = (r.get("databases") or r.get("layouts") or [r])[0]
        st = {"db": lay.get("databaseId"), "nav": lay.get("navigatorItemId"), "els": []}
        if not st["db"]:
            raise RuntimeError("STOP: layout made but no databaseId returned: %s" % json.dumps(r)[:200])
        log("layout: %s A2 %dx%d" % (LAYOUT, SHEET[0], SHEET[1]))
    elif st.get("els"):
        t("ChangeWindow", {"databaseId": st["db"]})
        try:
            t("DeleteElements", {"elements": [{"elementId": g} for g in st["els"]]})
        except Exception as ex:
            log("old layout elements not deleted: %s" % ex)
        st["els"] = []
    db = st["db"]
    dd, titles = [], []

    def place(nm, scale, cx, cy, L, B, R, T, ang=0.0, title=None):
        """view nm centred on model point (cx, cy) (drawing coordinates), clipped to the box L, B, R, T (mm)"""
        k = 1.0 / scale
        L_, B_, R_, T_ = L / 1000.0, B / 1000.0, R / 1000.0, T / 1000.0
        mx, my = (L_ + R_) / 2.0, (B_ + T_) / 2.0
        ca, sa = math.cos(ang), math.sin(ang)
        px = mx - (ca * cx - sa * cy) * k
        py = my - (sa * cx + ca * cy) * k
        dd.append({"navigatorItemId": views[nm], "layoutDatabaseId": db, "name": title or nm, "scale": 1.0, "angle": ang,
                   "position": {"x": px, "y": py},
                   "clipPolygon": [{"x": L_, "y": B_}, {"x": R_, "y": B_}, {"x": R_, "y": T_}, {"x": L_, "y": T_}]})
        if title:
            titles.append((L, B - 4.2, title, 2.4, False))    # v2: captions under each drawing
        return px, py, ca, sa, k

    # ground plan of the plan canopy, turned so its long axis runs left -> right
    pc = can[str(REP[PLAN_CAN])]
    try:
        t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [{"navigatorItemId": views[u"Board plan 1000"],
                                                                    "viewSettings": {"penSetName": PEN_SET, "drawingScale": PLAN[4]}}]})
    except Exception as ex:
        log("FLAG plan view scale not set to 1:%d: %s" % (PLAN[4], str(ex)[:120]))
    place(u"Board plan 1000", PLAN[4], pc["c"][0], pc["c"][1], gx(PLAN[0]), PLAN[2], gr(PLAN[1]), PLAN[3],
          ang=-math.atan2(pc["u"][1], pc["u"][0]), title=u"GROUND PLAN  canopy %s%d  1:%d" % (PLAN_CAN, REP[PLAN_CAN], PLAN[4]))
    for nm, g in geo.items():
        if nm not in views:
            continue
        ty = g["type"]
        r = can[str(REP[ty])]
        a, b = g["a"], g["b"]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        d = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
        if g["kind"] == "sec":
            slot = [s_ for s_ in SECS if s_[0] == ty]
            if not slot:
                continue
            p = lines_for(ty, r)["col"]
            place(nm, ROW_SEC[2], p[0] * d[0] + p[1] * d[1], r["z0"] + 3.5, gx(slot[0][1]), ROW_SEC[0], gr(slot[0][2]), ROW_SEC[1],
                  title=u"SECTION %s-%s  %s %s%d, through a tree  1:%d" % (ty, ty, TYPES[ty].lower(), ty, REP[ty], ROW_SEC[2]))
        else:
            slot = [s_ for s_ in ELES if s_[0] == ty]
            if not slot:
                continue
            place(nm, ROW_ELE[2], r["c"][0] * d[0] + r["c"][1] * d[1], r["z0"] + 4.5, gx(slot[0][1]), ROW_ELE[0], gr(slot[0][2]), ROW_ELE[1],
                  title=u"ELEVATION  %s %s%d, long side  1:%d" % (TYPES[ty].lower(), ty, REP[ty], ROW_ELE[2]))
    r = t("CreateDrawings", {"drawingsData": dd})
    ids = [e.get("elementId") for e in r.get("elements", []) if isinstance(e, dict)]
    dr = [i for i in ids if i]
    st["els"] += dr
    log("drawings: %d of %d placed" % (len(dr), len(dd)) + ("" if len(dr) == len(dd) else "  FLAG " + json.dumps(r)[:300]))
    pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
    t("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": i, "details": {"typeSpecificDetails": {
        "penTableUsageMode": "OwnPenTable", "penTableIndex": pti, "titleLibraryPartIndex": 0}}} for i in dr]})
    t("ChangeWindow", {"databaseId": db})
    t("UpdateDrawings", {"elements": [{"elementId": i} for i in dr]})
    # 3D pictures: the 3D window zoomed on chosen elements, saved, placed in its box (not to scale)
    pics, boxes = [], []
    if u"Board 3D" in views:
        t("ChangeWindow", {"navigatorItemId": views[u"Board 3D"]})
        try:
            t("ShowAllIn3D")
        except Exception:
            pass
        sun = (t("Get3DProjectionSettings").get("perspective") or {}).get("sun")

        def shot(name, els_, box, elev=32.0, cone=50.0, side=1.0):
            # v2.2: camera aimed at the elements' centre, far enough back to hold them all in the cone
            t("ChangeWindow", {"navigatorItemId": views[u"Board 3D"]})
            mx = sum(e["x"] for e in els_) / len(els_)
            my = sum(e["y"] for e in els_) / len(els_)
            z0, z1 = min(e["z0"] for e in els_), max(e["z1"] for e in els_)
            rad = max(math.hypot(e["x"] - mx, e["y"] - my) for e in els_) + 3.0
            rad = max(rad, (z1 - z0) * 0.6, 6.0)
            dist = rad / math.tan(math.radians(cone / 2.0)) * 1.15
            vv = big["v"]
            az = math.atan2(-vv[1] * side, -vv[0] * side) + math.radians(30.0)   # camera side: across the long axis, 30 deg off
            cam = (mx + math.cos(az) * dist * math.cos(math.radians(elev)), my + math.sin(az) * dist * math.cos(math.radians(elev)))
            tz = (z0 + z1) / 2.0
            pp = {"cameraPosition": {"x": cam[0], "y": cam[1], "z": tz + dist * math.sin(math.radians(elev))},
                  "targetPosition": {"x": mx, "y": my, "z": tz}, "distance": dist,
                  "azimuth": math.degrees(math.atan2(my - cam[1], mx - cam[0])),
                  "viewCone": cone, "rollAngle": 0.0, "isTwoPointPersp": False}
            if sun:
                pp["sun"] = sun
            t("Set3DProjectionSettings", {"perspective": pp})
            t("RebuildView")
            png = os.path.join(OUT_DIR, "%s_%s.png" % (PROJ[0], name))
            t("SaveCurrentWindowAsImage", {"imageFilePath": png})
            iw, ih = _png_size(png)
            L, B, R, T = [v / 1000.0 for v in box]
            w = min(R - L, (T - B) * iw / float(ih))
            pics.append({"path": png, "name": name, "position": {"x": (L + R) / 2, "y": (B + T) / 2}, "anchorPoint": "Center", "width": w})
            boxes.append((box, png))
            log("3D picture %s %dx%d px, %.0f mm wide; camera %.0f m back, %.0f deg up, on %d elements" % (
                name, iw, ih, w * 1000, dist, elev, len(els_)))
        big = pc
        cen = min(big["cols"], key=lambda e: math.hypot(e["x"] - big["c"][0], e["y"] - big["c"][1]))
        edge = max(big["cols"], key=lambda e: math.hypot(e["x"] - big["c"][0], e["y"] - big["c"][1]))

        def near(r, p, n):
            return [e for e in sorted(r["roofs"], key=lambda e: math.hypot(e["x"] - p["x"], e["y"] - p["y"]))[:n]]

        def box(c0, c1, B, T):
            return (gx(c0), B, gr(c1), T)
        shot("hero", big["roofs"] + big["cols"], box(HERO[0], HERO[1], HERO[2], HERO[3]), elev=28.0)
        shot("tree_centre", [cen] + near(big, cen, 8), box(*STUDY[0]), elev=8.0, cone=60.0)
        shot("tree_edge", [edge] + near(big, edge, 4), box(*STUDY[1]), elev=8.0, cone=60.0, side=-1.0)
        shot("panels", near(big, cen, 16), box(*STUDY[2]), elev=55.0)
        titles += [(gx(STUDY[0][0]), STUDY[0][2] - 4.2, u"Tree under an X module: trunk + 4 branches", 2.4, False),
                   (gx(STUDY[1][0]), STUDY[1][2] - 4.2, u"Edge tree: lone D module, 6 branches", 2.4, False),
                   (gx(STUDY[2][0]), STUDY[2][2] - 4.2, u"Different types of panels: solid, glazed, sliced", 2.4, False)]
        for ci, ty in enumerate(("B", "C", "G")):
            r = can[str(REP[ty])]
            shot("type_%s" % ty, r["roofs"] + r["cols"], box(ci * 4, ci * 4 + 3, ROW_3D[0], ROW_3D[1]))
            titles.append((gx(ci * 4), ROW_3D[1] + 1.5, u"%s %s%d in use, 3D" % (TYPES[ty].capitalize(), ty, REP[ty]), 2.4, False))
    else:
        log("FLAG no 3D view in the Project Map: no 3D pictures")
    if pics:
        try:
            r = t("CreatePictures", {"databaseId": db, "picturesData": pics})
            st["els"] += [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        except Exception as ex:           # v2.1: Tapir 2.0.0 has no CreatePictures: the PNGs stay in OUT_DIR, the box is named
            log("FLAG 3D pictures not placed (%s): drag the PNGs from %s into their boxes" % (str(ex)[:90], OUT_DIR))
            for (L, B, R, T), png in boxes:
                titles.append((L + (R - L) / 2.0, B + (T - B) / 2.0, u"[3D picture: %s]" % os.path.basename(png), 2.2, False))
    t("ChangeWindow", {"databaseId": db})
    # texts: title, values (live from AcBuild), type headers
    src, v = build_values()

    def f(k, fmt="%.2f"):
        return fmt % v[k] if k in v else u"?"
    vals = [u"MODULE  %s m square, X / D / D along the long axis" % f("CAN_SQ_M", "%.1f"),
            u"TREE  trunk %s m, branches split at %s m (ASSUMED)" % (f("CAN_SQ_COL_D"), f("CAN_TREE_SPLIT_M", "%.1f")),
            u"BRANCHES  %s m square; 4 under X, 6 under a lone edge D" % f("CAN_TREE_BR_W"),
            u"PANELS  solid / glazed / sliced triangles",
            u"SLATS  %s x %s m every %s m" % (f("CAN_SLAT_W"), f("CAN_SLAT_H"), f("CAN_TREE_SLAT_SP", "%.1f")),
            u"ROOF  one level per canopy, modules sloped <= %s deg" % f("CAN_MAX_DEG", "%.0f")]
    n_ty = dict((ty, sum(1 for r in can.values() if r["type"] == ty)) for ty in TYPES)
    n_m = dict((ty, sum(len(r["roofs"]) for r in can.values() if r["type"] == ty)) for ty in TYPES)
    X0 = gx(0) / 1000.0
    tx = [{"coordinate": {"x": X0 + 0.006, "y": 0.384, "z": 0}, "text": u"Tree", "height": 16.0, "pen": 6, "style": {"anchor": "LeftBottom"}},
          {"coordinate": {"x": X0 + 0.046, "y": 0.360, "z": 0}, "text": u"canopies", "height": 16.0, "pen": 6, "style": {"anchor": "LeftBottom"}},
          {"coordinate": {"x": X0, "y": 0.340, "z": 0}, "text": u"Concept", "height": 5.0, "pen": 6, "style": {"bold": True, "anchor": "LeftBottom"}},
          {"coordinate": {"x": X0, "y": 0.333, "z": 0}, "text": u"one tree-like structure: shade without soil or water", "height": 2.4, "pen": 6,
           "style": {"anchor": "LeftBottom"}}]
    rows = [(u"Columns", u"trunk %s m, branches split at %s m (assumed)" % (f("CAN_SQ_COL_D"), f("CAN_TREE_SPLIT_M", "%.1f"))),
            (u"Branches", u"%s m square; 4 under X, 6 under a lone edge D" % f("CAN_TREE_BR_W")),
            (u"Roof", u"%s m modules X / D / D, one level, <= %s deg; slats %s x %s m every %s m" % (
                f("CAN_SQ_M", "%.1f"), f("CAN_MAX_DEG", "%.0f"), f("CAN_SLAT_W"), f("CAN_SLAT_H"), f("CAN_TREE_SLAT_SP", "%.1f"))),
            (u"Uses", u"B bazaar (%d)  C canal (%d)  G social gathering (%d)" % (n_ty["B"], n_ty["C"], n_ty["G"]))]
    for i, (h, s_) in enumerate(rows):
        tx.append({"coordinate": {"x": X0, "y": (320.0 - i * 15.0) / 1000.0, "z": 0}, "text": h, "height": 3.6, "pen": 6,
                   "style": {"bold": True, "anchor": "LeftBottom"}})
        tx.append({"coordinate": {"x": X0, "y": (313.5 - i * 15.0) / 1000.0, "z": 0}, "text": s_, "height": 2.2, "pen": 6,
                   "style": {"anchor": "LeftBottom"}})
    tx.append({"coordinate": {"x": X0, "y": 0.262, "z": 0}, "text": u"Studies", "height": 4.0, "pen": 6, "style": {"bold": True, "anchor": "LeftBottom"}})
    for L, T, s, h, bold in titles:
        tx.append({"coordinate": {"x": L / 1000.0, "y": T / 1000.0, "z": 0}, "text": s, "height": h, "pen": 6,
                   "style": {"bold": bold, "anchor": "LeftBottom"}})
    tx.append({"coordinate": {"x": gr(11) / 1000.0, "y": 0.004, "z": 0}, "text": u"BERGAMA  Selinos riverfront  |  %s  |  values: %s  |  structure drawn, not engineered" % (time.strftime("%d %b %Y"), src or u"not found"),
               "height": 1.8, "pen": 6, "style": {"anchor": "RightBottom", "justification": "Right"}})
    r = t("CreateTexts", {"textsData": tx, "databaseId": db})
    st["els"] += [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
    log("layout texts: %d" % len(tx))
    json.dump(st, open(fp, "w"))
    # v2.2: the preview must come from the LAYOUT window: open it by its navigator item (databaseId alone left the 3D window on top)
    lnav = None
    try:
        lt = []

        def lwalk(n):
            ni = n.get("navigatorItem", n)
            lt.append(ni)
            for c in ni.get("children", []) or []:
                lwalk(c)
        lwalk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": "LayoutBook"}})["navigatorTree"]["rootItem"])
        lnav = next((ni["navigatorItemId"] for ni in lt if ni.get("name") == LAYOUT), None)
    except Exception as ex:
        log("layout book not read: %s" % str(ex)[:120])
    if lnav:
        t("ChangeWindow", {"navigatorItemId": lnav})
        t("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(OUT_DIR, "%s_canopy_board_preview.png" % PROJ[0]), "entireDrawing": True})
        log("preview PNG from the layout window")
    else:
        log("FLAG layout %s not found in the Layout Book: no preview PNG" % LAYOUT)


# ---------------- stage: pdf ----------------
def stage_pdf():
    st = json.load(open(sf("layout")))
    sets = [s.get("name") for s in t("GetPublisherSets").get("publisherSets", [])]
    ps = next((s for s in sets if "layout" in (s or "").lower()), sets[0])
    pub = []

    def walk(n):
        ni = n.get("navigatorItem", n)
        pub.append(ni)
        for c in ni.get("children", []) or []:
            walk(c)
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": "PublisherSets", "name": ps}})["navigatorTree"]["rootItem"])
    sel = [ni["navigatorItemId"] for ni in pub if ni.get("name") == LAYOUT or
           (ni.get("sourceNavigatorItemId") or {}).get("guid") == (st.get("nav") or {}).get("guid")]
    if not sel:
        raise RuntimeError("STOP: layout %s not in publisher set %r" % (LAYOUT, ps))
    t0 = time.time()
    r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT_DIR,
                                  "selectedNavigatorItemIds": [{"navigatorItemId": sel[0]}]}, timeout=1800.0)
    log("published %r -> %s: %s" % (ps, OUT_DIR, json.dumps(r)[:300]))
    out = os.path.join(OUT_DIR, "%s_canopy_board_A2.pdf" % PROJ[0])
    try:
        import fitz
        got = [p for p in (r.get("writtenFiles") or []) if p.lower().endswith(".pdf")]
        if not got:   # v2.2: Tapir returned no file list: take the PDFs this publish wrote
            for root_, _d, fs in os.walk(OUT_DIR):
                got += [os.path.join(root_, x) for x in fs if x.lower().endswith(".pdf") and x != os.path.basename(out)
                        and os.path.getmtime(os.path.join(root_, x)) >= t0 - 5]
            log("published PDFs found on disk: %s" % (", ".join(os.path.basename(x) for x in got) or "FLAG none"))
        for fpdf in got:
            d = fitz.open(fpdf)
            pg = [i for i, p in enumerate(d) if 1600 < p.rect.width < 1780 and 1150 < p.rect.height < 1250]
            if pg:
                o = fitz.open()
                o.insert_pdf(d, from_page=pg[0], to_page=pg[0])
                o.save(out)
                o.close()
            d.close()
            if pg:
                os.remove(fpdf)
        log("board PDF: " + out)
    except ImportError:
        log("PyMuPDF missing: the board is the A2 page of the published PDF")


STAGES = ("find", "views", "figures", "layout", "pdf")


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    find_port()
    st = [a for a in sys.argv[1:] if a in STAGES] or list(STAGES)
    log("Bergama canopy board v2.2  %s  stages %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), st))
    pi = t("GetProjectInfo")
    nm = pi.get("projectName") or ""
    low = nm.lower()
    if "bergama_ac" not in low or any(s in low for s in ("_proposal", "_context", "canopy_sample")):
        raise RuntimeError("STOP: the open project is %r, not the Bergama_AC master (or its _canopies file)" % nm)
    PROJ[0] = os.path.splitext(nm)[0]
    log("project: %s" % PROJ[0])
    try:
        t("SetDialogAutoClose", {"enabled": True})
    except Exception:
        pass
    try:
        for s in st:
            globals()["stage_" + s]()
            t("SaveProject")
            log("saved after %s" % s)
    finally:
        with open(os.path.join(LOG_DIR, "canopy_board_%s.txt" % time.strftime("%Y-%m-%d_%H%M")), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
