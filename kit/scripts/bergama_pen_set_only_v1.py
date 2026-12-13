"""Bergama: PEN SET ONLY, v1 (13 Dec 2026, Aras 12:36-12:38 UTC "your only job is to change the pen sets", "dont do any new drawings").

Changes ONLY pens in one open Archicad project:
  1. adds / overwrites pen set "13 Bergama personal 200" (copy of 11 Grayscale; cut 0.50 / 0.25, outlines 0.13,
     furniture grey 0.10; titles + scale text pen 6/25/45 = title colour 856259; text pens 5/65/85/105 = 383A3E)
  2. sets that pen set on every EXISTING View Map view (view settings: pen set only)
  3. sets it on every EXISTING drawing on every layout (own pen table)
Nothing is made or deleted: no zones, views, drawings, markers, people. Then saves the project.

Run (the project must be open; name given exactly, so no other file can be touched):
    py -3 bergama_pen_set_only_v1.py --project Bergama_N6_building_v104
Check it worked: the log ends "views N, drawings M, saved"; in Archicad, Options > Element Attributes > Pen Sets lists the new set.
"""
import json, os, sys, time, urllib.request

ROOT = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")
PEN_SET = u"13 Bergama personal 200"
TITLE_HEX, TEXT_HEX = "856259", "383A3E"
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


def api(name, params=None):
    b = {"command": name}
    if params is not None:
        b["parameters"] = params
    r = _post(b)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    return r.get("result") or {}


def hex_rgb(h):
    return dict((k, round(int(h[i:i + 2], 16) / 255.0, 4)) for k, i in (("red", 0), ("green", 2), ("blue", 4)))


# ---- PEN MASTER TABLE v2 (Aras 13 Dec 16:38-16:39 UTC: one pen number = one colour in EVERY file; "dont forget how
# archicad treats pens" = elements store pen NUMBERS). IDENTICAL in bergama_pen_set_only_v1.py and
# bergama_personal_board_v1_1.py. Base = copy of "11 Grayscale"; standard pens keep their grayscale COLOURS (only the
# widths below change, as since the N6 v9 board); the palette lives ONLY on pens 241-254 (PALETTE_FINAL.md):
# 241 calm D7CEBF | 242 quiet BDB9A6 | 243 active C39C9A | 244 controlled 7F887B | 245 service C5C2BE | 246 circ EFECEB
# 247 deck BAAFA1 | 248 green 737C70 | 249 water 7D818A | 250 pedestrian B38075 | 251 bike 9A7268 | 252 car 5D636C
# 253 lines/text 383A3E | 254 titles/scale text 856259
PALETTE = ["D7CEBF", "BDB9A6", "C39C9A", "7F887B", "C5C2BE", "EFECEB", "BAAFA1", "737C70", "7D818A",
           "B38075", "9A7268", "5D636C", "383A3E", "856259"]
PEN_TEXT, PEN_TITLE = 253, 254


def master_pens():
    P = [{"index": i, "width": 0.50} for i in (21, 22, 27, 28, 29, 31, 32, 33, 36)]
    P += [{"index": i, "width": 0.35} for i in (7, 8)]
    P += [{"index": i, "width": 0.25} for i in range(41, 58)]
    P += [{"index": i, "width": 0.13} for i in (1, 2, 3, 9, 10, 11, 12, 13, 81, 82, 86, 87, 88, 89, 90, 91, 92, 93, 96)]
    P += [{"index": i, "width": 0.10} for i in (4, 24, 44, 64, 84, 104, 14, 34, 54, 74, 94, 114, 83)]
    for k, h in enumerate(PALETTE):
        P.append({"index": 241 + k, "width": 0.18 if 241 + k >= 253 else 0.13,
                  "color": {"red": int(h[0:2], 16) / 255.0, "green": int(h[2:4], 16) / 255.0, "blue": int(h[4:6], 16) / 255.0}})
    return P
# ---- end PEN MASTER TABLE


def pens():
    return master_pens()


def find(project):
    global URL
    ports = [int(sys.argv[sys.argv.index("--port") + 1])] if "--port" in sys.argv else range(19723, 19745)   # v1a: --port = no probing
    for p in ports:
        URL = "http://127.0.0.1:%d" % p
        try:
            if not _post({"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                continue
            nm = os.path.splitext(t("GetProjectInfo").get("projectName") or "")[0]
        except Exception:
            continue
        if nm.lower() == project.lower():                 # EXACT name only
            return p
    raise SystemExit("STOP: no open Archicad project named exactly '%s' (ports 19723-19744). Nothing changed." % project)


def tree(kind):
    out = []

    def walk(n):
        ni = n.get("navigatorItem", n)
        out.append(ni)
        for c in ni.get("children", []) or []:
            walk(c)
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": kind}})["navigatorTree"]["rootItem"])
    return out


def main():
    if "--project" not in sys.argv:
        raise SystemExit("STOP: give --project <exact file name without .pln>. Nothing changed.")
    project = sys.argv[sys.argv.index("--project") + 1]
    port = find(project)
    log("pen set only v1  %s  project %s  port %d" % (time.strftime("%Y-%m-%d %H:%M:%S"), project, port))
    t("SetDialogAutoClose", {"enabled": True})
    pts = dict((a["name"], a) for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"])
    src = pts.get(u"11 Grayscale ◩") or next((a for n, a in pts.items() if n.startswith("11 Grayscale")), None)
    pd = {"name": PEN_SET, "pens": pens()}
    if src:
        pd["sourceAttributeId"] = {"attributeId": src["attributeId"]}
    else:
        log("FLAG 11 Grayscale not found: new set starts from Archicad's default pens")
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [pd]})
    pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
    log("pen set %s (index %s)" % (PEN_SET, pti))
    # 2. existing View Map views: pen set only
    vids = [ni["navigatorItemId"] for ni in tree("ViewMap") if ni.get("type") not in ("FolderItem", "RootItem", None)]
    nv = 0
    for i in range(0, len(vids), 50):
        try:
            t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [{"navigatorItemId": v, "viewSettings": {"penSetName": PEN_SET}}
                                                                        for v in vids[i:i + 50]]})
            nv += len(vids[i:i + 50])
        except Exception as ex:
            log("FLAG view settings: %s" % str(ex)[:200])
    # 3. existing drawings on existing layouts: own pen table = the new set
    nd = 0
    for db in t("GetDatabases", {"types": ["Layout"]}).get("databases", []):
        try:
            t("ChangeWindow", {"databaseId": db["databaseId"]})
            dr = t("GetElementsByType", {"elementType": "Drawing"}).get("elements") or []
            if dr:
                t("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": e["elementId"], "details": {"typeSpecificDetails": {
                    "penTableUsageMode": "OwnPenTable", "penTableIndex": pti}}} for e in dr]})
                nd += len(dr)
        except Exception as ex:
            log("FLAG layout %s: %s" % (db.get("name"), str(ex)[:200]))
    t("SaveProject")
    log("views %d, drawings %d, saved" % (nv, nd))
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    with open(os.path.join(ROOT, "logs", "pen_set_only_%s_%s.txt" % (project, time.strftime("%Y-%m-%d_%H%M"))), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
    print("FLAG lines: %d" % sum(1 for x in LOG if "FLAG" in x))


if __name__ == "__main__":
    main()
