# -*- coding: utf-8 -*-
"""Inside walls: reference line from Center to a face, v1 (12 Dec 2026). Archicad + Tapir, any open file.

Aras 12 Dec 19:55 UTC: "you still drawing the inside walls with center referance line". Done the way his own edits in
N6 do it (SW-201 / 202 / 203 / 232 / 238 / 265): reference line Outside, moved half the thickness to the face, so the
wall body stays exactly where it was (Outside: the body lies right of begin -> end, left when flipped). Where two walls
met at their centre lines, the ends move to the crossing of the new lines, so corners stay closed. Doors and windows
keep their place (their offset from the begin point follows a moved begin point).
Only straight walls of one thickness with a Center reference line change. Lists first, asks "Apply? (y/n)", no save.

Run:  python bergama_wall_refline_outside_v1.py            (asks which open Archicad)
      python bergama_wall_refline_outside_v1.py 19724      (that Archicad's port)
"""
import json, math, sys, urllib.request


def call(port, cmd, params=None):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": cmd}}
    if params is not None:
        p["addOnCommandParameters"] = params
    req = urllib.request.Request("http://127.0.0.1:%d" % port, json.dumps({"command": "API.ExecuteAddOnCommand", "parameters": p}).encode(),
                                 {"Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=600).read().decode("utf-8"))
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


def pick_port():
    if len(sys.argv) > 1:
        return int(sys.argv[1].replace("--port", "").strip() or sys.argv[-1])
    found = [(p, n) for p, n in ((p, project(p)) for p in range(19723, 19745)) if n]
    if not found:
        sys.exit("No Archicad with Tapir found on ports 19723-19744.")
    if len(found) == 1:
        return found[0][0]
    for i, (port, nm) in enumerate(found, 1):
        print("%d  %s  (port %d)" % (i, nm, port))
    return found[int(input("Which file? Type its number and press Enter: ").strip()) - 1][0]


def ids(port, typ):
    r = call(port, "GetElementsByType", {"elementType": typ})
    return [e["elementId"]["guid"] for e in (r.get("elements") or []) if e.get("elementId")]


def details(port, guids):
    out = []
    for i in range(0, len(guids), 300):
        out += call(port, "GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in guids[i:i + 300]]}).get("detailsOfElements") or []
    return out


def guids_in(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "guid" and isinstance(v, str):
                out.add(v.upper())
            else:
                guids_in(v, out)
    elif isinstance(o, list):
        for v in o:
            guids_in(v, out)
    return out


def cross(p, d, q, e):
    """crossing of line p + s d and line q + t e (None when parallel)"""
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-9:
        return None
    s = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return (p[0] + s * d[0], p[1] + s * d[1])


def main():
    port = pick_port()
    print("File: %s (port %d)" % (project(port), port))
    wg = ids(port, "Wall")
    W = {}
    for g, d in zip(wg, details(port, wg)):
        t = d.get("details") or {}
        W[g] = (d.get("floorIndex"), t)
    todo = {}
    for g, (fl, t) in W.items():
        if t.get("referenceLineLocation") != "Center" or t.get("geometryType", "Straight") != "Straight" or abs(t.get("arcAngle") or 0) > 1e-6:
            continue
        th, te = t.get("begThickness"), t.get("endThickness", t.get("begThickness"))
        if not th or abs(th - (te or th)) > 1e-6:
            continue
        b, e = (t["begCoordinate"]["x"], t["begCoordinate"]["y"]), (t["endCoordinate"]["x"], t["endCoordinate"]["y"])
        L = math.hypot(e[0] - b[0], e[1] - b[1])
        if L < 1e-6:
            continue
        d = ((e[0] - b[0]) / L, (e[1] - b[1]) / L)
        n = (-d[1], d[0])
        s = (th / 2.0) * (-1.0 if t.get("flipped") else 1.0)     # body right (not flipped) -> line on the left face
        todo[g] = {"fl": fl, "b": b, "e": e, "d": d, "L": L, "nb": (b[0] + n[0] * s, b[1] + n[1] * s), "ne": (e[0] + n[0] * s, e[1] + n[1] * s)}
    # ends that met another wall's centre line: to the crossing of the new lines
    for g, w in todo.items():
        for end in ("b", "e"):
            P = w[end]
            for h, v in todo.items():
                if h == g or v["fl"] != w["fl"] or abs(w["d"][0] * v["d"][0] + w["d"][1] * v["d"][1]) > 0.02:
                    continue
                t_ = (P[0] - v["b"][0]) * v["d"][0] + (P[1] - v["b"][1]) * v["d"][1]
                off = abs((P[0] - v["b"][0]) * v["d"][1] - (P[1] - v["b"][1]) * v["d"][0])
                if off < 0.002 and -0.002 <= t_ <= v["L"] + 0.002:
                    c = cross(w["nb"], w["d"], v["nb"], v["d"])
                    if c:
                        w["n" + end] = c
                    break
    if not todo:
        print("No straight wall with a Center reference line: nothing to do.")
        return
    print("%d walls with a Center reference line will get it on their face (Outside), bodies unchanged." % len(todo))
    if input("Apply? (y/n): ").strip().lower() != "y":
        print("Nothing changed.")
        return
    # doors / windows on these walls: keep their place when the begin point moves along the wall
    ops = []
    for typ, cmd, key in (("Door", "ModifyDoors", "doorsWithDetails"), ("Window", "ModifyWindows", "windowsWithDetails")):
        og = ids(port, typ)
        for g, d in zip(og, details(port, og)):
            own = guids_in(d.get("details") or {}, set()) & set(k.upper() for k in todo)
            co = (d.get("details") or {}).get("centerOffset")
            if own and co is not None:
                ops.append((cmd, key, g, next(iter(own)), co))
    items = []
    for g, w in todo.items():
        items.append({"elementId": {"guid": g}, "referenceLineLocation": "Outside",
                      "begCoordinate": {"x": w["nb"][0], "y": w["nb"][1]}, "endCoordinate": {"x": w["ne"][0], "y": w["ne"][1]}})
    ok = 0
    for i in range(0, len(items), 200):
        r = call(port, "ModifyWalls", {"wallsWithDetails": items[i:i + 200]})
        res = r.get("executionResults") or []
        ok += sum(1 for x in res if isinstance(x, dict) and x.get("success") is not False) if res else len(items[i:i + 200])
    up = {k.upper(): v for k, v in todo.items()}
    fix = {}
    for cmd, key, g, own, co in ops:
        w = up[own]
        shift = (w["nb"][0] - w["b"][0]) * w["d"][0] + (w["nb"][1] - w["b"][1]) * w["d"][1]   # begin moved along the wall
        if abs(shift) > 1e-4:
            fix.setdefault((cmd, key), []).append({"elementId": {"guid": g}, "centerOffset": co - shift})
    n_op = 0
    for (cmd, key), its in fix.items():
        try:
            call(port, cmd, {key: its})
            n_op += len(its)
        except Exception as ex:
            print("  openings not re-placed (%s): %s" % (cmd, ex))
    print("Done: %d of %d walls now have their reference line on a face; %d doors / windows kept in place. Nothing saved." % (ok, len(items), n_op))


if __name__ == "__main__":
    main()
