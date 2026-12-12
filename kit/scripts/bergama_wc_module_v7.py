# -*- coding: utf-8 -*-
"""WC module of Aras's board, v7 (12 Dec 2026): the Turkish INT library names, read from the laptop libpack.

v7 (laptop read of "Plumbing Fixtures and Bathroom.libpack", 12 Dec 22:35 UTC): in the Turkish Archicad library WC =
"Klozet", WC Disabled = "WC Engelli", Basin = "Lavabo". Pans try plain pan parts first ("Klozet", "WC"), a cubicle /
cabin part ('WC Kabini') only last; accessible = "WC Engelli" / "WC Disabled"; basin = "Lavabo" / "Basin". Old
fixtures are read BEFORE the new ones are made, so a new Klozet is never cleared.

v6 (12 Dec 2026): more basin names tried, urinals cleared.

v6 (laptop run of v5 on Begum plan_v6: pans made as 'WC Kabini', 14 basins refused under Basin / Washbasin / Sink;
her file has no basin object, its library is Turkish): basins also try the Turkish / numbered names below (each name
Archicad refuses is printed; the first it takes is kept); 'Pisuvar' (urinal) and 'Klozet' count as old fixtures, so
they are cleared with the rest once the new pans stand (the board module has no urinals).

v5 (12 Dec 2026): uses the library part names the file really holds.

v5 (laptop run of v4 on Begum plan_v4: 0 fixtures, "Not found library part with name 'WC' / 'Basin'": her library is
Turkish-named, e.g. 'WC Kabini'): every object name in the file is sorted into pan / accessible / basin candidates
(wc, toilet, klozet, tuvalet, kabin; disabled, accessible, engelli; basin, sink, lavabo); each fixture tries them in
that order, then the default names, and the first name Archicad accepts is kept for the rest. Old fixtures in a room
are deleted only AFTER its new pans are made (v4 deleted them first). No accessible part -> the pan part, FLAG.
All names found are printed.

v4 (12 Dec 2026): fixtures really placed, small rooms packed too.

v4 (laptop run of v3 on Begum plan_v4: walls + doors made but 0 fixtures; 3 small WCs 2.7 x 2.5 skipped; Aras wants the
WCs packed tight): (1) a cubicle object ("kabin", cubicle, partition) is never taken as the WC pan; (2) when a whole
CreateObjects batch makes nothing it is sent again without floorIndex, then part by part with the default names
"WC" / "WC Disabled" / "Basin", and every refusal is printed; (3) each room tries both directions for the cubicle row
and with / without the accessible cubicle, and keeps the one with the most cubicles that still leaves a 1.0 m aisle
(accessible kept on a tie). The 1.0 m aisle (board) is not reduced.

v3 (12 Dec 2026): tighter rooms, a real accessible WC, lines that meet.

v3 (Aras 21:56 UTC on N6 v96 "these WC solutions are really really bad", "too much lost space", "missing the disabled
WC ... proper objects which is a disabled WC in the name", 22:00 "refferance line intersections are missing"), same
layout as N6 v98/v99: far end = accessible WC 1.60 deep x room width with the library part "WC Disabled" (back on the
plumbing wall, side on the end wall) + a basin, 0.90 door; cubicles 0.75 x 1.46 right up to 1.20 m from the entrance
wall; 2 basins on the entrance wall in the plumbing corner. Every new wall end goes to the crossing of the wall lines
it meets (<= 0.40 m). Thin walls (<= 0.10) already inside a WC room = an earlier module run: deleted and redrawn;
any other wall inside = the room is skipped.

v2 (12 Dec 2026): v1 + one accessible cubicle per WC room.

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

Run:  python bergama_wc_module_v7.py            (asks which open Archicad)
      python bergama_wc_module_v7.py 19724      (that Archicad's port)
"""
import json, math, re, sys, urllib.request

ROOM = re.compile(r"(\bwc\b|toilet|restroom|lavatory|tuvalet)", re.I)
NOTROOM = re.compile(r"(accessible|disabled|engelli|wheelchair|baby)", re.I)
OLD = re.compile(r"(\bwc\b|toilet|basin|sink|urinal|partition|lavabo|pisuvar|klozet)", re.I)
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


def make_objects(port, ol, cand, used):
    """v5: ol items carry the role in libraryPartName (wc / acc / basin); each role tries its candidate names until
    Archicad accepts one (kept in used for the rest); guid or None per item, refusals printed"""
    def go(e):
        for drop in (False, True):
            e_ = dict((k_, v_) for k_, v_ in e.items() if not (drop and k_ == "floorIndex"))
            try:
                r = call(port, "CreateObjects", {"objectsData": [e_]})
            except Exception as ex:
                err = str(ex)[:120]
                continue
            el = (r.get("elements") or [None])[0] or {}
            g = (el.get("elementId") or {}).get("guid")
            if g:
                return g, ""
            err = json.dumps(el.get("error"))[:120]
        return None, err
    out = []
    for e in ol:
        role = e["libraryPartName"]
        names = ([used[role]] if role in used else []) + [n_ for n_ in cand[role] if n_ != used.get(role)]
        g, err = None, ""
        for nm in names:
            g, err = go(dict(e, libraryPartName=nm))
            if g:
                if used.get(role) != nm:
                    print("  %s part: '%s'%s" % (role, nm, "  FLAG accessible WC = a plain pan" if role == "acc" and
                                                 nm in cand["wc"] else ""))
                used[role] = nm
                break
        if not g:
            print("  FLAG %s fixture not made (tried %s): %s" % (role, names, err))
        out.append(g)
    return out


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
    CAND = {"wc": [], "acc": [], "basin": []}
    for d in od:
        nm = ((d.get("details") or {}).get("libPart") or {}).get("name") or ""
        if not nm:
            continue
        if re.search(r"disabled|accessible|engelli", nm, re.I):
            role = "acc"
        elif re.search(r"basin|sink|lavabo|washbasin", nm, re.I):
            role = "basin"
        elif re.search(r"\bwc\b|toilet|klozet|tuvalet|kabin", nm, re.I):
            role = "wc"
        else:
            continue
        if nm not in CAND[role]:
            CAND[role].append(nm)
    cab = lambda n_: bool(re.search(r"kabin|cabin|cubicle|partition|booth", n_, re.I))
    def order(found, defaults):
        lst = [n_ for n_ in found if not cab(n_)] + [n_ for n_ in defaults if n_ not in found]
        return lst + [n_ for n_ in found if cab(n_)]
    CAND["wc"] = order(CAND["wc"], ("Klozet", "WC", "Toilet"))
    CAND["acc"] = order(CAND["acc"], ("WC Engelli", "WC Disabled")) + CAND["wc"]
    CAND["basin"] = order(CAND["basin"], ("Lavabo", "Basin", "Lavabo 04", "Basin 04", "Washbasin", "Sink"))
    print("Library parts in the file: pan %s | accessible %s | basin %s" % (CAND["wc"], CAND["acc"], CAND["basin"]))
    p_wc, p_acc, p_ba = "wc", "acc", "basin"      # v5: roles, names picked when the objects are made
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
        inner, oldw = 0, []
        for w_g, w in zip(wg, wd):
            wt = w.get("details") or {}
            if w.get("floorIndex", fl) != fl or not wt.get("begCoordinate"):
                continue
            b, e = wt["begCoordinate"], wt["endCoordinate"]
            if inside(b["x"], b["y"], -0.2) and inside(e["x"], e["y"], -0.2):
                if (wt.get("begThickness") or wt.get("thickness") or 1.0) <= 0.105:
                    oldw.append(w_g)            # v3: an earlier module run: redrawn
                else:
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
        # v4: try both directions for the cubicle row, with and without the accessible cubicle; keep the most cubicles
        best = None
        for along_x in (True, False):
            if along_x:
                L, Wd = x1 - x0, y1 - y0
                u_dir = 1 if dx - x0 < x1 - dx else -1
                v_dir = 1 if dy - y0 > y1 - dy else -1           # plumbing wall on the side away from the door
                ou = x0 if u_dir == 1 else x1
                ov = y0 if v_dir == 1 else y1
                W = (lambda ou, ov, u_dir, v_dir: lambda u, v: (ou + u_dir * u, ov + v_dir * v))(ou, ov, u_dir, v_dir)
            else:
                L, Wd = y1 - y0, x1 - x0
                u_dir = 1 if dy - y0 < y1 - dy else -1
                v_dir = 1 if dx - x0 > x1 - dx else -1
                ou = y0 if u_dir == 1 else y1
                ov = x0 if v_dir == 1 else x1
                W = (lambda ou, ov, u_dir, v_dir: lambda u, v: (ov + v_dir * v, ou + u_dir * u))(ou, ov, u_dir, v_dir)
            aisle = Wd - CD - PT
            for AC in ((1.60 + PT, 0.0) if Wd >= 2.2 else (0.0,)):
                n = max(0, min(8, int((L - AC - 1.20) / (CW + PT))))
                if aisle < 1.0 or (n == 0 and (not AC or L - AC < 1.20)):
                    continue
                score = (n + (1 if AC else 0), 1 if AC else 0, L >= Wd)
                if best is None or score > best[0]:
                    best = (score, L, Wd, W, AC, n, aisle)
        if best is None:
            Lx, Ly = max(x1 - x0, y1 - y0), min(x1 - x0, y1 - y0)
            skip.append("%s (floor %s): %.2f x %.2f m too small (no direction leaves 1 cubicle + 1.0 m aisle)" % (nm, fl, Lx, Ly))
            continue
        _s, L, Wd, W, AC, n, aisle = best
        ang = lambda a, b: math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        face = ang(W(0.0, 0.0), W(0.0, 1.0))           # fixtures look away from the plumbing wall
        f_in = ang(W(1.0, 0.0), W(0.0, 0.0))           # ... from the far end wall toward the entrance
        f_ent = ang(W(0.0, 0.0), W(1.0, 0.0))          # ... from the entrance wall into the room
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
            objs.append((p_acc, W(L - 0.45, 0.0), face, W(L, 0.0)))         # back on the plumbing wall, side on the end wall
            objs.append((p_ba, W(L, Wd - 0.15 - 0.3), f_in, None))
        for i in range(n):
            uc = L - AC - (i * (CW + PT) + CW + PT / 2.0)
            walls.append((W(uc, 0.0), W(uc, CD + PT), [], DW))
            objs.append((p_wc, W(L - AC - (i * (CW + PT) + CW / 2.0), 0.0), face, None))
        if n:
            a_, b_ = W(L - AC, CD + PT / 2.0), W(L - AC - n * (CW + PT), CD + PT / 2.0)
            offs = [i * (CW + PT) + CW / 2.0 for i in range(n)]
            q_ = W(L - AC - CW / 2.0, CD / 2.0)
            if (b_[0] - a_[0]) * (q_[1] - a_[1]) - (b_[1] - a_[1]) * (q_[0] - a_[0]) < 0:
                a_, b_, offs = b_, a_, [n * (CW + PT) - o for o in offs]
            walls.append((a_, b_, offs, DW))
        for k in range(2):           # basins on the entrance wall, from the plumbing corner
            objs.append((p_ba, W(0.0, 0.15 + 0.3 + k * 0.65), f_ent, None))
        plan.append({"name": nm, "fl": fl, "n": n, "ac": bool(AC), "aisle": aisle, "old": old + oldw, "oldw_": oldw, "walls": walls, "objs": objs,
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
    # v3: which side of an Outside line the body takes in this file (probe wall, deleted again)
    side = "left"
    try:
        pr = call(port, "CreateWalls", {"wallsData": [{"begCoordinate": {"x": -900.0, "y": -900.0}, "endCoordinate": {"x": -898.0, "y": -900.0},
                  "floorIndex": 0, "zCoordinate": 0.0, "height": 1.0, "structureType": "Basic", "thickness": 0.2,
                  "referenceLineLocation": "Outside"}]})
        pg = [((e or {}).get("elementId") or {}).get("guid") for e in (pr.get("elements") or [])]
        pg = [g for g in pg if g]
        if pg:
            bb = box(chunks(port, "Get2DBoundingBoxes", pg, "boundingBoxes2D")[0]) or {}
            call(port, "DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in pg]})
            side = "right" if bb.get("yMin", -900.0) < -900.05 else "left"
    except Exception as ex:
        print("  probe wall failed (%s): body taken as left" % ex)
    print("Outside line: body on the %s of begin -> end in this file" % side)
    lines = []
    for w in wd:
        wt = w.get("details") or {}
        if wt.get("begCoordinate"):
            lines.append((w.get("floorIndex", 0), (wt["begCoordinate"]["x"], wt["begCoordinate"]["y"]),
                          (wt["endCoordinate"]["x"], wt["endCoordinate"]["y"])))

    def snap(fl_, a, b, others):
        """ends within 0.40 m of a crossing with a non-parallel wall line move to that crossing"""
        out = [a, b]
        for k_ in (0, 1):
            ux, uy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(ux, uy) or 1.0
            ux, uy = ux / ln, uy / ln
            E_, best = out[k_], None
            for f2, c0, c1 in others:
                if f2 != fl_:
                    continue
                vx, vy = c1[0] - c0[0], c1[1] - c0[1]
                lj = math.hypot(vx, vy) or 1.0
                vx, vy = vx / lj, vy / lj
                den = ux * vy - uy * vx
                if abs(den) < 0.5:
                    continue
                t = ((c0[0] - a[0]) * vy - (c0[1] - a[1]) * vx) / den
                X = (a[0] + ux * t, a[1] + uy * t)
                dist = math.hypot(X[0] - E_[0], X[1] - E_[1])
                sj = (X[0] - c0[0]) * vx + (X[1] - c0[1]) * vy
                if dist <= 0.40 and -0.40 <= sj <= lj + 0.40 and (best is None or dist < best[0]):
                    best = (dist, X)
            if best:
                out[k_] = best[1]
        return out[0], out[1]
    n_snap = 0
    USED = {}
    OLDW = set(g for p in plan for g in p["oldw_"])
    for p in plan:
        old_w = [g for g in p["old"] if g in OLDW]
        old_o = [g for g in p["old"] if g not in OLDW]
        if old_w:
            call(port, "DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in old_w]})
            tot["del"] += len(old_w)
        wl, fin = [], []
        new_lines = []
        for (a, b, _o, _w) in p["walls"]:
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1.0
            sg = 1.0 if side == "left" else -1.0              # Outside line moved half the thickness away from the body
            ox, oy = sg * dy / L * PT / 2.0, -sg * dx / L * PT / 2.0
            new_lines.append((p["fl"], (a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy)))
        for (a, b, offs, _w), (f_, a2, b2) in zip(p["walls"], new_lines):
            a3, b3 = snap(f_, a2, b2, lines + [q for q in new_lines if q[1] != a2])
            n_snap += (a3 != a2) + (b3 != b2)
            ux, uy = b2[0] - a2[0], b2[1] - a2[1]
            ln = math.hypot(ux, uy) or 1.0
            sh = ((a2[0] - a3[0]) * ux + (a2[1] - a3[1]) * uy) / ln   # door offsets keep their place
            fin.append([o_ + sh for o_ in offs])
            a, b = a3, b3
            wl.append({"begCoordinate": {"x": round(a[0], 4), "y": round(a[1], 4)},
                       "endCoordinate": {"x": round(b[0], 4), "y": round(b[1], 4)},
                       "floorIndex": p["fl"], "zCoordinate": 0.0, "height": WH, "structureType": "Basic",
                       "thickness": PT, "referenceLineLocation": "Outside"})
        wgs = [((e or {}).get("elementId") or {}).get("guid") for e in
               (call(port, "CreateWalls", {"wallsData": wl}).get("elements") or [])]
        tot["walls"] += sum(1 for g in wgs if g)
        dl = []
        lines += new_lines
        for (a, b, _offs, dw_), g, offs in zip(p["walls"], wgs, fin):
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
               "angle": round(angle_for(fc), 5), "floorIndex": p["fl"]} for nm, pt, fc, _e in p["objs"]]
        ogs = make_objects(port, ol, CAND, USED)
        bbs = chunks(port, "Get2DBoundingBoxes", [g for g in ogs if g], "boundingBoxes2D")
        mv, k = [], 0
        for (nm, pt, fc, end_), g in zip(p["objs"], ogs):
            if not g:
                continue
            b = box(bbs[k]) or {}
            k += 1
            if not b:
                continue
            fx, fy = math.cos(math.radians(fc)), math.sin(math.radians(fc))
            cx, cy = (b["xMin"] + b["xMax"]) / 2.0, (b["yMin"] + b["yMax"]) / 2.0
            hx, hy = (b["xMax"] - b["xMin"]) / 2.0, (b["yMax"] - b["yMin"]) / 2.0
            if abs(fx) > 0.5:      # back on the wall at x = pt.x; along y centred on pt, or its side on the end wall
                tx = pt[0] + (1 if fx > 0 else -1) * (hx + 0.01)
                ty = pt[1] if end_ is None else end_[1] - (1 if end_[1] > pt[1] else -1) * (hy + 0.01)
            else:
                ty = pt[1] + (1 if fy > 0 else -1) * (hy + 0.01)
                tx = pt[0] if end_ is None else end_[0] - (1 if end_[0] > pt[0] else -1) * (hx + 0.01)
            mv.append({"elementId": {"guid": g}, "moveVector": {"x": round(tx - cx, 4), "y": round(ty - cy, 4), "z": 0.0}})
        if mv:
            call(port, "MoveElements", {"elementsWithMoveVectors": mv})
        tot["objs"] += sum(1 for g in ogs if g)
        n_pans = sum(1 for (nm_, _p, _f, _e), g in zip(p["objs"], ogs) if g and nm_ in ("wc", "acc"))
        if old_o and n_pans >= p["n"] + (1 if p["ac"] else 0):      # v5: old fixtures go only once the new pans stand
            call(port, "DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in old_o]})
            tot["del"] += len(old_o)
        elif old_o:
            print("  FLAG %s: new pans not all made: its %d old fixtures are kept" % (p["name"], len(old_o)))
        print("  %s floor %s: %d walls, %d doors wanted, %d fixtures made" % (p["name"], p["fl"], sum(1 for g in wgs if g),
                                                                           len(dl), sum(1 for g in ogs if g)))
    print("Done: %d old fixtures / module walls deleted, %d thin walls (%d ends to line crossings), %d doors, %d fixtures"
          " in %d rooms. Not saved: check, then save." % (tot["del"], tot["walls"], n_snap, tot["doors"], tot["objs"], len(plan)))
    print("Check the fixture heights in 3D on upper floors (made at 0 over their story).")


if __name__ == "__main__":
    main()
