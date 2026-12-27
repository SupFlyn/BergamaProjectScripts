# -*- coding: utf-8 -*-
"""Bergama N6: a zone label for EVERY zone in the OPEN N6 file, no rebuild (v1, 10 Dec 2026).

Why (Aras 10 Dec 10:14 UTC): "i need all the labels for each zone", "please update the current drawing for that".
Building v38 / v39 gave the framed Archicad zone label only to rooms where the box fits and a key number to the others.
This script works in the file that is open (v39): it finds the zones that carry a key number (from the board data the
building script wrote), deletes the key number texts on the ground floor plan and creates the same framed zone label
("Zone Label - Framed") at the centre of each of those zones. Walls, roofs, rooms, existing labels are not touched.
Labels of small neighbouring rooms will overlap (boxes are larger than those rooms): they are real labels, movable
by hand.

Guards: the key number texts are deleted only when the number of texts on the ground floor plan equals the number of
keyed zones in the board data (otherwise FLAG, nothing deleted, labels still made). The project is not saved.

Run with the N6 file open:  python bergama_n6_labels_v1.py --port N
Log: Downloads\\Bergama\\logs\\n6_labels_v1_<date>.txt
"""
import json
import os
import sys
import time
import urllib.request

HOME = os.path.expanduser("~")
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(HOME, "Downloads", "Bergama"))
LOG_DIR = os.path.join(ROOT, "logs")
BOARD_JSON = os.path.join(ROOT, "cached", "n6_building", "n6_board_data.json")
ZFAV = "Zone Label - Framed"
LOG = []


def log(s):
    LOG.append(s)
    print(s)


def find_url():
    ports = [int(sys.argv[sys.argv.index("--port") + 1])] if "--port" in sys.argv else range(19723, 19744)
    for p in ports:
        try:
            if post("http://127.0.0.1:%d" % p, {"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                return "http://127.0.0.1:%d" % p
        except Exception:
            continue
    raise RuntimeError("no Archicad on the port(s): open the N6 file in Archicad 30 with Tapir first")


def post(url, body, timeout=600.0):
    req = urllib.request.Request(url, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as f:
        return json.loads(f.read().decode("utf-8"))


def box_of(o):
    """the dict with xMin in a bounding box reply entry"""
    if isinstance(o, dict):
        if "xMin" in o:
            return o
        for v in o.values():
            q = box_of(v)
            if q:
                return q
    return None


def main():
    url = find_url()

    def t(name, params=None):
        p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
        if params is not None:
            p["addOnCommandParameters"] = params
        r = post(url, {"command": "API.ExecuteAddOnCommand", "parameters": p})
        if not r.get("succeeded"):
            raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
        rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
        if isinstance(rr, dict) and rr.get("error"):
            raise RuntimeError("%s refused: %s" % (name, json.dumps(rr["error"])[:300]))
        return rr

    with open(BOARD_JSON, encoding="utf-8") as f:
        d = json.load(f)
    keyed = []
    for z in d.get("zones", []):
        if z.get("no"):
            xs, ys = [p["x"] for p in z["poly"]], [p["y"] for p in z["poly"]]
            keyed.append(((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0, z["name"]))
    log("board data %s: %d zones, %d with a key number" % (d.get("version"), len(d.get("zones", [])), len(keyed)))
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    zones = t("GetElementsByType", {"elementType": "Zone"})["elements"]
    r = t("Get3DBoundingBoxes", {"elements": zones})
    boxes = [box_of(b) for b in (r.get("boundingBoxes3D") or r.get("boundingBoxes") or [])]
    LB, miss = [], []
    for kx, ky, nm in keyed:
        hit = None
        for e, q in zip(zones, boxes):
            if q and abs((q["xMin"] + q["xMax"]) / 2.0 - kx) < 0.3 and abs((q["yMin"] + q["yMax"]) / 2.0 - ky) < 0.3:
                hit = e
                break
        if not hit:
            miss.append(nm)
            continue
        c = {"x": round(kx, 4), "y": round(ky, 4)}
        LB.append({"favoriteName": ZFAV, "parentElementId": hit["elementId"], "begCoordinate": c, "endCoordinate": c,
                   "floorInd": 0, "labelClass": "Symbol", "leaderLine": {"hasLeaderLine": False}})
    log("zones in the file: %d; keyed zones matched: %d of %d" % (len(zones), len(LB), len(keyed))
        + ("" if not miss else "  FLAG not found: %s" % ", ".join(miss)))
    # key number texts on the ground floor plan
    try:
        tx = t("GetElementsByType", {"elementType": "Text"})["elements"]
        if tx and len(tx) == len(keyed):
            t("DeleteElements", {"elements": tx})
            log("key number texts deleted: %d" % len(tx))
        else:
            log("FLAG key number texts NOT deleted: %d texts on the plan, %d expected" % (len(tx), len(keyed)))
    except Exception as ex:
        log("FLAG key number texts not deleted (%s)" % str(ex)[:200])
    made = 0
    if LB:
        for form in ("class", "favorite class"):
            try:
                r = t("CreateLabels", {"labelsData": LB})
                made = sum(1 for e in (r.get("elements") or []) if isinstance(e, dict) and e.get("elementId"))
            except Exception as ex:
                log("FLAG CreateLabels (%s) refused: %s" % (form, str(ex)[:200]))
            if made:
                break
            for e in LB:
                e.pop("labelClass", None)
    log("zone labels made: %d of %d" % (made, len(LB)) + ("" if made == len(LB) else "  FLAG"))
    if made == len(keyed):
        for z in d.get("zones", []):
            z["no"] = 0
        with open(BOARD_JSON, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
        log("board data: key numbers cleared (the board prints no room key list any more)")
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(os.path.join(LOG_DIR, "n6_labels_v1_%s.txt" % time.strftime("%Y-%m-%d_%H%M")), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
