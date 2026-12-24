"""Proper ends for the railings of Begum's building, in a COPY of her file, exactly as in output/bergama_ue5/railing_ends_begum.csv.  v2, 24 Dec 2026
python bergama_begum_railing_ends_v2.py PORT PROJECTNAME [dry] [only=002] [save]
PROJECTNAME  the exact name of the open project; it must hold "_railing_ends_" (name the copy so), every other file is refused
dry          reads and prints, changes nothing
only=002     one railing only (001, 002, 003, 005 or 006)
save         saves the open copy at the end, only if there is no FLAG; without this word nothing is saved
1. KORKULUK - 001 (east end) and 002 (both ends): the reference line runs on to the wall. Archicad cannot change the line of a railing, so it is made again from itself: new GUIDs, printed.
2. Open ends: rail extension from 0.20 m to half a post, so that the rails end flush with the last post. Rails without an extension stay as they are.
v2: end points on the railings' own reference lines (the posts stand 0.05 m beside them); groups are suspended during the run.
Every value is read back; a line with FLAG names each difference. Coordinates in m, as in the file."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_ifc_to_glb_v6 as C

MARK = "_railing_ends_"
NEAR, SAME = 0.03, 0.002      # m: node to the listed node position; read-back values
# railing: GUID, half a post, ends as (node of the reference line, new position or None)
RAILS = {
    "001": ("1F6361EC-29E4-E659-6C7C-BE9BC1076F5C", 0.020, [((60.230, -64.777), None), ((77.026, -64.777), (77.280, -64.777))]),
    "002": ("F664EFE1-9FEF-886A-1EE1-C091834E5AE2", 0.020, [((81.430, -63.815), (81.430, -64.430)), ((81.430, -55.262), (81.430, -55.080))]),
    "003": ("1C5FE4DD-3D52-371E-27EA-47FFE912A10B", 0.020, [((77.670, -54.600), None), ((77.670, -47.934), None)]),
    "005": ("0E7C156A-CE5E-2BB2-C09E-4B760DCB823B", 0.020, [((77.670, -47.934), None)]),
    "006": ("BBF81DE8-63DC-96FC-B983-5530B26B1E83", 0.012, [((60.230, -64.827), None)]),
}
TYPES = "Wall Column Beam Window Door Object Lamp Slab Roof Mesh Zone CurtainWall Shell Skylight Morph Stair Railing Opening Hotlink".split()
FLAGS = []


def flag(s):
    FLAGS.append(s)
    print("  FLAG", s)


def railing(port, guid):
    q = C.tapir(port, "GetDetailsOfElements", {"elements": [{"elementId": {"guid": guid}}]}).get("detailsOfElements", [])
    if not q or q[0].get("type") != "Railing":
        raise SystemExit(f"FLAG stop: no railing {guid} in this file")
    d = q[0]["details"]
    return q[0], [(p["x"], p["y"]) for p in d["referenceLine"]], d["nodes"]


def all_of(port, typ):
    return C.tapir(port, "GetElementsByType", {"elementType": typ}).get("elements", [])


def boxes(port):     # every element of the plan with its 3D box
    out = {}
    for t in TYPES:
        try:
            el = all_of(port, t)
        except Exception as e:
            print("  type not listed:", t, str(e)[:80])
            continue
        for k in range(0, len(el), 500):
            part = el[k:k + 500]
            for e, b in zip(part, C.tapir(port, "Get3DBoundingBoxes", {"elements": part}).get("boundingBoxes3D", [])):
                b = b.get("boundingBox3D")
                out[e["elementId"]["guid"].upper()] = (t, {k_: round(v, 4) for k_, v in b.items()} if b else None)
    return out


def box(port, guid):
    return C.tapir(port, "Get3DBoundingBoxes", {"elements": [{"elementId": {"guid": guid}}]})["boundingBoxes3D"][0].get("boundingBox3D")


def node_at(line, p):      # first or last node at the listed place
    i = min((0, len(line) - 1), key=lambda k: math.dist(line[k], p))
    return i if math.dist(line[i], p) <= NEAR else None


def ends(node):            # (place in the node, extension length) of its rail end models
    out = [((k,), node[k].get("firstExtrusionLength")) for k in ("toprailEnd", "railEnd") if node.get(k)]
    return out + [(("handrailEnds", i), h.get("firstExtrusionLength")) for i, h in enumerate(node.get("handrailEnds") or [])]


def recreate(port, name, guid, line, moves):
    new = list(line)
    for i, q in moves:
        new[i] = q
    print(f"  new line {[(round(x, 3), round(y, 3)) for x, y in new]}")
    side = "yMin yMax zMin zMax" if abs(line[-1][0] - line[0][0]) > abs(line[-1][1] - line[0][1]) else "xMin xMax zMin zMax"
    b0 = box(port, guid)
    before = {e["elementId"]["guid"].upper() for e in all_of(port, "Railing")}
    r = C.tapir(port, "RecreateRailings", {"railings": [{"elementId": {"guid": guid}, "coordinates": [{"x": x, "y": y} for x, y in new]}]})
    print("  answer:", json.dumps(r)[:500])
    fresh = {e["elementId"]["guid"].upper() for e in all_of(port, "Railing")} - before
    if len(fresh) != 1:
        raise SystemExit(f"FLAG stop: {name}: {len(fresh)} new railings instead of one; close without saving")
    g = fresh.pop()
    line2 = railing(port, g)[1]
    if len(line2) != len(new) or any(math.dist(a, b) > SAME for a, b in zip(line2, new)):
        flag(f"{name}: line read back {line2}")
    b1 = box(port, g)
    if not b0 or not b1 or any(abs(b0[k] - b1[k]) > SAME for k in side.split()):
        flag(f"{name}: the new railing stands on another side or height: {b0} -> {b1}")
    print(f"  {name}: old GUID {guid}, new GUID {g}")
    return g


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


def main():
    port, want, rest = int(sys.argv[1]), sys.argv[2], [q.lower() for q in sys.argv[3:]]
    bad = [q for q in rest if q not in ("dry", "save") and not (q.startswith("only=") and q[5:] in RAILS)]
    pn = C.tapir(port, "GetProjectInfo").get("projectName") or ""
    if bad or pn != want or MARK not in pn.lower():
        raise SystemExit(f"FLAG stop: open file '{pn}', expected '{want}' with '{MARK}' in its name; words not understood: {bad}")
    only = [q[5:] for q in rest if q.startswith("only=")]
    keys, dry = only or list(RAILS), "dry" in rest
    if not dry:
        C.tapir(port, "SetSuspendGroupsMode", {"suspendGroups": True})
        if C.tapir(port, "GetSuspendGroupsMode").get("suspendGroups") is not True:
            raise SystemExit("FLAG stop: groups are not suspended; nothing changed")
        print("groups suspended for this run; they stay suspended afterwards (Edit, Grouping)")
    b0 = {} if dry else boxes(port)
    old, new = set(), set()
    for k in keys:
        guid, half, pts = RAILS[k]
        name = "KORKULUK - " + k
        q, line, nodes = railing(port, guid)
        print(f"{name} ({q.get('id')}): line {[(round(x, 3), round(y, 3)) for x, y in line]}, {len(nodes)} nodes")
        at = [node_at(line, p) for p, _ in pts]
        if q.get("id") != name or None in at:
            flag(f"{name}: name or end nodes differ from the list {[p for p, _ in pts]}: left as it is")
            continue
        for i, (p, to) in zip(at, pts):
            print(f"  end {p}: extensions {ends(nodes[i])}" + (f", moves to {to}" if to else "") + f"; wanted extension {half}; visible posts {nodes[i].get('visiblePostNum')}, post offset {nodes[i].get('postOffset')}")
        if dry:
            continue
        moves = [(i, to) for i, (p, to) in zip(at, pts) if to]
        old.add(guid)
        if moves:
            guid = recreate(port, name, guid, line, moves)
            if railing(port, guid)[0].get("id") != name:
                flag(f"{name}: the new railing has another name")
        new.add(guid)
        shorten(port, name, guid, half, [to or p for p, to in pts])
    if dry:
        return print("dry: nothing changed;", len(FLAGS), "FLAG")
    b1 = boxes(port)
    for g in sorted(set(b0) | set(b1)):
        if g not in old | new and b0.get(g) != b1.get(g):
            flag(f"another element changed: {g} {b0.get(g)} -> {b1.get(g)}")
    print(f"elements before {len(b0)}, after {len(b1)}; FLAG lines {len(FLAGS)}")
    if "save" not in rest:
        return print("not saved (the word save was not given)")
    if FLAGS:
        raise SystemExit("FLAG stop: not saved")
    print("saved:", json.dumps(C.tapir(port, "SaveProject"))[:200])


main()
