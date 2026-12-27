# -*- coding: utf-8 -*-
"""Bergama node perspectives v2.8 (13 Dec 2026): ONE Archicad perspective per node N1-N6 from the open MASTER, from the
river side toward the node's design, for the urban board B2.

NEW IN v2.8 (final-master run 13 Dec: N6_v2 showed no building; laptop check: N6 v105 is linked fine, lab at model
x 700-780, y -698..-623, public block x 900-947, y -892..-834; v2.7 aimed at the old N6 spot, now a filled pit): N6 target =
middle of lab + public block (survey 31130, 31040), same view direction as v2.7 (from the canal side), 300 m back, 70 m up,
so both bodies are in the frame. Else = v2.7.

v2.7 (Aras 12:03 UTC "N4 should be more far back"): N4 camera pulled back on the same line, 90 m from the
canopy (v2.6: 45 m), 40 m up so it looks over the east-bank houses. Else = v2.6.

v2.6 (Aras 11:22 UTC "in n1 also needs to have canal in frame"): N1 camera pulled back on the same line to
220 m from the buildings (the canal is 89 m out; v2 stood just past it at 104 m, so the canal fell under the frame),
55 m up. N4, N6 = v2.5. Else = v2.5.

v2.5: N4 target corrected to the west-bank canopy itself (30229.3, 31890.7; v2-v2.4 aimed at a point on the
EAST bank among the houses), camera over the far (east) water edge 45 m from the canopy, 20 m up, so the canal is the
foreground and the houses are behind the camera. N6 camera 250 m back on the same line, 60 m up (v2.4 at 170 m left the
canal below the frame). Else = v2.4.

v2.4 (Aras 10:55 UTC "5 can be also taken from more back to show canal also in 6"): N5 camera pulled back on
the same line to the far bank, 150 m from the buildings (v2: 84 m), 40 m up, so the canal is in the foreground; N6 =
v2.3 line, 170 m back (74 m past the water centre), 45 m up to look down onto the canal. N4 = v2.2. Else = v2.3.

v2.3 (Aras 10:54 UTC "N6 can be taken from more back its too much close"): N6 camera pulled back on the same
line, 170 m from the building (v2: 111 m), 40 m up (v2: 25 m). N4 = v2.2. Else = v2.2.

v2.2: N4 camera 45 m from the canopy (at the far-bank water edge, clear of the context houses that filled the
v2.1 picture), 30 m up. Else = v2.1.

v2.1: N4 camera moved to the far bank (v2 stood just behind the west-bank canopy, the roof filled half the
picture): 70 m from the canopy straight across the canal, 15 m up, looking back at it. Else = v2.

Aras 13 Dec 10:07 UTC on the v1 pictures: "Each image should be taken from the river side eye to buildings, n2 needs to be
more close up in second image little more right slide, 3 also more turn right camera from river above to canopy and
historical building, n4 again need to be on other side of canal facing to kanopi in second image, n5 first image should
be also from canal side to design facing, 6 second image also canal side to design. You can take out the other."
Cameras (survey m; targets read on his masterplan: N1 = the N1 footprints' middle, N2 = heritage square, N3 = middle of
the west canopy and the red historic building, N4 = west-bank canopy, N5 = N5 buildings, N6 = N6 building middle):
  N1, N5, N6  over the water centre nearest the design, 15 m further from it, looking at it
  N2          v1 B camera 50 m closer and slid 25 m right (target slid with it), 28 m up
  N3          over the water downstream of the canopy, 30 m up, looking at canopy + historic building
  N4          across the canal from the canopy (45 m past the water centre), 15 m up, looking at the canopy
Water centre = middle of the two banks of the water picture (ana_su) in his masterplan 123-son.
Only the master is used: the open project's name must be Bergama_AC_v<version> with no suffix (v1 once shot a copy).
Nothing is drawn, saved or changed in the model; only the 3D window's camera moves (the project is NOT saved).
  py -3 bergama_node_views_v2_7.py [--port N] [--only N4]
Writes Downloads/Bergama/output/urban_board/views/N1_v2.png ... N6_v2.png; log logs/node_views_v2_<time>.txt
"""
import json, math, os, re, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board", "views")
LOGD = os.path.join(ROOT, "logs")
# key, camera (survey x, y), target (survey x, y), camera height over the ground under it (m), view cone (deg)
SPEC = [("N1", (29549.80, 32547.70), (29756.40, 32623.40), 55.0, 60.0),
        ("N2", (29773.30, 32358.70), (29816.60, 32304.80), 28.0, 60.0),
        ("N3", (30027.50, 32138.50), (29941.85, 32252.10), 30.0, 60.0),
        ("N4", (30167.90, 31824.90), (30229.30, 31890.70), 40.0, 60.0),
        ("N5", (30449.60, 31314.30), (30565.00, 31410.00), 40.0, 60.0),
        ("N6", (30873.80, 30884.00), (31130.00, 31040.00), 70.0, 60.0)]
MASTER = re.compile(r"^bergama_ac_v[0-9.]+[a-z]*$")
LOG = []
URL = [None]


def log(s):
    LOG.append(s)
    print(s, flush=True)


def _post(body, timeout=600.0):
    req = urllib.request.Request(URL[0], json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as f:
        return json.loads(f.read().decode("utf-8"))


def t(name, params=None):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
    if params is not None:
        p["addOnCommandParameters"] = params
    r = _post({"command": "API.ExecuteAddOnCommand", "parameters": p})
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
            if not _post({"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                continue
            nm = (t("GetProjectInfo").get("projectName") or "").strip()
            log("port %d: %s" % (p, nm))
            if MASTER.match(nm.lower()):
                return p
        except Exception:
            continue
    raise SystemExit("STOP: no Archicad with the master (Bergama_AC_v<version>) open on ports 19723-19743")


def origin():
    for p in (os.path.join(ROOT, "cached", "linked_buildings", "master_links.json"),
              os.path.join(ROOT, "cached", "linked_buildings", "master_links.json")):
        if os.path.exists(p):
            o = json.load(open(p, encoding="utf-8")).get("origin")
            if o:
                log("origin %s from %s" % (o, p))
                return tuple(o)
    log("FLAG master_links.json not found: origin 30300, 31800 (AcBuild default)")
    return (30300.0, 31800.0)


def ground_boxes():
    ids = []
    for ty in ("Mesh", "Slab"):
        ids += t("GetElementsByType", {"elementType": ty}).get("elements", [])
    if not ids:
        log("no meshes / slabs by type: reading all elements")
        alle = t("GetAllElements").get("elements", [])
        for i in range(0, len(alle), 1000):
            ty = t("GetTypesOfElements", {"elements": alle[i:i + 1000]}).get("typesOfElements", [])
            for el, e in zip(alle[i:i + 1000], ty):
                e = e.get("typeOfElement", e) if isinstance(e, dict) else {}
                if e.get("elementType") in ("Mesh", "Slab"):
                    ids.append(el)
    boxes = []
    for i in range(0, len(ids), 500):
        r = t("Get3DBoundingBoxes", {"elements": ids[i:i + 500]})
        boxes += [b.get("boundingBox3D") for b in r.get("boundingBoxes3D", []) if isinstance(b, dict) and b.get("boundingBox3D")]
    log("ground boxes: %d meshes + slabs" % len(boxes))
    return boxes


def ground_z(boxes, x, y):
    hit = [b for b in boxes if b["xMin"] <= x <= b["xMax"] and b["yMin"] <= y <= b["yMax"]]
    if not hit:
        return None
    b = min(hit, key=lambda b: (b["xMax"] - b["xMin"]) * (b["yMax"] - b["yMin"]))
    return b["zMax"]


def open_3d():
    pm = []

    def walk(n):
        ni = n.get("navigatorItem", n)
        pm.append(ni)
        for c in ni.get("children", []) or []:
            walk(c)
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": "ProjectMap"}})["navigatorTree"]["rootItem"])
    it = next((ni for ni in pm if ni.get("type") == "Perspective3DItem"), None) or \
        next((ni for ni in pm if ni.get("type") == "Axonometry3DItem"), None)
    if not it:
        raise SystemExit("STOP: no 3D item in the Project Map")
    t("ChangeWindow", {"navigatorItemId": it["navigatorItemId"]})
    log("3D window: %s" % it.get("name"))


def main():
    os.makedirs(OUT, exist_ok=True)
    find_port()
    log("Bergama node views v2.7  %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    nm = t("GetProjectInfo").get("projectName") or ""
    low = nm.lower()
    if not MASTER.match(low):
        raise SystemExit("STOP: the open project is %r, not the Bergama_AC master" % nm)
    log("project: %s" % nm)
    O = origin()
    try:                       # v2.8b (laptop 13 Dec): from a section / layout window the element reads fail: floor plan first
        t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    except Exception as ex:
        log("FLAG floor plan window: %s" % str(ex)[:160])
    boxes = ground_boxes()
    open_3d()
    try:
        t("ShowAllIn3D")
    except Exception:
        pass
    base = t("Get3DProjectionSettings")
    sun = (base.get("perspective") or {}).get("sun")
    n_ok = 0
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    for k, cs, ts, h, cone in SPEC:
        if only and k not in only:
            continue
        cam = (cs[0] - O[0], cs[1] - O[1])
        tg = (ts[0] - O[0], ts[1] - O[1])
        gz = ground_z(boxes, tg[0], tg[1])
        if gz is None:
            log("FLAG %s: no ground box under the target: ground z 60 m" % k)
            gz = 60.0
        cz = ground_z(boxes, cam[0], cam[1])
        if cz is None:
            log("FLAG %s: no ground box under the camera: target ground used" % k)
            cz = gz
        pp = {"cameraPosition": {"x": cam[0], "y": cam[1], "z": cz + h},
              "targetPosition": {"x": tg[0], "y": tg[1], "z": gz + 3.0},
              "distance": math.hypot(tg[0] - cam[0], tg[1] - cam[1]),
              "azimuth": math.degrees(math.atan2(tg[1] - cam[1], tg[0] - cam[0])),
              "viewCone": cone, "rollAngle": 0.0, "isTwoPointPersp": False}
        if sun:
            pp["sun"] = sun
        try:
            t("Set3DProjectionSettings", {"perspective": pp})
            try:
                t("RebuildView")
            except Exception:
                pass
            png = os.path.join(OUT, "%s_v2.png" % k)
            t("SaveCurrentWindowAsImage", {"imageFilePath": png})
            n_ok += 1
            log("%s_v2: camera %.0f,%.0f z %.1f -> target %.0f,%.0f z %.1f (%.0f m away, %.0f m up, cone %.0f)"
                % (k, cam[0], cam[1], cz + h, tg[0], tg[1], gz + 3.0, pp["distance"], h, cone))
        except Exception as ex:
            log("FLAG %s_v2: %s" % (k, str(ex)[:200]))
    log("views saved: %d of 6 -> %s (project not saved)" % (n_ok, OUT))


if __name__ == "__main__":
    try:
        main()
    except SystemExit as ex:
        log(str(ex))
    os.makedirs(LOGD, exist_ok=True)
    open(os.path.join(LOGD, "node_views_v2_%s.txt" % time.strftime("%Y%m%d_%H%M%S")), "w", encoding="utf-8").write("\n".join(LOG))
