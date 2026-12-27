# -*- coding: utf-8 -*-
"""Bergama site canopies: "how they are made" RULE board, A2 landscape, Archicad 30 + Tapir, v1.6 (14 Dec 2026).

NEW IN v1.6 (Aras 14 Dec 04:00 UTC: "lift the camera up and tilt it down"): hero camera 32 deg up (was 10). Texts: the v1.5 PDF
shows Archicad ignores the anchor and hangs every text from its top-left point, so v1.5's centring is undone; texts are sent
with y raised by 1.23 x height (baseline lands on y) and centred texts moved left by half their estimated width.

NEW IN v1.5 (Aras 14 Dec 02:46 UTC: "too far away", "too much wasted space for just showing the greenary"): hero camera
close on the canopy element nearest the middle, about 24 m across, view cone 40; every text sent as its middle (texts came out centred on their left point,
title and strip heading cut at the left edge).

NEW IN v1.4 (Aras 14 Dec 01:30 UTC: "in the top left model the height differences cant be read clearly"): hero camera
10 deg up (was 20), 15 deg off square to the canopy's long side (was 35), view cone 45.

NEW IN v1.3 (Aras 14 Dec 01:27 UTC (01:27-01:28 UTC) on v1.2: example outline of rectangles, not a pentagon; one camera rule
and the flattest panel of each type for the Solid / Glazed / Sliced pictures; hero "too vertical to understand what the canopy is, we need terrain info
... it is too white ... our seperate functions on the canopy cannot be read"): no white model (the 3D style's own colours,
so solid / glass / slats read apart); the hero comes from a copy of the canopy sample file (one canopy + its ground
tiles), camera 20 deg up, two-point perspective. Steps: copy (now also copies the sample), open the sample copy in a
second Archicad and run "hero --port N"; then on the board copy "layout pdf --port M" (or all stages).

NEW IN v1.2 (board check of the v1.1 PDF): new layout CAN-03 on its own blank master (CAN-02 carried the template's
title block and frame over the board), text pen 1 (pen 6 printed blue), title lowered, captions clear of the pictures,
no placeholder text under a made picture, 3D pictures trimmed to their content in the PDF, beam total when widths are
unreadable, rain normal printed as 619.6 mm.

NEW IN v1.1 (laptop run of v1, 14 Dec: panel pictures were placeholders: beam directions not read, and canopy 12 has no
glass X next to a solid D): beam coordinates are searched anywhere in the details; the grid angle falls back on the tree
positions; the three panels come from any module of any canopy (largest first), not from one X + D pair.

Aras 13 Dec 23:31 UTC: "a board for explaining how canopies are made and few analysis about it"; 23:34 UTC "just showing a
diagramatic rule diagram would be perfect"; 23:37-23:38 UTC two reference images: three isolated panels in 3D with captions
("Solid Panels / Glazed Panels / Sliced Panels") and a white model photo of a whole canopy, "a diagram that shows how our
rule generates the canopy, and render-like image would be perfectly fine".
Board (12-column A2 grid of the canopy design board, 12 mm margins, 6 mm gutters):
  top left   3D of the sample canopy on its ground (v1.3; else the canopy with the most modules), Archicad colours
  top right  Solid / Glazed / Sliced panel: one triangle of each type with its frame, isolated in 3D; under them a tree +
             roof section diagram and a slats + sun diagram
  middle     how the rule makes a canopy: 6 steps on one example outline (outline, grid, keep, X/D/D, trees, panels)
  bottom     4 analyses: shade at noon, rain on the roofs, roof per tree, roof area per use
2D diagrams are hatches + texts on the layout; the 3D PNGs are put into their boxes in the published PDF (PyMuPDF).

Rule values are read live from the newest bergama_acbuild_v*.py (CAN_SQ_M, CAN_SQ_KEEP, CAN_SQ_REPEAT, ...).
Analysis numbers are counted live from the canopy elements of a COPY of the canopies file (no hotlink, never the master).

Run on the laptop (Downloads\\Bergama):
  1. py -3 bergama_canopy_rules_board_v1_6.py copy
        no Archicad needed: copies the newest *_canopies.pln to
        output\\canopy_rules_board\\Bergama_canopies_rules_board.pln
  2. open that copy in Archicad (one Archicad, Recovery dialog -> Cancel), then
     py -3 bergama_canopy_rules_board_v1_6.py --port <port>        (stages count, pictures, layout, pdf)
Outputs: output\\canopy_rules_board\\  Bergama_canopies_rules_board_A2.pdf, _preview.png, 3D PNGs, METHODS.txt (every number with
its method and source; the board itself carries no source words), counts json. Log: logs\\canopy_rules_board_<time>.txt
"""
import glob, json, math, os, re, shutil, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT_DIR = os.path.join(ROOT, "output", "canopy_rules_board")
LOG_DIR = os.path.join(ROOT, "logs")
COPY_NAME = "Bergama_canopies_rules_board"
SAMPLE_NAME = "Bergama_canopy_sample_rules_hero"   # v1.3: copy of the canopy sample file (one canopy + its ground tiles)
HERO_GROUND = "hero_ground"                        # v1.3: its picture replaces the hero when it exists
LAYOUT = u"CAN-03 how canopies are made"     # v1.2: new layout on its own blank master (CAN-02 sat on the template master with its title block)
MASTER = u"Bergama A2 blank canopy rules"
TEXT_PEN = 1                               # v1.2: pen 6 printed blue in this file
SHEET = (594.0, 420.0)                     # A2 landscape, mm

# --- facts (each with its source; these go into METHODS.txt, not on the board)
SITE_LAT = 39.11952      # deg N, site point: DATA_REGISTER.md CL-02 ("From site point 39.11952 N, 27.18381 E")
RAIN_MM = 619.6          # mm / year, Bergama 1991-2020 normal: DATA_REGISTER.md row "Average precipitation" ("Bergama: 619.6 mm a year (1991-2020).")
DECL = 23.44             # deg, solar declination at the solstices (21 Jun +, 21 Dec -), astronomy constant

# palette v3 (Aras 13 Dec 17:02 UTC)
def C(h):
    return {"red": int(h[0:2], 16) / 255.0, "green": int(h[2:4], 16) / 255.0, "blue": int(h[4:6], 16) / 255.0}
CALM, QUIET, ACTIVE, TITLE = C("F5F1EB"), C("D2C4B5"), C("EBD5D0"), C("C8A7A1")
SERVICE, DECK, GREEN, WATER = C("BFBAB2"), C("D6A49A"), C("A6A69D"), C("A3B1C6")
G1, G2, G3 = C("333333"), C("4D4D4D"), C("8C8C8C")
SOLID, GLASS, SLICED = TITLE, WATER, CALM

# masterplan canopies (layers123-son kanopi, Aras's marked types 12 Dec 19:46 UTC), survey centres: as canopy board v2.2
TYPES = {"B": u"bazaar", "C": u"canal", "G": u"social gathering"}
MP = [(1, "B", 29709.3, 32707.9), (2, "C", 29672.0, 32612.5), (3, "C", 29717.9, 32539.5), (4, "C", 29779.7, 32382.4),
      (5, "C", 29800.7, 32290.8), (6, "G", 29985.1, 32256.2), (7, "G", 30228.3, 31892.9), (8, "C", 30418.4, 31474.8),
      (9, "C", 30450.0, 31416.0), (10, "G", 30557.9, 31399.9), (11, "G", 31011.4, 31179.1), (12, "C", 31038.6, 30899.2),
      (13, "G", 31220.4, 30909.5), (14, "C", 31296.6, 30765.8)]
MATCH_M = 60.0           # a group farther than this from every masterplan centre gets type "?"
LINK_M = 4.0             # roofs / columns closer than this are one canopy (3 m modules)

GM, GG = 12.0, 6.0
GW = (SHEET[0] - 2 * GM - 11 * GG) / 12.0
LOG = []
URL = [None]
PROJ = ["?"]


def gx(c):
    return GM + c * (GW + GG)


def gr(c):
    return gx(c) + GW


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
    return os.path.join(OUT_DIR, "%s_%s.json" % (COPY_NAME, kind))


def chunks(a, n=400):
    for i in range(0, len(a), n):
        yield a[i:i + n]


# ---------------- rule values, live from the newest AcBuild ----------------
DEF = {"CAN_SQ_M": 3.0, "CAN_SQ_KEEP": 0.5, "CAN_SQ_COL_D": 0.6, "CAN_TREE_SPLIT_M": 2.6, "CAN_TREE_BR_W": 0.30,
       "CAN_TREE_SLAT_SP": 1.0, "CAN_MAX_DEG": 8.0, "CAN_SQ_EDGE_M": 4.0, "CAN_SQ_FR_H": 0.6, "CAN_FR_W": 0.16,
       "CAN_CLEAR_M": 2.30, "CAN_SLAT_W": 0.08, "CAN_SLAT_H": 0.30}


def build_values():
    pats = [os.path.join(ROOT, "scripts", "bergama_acbuild_v*.py"), os.path.join(ROOT, "scripts", "bergama_acbuild_v*.py")]
    fs = sorted([f for p in pats for f in glob.glob(p)], key=os.path.getmtime)
    v = dict(DEF)
    if not fs:
        log("FLAG rule values: no bergama_acbuild_v*.py in Project Files\\scripts: v2.20ct values used (written in this script)")
        return "v2.20ct defaults", v
    src = open(fs[-1], encoding="utf-8", errors="ignore").read()
    got = []
    for k in DEF:
        m = re.search(r"^%s\s*=\s*([0-9.]+)" % k, src, re.M)
        if m:
            v[k] = float(m.group(1))
            got.append(k)
    m = re.search(r"^CAN_SLAT_SP,\s*CAN_SLAT_W,\s*CAN_SLAT_H\s*=\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.]+)", src, re.M)
    if m:
        v["CAN_SLAT_W"], v["CAN_SLAT_H"] = float(m.group(2)), float(m.group(3))
        got += ["CAN_SLAT_W", "CAN_SLAT_H"]
    m = re.search(r"^CAN_FR_W,\s*CAN_FR_H\s*=\s*([0-9.]+)", src, re.M)
    if m:
        v["CAN_FR_W"] = float(m.group(1))
        got.append("CAN_FR_W")
    m = re.search(r"^CAN_SQ_REPEAT\s*=\s*\(([^)]*)\)", src, re.M)
    v["REPEAT"] = re.findall(r"[A-Z]", m.group(1)) if m else ["X", "D", "D"]
    miss = [k for k in DEF if k not in got]
    log("rule values from %s: %s" % (os.path.basename(fs[-1]), json.dumps(v)) + ("  FLAG defaults for %s" % ", ".join(miss) if miss else ""))
    return os.path.basename(fs[-1]), v


# ---------------- stage: copy (no Archicad) ----------------
def stage_copy():
    fs = [f for f in glob.glob(os.path.join(ROOT, "**", "*_canopies.pln"), recursive=True) if COPY_NAME not in f]
    if not fs:
        raise RuntimeError("STOP: no *_canopies.pln under %s" % ROOT)
    src = max(fs, key=os.path.getmtime)
    os.makedirs(OUT_DIR, exist_ok=True)
    dst = os.path.join(OUT_DIR, COPY_NAME + ".pln")
    if os.path.exists(dst):
        log("copy exists, kept: %s (delete it to copy again)" % dst)
    else:
        shutil.copy2(src, dst)
        log("copied %s (%.1f MB, %s) -> %s" % (src, os.path.getsize(src) / 1e6, time.ctime(os.path.getmtime(src)), dst))
    log("NEXT: open %s in Archicad, then run this script with --port <port>" % dst)
    # v1.3 (Aras 14 Dec 01:27 UTC on the v1.2 hero: "too vertical", "we need terrain info", "too white"): the hero comes
    # from a copy of the canopy sample file, which holds one canopy with its ground tiles
    fs = [f for f in glob.glob(os.path.join(ROOT, "**", "*canopy_sample*.pln"), recursive=True) if SAMPLE_NAME not in f]
    if not fs:
        log("FLAG no *canopy_sample*.pln under %s: the hero stays the canopy without ground" % ROOT)
        return
    src = max(fs, key=os.path.getmtime)
    dst = os.path.join(OUT_DIR, SAMPLE_NAME + ".pln")
    if os.path.exists(dst):
        log("copy exists, kept: %s" % dst)
    else:
        shutil.copy2(src, dst)
        log("copied %s (%.1f MB) -> %s" % (src, os.path.getsize(src) / 1e6, dst))
    log("NEXT (hero): open %s in a second Archicad, run this script with: hero --port <port>" % dst)


def stage_hero():
    """v1.3: one canopy on its ground, low oblique camera, the 3D style's own colours and sun shadows"""
    els = []
    for ty in ("Roof", "Column", "Beam"):
        e_ = t("GetElementsByType", {"elementType": ty}).get("elements", [])
        for part in chunks(e_):
            for b in t("Get3DBoundingBoxes", {"elements": part}).get("boundingBoxes3D") or []:
                b = (b or {}).get("boundingBox3D") or b or {}
                if "xMin" in b:
                    els.append(b)
    if not els:
        raise RuntimeError("STOP: no canopy roofs / columns / beams in this file (open %s.pln)" % SAMPLE_NAME)
    x0, x1 = min(b["xMin"] for b in els), max(b["xMax"] for b in els)
    y0, y1 = min(b["yMin"] for b in els), max(b["yMax"] for b in els)
    z0, z1 = min(b["zMin"] for b in els), max(b["zMax"] for b in els)
    mx, my, tz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, z0 + (z1 - z0) * 0.4
    # long axis of the canopy's plan box; camera across it, 35 deg round, 20 deg up
    cs = [((b["xMin"] + b["xMax"]) / 2.0, (b["yMin"] + b["yMax"]) / 2.0) for b in els]
    sxx = sum((c[0] - mx) ** 2 for c in cs)
    syy = sum((c[1] - my) ** 2 for c in cs)
    sxy = sum((c[0] - mx) * (c[1] - my) for c in cs)
    al = 0.5 * math.atan2(2 * sxy, sxx - syy)
    rad = 0.5 * math.hypot(x1 - x0, y1 - y0)
    # v1.5 (Aras 02:46 UTC "too far away" / "too much wasted space"): aim at the canopy element nearest the middle,
    # frame about 24 m across so a few modules fill the picture
    c0 = min(cs, key=lambda c: (c[0] - mx) ** 2 + (c[1] - my) ** 2)
    mx, my, tz = c0[0], c0[1], z0 + (z1 - z0) * 0.6
    cone, elev = 40.0, 32.0                   # v1.6 (Aras 04:00 UTC "lift the camera up and tilt it down"): 32 deg up, was 10; v1.5: cone 40
    dist = min(rad, 12.0) / math.tan(math.radians(cone / 2.0))
    az = al + math.pi / 2.0 + math.radians(15.0)   # v1.4: nearly square to the long side, so the level changes along it show
    cam = (mx + math.cos(az) * dist * math.cos(math.radians(elev)), my + math.sin(az) * dist * math.cos(math.radians(elev)))
    t("ShowElementsIn3D", {})                  # everything: canopy + ground tiles
    try:
        t("Set3DWindowSettings", {"hSize": 2400, "vSize": 1600})
    except Exception as ex:
        log("3D window size not set: %s" % str(ex)[:100])
    pp = {"cameraPosition": {"x": cam[0], "y": cam[1], "z": tz + dist * math.sin(math.radians(elev))},
          "targetPosition": {"x": mx, "y": my, "z": tz}, "distance": dist,
          "azimuth": math.degrees(math.atan2(my - cam[1], mx - cam[0])),
          "viewCone": cone, "rollAngle": 0.0, "isTwoPointPersp": True}
    try:
        sun = (t("Get3DProjectionSettings").get("perspective") or {}).get("sun")
        if sun:
            pp["sun"] = sun
    except Exception:
        pass
    t("Set3DProjectionSettings", {"perspective": pp})
    t("RebuildView")
    os.makedirs(OUT_DIR, exist_ok=True)
    png = os.path.join(OUT_DIR, "%s_%s.png" % (COPY_NAME, HERO_GROUND))
    t("SaveCurrentWindowAsImage", {"imageFilePath": png})
    log("hero on its ground: %d canopy elements, camera %.0f m back, %.0f deg up -> %s" % (len(els), dist, elev, png))


# ---------------- stage: count ----------------
def _find_num(d, key):
    if isinstance(d, dict):
        if isinstance(d.get(key), (int, float)):
            return float(d[key])
        for x in d.values():
            r = _find_num(x, key)
            if r is not None:
                return r
    elif isinstance(d, list):
        for x in d:
            r = _find_num(x, key)
            if r is not None:
                return r
    return None


def stage_count():
    _src, V = build_values()
    M = V["CAN_SQ_M"]
    els = {"Roof": [], "Column": [], "Beam": []}
    for ty in els:
        e_ = t("GetElementsByType", {"elementType": ty}).get("elements", [])
        for part in chunks(e_):
            dd = t("GetDetailsOfElements", {"elements": part}).get("detailsOfElements") or []
            bb = t("Get3DBoundingBoxes", {"elements": part}).get("boundingBoxes3D") or []
            qq = [None] * len(part)
            if ty == "Roof":
                try:
                    qq = t("GetQuantitiesOfElements", {"elements": part}).get("quantitiesOfElements") or qq
                except Exception as ex:
                    log("FLAG roof quantities not read (%s): roof areas missing" % str(ex)[:120])
            for e, d, b, q in zip(part, dd, bb, qq):
                b = (b or {}).get("boundingBox3D") or b or {}
                if "xMin" not in b:
                    continue
                r = {"id": e["elementId"], "x": (b["xMin"] + b["xMax"]) / 2.0, "y": (b["yMin"] + b["yMax"]) / 2.0,
                     "z0": b["zMin"], "z1": b["zMax"]}
                if ty == "Roof":
                    r["a"] = _find_num(q, "contourArea") if q else None
                if ty == "Beam":
                    ts = (d or {}).get("typeSpecificDetails") or {}
                    r["w"] = _find_num(ts, "width") if ts else _find_num(d, "width")
                    bc, ec = _find_key(d, "begCoordinate") or {}, _find_key(d, "endCoordinate") or {}   # v1.1: anywhere in the details
                    if "x" in bc and "x" in ec:
                        r["ang"] = math.degrees(math.atan2(ec["y"] - bc["y"], ec["x"] - bc["x"]))
                els[ty].append(r)
    log("elements in the copy: %d roofs, %d columns, %d beams" % tuple(len(els[k]) for k in ("Roof", "Column", "Beam")))
    if not els["Roof"]:
        raise RuntimeError("STOP: no roofs: open the copy of the canopies file (%s.pln)" % COPY_NAME)
    # beams by section width: slats ~CAN_SLAT_W, branches ~CAN_TREE_BR_W, frame the rest
    bw = {"slats": 0, "branches": 0, "frame": 0, "unknown": 0}
    for b in els["Beam"]:
        w = b.get("w")
        b["k"] = ("unknown" if w is None else "slats" if abs(w - V["CAN_SLAT_W"]) < 0.02 else
                  "branches" if abs(w - V["CAN_TREE_BR_W"]) < 0.03 else "frame")
        bw[b["k"]] += 1
    log("beams by width: %s" % json.dumps(bw) + ("  FLAG widths not read" if bw["unknown"] else ""))
    # roofs by plan area: X quarter triangle (glass) = M^2/4, D half (solid) = M^2/2
    q4, q2 = M * M / 4.0, M * M / 2.0
    for r in els["Roof"]:
        a = r.get("a")
        r["k"] = "glass" if a and abs(a - q4) < 0.15 * q4 else ("solid" if a and abs(a - q2) < 0.15 * q2 else "other")
    nk = dict((k, sum(1 for r in els["Roof"] if r["k"] == k)) for k in ("glass", "solid", "other"))
    log("roof panels by plan area: glass (quarter %.2f m2) %d, solid (half %.2f m2) %d, other %d" % (q4, nk["glass"], q2, nk["solid"], nk["other"])
        + ("  FLAG" if nk["other"] else ""))
    # group all elements into canopies (union-find on centres within LINK_M)
    pts = [("Roof", r) for r in els["Roof"]] + [("Column", c) for c in els["Column"]] + [("Beam", b) for b in els["Beam"]]
    par = list(range(len(pts)))

    def fnd(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    grid = {}
    for i, (_k, r) in enumerate(pts):
        grid.setdefault((int(r["x"] // LINK_M), int(r["y"] // LINK_M)), []).append(i)
    for (cx, cy), ids in grid.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in grid.get((cx + dx, cy + dy), []):
                    for i in ids:
                        if i < j and math.hypot(pts[i][1]["x"] - pts[j][1]["x"], pts[i][1]["y"] - pts[j][1]["y"]) <= LINK_M:
                            par[fnd(i)] = fnd(j)
    groups = {}
    for i in range(len(pts)):
        groups.setdefault(fnd(i), []).append(i)
    groups = [g for g in groups.values() if any(pts[i][0] == "Roof" for i in g)]
    gc = []
    for g in groups:
        rr = [pts[i][1] for i in g if pts[i][0] == "Roof"]
        gc.append((sum(r["x"] for r in rr) / len(rr), sum(r["y"] for r in rr) / len(rr)))
    best = None
    for a in gc:                                   # model origin: the shift that brings most groups onto masterplan centres
        for _, _, sx, sy in MP:
            ox, oy = sx - a[0], sy - a[1]
            dd_ = [min(math.hypot(c[0] + ox - m[2], c[1] + oy - m[3]) for m in MP) for c in gc]
            s = (-sum(1 for x in dd_ if x < 30.0), sum(x for x in dd_ if x < 30.0))
            if best is None or s < best[0]:
                best = (s, ox, oy)
    _, ox, oy = best
    log("model origin = survey (%.1f, %.1f), fitted on %d groups" % (ox, oy, len(groups)))
    can = {}
    for g, c in zip(groups, gc):
        d, m = min((math.hypot(c[0] + ox - m[2], c[1] + oy - m[3]), m) for m in MP)
        key, ty = (str(m[0]), m[1]) if d <= MATCH_M else ("?%d" % len(can), "?")
        r = can.setdefault(key, {"type": ty, "glass": 0.0, "solid": 0.0, "other": 0.0, "panels": 0, "trees": 0, "els": []})
        for i in g:
            k, e = pts[i]
            r["els"].append(dict(e, t=k))
            if k == "Column":
                r["trees"] += 1
            elif k == "Roof":
                r["panels"] += 1
                r[e["k"]] += e.get("a") or 0.0
    for k in sorted(can, key=lambda s: (s.startswith("?"), int(s.strip("?")))):
        r = can[k]
        r["closed"] = r["glass"] + r["solid"] + r["other"]
        r["modules"] = int(round(r["closed"] / q2))          # every module carries half its plan as closed panel (X: 2 glass quarters, D: 1 solid half)
        log("canopy %s%-3s trees %3d  panels %4d  closed %7.1f m2  modules %4d" % (r["type"], k, r["trees"], r["panels"], r["closed"], r["modules"])
            + ("  FLAG not near a masterplan canopy" if r["type"] == "?" else ""))
    miss = ["%s%d" % (m[1], m[0]) for m in MP if str(m[0]) not in can]
    if miss:
        log("FLAG masterplan canopies with no model canopy: %s" % ", ".join(miss))
    json.dump({"values": V, "beams": bw, "panels": nk, "canopies": can}, open(sf("counts"), "w"))


# ---------------- stage: pictures (Archicad 3D window, saved as PNG) ----------------
def _mode_axis(beams):
    """grid angle (deg, 0..90) = most common direction of slats / frame members modulo 90"""
    hist = {}
    for b in beams:
        if b.get("ang") is not None and b["k"] in ("slats", "frame"):
            hist.setdefault(int(round(b["ang"] % 90.0)) % 90, []).append(b["ang"] % 90.0)
    if not hist:
        return None
    k = max(hist, key=lambda h: len(hist[h]) + len(hist.get((h + 1) % 90, [])) + len(hist.get((h - 1) % 90, [])))
    vals = [a if abs(a - k) < 45 else a - 90 for h in (k - 1, k, k + 1) for a in hist.get(h % 90, [])]
    return sum(vals) / len(vals)


def _find_key(d, key):
    """first dict value under key anywhere in d (Tapir nests beam coordinates differently by version)"""
    if isinstance(d, dict):
        if isinstance(d.get(key), dict):
            return d[key]
        for x in d.values():
            r = _find_key(x, key)
            if r is not None:
                return r
    elif isinstance(d, list):
        for x in d:
            r = _find_key(x, key)
            if r is not None:
                return r
    return None


def _col_axis(cols):
    """v1.1 fallback: grid angle (deg, 0..90) = most common direction from each tree to its nearest tree, modulo 90
    (tree columns stand on module centres, so these vectors run along the module grid)"""
    hist = {}
    for c in cols:
        o = [e for e in cols if e is not c]
        if not o:
            continue
        n = min(o, key=lambda e: math.hypot(e["x"] - c["x"], e["y"] - c["y"]))
        a = math.degrees(math.atan2(n["y"] - c["y"], n["x"] - c["x"])) % 90.0
        hist.setdefault(int(round(a)) % 90, []).append(a)
    if not hist:
        return None
    k = max(hist, key=lambda h: len(hist[h]) + len(hist.get((h + 1) % 90, [])) + len(hist.get((h - 1) % 90, [])))
    vals = [a if abs(a - k) < 45 else a - 90 for h in (k - 1, k, k + 1) for a in hist.get(h % 90, [])]
    return sum(vals) / len(vals)


def _axis(els):
    th = _mode_axis([e for e in els if e["t"] == "Beam"])
    if th is None:
        th = _col_axis([e for e in els if e["t"] == "Column"])
        return th, "tree positions"
    return th, "beam directions"


def stage_pictures():
    D = json.load(open(sf("counts")))
    V, can = D["values"], D["canopies"]
    M = V["CAN_SQ_M"]
    tol = 0.15
    pics = {}
    sets = {}
    ctr, dirs = {}, {}                        # v1.3: panel centre + outward direction (from the module centre) for one camera rule
    # v1.1 (laptop run of v1, 14 Dec: beam directions not read, and canopy 12 has no glass X next to a solid D):
    # the grid angle falls back on the tree positions; the glass panel comes from any X module with a glass roof and
    # the solid + sliced panels from any D module with a solid roof (no need to be neighbours), canopy by canopy from the
    # largest, until all three are found. A D module centre = its solid roof centre snapped to the canopy's module grid
    # (tree columns stand on module centres).
    for ck in sorted(can, key=lambda k: -can[k]["modules"]):
        if all(k in sets for k in ("glass", "solid", "sliced")):
            break
        E = can[ck]["els"]
        th, how = _axis(E)
        cols = [e for e in E if e["t"] == "Column"]
        if th is None or not cols:
            log("canopy %s: no grid angle (no beam directions, under 2 trees): skipped for panel pictures" % ck)
            continue
        u = (math.cos(math.radians(th)), math.sin(math.radians(th)))
        v = (-u[1], u[0])

        def L(e, c, u=u, v=v):
            return ((e["x"] - c[0]) * u[0] + (e["y"] - c[1]) * u[1], (e["x"] - c[0]) * v[0] + (e["y"] - c[1]) * v[1])
        roofs = [e for e in E if e["t"] == "Roof"]
        beams = [e for e in E if e["t"] == "Beam"]
        has_sl = any(b["k"] == "slats" for b in beams)
        FR = ("frame",) if has_sl else ("frame", "unknown")   # v1.1: beam widths not read -> every beam in the panel
        cx_, cy_ = sum(e["x"] for e in roofs) / len(roofs), sum(e["y"] for e in roofs) / len(roofs)
        cols.sort(key=lambda e: math.hypot(e["x"] - cx_, e["y"] - cy_))
        log("canopy %s: grid angle %.1f deg from %s" % (ck, th, how))
        if "glass" not in sets:
            cand = []
            for col in cols:
                c0 = (col["x"], col["y"])
                gl = [r for r in roofs if r["k"] == "glass" and max(abs(x) for x in L(r, c0)) < M / 2]
                if not gl:
                    continue
                g = gl[0]
                ga, gb = L(g, c0)             # glass quarter: the sector of the glass roof's centre
                ax = (0, 1 if ga > 0 else -1) if abs(ga) >= abs(gb) else (1, 1 if gb > 0 else -1)

                def in_q(e, c0=c0, ax=ax, L=L):
                    a, b = L(e, c0)
                    if max(abs(a), abs(b)) > M / 2 + tol:
                        return False
                    p, q = (a, b) if ax[0] == 0 else (b, a)
                    return p * ax[1] >= abs(q) - tol
                out = u if ax[0] == 0 else v
                out = (out[0] * ax[1], out[1] * ax[1])
                cand.append((g["z1"] - g["z0"], [g] + [b for b in beams if b["k"] in FR and in_q(b)], (g["x"], g["y"]), out))
            if cand:                          # v1.3 (Aras "keep same slope for every panel"): the flattest glass panel
                zr, sets["glass"], ctr["glass"], dirs["glass"] = min(cand, key=lambda c: c[0])
                log("glass panel from canopy %s (rise %.2f m over the panel)" % (ck, zr))
        if "solid" not in sets:
            cand = []
            c1 = (cols[0]["x"], cols[0]["y"])
            for so in sorted([r for r in roofs if r["k"] == "solid"], key=lambda e: math.hypot(e["x"] - cx_, e["y"] - cy_)):
                na, nb = [int(round(x / M)) for x in L(so, c1)]
                cd = (c1[0] + (na * u[0] + nb * v[0]) * M, c1[1] + (na * u[1] + nb * v[1]) * M)
                A0, B0 = L(so, cd)
                A0, B0 = A0 + M / 2, B0 + M / 2
                back = abs(A0 + B0 - M) >= abs(A0 - B0)       # "\\" split (a + b = M) when the solid centre sits off that line
                f = (lambda A, B: A + B - M) if back else (lambda A, B: A - B)
                sg = 1.0 if f(A0, B0) > 0 else -1.0

                def half(e, side, cd=cd, f=f, sg=sg, L=L):
                    a, b = L(e, cd)
                    if max(abs(a), abs(b)) > M / 2 + tol:
                        return False
                    return side * sg * f(a + M / 2, b + M / 2) >= -tol
                sl = [b for b in beams if b["k"] in FR + ("slats",) and half(b, -1)]
                if has_sl and not any(b["k"] == "slats" for b in sl):
                    continue                  # a D whose other half has no slats: try the next
                dx_, dy_ = so["x"] - cd[0], so["y"] - cd[1]
                dl_ = math.hypot(dx_, dy_) or 1.0
                cand.append((so["z1"] - so["z0"], [so] + [b for b in beams if b["k"] in FR and half(b, 1)], sl, so, cd, (dx_ / dl_, dy_ / dl_)))
            if cand:                          # v1.3: the flattest solid panel (its sliced other half comes with it)
                zr, sets["solid"], sets["sliced"], so, cd, od = min(cand, key=lambda c: c[0])
                ctr["solid"], dirs["solid"] = (so["x"], so["y"]), od
                ctr["sliced"], dirs["sliced"] = (2 * cd[0] - so["x"], 2 * cd[1] - so["y"]), (-od[0], -od[1])
                log("solid + sliced panels from canopy %s (rise %.2f m over the solid panel)" % (ck, zr))
    for k in ("solid", "glass", "sliced"):
        if k in sets:
            log("panel picture %s: %d elements" % (k, len(sets[k])) + ("  FLAG" if len(sets[k]) < 3 else ""))
        else:
            log("FLAG panel %s: no module found in any canopy: its box keeps the placeholder" % k)
    hk = max(can, key=lambda k: can[k]["modules"])
    H = can[hk]["els"]
    th, _how = _axis(H)
    v = (-math.sin(math.radians(th or 0.0)), math.cos(math.radians(th or 0.0)))
    sun = None
    try:
        sun = (t("Get3DProjectionSettings").get("perspective") or {}).get("sun")
    except Exception as ex:
        log("3D projection not read: %s" % str(ex)[:100])

    def shot(name, els_, elev, cone, az, wh, fix=None):
        t("ShowElementsIn3D", {"elements": [{"elementId": e["id"]} for e in els_]})
        try:
            t("Set3DWindowSettings", {"hSize": wh[0], "vSize": wh[1]})
        except Exception as ex:
            log("3D window size not set: %s" % str(ex)[:100])
        mx = sum(e["x"] for e in els_) / len(els_)
        my = sum(e["y"] for e in els_) / len(els_)
        z0, z1 = min(e["z0"] for e in els_), max(e["z1"] for e in els_)
        rad = max([math.hypot(e["x"] - mx, e["y"] - my) for e in els_] + [(z1 - z0) * 0.6, 1.0]) + 0.5
        dist = rad / math.tan(math.radians(cone / 2.0)) * 1.1
        if fix:                               # v1.3: same distance and aim rule for every panel
            (mx, my), dist = fix
        a = math.radians(az)
        cam = (mx + math.cos(a) * dist * math.cos(math.radians(elev)), my + math.sin(a) * dist * math.cos(math.radians(elev)))
        tz = (z0 + z1) / 2.0
        pp = {"cameraPosition": {"x": cam[0], "y": cam[1], "z": tz + dist * math.sin(math.radians(elev))},
              "targetPosition": {"x": mx, "y": my, "z": tz}, "distance": dist,
              "azimuth": math.degrees(math.atan2(my - cam[1], mx - cam[0])),
              "viewCone": cone, "rollAngle": 0.0, "isTwoPointPersp": False}
        if sun:
            pp["sun"] = sun
        t("Set3DProjectionSettings", {"perspective": pp})
        t("RebuildView")
        png = os.path.join(OUT_DIR, "%s_%s.png" % (COPY_NAME, name))
        t("SaveCurrentWindowAsImage", {"imageFilePath": png})
        pics[name] = png
        log("3D picture %s: %d elements, camera %.0f m back, %.0f deg up -> %s" % (name, len(els_), dist, elev, png))
    az0 = math.degrees(math.atan2(-v[1], -v[0])) + 35.0
    for k in ("solid", "glass", "sliced"):
        if sets.get(k):
            try:
                # v1.3 (Aras: "keep same camera angles for these panels"): every panel seen from its outer edge side,
                # 40 deg round from it, 40 deg up, from the same distance (a module side), aimed at its centre
                o = dirs.get(k)
                az_k = math.degrees(math.atan2(o[1], o[0])) + 40.0 if o else az0
                fx = (ctr[k], (M * 0.85) / math.tan(math.radians(20.0))) if k in ctr else None
                shot("panel_" + k, sets[k], 40.0, 40.0, az_k, (1600, 1600), fx)
            except Exception as ex:
                log("FLAG picture panel_%s not made: %s" % (k, str(ex)[:150]))
    # hero: the canopy with the most modules, in the current 3D style's own colours (v1.3: no white model)
    try:
        shot("hero", H, 20.0, 45.0, az0, (2400, 1600))
    except Exception as ex:
        log("FLAG hero picture not made: %s" % str(ex)[:150])
    try:
        t("ShowElementsIn3D", {})
    except Exception:
        pass
    json.dump({"hero": hk, "pics": pics}, open(sf("pictures"), "w"))


# ---------------- drawing on the layout (paper mm; hatches + texts only) ----------------
class Sheet(object):
    def __init__(self):
        self.h, self.tx = [], []

    def poly(self, pts, col):
        self.h.append({"coordinates": [{"x": x / 1000.0, "y": y / 1000.0} for x, y in pts], "foregroundColor": col,
                       "backgroundColor": col})

    def line(self, a, b, col, w=0.25):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            return
        nx, ny = -dy / L * w / 2.0, dx / L * w / 2.0
        self.poly([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], col)

    def pline(self, pts, col, w=0.25, closed=False):
        for i in range(len(pts) - (0 if closed else 1)):
            self.line(pts[i], pts[(i + 1) % len(pts)], col, w)

    def rect(self, x0, y0, x1, y1, col):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col)

    def disc(self, c, r, col, n=16):
        self.poly([(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], col)

    def text(self, x, y, s, h=2.2, bold=False, anchor="LeftBottom"):
        # v1.6: the v1.5 PDF shows the anchor is ignored: Archicad hangs each text from its top-left point (glyph top at y,
        # baseline about 1.23 h lower; widths measured there: capitals ~0.85 h, lower case ~0.7 h, space ~0.3 h)
        y = y + 1.23 * h
        if anchor.startswith("Center"):
            w = sum(0.3 if c == " " else (0.85 if c.isupper() or c.isdigit() else 0.7) for c in s) * h * (1.08 if bold else 1.0)
            x = x - w / 2.0
        self.tx.append({"coordinate": {"x": x / 1000.0, "y": y / 1000.0, "z": 0}, "text": s, "height": h, "pen": TEXT_PEN,
                        "style": {"bold": bold, "anchor": anchor}})


def _inside(p, poly):
    x, y, c = p[0], p[1], False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def sun_alt(dec):
    return 90.0 - SITE_LAT + dec


def slat_share(V, alt, across=True):
    """ground share a slat field shades at sun altitude alt: across the slats (w + h cot alt) / spacing, along them w / spacing"""
    w, h, s = V["CAN_SLAT_W"], V["CAN_SLAT_H"], V["CAN_TREE_SLAT_SP"]
    return min(1.0, (w + (h / math.tan(math.radians(alt)) if across else 0.0)) / s)


def panel_title(S, x, top, n, title, sub):
    S.text(x, top - 7.0, n, 6.0, True)
    S.text(x + 8.0, top - 4.0, title, 3.0, True)
    S.text(x + 8.0, top - 8.0, sub, 2.0)


# v1.3 (Aras 14 Dec 01:28 UTC: "our panels are sqaure and rectangle nothing like that pentagon"): an outline of rectangles
OUT_EX = [(0.6, 0.7), (10.4, 0.7), (10.4, 3.5), (17.3, 3.5), (17.3, 11.2), (7.1, 11.2), (7.1, 8.4), (0.6, 8.4)]   # example (not a real canopy)


def draw_strip(S, V, TOP, BOT):
    """how the rule generates a canopy: 6 steps on one example outline, left -> right"""
    M, keep, sp = V["CAN_SQ_M"], V["CAN_SQ_KEEP"], V["CAN_TREE_SLAT_SP"]
    S.text(gx(0), TOP + 3.0, u"HOW THE RULE MAKES A CANOPY", 4.0, True)
    S.text(gx(4), TOP + 3.3, u"one example outline, step by step", 2.4)
    # cells over the example outline, origin -1.5 m so the grid runs past the outline
    cells = []
    for i in range(-1, 7):
        for j in range(-1, 5):
            x0, y0 = i * M, j * M
            n_in = sum(1 for a in range(10) for b in range(10) if _inside((x0 + (a + 0.5) * M / 10, y0 + (b + 0.5) * M / 10), OUT_EX))
            if n_in:
                cells.append((i, j, n_in / 100.0))
    kept = [(i, j) for i, j, f in cells if f >= keep]
    rep = V["REPEAT"]
    i0 = min(i for i, j in kept) if kept else 0
    kind = dict(((i, j), rep[(i - i0) % len(rep)]) for i, j in kept)
    # an X module carries a tree; a D with no X neighbour along its row gets its own (edge) tree
    trees = [(i, j, "X") for (i, j), k in kind.items() if k == "X"]
    trees += [(i, j, "D") for (i, j), k in kind.items() if k == "D" and kind.get((i - 1, j)) != "X" and kind.get((i + 1, j)) != "X"]
    steps = [(u"1", u"masterplan outline"), (u"2", u"%.0f m grid on the long axis" % M), (u"3", u"keep squares >= %.0f %% inside" % (keep * 100)),
             (u"4", u"repeat %s" % u" ".join(rep)), (u"5", u"trees: X centre, row-end D"), (u"6", u"panels: solid, glass, slats")]
    s = 4.4
    for n, (num, lab) in enumerate(steps):
        x0 = gx(2 * n)
        ox, oy = x0 + 6.0, BOT + 14.0
        P = lambda x, y: (ox + x * s, oy + y * s)
        S.text(x0, TOP - 6.0, num, 5.0, True)
        S.text(x0 + 7.0, TOP - 5.0, lab, 2.2)
        if n < 5:
            ax = gr(2 * n + 1) + 1.0
            S.poly([(ax, (TOP + BOT) / 2 + 2.0), (ax + 3.5, (TOP + BOT) / 2), (ax, (TOP + BOT) / 2 - 2.0)], G2)
        for i, j, f in cells:
            sq = [P(i * M, j * M), P((i + 1) * M, j * M), P((i + 1) * M, (j + 1) * M), P(i * M, (j + 1) * M)]
            on = (i, j) in kind
            if n == 1:
                S.pline(sq, G3, 0.13, True)
            elif n == 2:
                if on:
                    S.poly(sq, QUIET)
                S.pline(sq, G3 if on else C("D2C4B5"), 0.13, True)
            elif n >= 3 and on:
                k = kind[(i, j)]
                if n == 3:
                    S.poly(sq, ACTIVE if k == "X" else CALM)
                    S.text((sq[0][0] + sq[2][0]) / 2, (sq[0][1] + sq[2][1]) / 2 - 1.0, k, 2.0, True, "CenterBottom")
                elif n == 5:
                    c = ((sq[0][0] + sq[2][0]) / 2, (sq[0][1] + sq[2][1]) / 2)
                    if k == "X":
                        S.poly([sq[0], sq[1], c], GLASS)
                        S.poly([sq[1], sq[2], c], GLASS)
                        S.poly([sq[2], sq[3], c], SLICED)
                        S.poly([sq[3], sq[0], c], SLICED)
                    else:
                        S.poly([sq[3], sq[0], sq[1]], SOLID)
                        S.poly([sq[1], sq[2], sq[3]], SLICED)
                        S.line(sq[3], sq[1], G2, 0.13)
                S.pline(sq, G2, 0.18, True)
                if n >= 4 and k == "X":
                    S.line(sq[0], sq[2], G2, 0.13)
                    S.line(sq[1], sq[3], G2, 0.13)
        if n == 4:
            for i, j, k in trees:
                S.disc(P((i + 0.5) * M, (j + 0.5) * M), 1.0 if k == "X" else 0.8, G1 if k == "X" else G2)
        S.pline([P(x, y) for x, y in OUT_EX], DECK, 0.5 if n == 0 else 0.25, True)
    legend(S, gx(10), BOT + 4.0, [(SOLID, u"solid"), (GLASS, u"glass"), (SLICED, u"slats")], 15.0)
    S.text(gx(0), BOT + 4.0, u"example outline", 1.8)
    return len(kept), len(trees)


def draw_tree(S, V, x0, TOP, BOT):
    M, sp = V["CAN_SQ_M"], V["CAN_TREE_SLAT_SP"]
    panel_title(S, x0, TOP, u"", u"TREE + ROOF", u"one level per canopy, modules follow the ground")
    s = 8.0
    gy, ox = BOT + 10.0, x0 + 34.0
    P = lambda x, z: (ox + x * s, gy + z * s)
    rim, rise = V["CAN_SQ_EDGE_M"], M / 2 * math.tan(math.radians(V["CAN_MAX_DEG"]))
    split, frh = V["CAN_TREE_SPLIT_M"], V["CAN_SQ_FR_H"]
    S.rect(P(-2.0, 0)[0], P(0, -0.4)[1], P(M + 2.0, 0)[0], P(0, 0)[1], GREEN)
    roof = [P(0, rim), P(M / 2, rim + rise), P(M, rim)]
    S.poly([roof[0], roof[1], roof[2], P(M, rim - frh), P(M / 2, rim + rise - frh), P(0, rim - frh)], SERVICE)
    S.pline(roof, G1, 0.5)
    d_ = V["CAN_SQ_COL_D"] / 2
    S.rect(P(M / 2 - d_, 0)[0], P(0, 0)[1], P(M / 2 + d_, 0)[0], P(0, split)[1], G2)
    S.line(P(M / 2, split), P(M / 4, rim + rise / 2 - frh), G2, 1.2)
    S.line(P(M / 2, split), P(3 * M / 4, rim + rise / 2 - frh), G2, 1.2)
    for z, s_ in ((split, u"split %.1f m" % split), (rim, u"rim %.1f m" % rim)):
        S.line(P(-3.6, z), P(-0.2, z), G3, 0.18)
        S.text(P(-3.6, z)[0], P(0, z)[1] + 0.6, s_, 1.8)
    S.text(P(M + 0.3, rim + rise)[0], P(0, rim + rise)[1], u"<= %.0f deg" % V["CAN_MAX_DEG"], 1.8)
    S.text(P(M + 0.3, rim - frh)[0], P(0, rim - frh)[1], u"frame %.2f m" % frh, 1.8)
    S.text(P(M + 0.3, split)[0], P(0, split)[1], u"trunk %.1f m" % V["CAN_SQ_COL_D"], 1.8)
    S.text(P(M / 2, 0)[0], gy - 6.0, u"headroom >= %.2f m" % V["CAN_CLEAR_M"], 1.8, False, "CenterBottom")


def draw_slats(S, V, x0, TOP, BOT):
    sp = V["CAN_TREE_SLAT_SP"]
    panel_title(S, x0, TOP, u"", u"SLATS + SUN", u"%.0f x %.0f mm every %.1f m, noon" % (V["CAN_SLAT_W"] * 1000, V["CAN_SLAT_H"] * 1000, sp))
    s = 30.0
    ox = x0 + 4.0
    w, h = V["CAN_SLAT_W"], V["CAN_SLAT_H"]
    for i, (lab, dec, col) in enumerate(((u"21 Jun", DECL, DECK), (u"21 Dec", -DECL, WATER))):
        alt = sun_alt(dec)
        y0 = TOP - 18.0 - i * 22.0
        gnd = y0 - 0.45 * s
        S.rect(ox, gnd - 0.6, ox + 3.6 * sp * s, gnd, G3)
        cot = 1.0 / math.tan(math.radians(alt))
        for k in range(3):
            x = ox + (0.6 + k * sp) * s
            S.rect(x, y0 - h * s, x + w * s, y0, G1)
            dx = 0.45 * s * cot
            S.line((x + w * s, y0), (x + w * s + dx, gnd), col, 0.2)
            S.line((x, y0 - h * s), (x + dx - h * s * cot, gnd), col, 0.2)
            S.rect(x + dx - h * s * cot, gnd, x + w * s + dx, gnd + 1.0, col)
        S.text(ox, y0 + 2.0, u"%s  sun %.0f deg  shade %.0f %%" % (lab, alt, slat_share(V, alt) * 100), 2.0, True)


def legend(S, x, y, items, step=28.0):
    for i, (col, lab) in enumerate(items):
        S.rect(x + i * step, y, x + i * step + 5.0, y + 3.0, col)
        S.text(x + i * step + 6.5, y + 0.3, lab, 2.0)


def bars(S, x, y, wmax, rows, vmax, unit):
    """rows: (label, [(value, colour)], right text); bars stacked left -> right, 7 mm apart"""
    for i, (lab, parts, rt) in enumerate(rows):
        yy = y - i * 9.0
        S.text(x, yy + 0.8, lab, 2.2)
        xx = x + 34.0
        for v, col in parts:
            L = wmax * v / vmax if vmax else 0.0
            if L > 0.05:
                S.rect(xx, yy, xx + L, yy + 4.5, col)
            xx += L
        S.text(xx + 2.0, yy + 0.8, rt, 2.0)


def draw_analyses(S, V, D):
    can, M = D["canopies"], V["CAN_SQ_M"]
    TOP = 118.0
    ty = [k for k in ("B", "C", "G") if any(r["type"] == k for r in can.values())]
    agg = {}
    for k in ty + (["?"] if any(r["type"] == "?" for r in can.values()) else []):
        rs = [r for r in can.values() if r["type"] == k]
        agg[k] = dict((f, sum(r[f] for r in rs)) for f in ("glass", "solid", "other", "closed", "modules", "trees"))
        agg[k]["n"] = len(rs)
    tot = dict((f, sum(a[f] for a in agg.values())) for f in ("glass", "solid", "other", "closed", "modules", "trees", "n"))
    plan = tot["modules"] * M * M
    # A1 shade
    panel_title(S, gx(0), TOP, u"A", u"SHADE AT NOON", u"share of canopy ground shaded, all canopies")
    rows = []
    for lab, dec, across in ((u"21 Jun, sun across slats", DECL, True), (u"21 Jun, sun along slats", DECL, False),
                             (u"21 Dec, sun across slats", -DECL, True), (u"21 Dec, sun along slats", -DECL, False)):
        sl = max(0.0, plan - tot["closed"]) * slat_share(V, sun_alt(dec), across)
        sh = (tot["solid"] + sl) / plan * 100 if plan else 0.0
        rows.append((lab, [(tot["solid"] / plan * 100 if plan else 0, SOLID), (sl / plan * 100 if plan else 0, QUIET),
                           (tot["glass"] / plan * 100 if plan else 0, GLASS)], u"%.0f %%" % sh))
    bars(S, gx(0), TOP - 26.0, 90.0, [(r[0].split(",")[0], r[1], r[2]) for r in rows], 100.0, u"%")
    for i, r in enumerate(rows):
        S.text(gx(0), TOP - 26.0 - i * 9.0 - 3.0, r[0].split(", ")[1], 1.6)
    legend(S, gx(0), TOP - 64.0, [(SOLID, u"solid"), (QUIET, u"slat shadow"), (GLASS, u"glass (light)")])
    S.text(gx(0), TOP - 70.0, u"shade = solid + slat shadow; glass lets light through", 1.8)
    # A2 rain
    panel_title(S, gx(3), TOP, u"B", u"RAIN ON THE ROOFS", u"m3 a year landing on solid + glass panels; slats let it through")
    vmax = max([a["closed"] * RAIN_MM / 1000.0 for a in agg.values()] + [1.0])
    bars(S, gx(3), TOP - 26.0, 70.0, [(TYPES.get(k, u"unmatched"), [(a["closed"] * RAIN_MM / 1000.0, WATER)],
                                       u"%.0f m3" % (a["closed"] * RAIN_MM / 1000.0)) for k, a in agg.items()], vmax, u"m3")
    S.text(gx(3), TOP - 26.0 - len(agg) * 9.0 - 2.0, u"total %.0f m3 a year on %.0f m2 of panels, %.1f mm a year" % (
        tot["closed"] * RAIN_MM / 1000.0, tot["closed"], RAIN_MM), 2.0, True)
    # A3 trees
    panel_title(S, gx(6), TOP, u"C", u"TREES", u"roof carried by one tree")
    rows = [(TYPES.get(k, u"unmatched"), [(a["modules"] * M * M / a["trees"] if a["trees"] else 0.0, G2)],
             u"%.0f m2 / tree  (%d trees)" % (a["modules"] * M * M / a["trees"] if a["trees"] else 0.0, a["trees"])) for k, a in agg.items()]
    bars(S, gx(6), TOP - 26.0, 55.0, rows, max([r[1][0][0] for r in rows] + [1.0]), u"m2")
    b = D["beams"]
    if b["branches"] + b["frame"] + b["slats"]:
        S.text(gx(6), TOP - 26.0 - len(agg) * 9.0 - 2.0, u"%d trees  %d branches  %d frame members  %d slats" % (
            tot["trees"], b["branches"], b["frame"], b["slats"]), 2.0, True)
    else:                                     # v1.2: beam widths not read in Archicad: total only
        S.text(gx(6), TOP - 26.0 - len(agg) * 9.0 - 2.0, u"%d trees  %d beams (branches, frame, slats)" % (
            tot["trees"], sum(b.values())), 2.0, True)
    # A4 use
    panel_title(S, gx(9), TOP, u"D", u"USES", u"roof area per use (marked masterplan)")
    rows = [(TYPES.get(k, u"unmatched"), [(a["modules"] * M * M, {"B": DECK, "C": WATER, "G": GREEN}.get(k, SERVICE))],
             u"%.0f m2  %d %s  %d modules" % (a["modules"] * M * M, a["n"], u"canopy" if a["n"] == 1 else u"canopies", a["modules"])) for k, a in agg.items()]
    bars(S, gx(9), TOP - 26.0, 40.0, rows, max([r[1][0][0] for r in rows] + [1.0]), u"m2")
    S.text(gx(9), TOP - 26.0 - len(agg) * 9.0 - 2.0, u"total %.0f m2, %d modules of %.0f m" % (plan, tot["modules"], M), 2.0, True)
    return agg, tot, plan


def can_type(D, k):
    return (D["canopies"].get(k) or {}).get("type", u"?") if k else u"?"


def stage_layout():
    D = json.load(open(sf("counts")))
    src, V = build_values()
    V.update(dict((k, v) for k, v in D["values"].items() if k not in V))
    fp = sf("layout3")                        # v1.2: own state file for the CAN-03 layout
    st = json.load(open(fp)) if os.path.exists(fp) else {}
    found = [d for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name") == LAYOUT]
    if found and not st.get("db"):
        st = {"db": found[0]["databaseId"], "els": []}
    if not st.get("db"):
        ld = {"layoutName": LAYOUT, "paperWidth": SHEET[0], "paperHeight": SHEET[1], "position": "last",
              "layoutParameters": {"leftMargin": 10, "rightMargin": 10, "topMargin": 10, "bottomMargin": 10,
                                   "doNotIncludeInNumbering": True}}
        try:
            r = t("CreateLayout", {"layoutsData": [dict(ld, masterLayoutName=MASTER)]})
        except Exception as ex:
            log("FLAG blank master %s not made (%s): template master used" % (MASTER, str(ex)[:120]))
            r = t("CreateLayout", {"layoutsData": [ld]})
        lay = (r.get("databases") or r.get("layouts") or [r])[0]
        st = {"db": lay.get("databaseId"), "els": []}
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
    t("ChangeWindow", {"databaseId": db})
    S = Sheet()
    S.text(gx(0), 393.0, u"CANOPIES", 9.0, True)
    S.text(gx(0) + 72.0, 393.5, u"how they are made: rules and numbers", 4.0)   # v1.6: was +62, title is ~66 mm wide
    S.rect(gx(0), 389.0, gr(11), 389.5, G3)
    S.rect(gx(0), 225.5, gr(11), 226.0, G3)
    S.rect(gx(0), 123.5, gr(11), 124.0, G3)
    # 3D pictures (made by the pictures stage, put into these boxes by the pdf stage)
    pj = json.load(open(sf("pictures"))) if os.path.exists(sf("pictures")) else {"pics": {}}
    pw = (gr(11) - gx(7) - 12.0) / 3.0
    boxes = {"hero": (gx(0), 230.0, gr(6), 382.0)}
    hg = os.path.exists(os.path.join(OUT_DIR, "%s_%s.png" % (COPY_NAME, HERO_GROUND)))
    caps = {"hero": u"sample canopy on its ground, Archicad 3D" if hg else
            u"canopy %s%s, %s use, Archicad 3D" % (can_type(D, pj.get("hero")), pj.get("hero") or u"", TYPES.get(can_type(D, pj.get("hero")), u"?"))}
    for i, (k, lab) in enumerate(((u"solid", u"Solid panel"), (u"glass", u"Glazed panel"), (u"sliced", u"Sliced panel"))):
        x0 = gx(7) + i * (pw + 6.0)
        boxes["panel_" + k] = (x0, 304.0, x0 + pw, 372.0)
        caps["panel_" + k] = lab
    for k, (L, B, R, T) in boxes.items():
        if k == "hero":
            S.text(L, 385.0, caps[k], 2.2)
        else:
            S.text((L + R) / 2.0, 379.0, caps[k], 3.4, True, "CenterBottom")
        if k not in pj.get("pics", {}) and not os.path.exists(os.path.join(OUT_DIR, "%s_%s.png" % (COPY_NAME, k))):   # v1.2: no placeholder under a made picture
            S.pline([(L, B), (R, B), (R, T), (L, T)], G3, 0.2, True)
            S.text((L + R) / 2.0, (B + T) / 2.0, u"[3D picture %s: run the pictures stage of bergama_canopy_rules_board_v1_6.py]" % k, 1.8, False, "CenterBottom")
            log("FLAG picture %s missing: labelled placeholder on the board" % k)
    st["boxes"] = boxes
    draw_tree(S, V, gx(7), 296.0, 232.0)
    draw_slats(S, V, gx(9) + 6.0, 296.0, 232.0)
    n_kept, n_trees = draw_strip(S, V, 220.0, 128.0)
    log("rule strip: example outline, %d modules kept, %d trees" % (n_kept, n_trees))
    agg, tot, plan = draw_analyses(S, V, D)
    S.text(gr(11), 6.0, u"BERGAMA  Selinos riverfront  |  %s  |  structure drawn, not engineered" % time.strftime("%d %b %Y"), 1.8,
           False, "RightBottom")
    fill = None
    try:
        for a in t("GetAttributesByType", {"attributeType": "Fill"})["attributes"]:
            if a.get("name") in (u"Foreground", u"Solid Fill", u"Solid"):
                fill = a["attributeId"]
                break
    except Exception as ex:
        log("fills not read: %s" % str(ex)[:120])
    if fill:
        for h in S.h:
            h["fillId"] = fill
    else:
        log("FLAG no solid fill attribute found: hatches use the current fill")
    for part in chunks(S.h, 500):
        r = t("CreateHatches", {"hatchesData": part, "databaseId": db})
        ok = [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        st["els"] += ok
        if len(ok) != len(part):
            log("FLAG hatches: %d of %d made: %s" % (len(ok), len(part), json.dumps(r)[:300]))
    r = t("CreateTexts", {"textsData": S.tx, "databaseId": db})
    ok = [e["elementId"] for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
    st["els"] += ok
    log("layout: %d hatches, %d texts placed (%d asked)" % (len(st["els"]) - len(ok), len(ok), len(S.h) + len(S.tx)))
    json.dump(st, open(fp, "w"))
    # METHODS.txt: every number on the board, its method and source (none of this is printed on the board)
    sp = V["CAN_TREE_SLAT_SP"]
    lines = [u"Canopy rule board v1.6  %s  rule values: %s" % (time.strftime("%Y-%m-%d %H:%M"), src), u"",
             u"RULES (values read from the AcBuild script named above):",
             u" module %.1f m, kept >= %.0f %% inside (CAN_SQ_M, CAN_SQ_KEEP); pattern %s (CAN_SQ_REPEAT)" % (V["CAN_SQ_M"], V["CAN_SQ_KEEP"] * 100, "/".join(V["REPEAT"])),
             u" trunk %.2f m, split %.2f m (ASSUMED in AcBuild), branches %.2f m (ASSUMED), rim %.2f m (ASSUMED, Aras OK 11 Dec), frame %.2f m (ASSUMED)" % (
                 V["CAN_SQ_COL_D"], V["CAN_TREE_SPLIT_M"], V["CAN_TREE_BR_W"], V["CAN_SQ_EDGE_M"], V["CAN_SQ_FR_H"]),
             u" centre rise = M/2 x tan(max slope) = %.2f m (calculated)" % (V["CAN_SQ_M"] / 2 * math.tan(math.radians(V["CAN_MAX_DEG"]))),
             u" slats %.0f x %.0f mm every %.1f m (Aras 12 Dec 13:19 UTC '1meter'); headroom %.2f m = DfT Inclusive Mobility 2021 s.3.2 (as AcBuild CAN_CLEAR_M)" % (
                 V["CAN_SLAT_W"] * 1000, V["CAN_SLAT_H"] * 1000, sp, V["CAN_CLEAR_M"]),
             u" the rule strip outline is an EXAMPLE shape, not a masterplan canopy; its kept squares come from the same >= keep test.", u"",
             u"SUN (calculated): noon altitude = 90 - latitude + declination; latitude %.5f N = site point, DATA_REGISTER.md CL-02;" % SITE_LAT,
             u" declination +/-%.2f deg at the solstices. 21 Jun %.1f deg, 21 Dec %.1f deg." % (DECL, sun_alt(DECL), sun_alt(-DECL)),
             u" slat shade share: sun across the slats (w + h / tan alt) / spacing; sun along the slats w / spacing. Glass counted as no shade (no glass spec).",
             u" Jun across %.0f %%, along %.0f %%; Dec across %.0f %%, along %.0f %%. Noon only; diffuse light and other hours not counted." % (
                 slat_share(V, sun_alt(DECL)) * 100, slat_share(V, sun_alt(DECL), False) * 100, slat_share(V, sun_alt(-DECL)) * 100, slat_share(V, sun_alt(-DECL), False) * 100), u"",
             u"RAIN (calculated): panel plan area x %.1f mm a year (Bergama 1991-2020 normal, DATA_REGISTER.md 'Average precipitation': \"Bergama: 619.6 mm a year (1991-2020).\")." % RAIN_MM,
             u" Panel plan areas = Archicad quantity contourArea of each roof element in the copy; slatted triangles have no roof element (rain passes).",
             u" No gutter / downpipe is designed: the board shows only where rain lands.", u"",
             u"COUNTS (from the copy %s.pln): modules = closed panel area / (M^2 / 2), because every X module carries two glass quarters" % COPY_NAME,
             u" and every D module one solid half; trees = Column elements; beams split by section width (slat %.2f, branch %.2f, frame others)." % (V["CAN_SLAT_W"], V["CAN_TREE_BR_W"]),
             u" types B/C/G: each canopy matched to the nearest masterplan canopy centre (Aras's marked masterplan 12 Dec 19:46 UTC).", u""]
    for k, a in agg.items():
        lines.append(u" %s %-17s canopies %2d  trees %4d  modules %5d  plan %8.1f m2  glass %7.1f  solid %7.1f  other %6.1f  rain %6.1f m3/yr" % (
            k, TYPES.get(k, u"unmatched"), a["n"], a["trees"], a["modules"], a["modules"] * V["CAN_SQ_M"] ** 2, a["glass"], a["solid"], a["other"],
            a["closed"] * RAIN_MM / 1000.0))
    lines.append(u" beams: %s; roof panels by area: %s" % (json.dumps(D["beams"]), json.dumps(D["panels"])))
    os.makedirs(OUT_DIR, exist_ok=True)
    open(os.path.join(OUT_DIR, "METHODS.txt"), "w", encoding="utf-8").write(u"\n".join(lines))
    log("METHODS.txt written")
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
        t("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(OUT_DIR, "%s_preview.png" % COPY_NAME), "entireDrawing": True})
        log("preview PNG from the layout window")
    else:
        log("FLAG layout not found in the Layout Book: no preview PNG")


# ---------------- stage: pdf ----------------
def _trim(fitz, png, pad=0.04):
    """v1.2: the 3D PNG cut to what differs from its background (the top-left pixel), plus a 4 % margin,
    so the canopy fills its box (v1.1 hero: a small canopy in a large empty sky)"""
    pix = fitz.Pixmap(png)
    try:
        if pix.alpha:
            pix = fitz.Pixmap(pix, 0)
        w, h, n, sm = pix.width, pix.height, pix.n, pix.samples
        bg = sm[0:n]
        x0, y0, x1, y1 = w, h, -1, -1
        for y in range(0, h, 3):
            row = y * pix.stride
            for x in range(0, w, 3):
                o = row + x * n
                px = sm[o:o + n]
                if max(abs(px[i] - bg[i]) for i in range(n)) > 12:
                    x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
        if x1 < 0:
            return pix
        m = int(max(x1 - x0, y1 - y0) * pad)
        r = fitz.IRect(max(0, x0 - m), max(0, y0 - m), min(w, x1 + m), min(h, y1 + m))
        sub = fitz.Pixmap(pix.colorspace, r, False)
        sub.copy(pix, r)
        sub.set_origin(0, 0)
        log("picture %s trimmed to %dx%d of %dx%d px" % (os.path.basename(png), r.width, r.height, w, h))
        return sub
    except Exception as ex:
        log("picture %s not trimmed: %s" % (os.path.basename(png), str(ex)[:100]))
        return pix
def stage_pdf():
    sets = [s.get("name") for s in t("GetPublisherSets").get("publisherSets", [])]
    ps = next((s for s in sets if "layout" in (s or "").lower()), sets[0])
    pub = []

    def walk(n):
        ni = n.get("navigatorItem", n)
        pub.append(ni)
        for c in ni.get("children", []) or []:
            walk(c)
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": "PublisherSets", "name": ps}})["navigatorTree"]["rootItem"])
    sel = [ni["navigatorItemId"] for ni in pub if ni.get("name") == LAYOUT]
    if not sel:
        raise RuntimeError("STOP: layout %s not in publisher set %r" % (LAYOUT, ps))
    t0 = time.time()
    r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT_DIR,
                                  "selectedNavigatorItemIds": [{"navigatorItemId": sel[0]}]}, timeout=1800.0)
    log("published %r -> %s: %s" % (ps, OUT_DIR, json.dumps(r)[:300]))
    out = os.path.join(OUT_DIR, "%s_A2.pdf" % COPY_NAME)
    try:
        import fitz
        got = [p for p in (r.get("writtenFiles") or []) if p.lower().endswith(".pdf")]
        if not got:
            for root_, _d, fs in os.walk(OUT_DIR):
                got += [os.path.join(root_, x) for x in fs if x.lower().endswith(".pdf") and x != os.path.basename(out)
                        and os.path.getmtime(os.path.join(root_, x)) >= t0 - 5]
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
        if not os.path.exists(out):
            log("FLAG no A2 page found in the published PDF(s)")
            return
        # the 3D PNGs into their boxes (paper mm -> PDF points, y from the top), keeping their proportions
        boxes = (json.load(open(sf("layout3"))) or {}).get("boxes") or {}
        pics = (json.load(open(sf("pictures"))) if os.path.exists(sf("pictures")) else {}).get("pics") or {}
        hgp = os.path.join(OUT_DIR, "%s_%s.png" % (COPY_NAME, HERO_GROUND))
        if os.path.exists(hgp):                # v1.3: the sample canopy on its ground replaces the hero
            pics["hero"] = hgp
        d = fitz.open(out)
        pg = d[0]
        k = 72.0 / 25.4
        n = 0
        for name, (L, B, R, T) in boxes.items():
            png = pics.get(name)
            if png and os.path.exists(png):
                pg.insert_image(fitz.Rect(L * k, (SHEET[1] - T) * k, R * k, (SHEET[1] - B) * k), pixmap=_trim(fitz, png) if name == "hero" else fitz.Pixmap(png), keep_proportion=True)   # v1.3: panels untrimmed (same scale)
                n += 1
            else:
                log("FLAG %s: no PNG, its box keeps the placeholder" % name)
        d.save(out + ".tmp.pdf")
        d.close()
        os.replace(out + ".tmp.pdf", out)
        log("board PDF: %s (%d of %d 3D pictures placed)" % (out, n, len(boxes)))
    except ImportError:
        log("PyMuPDF missing: the board is the A2 page of the published PDF in " + OUT_DIR)


STAGES = ("count", "pictures", "layout", "pdf")


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    try:
        if "copy" in sys.argv[1:]:
            log("Bergama canopy rule board v1.6  %s  stage copy" % time.strftime("%Y-%m-%d %H:%M:%S"))
            stage_copy()
            return
        find_port()
        if "hero" in sys.argv[1:]:
            log("Bergama canopy rule board v1.6  %s  stage hero" % time.strftime("%Y-%m-%d %H:%M:%S"))
            nm = t("GetProjectInfo").get("projectName") or ""
            if SAMPLE_NAME.lower() not in nm.lower():
                raise RuntimeError("STOP: the open project is %r, not %s (run 'copy' first, then open the sample copy)" % (nm, SAMPLE_NAME))
            stage_hero()
            return
        st = [a for a in sys.argv[1:] if a in STAGES] or list(STAGES)
        log("Bergama canopy rule board v1.6  %s  stages %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), st))
        nm = t("GetProjectInfo").get("projectName") or ""
        if COPY_NAME.lower() not in nm.lower():
            raise RuntimeError("STOP: the open project is %r, not %s (run 'copy' first, then open the copy)" % (nm, COPY_NAME))
        PROJ[0] = os.path.splitext(nm)[0]
        os.makedirs(OUT_DIR, exist_ok=True)
        try:
            t("SetDialogAutoClose", {"enabled": True})
        except Exception:
            pass
        for s in st:
            globals()["stage_" + s]()
            t("SaveProject")
            log("saved after %s" % s)
    finally:
        with open(os.path.join(LOG_DIR, "canopy_rules_board_%s.txt" % time.strftime("%Y-%m-%d_%H%M")), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
