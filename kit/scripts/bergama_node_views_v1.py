# -*- coding: utf-8 -*-
"""Bergama node perspectives v1 (13 Dec 2026): two Archicad perspectives per node N1-N6 from the open MASTER, saved as
PNG for Aras to pick the one that goes on the urban board B2.

Aras 13 Dec 08:55 UTC: "use that pln file to get perspectives in project for each node get 2 of them and put it in chat
so i can pick which one we will continue to put in board" (that pln = the master Bergama_AC_v2.20ch.pln).
Per node (box centre = urban board svg v1.8 NODES, Aras's marked locations):
  A  aerial from across the river: camera 160 m out on the land side of the river axis, 110 m over the ground, 45 deg cone
  B  low aerial along the river: camera 120 m upstream, 35 m over the ground, 60 deg cone
River axis = his masterplan's long axis (SVG x, -49.9 deg in survey, MasterplanBase v1.25 matrix).
Ground z = top of the smallest mesh / slab 3D box holding the point (FLAG + 60 m when none).
Nothing is drawn, saved or changed in the model; only the 3D window's camera moves (the project is NOT saved).
  py -3 bergama_node_views_v1.py [--port N]
Writes Downloads/Bergama/output/urban_board/views/N1_A.png ... N6_B.png; log logs/node_views_<time>.txt
"""
import json, math, os, sys, time, urllib.request

ROOT = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")
OUT = os.path.join(ROOT, "output", "urban_board", "views")
LOGD = os.path.join(ROOT, "logs")
NODES = [("N1", (29765.68, 32609.39)), ("N2", (29837.03, 32320.73)), ("N3", (29996.78, 32215.35)),
         ("N4", (30215.83, 31892.75)), ("N5", (30541.72, 31403.05)), ("N6", (31244.93, 30881.12))]
ALONG = (0.6438, -0.7652)          # downstream unit vector in survey (SVG x axis of his masterplan)
ACROSS = (0.7652, 0.6438)          # left of downstream
SHOTS = (("A", "across", 160.0, 110.0, 45.0), ("B", "along", 120.0, 35.0, 60.0))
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
            if _post({"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                return p
        except Exception:
            continue
    raise SystemExit("STOP: no Archicad on ports 19723-19743")


def origin():
    for p in (os.path.join(ROOT, "Project Files", "output", "linked_buildings", "master_links.json"),
              os.path.join(ROOT, "output", "linked_buildings", "master_links.json")):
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
    log("Bergama node views v1  %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    nm = t("GetProjectInfo").get("projectName") or ""
    low = nm.lower()
    if "bergama_ac" not in low or any(s in low for s in ("_proposal", "_context", "_canopies", "canopy_sample")):
        raise SystemExit("STOP: the open project is %r, not the Bergama_AC master" % nm)
    log("project: %s" % nm)
    O = origin()
    boxes = ground_boxes()
    open_3d()
    try:
        t("ShowAllIn3D")
    except Exception:
        pass
    base = t("Get3DProjectionSettings")
    sun = (base.get("perspective") or {}).get("sun")
    n_ok = 0
    for k, cs in NODES:
        c = (cs[0] - O[0], cs[1] - O[1])
        gz = ground_z(boxes, c[0], c[1])
        if gz is None:
            log("FLAG %s: no ground box under the node centre: ground z 60 m" % k)
            gz = 60.0
        for tag, way, back, h, cone in SHOTS:
            d = ACROSS if way == "across" else ALONG
            cam = (c[0] + d[0] * back, c[1] + d[1] * back) if way == "across" else (c[0] - d[0] * back, c[1] - d[1] * back)
            cz = ground_z(boxes, cam[0], cam[1])
            cz = gz if cz is None else max(cz, gz)
            pp = {"cameraPosition": {"x": cam[0], "y": cam[1], "z": cz + h},
                  "targetPosition": {"x": c[0], "y": c[1], "z": gz},
                  "distance": math.hypot(c[0] - cam[0], c[1] - cam[1]),
                  "azimuth": math.degrees(math.atan2(c[1] - cam[1], c[0] - cam[0])),
                  "viewCone": cone, "rollAngle": 0.0, "isTwoPointPersp": False}
            if sun:
                pp["sun"] = sun
            try:
                t("Set3DProjectionSettings", {"perspective": pp})
                try:
                    t("RebuildView")
                except Exception:
                    pass
                png = os.path.join(OUT, "%s_%s.png" % (k, tag))
                t("SaveCurrentWindowAsImage", {"imageFilePath": png})
                n_ok += 1
                log("%s_%s: camera %.0f,%.0f z %.1f -> node z %.1f (%s, %.0f m back, %.0f m up, cone %.0f)"
                    % (k, tag, cam[0], cam[1], cz + h, gz, way, back, h, cone))
            except Exception as ex:
                log("FLAG %s_%s: %s" % (k, tag, str(ex)[:200]))
    log("views saved: %d of 12 -> %s (project not saved)" % (n_ok, OUT))


if __name__ == "__main__":
    try:
        main()
    except SystemExit as ex:
        log(str(ex))
    os.makedirs(LOGD, exist_ok=True)
    open(os.path.join(LOGD, "node_views_%s.txt" % time.strftime("%Y%m%d_%H%M%S")), "w", encoding="utf-8").write("\n".join(LOG))
