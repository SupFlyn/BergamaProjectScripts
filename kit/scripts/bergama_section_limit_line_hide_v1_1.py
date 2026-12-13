# -*- coding: utf-8 -*-
"""Hide the limit line of limited sections + elevations, v1.1 (13 Dec 2026).
v1.1: Archicad 30 Tapir calls sections "CutPlane" (v1 asked for "Section", was refused, skipped every section).
v1 (12 Dec 2026). Archicad + Tapir, any open file.

Aras 12 Dec 19:44 UTC: "if a section is limited lenght section please make it hide that line", "apply this for ALL
drawings". He edits the files by hand: this script touches nothing but that line.

What it does, and nothing else:
  1 finds every Section and Elevation whose horizontal range is Limited (the ones that draw a limit / depth line);
  2 Archicad has no on/off for that line, so the line gets a WHITE pen of the pen table in effect (it disappears on
    the white plan); range, depth, markers, names stay as they are.
If the pen table has no white pen it stops and says so (nothing changed). Run it in each file (or type "a" for every
open Archicad). It does not save: save the file yourself when it looks right.

Run:  python bergama_section_limit_line_hide_v1_1.py            (asks which open Archicad, or all)
      python bergama_section_limit_line_hide_v1_1.py 19724      (that Archicad's port)
"""
import json, sys, urllib.request


def call(port, cmd, params=None):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": cmd}}
    if params is not None:
        p["addOnCommandParameters"] = params
    req = urllib.request.Request("http://127.0.0.1:%d" % port, json.dumps({"command": "API.ExecuteAddOnCommand", "parameters": p}).encode(),
                                 {"Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=300).read().decode("utf-8"))
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (cmd, json.dumps(r.get("error"))[:300]))
    rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
    if isinstance(rr, dict) and rr.get("error"):
        raise RuntimeError("%s: %s" % (cmd, json.dumps(rr["error"])[:300]))
    return rr


def project(port):
    try:
        r = call(port, "GetProjectInfo")
        return r.get("projectName") or r.get("projectPath") or "untitled"
    except Exception:
        return None


def pick_ports():
    if len(sys.argv) > 1:
        return [int(sys.argv[1].replace("--port", "").strip() or sys.argv[-1])]
    found = []
    for port in range(19723, 19745):
        nm = project(port)
        if nm:
            found.append((port, nm))
    if not found:
        sys.exit("No Archicad with Tapir found on ports 19723-19744.")
    if len(found) == 1:
        return [found[0][0]]
    for i, (port, nm) in enumerate(found, 1):
        print("%d  %s  (port %d)" % (i, nm, port))
    k = input("Which file? Type its number, or a for all of them, and press Enter: ").strip().lower()
    return [p for p, _n in found] if k == "a" else [found[int(k) - 1][0]]


def white_pen(port):
    r = call(port, "GetPens")
    pens = r.get("pens") or r.get("penTable", {}).get("pens") or []
    for p in pens:
        c = p.get("color") or {}
        rgb = [c.get(k) for k in ("red", "green", "blue")]
        if None in rgb:
            continue
        top = 255.0 if max(rgb) > 1.0 else 1.0
        if all(v >= 0.99 * top for v in rgb):
            return p.get("index")
    return None


def run(port):
    print("File: %s (port %d)" % (project(port), port))
    cuts = []
    for typ in ("CutPlane", "Elevation", "InteriorElevation"):
        try:
            r = call(port, "GetElementsByType", {"elementType": typ})
            cuts += [e["elementId"] for e in (r.get("elements") or []) if e.get("elementId")]
        except Exception as ex:
            print("  %s not listed: %s" % (typ, ex))
    if not cuts:
        print("  no sections or elevations")
        return
    r = call(port, "GetSectionsAndElevationsDetails", {"elements": [{"elementId": i} for i in cuts]})
    lim = [(i, d) for i, d in zip(cuts, r.get("detailsOfElements") or []) if isinstance(d, dict) and d.get("horizontalRange") == "Limited"]
    if not lim:
        print("  %d sections / elevations, none with a limited range: nothing to do" % len(cuts))
        return
    pen = white_pen(port)
    if pen is None:
        print("  FLAG this pen table has no white pen: %d limited sections / elevations left as they are" % len(lim))
        return
    todo = [{"elementId": i, "details": {"limitLinePenIndex": pen}} for i, d in lim if d.get("limitLinePenIndex") != pen]
    if not todo:
        print("  %d limited sections / elevations: limit lines already hidden (pen %d)" % (len(lim), pen))
        return
    r = call(port, "SetSectionsAndElevationsDetails", {"elementsWithDetails": todo})
    res = r.get("executionResults") or []
    ok = sum(1 for x in res if isinstance(x, dict) and x.get("success") is not False) if res else len(todo)
    print("  limit line hidden (white pen %d) on %d of %d limited sections / elevations; nothing else changed" % (pen, ok, len(todo)))
    for x in res:
        if isinstance(x, dict) and x.get("success") is False:
            print("  refused: %s" % json.dumps(x.get("error"))[:200])


def main():
    for port in pick_ports():
        try:
            run(port)
        except Exception as ex:
            print("  FLAG port %d: %s" % (port, ex))


if __name__ == "__main__":
    main()
