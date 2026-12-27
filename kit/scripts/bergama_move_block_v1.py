"""Bergama: move ONE block of a building as a whole, unchanged, v1 (13 Dec 2026).

Aras 13 Dec 13:31 UTC ("yes do it that way"): in the single N6 file (v105) the public block moves as one piece so its
place relative to the lab matches the masterplan. Only a TRANSLATION (Tapir MoveElements); doors / windows / skylights
are not listed because they move with their walls.

Run (file open in Archicad, back it up first):
    py -3 bergama_move_block_v1.py --project Bergama_N6_building_v105 --box -490 5 -400 40 --dx 10.0 --dy -2.0
    add --dry to only list what would move.
Check: the log lists elements per type and the vector; afterwards the block's 3D box is the old one + (dx, dy).
"""
import json, os, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
TYPES = ["Wall", "Slab", "Roof", "Column", "Beam", "Zone", "Object", "Lamp", "Stair", "Railing", "CurtainWall", "Shell",
         "Morph", "Mesh", "Opening", "Label", "Hatch", "Line", "PolyLine", "Text", "Dimension"]
URL = None
LOG = []


def log(s):
    LOG.append(s)
    print(s.encode("ascii", "replace").decode())


def _post(body, timeout=600.0):
    req = urllib.request.Request(URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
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


def arg(k, cast=str, n=1):
    if k not in sys.argv:
        return None
    i = sys.argv.index(k)
    v = [cast(x) for x in sys.argv[i + 1:i + 1 + n]]
    return v if n > 1 else v[0]


def find(project):
    global URL
    for p in range(19723, 19745):
        URL = "http://127.0.0.1:%d" % p
        try:
            if not _post({"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                continue
            nm = os.path.splitext(t("GetProjectInfo").get("projectName") or "")[0]
        except Exception:
            continue
        if nm.lower() == project.lower():
            return p
    raise SystemExit("STOP: no open Archicad project named exactly '%s'. Nothing changed." % project)


def boxes(els):
    out = []
    for i in range(0, len(els), 300):
        part = els[i:i + 300]
        try:
            bb = t("Get3DBoundingBoxes", {"elements": part}).get("boundingBoxes3D") or []
        except Exception:
            bb = []
        if not any((b or {}).get("boundingBox3D") for b in bb):
            try:
                bb = [{"boundingBox3D": (b or {}).get("boundingBox2D")} for b in
                      (t("Get2DBoundingBoxes", {"elements": part}).get("boundingBoxes2D") or [])]
            except Exception:
                bb = [{}] * len(part)
        out += bb + [{}] * (len(part) - len(bb))
    return out


def main():
    project, box = arg("--project"), arg("--box", float, 4)
    dx, dy = arg("--dx", float), arg("--dy", float)
    if not project or not box or dx is None or dy is None:
        raise SystemExit("STOP: give --project NAME --box x0 y0 x1 y1 --dx DX --dy DY. Nothing changed.")
    port = find(project)
    log("move block v1  %s  project %s  port %d  box %s  vector (%.3f, %.3f)" % (time.strftime("%Y-%m-%d %H:%M:%S"), project, port, box, dx, dy))
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    sel = []
    for ty in TYPES:
        try:
            els = t("GetElementsByType", {"elementType": ty}).get("elements") or []
        except Exception:
            continue
        n = 0
        for e, b in zip(els, boxes(els)):
            q = (b or {}).get("boundingBox3D") or {}
            if "xMin" not in q:
                continue
            cx, cy = (q["xMin"] + q["xMax"]) / 2, (q["yMin"] + q["yMax"]) / 2
            if box[0] <= cx <= box[2] and box[1] <= cy <= box[3]:
                sel.append(e)
                n += 1
        if n:
            log("  %s: %d" % (ty, n))
    log("elements to move: %d" % len(sel))
    if "--dry" in sys.argv or not sel:
        log("dry run / nothing selected: nothing moved")
        return
    done = 0
    for i in range(0, len(sel), 200):
        r = t("MoveElements", {"elementsWithMoveVectors": [{"elementId": e["elementId"], "moveVector": {"x": dx, "y": dy, "z": 0.0}}
                                                            for e in sel[i:i + 200]]})
        res = r.get("executionResults") or []
        done += sum(1 for x in res if isinstance(x, dict) and x.get("success") is not False) if res else len(sel[i:i + 200])
    log("moved %d of %d" % (done, len(sel)) + ("" if done == len(sel) else "  FLAG"))
    t("SaveProject")
    log("saved")
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    with open(os.path.join(ROOT, "logs", "move_block_%s_%s.txt" % (project, time.strftime("%Y-%m-%d_%H%M"))), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
