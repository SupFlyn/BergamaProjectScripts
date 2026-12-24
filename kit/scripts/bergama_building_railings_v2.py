"""Adds missing guard railings to a COPY of a building file, made like a railing that the file already has.  v2, 24 Dec 2026
python bergama_building_railings_v2.py PORT PROJECTNAME hub|begum [dry]     (dry: reads and prints the lines, changes nothing)
hub    the terrace edge, along given corner points that must lie on the slab outline
begum  the open sides of the two corrected stair openings: the outline is read from the slab, sides with a wall and the sides where a stair arrives or starts stay free
The new railing takes all settings from the template railing. How far the template stands inside its slab edge, and on which hand it has the floor, is read from the file and kept.
It stops without saving if the open file is not a railing copy, or if any other element changed its box."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_ifc_to_glb_v6 as C

HUB_RAIL, BEG_RAIL = "6A396AF1-0DFF-46BC-A7CC-29933BAEE433", "1F6361EC-29E4-E659-6C7C-BE9BC1076F5C"      # RAILING - 011, KORKULUK - 001
JOBS = {             # all points in file coordinates, m
    "hub": [dict(id="RAILING - 048", slab="7A35CF11-DB2B-4C2B-9EE7-D1A8583453C7", name="SLA - 048", like=HUB_RAIL,
                 # north end = where the ground is less than 0.5 m lower (bergama_rail_check_v2.py; measure again when the site round the hub changes)
                 line=[(28.75, 17.676), (24.256, 17.676), (24.256, 18.005), (24.304, 20.615), (24.280, 31.346), (30.5, 31.375)])],
    "begum": [dict(id="KORKULUK - 020", slab="4E7A5CE3-973D-E250-1F2F-4EB196DBA766", name="DSM - 020", like=BEG_RAIL,
                   free=[(71.209, -60.740), (74.760, -61.010)]),         # last step of the lower stair; lift door and first step of the upper stair
              dict(id="KORKULUK - 021", slab="AE8753DA-39FA-439F-627F-787F5F201C86", name="DSM - 021", like=BEG_RAIL,
                   free=[(113.320, -48.620)])],                          # last step of the stair; the lift front stays guarded: the shaft ends 0.2 m above this floor
}
TOL, NEAR_FREE = 0.02, 0.12      # m: a given point to the slab outline; a free point to the side it stands for
WALL_GAP, GUARD = 0.12, 0.9      # m: a wall this close to the edge and this high above the floor makes a railing needless
STEP, SHORT = 0.05, 0.2          # m: sampling along a side; shorter open pieces are listed, not built
TYPES = "Wall Column Beam Window Door Object Lamp Slab Roof Mesh Zone CurtainWall Shell Skylight Morph Stair Railing Opening Hotlink".split()


def seg(p, a, b):    # distance of a point from a piece of line
    vx, vy = b[0] - a[0], b[1] - a[1]
    n = vx * vx + vy * vy
    t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / n)) if n else 0
    return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)


def off(p, poly):
    return min(seg(p, a, b) for a, b in zip(poly, poly[1:] + poly[:1]))


def inside(p, q):
    c = False
    for a, b in zip(q, q[1:] + q[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


def details(port, guids):
    return C.tapir(port, "GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in guids]}).get("detailsOfElements", [])


def find(port, typ, guid, name=None):      # by id number, else by its name if that name exists once
    q = details(port, [guid])
    if q and q[0].get("type") == typ:
        return q[0]
    el = C.tapir(port, "GetElementsByType", {"elementType": typ}).get("elements", []) if name else []
    hit = [d for d in details(port, [e["elementId"]["guid"] for e in el]) if d.get("id") == name] if el else []
    if len(hit) != 1:
        raise SystemExit(f"FLAG stop: {typ} {name or guid} not found ({len(hit)} with that name)")
    print("note:", name, "found by its name, not by its id number")
    return hit[0]


def ring(points):
    r = [(p["x"], p["y"]) for p in points]
    return r[:-1] if len(r) > 1 and math.dist(r[0], r[-1]) < 1e-6 else r


def shape(slab):
    d = slab["details"]
    return ring(d["polygonOutline"]), [ring(h["polygonOutline"]) for h in d.get("holes") or []], d["zCoordinate"]


def floor_left(a, b, out, holes, d=0.25):      # is there floor on the left hand / on the right hand of a line
    n = math.dist(a, b)
    m, u = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
    on = [inside(p, out) and not any(inside(p, h) for h in holes) for p in ((m[0] - u[1] * d, m[1] + u[0] * d), (m[0] + u[1] * d, m[1] - u[0] * d))]
    if on[0] == on[1]:
        raise SystemExit(f"FLAG stop: floor side not clear at {m}: {on}")
    return on[0]


def shift(line, d):  # the line moved d to its left hand, corners kept
    out = []
    for k, p in enumerate(line):
        ns = []
        for a, b in ([(line[k - 1], p)] if k else []) + ([(p, line[k + 1])] if k < len(line) - 1 else []):
            n = math.dist(a, b)
            ns.append((-(b[1] - a[1]) / n, (b[0] - a[0]) / n))
        x, y = sum(n[0] for n in ns), sum(n[1] for n in ns)
        f = d / (x * ns[0][0] + y * ns[0][1])
        out.append((round(p[0] + x * f, 4), round(p[1] + y * f, 4)))
    return out


def open_sides(port, j, holes, z):
    hit = [h for h in holes if all(off(p, h) < NEAR_FREE for p in j["free"])]
    if len(hit) != 1:
        raise SystemExit(f"FLAG stop: {j['name']}: {len(hit)} openings touch all points where the stair arrives; the opening is not corrected yet?")
    h = hit[0]
    el = C.tapir(port, "GetElementsByType", {"elementType": "Wall"}).get("elements", [])
    walls = []
    for b in C.tapir(port, "Get3DBoundingBoxes", {"elements": el}).get("boundingBoxes3D", []):
        b = b.get("boundingBox3D")
        if b and b["zMin"] < z + 0.3 and b["zMax"] > z + GUARD:
            walls.append(b)
    marks = []       # (piece of the outline, position, open)
    for k, (a, b) in enumerate(zip(h, h[1:] + h[:1])):
        n = max(1, round(math.dist(a, b) / STEP))
        free = any(seg(p, a, b) < NEAR_FREE and seg(p, a, b) == off(p, h) for p in j["free"])
        nw = 0
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            x, y = a[0] + (b[0] - a[0]) * (t0 + t1) / 2, a[1] + (b[1] - a[1]) * (t0 + t1) / 2
            w = any(q["xMin"] - WALL_GAP < x < q["xMax"] + WALL_GAP and q["yMin"] - WALL_GAP < y < q["yMax"] + WALL_GAP for q in walls)
            nw += w
            at = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (t0, t1)]
            marks.append((k, at, not free and not w))
        print(f"  side {k}: ({a[0]:.3f}, {a[1]:.3f}) to ({b[0]:.3f}, {b[1]:.3f}) {math.dist(a, b):.2f} m:", "stair or lift, stays free" if free else f"wall on {100 * nw // n} %")
    if all(m[2] for m in marks):
        raise SystemExit("FLAG stop: the opening has no side with a wall or a stair")
    s = next(i for i, m in enumerate(marks) if not m[2])
    runs, cur = [], None
    for k, at, o in marks[s:] + marks[:s]:
        if not o:
            cur = None
            continue
        if cur is None:
            cur = [k, [at[0], at[1]]]
            runs.append(cur)
        elif cur[0] == k:
            cur[1][-1] = at[1]
        else:
            cur[0] = k
            cur[1].append(at[1])
    return [r[1] for r in runs]


def boxes(port):     # every element of the plan with its 3D box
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
                out[e["elementId"]["guid"].upper()] = (t, tuple(round(v, 4) for _, v in sorted(b.items())) if b else None)
    return out


def under(port, line):                         # the slab whose outline the template railing follows
    m, z = [(p + q) / 2 for p, q in zip(line[0], line[1])], line[2]
    el = C.tapir(port, "GetElementsByType", {"elementType": "Slab"}).get("elements", [])
    c = []
    for d in details(port, [e["elementId"]["guid"] for e in el]):
        if d.get("type") == "Slab" and abs(d["details"]["zCoordinate"] - z) < 0.05:
            out, holes, _ = shape(d)
            c.append((min(off(m, r) for r in [out] + holes), d.get("id"), out, holes))
    c.sort(key=lambda q: q[0])
    if not c or c[0][0] > 0.15:
        raise SystemExit(f"FLAG stop: no slab edge beside the template railing: {[q[:2] for q in c[:3]]}")
    return c[0]


def main():
    port, want, key, dry = int(sys.argv[1]), sys.argv[2], sys.argv[3], "dry" in sys.argv[4:]
    pn = C.tapir(port, "GetProjectInfo").get("projectName") or ""
    if want.lower() not in pn.lower() or "_railings_" not in pn.lower():
        raise SystemExit(f"FLAG stop: the open file is '{pn}', not the railing copy '{want}'")
    stories = {s["index"]: s["level"] for s in C.tapir(port, "GetStories").get("stories", [])}
    data = []
    for j in JOBS[key]:
        like = find(port, "Railing", j["like"])
        t = like["details"]
        ref = ring(t["referenceLine"])
        k = max(range(len(ref) - 1), key=lambda i: math.dist(ref[i], ref[i + 1]))      # its longest piece
        gap, sid, so, sh = under(port, (ref[k], ref[k + 1], t["zCoordinate"]))
        left = floor_left(ref[k], ref[k + 1], so, sh)
        print(f"template {like.get('id')}: {t['height']} m high, layer {like.get('layerIndex')}, {gap:.3f} m inside the edge of {sid}, floor on its {'left' if left else 'right'}")
        slab = find(port, "Slab", j["slab"], j["name"])
        out, holes, z = shape(slab)
        if "line" in j:
            far = [(p, round(off(p, out), 3)) for p in j["line"] if off(p, out) > TOL]
            if far:
                raise SystemExit(f"FLAG stop: points not on the slab edge {far}; outline {out}")
            lines = [j["line"]]
        else:
            print(j["name"], "openings in the slab:", len(holes))
            lines = open_sides(port, j, holes, z)
        fl = slab["floorIndex"]
        for n, line in enumerate(lines):
            L = sum(math.dist(a, b) for a, b in zip(line, line[1:]))
            if L < SHORT:
                print(f"  FLAG open piece of {L:.2f} m at {line[0]} is too short, not built")
                continue
            m = max(range(len(line) - 1), key=lambda i: math.dist(line[i], line[i + 1]))
            if floor_left(line[m], line[m + 1], out, holes) != left:
                line = line[::-1]
            line = shift(line, gap if left else -gap)
            i = j["id"] + (f"{chr(97 + n)}" if len(lines) > 1 else "")
            print(f"{i}: {L:.2f} m, floor level {z}, story {fl} at {stories[fl]}, points {line}")
            data.append(dict(id=i, templateElementId={"guid": like.get("guid") or j["like"]}, floorIndex=fl, bottomOffset=round(z - stories[fl], 4),
                             coordinates=[dict(x=a, y=b) for a, b in line]))
        if not lines:
            print(f"{j['name']}: every side has a wall, the lift or a stair: no railing needed")
    if dry or not data:
        return print("nothing changed")
    b0 = boxes(port)
    r = C.tapir(port, "CreateRailings", {"railingsData": data})
    print(json.dumps(r)[:600])
    new = {e["elementId"]["guid"].upper() for e in r.get("elements", []) if "elementId" in e}
    b1 = boxes(port)
    lost, changed, extra = set(b0) - set(b1), [g for g in b0 if g in b1 and b0[g] != b1[g]], set(b1) - set(b0) - new
    print(f"elements before {len(b0)}, after {len(b1)}, new {len(new)}; missing {len(lost)}, changed {len(changed)}, unexpected {len(extra)}")
    for g in sorted(new):
        print("  new", g, b1.get(g))
    for g in (list(lost) + changed + list(extra))[:20]:
        print("  FLAG", g, b0.get(g), "->", b1.get(g))
    if len(new) != len(data) or lost or changed or extra:
        raise SystemExit("FLAG stop: not saved")
    print("saved:", json.dumps(C.tapir(port, "SaveProject"))[:200])


main()
