# -*- coding: utf-8 -*-
"""Hub: the three railings (RAILING - 012, 013 ramp; 014 first floor) drawn again on their own line from the project favourite "Metal Railing" (posts every 1 m, balusters every
0.10 m), old ones taken out; line, node heights, height, layer, id and flush ends (0.02 m) kept.  v1, 25 Dec 2026
python -X utf8 bergama_hub_railings_rebuild_v1.py PORT PROJECTNAME [012 013 014] [save]     name must hold "_shelves_railings_v2_"; saves only without FLAG
NOTE: the first railing made from the favourite in an Archicad session gets 24 mm posts, later ones 40 mm (seen 25 Dec, Tapir 3.1.0): make that first one a second time
(its new GUID in H.RAILS) so that all are alike. Needs bergama_hub_shelves_railings_v3.py and bergama_ifc_to_glb_v6.py beside it."""
import collections, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_hub_shelves_railings_v3 as H
C, FAV = H.C, "Metal Railing"
KEEP = ("height", "lateralOffset", "referenceLineLocation", "slantAngle", "skewAngle", "verticalOffset")

def bodies(port, g):
    return C.tapir(port, "Get3DGeometryOfElements", {"elements": [{"elementId": {"guid": g}}]})["geometries3D"][0]["bodies"]

def rebuild(port, k):
    old, half, places = H.RAILS[k]; q, line, nodes = H.railing(port, old); d = q["details"]
    if d["referenceLineArcs"]: raise SystemExit("FLAG stop: arcs in " + k)
    z = [n["elevation"] for n in nodes]; b0 = H.box(port, old)
    r = C.tapir(port, "CreateRailingsFromPolyline", {"railingsData": [dict(favoriteName=FAV, id=q["id"], floorIndex=q["floorIndex"], height=d["height"],
        polylineCoordinates=[dict(x=p[0], y=p[1], z=h) for p, h in zip(line, z)])]})["elements"][0]
    if "elementId" not in r: raise SystemExit("FLAG stop: %s not made: %s" % (k, r))
    new = r["elementId"]["guid"]; H.shorten(port, "RAILING - " + k, new, half, places)
    q1, line1, nodes1 = H.railing(port, new); d1 = q1["details"]
    for f in ("id", "layerIndex", "floorIndex", "type"):
        if q.get(f) != q1.get(f): H.flag("%s %s: %s -> %s" % (k, f, q.get(f), q1.get(f)))
    for f in ("height", "zCoordinate", "bottomOffset"):
        if abs(d[f] - d1[f]) > 1e-4: H.flag("%s %s: %s -> %s" % (k, f, d[f], d1[f]))
    if len(line) != len(line1) or max(math.dist(a, b) for a, b in zip(line, line1)) > 1e-4: H.flag(k + ": line differs")
    if max(abs(a - n["elevation"]) for a, n in zip(z, nodes1)) > 1e-4: H.flag(k + ": node heights differ")
    for i, (a, b) in enumerate(zip(d["segments"], d1["segments"])):
        w = [f for f in KEEP if (a[f] != b[f] if isinstance(a[f], str) else abs(a[f] - b[f]) > 1e-4)]
        if w: H.flag("%s segment %d differs: %s" % (k, i, w))
    b1 = H.box(port, new); print("  box old", {a: round(v, 3) for a, v in b0.items()}); print("  box new", {a: round(v, 3) for a, v in b1.items()})
    for a in b0:
        if (b0[a] - b1[a] if "Min" in a else b1[a] - b0[a]) > 0.03: H.flag("%s: box %s %.3f -> %.3f" % (k, a, b0[a], b1[a]))
    up, sizes = [], collections.Counter()
    for b in bodies(port, new):
        v = b["vertices"]; lo = [min(p[a] for p in v) for a in "xyz"]; hi = [max(p[a] for p in v) for a in "xyz"]
        if hi[2] - lo[2] > 0.9 and max(hi[0] - lo[0], hi[1] - lo[1]) < 0.1:
            up.append(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[0] - lo[0], hi[1] - lo[1])); sizes[(round(hi[0] - lo[0], 3), round(hi[2] - lo[2], 2))] += 1
    print("  upright bodies (width, height): count", dict(sizes)); worst = 0
    for i, (a, b) in enumerate(zip(line1, line1[1:])):
        L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; s = []
        for x, y, wx, wy in up:
            t = (x - a[0]) * ux + (y - a[1]) * uy; off = abs(-(x - a[0]) * uy + (y - a[1]) * ux)
            if off < 0.12 and -0.12 < t < L + 0.12: s.append((t, max(wx, wy) / 2))
        s.sort(); g = max([q2[0] - q2[1] - q3[0] - q3[1] for q3, q2 in zip(s, s[1:])] + [s[0][0] - s[0][1], L - s[-1][0] - s[-1][1]]) if s else L
        worst = max(worst, g); print("  segment %d: %.2f m, %d uprights, largest clear gap %.3f m" % (i, L, len(s), g))
    if worst > 0.1005: H.flag("%s: clear gap %.3f m" % (k, worst))
    r = C.tapir(port, "DeleteElements", {"elements": [{"elementId": {"guid": old}}]}); print("  old one out:", json.dumps(r)[:200])
    return old.upper(), new.upper()

def main():
    port, want, rest = int(sys.argv[1]), sys.argv[2], sys.argv[3:]
    pn = C.tapir(port, "GetProjectInfo").get("projectName") or ""
    if pn != want or "_shelves_railings_v2_" not in pn: raise SystemExit("FLAG stop: open file '%s'" % pn)
    if C.tapir(port, "GetSuspendGroupsMode").get("suspendGroups") is not True: raise SystemExit("FLAG stop: switch Suspend Groups on first")
    ks = [k for k in rest if k in H.RAILS] or list(H.RAILS); b0 = H.boxes(port); out = set(); made = {}
    for k in ks:
        print("RAILING -", k); o, n = rebuild(port, k); out |= {o, n}; made[k] = n
    b1 = H.boxes(port)
    for g in sorted(set(b0) | set(b1)):
        if g not in out and b0.get(g) != b1.get(g): H.flag("another element changed: %s %s -> %s" % (g, b0.get(g), b1.get(g)))
    print("new:", made); print("elements before %d, after %d; FLAG lines %d" % (len(b0), len(b1), len(H.FLAGS)))
    if "save" in rest:
        if H.FLAGS: raise SystemExit("FLAG stop: not saved")
        print("saved:", C.tapir(port, "SaveProject"))

if __name__ == "__main__": main()
