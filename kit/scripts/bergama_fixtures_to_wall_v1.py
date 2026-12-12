# -*- coding: utf-8 -*-
"""Fixtures back to the wall, v1 (12 Dec 2026). Archicad + Tapir, any open file. Asks before it moves anything.

Aras 12 Dec 19:55 UTC: "your furnishings are too inaccurate", "like there is too much space behind the toilets".
Every WC, basin, sink, urinal, shower, kitchen unit, fridge, cabinet, shelf or locker that stands square to the plan
(0 / 90 / 180 / 270 deg) slides along its own depth (local y) until its back touches the nearest wall face behind it,
when that face is 1 m or less away and the wall covers at least half of the fixture's width. Nothing else moves; it
does not save. First it lists what it would move, then asks "Apply? (y/n)".

Run:  python bergama_fixtures_to_wall_v1.py            (asks which open Archicad)
      python bergama_fixtures_to_wall_v1.py 19724      (that Archicad's port)
"""
import json, math, re, sys, urllib.request

FIX = re.compile(r"(\bwc\b|toilet|basin|sink|urinal|shower|bidet|cabinet|refrigerator|fridge|dishwasher|cooktop|oven|"
                 r"washing|counter|kitchen|shelf|bookshelf|locker)", re.I)
MAXGAP, MINGAP = 1.0, 0.005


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


def chunks(port, cmd, guids, key, extra=None):
    out = []
    for i in range(0, len(guids), 300):
        p = {"elements": [{"elementId": {"guid": g}} for g in guids[i:i + 300]]}
        p.update(extra or {})
        out += call(port, cmd, p).get(key) or []
    return out


def box(o):
    if isinstance(o, dict):
        if "xMin" in o:
            return o
        for v in o.values():
            r = box(v)
            if r:
                return r
    return None


def wall_faces(port):
    """axis-aligned wall bodies as (floor, xMin, yMin, xMax, yMax) from their reference line, thickness, side"""
    g = ids(port, "Wall")
    out = []
    for d in chunks(port, "GetDetailsOfElements", g, "detailsOfElements"):
        t = d.get("details") or {}
        if t.get("geometryType", "Straight") != "Straight" or abs(t.get("arcAngle") or 0) > 1e-6:
            continue
        b, e = t.get("begCoordinate"), t.get("endCoordinate")
        th = t.get("begThickness") or t.get("thickness")
        if not b or not e or not th:
            continue
        dx, dy = e["x"] - b["x"], e["y"] - b["y"]
        L = math.hypot(dx, dy)
        if L < 1e-6 or (abs(dx) > 1e-4 and abs(dy) > 1e-4):
            continue
        nx, ny = -dy / L, dx / L                                  # left of begin -> end
        ref = (t.get("referenceLineLocation") or "Center").replace("Core", "")
        if ref == "Center":
            lo, hi = -th / 2.0, th / 2.0
        else:
            left = bool(t.get("flipped")) == (ref == "Outside")   # Outside: body right unless flipped (Aras's edits)
            lo, hi = (0.0, th) if left else (-th, 0.0)
        xs = [b["x"] + nx * lo, b["x"] + nx * hi, e["x"] + nx * lo, e["x"] + nx * hi]
        ys = [b["y"] + ny * lo, b["y"] + ny * hi, e["y"] + ny * lo, e["y"] + ny * hi]
        out.append((d.get("floorIndex"), min(xs), min(ys), max(xs), max(ys)))
    return out


def main():
    port = pick_port()
    print("File: %s (port %d)" % (project(port), port))
    walls = wall_faces(port)
    objs = ids(port, "Object")
    det = chunks(port, "GetDetailsOfElements", objs, "detailsOfElements")
    pick = []
    for g, d in zip(objs, det):
        t = d.get("details") or {}
        nm = (t.get("libPart") or {}).get("name") or ""
        a = t.get("angle") or 0.0
        q = round(math.degrees(a) / 90.0)
        if FIX.search(nm) and abs(math.degrees(a) - 90 * q) < 0.5:
            pick.append((g, nm, d.get("floorIndex"), q % 4))
    bb = chunks(port, "Get2DBoundingBoxes", [g for g, *_r in pick], "boundingBoxes2D")
    moves = []
    for (g, nm, fl, q), b in zip(pick, bb):
        b = box(b)
        if not b:
            continue
        ly = [(0, 1), (-1, 0), (0, -1), (1, 0)][q]               # the object's local y in the plan
        best = None
        for sx, sy in (ly, (-ly[0], -ly[1])):
            for wf, x0, y0, x1, y1 in walls:
                if wf != fl:
                    continue
                if sx:                                            # moving along x: wall face must span the fixture's y
                    ov = min(y1, b["yMax"]) - max(y0, b["yMin"])
                    gap = (x0 - b["xMax"]) if sx > 0 else (b["xMin"] - x1)
                    w = b["yMax"] - b["yMin"]
                else:
                    ov = min(x1, b["xMax"]) - max(x0, b["xMin"])
                    gap = (y0 - b["yMax"]) if sy > 0 else (b["yMin"] - y1)
                    w = b["xMax"] - b["xMin"]
                if ov >= 0.5 * w and -0.001 <= gap <= MAXGAP and (best is None or gap < best[0]):
                    best = (gap, sx, sy)
        if best and best[0] > MINGAP:
            moves.append((g, nm, best[0], best[1], best[2]))
    if not moves:
        print("Every fixture already touches its wall (or has none within %.1f m)." % MAXGAP)
        return
    by = {}
    for _g, nm, gap, *_r in moves:
        by.setdefault(nm, []).append(gap)
    for nm, gs in sorted(by.items()):
        print("  %-30s %3d to move, gap %.2f..%.2f m" % (nm, len(gs), min(gs), max(gs)))
    if input("Move %d fixtures back to their wall? Apply? (y/n): " % len(moves)).strip().lower() != "y":
        print("Nothing changed.")
        return
    r = call(port, "MoveElements", {"elementsWithMoveVectors": [
        {"elementId": {"guid": g}, "moveVector": {"x": sx * gap, "y": sy * gap, "z": 0.0}} for g, _n, gap, sx, sy in moves]})
    res = r.get("executionResults") or []
    ok = sum(1 for x in res if isinstance(x, dict) and x.get("success") is not False) if res else len(moves)
    print("Done: %d of %d fixtures moved back to their wall. Nothing was saved." % (ok, len(moves)))


if __name__ == "__main__":
    main()
