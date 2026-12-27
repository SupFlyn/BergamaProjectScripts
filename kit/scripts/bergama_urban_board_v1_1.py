# -*- coding: utf-8 -*-
"""Bergama part B URBAN DESIGN boards B1 + B2 in Archicad 30 + Tapir, v1.1 (13 Dec 2026).

NEW IN v1.1 (Aras 13 Dec 03:37 UTC: "dont need a seperate file for that ... you can make that from the master file
directly"): runs on the MASTER itself (Bergama_AC_v2.20*.pln, after his relink check); the copy rule of v1 is gone.
Layouts, views, pen set and layout elements are added to the master; no model element is drawn or changed.

Aras 13 Dec 01:38 UTC: board for part B of the course presentation (his screenshot: "B1 MASTER PLAN 1:1000 285 x 59 cm",
"B2 SIX NODES 1:500 285 x 59 cm", "lower board directly below upper"), masterplan from the latest Archicad model,
Archicad perspectives + close-ups like page 7 of Arch4410_panel2_Group6_Presentation.pdf; 01:42 UTC "it has to have
sections too i said leave the boxes for them" = each node keeps two EMPTY labelled section boxes; 01:45 UTC "n3 n4
slided"; N6 cuts through the N6 building (wireframe v5 /mnt/project-files/urban_board_B_2026-12-13/); 01:49 UTC
"can you do the board in desktop start".

Run on the master Downloads\\Bergama\\archicad\\Bergama_AC_v2.20*.pln (hotlinks proposal, context,
canopies, N6, hub, Begum). Nothing is drawn into the model: boxes, labels, legend, scale bars and
north arrow are layout elements; plans are drawings of the floor plan; 3D views are saved 3D window pictures.
  py -3 bergama_urban_board_v1.py [views] [shots] [layout] [pdf] [--port N]   (no stage = all)
  views  - pen set, plan view 1:1000 (B1) + plan view 1:500 (B2), 3D view
  shots  - per node: eye-level perspective + aerial close-up perspective (Set3DProjectionSettings), saved as PNG
  layout - two layouts "URB-B1 master plan" + "URB-B2 six nodes", 2850 x 590 mm each (1:2 = 1425 x 295 mm at half
           scale if Archicad refuses the size: FLAG, print at 200 %)
  pdf    - publish both -> Downloads\\Bergama\\output\\urban_board\\
Log: Downloads\\Bergama\\logs\\urban_board_<time>.txt
"""
import glob, json, math, os, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT_DIR = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board")
LOG_DIR = os.path.join(ROOT, "logs")
TAG = "urban_board"
PEN_SET = u"14 Bergama board urban"
LAYOUTS = (u"URB-B1 master plan", u"URB-B2 six nodes")
SHEET = (2850.0, 590.0)                     # mm, his screenshot "285 x 59 cm" each
RED = {"red": 0.545, "green": 0.176, "blue": 0.176}     # 8B2D2D: node boxes
OLV = {"red": 0.439, "green": 0.459, "blue": 0.298}     # 70754C: section locations
DK = {"red": 0.110, "green": 0.204, "blue": 0.227}      # titles
PEN_NODE, PEN_SEC, PEN_TXT = 25, 26, 6

# survey m; copy of kit/Data/section_lines.json v11 (lines v10 + N6-A through the N6 lab middle, wireframe v5)
LINES = {"N1-A": [[29923.83, 32728.31], [29503.61, 32405.93]], "N1-B": [[29919.23, 32411.33], [29672.32, 32733.16]],
         "N2-A": [[29889.54, 32402.75], [29807.47, 32159.63]], "N2-B": [[30118.07, 32235.92], [29814.26, 32338.47]],
         "N3-A": [[30195.07, 32105.59], [29978.4, 31962.48]], "N3-B": [[30159.63, 31964.67], [30060.2, 32115.21]],
         "N4-A": [[30306.31, 32046.22], [30049.45, 31867.09]], "N4-B": [[30250.01, 31830.91], [30157.8, 31963.13]],
         "N5-A": [[30686.38, 31573.48], [30430.8, 31282.53]], "N5-B": [[30428.64, 31586.21], [30679.74, 31281.26]],
         "N6-A": [[31153.49, 31221.62], [30797.75, 30922.16]], "N6-B": [[30996.76, 31184.95], [31261.3, 30890.86]]}
# node: name, box centre (survey m), box width along the river (m); box depth NODE_D. N3 / N4 slid 46 m apart along
# the river (Aras "n3 n4 slided"); N6 centred between the lab and the public body, 345 m wide to hold both.
NODES = [("N1", u"Neighbourhoods (Upper + Lower)", (29758.86, 32552.97), 207.0, 0.0),
         ("N2", u"Cultural Heritage", (29862.36, 32322.23), 207.0, 0.0),
         ("N3", u"Bazaar", (30105.59, 32046.49), 207.0, -46.0),
         ("N4", u"Archaeological Site", (30167.41, 31949.35), 207.0, 46.0),
         ("N5", u"Settled Housing", (30597.88, 31346.36), 207.0, 0.0),
         ("N6", u"Industrial Area", (31121.79, 31030.24), 345.0, 0.0)]
NODE_D = 100.0
SEC_HW = 4.0            # m, half width of a section location box
B1_SCALE, B2_SCALE = 1000, 500
M1 = 12.0               # B1 margin, mm (plan full bleed inside it)
M2, G2 = 20.0, 10.0     # B2 margins / gutters, mm
B2_ROWS = {"name": 535.0, "plan": (328.0, 528.0), "secA": (238.0, 318.0), "secB": (148.0, 228.0), "shot": (20.0, 138.0)}
EYE_H, EYE_BACK, CONE = 1.6, 70.0, 60.0          # eye level m over the ground, camera this far back along the river, view cone deg
AIR_H, AIR_BACK, AIR_CONE = 110.0, 160.0, 45.0   # aerial close-up: camera height over the ground, back across the river
LOG = []
K = [1.0]               # 0.5 when the layout is made at half size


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


# ---------------- geometry ----------------
def origin():
    """Archicad = survey - origin, read live from the master's link record (AcBuild master_links.json)"""
    for p in (os.path.join(ROOT, "cached", "linked_buildings", "master_links.json"),
              os.path.join(ROOT, "cached", "linked_buildings", "master_links.json")):
        if os.path.exists(p):
            o = json.load(open(p, encoding="utf-8")).get("origin")
            if o:
                log("origin %s from %s" % (o, p))
                return tuple(o)
    log("FLAG master_links.json not found: origin 30300, 31800 (AcBuild default)")
    return (30300.0, 31800.0)


def strip_axis():
    """unit vector along the river (N1 -> N6) with the narrowest spread of the section lines; v = left normal"""
    pts = [p for l in LINES.values() for p in l]
    best = None
    for a in range(180):
        r = math.radians(a)
        c, s = math.cos(r), math.sin(r)
        w = [-x * s + y * c for x, y in pts]
        if best is None or max(w) - min(w) < best[0]:
            best = (max(w) - min(w), (c, s))
    u = best[1]
    p1, p6 = NODES[0][2], NODES[5][2]
    if (p6[0] - p1[0]) * u[0] + (p6[1] - p1[1]) * u[1] < 0:
        u = (-u[0], -u[1])
    log("strip axis %.1f deg, section lines %.0f m across" % (math.degrees(math.atan2(u[1], u[0])), best[0]))
    return u, (-u[1], u[0])


def geo():
    O = origin()
    u, v = strip_axis()
    M = lambda p: (p[0] - O[0], p[1] - O[1])
    nodes = []
    for k, nm, c, w, sh in NODES:
        cc = (c[0] + u[0] * sh, c[1] + u[1] * sh)
        nodes.append({"k": k, "name": nm, "pin": M(c), "c": M(cc), "w": w})
    lines = dict((k, [M(a), M(b)]) for k, (a, b) in LINES.items())
    return {"u": u, "v": v, "ang": -math.atan2(u[1], u[0]), "nodes": nodes, "lines": lines, "origin": O}


# ---------------- pens ----------------
def pen_widths():
    P = []
    for i in (21, 22, 27, 28, 29, 31, 32, 33, 36):
        P.append({"index": i, "width": 0.35})
    for i in (7, 8):
        P.append({"index": i, "width": 0.25})
    for i in range(41, 58):
        P.append({"index": i, "width": 0.18})
    for i in (1, 2, 3, 9, 10, 11, 12, 13, 81, 82, 86, 87, 88, 89, 90, 91, 92, 93, 96):
        P.append({"index": i, "width": 0.10})
    for i in (4, 24, 44, 64, 84, 104, 14, 34, 54, 74, 94, 114, 83):
        P.append({"index": i, "width": 0.07, "color": {"red": 0.55, "green": 0.55, "blue": 0.55}})
    P.append({"index": PEN_NODE, "width": 0.70, "color": RED})
    P.append({"index": PEN_SEC, "width": 0.35, "color": OLV})
    P.append({"index": PEN_TXT, "width": 0.18, "color": DK})
    return P


# ---------------- stage: views ----------------
def stage_views():
    pts = dict((a["name"], a) for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"])
    src = pts.get(u"11 Grayscale ◩")
    pd = {"name": PEN_SET, "pens": pen_widths()}
    if src:
        pd["sourceAttributeId"] = {"attributeId": src["attributeId"]}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [pd]})
    log("pen set: %s" % PEN_SET)
    vm = tree("ViewMap")
    root = next(ni for p, ni in vm if ni.get("type") == "FolderItem" and len(p) == 2)
    pm = tree("ProjectMap")
    vf = sf("views")
    views = json.load(open(vf)) if os.path.exists(vf) else {}
    story0 = next(ni for p, ni in pm if ni.get("type") == "StoryItem")
    axo = next((ni for p, ni in pm if ni.get("type") in ("Perspective3DItem", "Axonometry3DItem")), None)
    want = [(u"Urban plan 1000", story0), (u"Urban plan 500", story0)] + ([(u"Urban 3D", axo)] if axo else [])
    if not axo:
        log("FLAG no 3D item in the Project Map: no shots")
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
    items = [{"navigatorItemId": views[nm], "viewSettings": {"penSetName": PEN_SET, "drawingScale": sc}}
             for nm, sc in ((u"Urban plan 1000", int(B1_SCALE / K[0])), (u"Urban plan 500", int(B2_SCALE / K[0])))]
    t("SetViewSettings", {"navigatorItemIdsWithViewSettings": items})
    log("views: %s" % ", ".join(sorted(views)))
    json.dump(views, open(vf, "w"))


# ---------------- stage: shots ----------------
def ground_z(meshes, x, y):
    """ground at (x, y): median top of the meshes / slabs whose plan box holds the point (model z)"""
    zs = sorted(b["zMax"] for b in meshes if b["xMin"] <= x <= b["xMax"] and b["yMin"] <= y <= b["yMax"])
    return zs[len(zs) // 2] if zs else None


def stage_shots():
    views = json.load(open(sf("views")))
    if u"Urban 3D" not in views:
        log("FLAG no 3D view: shots skipped")
        return
    g = geo()
    u, v = g["u"], g["v"]
    boxes = []
    for ty in ("Mesh", "Slab"):
        ids = t("GetElementsByType", {"elementType": ty}).get("elements", [])
        for i in range(0, len(ids), 500):
            r = t("Get3DBoundingBoxes", {"elements": ids[i:i + 500]})
            boxes += [b.get("boundingBox3D") for b in r.get("boundingBoxes3D", []) if isinstance(b, dict) and b.get("boundingBox3D")]
    log("ground boxes: %d meshes + slabs" % len(boxes))
    t("ChangeWindow", {"navigatorItemId": views[u"Urban 3D"]})
    try:
        t("ShowAllIn3D")
    except Exception:
        pass
    base = t("Get3DProjectionSettings")
    sun = (base.get("perspective") or {}).get("sun")
    os.makedirs(OUT_DIR, exist_ok=True)
    shots = {}
    for n in g["nodes"]:
        c = n["c"]
        gz = ground_z(boxes, c[0], c[1])
        if gz is None:
            log("FLAG %s: no ground under the box centre: shots skipped" % n["k"])
            continue
        for kind, cam, h, cone in (("eye", (c[0] - u[0] * EYE_BACK, c[1] - u[1] * EYE_BACK), EYE_H, CONE),
                                   ("air", (c[0] - v[0] * AIR_BACK, c[1] - v[1] * AIR_BACK), AIR_H, AIR_CONE)):
            cz = ground_z(boxes, cam[0], cam[1])
            cz = gz if cz is None else cz
            tz = gz + (EYE_H if kind == "eye" else 0.0)
            pp = {"cameraPosition": {"x": cam[0], "y": cam[1], "z": cz + h}, "targetPosition": {"x": c[0], "y": c[1], "z": tz},
                  "distance": math.hypot(c[0] - cam[0], c[1] - cam[1]), "azimuth": math.degrees(math.atan2(cam[1] - c[1], cam[0] - c[0])),
                  "viewCone": cone, "rollAngle": 0.0, "isTwoPointPersp": kind == "eye"}
            if sun:
                pp["sun"] = sun
            try:
                t("Set3DProjectionSettings", {"perspective": pp})
                t("RebuildView")
                png = os.path.join(OUT_DIR, "%s_%s_%s.png" % (PROJ[0], n["k"], kind))
                t("SaveCurrentWindowAsImage", {"imageFilePath": png})
                shots["%s_%s" % (n["k"], kind)] = png
                log("shot %s %s: camera %.0f,%.0f z %.1f -> target z %.1f" % (n["k"], kind, cam[0], cam[1], cz + h, tz))
            except Exception as ex:
                log("FLAG shot %s %s: %s" % (n["k"], kind, str(ex)[:200]))
    json.dump(shots, open(sf("shots"), "w"))


# ---------------- stage: layout ----------------
def _png_size(png):
    with open(png, "rb") as f:
        hd = f.read(24)
    return int.from_bytes(hd[16:20], "big"), int.from_bytes(hd[20:24], "big")


def make_layout(name, st):
    found = [d for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name") == name]
    if found:
        db = found[0]["databaseId"]
        t("ChangeWindow", {"databaseId": db})
        if st.get(name, {}).get("els"):
            try:
                t("DeleteElements", {"elements": [{"elementId": g} for g in st[name]["els"]]})
            except Exception as ex:
                log("old elements on %s not deleted: %s" % (name, ex))
        st[name] = {"db": db, "nav": st.get(name, {}).get("nav"), "els": []}
        return
    for k in (1.0, 0.5):
        ld = {"layoutName": name, "paperWidth": SHEET[0] * k, "paperHeight": SHEET[1] * k, "position": "last",
              "layoutParameters": {"leftMargin": 0, "rightMargin": 0, "topMargin": 0, "bottomMargin": 0,
                                   "doNotIncludeInNumbering": True}}
        try:
            r = t("CreateLayout", {"layoutsData": [ld]})
        except Exception as ex:
            log("FLAG layout %s at %.0f x %.0f mm refused: %s" % (name, SHEET[0] * k, SHEET[1] * k, str(ex)[:150]))
            continue
        lay = (r.get("databases") or r.get("layouts") or [r])[0]
        if not lay.get("databaseId"):
            raise RuntimeError("STOP: layout made but no databaseId returned: %s" % json.dumps(r)[:200])
        if k != K[0]:
            if name != LAYOUTS[0]:
                raise RuntimeError("STOP: B1 and B2 got different sizes")
            K[0] = k
            log("FLAG layouts at HALF size (1:2): print at 200 %%; plans placed at 1:%d / 1:%d" % (B1_SCALE / k, B2_SCALE / k))
        st[name] = {"db": lay["databaseId"], "nav": lay.get("navigatorItemId"), "els": []}
        log("layout %s %.0f x %.0f mm" % (name, SHEET[0] * k, SHEET[1] * k))
        return
    raise RuntimeError("STOP: layout %s refused at full and half size" % name)


def clip_seg(a, b, L, B, R, T):
    """Liang-Barsky: part of segment a-b inside the box, or None"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - L), (dx, R - a[0]), (-dy, a[1] - B), (dy, T - a[1])):
        if p == 0:
            if q < 0:
                return None
            continue
        r = q / p
        if p < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return None
    return (a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1)


def stage_layout():
    g = geo()
    views = json.load(open(sf("views")))
    shots = json.load(open(sf("shots"))) if os.path.exists(sf("shots")) else {}
    fp = sf("layout")
    st = json.load(open(fp)) if os.path.exists(fp) else {}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [{"name": PEN_SET, "isActiveForLayout": True}]})
    for nm in LAYOUTS:
        make_layout(nm, st)
    if K[0] != 1.0:
        t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [
            {"navigatorItemId": views[u"Urban plan 1000"], "viewSettings": {"penSetName": PEN_SET, "drawingScale": int(B1_SCALE / K[0])}},
            {"navigatorItemId": views[u"Urban plan 500"], "viewSettings": {"penSetName": PEN_SET, "drawingScale": int(B2_SCALE / K[0])}}]})
    k_ = K[0]
    mm = lambda x: x * k_ / 1000.0         # sheet mm (full size) -> layout m
    ang = g["ang"]
    ca, sa = math.cos(ang), math.sin(ang)
    rot = lambda p: (ca * p[0] - sa * p[1], sa * p[0] + ca * p[1])

    def mapper(scale, centre, L, B, R, T):
        """model point -> layout m for a drawing centred on model point centre in box L, B, R, T (sheet mm)"""
        kk = k_ / scale
        mx, my = mm((L + R) / 2.0), mm((B + T) / 2.0)
        rc = rot(centre)
        return lambda p: (mx + (rot(p)[0] - rc[0]) * kk, my + (rot(p)[1] - rc[1]) * kk)

    def drawing(db, nm, scale, centre, L, B, R, T):
        f = mapper(scale, centre, L, B, R, T)
        o = f((0.0, 0.0))
        return {"navigatorItemId": views[nm], "layoutDatabaseId": db, "name": nm, "scale": 1.0, "angle": ang,
                "position": {"x": o[0], "y": o[1]},
                "clipPolygon": [{"x": mm(L), "y": mm(B)}, {"x": mm(R), "y": mm(B)}, {"x": mm(R), "y": mm(T)}, {"x": mm(L), "y": mm(T)}]}

    def rect_m(f, c, w, d):
        """model rectangle w (along the river) x d centred on c -> layout ring"""
        u, v = g["u"], g["v"]
        return [f((c[0] + u[0] * a * w / 2 + v[0] * b * d / 2, c[1] + u[1] * a * w / 2 + v[1] * b * d / 2))
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]

    def sec_ring(f, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        n_ = (-dy / ln * SEC_HW, dx / ln * SEC_HW)
        return [f(p) for p in ((a[0] + n_[0], a[1] + n_[1]), (b[0] + n_[0], b[1] + n_[1]),
                               (b[0] - n_[0], b[1] - n_[1]), (a[0] - n_[0], a[1] - n_[1]), (a[0] + n_[0], a[1] + n_[1]))]

    def put(name, dd, polys, texts, pics):
        db = st[name]["db"]
        t("ChangeWindow", {"databaseId": db})
        if dd:
            r = t("CreateDrawings", {"drawingsData": dd})
            ids = [e.get("elementId") for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
            st[name]["els"] += ids
            log("%s: drawings %d of %d" % (name, len(ids), len(dd)) + ("" if len(ids) == len(dd) else "  FLAG " + json.dumps(r)[:300]))
            pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
            t("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": i, "details": {"typeSpecificDetails": {
                "penTableUsageMode": "OwnPenTable", "penTableIndex": pti, "titleLibraryPartIndex": 0}}} for i in ids]})
            t("ChangeWindow", {"databaseId": db})
            t("UpdateDrawings", {"elements": [{"elementId": i} for i in ids]})
        if pics:
            r = t("CreatePictures", {"databaseId": db, "picturesData": pics})
            ids = [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
            st[name]["els"] += ids
            log("%s: pictures %d of %d" % (name, len(ids), len(pics)) + ("" if len(ids) == len(pics) else "  FLAG"))
        t("ChangeWindow", {"databaseId": db})
        if polys:
            pl = [{"coordinates": [{"x": x, "y": y} for x, y in ring], "linePenIndex": pen} for ring, pen in polys]
            r = t("CreatePolylines", {"polylinesData": pl})
            ids = [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
            st[name]["els"] += ids
            log("%s: lines %d of %d" % (name, len(ids), len(pl)) + ("" if len(ids) == len(pl) else "  FLAG layout lines"))
        if texts:
            tx = [{"coordinate": {"x": x, "y": y, "z": 0}, "text": s, "height": h * k_, "pen": pen,
                   "style": {"bold": bold, "anchor": "LeftBottom"}} for x, y, s, h, bold, pen in texts]
            r = t("CreateTexts", {"textsData": tx, "databaseId": db})
            ids = [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
            st[name]["els"] += ids
            log("%s: texts %d of %d" % (name, len(ids), len(tx)))

    # ---- B1: master plan 1:1000, full bleed, node boxes + section location boxes ----
    allp = [p for l in g["lines"].values() for p in l]
    ru = [rot(p) for p in allp]
    cu = ((min(p[0] for p in ru) + max(p[0] for p in ru)) / 2.0, (min(p[1] for p in ru) + max(p[1] for p in ru)) / 2.0)
    cen = (ca * cu[0] + sa * cu[1], -sa * cu[0] + ca * cu[1])           # back to model
    cen = (cen[0] + g["u"][0] * 60.0, cen[1] + g["u"][1] * 60.0)        # plan 60 mm left: legend room on the right
    L, B, R, T = M1, M1, SHEET[0] - M1, SHEET[1] - M1
    f1 = mapper(B1_SCALE, cen, L, B, R, T)
    dd = [drawing(st[LAYOUTS[0]]["db"], u"Urban plan 1000", B1_SCALE, cen, L, B, R, T)]
    polys, texts = [], []
    for n in g["nodes"]:
        ring = rect_m(f1, n["c"], n["w"], NODE_D)
        polys.append((ring, PEN_NODE))
        texts.append((ring[3][0] + mm(2), ring[3][1] - mm(9), n["k"], 7.0, True, PEN_NODE))
    for k, (a, b) in g["lines"].items():
        polys.append((sec_ring(f1, a, b), PEN_SEC))
        e = f1(b)
        texts.append((e[0] + mm(2), e[1] - mm(1.5), k, 3.5, False, PEN_SEC))
    texts += [(mm(L + 10), mm(T - 16), u"B1  •  MASTER PLAN  /  1:1000", 9.0, True, PEN_TXT),
              (mm(L + 10), mm(T - 24), u"Bergama, Selinos riverfront  |  %s" % PROJ[0], 3.5, False, PEN_TXT)]
    lx, ly = R - 240.0, B + 20.0                                           # legend, bottom right
    polys += [([(mm(lx), mm(ly + 150)), (mm(lx + 20), mm(ly + 150)), (mm(lx + 20), mm(ly + 160)), (mm(lx), mm(ly + 160)), (mm(lx), mm(ly + 150))], PEN_NODE),
              ([(mm(lx), mm(ly + 125)), (mm(lx + 20), mm(ly + 125)), (mm(lx + 20), mm(ly + 129)), (mm(lx), mm(ly + 129)), (mm(lx), mm(ly + 125))], PEN_SEC)]
    texts += [(mm(lx), mm(ly + 172), u"LEGEND", 4.5, True, PEN_TXT),
              (mm(lx + 26), mm(ly + 151), u"node N1-N6 = B2 close-up 1:500", 3.5, False, PEN_TXT),
              (mm(lx + 26), mm(ly + 124), u"section location N?-A / N?-B (drawn on B2)", 3.5, False, PEN_TXT)]
    texts += [(mm(lx), mm(ly + 100 - 7 * i), u"%s  %s" % (n["k"], n["name"]), 3.0, False, PEN_TXT) for i, n in enumerate(g["nodes"])]

    def scalebar(x0, y0, scale, step, n_):
        ps, ts = [], []
        for i in range(n_):
            a_, b_ = x0 + i * step * 1000.0 / scale, x0 + (i + 1) * step * 1000.0 / scale
            ps.append(([(mm(a_), mm(y0)), (mm(b_), mm(y0)), (mm(b_), mm(y0 + 2)), (mm(a_), mm(y0 + 2)), (mm(a_), mm(y0))], PEN_TXT))
        for i in range(n_ + 1):
            ts.append((mm(x0 + i * step * 1000.0 / scale - 1), mm(y0 + 4), u"%d" % (i * step), 2.5, False, PEN_TXT))
        ts.append((mm(x0 + n_ * step * 1000.0 / scale + 4), mm(y0), u"m  1:%d" % scale, 2.5, False, PEN_TXT))
        return ps, ts

    def north(cx, cy, r):
        nd = rot((0.0, 1.0))                                               # model north on the sheet
        tip = (cx + nd[0] * r, cy + nd[1] * r)
        tail = (cx - nd[0] * r, cy - nd[1] * r)
        side = (-nd[1] * r * 0.35, nd[0] * r * 0.35)
        ring = [tip, (tail[0] + side[0], tail[1] + side[1]), (cx, cy), (tail[0] - side[0], tail[1] - side[1]), tip]
        return [([(mm(x), mm(y)) for x, y in ring], PEN_TXT)], [(mm(tip[0] + nd[0] * 4 - 1.5), mm(tip[1] + nd[1] * 4 - 1.5), u"N", 4.0, True, PEN_TXT)]
    ps, ts = scalebar(lx - 290.0, B + 30.0, B1_SCALE, 50, 4)
    polys += ps
    texts += ts
    ps, ts = north(lx - 40.0, B + 60.0, 18.0)
    polys += ps
    texts += ts
    put(LAYOUTS[0], dd, polys, texts, [])
    log("B1: %d node boxes, %d section location boxes" % (len(g["nodes"]), len(g["lines"])))

    # ---- B2: six nodes 1:500: plan close-up, two empty section boxes, eye-level + aerial 3D ----
    dd, polys, texts, pics = [], [], [], []
    db2 = st[LAYOUTS[1]]["db"]
    texts.append((mm(M2), mm(SHEET[1] - M2 - 12), u"B2  •  SIX NODES  /  1:500", 9.0, True, PEN_TXT))
    x = M2
    for n in g["nodes"]:
        cw = n["w"] * 1000.0 / B2_SCALE
        pb, pt = B2_ROWS["plan"]
        L, R = x, x + cw
        dd.append(drawing(db2, u"Urban plan 500", B2_SCALE, n["c"], L, pb, R, pt))
        f2 = mapper(B2_SCALE, n["c"], L, pb, R, pt)
        polys.append(([(mm(L), mm(pb)), (mm(R), mm(pb)), (mm(R), mm(pt)), (mm(L), mm(pt)), (mm(L), mm(pb))], PEN_NODE))
        for k in (n["k"] + "-A", n["k"] + "-B"):
            a, b = g["lines"][k]
            cl = clip_seg(f2(a), f2(b), mm(L), mm(pb), mm(R), mm(pt))
            if cl:
                polys.append(([cl[0], cl[1]], PEN_SEC))
                texts.append((cl[1][0] + mm(1.5), cl[1][1] + mm(1), k, 3.0, False, PEN_SEC))
            else:
                log("FLAG %s does not cross the %s close-up" % (k, n["k"]))
        texts.append((mm(L), mm(B2_ROWS["name"]), u"%s  %s" % (n["k"], n["name"]), 5.0, True, PEN_NODE))
        for row, k in (("secA", n["k"] + "-A"), ("secB", n["k"] + "-B")):
            b0, b1 = B2_ROWS[row]
            polys.append(([(mm(L), mm(b0)), (mm(R), mm(b0)), (mm(R), mm(b1)), (mm(L), mm(b1)), (mm(L), mm(b0))], PEN_SEC))
            texts.append((mm(L + 3), mm(b1 - 7), u"SECTION %s  1:500" % k, 3.5, True, PEN_SEC))
        s0, s1 = B2_ROWS["shot"]
        hw = (cw - G2) / 2.0
        for i, (kind, cap) in enumerate((("eye", u"eye level"), ("air", u"close-up from above"))):
            png = shots.get("%s_%s" % (n["k"], kind))
            bl, br = L + i * (hw + G2), L + i * (hw + G2) + hw
            texts.append((mm(bl), mm(s1 + 1.5), u"%s %s" % (n["k"], cap), 3.0, False, PEN_TXT))
            if png and os.path.exists(png):
                iw, ih = _png_size(png)
                w = min(hw, (s1 - s0) * iw / float(ih))
                pics.append({"path": png, "name": "%s_%s" % (n["k"], kind), "position": {"x": mm((bl + br) / 2), "y": mm((s0 + s1) / 2)},
                             "anchorPoint": "Center", "width": mm(w)})
            else:
                log("FLAG %s %s: no shot, box left empty" % (n["k"], kind))
                polys.append(([(mm(bl), mm(s0)), (mm(br), mm(s0)), (mm(br), mm(s1)), (mm(bl), mm(s1)), (mm(bl), mm(s0))], PEN_TXT))
        x = R + G2
    if x - G2 > SHEET[0] - M2 + 0.5:
        log("FLAG B2 columns run %.0f mm past the right margin" % (x - G2 - SHEET[0] + M2))
    ps, ts = scalebar(SHEET[0] - M2 - 140.0, SHEET[1] - M2 - 12, B2_SCALE, 10, 5)
    polys += ps
    texts += ts
    ps, ts = north(SHEET[0] - M2 - 170.0, SHEET[1] - M2 - 6, 8.0)
    polys += ps
    texts += ts
    put(LAYOUTS[1], dd, polys, texts, pics)
    json.dump(st, open(fp, "w"))
    for nm in LAYOUTS:
        t("ChangeWindow", {"databaseId": st[nm]["db"]})
        t("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(OUT_DIR, "%s_%s_preview.png" % (PROJ[0], nm.split()[0])), "entireDrawing": True})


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
    sel = []
    for nm in LAYOUTS:
        hit = [ni["navigatorItemId"] for ni in pub if ni.get("name") == nm or
               (ni.get("sourceNavigatorItemId") or {}).get("guid") == ((st.get(nm) or {}).get("nav") or {}).get("guid")]
        if hit:
            sel.append({"navigatorItemId": hit[0]})
        else:
            log("FLAG layout %s not in publisher set %r" % (nm, ps))
    if not sel:
        raise RuntimeError("STOP: no board layout in publisher set %r" % ps)
    os.makedirs(OUT_DIR, exist_ok=True)
    r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT_DIR, "selectedNavigatorItemIds": sel}, timeout=1800.0)
    log("published %r -> %s: %s" % (ps, OUT_DIR, json.dumps(r)[:300]))


STAGES = ("views", "shots", "layout", "pdf")


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    find_port()
    st = [a for a in sys.argv[1:] if a in STAGES] or list(STAGES)
    log("Bergama urban board v1.1  %s  stages %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), st))
    nm = t("GetProjectInfo").get("projectName") or ""
    low = nm.lower()
    if "bergama_ac" not in low or any(s_ in low for s_ in ("_proposal", "_context", "_canopies", "canopy_sample")):
        raise RuntimeError("STOP: the open project is %r, not the Bergama_AC master" % nm)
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
        with open(os.path.join(LOG_DIR, "urban_board_%s.txt" % time.strftime("%Y-%m-%d_%H%M")), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
