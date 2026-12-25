# -*- coding: utf-8 -*-
"""Hub: shelves away from the windows AND flush ends for four open railing ends, in one COPY of the final hub file.  v3, 25 Dec 2026
v3: FLAG and stop when Tapir gives back no rail extension at an end (Tapir 2.0.2 does not; 3.1.0 does)
v2: railing list from the hub with the ramp along the stream (read-out hub_final.dump.json, 25 Dec); shelves checked against the same read-out, places unchanged and free
python -X utf8 bergama_hub_shelves_railings_v3.py PORT PROJECTNAME [dry] [shelves] [railings] [save]
PROJECTNAME  the exact name of the open project; it must hold "_shelves_railings_" (name the copy so), every other file is refused
dry          reads and prints, changes nothing
shelves / railings   only this part (no word = both)
save         saves the open copy at the end, only if there is no FLAG; without this word nothing is saved
1. Shelves (output/bergama_ue5, list of the shelf moves): each rack is turned to face the room and moved, or taken out.
2. Railing ends (RAILS below): rail extension from 0.20 m to half a post, so that the rails end flush with the last post. The lines stay; ends at a wall stay.
It stops before changing anything if a rack, a node or a name is not as listed, or if a new place is taken. Every value is read back. Coordinates in m, as in the file.
Made from bergama_hub_shelf_moves_v1.py and bergama_begum_railing_ends_v2.py."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_ifc_to_glb_v6 as C

MARK = "_shelves_railings_"
# rack: old corner (smallest x, y), new corner or None = left out; every rack is 0.35 x 1.20 m on plan and faces east now, west at the new place
RACKS = {
    "D6223308-C747-41E8-A473-0B942AD3DAA0": ((29.46, 19.00), (44.18, 21.10)),      # reading room, to the east wall: 1.08 m clear to the computer desk
    "8350A3EB-58B3-4994-9AE5-9677182C4D1E": ((29.46, 20.20), (44.18, 22.30)),
    "C8098F9F-6A0A-48FE-9C9F-AB6CDDA6560D": ((29.46, 21.40), None),
    "6C5D7C31-30FB-442B-8F7E-8A8130CF1E3D": ((29.46, 22.60), None),
    "FA7AF1F7-54B5-4ADB-A459-E31759428E92": ((29.46, 25.30), (36.38, 25.30)),      # quiet study room 1, to the east wall: 0.73 m to the end chair, 0.72 m at the old place
    "E2FB3B8D-E622-494B-ACB2-FE95115C48FC": ((29.46, 26.50), (36.38, 26.50)),
    "3F8F9452-FDF3-436E-833C-9F2E59D301FE": ((29.46, 27.70), (36.38, 27.70)),
}
# railing: GUID, half a post, open ends (node of the reference line)
RAILS = {      # 012 at (104.18, 4.4) and 014 at (64.66, 15.95) end at walls SW - 010 and SW - 014: left as they are
    "012": ("17830DB7-897F-4007-B91F-C5CEAF3F3612", 0.020, [(56.2, -1.15)]),                  # ramp, stream side, foot
    "013": ("CE40323B-3269-48E4-A749-BDA05AC76B49", 0.020, [(56.2, 1.15), (102.7, 1.15)]),      # ramp, building side, foot and head
    "014": ("D9E45E78-3BCC-47C2-9604-DF07FA7662E0", 0.020, [(102.7, 1.42)]),                  # terrace, end at the ramp head
}
W, L, TOL, TOUCH = 0.35, 1.20, 0.03, 0.005
NODE, SAME = 0.08, 0.002      # m: node to the listed place (posts can stand 0.05 beside the line); read-back values
TYPES = "Wall Column Beam Window Door Object Lamp Slab Roof Mesh Zone CurtainWall Shell Skylight Morph Stair Railing Opening Hotlink".split()
IN_WAY = ("Wall", "Column", "Window", "Door", "Object", "CurtainWall", "Morph", "Stair")
FLAGS = []


def boxes(port):
    out = {}
    for t in TYPES:
        try:
            el = C.tapir(port, "GetElementsByType", {"elementType": t}).get("elements", [])
        except Exception as e:
            print("FLAG type not listed:", t, str(e)[:80])
            continue
        for k in range(0, len(el), 500):
            part = el[k:k + 500]
            bb = C.tapir(port, "Get3DBoundingBoxes", {"elements": part}).get("boundingBoxes3D", [])
            if len(bb) != len(part):
                raise SystemExit("FLAG box list does not match the element list: " + t)
            for e, b in zip(part, bb):
                b = b.get("boundingBox3D")
                out[e["elementId"]["guid"].upper()] = (t, tuple(round(b[q], 4) for q in ("xMin", "yMin", "xMax", "yMax", "zMin", "zMax")) if b else None)
    return out


def ok(what, r):
    bad = [q for q in r.get("executionResults", []) if not q.get("success")]
    if bad or not r.get("executionResults"):
        raise SystemExit(f"FLAG stop, not saved, close without saving: {what}: {json.dumps(bad or r)[:400]}")
    print(what, "done:", len(r["executionResults"]))


def at_corner(b, corner):
    return b and all(abs(p - q) <= TOL for p, q in zip(b[:4], (corner[0], corner[1], corner[0] + W, corner[1] + L)))


def flag(s):
    FLAGS.append(s)
    print("  FLAG", s)


def railing(port, guid):
    q = C.tapir(port, "GetDetailsOfElements", {"elements": [{"elementId": {"guid": guid}}]}).get("detailsOfElements", [])
    if not q or q[0].get("type") != "Railing":
        raise SystemExit(f"FLAG stop: no railing {guid} in this file")
    d = q[0]["details"]
    return q[0], [(p["x"], p["y"]) for p in d["referenceLine"]], d["nodes"]


def box(port, guid):
    return C.tapir(port, "Get3DBoundingBoxes", {"elements": [{"elementId": {"guid": guid}}]})["boundingBoxes3D"][0].get("boundingBox3D")


def node_at(line, p):      # first or last node at the listed place
    i = min((0, len(line) - 1), key=lambda k: math.dist(line[k], p))
    return i if math.dist(line[i], p) <= NODE else None


def ends(node):            # (place in the node, extension length) of its rail end models
    out = [((k,), node[k].get("firstExtrusionLength")) for k in ("toprailEnd", "railEnd") if node.get(k)]
    return out + [(("handrailEnds", i), h.get("firstExtrusionLength")) for i, h in enumerate(node.get("handrailEnds") or [])]


def shorten(port, name, guid, half, places):
    _, line, nodes = railing(port, guid)
    todo = []
    for p in places:
        i = node_at(line, p)
        if i is None:
            flag(f"{name}: no end node at {p}")
            continue
        ch = {"index": i}
        for k, v in ends(nodes[i]):
            if v is None or v <= half + SAME:
                continue
            if len(k) == 1:
                ch[k[0]] = {"firstExtrusionLength": half}
            else:
                ch.setdefault("handrailEnds", []).append({"index": k[1], "settings": {"firstExtrusionLength": half}})
        if len(ch) > 1:
            todo.append(ch)
    if todo:
        r = C.tapir(port, "ModifyRailings", {"railingsWithDetails": [{"elementId": {"guid": guid}, "nodes": todo}]})
        print("  answer:", json.dumps(r)[:500])
    _, line, nodes = railing(port, guid)
    b = box(port, guid)
    for p in places:
        i = node_at(line, p)
        if i is None:
            continue
        got = ends(nodes[i])
        print(f"  end {p}: extensions now {got}, visible posts {nodes[i].get('visiblePostNum')}, post offset {nodes[i].get('postOffset')}")
        if not any(v is not None for _, v in got):
            flag(f"{name} {p}: Tapir gives back no rail extension")
        if any(v is not None and v > half + SAME for _, v in got):
            flag(f"{name} {p}: an extension is still longer than {half}")
        if nodes[i].get("visiblePostNum") == 0 or abs(nodes[i].get("postOffset") or 0) > SAME:
            flag(f"{name} {p}: the last post does not stand at the end")
        a = 0 if abs(line[-1][0] - line[0][0]) > abs(line[-1][1] - line[0][1]) else 1      # direction of the run
        low = line[i][a] < line[-1 - i if i == 0 else 0][a]
        if b:
            past = line[i][a] - b[("xMin", "yMin")[a]] if low else b[("xMax", "yMax")[a]] - line[i][a]
            if past > half + 0.01:
                flag(f"{name} {p}: the 3D body reaches {past:.3f} m past the end node, wanted {half}")


def check_racks(b0):
    for g, (old, new) in RACKS.items():
        if g not in b0 or not at_corner(b0[g][1], old):
            flag(f"rack {g} is not at {old}: {b0.get(g)}")
            continue
        if not new:
            print(g, "left out")
            continue
        z0, z1 = b0[g][1][4:]
        hit = [(q, t, b) for q, (t, b) in b0.items() if q not in RACKS and t in IN_WAY and b and b[0] < new[0] + W - TOUCH and b[2] > new[0] + TOUCH
               and b[1] < new[1] + L - TOUCH and b[3] > new[1] + TOUCH and b[4] < z1 - TOUCH and b[5] > z0 + TOUCH]
        print(g, "to", new, "free" if not hit else "taken")
        if hit:
            flag(f"new place {new} is taken by {hit[:4]}")


def check_rails(port):
    for k, (guid, half, places) in RAILS.items():
        q, line, nodes = railing(port, guid)
        print(f"RAILING - {k} ({q.get('id')}): line {[(round(x, 3), round(y, 3)) for x, y in line]}")
        if q.get("id") != "RAILING - " + k:
            flag(f"{guid} is called {q.get('id')}, not RAILING - {k}")
        for p in places:
            i = node_at(line, p)
            if i is None:
                flag(f"RAILING - {k}: no end node at {p}")
            else:
                print(f"  end {p}: extensions {ends(nodes[i])}, wanted {half}; visible posts {nodes[i].get('visiblePostNum')}, post offset {nodes[i].get('postOffset')}")
                if not any(v is not None for _, v in ends(nodes[i])):
                    flag(f"RAILING - {k} {p}: Tapir gives back no rail extension, update Tapir (3.1.0 does)")


def move_racks(port, b0):
    go = {g: q for g, q in RACKS.items() if q[1]}
    turn, move = [], []
    for g, (_old, new) in go.items():
        b = b0[g][1]
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        turn.append(dict(elementId={"guid": g}, rotation=dict(origin=dict(x=cx, y=cy), beginPoint=dict(x=cx + 1, y=cy), endPoint=dict(x=cx - 1, y=cy))))      # half a turn round its middle: the box stays
        move.append(dict(elementId={"guid": g}, moveVector=dict(x=round(new[0] + W / 2 - cx, 4), y=round(new[1] + L / 2 - cy, 4), z=0.0)))
    ok("half turn", C.tapir(port, "RotateElements", {"elementsWithRotations": turn}))
    ok("move", C.tapir(port, "MoveElements", {"elementsWithMoveVectors": move}))
    ok("take out", C.tapir(port, "DeleteElements", {"elements": [{"elementId": {"guid": g}} for g, q in RACKS.items() if not q[1]]}))


def main():
    port, want, rest = int(sys.argv[1]), sys.argv[2], [q.lower() for q in sys.argv[3:]]
    bad = [q for q in rest if q not in ("dry", "save", "shelves", "railings")]
    pn = C.tapir(port, "GetProjectInfo").get("projectName") or ""
    if bad or pn != want or MARK not in pn.lower():
        raise SystemExit(f"FLAG stop: open file '{pn}', expected '{want}' with '{MARK}' in its name; words not understood: {bad}")
    parts = [q for q in ("shelves", "railings") if q in rest] or ["shelves", "railings"]
    b0 = boxes(port)
    if "shelves" in parts:
        check_racks(b0)
    if "railings" in parts:
        check_rails(port)
    if FLAGS:
        raise SystemExit(f"FLAG stop: {len(FLAGS)} differences, nothing changed")
    if "dry" in rest:
        return print("dry: nothing changed, no FLAG")
    C.tapir(port, "SetSuspendGroupsMode", {"suspendGroups": True})
    if C.tapir(port, "GetSuspendGroupsMode").get("suspendGroups") is not True:
        raise SystemExit("FLAG stop: groups are not suspended; nothing changed")
    print("groups suspended for this run; they stay suspended afterwards (Edit, Grouping)")
    mine = set()
    if "shelves" in parts:
        move_racks(port, b0)
        mine |= set(RACKS)
    if "railings" in parts:
        for k, (guid, half, places) in RAILS.items():
            shorten(port, "RAILING - " + k, guid, half, places)
            mine.add(guid)
    b1 = boxes(port)
    if "shelves" in parts:
        for g, (_old, new) in RACKS.items():
            if new and not (g in b1 and at_corner(b1[g][1], new)):
                flag(f"rack {g} is not at the new place {new}: {b1.get(g)}")
            if not new and g in b1:
                flag(f"rack {g} is still there")
    for g in sorted(set(b0) | set(b1)):
        if g not in mine and b0.get(g) != b1.get(g):
            flag(f"another element changed: {g} {b0.get(g)} -> {b1.get(g)}")
    print(f"elements before {len(b0)}, after {len(b1)}; FLAG lines {len(FLAGS)}")
    if "save" not in rest:
        return print("not saved (the word save was not given)")
    if FLAGS:
        raise SystemExit("FLAG stop: not saved")
    print("saved:", json.dumps(C.tapir(port, "SaveProject"))[:200])


if __name__ == "__main__":
    main()
