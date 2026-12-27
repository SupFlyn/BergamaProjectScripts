# -*- coding: utf-8 -*-
"""Personal boards (Set C, Panel Review III), step 2: READ-ONLY export of one building pln, v1 (13 Dec 2026).

Archicad + Tapir, any open file (N6, hub, Begum). Changes nothing, saves nothing.
Writes Downloads\\Bergama\\cached\\personal_boards\\<who>_export.json for the diagram script
(abstract zones ex6, zone axo ex5/ex8, programme table, vertical circulation, entrances for the circulation overlay ex1):
  stories  - index, name, level
  zones    - name, number, story, category name + colour, area (Archicad Zone_CalculatedArea), outline + holes
  slabs    - outline per story (building footprint per floor)
  doors    - centre, width, story, exterior = within 0.8 m of the outer edge of that story's slabs (entrances)
  stairs / lifts - plan boxes per story (lift = object whose library part name says lift / elevator / asansor)
  walls    - reference line, thickness, story (outline drawing of the zone axo)
who = n6 / hub / begum, taken from the project name (or --who NAME).
Run:  py -3 bergama_personal_board_export_v1.py            (asks which open Archicad if more than one)
      py -3 bergama_personal_board_export_v1.py 19724 --who hub
Log lines: FLAG = something to check.
"""
import json, os, re, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT_DIR = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "cached", "personal_boards")) else ()), "cached", "personal_boards")
ENTRANCE_TOL = 0.8      # m: a door this close to the outer slab edge counts as an entrance
FLAGS = []


def flag(s):
    FLAGS.append(s)
    print("FLAG " + s)


def call(port, cmd, params=None, tapir=True):
    if tapir:
        p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": cmd}}
        if params is not None:
            p["addOnCommandParameters"] = params
        body = {"command": "API.ExecuteAddOnCommand", "parameters": p}
    else:
        body = {"command": cmd}
        if params is not None:
            body["parameters"] = params
    req = urllib.request.Request("http://127.0.0.1:%d" % port, json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=600).read().decode("utf-8"))
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (cmd, json.dumps(r.get("error"))[:300]))
    if not tapir:
        return r.get("result") or {}
    rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
    if isinstance(rr, dict) and rr.get("error"):
        raise RuntimeError("%s: %s" % (cmd, json.dumps(rr["error"])[:300]))
    return rr


def project(port):
    try:
        r = call(port, "GetProjectInfo")
        return r.get("projectName") or r.get("projectPath") or "untitled", r.get("projectPath") or ""
    except Exception:
        return None, None


def pick_port():
    args = [a for a in sys.argv[1:] if a.isdigit()]
    if args:
        return int(args[0])
    found = [(p, project(p)[0]) for p in range(19723, 19745)]
    found = [(p, n) for p, n in found if n]
    if not found:
        sys.exit("No Archicad with Tapir found on ports 19723-19744.")
    if len(found) == 1:
        return found[0][0]
    for i, (port, nm) in enumerate(found, 1):
        print("%d  %s  (port %d)" % (i, nm, port))
    return found[int(input("Which file? Type its number and press Enter: ").strip()) - 1][0]


def who_of(name):
    if "--who" in sys.argv:
        return sys.argv[sys.argv.index("--who") + 1].lower()
    n = (name or "").lower()
    for k, key in (("n6", "n6"), ("hub", "hub"), ("begum", "begum"), ("community", "begum")):
        if k in n:
            return key
    flag("project name '%s' says neither n6 / hub / begum: saved as 'building'" % name)
    return "building"


def ids(port, typ):
    try:
        r = call(port, "GetElementsByType", {"elementType": typ})
    except Exception as ex:
        flag("GetElementsByType %s: %s" % (typ, str(ex)[:200]))
        return []
    return [e["elementId"]["guid"] for e in (r.get("elements") or []) if e.get("elementId")]


def chunks(port, cmd, guids, key):
    out = []
    for i in range(0, len(guids), 300):
        part = guids[i:i + 300]
        try:
            out += call(port, cmd, {"elements": [{"elementId": {"guid": g}} for g in part]}).get(key) or []
        except Exception as ex:
            flag("%s: %s" % (cmd, str(ex)[:200]))
            out += [{}] * len(part)
    return out


def bb(o):
    o = o or {}
    for k in ("boundingBox2D", "boundingBox3D"):
        if k in o:
            o = o[k]
    return o if "xMin" in o else None


def pts(lst):
    return [(round(float(p["x"]), 3), round(float(p["y"]), 3)) for p in (lst or []) if "x" in p]


def zone_areas(port, guids):
    """Archicad's own zone area (built-in property Zone_CalculatedArea), m2"""
    try:
        r = call(port, "API.GetPropertyIds", {"properties": [{"type": "BuiltIn", "nonLocalizedName": "Zone_CalculatedArea"}]}, tapir=False)
        pid = r["properties"][0]["propertyId"]
    except Exception as ex:
        flag("Zone_CalculatedArea property not found: %s (areas from the outline instead)" % str(ex)[:150])
        return {}
    out = {}
    for i in range(0, len(guids), 300):
        part = guids[i:i + 300]
        try:
            r = call(port, "API.GetPropertyValuesOfElements", {"elements": [{"elementId": {"guid": g}} for g in part],
                                                                "properties": [{"propertyId": pid}]}, tapir=False)
            for g, pv in zip(part, r.get("propertyValuesForElements") or []):
                v = ((pv.get("propertyValues") or [{}])[0].get("propertyValue") or {}).get("value")
                if isinstance(v, (int, float)):
                    out[g] = round(float(v), 2)
        except Exception as ex:
            flag("zone areas: %s" % str(ex)[:150])
    return out


def zone_categories(port):
    out = {}
    for ty in ("ZoneCategory", "ZoneCategories"):
        try:
            for a in call(port, "GetAttributesByType", {"attributeType": ty}).get("attributes") or []:
                g = ((a.get("attributeId") or {}).get("guid") or a.get("guid") or "").upper()
                c = a.get("color") or {}
                hx = "%02X%02X%02X" % tuple(int(round(float(c.get(k, 0)) * 255)) for k in ("red", "green", "blue")) if c else ""
                out[g] = (a.get("name") or "", hx)
            if out:
                break
        except Exception:
            continue
    if not out:
        flag("zone categories not readable: category names left empty")
    return out


def poly_area(p):
    return abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2.0


def main():
    port = pick_port()
    name, path = project(port)
    who = who_of(name)
    print("File: %s (port %d) -> %s" % (name, port, who))
    try:
        call(port, "ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})   # element lists answer only from a plan window
    except Exception as ex:
        flag("plan window: %s" % str(ex)[:120])
    try:
        st = [{"index": s.get("index", i), "name": s.get("uName") or s.get("name") or "", "level": s.get("level", 0.0)}
              for i, s in enumerate(call(port, "GetStories").get("stories") or [])]
    except Exception as ex:
        flag("GetStories: %s" % str(ex)[:150])
        st = []
    sname = dict((s["index"], s["name"]) for s in st)

    cats = zone_categories(port)
    zg = ids(port, "Zone")
    zd = chunks(port, "GetDetailsOfElements", zg, "detailsOfElements")
    za = zone_areas(port, zg)
    zones = []
    for g, d in zip(zg, zd):
        t = d.get("details") or {}
        poly = pts(t.get("polygonOutline") or t.get("polygonCoordinates"))
        if len(poly) < 3:
            flag("zone %s '%s' has no outline" % (g, t.get("name")))
            continue
        cg = ((t.get("categoryAttributeId") or t.get("category") or {}).get("guid") or "").upper()
        cn, ch = cats.get(cg, ("", ""))
        zones.append({"guid": g, "name": t.get("name") or "", "number": t.get("numberStr") or "", "story": d.get("floorIndex", 0),
                      "storyName": sname.get(d.get("floorIndex", 0), ""), "category": cn, "categoryColour": ch,
                      "area": za.get(g, round(poly_area(poly), 2)), "areaSource": "Archicad" if g in za else "outline",
                      "polygon": poly, "holes": [pts(h.get("polygonOutline") or h.get("polygonCoordinates")) for h in t.get("holes") or []]})

    sg = ids(port, "Slab")
    sd = chunks(port, "GetDetailsOfElements", sg, "detailsOfElements")
    slabs = [{"story": d.get("floorIndex", 0), "polygon": pts((d.get("details") or {}).get("polygonOutline") or (d.get("details") or {}).get("polygonCoordinates"))}
             for d in sd]
    slabs = [s for s in slabs if len(s["polygon"]) >= 3]

    wg = ids(port, "Wall")
    wd = chunks(port, "GetDetailsOfElements", wg, "detailsOfElements")
    walls = []
    for d in wd:
        t = d.get("details") or {}
        if t.get("begCoordinate") and t.get("endCoordinate"):
            walls.append({"story": d.get("floorIndex", 0), "a": pts([t["begCoordinate"]])[0], "b": pts([t["endCoordinate"]])[0],
                          "thickness": t.get("thickness") or t.get("begThickness")})

    # outer edge per story (shapely if present; else the doors are not sorted into entrances)
    outer = {}
    try:
        from shapely.geometry import Polygon, Point
        from shapely.ops import unary_union
        for s in set(x["story"] for x in slabs):
            ps = [Polygon(x["polygon"]).buffer(0) for x in slabs if x["story"] == s]
            outer[s] = unary_union([p for p in ps if not p.is_empty]).boundary
    except Exception as ex:
        flag("shapely missing or slab union failed (%s): doors not sorted into entrances" % str(ex)[:100])
        Point = None

    dg = ids(port, "Door")
    dd = chunks(port, "GetDetailsOfElements", dg, "detailsOfElements")
    db = chunks(port, "Get2DBoundingBoxes", dg, "boundingBoxes2D")
    doors = []
    for d, b_ in zip(dd, db):
        b_ = bb(b_)
        if not b_:
            continue
        s = d.get("floorIndex", 0)
        c = (round((b_["xMin"] + b_["xMax"]) / 2, 3), round((b_["yMin"] + b_["yMax"]) / 2, 3))
        ext = None
        if Point is not None and s in outer:
            ext = outer[s].distance(Point(c)) <= ENTRANCE_TOL
        doors.append({"story": s, "centre": c, "width": (d.get("details") or {}).get("width"), "exterior": ext})

    vert = []
    for typ in ("Stair", "Object"):
        g_ = ids(port, typ)
        d_ = chunks(port, "GetDetailsOfElements", g_, "detailsOfElements") if typ == "Object" else [{}] * len(g_)
        b_ = chunks(port, "Get2DBoundingBoxes", g_, "boundingBoxes2D")
        for d, bx in zip(d_, b_):
            bx = bb(bx)
            if not bx:
                continue
            if typ == "Object":
                lib = (((d.get("details") or {}).get("libPart") or {}).get("name") or "")
                if not re.search(r"lift|elevator|asans", lib, re.I):
                    continue
                kind = "lift"
            else:
                kind = "stair"
            vert.append({"kind": kind, "story": d.get("floorIndex"), "box": [round(bx[k], 3) for k in ("xMin", "yMin", "xMax", "yMax")]})

    out = {"source": path or name, "who": who, "made": time.strftime("%Y-%m-%d %H:%M:%S"), "units": "m, model coordinates of this pln",
           "notes": "read only via Tapir; zone area = Archicad Zone_CalculatedArea where readable (areaSource)",
           "stories": st, "zones": zones, "slabs": slabs, "walls": walls, "doors": doors, "vertical": vert, "flags": FLAGS}
    os.makedirs(OUT_DIR, exist_ok=True)
    fn = os.path.join(OUT_DIR, "%s_export.json" % who)
    with open(fn, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    no_cat = sum(1 for z in zones if not z["category"])
    print("stories %d | zones %d (%.1f m2, %d without category) | slabs %d | walls %d | doors %d (%d entrances) | stairs %d | lifts %d"
          % (len(st), len(zones), sum(z["area"] for z in zones), no_cat, len(slabs), len(walls), len(doors),
             sum(1 for d in doors if d["exterior"]), sum(1 for v in vert if v["kind"] == "stair"), sum(1 for v in vert if v["kind"] == "lift")))
    if no_cat:
        flag("%d zones have no category: the diagram script sorts them by name" % no_cat)
    if not any(v["kind"] == "lift" for v in vert):
        flag("no lift object found (library part name with lift / elevator / asansor)")
    print("Written: " + fn)


if __name__ == "__main__":
    main()
