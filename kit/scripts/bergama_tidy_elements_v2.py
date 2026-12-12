# -*- coding: utf-8 -*-
"""Tidy elements, v2 (12 Dec 2026). Archicad + Tapir, any open file. Asks before it changes anything.

v2 (Aras 19:52 UTC "no slab stays seperate", the raised ceiling slab over the WC row included): on each story ALL
slabs that touch or overlap in plan join, whatever their level, thickness or material: the biggest keeps its level and
settings, the others are deleted (a raised piece over a lower one goes; the big one covers its area).

Aras 12 Dec 19:50 UTC: "why not elements doesnt have their toplinks", "reconstruct every building file accordingly",
"like you have many slabs at the same height that are constructed as a different element next to each other".

1 SLABS: slabs on the same story with the same level, thickness and structure (building material / composite) that
  touch or overlap become ONE slab: the biggest keeps its settings and gets the joined outline (holes kept), the
  others are deleted. Curved slabs (arcs) are left as they are.
2 TOP LINKS: walls and upright columns with a fixed height whose top is exactly (1 mm) at the next story's level
  get linked to that story (offset 0). Walls cut to a roof, slanted columns and everything else stay as they are.
First it only COUNTS and prints what it would do, then asks "Apply? (y/n)". It does not save: check, then save.
Needs shapely for step 1 (pip install shapely); without it only step 2 runs.

Run:  python bergama_tidy_elements_v2.py            (asks which open Archicad)
      python bergama_tidy_elements_v2.py 19724      (that Archicad's port)
"""
import json, math, sys, urllib.request

try:
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
except ImportError:
    Polygon = None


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


def get(d, *keys):
    """first of keys found anywhere in d (depth first)"""
    if isinstance(d, dict):
        for k in keys:
            if k in d:
                return d[k]
        for v in d.values():
            r = get(v, *keys)
            if r is not None:
                return r
    return None


def details(port, guids):
    out = []
    for i in range(0, len(guids), 300):
        r = call(port, "GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in guids[i:i + 300]]})
        out += r.get("detailsOfElements") or []
    return out


def ids(port, typ):
    r = call(port, "GetElementsByType", {"elementType": typ})
    return [e["elementId"]["guid"] for e in (r.get("elements") or []) if e.get("elementId")]


def ok_count(r, n):
    res = r.get("executionResults") or []
    return sum(1 for x in res if isinstance(x, dict) and x.get("success") is not False) if res else n


def xy(pts):
    return [(p["x"], p["y"]) for p in pts or []]


def plan_slabs(port):
    if Polygon is None:
        print("slabs: shapely is not installed (pip install shapely): slabs not joined")
        return []
    g = ids(port, "Slab")
    ds = details(port, g)
    groups = {}
    for guid, d in zip(g, ds):
        if get(d, "polygonArcs"):
            continue
        out = xy(get(d, "polygonOutline", "polygonCoordinates"))
        if len(out) < 3:
            continue
        holes = [xy(h.get("polygonOutline") or h.get("polygonCoordinates")) for h in (get(d, "holes") or []) if isinstance(h, dict)]
        try:
            poly = Polygon(out, [h for h in holes if len(h) >= 3]).buffer(0)
        except Exception:
            continue
        key = get(d, "floorIndex")                    # v2: one group per story, any level / thickness / material
        groups.setdefault(key, []).append((guid, poly))
    jobs = []
    for key, items in groups.items():
        if len(items) < 2:
            continue
        u = unary_union([p.buffer(0.0005, join_style=2) for _g, p in items]).buffer(-0.0005, join_style=2)
        parts = list(u.geoms) if hasattr(u, "geoms") else [u]
        for part in parts:
            mem = [(g_, p) for g_, p in items if part.buffer(0.001).contains(p.representative_point()) and part.intersects(p)]
            if len(mem) < 2:
                continue
            keep = max(mem, key=lambda t: t[1].area)[0]
            part = part.simplify(0.0005)
            jobs.append((keep, [g_ for g_, _p in mem if g_ != keep], part))
    return jobs


def plan_links(port):
    st = call(port, "GetStories")
    lv = {s.get("index"): s.get("level") for s in (st.get("stories") or [])}
    jobs = []
    for typ in ("Wall", "Column"):
        g = ids(port, typ)
        for guid, d in zip(g, details(port, g)):
            if get(d, "relativeTopStory") not in (0, None):
                continue
            fl, h, b = get(d, "floorIndex"), get(d, "height"), get(d, "bottomOffset") or 0.0
            sa = get(d, "slantAngle")
            if fl is None or h is None or fl + 1 not in lv or fl not in lv:
                continue
            if typ == "Column" and sa is not None and abs(sa - math.pi / 2.0) > 1e-3:
                continue
            if abs(lv[fl] + b + h - lv[fl + 1]) <= 0.001:
                jobs.append((typ, guid))
    return jobs


def main():
    port = pick_port()
    print("File: %s (port %d)" % (project(port), port))
    sj = plan_slabs(port)
    lj = plan_links(port)
    print("would join %d slabs into %d (%d slabs deleted after their outline goes to the biggest one)" % (
        sum(len(o) + 1 for _k, o, _p in sj), len(sj), sum(len(o) for _k, o, _p in sj)))
    print("would link %d walls and %d columns to the story above (top already there, offset 0)" % (
        sum(1 for t, _g in lj if t == "Wall"), sum(1 for t, _g in lj if t == "Column")))
    if not sj and not lj:
        print("Nothing to do.")
        return
    if input("Apply? (y/n): ").strip().lower() != "y":
        print("Nothing changed.")
        return
    n_j = n_d = 0
    for keep, others, part in sj:
        it = {"elementId": {"guid": keep}, "polygonOutline": [{"x": x, "y": y} for x, y in list(part.exterior.coords)[:-1]]}
        if part.interiors:
            it["holes"] = [{"polygonOutline": [{"x": x, "y": y} for x, y in list(h.coords)[:-1]]} for h in part.interiors]
        try:
            r = call(port, "ModifySlabs", {"slabsWithDetails": [it]})
        except Exception as ex:
            print("  slab %s not changed: %s" % (keep, ex))
            continue
        if ok_count(r, 1) != 1:
            print("  slab %s not changed: %s" % (keep, json.dumps(r)[:200]))
            continue
        n_j += 1
        call(port, "DeleteElements", {"elements": [{"elementId": {"guid": g_}} for g_ in others]})
        n_d += len(others)
    print("slabs: %d joined outlines, %d slabs deleted" % (n_j, n_d))
    for typ, cmd, key in (("Wall", "ModifyWalls", "wallsWithDetails"), ("Column", "ModifyColumns", "columnsWithDetails")):
        its = [{"elementId": {"guid": g_}, "relativeTopStory": 1, "topOffset": 0.0} for t, g_ in lj if t == typ]
        if its:
            r = call(port, cmd, {key: its})
            print("%ss linked to the story above: %d of %d" % (typ.lower(), ok_count(r, len(its)), len(its)))
    print("Done. Nothing was saved: check the file, then save it yourself.")


if __name__ == "__main__":
    main()
