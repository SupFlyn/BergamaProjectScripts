# -*- coding: utf-8 -*-
"""Bergama N6 research centre: 1/200 presentation board in Archicad 30 + Tapir, v9 (11 Dec 2026; v1 renumbered, main already has an older series v2-v8).
Run AFTER the building script (bergama_n6_building_v79.py or newer), on the model it leaves open. Every build makes a new
model file, so the board is made again after every build. Made from bergama_hub_rev4_v2_board.py (same pen set, same
silhouette figures, same layout method), Aras 11 Dec 11:42 UTC "get sketches too like nils file elevations as well".

Stages (py -3 bergama_n6_board_v9.py [views] [figures] [roofs] [layout] [pdf] [--port N]; no stage = all):
  views   - pen set "12 Bergama board 200", sections A-A / B-B / C-C, elevations S N E W, View Map views, all 1:200
  figures - 2D silhouette people in every section / elevation
  roofs   - roof planes shown on the roof plan
  layout  - A0 landscape layout "N6-01 board" with every view placed as a drawing + titles + axonometry picture
  pdf     - publish that layout as PDF into Downloads\\Bergama\\Archicad\\04_buildings\\N6\\n6_building
Research + education block only (model x -18..66); the public body (x 261..312) is not on this sheet.
Log: Downloads\\Bergama\\logs\\n6_board_<time>.txt
"""
import json, math, os, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT_DIR = os.path.join(ROOT, "Archicad", "04_buildings", "N6", "n6_building")
TAG = "n6_board"          # state files: logs\\<TAG>_<project name>_*.json (a new model file starts clean)
LOG_DIR = os.path.join(ROOT, "logs")
PEN_SET = u"12 Bergama board 200"
SCALE = 200
LAYOUT = u"N6-01 board"
SHEET = (1189.0, 841.0)                    # A0 landscape, mm
RED = {"red": 0.75, "green": 0.22, "blue": 0.17}
SECTIONS = [("A", "Section A-A (long, through both blocks)", (-18.0, 9.0), (66.0, 9.0), 15.0),
            ("B", "Section B-B (research, looking west)", (-7.5, -35.0), (-7.5, 23.0), 8.0),
            ("C", "Section C-C (education, looking west)", (39.0, -35.0), (39.0, 23.0), 10.0)]
ELEVS = [("S", "South elevation", (-18.0, -35.0), (66.0, -35.0)), ("N", "North elevation", (66.0, 23.0), (-18.0, 23.0)),
         ("E", "East elevation", (66.0, -35.0), (66.0, 23.0)), ("W", "West elevation", (-18.0, 23.0), (-18.0, -35.0))]
LOG = []


def log(s):
    LOG.append(s)
    print(s)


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
                return p
        except Exception:
            continue
    raise RuntimeError("no Archicad on ports 19723-19743")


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


# ---------------- stage: views ----------------
def pen_widths():
    """grayscale template pens re-weighted for 1:200: cut 0.50 / non-structural cut 0.25 / outlines 0.13 /
    furniture + objects 0.10 grey / zones 0.10; annotation markers red (the board's one accent)"""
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


def stage_views():
    pts = dict((a["name"], a) for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"])
    src = pts.get(u"11 Grayscale ◩")
    pd = {"name": PEN_SET, "pens": pen_widths()}
    if src:
        pd["sourceAttributeId"] = {"attributeId": src["attributeId"]}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [pd]})
    log("pen set: %s (from 11 Grayscale, cut 0.50 / 0.25 / outlines 0.13 / furniture 0.10 grey, red markers)" % PEN_SET)
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    have = [p[-1] for p, ni in tree("ProjectMap") if ni.get("type") in ("SectionItem", "ElevationItem")]
    det = {"linePenIndex": 25, "textPenIndex": 25, "storyHandleAppearance": "All", "useElementPens": True,
           "effectVectorShadow": False, "transparent": False}
    sd = [{"startCoordinate": {"x": a[0], "y": a[1]}, "endCoordinate": {"x": b[0], "y": b[1]}, "depth": dp,
           "name": nm, "id": i, "floorIndex": 0, "details": dict(det, horizontalRange="Limited")}
          for i, nm, a, b, dp in SECTIONS if nm not in have]
    if sd:
        t("CreateSections", {"sectionsData": sd})
    ed = [{"startCoordinate": {"x": a[0], "y": a[1]}, "endCoordinate": {"x": b[0], "y": b[1]}, "depth": 90.0,
           "name": nm, "id": i, "floorIndex": 0, "details": dict(det, horizontalRange="Limited")}   # Tapir 2.2.0 refuses a depth with Infinite
          for i, nm, a, b in ELEVS if nm not in have]
    if ed:
        r_ = t("CreateElevations", {"elevationsData": ed})
        bad = [e for e in r_.get("elements", []) if isinstance(e, dict) and e.get("error")]
        if bad:
            log("FLAG elevations refused: %s" % json.dumps(bad)[:300])
    log("sections %d + elevations %d made" % (len(sd), len(ed)))
    # View Map: a folder of board views, cloned from the Project Map, each 1:200 with the board pen set
    vm = tree("ViewMap")
    root = next(ni for p, ni in vm if ni.get("type") == "FolderItem" and len(p) == 2)
    pm = tree("ProjectMap")
    want = []
    for p, ni in pm:
        ty = ni.get("type")
        if ty == "StoryItem" or ty in ("SectionItem", "ElevationItem") or ty == "Axonometry3DItem":
            want.append(ni)
    vf = sf("views")
    views = json.load(open(vf)) if os.path.exists(vf) else {}     # re-run: keep the views made before
    existing = dict((nm, {"navigatorItemId": g}) for nm, g in views.items())
    folder = next((ni for p, ni in vm if ni.get("name") == "Board 200"), None)
    for ni in want:
        nm = ni.get("name")
        if nm in existing:
            views[nm] = existing[nm]["navigatorItemId"]
            continue
        try:
            r = t("CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                   "parentNavigatorItemId": (folder or root)["navigatorItemId"]})
        except Exception:
            r = api("API.CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                         "parentNavigatorItemId": (folder or root)["navigatorItemId"]})
        views[nm] = r.get("createdNavigatorItemId") or r.get("navigatorItemId") or r
    log("board views: " + ", ".join(sorted(views)))
    vs = {"penSetName": PEN_SET, "drawingScale": SCALE, "modelViewOptions": "03 Building Plans",
          "layerCombination": "02 Drafting", "graphicOverrideCombination": "No Overrides"}
    items = [{"navigatorItemId": v, "viewSettings": vs} for v in views.values() if isinstance(v, dict) and v.get("guid")]
    r = t("SetViewSettings", {"navigatorItemIdsWithViewSettings": items})
    log("view settings 1:%d + %s on %d views: %s" % (SCALE, PEN_SET, len(items), json.dumps(r)[:200]))
    json.dump(views, open(sf("views"), "w"))


# ---------------- stage: figures ----------------
# 2D silhouettes (Archicad "Silhouette People ..." parts, pose = iSymbolType, read off the laptop 9 Dec):
# activities 2401-14 (2401-03 dancers, 2405 parent + kids, 2406 cyclist, 2407 runner, 2408 yoga warrior,
# 2410 basketball, 2411 roller kid, 2412 skate kid, 2413 painter at easel, 2414 girl playing),
# sitting 2201-17 (2209 squat, 2210 lotus arms up), standing 2901-25, moving 2801-21, interacting (groups) 2301-14
SIL = {"A": "Silhouette People Activities", "S": "Silhouette People Sitting and Reclining",
       "T": "Silhouette People Standing", "M": "Silhouette People Moving", "I": "Silhouette People Interacting"}


# view name: [(model coordinate along the view, z, code)]; elevations looking S / W run on -x / -y
FIGS = {
    "Section A-A (long, through both blocks)": [
        (-8.0, 0.0, 2903), (-7.0, 3.5, 2204), (-1.5, 0.0, 2807), (9.0, 0.0, 2305), (14.0, 0.0, 2915), (19.0, 0.0, 2203),
        (27.5, 0.0, 2811), (35.0, 0.0, 2206), (36.0, 3.5, 2908), (45.0, 3.5, 2204), (50.0, 3.5, 2912), (54.0, 0.0, 2406),
        (57.0, 0.0, 2910), (62.5, 0.0, 2801)],
    "Section B-B (research, looking west)": [
        (-25.0, 0.0, 2903), (-12.0, 3.5, 2920), (-16.0, 3.5, 2206), (0.0, 0.0, 2205), (0.0, 3.5, 2203), (10.0, 0.0, 2908),
        (7.0, 3.5, 2204), (20.5, 0.0, 2812)],     # v9: the upper figure stands in the office (y 3..10.5), not in the lab void
    "Section C-C (education, looking west)": [
        (-5.5, 0.0, 2812), (3.0, 0.0, 2205), (3.0, 3.5, 2908), (7.5, 0.0, 2804), (7.5, 3.5, 2807), (13.0, 0.0, 2203),
        (13.0, 3.5, 2206), (21.0, 0.0, 2905)],
    "South elevation": [
        (-10.0, 0.0, 2801), (0.0, 0.0, 2405), (9.0, 0.0, 2305), (20.0, 0.0, 2910), (28.5, 0.0, 2815), (42.0, 0.0, 2310),
        (54.0, 0.0, 2406), (63.0, 0.0, 2819), (-9.0, 3.5, 2917), (20.0, 3.5, 2915)],
    "North elevation": [(5.0, 0.0, 2216), (-9.0, 0.0, 2303), (-20.0, 0.0, 2802), (-35.0, 0.0, 2905), (-54.0, 0.0, 2808),
                        (-62.0, 0.0, 2921)],
    "East elevation": [(-25.0, 0.0, 2816), (-8.0, 0.0, 2913), (5.0, 0.0, 2311), (15.0, 0.0, 2918)],
    "West elevation": [(25.0, 0.0, 2312), (12.0, 3.5, 2207), (-3.0, 0.0, 2820), (-21.5, 0.0, 2905)]}


def stage_figures():
    views = json.load(open(sf("views")))
    fp = sf("figures")
    old = json.load(open(fp)) if os.path.exists(fp) else {}
    made = {}
    kind = dict((c // 100, k) for k, c in (("A", 2400), ("S", 2200), ("T", 2900), ("M", 2800), ("I", 2300)))
    for vn, figs in FIGS.items():
        t("ChangeWindow", {"navigatorItemId": views[vn]})
        if old.get(vn):
            try:
                t("DeleteElements", {"elements": [{"elementId": g} for g in old[vn]]})
            except Exception as ex:
                log("old figures in %s not deleted: %s" % (vn, ex))
        objs = [{"libraryPartName": SIL[kind[c // 100]], "coordinates": {"x": x, "y": round(z, 3), "z": 0.0},
                 "angle": 0.0, "parameters": [{"name": "iSymbolType", "value": c}]} for x, z, c in figs]
        r = t("CreateObjects", {"objectsData": objs})
        made[vn] = [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        log("figures: %s %d of %d" % (vn, len(made[vn]), len(objs)) + ("" if len(made[vn]) == len(objs) else "  FLAG"))
    json.dump(made, open(fp, "w"))


# ---------------- stage: roofs ----------------
def stage_roofs():
    """roof plan: every roof plane / ramp shows its outline + slanted cover fill on the stories above its home story"""
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 2})
    rf = t("GetElementsByType", {"elementType": "Roof"})["elements"]
    vis = {"showOnHome": True, "showAllAbove": True}
    solid = next(a["attributeId"] for a in t("GetAttributesByType", {"attributeType": "Line"})["attributes"] if a["name"] == "Solid")
    r = t("ModifyRoofs", {"roofsWithDetails": [dict(e, displayOption="AbstractAll", viewDepthLimitation="EntireElement",
                                                    isAutoOnStoryVisibility=False, visibility=vis, fillVisibility=vis,
                                                    aboveViewLinePen=47, aboveViewLineTypeId=solid) for e in rf]})
    ok = sum(1 for x in r.get("executionResults", []) if x.get("success"))
    log("roof plan display: %d of %d roofs shown on the stories above" % (ok, len(rf)) + ("" if ok == len(rf) else "  FLAG"))


# ---------------- stage: layout ----------------
# slots: view name -> (model clip x0, x1, y0, y1 in the view's own coordinates, layout left, bottom in mm, title)
PLAN_CLIP = (-18.0, 66.0, -35.0, 23.0)          # 84 x 58 m = 420 x 290 mm
LONG_CLIP = (-18.0, 66.0, -1.5, 12.0)           # 420 x 67.5 mm
SHORT_CLIP = (-35.0, 23.0, -1.5, 12.0)          # 290 x 67.5 mm
SLOTS = [("Ground floor", PLAN_CLIP, 20, 520, u"GROUND FLOOR PLAN  +0.00"),
         ("First floor", PLAN_CLIP, 20, 205, u"FIRST FLOOR PLAN  +3.50"),
         ("Roof", PLAN_CLIP, 455, 520, u"ROOF PLAN  one folded roof + tail roof"),
         ("Section A-A (long, through both blocks)", LONG_CLIP, 455, 425, u"SECTION A-A  long, through both blocks"),
         ("South elevation", LONG_CLIP, 455, 340, u"SOUTH ELEVATION"),
         ("North elevation", (-66.0, 18.0, -1.5, 12.0), 455, 255, u"NORTH ELEVATION"),
         ("Section B-B (research, looking west)", SHORT_CLIP, 885, 745, u"SECTION B-B  research"),
         ("Section C-C (education, looking west)", SHORT_CLIP, 885, 660, u"SECTION C-C  education"),
         ("East elevation", SHORT_CLIP, 885, 575, u"EAST ELEVATION"),
         ("West elevation", (-23.0, 35.0, -1.5, 12.0), 885, 490, u"WEST ELEVATION")]
AXO_BOX = (885, 115, 1175, 465)
PEN_RULE = (u"PEN RULE 1/200   cut structure 0.50  |  cut partitions 0.25  |  projection + outlines 0.13  |  "
            u"furniture, fixtures 0.10 grey  |  zones: pale fills  |  red: section + elevation markers only")


def stage_layout():
    views = json.load(open(sf("views")))
    fp = sf("layout")
    st = json.load(open(fp)) if os.path.exists(fp) else {}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [{"name": PEN_SET, "isActiveForLayout": True}]})
    found = [d for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name") == LAYOUT]
    if found and not st.get("db"):
        st = {"db": found[0]["databaseId"], "els": []}
    if not st.get("db"):
        r = t("CreateLayout", {"layoutsData": [{"layoutName": LAYOUT, "masterLayoutName": u"Bergama A0 board",
                                                "paperWidth": SHEET[0], "paperHeight": SHEET[1], "position": "last",
                                                "layoutParameters": {"leftMargin": 10, "rightMargin": 10, "topMargin": 10,
                                                                     "bottomMargin": 10, "doNotIncludeInNumbering": True}}]})
        log("CreateLayout answer: %s" % json.dumps(r)[:300])
        lay = (r.get("databases") or r.get("layouts") or [r])[0]
        st = {"db": lay.get("databaseId"), "nav": lay.get("navigatorItemId"), "els": []}
        if not st["db"]:
            raise RuntimeError("STOP: layout made but no databaseId returned")
        log("layout: %s A0 %dx%d  %s" % (LAYOUT, SHEET[0], SHEET[1], json.dumps(r)[:200]))
    elif st.get("els"):
        t("ChangeWindow", {"databaseId": st["db"]})
        t("DeleteElements", {"elements": [{"elementId": g} for g in st["els"]]})
        st["els"] = []
    db = st["db"]
    k = 0.001 / SCALE * 1000.0                                  # model m -> layout m
    dd = []
    for vn, (x0, x1, y0, y1), L, B, title in SLOTS:
        L, B = L / 1000.0, B / 1000.0
        w, h = (x1 - x0) * k, (y1 - y0) * k
        dd.append({"navigatorItemId": views[vn], "layoutDatabaseId": db, "name": title, "scale": 1.0, "angle": 0.0,
                   "position": {"x": L - x0 * k, "y": B - y0 * k},
                   "clipPolygon": [{"x": L, "y": B}, {"x": L + w, "y": B}, {"x": L + w, "y": B + h}, {"x": L, "y": B + h}]})
    r = t("CreateDrawings", {"drawingsData": dd})
    ids = [e.get("elementId") for e in r.get("elements", []) if isinstance(e, dict)]
    st["els"] += [i for i in ids if i]
    log("drawings: %d of %d placed" % (len([i for i in ids if i]), len(dd)) + ("" if all(ids) else "  FLAG " + json.dumps(r)[:300]))
    # board look on every drawing: the board pen set, no Archicad drawing title (the board has its own titles)
    pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
    dr = [i for i in ids if i]
    t("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": i, "details": {"typeSpecificDetails": {
        "penTableUsageMode": "OwnPenTable", "penTableIndex": pti, "titleLibraryPartIndex": 0}}} for i in dr]})
    t("ChangeWindow", {"databaseId": db})
    t("UpdateDrawings", {"elements": [{"elementId": i} for i in dr]})
    # axonometry: the 3D window fitted, saved as an image and placed as a picture in its box (not to scale)
    ax0, ay0, ax1, ay1 = [v / 1000.0 for v in AXO_BOX]
    t("ChangeWindow", {"navigatorItemId": views["Generic Axonometry"]})
    zel = []            # fit the picture on the research + education block only (the public body stands 249 m east)
    for ty in ("Roof", "Wall"):
        e_ = t("GetElementsByType", {"elementType": ty})["elements"]
        bb = t("Get3DBoundingBoxes", {"elements": e_})["boundingBoxes3D"]
        zel += [x for x, q in zip(e_, bb) if (q.get("boundingBox3D") or q).get("xMax", 999.0) < 70.0]
    t("ZoomToElements", {"elements": zel})
    t("RebuildView")
    png = os.path.join(OUT_DIR, "n6_board_%s_axo.png" % PROJ[0])
    t("SaveCurrentWindowAsImage", {"imageFilePath": png})
    with open(png, "rb") as f:
        hd = f.read(24)
    iw, ih = int.from_bytes(hd[16:20], "big"), int.from_bytes(hd[20:24], "big")
    w = min(ax1 - ax0, (ay1 - ay0) * iw / float(ih))
    r = t("CreatePictures", {"databaseId": db, "picturesData": [{"path": png, "name": "axonometry",
                                                                  "position": {"x": (ax0 + ax1) / 2, "y": (ay0 + ay1) / 2},
                                                                  "anchorPoint": "Center", "width": w}]})
    st["els"] += [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
    log("axonometry picture %dx%d px placed %.0f mm wide" % (iw, ih, w * 1000))
    t("ChangeWindow", {"databaseId": db})
    # titles, view labels, pen rule
    tx = [{"coordinate": {"x": 0.020, "y": 0.085, "z": 0}, "text": u"BERGAMA N6 RESEARCH CENTRE  research + education block", "height": 14.0, "pen": 6,
           "style": {"bold": True, "anchor": "LeftBottom"}},
          {"coordinate": {"x": 0.020, "y": 0.062, "z": 0}, "text": u"%s  |  plans, sections, elevations 1/200  |  %s  |  design values are proposals" % (PROJ[0], time.strftime("%d %b %Y")),
           "height": 5.0, "pen": 6, "style": {"anchor": "LeftBottom"}},
          {"coordinate": {"x": 0.020, "y": 0.030, "z": 0}, "text": PEN_RULE, "height": 3.2, "pen": 6,
           "style": {"anchor": "LeftBottom"}},
          {"coordinate": {"x": 0.020, "y": 0.018, "z": 0},
           "text": u"Model north is up (real site north not verified). V columns and roof are drawn, not engineered.",
           "height": 3.2, "pen": 6, "style": {"anchor": "LeftBottom"}}]
    for vn, (x0, x1, y0, y1), L, B, title in SLOTS:
        tx.append({"coordinate": {"x": L / 1000.0, "y": (B + (y1 - y0) * k * 1000 + 3) / 1000.0, "z": 0}, "text": title + u"   1/200",
                   "height": 3.5, "pen": 6, "style": {"bold": True, "anchor": "LeftBottom"}})
    tx.append({"coordinate": {"x": ax0, "y": ay1 + 0.003, "z": 0}, "text": u"AXONOMETRY   n.t.s.", "height": 3.5, "pen": 6,
               "style": {"bold": True, "anchor": "LeftBottom"}})
    tx.append({"coordinate": {"x": 0.447, "y": 0.825, "z": 0}, "text": u"N", "height": 8.0, "pen": 6,
               "style": {"bold": True, "anchor": "MiddleTop", "justification": "Center"}})
    r = t("CreateTexts", {"textsData": tx, "databaseId": db})
    st["els"] += [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
    log("layout texts: %d" % len(tx))
    json.dump(st, open(fp, "w"))
    t("ChangeWindow", {"databaseId": db})
    t("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(OUT_DIR, "n6_board_%s_preview.png" % PROJ[0]), "entireDrawing": True})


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
    r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT_DIR,
                                  "selectedNavigatorItemIds": [{"navigatorItemId": sel[0]}]}, timeout=1800.0)
    log("published %r -> %s: %s" % (ps, OUT_DIR, json.dumps(r)[:300]))
    # Archicad publishes the whole set: keep only the A0 board page as Bergama_hub_rev4_v2_board_A0.pdf
    try:
        import fitz
        for fpdf in [p for p in r.get("writtenFiles", []) if p.lower().endswith(".pdf")]:
            d = fitz.open(fpdf)
            pg = [i for i, p in enumerate(d) if p.rect.width > 3000]
            if pg:
                o = fitz.open()
                o.insert_pdf(d, from_page=pg[0], to_page=pg[0])
                o.save(os.path.join(OUT_DIR, "%s_board_A0.pdf" % PROJ[0]))
                o.close()
            d.close()
            if pg:
                os.remove(fpdf)
        log("board PDF: " + os.path.join(OUT_DIR, "%s_board_A0.pdf" % PROJ[0]))
    except ImportError:
        log("PyMuPDF missing: the board is the A0 page of the published PDF")


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    find_port()
    st = [a for a in sys.argv[1:] if a in ("views", "figures", "roofs", "layout", "pdf")] or ["views", "figures", "roofs", "layout", "pdf"]
    log("Bergama N6 board v9  %s  stages %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), st))
    pi = t("GetProjectInfo")
    if "n6_building" not in (pi.get("projectName") or "").lower():
        raise RuntimeError("STOP: the open project is %r, not a Bergama_N6_building model" % pi.get("projectName"))
    PROJ[0] = os.path.splitext(pi.get("projectName"))[0]
    log("project: %s" % PROJ[0])
    try:
        t("SetDialogAutoClose", {"enabled": True})
    except Exception:
        pass
    for s in st:
        globals()["stage_" + s]()
        t("SaveProject")
        log("saved after %s" % s)
    with open(os.path.join(LOG_DIR, "n6_board_%s.txt" % time.strftime("%Y-%m-%d_%H%M")), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
