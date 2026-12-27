# -*- coding: utf-8 -*-
"""Bergama N6 research + education centre: two A0 boards at 1/200 in Archicad 30 + Tapir (v1, 10 Dec 2026).

v8 (10 Dec): header texts follow building v41+ (roofs folded along every wing, 1 in 6); nothing else changed.

v7 (10 Dec, seen on the v6 board PDF): the ROOM KEY list starts under the lowest drawing row (it sat on a section);
before the axonometry drawing is placed the 3D window is set to an isometric axonometry (Tapir Set3DProjectionSettings
{"axonometry": {"projectionType": "Isometric", "azimuth": AXO_AZ}} + RebuildView) and zoomed to that board's building
(ZoomToElements, untested in 3D on the laptop: a refusal is logged and the drawing is placed anyway). The roof plan is
completed by building v39 (roofs homed on storey 1 and shown there), the view stays "First floor".

v6 (10 Dec, Aras 09:38 UTC "The text boxes sit on each other"): ROOM KEY list on each board for the rooms that carry a
key number in the plan (building v38 writes no / code / area into the board data); ROOF PLAN uses the storey-1 view
(laptop read: the roofs are homed on storey 2 but drawn on the storeys below it, storey 2 itself stays empty); the 3D
projection settings are read and logged (no change yet).

v5 (10 Dec): board texts follow building v36 / v37 (grid, 1 in 10 roofs); nothing else changed.

v4 (10 Dec, laptop run of v3: every drawing frame blank, both pages portrait, "no A0 page found"):
- Drawing placement is MEASURED, not trusted: the laptop's Tapir moved every drawing away from the position sent
  (lab ground floor: sent 0.089 / 0.644, Archicad 0.382 / 1.192), so the content fell outside its clip frame. After
  UpdateDrawings each drawing's position is read back (GetDetailsOfElements) and the drawing is made again shifted by
  the difference; sections / elevations are also centred on their content (GetDrawingContentBoxes) when Tapir gives
  it, because their view frame is not certain. The residual is logged; over 2 mm = FLAG.
- A0 LANDSCAPE first (Nil's hub board: 1189 x 841, title block bottom-left); portrait only when landscape overflows.
- PDF: Archicad returned no writtenFiles: the newest PDF written into the output folder during the publish is used.
- Texts follow building v34 (public roof = folded chain like the hub; lab = north-light cascade).

v3 (10 Dec, laptop run of v2): the laptop's Tapir has no CreatePictures and refuses every ModifyRoofs display form.
The axonometry is placed as a drawing of the Generic Axonometry view (a text placeholder + FLAG if that is refused);
the roof plan relies on bergama_n6_building_v33.py homing every roof on the Roof story; the roofs stage is left out of
the default run. Packing: tighter gaps, smaller axonometry box, the section / elevation rows sorted by height, and the
sheet orientation with the smaller overflow is kept.

v2 (10 Dec, laptop run of v1): the laptop's Tapir refused ModifyRoofs with the hub's flat display fields (code 4002,
additionalProperties on displayOption): the roofs stage now tries the flat form, then the fields under "details", then
visibility only, logs which one worked, and never stops the run (FLAG and the layout + pdf stages go on).

Run AFTER bergama_n6_building_v33.py (or newer), with the N6 file open in Archicad. Same firm as Nil's hub board
(bergama_hub_rev4_v2_board.py): same pen set "12 Bergama board 200", same red accent, same title / pen-rule texts.
One board per building, because the two buildings stand ~170 m apart:
  N6-01 LAB board    - research + teaching (north-light cascade roof)
  N6-02 PUBLIC board - grey box + purple wing (stepped gable chain roof)
Each board: ground floor plan, first floor plan (where the building has one), roof plan, 3 sections (2 cross, 1 long),
4 elevations, axonometry, figures in every section / elevation chosen by the room they stand in.
Everything is placed from Downloads/Bergama/cached/n6_building/n6_board_data.json, written by the building script,
so the board follows the building live. Sheet: A0 portrait when everything fits, else A0 landscape (logged).

Stages (python bergama_n6_board_v1.py [views] [figures] [roofs] [layout] [pdf]; no argument = all; --port N)
Log: Downloads/Bergama/logs/n6_board_v1_<time>.txt. Board PDF: Downloads/Bergama/Archicad/04_buildings/N6/n6_building/Bergama_N6_boards_A0.pdf
To refresh section / elevation markers after a new building version: delete the "N6 ..." markers in Archicad first.
"""
import json, math, os, sys, time, urllib.request

VERSION = "v8"
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT_DIR = os.path.join(ROOT, "Archicad", "04_buildings", "N6", "n6_building")
LOG_DIR = os.path.join(ROOT, "logs")
CACHE = os.path.join(ROOT, "cached", "n6_building")
BOARD_JSON = os.path.join(CACHE, "n6_board_data.json")
STATE_JSON = os.path.join(CACHE, "n6_board_state.json")
PEN_SET = u"12 Bergama board 200"          # the hub board's pen set: same firm
SCALE = 200
RED = {"red": 0.75, "green": 0.22, "blue": 0.17}
A0 = (841.0, 1189.0)                       # mm, portrait; landscape = reversed
MARGIN, GAP, TITLE_H, FOOT_H, LABEL_H = 15.0, 8.0, 50.0, 22.0, 6.0    # mm
AXO_AZ = 225.0                             # v7: isometric view direction, degrees CCW from +x (laptop: 270 looks from the south)
AXO_MM = (240.0, 170.0)                    # axonometry picture box (not to scale)
SITE_ROT = 310.090                         # N6 file placement in the site model (model thread, 8 Dec)
PEN_RULE = (u"PEN RULE 1/200   cut structure 0.50  |  cut partitions 0.25  |  projection + outlines 0.13  |  "
            u"furniture, fixtures 0.10 grey  |  zones: pale fills  |  red: section + elevation markers only")
BOARDS = [("lab", u"N6-01 LAB board", u"BERGAMA N6  |  RESEARCH + EDUCATION CENTRE  |  LAB BUILDING",
           u"research labs, teaching, offices  |  6 x 6 m grid  |  roof rule: one pitch 1 in 6, folded along every wing, "
           u"fold lines on the grid"),
          ("public", u"N6-02 PUBLIC board", u"BERGAMA N6  |  RESEARCH + EDUCATION CENTRE  |  PUBLIC BUILDING",
           u"atrium, conference hall, exhibition  |  6 x 6 m grid  |  roof rule: one pitch 1 in 6, folded along the wing "
           u"rising to the atrium")]
# figure poses (Archicad "Silhouette People ..." iSymbolType; codes as read on the laptop for the hub, 9 Dec)
SIL = {22: "Silhouette People Sitting and Reclining", 23: "Silhouette People Interacting",
       24: "Silhouette People Activities", 28: "Silhouette People Moving", 29: "Silhouette People Standing"}
POSE = [(("lab", "workshop", "prep", "seed", "growth", "goods", "sample"), (2903, 2908, 2912)),
        (("class", "seminar", "library", "study", "office", "meeting", "conference", "hall", "team", "records"),
         (2203, 2204, 2206)),
        (("exhibition", "gallery"), (2915, 2913, 2917)),
        (("recreation", "lounge", "kitchen", "eating", "terrace", "cafe"), (2302, 2304, 2309)),
        (("atrium", "entrance", "foyer", "lobby", "corridor", "spine"), (2801, 2803, 2809))]
FIG_DEFAULT = (2903, 2805)
LOG = []
URL = None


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
    global URL
    ports = [int(sys.argv[sys.argv.index("--port") + 1])] if "--port" in sys.argv else range(19723, 19744)
    for p in ports:
        try:
            URL = "http://127.0.0.1:%d" % p
            if _post({"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                return p
        except Exception:
            continue
    raise RuntimeError("no Archicad on ports 19723-19743")


def tree(kind):
    out = []

    def walk(n, path):
        ni = n.get("navigatorItem", n)
        out.append((path + [ni.get("name")], ni))
        for c in ni.get("children", []) or []:
            walk(c, path + [ni.get("name")])
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": kind}})["navigatorTree"]["rootItem"], [])
    return out


def jload(p, default=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def jsave(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, "w", encoding="utf-8"), indent=1)


# ---------------- geometry from the building script ----------------
def unit(v):
    L = math.hypot(v[0], v[1])
    return (v[0] / L, v[1] / L)


def pin(x, y, poly):
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi, xj, yj = poly[i]["x"], poly[i]["y"], poly[j]["x"], poly[j]["y"]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def plan_data():
    """per building: wings, zones, box, sections, elevations, all in file coordinates; z absolute"""
    d = jload(BOARD_JSON)
    if not d:
        raise RuntimeError("STOP: %s missing: run bergama_n6_building_v32.py (or newer) first" % BOARD_JSON)
    xs, dzs, H, OV = d["x_split"], d["dz_x_split"], d["half_d"], d["ov"]
    dz = lambda x: dzs if x >= xs else 0.0
    B = {}
    for bk in ("lab", "public"):
        wings = [w for w in d["wings"] if w["rule"].startswith(bk)]
        if not wings:
            log("FLAG no %s wings in the board data" % bk)
            continue
        pts = []
        for w in wings:
            u = unit((w["p1"]["x"] - w["p0"]["x"], w["p1"]["y"] - w["p0"]["y"]))
            n = (-u[1], u[0])
            for p in (w["p0"], w["p1"]):
                for sg in (1, -1):
                    pts.append((p["x"] + sg * n[0] * (H + OV), p["y"] + sg * n[1] * (H + OV)))
        x0, x1 = min(p[0] for p in pts) - 2.0, max(p[0] for p in pts) + 2.0
        y0, y1 = min(p[1] for p in pts) - 2.0, max(p[1] for p in pts) + 2.0
        zf = dz((x0 + x1) / 2.0)
        ztop = max(w["z_top"] for w in wings) + zf
        zones = [z for z in d["zones"] if x0 <= z["poly"][0]["x"] <= x1 and y0 <= z["poly"][0]["y"] <= y1]
        z1 = [z for z in zones if z["fi"] == 1]
        f1box = None
        if z1:
            fx = [q["x"] for z in z1 for q in z["poly"]]
            fy = [q["y"] for z in z1 for q in z["poly"]]
            f1box = (min(fx) - 4.0, max(fx) + 4.0, min(fy) - 4.0, max(fy) + 4.0)
        tag = "N6 L" if bk == "lab" else "N6 P"
        secs = []
        by = dict((w["name"], w) for w in wings)
        cross = ["research", "teaching"] if bk == "lab" else ["purple", "grey"]
        for i, wn in enumerate([c for c in cross if c in by]):
            w = by[wn]
            m = ((w["p0"]["x"] + w["p1"]["x"]) / 2.0, (w["p0"]["y"] + w["p1"]["y"]) / 2.0)
            u = unit((w["p1"]["x"] - w["p0"]["x"], w["p1"]["y"] - w["p0"]["y"]))
            sv = unit((w["south"]["x"] - m[0], w["south"]["y"] - m[1]))
            r = H + OV + 5.0
            a, b = (m[0] - sv[0] * r, m[1] - sv[1] * r), (m[0] + sv[0] * r, m[1] + sv[1] * r)
            dv = unit((b[0] - a[0], b[1] - a[1]))
            if -dv[1] * u[0] + dv[0] * u[1] < 0:     # the view looks to the left of its line: look along +u
                a, b = b, a
            terr = (m[0] + sv[0] * (H + OV / 2.0), m[1] + sv[1] * (H + OV / 2.0))
            secs.append(("%s %s-%s cross %s" % (tag, "AB"[i], "AB"[i], wn), a, b, 8.0, terr,
                         u"SECTION %s-%s  across the %s wing" % ("AB"[i], "AB"[i], wn)))
        lw = [by[n] for n in (("research", "research low") if bk == "lab" else ("purple",)) if n in by]
        if lw:
            w0, w1 = lw[0], lw[-1]
            u = unit((w0["p1"]["x"] - w0["p0"]["x"], w0["p1"]["y"] - w0["p0"]["y"]))
            m = ((w0["p0"]["x"] + w0["p1"]["x"]) / 2.0, (w0["p0"]["y"] + w0["p1"]["y"]) / 2.0)
            sv = unit((w0["south"]["x"] - m[0], w0["south"]["y"] - m[1]))
            off = (sv[0] * H / 2.0, sv[1] * H / 2.0)          # through the southern room strip
            a = (w0["p0"]["x"] - u[0] * 6 + off[0], w0["p0"]["y"] - u[1] * 6 + off[1])
            b = (w1["p1"]["x"] + u[0] * 6 + off[0], w1["p1"]["y"] + u[1] * 6 + off[1])
            dv = unit((b[0] - a[0], b[1] - a[1]))
            if -dv[1] * (-sv[0]) + dv[0] * (-sv[1]) < 0:      # look north (away from the terrace side)
                a, b = b, a
            secs.append(("%s C-C long %s" % (tag, w0["name"]), a, b, H, None,
                         u"SECTION C-C  along the %s wing" % w0["name"]))
        # elevations named by the facade's compass side (file axes turned by SITE_ROT; north = survey +y)
        def side(vx, vy):
            a_ = math.radians(SITE_ROT)
            sx, sy = vx * math.cos(a_) - vy * math.sin(a_), vx * math.sin(a_) + vy * math.cos(a_)
            ang = (math.degrees(math.atan2(sx, sy)) + 360.0) % 360.0
            return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][int((ang + 22.5) // 45) % 8]
        e = 6.0
        elevs = []
        for nrm, a, b, dp in (((0, -1), (x0 - 3, y0 - e), (x1 + 3, y0 - e), y1 - y0 + 2 * e),
                              ((0, 1), (x1 + 3, y1 + e), (x0 - 3, y1 + e), y1 - y0 + 2 * e),
                              ((1, 0), (x1 + e, y0 - 3), (x1 + e, y1 + 3), x1 - x0 + 2 * e),
                              ((-1, 0), (x0 - e, y1 + 3), (x0 - e, y0 - 3), x1 - x0 + 2 * e)):
            sd = side(*nrm)
            elevs.append(("%s %s elevation" % (tag, sd), a, b, dp, None, u"%s ELEVATION" % sd))
        B[bk] = {"box": (x0, x1, y0, y1), "f1box": f1box, "zf": zf, "ztop": ztop, "zones": zones,
                 "secs": secs, "elevs": elevs}
        log("%s: box x %.1f..%.1f y %.1f..%.1f, floor dz %.3f, top %.2f, %d zones, %d sections, %d elevations"
            % (bk, x0, x1, y0, y1, zf, ztop, len(zones), len(secs), len(elevs)))
    return d, B


def vx(p, a, b):
    """view x of a model point in a section / elevation from a to b (= p along the unit line direction)"""
    dv = unit((b[0] - a[0], b[1] - a[1]))
    return p[0] * dv[0] + p[1] * dv[1]


def find_view(views, nm):
    if nm in views:
        return views[nm]
    for k, v in views.items():
        if k.lower().endswith(nm.lower()):
            return v
    return None


# ---------------- stage: views ----------------
def pen_widths():
    """the hub board's pens: cut 0.50 / non-structural cut 0.25 / outlines 0.13 / furniture 0.10 grey; red markers"""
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


def stage_views():
    d, B = plan_data()
    pts = dict((a["name"], a) for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"])
    pd = {"name": PEN_SET, "pens": pen_widths()}
    if pts.get(u"11 Grayscale ◩"):
        pd["sourceAttributeId"] = {"attributeId": pts[u"11 Grayscale ◩"]["attributeId"]}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [pd]})
    log("pen set: %s (the hub board's)" % PEN_SET)
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    have = [p[-1] for p, ni in tree("ProjectMap") if ni.get("type") in ("SectionItem", "ElevationItem")]
    det = {"linePenIndex": 25, "textPenIndex": 25, "storyHandleAppearance": "All", "useElementPens": True,
           "effectVectorShadow": False, "transparent": False}
    sd, ed, k = [], [], 0
    for bk, b in B.items():
        for nm, a, e, dp, _, _ in b["secs"]:
            k += 1
            if nm not in have:
                sd.append({"startCoordinate": {"x": a[0], "y": a[1]}, "endCoordinate": {"x": e[0], "y": e[1]}, "depth": dp,
                           "name": nm, "id": "N%d" % k, "floorIndex": 0, "details": dict(det, horizontalRange="Limited")})
        for nm, a, e, dp, _, _ in b["elevs"]:
            k += 1
            if nm not in have:
                ed.append({"startCoordinate": {"x": a[0], "y": a[1]}, "endCoordinate": {"x": e[0], "y": e[1]}, "depth": dp,
                           "name": nm, "id": "E%d" % k, "floorIndex": 0, "details": dict(det, horizontalRange="Limited")})
    if sd:
        t("CreateSections", {"sectionsData": sd})
    if ed:
        t("CreateElevations", {"elevationsData": ed})
    log("sections %d + elevations %d made (%d already there)" % (len(sd), len(ed), k - len(sd) - len(ed)))
    vm = tree("ViewMap")
    root = next(ni for p, ni in vm if ni.get("type") == "FolderItem" and len(p) == 2)
    st = jload(STATE_JSON, {})
    views = st.get("views", {})
    for p, ni in tree("ProjectMap"):
        ty, nm = ni.get("type"), ni.get("name")
        if not (ty == "StoryItem" or ty == "Axonometry3DItem" or (ty in ("SectionItem", "ElevationItem")
                                                                  and (nm or "").startswith("N6 "))):
            continue
        if nm in views:
            continue
        try:
            r = t("CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                   "parentNavigatorItemId": root["navigatorItemId"]})
        except Exception:
            r = api("API.CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                         "parentNavigatorItemId": root["navigatorItemId"]})
        views[nm] = r.get("createdNavigatorItemId") or r.get("navigatorItemId") or r
    log("board views: " + ", ".join(sorted(views)))
    vs = {"penSetName": PEN_SET, "drawingScale": SCALE, "modelViewOptions": "03 Building Plans",
          "layerCombination": "02 Drafting", "graphicOverrideCombination": "No Overrides"}
    items = [{"navigatorItemId": v, "viewSettings": vs} for v in views.values() if isinstance(v, dict) and v.get("guid")]
    r = t("SetViewSettings", {"navigatorItemIdsWithViewSettings": items})
    log("view settings 1:%d + %s on %d views: %s" % (SCALE, PEN_SET, len(items), json.dumps(r)[:200]))
    st["views"] = views
    jsave(STATE_JSON, st)


# ---------------- stage: figures ----------------
def pose(name, k):
    nm = (name or "").lower()
    for keys, codes in POSE:
        if any(w in nm for w in keys):
            return codes[k % len(codes)]
    return FIG_DEFAULT[k % len(FIG_DEFAULT)]


def stage_figures():
    d, B = plan_data()
    st = jload(STATE_JSON, {})
    views, old, made = st.get("views", {}), st.get("figures", {}), {}
    fh = d["floor_h"]
    for bk, b in B.items():
        for nm, a, e, dp, terr, _ in b["secs"] + b["elevs"]:
            v = find_view(views, nm)
            if not v:
                log("FLAG figures: view %s missing (run the views stage)" % nm)
                continue
            figs, k = [], 0
            if nm in [s[0] for s in b["secs"]]:
                L = math.hypot(e[0] - a[0], e[1] - a[1])
                for z in b["zones"]:
                    ins = [i for i in range(int(L / 0.5) + 1)
                           if pin(a[0] + (e[0] - a[0]) * i * 0.5 / L, a[1] + (e[1] - a[1]) * i * 0.5 / L, z["poly"])]
                    if len(ins) < 4:
                        continue
                    f = (ins[0] + ins[-1]) / 2.0 * 0.5 / L
                    p = (a[0] + (e[0] - a[0]) * f, a[1] + (e[1] - a[1]) * f)
                    figs.append((vx(p, a, e), z["fi"] * fh + b["zf"], pose(z["name"], k)))
                    k += 1
                if terr:
                    figs.append((vx(terr, a, e), b["zf"], pose("terrace", k)))
                    figs.append((vx(terr, a, e) + 1.4, b["zf"], pose("terrace", k + 1)))
            else:
                L = math.hypot(e[0] - a[0], e[1] - a[1])
                for i in range(1, int(L / 11.0)):
                    p = (a[0] + (e[0] - a[0]) * i * 11.0 / L, a[1] + (e[1] - a[1]) * i * 11.0 / L)
                    figs.append((vx(p, a, e), b["zf"], pose(("entrance", "terrace", "lab")[i % 3], i)))
            t("ChangeWindow", {"navigatorItemId": v})
            if old.get(nm):
                try:
                    t("DeleteElements", {"elements": [{"elementId": g} for g in old[nm]]})
                except Exception as ex:
                    log("old figures in %s not deleted: %s" % (nm, ex))
            objs = [{"libraryPartName": SIL[c // 100], "coordinates": {"x": round(x, 3), "y": round(z, 3), "z": 0.0},
                     "angle": 0.0, "parameters": [{"name": "iSymbolType", "value": c}]} for x, z, c in figs]
            if not objs:
                log("FLAG figures: none for %s" % nm)
                continue
            r = t("CreateObjects", {"objectsData": objs})
            made[nm] = [x_["elementId"] for x_ in r.get("elements", []) if isinstance(x_, dict) and x_.get("elementId")]
            log("figures: %s %d of %d" % (nm, len(made[nm]), len(objs)) + ("" if len(made[nm]) == len(objs) else "  FLAG"))
    st["figures"] = made
    jsave(STATE_JSON, st)


# ---------------- stage: roofs ----------------
def stage_roofs():
    """roof plan: every roof plane shows its outline + cover fill on the stories above its home story (hub board)"""
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 2})
    rf = t("GetElementsByType", {"elementType": "Roof"})["elements"]
    vis = {"showOnHome": True, "showAllAbove": True}
    solid = next(a["attributeId"] for a in t("GetAttributesByType", {"attributeType": "Line"})["attributes"]
                 if a["name"] == "Solid")
    full = dict(displayOption="AbstractAll", viewDepthLimitation="EntireElement", isAutoOnStoryVisibility=False,
                visibility=vis, fillVisibility=vis, aboveViewLinePen=47, aboveViewLineTypeId=solid)
    tries = [("flat", [dict(e, **full) for e in rf]),
             ("details", [{"elementId": e["elementId"], "details": full} for e in rf]),
             ("visibility only", [{"elementId": e["elementId"], "details": {"visibility": vis}} for e in rf])]
    for nm, data in tries:
        try:
            r = t("ModifyRoofs", {"roofsWithDetails": data})
        except Exception as ex:
            log("roof plan display, %s form refused: %s" % (nm, str(ex)[:160]))
            continue
        ok = sum(1 for x in r.get("executionResults", []) if x.get("success"))
        log("roof plan display (%s form): %d of %d roofs shown on the stories above" % (nm, ok, len(rf))
            + ("" if ok == len(rf) else "  FLAG"))
        return
    log("FLAG roof plan display: every ModifyRoofs form refused; the roof plan shows only roofs homed on the Roof story")


# ---------------- stage: layout ----------------
def board_items(d, b):
    """(view name, clip x0 x1 y0 y1 in view coordinates, title) in board order; axo = None"""
    x0, x1, y0, y1 = b["box"]
    fh = d["floor_h"]
    zlo, zhi = b["zf"] - 1.5, b["ztop"] + 1.5
    it = [("Ground floor", (x0, x1, y0, y1), u"GROUND FLOOR PLAN")]
    if b["f1box"]:
        it.append(("First floor", b["f1box"], u"FIRST FLOOR PLAN  +%.2f" % fh))
    it.append(("First floor", (x0, x1, y0, y1), u"ROOF PLAN"))
    it.append((None, None, u"AXONOMETRY   n.t.s."))
    se = []
    for nm, a, e, _, _, title in b["secs"] + b["elevs"]:
        xa, xb = sorted((vx(a, a, e), vx(e, a, e)))
        se.append((nm, (xa, xb, zlo, zhi), title))
    return it + sorted(se, key=lambda i_: -(i_[1][1] - i_[1][0]))   # widest first: fuller rows


def pack(items, sheet):
    """rows left to right, top down, aligned at the row top; returns [((item, h mm), left, bottom mm)], overflow mm"""
    k = 1000.0 / SCALE
    W = sheet[0] - 2 * MARGIN
    y = sheet[1] - MARGIN - TITLE_H                 # top of the current row
    out, row, rx, rh = [], [], 0.0, 0.0
    for itm in items:
        w, h = AXO_MM if itm[0] is None else ((itm[1][1] - itm[1][0]) * k, (itm[1][3] - itm[1][2]) * k)
        if row and rx + w > W:
            out += [(r_, L_, y - LABEL_H - r_[1]) for r_, L_ in row]
            y -= rh + LABEL_H + GAP
            row, rx, rh = [], 0.0, 0.0
        row.append(((itm, h), MARGIN + rx))
        rx += w + GAP
        rh = max(rh, h)
    if row:
        out += [(r_, L_, y - LABEL_H - r_[1]) for r_, L_ in row]
        y -= rh + LABEL_H + GAP
    return out, max(0.0, MARGIN + FOOT_H - y)


def axo_zoom(d, bk):
    """v7: zoom the 3D window to the roofs, walls and slabs of one building (side of x_split by the 3D box centre)"""
    els = []
    for ty in ("Roof", "Wall", "Slab"):
        els += t("GetElementsByType", {"elementType": ty})["elements"]
    r = t("Get3DBoundingBoxes", {"elements": els})
    pick = []
    for e, b_ in zip(els, r.get("boundingBoxes3D") or r.get("boundingBoxes") or []):
        q = b_ if isinstance(b_, dict) and "xMin" in b_ else next((v_ for v_ in (b_ or {}).values()
                                                                   if isinstance(v_, dict) and "xMin" in v_), None)
        if q and ((q["xMin"] + q["xMax"]) / 2.0 > d["x_split"]) == (bk == "public"):
            pick.append(e)
    t("ZoomToElements", {"elements": pick})
    return "%d of %d elements" % (len(pick), len(els))


def _xy_under(o, keys):
    """first {x, y} dict in a nested reply under a key whose name contains one of keys"""
    if isinstance(o, dict):
        for k, v in o.items():
            if any(q in k.lower() for q in keys) and isinstance(v, dict) and "x" in v and "y" in v:
                return float(v["x"]), float(v["y"])
        for v in o.values():
            r = _xy_under(v, keys)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = _xy_under(v, keys)
            if r:
                return r
    return None


def _box(o):
    """content box (x0, y0, x1, y1) from a GetDrawingContentBoxes item, whatever its key names"""
    if isinstance(o, dict):
        ks = dict((k.lower(), v) for k, v in o.items())
        for a, b, c, d in (("xmin", "ymin", "xmax", "ymax"), ("left", "bottom", "right", "top")):
            if all(isinstance(ks.get(q), (int, float)) for q in (a, b, c, d)):
                return ks[a], ks[b], ks[c], ks[d]
        lo = ks.get("min") or ks.get("mincoordinate") or ks.get("bottomleft")
        hi = ks.get("max") or ks.get("maxcoordinate") or ks.get("topright")
        if isinstance(lo, dict) and isinstance(hi, dict) and "x" in lo and "x" in hi:
            return lo["x"], lo["y"], hi["x"], hi["y"]
        for v in o.values():
            r = _box(v)
            if r:
                return r
    return None


def _make(lname, db, dd, pti):
    r = t("CreateDrawings", {"drawingsData": dd})
    ids = [e.get("elementId") if isinstance(e, dict) else None for e in r.get("elements", [])]
    ids += [None] * (len(dd) - len(ids))
    dr = [i for i in ids if i]
    if len(dr) != len(dd):
        log("FLAG %s: %d of %d drawings made: %s" % (lname, len(dr), len(dd), json.dumps(r)[:300]))
    if dr:
        t("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": i, "details": {"typeSpecificDetails": {
            "penTableUsageMode": "OwnPenTable", "penTableIndex": pti, "titleLibraryPartIndex": 0}}} for i in dr]})
        t("ChangeWindow", {"databaseId": db})
        t("UpdateDrawings", {"elements": [{"elementId": i} for i in dr]})
    return ids


def _positions(ids):
    out = []
    for i in ids:
        if not i:
            out.append(None)
            continue
        try:
            out.append(_xy_under(t("GetDetailsOfElements", {"elements": [{"elementId": i}]}), ("position", "pos")))
        except Exception as ex:
            log("drawing position not read: %s" % str(ex)[:160])
            out.append(None)
    return out


def place_drawings(lname, db, dd, is_plan, pti):
    """v4: make the drawings, read back where Archicad put each origin, make them again shifted by the difference
    (sections / elevations: centred on their content box when Tapir gives it); returns the final element ids"""
    want = [(e["position"]["x"], e["position"]["y"]) for e in dd]
    ids = _make(lname, db, dd, pti)
    try:
        rb = t("GetDrawingContentBoxes", {"elements": [{"elementId": i} for i in ids if i]})
        log("%s content boxes: %s" % (lname, json.dumps(rb)[:300]))
        bl = [_box(b_) for b_ in (rb.get("contentBoxes") or rb.get("boxes") or rb.get("drawings") or [])]
        bi = iter(bl)
        k = 1.0 / SCALE
        for n_, i in enumerate(ids):
            b_ = next(bi, None) if i else None
            if b_ and not is_plan[n_]:
                cl = dd[n_]["clipPolygon"]
                cx = (cl[0]["x"] + cl[1]["x"]) / 2.0
                want[n_] = (cx - (b_[0] + b_[2]) / 2.0 * k, want[n_][1])
    except Exception as ex:
        log("%s: GetDrawingContentBoxes not usable (%s): sections / elevations stay on the computed frame"
            % (lname, str(ex)[:160]))
    pos = _positions(ids)
    redo = []
    for n_, (i, p_) in enumerate(zip(ids, pos)):
        if not i:
            continue
        if p_ is None:
            log("FLAG %s %s: position not read back, left as sent" % (lname, dd[n_]["name"]))
            continue
        dx, dy = want[n_][0] - p_[0], want[n_][1] - p_[1]
        if abs(dx) > 0.0005 or abs(dy) > 0.0005:
            e = dict(dd[n_])
            e["position"] = {"x": e["position"]["x"] + dx, "y": e["position"]["y"] + dy}
            redo.append((n_, e))
    log("%s: %d of %d drawings off their wanted origin: made again shifted" % (lname, len(redo), sum(1 for i in ids if i)))
    if redo:
        t("ChangeWindow", {"databaseId": db})
        t("DeleteElements", {"elements": [{"elementId": ids[n_]} for n_, _e in redo]})
        new = _make(lname, db, [e for _n, e in redo], pti)
        for (n_, _e), g in zip(redo, new):
            ids[n_] = g
        for (n_, _e), p_ in zip(redo, _positions(new)):
            if p_ is None:
                continue
            r_ = math.hypot(want[n_][0] - p_[0], want[n_][1] - p_[1]) * 1000.0
            log("%s %s: origin residual %.1f mm" % (lname, dd[n_]["name"], r_) + ("  FLAG" if r_ > 2.0 else ""))
    return [i for i in ids if i]


def stage_layout():
    d, B = plan_data()
    st = jload(STATE_JSON, {})
    views = st.get("views", {})
    lays = st.get("layouts", {})
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [{"name": PEN_SET, "isActiveForLayout": True}]})
    pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
    for bk, lname, title, sub in BOARDS:
        b = B.get(bk)
        if not b:
            continue
        items = board_items(d, b)
        sheet = (A0[1], A0[0])                      # v4: landscape first, as the hub board
        placed, over = pack(items, sheet)
        if over > 0:
            p2, o2 = pack(items, A0)
            if o2 < over:
                sheet, placed, over = A0, p2, o2
        log("%s: A0 %s %dx%d mm%s" % (lname, "portrait" if sheet[0] < sheet[1] else "landscape", sheet[0], sheet[1],
                                       "" if over <= 0 else "  FLAG overflow %.0f mm at the bottom" % over))
        ly = lays.get(lname, {})
        found = [x for x in t("GetDatabases", {"types": ["Layout"]})["databases"] if x.get("name") == lname]
        if found and not ly.get("db"):
            ly = {"db": found[0]["databaseId"], "els": []}
        if ly.get("db") and ly.get("els"):
            t("ChangeWindow", {"databaseId": ly["db"]})
            t("DeleteElements", {"elements": [{"elementId": g} for g in ly["els"]]})
            ly["els"] = []
        if not ly.get("db"):
            ld = {"layoutName": lname, "masterLayoutName": u"Bergama A0 board", "paperWidth": sheet[0],
                  "paperHeight": sheet[1], "position": "last",
                  "layoutParameters": {"leftMargin": 10, "rightMargin": 10, "topMargin": 10, "bottomMargin": 10,
                                       "doNotIncludeInNumbering": True}}
            try:
                r = t("CreateLayout", {"layoutsData": [ld]})
            except Exception as ex:
                log("layout master 'Bergama A0 board' not usable (%s): default master" % ex)
                ld.pop("masterLayoutName")
                r = t("CreateLayout", {"layoutsData": [ld]})
            lay = (r.get("databases") or r.get("layouts") or [r])[0]
            ly = {"db": lay.get("databaseId"), "nav": lay.get("navigatorItemId"), "els": []}
            if not ly["db"]:
                raise RuntimeError("STOP: layout %s made but no databaseId returned" % lname)
        db = ly["db"]
        k = 0.001 / SCALE * 1000.0
        dd, tx, axo, kind = [], [], None, []
        for (itm, h), L, Bm in placed:
            vn, clip, ttl = itm
            tx.append({"coordinate": {"x": L / 1000.0, "y": (Bm + h + 2.0) / 1000.0, "z": 0},
                       "text": ttl + (u"   1/200" if vn else u""), "height": 3.5, "pen": 6,
                       "style": {"bold": True, "anchor": "LeftBottom"}})
            if vn is None:
                axo = (L, Bm)
                continue
            v = find_view(views, vn)
            if not v:
                log("FLAG layout %s: view %s missing" % (lname, vn))
                continue
            x0, x1, y0, y1 = clip
            Lm, Bmm = L / 1000.0, Bm / 1000.0
            w, hh = (x1 - x0) * k, (y1 - y0) * k
            dd.append({"navigatorItemId": v, "layoutDatabaseId": db, "name": ttl, "scale": 1.0, "angle": 0.0,
                       "position": {"x": Lm - x0 * k, "y": Bmm - y0 * k},
                       "clipPolygon": [{"x": Lm, "y": Bmm}, {"x": Lm + w, "y": Bmm}, {"x": Lm + w, "y": Bmm + hh},
                                       {"x": Lm, "y": Bmm + hh}]})
            kind.append(vn in ("Ground floor", "First floor", "Roof"))
        dr = place_drawings(lname, db, dd, kind, pti)
        ly["els"] += dr
        av = find_view(views, "Generic Axonometry")
        if axo and av:
            # v7: a real axonometry of this board's building, each step logged, none fatal
            for stp, fn in (("open the 3D view", lambda: t("ChangeWindow", {"navigatorItemId": av})),
                            ("isometric projection", lambda: t("Set3DProjectionSettings",
                                                               {"axonometry": {"projectionType": "Isometric", "azimuth": AXO_AZ}})),
                            ("rebuild", lambda: t("RebuildView", {"regenerate": True})),
                            ("zoom to the building", lambda: axo_zoom(d, bk)),
                            ("settings read back", lambda: json.dumps(t("Get3DProjectionSettings"))[:300])):
                try:
                    log("%s axonometry, %s: %s" % (lname, stp, str(fn())[:300]))
                except Exception as ex:
                    log("FLAG %s axonometry, %s refused: %s" % (lname, stp, str(ex)[:200]))
            Lm, Bmm = axo[0] / 1000.0, axo[1] / 1000.0
            aw, ah = AXO_MM[0] / 1000.0, AXO_MM[1] / 1000.0
            try:
                r = t("CreateDrawings", {"drawingsData": [{"navigatorItemId": av, "layoutDatabaseId": db,
                                                           "name": u"AXONOMETRY", "scale": 1.0, "angle": 0.0,
                                                           "position": {"x": Lm + aw / 2.0, "y": Bmm + ah / 2.0}}]})
                ai = [e.get("elementId") for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
                ly["els"] += ai
                log("%s axonometry drawing: %d placed (size as Archicad sets it; move / scale by hand if needed)"
                    % (lname, len(ai)) + ("" if ai else "  FLAG " + json.dumps(r)[:200]))
            except Exception as ex:
                log("FLAG %s axonometry drawing refused (%s): text placeholder" % (lname, str(ex)[:160]))
                tx.append({"coordinate": {"x": Lm + aw / 2.0, "y": Bmm + ah / 2.0, "z": 0},
                           "text": u"[ AXONOMETRY: Generic Axonometry view ]", "height": 5.0, "pen": 6,
                           "style": {"anchor": "MiddleMiddle"}})
        elif axo:
            log("FLAG %s: no Generic Axonometry view" % lname)
        H = sheet[1] / 1000.0
        tx += [{"coordinate": {"x": MARGIN / 1000.0, "y": H - 0.045, "z": 0}, "text": title, "height": 14.0, "pen": 6,
                "style": {"bold": True, "anchor": "LeftBottom"}},
               {"coordinate": {"x": MARGIN / 1000.0, "y": H - 0.063, "z": 0},
                "text": sub + u"  |  plans, sections, elevations 1/200  |  %s" % time.strftime("%d %b %Y"),
                "height": 5.0, "pen": 6, "style": {"anchor": "LeftBottom"}},
               {"coordinate": {"x": MARGIN / 1000.0, "y": 0.018, "z": 0}, "text": PEN_RULE, "height": 3.2, "pen": 6,
                "style": {"anchor": "LeftBottom"}},
               {"coordinate": {"x": MARGIN / 1000.0, "y": 0.008, "z": 0},
                "text": u"Figures in every room show its use. North: 50° anticlockwise from sheet up.",
                "height": 3.2, "pen": 6, "style": {"anchor": "LeftBottom"}}]
        # room key (v6): rooms too small for their framed label carry a number in the plan
        keys = sorted((z for z in d.get("zones", []) if z.get("no") and ((z["poly"][0]["x"] > d["x_split"]) == (bk == "public"))),
                      key=lambda z: z["no"])
        if keys:
            y_top = min(Bm for _, _, Bm in placed) / 1000.0 - 0.020     # v7: under the lowest drawing row
            per = max(5, int((y_top - 0.030) / 0.0045))
            tx.append({"coordinate": {"x": MARGIN / 1000.0, "y": y_top + 0.006, "z": 0}, "text": u"ROOM KEY   no.  room  (program code)  area",
                       "height": 3.5, "pen": 6, "style": {"bold": True, "anchor": "LeftBottom"}})
            for i_, z in enumerate(keys):
                tx.append({"coordinate": {"x": MARGIN / 1000.0 + 0.125 * (i_ // per), "y": y_top - 0.0045 * (i_ % per), "z": 0},
                           "text": u"%d   %s  (%s)  %.1f m2" % (z["no"], z["name"], z.get("code") or u"-", z.get("area", 0.0)),
                           "height": 3.0, "pen": 6, "style": {"anchor": "LeftBottom"}})
            log("%s room key: %d rooms" % (lname, len(keys)))
        t("ChangeWindow", {"databaseId": db})
        r = t("CreateTexts", {"textsData": tx, "databaseId": db})
        ly["els"] += [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        log("%s texts: %d" % (lname, len(tx)))
        t("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(CACHE, "n6_board_%s_preview.png" % bk),
                                       "entireDrawing": True})
        lays[lname] = ly
    st["layouts"] = lays
    jsave(STATE_JSON, st)


# ---------------- stage: pdf ----------------
def stage_pdf():
    st = jload(STATE_JSON, {})
    names = [b[1] for b in BOARDS]
    sets = [s.get("name") for s in t("GetPublisherSets").get("publisherSets", [])]
    ps = next((s for s in sets if "layout" in (s or "").lower()), sets[0])
    pub = []

    def walk(n):
        ni = n.get("navigatorItem", n)
        pub.append(ni)
        for c in ni.get("children", []) or []:
            walk(c)
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": "PublisherSets", "name": ps}})["navigatorTree"]["rootItem"])
    navs = [(st.get("layouts", {}).get(n) or {}).get("nav") or {} for n in names]
    sel = [ni["navigatorItemId"] for ni in pub if ni.get("name") in names or
           (ni.get("sourceNavigatorItemId") or {}).get("guid") in [v.get("guid") for v in navs if v]]
    if not sel:
        raise RuntimeError("STOP: layouts %s not in publisher set %r" % (names, ps))
    t0 = time.time() - 5.0
    r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT_DIR,
                                  "selectedNavigatorItemIds": [{"navigatorItemId": s} for s in sel]}, timeout=1800.0)
    log("published %r -> %s: %s" % (ps, OUT_DIR, json.dumps(r)[:300]))
    dst = os.path.join(OUT_DIR, "Bergama_N6_boards_A0.pdf")
    try:
        import fitz
        o = fitz.open()
        got = [p for p in r.get("writtenFiles", []) if p.lower().endswith(".pdf")]
        if not got:   # v4: the laptop's Archicad returns no writtenFiles: take the PDFs written during the publish
            for dp, _dn, fn in os.walk(OUT_DIR):
                got += [os.path.join(dp, f) for f in fn if f.lower().endswith(".pdf") and f != os.path.basename(dst)
                        and os.path.getmtime(os.path.join(dp, f)) >= t0]
            log("published PDFs found in %s: %s" % (OUT_DIR, ", ".join(os.path.basename(g) for g in got) or "none"))
        for fpdf in got:
            dd = fitz.open(fpdf)
            for i, p in enumerate(dd):
                if p.rect.width * p.rect.height > 7.0e6:          # A0 = 2384 x 3370 pt
                    o.insert_pdf(dd, from_page=i, to_page=i)
            dd.close()
        if len(o):
            o.save(dst)
            log("board PDF: %s (%d A0 pages)" % (dst, len(o)) + ("" if len(o) == 2 else "  FLAG expected 2"))
        else:
            log("FLAG no A0 page found in the published PDF")
        o.close()
    except ImportError:
        log("PyMuPDF missing: the boards are the A0 pages of the published PDF")


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    find_port()
    stg = [a for a in sys.argv[1:] if a in ("views", "figures", "roofs", "layout", "pdf")] or \
        ["views", "figures", "layout", "pdf"]
    log("Bergama N6 board %s  %s  stages %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S"), stg))
    pi = t("GetProjectInfo")
    pn = (pi.get("projectName") or pi.get("projectPath") or "").lower()
    if "bergama_n6_building" not in pn:
        raise RuntimeError("STOP: the open project is %r, not an N6 building file" % pn)
    try:
        t("SetDialogAutoClose", {"enabled": True})
    except Exception:
        pass
    for s in stg:
        globals()["stage_" + s]()
        t("SaveProject")
        log("saved after %s" % s)
    with open(os.path.join(LOG_DIR, "n6_board_%s_%s.txt" % (VERSION, time.strftime("%Y-%m-%d_%H%M"))), "w",
              encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
