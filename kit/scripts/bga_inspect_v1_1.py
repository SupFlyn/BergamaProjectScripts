# -*- coding: utf-8 -*-
r"""Bergama: BGA inspection marks v1.1 (29 Nov 2026, laptop; JOB 32; v1.1: --reset first empties "BGA Inspect" and
"BGA Inspect note" on every element that has a value (a copied file carries the marks of its source); uses bga_sweep_v2_1;
the bridge roof 13283684 is Open #24 only when one of its ends misses the built surface 0.5 m beyond by over 0.01 m).
v1 (coordinator JOB 30, Aras 29 Nov 11:48 UTC "Yes, save them
in the built file"). Writes two custom properties into the OPEN Archicad project (the built proposal file):
  BGA Inspect       single choice: Open / Fixed - confirm
  BGA Inspect note  text: tracker item numbers (kit/notes/archicad_feedback_tracker.md), e.g. "#27 #8"
Which elements (from the bga_sweep_v2 dumps cached\bga_sweep\<before>.json / <after>.json; the after dump must be of
the same file, a copy, so the guids match):
  Open           what the sweep flags in the after file: gaps (#27), height steps (#27; a step between two different
                 kinds up to 0.08 m is left out: the planned levels of #1 differ by up to 0.075 m), bike jogs (#25: the
                 bike pieces within 1 m of the notch), spike tips (#8), river faces over 0.10 m (#21), walls over the
                 promenade (#20), floating reeds (#38; reeds under the surface are left out: the sweep's surface takes the
                 highest one, terrain over the bed included), benches / trees off the surface (#39), canopy piers off
                 the surface (#13), rows of terraces whose top differs from the paving behind by over 0.05 m (#29) or
                 with bare ground behind (#30), the bridge roof 13283684 (#24), the terrain pieces under the 5 largest
                 shore cuts and fills (#19); boulders are left out (all sunk up to 0.50 m, looks deliberate, unverified)
  Fixed - confirm  (not already Open) covers within 1 m of a shore wall the after file no longer has (#20), terrace row
                 slabs new or changed in the after file (#29), bike pieces within 1 m of a jog the after file no longer
                 has (#25), covers within 0.1 m of a gap the after file no longer has (#27)
  py -3 bga_inspect_v1_1.py <before dump> <after dump> [--write] [--reset]
Without --write it only counts. With --write: creates the properties (group "BGA"), writes the values, checks 100
elements' Element ID and 3D box before / after, saves the project.
"""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bga_sweep_v2_1 as S
import numpy as np
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree

VERSION = "v1.1"


def sets(before, after):
    origin = [30300.0, 31800.0]
    try:
        with open(os.path.join(S.ROOT, "cached", "bergama_archicad_proposal", "acbuild.json"), encoding="utf-8") as fh:
            origin = json.load(fh)["origin"]
    except Exception:
        pass
    KT = S.load_kinds(origin)
    Db, Da = S.load(before), S.load(after)
    Rb, Ra = S.analyse(Db, origin, KT), S.analyse(Da, origin, KT)
    Ea = Da["elements"]
    by8 = {}
    for e in Ea:
        by8.setdefault(e["guid"][:8], []).append(e)

    def g_of(tag):
        k = tag.split(" ")[0]
        es = by8.get(k) or []
        eid = tag[len(k) + 1:]
        es = [e for e in es if (e.get("eid") or "").split("@")[0] == eid] or es
        return es[0]["guid"] if len(es) == 1 else None

    OPEN, FIX = {}, {}

    def add(d, g, item):
        if g:
            d.setdefault(g, set()).add(item)

    for g in Ra["gaps"]:
        add(OPEN, g_of(g[4]), "#27")
        add(OPEN, g_of(g[5]), "#27")
    planned_out = 0
    for st in Ra["steps"]:
        k1, k2 = st[5].split(" / ")
        if k1 != k2 and st[0] <= 0.08:
            planned_out += 1
            continue
        add(OPEN, g_of(st[3]), "#27")
        add(OPEN, g_of(st[4]), "#27")
    meshes = [(e, S.poly_of(e)) for e in Ea if e["type"] == "Mesh" and e["layer"] in (S.L_PROP, S.L_STREETS)]
    meshes = [(e, P) for e, P in meshes if P is not None]
    tree = STRtree([P for e, P in meshes])
    kinds = {}
    for e, P in meshes:
        hit = list(KT[0].query(P.representative_point(), predicate="intersects"))
        kinds[e["guid"]] = ("street" if e["layer"] == S.L_STREETS else
                            (KT[2][min(hit, key=lambda i: KT[1][i].area)] if hit else "other"))

    def near(x, y, r, kind=None):
        out = []
        for i in tree.query(Point(x, y).buffer(r), predicate="intersects"):
            e = meshes[i][0]
            if kind is None or kinds.get(e["guid"]) == kind:
                out.append(e["guid"])
        return out

    for j in Ra["jogs"]:
        for g in near(j[1], j[2], 1.0, "bike"):
            add(OPEN, g, "#25")
    for sp in Ra["spikes"]:
        add(OPEN, g_of(sp[3]), "#8")
    for f in Ra["faces"]:
        if f[0] > 0.10:
            add(OPEN, g_of(f[3]), "#21")
    for w in Ra["walls"]:
        add(OPEN, g_of(w[3]), "#20")
    ob = Ra["objects"]
    for x in ob.get("reeds", []):
        if x[0] > 0:
            add(OPEN, g_of(x[3]), "#38")
    for k in ("benches", "trees"):
        for x in ob.get(k, []):
            add(OPEN, g_of(x[3]), "#39")
    for x in ob.get("piers", []):
        add(OPEN, g_of(x[3]), "#13")
    slabs = {e["guid"]: (e, S.poly_of(e)) for e in Ea if e["type"] == "Slab" and e["layer"] == S.L_PROP}
    rows = [(g, P) for g, (e, P) in slabs.items() if P is not None and
            len(STRtree([p.buffer(0.5) for p in KT[4]]).query(P.representative_point(), predicate="intersects"))]
    # terrace rows by group (the sweep's grouping: touching row slabs)
    from shapely.ops import unary_union
    U = unary_union([P.buffer(0.01) for g, P in rows])
    groups = {}
    for g, P in rows:
        for gi, G in enumerate(getattr(U, "geoms", [U])):
            if G.intersects(P.representative_point()):
                groups.setdefault(gi, []).append((g, P))
                break
    for gi, rs in groups.items():
        c = unary_union([P for g, P in rs]).centroid
        t = min(Ra["terraces"], key=lambda u: math.hypot(u["x"] - c.x, u["y"] - c.y)) if Ra["terraces"] else None
        if t is None or math.hypot(t["x"] - c.x, t["y"] - c.y) > 1.0:
            continue
        for g, P in rs:
            if t["med"] is not None and abs(t["med"]) > 0.05:
                add(OPEN, g, "#29")
            if t["bare"]:
                add(OPEN, g, "#30")
    for e in Ea:
        if e["type"] == "Roof" and e["guid"].upper().startswith("13283684"):
            ends = S.bridge_ends(e, Ra["_built"]) or []      # v1.1: only when an end misses the surface beyond
            if any(q["beyond"] is None or abs(q["deck"] - q["beyond"]) > 0.01 for q in ends) or not ends:
                add(OPEN, e["guid"], "#24")
    sh = S.shore(Rb, Ra)
    terr = [(e, S.poly_of(e)) for e in Ea if e["type"] == "Mesh" and e["layer"] == S.L_TERRAIN]
    terr = [(e, P) for e, P in terr if P is not None]
    if sh:
        for lab, d, x, y, L_, prof in sh[0]:
            for e, P in terr:
                if P.contains(Point(x, y)):
                    add(OPEN, e["guid"], "#19")
    # Fixed - confirm
    gb = {e["guid"] for e in Ea}
    riv = Ra["_river"]
    for e in Db["elements"]:
        if e["type"] == "Wall" and e["layer"] in (S.L_PROP, S.L_OTHER) and e["guid"] not in gb and "begCoordinate" in e["d"]:
            a, b = e["d"]["begCoordinate"], e["d"]["endCoordinate"]
            ln = LineString([(a["x"], a["y"]), (b["x"], b["y"])])
            if riv is not None and riv.distance(ln) <= 30.0:
                for i in tree.query(ln.buffer(1.0), predicate="intersects"):
                    add(FIX, meshes[i][0]["guid"], "#20")
    eb = {e["guid"]: e.get("eid") for e in Db["elements"]}
    for g, P in rows:
        if g not in eb or eb[g] != slabs[g][0].get("eid"):
            add(FIX, g, "#29")
    for j in Rb["jogs"]:
        if not any(math.hypot(j[1] - k[1], j[2] - k[2]) < 0.5 for k in Ra["jogs"]):
            for g in near(j[1], j[2], 1.0, "bike"):
                add(FIX, g, "#25")
    ag = [(g[2], g[3]) for g in Ra["gaps"]]
    agt = STRtree([Point(x, y) for x, y in ag]) if ag else None
    for g in Rb["gaps"]:
        p = Point(g[2], g[3])
        if agt is not None and len(agt.query(p.buffer(0.2), predicate="intersects")):
            continue
        for gg in near(g[2], g[3], 0.1):
            add(FIX, gg, "#27")
    for g in list(FIX):
        if g in OPEN:
            OPEN[g] |= FIX.pop(g)          # Open wins; the note keeps both items
    return OPEN, FIX, planned_out


def _all_items(sysid):
    out = []

    def walk(ch):
        for c in ch or []:
            it = c.get("classificationItem") or c
            if it.get("classificationItemId"):
                out.append(it["classificationItemId"])
            walk(it.get("children"))

    r = S.post({"command": "API.GetAllClassificationsInSystem", "parameters": {"classificationSystemId": sysid}})
    walk((r.get("result") or {}).get("classificationItems"))
    return out


def reset(pid_v, pid_n):
    """v1.1: empty both properties on every element that has either (all element types)"""
    gs = []
    for t in ("Wall", "Column", "Beam", "Window", "Door", "Object", "Lamp", "Slab", "Roof", "Mesh", "Zone", "CurtainWall",
              "Shell", "Skylight", "Morph", "Stair", "Railing", "Opening"):
        try:
            gs += [e["elementId"]["guid"] for e in S.tapir("GetElementsByType", {"elementType": t})["elements"]]
        except Exception:
            pass
    had = []
    for i in range(0, len(gs), 2000):
        part = gs[i:i + 2000]
        r = S.post({"command": "API.GetPropertyValuesOfElements", "parameters": {
            "elements": [{"elementId": {"guid": g}} for g in part],
            "properties": [{"propertyId": {"guid": pid_v}}, {"propertyId": {"guid": pid_n}}]}}, 1800.0)
        for g, row in zip(part, r["result"]["propertyValuesForElements"]):
            vs = [x.get("propertyValue", {}) for x in row.get("propertyValues", [])]
            if any(v.get("status") == "normal" and v.get("value") not in (None, "", []) for v in vs):
                had.append(g)
    vals = []
    for g in had:
        vals.append({"elementId": {"guid": g}, "propertyId": {"guid": pid_v},
                     "propertyValue": {"type": "singleEnum", "status": "userUndefined"}})
        vals.append({"elementId": {"guid": g}, "propertyId": {"guid": pid_n},
                     "propertyValue": {"type": "string", "status": "normal", "value": ""}})
    ok = bad = 0
    err = None
    for i in range(0, len(vals), 1000):
        r = S.post({"command": "API.SetPropertyValuesOfElements", "parameters": {"elementPropertyValues": vals[i:i + 1000]}}, 1800.0)
        for x in (r.get("result") or {}).get("executionResults") or []:
            if x.get("success"):
                ok += 1
            else:
                bad += 1
                err = err or x
    print(u"reset: %d element(s) had marks; %d values emptied, %d refused%s" % (
        len(had), ok, bad, (u" (first: %s)" % json.dumps(err)[:300]) if err else u""), flush=True)
    return len(had), bad


def write(OPEN, FIX, do_reset=False):
    S.URL[0] = S.find_ac()
    pi = S.tapir("GetProjectInfo")
    print(u"project: %s" % pi.get("projectPath"), flush=True)
    props = S.tapir("GetAllProperties")["properties"]
    have = {p["propertyName"]: p["propertyId"]["guid"] for p in props if p.get("propertyGroupName") == "BGA"}
    items = []
    for sy in S.tapir("GetAllClassificationSystems")["classificationSystems"]:
        items += _all_items(sy["classificationSystemId"])
    avail = [{"classificationItemId": i} for i in items]
    if "BGA Inspect" not in have or "BGA Inspect note" not in have:
        try:
            S.tapir("CreatePropertyGroups", {"propertyGroups": [{"propertyGroup": {"name": "BGA", "description": "Bergama inspection"}}]})
        except Exception as ex:
            print(u"group: %s" % ex)
        defs = []
        if "BGA Inspect" not in have:
            defs.append({"propertyDefinition": {"name": "BGA Inspect", "description": "Open / Fixed - confirm (tracker)",
                                                "type": "singleEnum", "isEditable": True, "availability": avail,
                                                "possibleEnumValues": [{"enumValue": {"displayValue": "Open"}},
                                                                       {"enumValue": {"displayValue": "Fixed - confirm"}}],
                                                "group": {"name": "BGA"}}})
        if "BGA Inspect note" not in have:
            defs.append({"propertyDefinition": {"name": "BGA Inspect note", "description": "tracker item numbers",
                                                "type": "string", "isEditable": True, "availability": avail,
                                                "group": {"name": "BGA"}}})
        r = S.tapir("CreatePropertyDefinitions", {"propertyDefinitions": defs})
        print(u"created: %s" % json.dumps(r)[:400], flush=True)
        props = S.tapir("GetAllProperties")["properties"]
        have = {p["propertyName"]: p["propertyId"]["guid"] for p in props if p.get("propertyGroupName") == "BGA"}
    pid_v, pid_n = have["BGA Inspect"], have["BGA Inspect note"]
    if do_reset:
        n_had, n_bad = reset(pid_v, pid_n)
        if n_bad:
            raise RuntimeError(u"reset refused %d value(s): nothing new written, project not saved" % n_bad)
    r = S.post({"command": "API.GetPropertyIds", "parameters": {"properties": [{"type": "BuiltIn", "nonLocalizedName": "General_ElementID"}]}})
    pid_e = r["result"]["properties"][0]["propertyId"]["guid"]
    allg = list(OPEN) + list(FIX)
    sample = [allg[int(i)] for i in np.linspace(0, len(allg) - 1, min(100, len(allg)))]

    def snap(gs):
        els = [{"elementId": {"guid": g}} for g in gs]
        ids = S.post({"command": "API.GetPropertyValuesOfElements", "parameters": {"elements": els, "properties": [{"propertyId": {"guid": pid_e}}]}})
        bb = S.post({"command": "API.Get3DBoundingBoxes", "parameters": {"elements": els}})
        return (json.dumps(ids["result"]["propertyValuesForElements"]), json.dumps(bb["result"]))

    before = snap(sample)
    vals = []
    for d, lab in ((OPEN, "Open"), (FIX, "Fixed - confirm")):
        for g, its in d.items():
            vals.append({"elementId": {"guid": g}, "propertyId": {"guid": pid_v}, "propertyValue": {"value": lab}})
            vals.append({"elementId": {"guid": g}, "propertyId": {"guid": pid_n},
                         "propertyValue": {"value": u" ".join(sorted(its, key=lambda s: int(s[1:])))}})
    ok, bad, first_err = 0, 0, None
    for i in range(0, len(vals), 1000):
        r = S.tapir("SetPropertyValuesOfElements", {"elementPropertyValues": vals[i:i + 1000]}, 1800.0)
        for x in r.get("executionResults") or []:
            if isinstance(x, dict) and x.get("success"):
                ok += 1
            else:
                bad += 1
                first_err = first_err or x
    print(u"values written: %d ok, %d refused%s" % (ok, bad, (u" (first: %s)" % json.dumps(first_err)[:300]) if first_err else u""), flush=True)
    after = snap(sample)
    print(u"sample of %d: Element IDs %s, 3D boxes %s" % (len(sample), u"unchanged" if after[0] == before[0] else u"CHANGED",
                                                        u"unchanged" if after[1] == before[1] else u"CHANGED"), flush=True)
    rb = S.post({"command": "API.GetPropertyValuesOfElements", "parameters": {
        "elements": [{"elementId": {"guid": g}} for g in allg], "properties": [{"propertyId": {"guid": pid_v}}]}})
    cnt = {}
    for row in rb["result"]["propertyValuesForElements"]:
        v = row["propertyValues"][0].get("propertyValue", {})
        k = v.get("value")
        k = (k.get("displayValue") if isinstance(k, dict) else k) if k is not None else v.get("status")
        cnt[str(k)] = cnt.get(str(k), 0) + 1
    print(u"read back BGA Inspect: %s" % cnt, flush=True)
    S.tapir("SaveProject", {}, 3600.0)
    print(u"project saved", flush=True)


def main():
    a = sys.argv[1:]
    OPEN, FIX, planned_out = sets(a[0], a[1])
    cnt = {}
    for d in (OPEN, FIX):
        for g, its in d.items():
            for it in its:
                cnt[it] = cnt.get(it, 0) + 1
    print(u"Open %d elements, Fixed - confirm %d; steps left out as planned level differences: %d" % (len(OPEN), len(FIX), planned_out))
    for k in sorted(cnt, key=lambda s: int(s[1:])):
        print(u"  %s: %d (Open %d, Fixed - confirm %d)" % (k, cnt[k], sum(1 for v in OPEN.values() if k in v),
                                                         sum(1 for v in FIX.values() if k in v)))
    if "--write" in a:
        write(OPEN, FIX, "--reset" in a)


if __name__ == "__main__":
    main()
