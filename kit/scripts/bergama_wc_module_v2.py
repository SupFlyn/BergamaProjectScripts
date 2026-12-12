# -*- coding: utf-8 -*-
"""WC module of Aras's board, v2 (12 Dec 2026): v1 + one accessible cubicle per WC room.

v2: across the FAR end of every WC room 2.20 m wide or more: 1.60 m deep x the room width (accessible WC 1.50 x 2.20,
rule sheet plan_furnishing_rules_2026-12-11; Aras 8 Dec: wheelchair cubicle inside the WC room, never a separate room),
thin wall 0.10 with a 0.90 m door opening into it on the aisle side, pan 0.45 m from the end wall on the plumbing wall.
No urinals (not on the board). Rooms with walls inside them stay skipped (their cubicles are already drawn).

v1 (12 Dec 2026). Archicad + Tapir, any open file. Asks before it changes anything.

Aras 12 Dec 19:55-20:00 UTC: "your furnishings are too inaccurate", example board Arch3310 "many of those solutions are
modular anyways you can directly copy it", "becareful how i drew the toilet walls", "those are generic archicad walls
that are just thin and putted a door on it", "update every indivual building according to this".

Board module (enlarged plan "WC 9.750 m2", 1:50, measured from the PDF): cubicles 0.75 m clear x 1.46 m deep in a row
on the long wall away from the room door (plumbing wall); partitions and the front = thin generic Walls 0.10 m; one
0.60 m Door per cubicle opening INTO the cubicle; pan on the back wall; 2 basins on the same wall between the row and
the door end. Wall height 2.40 m and door height 2.00 m are ASSUMED (not readable on the board).

For every rectangular zone named WC / toilet / restroom / lavatory (not accessible / disabled / baby): the WCs,
basins, urinals and partition objects inside it are deleted and the module is drawn. It skips (FLAG) a room that
already has walls inside it, that is not a rectangle, has no door, or is too small for 1 cubicle + 1.0 m aisle.
It uses the WC and basin library parts already in the file (else "WC" / "Basin"). It does not save.

Run:  python bergama_wc_module_v2.py            (asks which open Archicad)
      python bergama_wc_module_v2.py 19724      (that Archicad's port)
"""
import json, math, re, sys, urllib.request

ROOM = re.compile(r"(\bwc\b|toilet|restroom|lavatory|tuvalet)", re.I)
NOTROOM = re.compile(r"(accessible|disabled|engelli|wheelchair|baby)", re.I)
OLD = re.compile(r"(\bwc\b|toilet|basin|sink|urinal|partition|lavabo)", re.I)
CW, CD, PT, DW, DH, WH = 0.75, 1.46, 0.10, 0.60, 2.00, 2.40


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


def chunks(port, cmd, guids, key):
    out = []
    for i in range(0, len(guids), 300):
        out += call(port, cmd, {"elements": [{"elementId": {"guid": g}} for g in guids[i:i + 300]]}).get(key) or []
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


def rect(poly):
    """axis-aligned rectangle (x0, y0, x1, y1) of a zone outline, or None"""
    pts = [(round(p["x"], 3), round(p["y"], 3)) for p in poly]
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    xs, ys = sorted(set(p[0] for p in pts)), sorted(set(p[1] for p in pts))
    if len(pts) != 4 or len(xs) != 2 or len(ys) != 2:
        return None
    return xs[0], ys[0], xs[1], ys[1]


def angle_for(face):
    """object angle whose front looks to world direction face (deg); same rule as the N6 script's put()"""
    return math.atan2(math.cos(math.radians(face)), -math.sin(math.radians(face))) % (2 * math.pi)


def main():
    port = pick_port()
    print("File: %s (port %d)" % (project(port), port))
    zd = chunks(port, "GetDetailsOfElements", ids(port, "Zone"), "detailsOfElements")
    zg = ids(port, "Zone")
    og = ids(port, "Object")
    od = chunks(port, "GetDetailsOfElements", og, "detailsOfElements")
    ob = chunks(port, "Get2DBoundingBoxes", og, "boundingBoxes2D") if og else []
    dg = ids(port, "Door")
    db = chunks(port, "Get2DBoundingBoxes", dg, "boundingBoxes2D") if dg else []
    ddet = chunks(port, "GetDetailsOfElements", dg, "detailsOfElements") if dg else []
    wg = ids(port, "Wall")
    wd = chunks(port, "GetDetailsOfElements", wg, "detailsOfElements")
    parts = {}
    for d in od:
        nm = ((d.get("details") or {}).get("libPart") or {}).get("name") or ""
        if re.search(r"\bwc\b|toilet", nm, re.I) and "wc" not in parts:
            parts["wc"] = nm
        if re.search(r"basin|sink|lavabo", nm, re.I) and "basin" not in parts:
            parts["basin"] = nm
    p_wc, p_ba = parts.get("wc", "WC"), parts.get("basin", "Basin")
    print("Parts used: WC = '%s', basin = '%s'" % (p_wc, p_ba))
    plan, skip = [], []
    for g, d in zip(zg, zd):
        t = d.get("details") or {}
        nm, fl = t.get("name") or "", d.get("floorIndex", 0)
        if not ROOM.search(nm) or NOTROOM.search(nm):
            continue
        rc = rect(t.get("polygonOutline") or [])
        if not rc:
            skip.append("%s (floor %s): not a rectangle" % (nm, fl))
            continue
        x0, y0, x1, y1 = rc
        inside = lambda x, y, m=0.0: x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m
        inner = 0
        for w in wd:
            wt = w.get("details") or {}
            if w.get("floorIndex", fl) != fl or not wt.get("begCoordinate"):
                continue
            b, e = wt["begCoordinate"], wt["endCoordinate"]
            if inside(b["x"], b["y"], -0.2) and inside(e["x"], e["y"], -0.2):
                inner += 1
        if inner:
            skip.append("%s (floor %s): %d walls inside it already" % (nm, fl, inner))
            continue
        drs = []
        for q, bb in zip(ddet, db):
            b_ = box(bb)
            if b_ and q.get("floorIndex", fl) == fl:
                cx, cy = (b_["xMin"] + b_["xMax"]) / 2.0, (b_["yMin"] + b_["yMax"]) / 2.0
                if inside(cx, cy, 0.45):
                    drs.append((cx, cy))
        if not drs:
            skip.append("%s (floor %s): no door found" % (nm, fl))
            continue
        dx, dy = drs[0]
        # frame: u along the long side from the door end, v across from the plumbing wall (the long wall away from the door)
        if x1 - x0 >= y1 - y0:
            L, Wd = x1 - x0, y1 - y0
            u_dir = 1 if dx - x0 < x1 - dx else -1
            v_dir = 1 if dy - y0 > y1 - dy else -1           # plumbing wall on the side away from the door
            ou = x0 if u_dir == 1 else x1
            ov = y0 if v_dir == 1 else y1
            W = lambda u, v: (ou + u_dir * u, ov + v_dir * v)
        else:
            L, Wd = y1 - y0, x1 - x0
            u_dir = 1 if dy - y0 < y1 - dy else -1
            v_dir = 1 if dx - x0 > x1 - dx else -1
            ou = y0 if u_dir == 1 else y1
            ov = x0 if v_dir == 1 else x1
            W = lambda u, v: (ov + v_dir * v, ou + u_dir * u)
        AC = 1.60 + PT if Wd >= 2.2 else 0.0
        n = max(0, min(8, int((L - 1.1 - 1.2 - 0.1 - AC) / (CW + PT))))
        aisle = Wd - CD - PT
        if (n == 0 and not AC) or aisle < 1.0:
            skip.append("%s (floor %s): %.2f x %.2f m too small (cubicles %d, aisle %.2f)" % (nm, fl, L, Wd, n, aisle))
            continue
        f_ = W(0.0, 1.0)
        f0 = W(0.0, 0.0)
        face = math.degrees(math.atan2(f_[1] - f0[1], f_[0] - f0[0]))       # fixtures look away from the plumbing wall
        old = []
        for g_o, d_o, b_o in zip(og, od, ob):
            nm_o = ((d_o.get("details") or {}).get("libPart") or {}).get("name") or ""
            b_ = box(b_o)
            if b_ and d_o.get("floorIndex", fl) == fl and OLD.search(nm_o) and inside((b_["xMin"] + b_["xMax"]) / 2.0,
                                                                                     (b_["yMin"] + b_["yMax"]) / 2.0):
                old.append(g_o)
        walls, doors, objs = [], [], []
        if AC:
            a_, b_ = W(L - AC + PT / 2.0, 0.0), W(L - AC + PT / 2.0, Wd)
            off_ = CD + PT + aisle / 2.0
            q_ = W(L - 0.8, Wd / 2.0)
            if (b_[0] - a_[0]) * (q_[1] - a_[1]) - (b_[1] - a_[1]) * (q_[0] - a_[0]) < 0:
                a_, b_, off_ = b_, a_, Wd - off_
            walls.append((a_, b_, [off_], 0.9))
            objs.append((p_wc, W(L - 0.45, 0.0), "back"))
        for i in range(n):
            uc = L - AC - (i * (CW + PT) + CW + PT / 2.0)
            walls.append((W(uc, 0.0), W(uc, CD + PT), [], DW))
            objs.append((p_wc, W(L - AC - (i * (CW + PT) + CW / 2.0), 0.0), "back"))
        if n:
            a_, b_ = W(L - AC, CD + PT / 2.0), W(L - AC - n * (CW + PT), CD + PT / 2.0)
            offs = [i * (CW + PT) + CW / 2.0 for i in range(n)]
            q_ = W(L - AC - CW / 2.0, CD / 2.0)
            if (b_[0] - a_[0]) * (q_[1] - a_[1]) - (b_[1] - a_[1]) * (q_[0] - a_[0]) < 0:
                a_, b_, offs = b_, a_, [n * (CW + PT) - o for o in offs]
            walls.append((a_, b_, offs, DW))
        u_b = L - AC - n * (CW + PT) - 0.1
        for k in range(2):
            objs.append((p_ba, W(u_b - 0.3 - k * 0.6, 0.0), "back"))
        plan.append({"name": nm, "fl": fl, "n": n, "ac": bool(AC), "aisle": aisle, "old": old, "walls": walls, "objs": objs,
                     "face": face, "size": (L, Wd)})
    for p in plan:
        print("  %-28s floor %s  %.2f x %.2f m: delete %d old fixtures, %s%d cubicles, aisle %.2f m, 2 basins" % (
            p["name"][:28], p["fl"], p["size"][0], p["size"][1], len(p["old"]), "1 accessible + " if p["ac"] else
            "FLAG no accessible cubicle (under 2.20 m wide) + ", p["n"], p["aisle"]))
    for s in skip:
        print("  FLAG skipped: %s" % s)
    if not plan:
        print("No WC room to change.")
        return
    if input("Draw the board WC module in %d rooms? Apply? (y/n): " % len(plan)).strip().lower() != "y":
        print("Nothing changed.")
        return
    try:
        fv = call(port, "GetFavoritesByType", {"elementType": "Door"})
        names = fv.get("favorites") or fv.get("favoriteNames") or []
        names = [x if isinstance(x, str) else (x.get("name") or "") for x in names]
    except Exception:
        names = []
    hin = next((x for x in names if "internal" in x.lower()), None) or next((x for x in names if "generic" in x.lower()), None)
    tot = {"del": 0, "walls": 0, "doors": 0, "objs": 0}
    for p in plan:
        if p["old"]:
            call(port, "DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in p["old"]]})
            tot["del"] += len(p["old"])
        wl = []
        for (a, b, _o, _w) in p["walls"]:
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1.0
            ox, oy = dy / L * PT / 2.0, -dx / L * PT / 2.0     # Outside line, body on the left: line moved right by t/2
            wl.append({"begCoordinate": {"x": round(a[0] + ox, 4), "y": round(a[1] + oy, 4)},
                       "endCoordinate": {"x": round(b[0] + ox, 4), "y": round(b[1] + oy, 4)},
                       "floorIndex": p["fl"], "zCoordinate": 0.0, "height": WH, "structureType": "Basic",
                       "thickness": PT, "referenceLineLocation": "Outside"})
        wgs = [((e or {}).get("elementId") or {}).get("guid") for e in
               (call(port, "CreateWalls", {"wallsData": wl}).get("elements") or [])]
        tot["walls"] += sum(1 for g in wgs if g)
        dl = []
        for (a, b, offs, dw_), g in zip(p["walls"], wgs):
            for off in offs:
                if g:
                    e = {"ownerWallId": {"guid": g}, "centerOffset": round(off, 3), "width": dw_, "height": DH,
                         "sillHeight": 0.0, "oSide": True, "reflected": False}
                    if hin:
                        e["favoriteName"] = hin
                    dl.append(e)
        if dl:
            try:
                r = call(port, "CreateDoors", {"doorsData": dl})
            except Exception:
                r = call(port, "CreateDoors", {"doorsData": [dict((k, v) for k, v in e.items() if k not in ("oSide", "reflected")) for e in dl]})
            tot["doors"] += sum(1 for e in (r.get("elements") or []) if (e or {}).get("elementId"))
        # objects: made at the spot, then moved so their 2D box sits flush on the plumbing wall, centred on the spot
        ol = [{"libraryPartName": nm, "coordinates": {"x": round(pt[0], 4), "y": round(pt[1], 4), "z": 0.0},
               "angle": round(angle_for(p["face"]), 5), "floorIndex": p["fl"]} for nm, pt, _k in p["objs"]]
        try:
            r = call(port, "CreateObjects", {"objectsData": ol})
        except Exception:
            r = call(port, "CreateObjects", {"objectsData": [dict((k_, v_) for k_, v_ in e.items() if k_ != "floorIndex") for e in ol]})
        ogs = [((e or {}).get("elementId") or {}).get("guid") for e in (r.get("elements") or [])]
        bbs = chunks(port, "Get2DBoundingBoxes", [g for g in ogs if g], "boundingBoxes2D")
        mv, k = [], 0
        fx, fy = math.cos(math.radians(p["face"])), math.sin(math.radians(p["face"]))
        for (nm, pt, _k), g in zip(p["objs"], ogs):
            if not g:
                continue
            b = box(bbs[k]) or {}
            k += 1
            if not b:
                continue
            cx, cy = (b["xMin"] + b["xMax"]) / 2.0, (b["yMin"] + b["yMax"]) / 2.0
            hd = ((b["xMax"] - b["xMin"]) if abs(fx) > 0.5 else (b["yMax"] - b["yMin"])) / 2.0
            tx, ty = pt[0] + fx * (hd + 0.01), pt[1] + fy * (hd + 0.01)        # back 1 cm off the wall face
            mv.append({"elementId": {"guid": g}, "moveVector": {"x": round(tx - cx, 4), "y": round(ty - cy, 4), "z": 0.0}})
        if mv:
            call(port, "MoveElements", {"elementsWithMoveVectors": mv})
        tot["objs"] += sum(1 for g in ogs if g)
        print("  %s floor %s: %d walls, %d doors wanted, %d fixtures made" % (p["name"], p["fl"], sum(1 for g in wgs if g),
                                                                           len(dl), sum(1 for g in ogs if g)))
    print("Done: %d old fixtures deleted, %d thin walls, %d doors, %d fixtures in %d rooms. Not saved: check, then save." % (
        tot["del"], tot["walls"], tot["doors"], tot["objs"], len(plan)))
    print("Check the fixture heights in 3D on upper floors (made at 0 over their story).")


if __name__ == "__main__":
    main()
