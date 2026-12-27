# -*- coding: utf-8 -*-
"""Bergama story links v1.6 (22 Dec 2026; v1.6: walls keep their NOMINAL top (home level + bottom offset + height from
the details, not the visible box top: Begum's roof-trimmed walls lost nominal height in v1.5 and 4 end joins were
re-solved); the moved check compares x, y and z of EVERY element of the type, linked or not; --suspend-groups
(grouped walls are refused otherwise); earlier: 22 Dec 2026; v1.5: counts only items Archicad accepted (executionResults) and reads the
link back from the element; Begum's 156 walls were counted as linked in v1.4 although every item was refused;
earlier: 22 Dec 2026; v1.4: --skip-layer takes several texts split by "|", new --skip-type;
earlier: 22 Dec 2026; v1.3: stairs are linked too with Tapir 3.1.0 ModifyStairs, top = foot of the
box + totalHeight; earlier: 22 Dec 2026; v1.1: slanted columns are linked too, proven on an N6 V arm; v1.2: --skip-layer
for files with site context, so only the building's own elements are linked, not the copied site context): links the TOP of walls, columns and zones of the OPEN Archicad project to the
story above their home story (Archicad "Home + 1"), without moving anything.

Aras 22 Dec 21:31-21:32 UTC: "The drawings are missing bottom and top links please also add those aswell to respective
stories", "And yes please do it for nil and begums files aswell". For hand-edited files (Nil's hub, Begum's building):
run it on a COPY of the file, never on the original.

What it does, per element (walls, upright columns, zones):
- home story (bottom link) is left as it is;
- skips an element that is already top-linked, lives on the top story, is lower than --min-height (default 2.0 m:
  rails, low walls, cubicle partitions);
- top offset = measured top of the element (its 3D bounding box) - level of the story above the home story, so the
  top stays where it is; then ModifyWalls / ModifyColumns / ModifyZones with relativeTopStory 1 + topOffset
  (calls proven on Aras's laptop, Archicad 30 + Tapir 2.0.0, 22 Dec 2026);
- measures every element of the type again; any box value (x, y, z) that changed more than 0.005 m is a FLAG line.
Stairs: linked with ModifyStairs (Tapir 3.1.0 or newer; proven on an N6 stair 22 Dec); with an older Tapir the batch
is refused, FLAGged and the file is not saved.
NOT TESTED before its first run: the field names read from GetDetailsOfElements (floorIndex, relativeTopStory,
isSlanted are searched for by name anywhere in the element's details).

Run with the copy open in Archicad:
  python bergama_story_links_v1_6.py --port N --expect <part of the open file's name> [--dry] [--save]
--port and --expect are REQUIRED: the script stops when the project open on that port is another file.
--dry  : only counts and lists, changes nothing.
--skip-layer TEXT : leaves out every element whose layer name contains TEXT (use " - " in a file with site context:
         the copied context sits on layers named "<Site> - <layer>"). Stops before any change if layer names cannot
         be read. NOT TESTED before its first run: layer names come from Tapir GetAttributesByType Layer + layerIndex.
         v1.4: several texts split by "|", for example --skip-layer "BGA|Canopies" (Begum's file, 22 Dec: her own
         layers also hold " - ", the site context is on the BGA and Canopies layers).
--skip-type LIST : element types left alone, split by "|" (Wall, Column, Zone, Stair), for example --skip-type Stair.
--suspend-groups : turns Suspend Groups on for the run (SetSuspendGroupsMode, Tapir 3.1.0) and back to what it was.
--save : saves the project at the end, only when nothing moved and no batch was refused.
Log: Downloads\\Bergama\\logs\\story_links_v1_<file>_<date>.txt
"""
import json, os, sys, time, urllib.request

VERSION = "v1.6"
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
LOG_DIR = os.path.join(ROOT, "logs")
LOG = []


def log(s):
    LOG.append(s)
    print(s)


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


class AC(object):
    def __init__(self, port):
        self.url = "http://127.0.0.1:%d" % port
        r = self.post({"command": "API.IsAlive"}, 5.0)
        if not r.get("result", {}).get("isAlive"):
            raise RuntimeError("STOP: no Archicad answers on port %d" % port)

    def post(self, body, timeout=600.0):
        req = urllib.request.Request(self.url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as f:
            return json.loads(f.read().decode("utf-8"))

    def api(self, name, params=None):
        b = {"command": name}
        if params is not None:
            b["parameters"] = params
        r = self.post(b)
        if not r.get("succeeded"):
            raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
        return r.get("result") or {}

    def t(self, name, params=None):
        p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
        if params is not None:
            p["addOnCommandParameters"] = params
        rr = self.api("API.ExecuteAddOnCommand", p).get("addOnCommandResponse") or {}
        if isinstance(rr, dict) and rr.get("error"):
            raise RuntimeError("Tapir %s: %s" % (name, json.dumps(rr["error"])[:300]))
        return rr


def find(o, key):
    """first value stored under key anywhere inside o (dicts / lists), or None"""
    if isinstance(o, dict):
        if key in o:
            return o[key]
        for v in o.values():
            r = find(v, key)
            if r is not None:
                return r
    elif isinstance(o, list):
        for v in o:
            r = find(v, key)
            if r is not None:
                return r
    return None


def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i + n]


def boxes(ac, guids):
    out = []
    for part in chunks(guids, 400):
        r = ac.t("Get3DBoundingBoxes", {"elements": [{"elementId": {"guid": g}} for g in part]})
        lst = r.get("boundingBoxes3D") or r.get("boundingBoxes") or []
        for e in lst:
            b = e if isinstance(e, dict) and "zMax" in e else None
            if b is None and isinstance(e, dict):
                for v in e.values():
                    if isinstance(v, dict) and "zMax" in v:
                        b = v
            out.append(b)
    return out


def main():
    port, expect = arg("--port"), arg("--expect")
    if not port or not expect:
        raise SystemExit("STOP: give --port N and --expect <part of the open file's name>")
    dry, save = "--dry" in sys.argv, "--save" in sys.argv
    min_h = float(arg("--min-height", "2.0"))
    os.makedirs(LOG_DIR, exist_ok=True)
    ac = AC(int(port))
    log("Bergama story links %s  %s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S"), "DRY RUN" if dry else ""))
    pi = ac.t("GetProjectInfo")
    pp = pi.get("projectPath") or pi.get("projectLocation") or pi.get("projectName") or ""
    if expect.lower() not in os.path.basename(pp).lower():
        raise SystemExit("STOP: the project open on port %s is %r, not a file with %r in its name; nothing changed" % (port, pp, expect))
    log("project: %s" % pp)
    st = sorted(ac.t("GetStories").get("stories") or [], key=lambda s: s.get("index", 0))
    lev = dict((s.get("index"), s.get("level", 0.0)) for s in st)
    log("stories: " + ", ".join("%s (%s) %.2f" % (s.get("name"), s.get("index"), s.get("level", 0.0)) for s in st))
    skip_lay, lay = arg("--skip-layer"), {}
    if skip_lay:
        try:
            for a in ac.t("GetAttributesByType", {"attributeType": "Layer"}).get("attributes") or []:
                lay[a.get("index")] = a.get("name") or ""
        except Exception as ex:
            raise SystemExit("STOP: layer names not read (%s); nothing changed" % str(ex)[:200])
        if not lay or None in lay:
            raise SystemExit("STOP: layer list empty or without index; nothing changed")
        skip_txt = [t for t in skip_lay.split("|") if t]
        hit = sorted(n for n in lay.values() if any(t in n for t in skip_txt))
        log("--skip-layer %r: %d of %d layers left out: %s" % (skip_lay, len(hit), len(lay), "; ".join(hit)[:1500]))
    bad = False
    sus0 = None
    if "--suspend-groups" in sys.argv and not dry:
        try:
            r0 = ac.t("GetSuspendGroupsMode")
            sus0 = bool(find(r0, "suspendGroups") if find(r0, "suspendGroups") is not None else find(r0, "enabled"))
            ac.t("SetSuspendGroupsMode", {"suspendGroups": True})
            log("Suspend Groups: was %s (answer %s), now on for the run" % (sus0, json.dumps(r0)[:120]))
        except Exception as ex:
            raise SystemExit("STOP: Suspend Groups not set (%s); nothing changed" % str(ex)[:200])
    for typ, cmd, key in (("Wall", "ModifyWalls", "wallsWithDetails"), ("Column", "ModifyColumns", "columnsWithDetails"),
                          ("Zone", "ModifyZones", "zonesWithDetails"),
                          ("Stair", "ModifyStairs", "stairsWithDetails")):
        if typ.lower() in [t.strip().lower() for t in (arg("--skip-type") or "").split("|")]:
            log("%s: left alone (--skip-type)" % typ)
            continue
        try:
            els = ac.api("API.GetElementsByType", {"elementType": typ}).get("elements") or []
        except Exception as ex:
            log("FLAG %s: elements not read: %s" % (typ, str(ex)[:200]))
            bad = True
            continue
        guids = [e["elementId"]["guid"] for e in els]
        det = []
        for part in chunks(guids, 200):
            det += ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in part]}).get("detailsOfElements") or []
        bb = boxes(ac, guids)
        nominal = 0
        rows, skip = [], {"already linked": 0, "top story": 0, "low": 0, "context layer": 0, "not read": 0}
        for g, d, b in zip(guids, det, bb):
            fi = find(d, "floorIndex")
            li = find(d, "layerIndex") if skip_lay else None
            if skip_lay and li not in lay:
                skip["not read"] += 1
            elif skip_lay and any(t in lay[li] for t in skip_txt):
                skip["context layer"] += 1
            elif fi is None or not b:
                skip["not read"] += 1
            elif find(d, "relativeTopStory"):
                skip["already linked"] += 1
            elif (fi + 1) not in lev:
                skip["top story"] += 1
            elif typ == "Stair":
                th = find(d, "totalHeight")
                if not th:
                    skip["not read"] += 1
                elif th < min_h:
                    skip["low"] += 1
                else:   # a stair's box can hold rails, so its top = foot + totalHeight; an existing link is set again
                    rows.append((g, round(b["zMin"] + th - lev[fi + 1], 4), b))
            elif b["zMax"] - b["zMin"] < min_h:
                skip["low"] += 1
            elif typ == "Wall" and isinstance(find(d, "height"), (int, float)) and isinstance(find(d, "bottomOffset"), (int, float)) and fi in lev:
                nominal += 1   # the wall's own top, so a wall trimmed by a roof keeps its nominal height
                rows.append((g, round(lev[fi] + find(d, "bottomOffset") + find(d, "height") - lev[fi + 1], 4), b))
            else:
                rows.append((g, round(b["zMax"] - lev[fi + 1], 4), b))
        log("%s: %d in the file, %d to link, skipped: %s" % (typ, len(guids), len(rows), ", ".join("%d %s" % (v, k) for k, v in skip.items() if v) or "none"))
        if typ == "Wall":
            log("Wall: top taken from the details (home level + bottomOffset + height) for %d of %d, from the box for the rest%s" % (
                nominal, len(rows), "" if nominal == len(rows) else "  FLAG (details: %s)" % (json.dumps(det[0])[:400] if det else "none")))
        if skip["not read"]:
            log("FLAG %s: %d elements without a readable home story or box (first details: %s)" % (typ, skip["not read"], json.dumps(det[0])[:300] if det else "none"))
        if skip_lay and skip["not read"] and not dry:
            log("FLAG %s: layer of %d elements not read, type left untouched" % (typ, skip["not read"]))
            bad = True
            continue
        if dry or not rows:
            continue
        n = 0
        for part in chunks(rows, 200):
            try:
                res = ac.t(cmd, {key: [{"elementId": {"guid": g}, "relativeTopStory": 1, "topOffset": off} for g, off, _b in part]})
                er = (res or {}).get("executionResults")
                if isinstance(er, list) and er:
                    ok = sum(1 for e in er if isinstance(e, dict) and e.get("success"))
                    n += ok
                    if ok < len(part):
                        bad = True
                        first = next((e for e in er if not (isinstance(e, dict) and e.get("success"))), None)
                        log("FLAG %s: Archicad refused %d of %d items; first error: %s" % (typ, len(part) - ok, len(part), json.dumps(first)[:300]))
                else:
                    n += len(part)
                    log("%s: %s gave no executionResults (answer: %s); the read-back below decides" % (typ, cmd, json.dumps(res)[:200]))
            except Exception as ex:
                bad = True
                log("FLAG %s: %s refused a batch of %d: %s" % (typ, cmd, len(part), str(ex)[:200]))
        if typ != "Stair":   # read the link back (a stair's details carry no relativeTopStory key)
            back = []
            for part in chunks([r[0] for r in rows], 200):
                back += ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in part]}).get("detailsOfElements") or []
            nb = sum(1 for d in back if find(d, "relativeTopStory") == 1)
            log("%s read-back: %d of %d now read relativeTopStory 1%s" % (typ, nb, len(rows), "" if nb == len(rows) else "  FLAG"))
            if nb < len(rows):
                bad = True
            n = min(n, nb)
        b1 = boxes(ac, guids)   # every element of the type: a neighbour's end join can be re-solved too
        moved = 0
        K6 = ("xMin", "yMin", "zMin", "xMax", "yMax", "zMax")
        for g, b0, q in zip(guids, bb, b1):
            if b0 and q and any(abs(q.get(k, 0.0) - b0.get(k, 0.0)) > 0.005 for k in K6):
                moved += 1
                if moved <= 20:
                    log("FLAG %s %s box changed: %s" % (typ, g, ", ".join("%s %.3f -> %.3f" % (k, b0.get(k, 0.0), q.get(k, 0.0)) for k in K6 if abs(q.get(k, 0.0) - b0.get(k, 0.0)) > 0.005)))
        if moved:
            bad = True
        log("%s: %d of %d top-linked (Home + 1), %d moved%s" % (typ, n, len(rows), moved, "  FLAG" if moved or n < len(rows) else ""))
    if sus0 is not None:
        try:
            ac.t("SetSuspendGroupsMode", {"suspendGroups": sus0})
            log("Suspend Groups: set back to %s" % sus0)
        except Exception as ex:
            log("FLAG Suspend Groups not set back: %s" % str(ex)[:160])
    if save and not dry:
        if bad:
            log("FLAG not saved: something was refused or moved; close the copy WITHOUT saving and report")
        else:
            ac.t("SaveProject")
            log("saved %s" % pp)
    log("done, %d FLAG lines" % sum(1 for s in LOG if "FLAG" in s))
    name = os.path.splitext(os.path.basename(pp))[0] or "project"
    with open(os.path.join(LOG_DIR, "story_links_%s_%s_%s.txt" % ("v1", name, time.strftime("%Y-%m-%d_%H%M"))), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
