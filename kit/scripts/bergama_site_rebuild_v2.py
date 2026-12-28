"""Writes the rebuilt site (ground tiles, covers, kerbs, water, walls, decks, stairs, railings) into the open Archicad file through Tapir.
Run on the computer that runs Archicad:  py bergama_site_rebuild_v1.py <list.json> <project name> [port] [part ...]
Parts: delete ground covers water old_walls wall_morphs walls plates stairs railings objects (all when left out). Coordinates of the list are model coordinates, z is absolute.
It works when the last line says "ALL RIGHT" and the log shows no failed element. Nothing is saved here.
"delete" removes only the elements the list names by GUID and ID, and in the surroundings file the meshes of the old ground materials. Work on a copy."""
import json
import math
import pathlib
import sys
import time

GUIDE = pathlib.Path.home() / "Downloads" / "Bergama" / "library" / "archicad_guide" / "scripts"   # tapir_build.py of the guide
sys.path[:0] = [str(pathlib.Path(__file__).parent), str(GUIDE)]
import tapir_build as t  # noqa: E402

INWARD = 0.025                                              # half the width of the glass railing
CUT_LAYER = "BGA Cutting planes (hidden)"
OUT = pathlib.Path(r"C:\Users\Administrator\Downloads\Bergama\Archicad\02_site\site_ground_up25\logs")
src, project = pathlib.Path(sys.argv[1]), sys.argv[2]
rest = sys.argv[3:]
port = int(rest.pop(0)) if rest and rest[0].isdigit() else 19723
parts = rest or ["delete", "ground", "covers", "water", "old_walls", "wall_morphs", "walls", "plates", "stairs", "railings", "objects"]
OUT.mkdir(parents=True, exist_ok=True)
log_file = open(OUT / f"{src.stem}_log.txt", "a", encoding="utf-8")


STAIR_ROLES = ("Run",)


def say(*words):
    line = time.strftime("%H:%M:%S ") + " ".join(str(w) for w in words)
    print(line, flush=True)
    log_file.write(line + "\n")
    log_file.flush()


def attributes(kind):
    return {a["name"]: a for a in t.tapir("GetAttributesByType", {"attributeType": kind})["attributes"]}


def xyz(points):
    return [{"x": x, "y": y, "z": z} for x, y, z in points]


def mesh(item, solid):
    points = item["outline"] + [p for h in item["holes"] for p in h] + item["points"] + [p for line in item.get("lines", []) for p in line]
    m = {"id": item["id"], "layerIndex": layers[item["layer"]]["index"], "floorIndex": 0, "level": 0.0,
         "skirtType": "SolidBodyWithSkirt" if solid else "SurfaceOnlyWithoutSkirt",
         "buildingMaterialId": materials[item["material"]]["attributeId"], "ridges": "AllSmooth", "showLines": False,
         "polygonCoordinates": xyz(item["outline"])}
    if solid:                                              # points and base counted from the lowest base: the depth has to be positive (MOD-8)
        m["level"], m["skirtLevel"] = item["base"], 0.0
        for group in (item["outline"], item["points"], *item["holes"], *item.get("lines", [])):
            for p in group:
                assert p[2] > item["base"], item["id"]
        m["polygonCoordinates"] = xyz([(x, y, z - item["base"]) for x, y, z in item["outline"]])
    drop = item["base"] if solid else 0.0
    if item["holes"]:
        m["holes"] = [{"polygonCoordinates": xyz([(x, y, z - drop) for x, y, z in h])} for h in item["holes"]]
    lines = [[(x, y, z - drop) for x, y, z in line] for line in item.get("lines", [])] + [[(x, y, z - drop)] for x, y, z in item["points"]]
    if lines:
        m["sublines"] = [{"coordinates": xyz(line)} for line in lines]
    return m, len(points)


def plane(name, layer, at, direction, under, slope, thickness, outline, holes=()):
    """single-plane roof: its underside passes through 'at' at the height 'under' and rises along 'direction' (on the left of the pivot line)"""
    (x, y), (dx, dy) = at, direction
    p = {"id": name, "layerIndex": layers[layer]["index"], "level": under, "floorIndex": 0, "thickness": thickness, "structureType": "Basic",
         "polygonCoordinates": [{"x": a, "y": b} for a, b in outline],
         "pivotLine": {"begCoordinate": {"x": x - dy * 0.75, "y": y + dx * 0.75}, "endCoordinate": {"x": x + dy * 0.75, "y": y - dx * 0.75}}, "angle": math.atan(slope)}
    if holes:
        p["holes"] = [{"polygonCoordinates": [{"x": a, "y": b} for a, b in h]} for h in holes]
    return p


def send(command, key, items, ids, size):
    """items in packs; answers in order. Failed ones are written to the log, the rest goes on."""
    made, bad, pack, weight = [], 0, [], 0
    todo = list(zip(items, ids, size))
    for n, (item, name, w) in enumerate(todo):
        pack.append((item, name))
        weight += w
        if weight > 30000 or len(pack) >= 200 or n == len(todo) - 1:
            for (one, name_), answer in zip(pack, t.tapir(command, {key: [p[0] for p in pack]})["elements"]):
                guid = answer.get("elementId", {}).get("guid")
                made.append(guid)
                if not guid:
                    bad += 1
                    say("FAILED", name_, answer.get("error"))
            say(command, n + 1, "of", len(todo))
            pack, weight = [], 0
    return made, bad


def bounds(guids):
    out = []
    for i in range(0, len(guids), 500):
        answer = t.tapir("Get3DBoundingBoxes", {"elements": [{"elementId": {"guid": g}} for g in guids[i:i + 500]]})
        out += [b.get("boundingBox3D") for b in answer["boundingBoxes3D"]]
    return out


def check(name, guids, want, tolerance=0.02):
    """highest and lowest point read back from Archicad against the list"""
    pairs = [(g, w) for g, w in zip(guids, want) if g]
    wrong = []
    for (g, (label, low, high)), b in zip(pairs, bounds([g for g, _ in pairs])):
        if not b or (low is not None and abs(b["zMin"] - low) > tolerance) or abs(b["zMax"] - high) > tolerance:
            wrong.append((label, low, high, b and (round(b["zMin"], 3), round(b["zMax"], 3))))
    say("CHECK", name, len(pairs), "read back,", len(wrong), "with another height", wrong[:8])
    return len(wrong)


t.open_project(project, port)
data = json.loads(src.read_text(encoding="utf-8"))
layers, materials = attributes("Layer"), attributes("BuildingMaterial")
FILL = "BGA Terrain filled outside"                         # own layer, so that the master can hide it where the surroundings have their own ground
if FILL not in layers:
    t.tapir("CreateLayers", {"layerDataArray": [{"name": FILL, "isHidden": False}]})
    layers = attributes("Layer")
used = [i for p in parts if p not in ("delete", "objects") for i in data.get(p, [])]
missing = sorted({i["layer"] for i in used} - layers.keys()) + sorted({i["material"] for i in used if "material" in i} - materials.keys())
if missing:
    raise SystemExit(f"Not in this file: {missing}. Nothing was made.")
made_all, faults = {}, 0


def delete(items):
    """only elements whose ID is still the one in the list"""
    gone, other = [], []
    for i in range(0, len(items), 500):
        pack = items[i:i + 500]
        read = t.tapir("GetDetailsOfElements", {"elements": [{"elementId": {"guid": d["guid"]}} for d in pack], "fields": ["id"]})["detailsOfElements"]
        for d, now in zip(pack, read):
            (gone if now.get("id") == d["id"] else other).append(d)
    failed = 0
    for i in range(0, len(gone), 500):
        answer = t.tapir("DeleteElements", {"elements": [{"elementId": {"guid": d["guid"]}} for d in gone[i:i + 500]]})
        bad = [(d["id"], a.get("error")) for d, a in zip(gone[i:i + 500], answer["executionResults"]) if not a.get("success")]
        failed += len(bad)
        for b in bad[:5]:
            say("NOT DELETED", *b)
    say("deleted", len(gone) - failed, "of", len(items), "not found or another ID:", len(other), [d["id"][:40] for d in other[:6]])
    return failed


if "delete" in parts and data.get("delete"):
    t.tapir("SetSuspendGroupsMode", {"suspendGroups": True})
    faults += delete(data["delete"])
    if data.get("delete_materials"):                       # surroundings: what later rounds added to the old ground
        kinds = {materials[m]["attributeId"]["guid"] for m in data["delete_materials"] if m in materials}
        meshes = t.tapir("GetElementsByType", {"elementType": "Mesh"})["elements"]
        old = t.tapir("GetDetailsOfElements", {"elements": meshes, "fields": ["id", "details"]})
        sweep = [{"guid": e["elementId"]["guid"], "id": d.get("id")} for e, d in zip(meshes, old["detailsOfElements"])
                 if (d.get("details", {}).get("buildingMaterialId") or {}).get("guid") in kinds and d.get("id") not in data["keep_ids"]]
        faults += delete(sweep)
for part, key, solid in (("ground", "ground", True), ("covers", "covers", False), ("water", "water", True), ("old_walls", "old_walls", True)):
    if part not in parts or not data.get(key):
        continue
    made = [mesh(i, solid) for i in data[key]]
    guids, bad = send("CreateMeshes", "meshesData", [m for m, _ in made], [i["id"] for i in data[key]], [n for _, n in made])
    top = [max(p[2] for p in i["outline"] + i["points"] + [q for h in i["holes"] + i.get("lines", []) for q in h]) for i in data[key]]
    faults += bad + check(part, guids, [(i["id"], i["base"] if solid else None, z) for i, z in zip(data[key], top)])
    made_all.update(zip([i["id"] for i in data[key]], guids))

if "wall_morphs" in parts and data.get("wall_morphs"):       # a wall that runs on is ONE solid without lines at its bends
    items = []
    for w in data["wall_morphs"]:
        ox, oy, oz = w["vertices"][0]
        items.append({"id": w["id"], "layerIndex": layers[w["layer"]]["index"], "floorIndex": 0, "basePoint": {"x": ox, "y": oy, "z": oz},
                      "buildingMaterialId": materials[w["material"]]["attributeId"],
                      "body": {"vertices": [{"x": x - ox, "y": y - oy, "z": z - oz} for x, y, z in w["vertices"]],
                               "polygons": [{"vertexIds": p} for p in w["polygons"]], "bodyType": "Solid", "edgeDefault": "HardHidden"}})
    guids, bad = send("CreateMorphs", "morphsData", items, [i["id"] for i in items], [len(w["vertices"]) for w in data["wall_morphs"]])
    faults += bad + check("wall_morphs", guids, [(w["id"], min(v[2] for v in w["vertices"]), max(v[2] for v in w["vertices"])) for w in data["wall_morphs"]])
    for i in range(0, len(items), 100):
        pack = [(w, g) for w, g in zip(data["wall_morphs"][i:i + 100], guids[i:i + 100]) if g]
        read = t.tapir("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for _, g in pack]})["detailsOfElements"]
        for (w, _), d in zip(pack, read):
            if not d.get("details", {}).get("body", {}).get("isClosed"):
                faults += 1
                say("NOT CLOSED", w["id"])
    made_all.update(zip([i["id"] for i in items], guids))

if "walls" in parts and data.get("walls"):
    walls = [{"id": w["id"], "layerIndex": layers[w["layer"]]["index"], "structureType": "Basic", "geometryType": "Straight", "profileType": "Normal",
              "buildingMaterialId": materials[w["material"]]["attributeId"], "thickness": w["thickness"], "offset": 0.0,
              "referenceLineLocation": "Outside", "flipped": data.get("flip", False), "floorIndex": 0, "zCoordinate": w["foot"],
              "height": round(max(w["za"], w["zb"]) - w["foot"], 3),
              "begCoordinate": dict(zip("xy", w["a"])), "endCoordinate": dict(zip("xy", w["b"]))} for w in data["walls"]]
    guids, bad = send("CreateWalls", "wallsData", walls, [w["id"] for w in data["walls"]], [1] * len(walls))
    sloped = [(w, g) for w, g in zip(data["walls"], guids) if g and abs(w["za"] - w["zb"]) > 0.02]
    if sloped:
        if CUT_LAYER not in layers:
            t.tapir("CreateLayers", {"layerDataArray": [{"name": CUT_LAYER, "isHidden": True}]})
            layers = attributes("Layer")
        planes = []
        for w, _ in sloped:                                # one plane per wall, through the designed top line (MOD-8.11)
            (ax, ay), (bx, by) = w["a"], w["b"]
            run = math.hypot(bx - ax, by - ay)
            dx, dy = (bx - ax) / run, (by - ay) / run
            at = lambda u, v: (ax + dx * u - dy * v, ay + dy * u + dx * v)
            slope = (w["zb"] - w["za"]) / run             # KeepInside cuts at the TOP face, so the plane lies lower by its thickness
            planes.append(plane("CUT-" + w["id"], CUT_LAYER, w["a"], (dx, dy), w["za"], slope, 0.1,   # GROUND-UP FILE: here the cut follows the UNDERSIDE of the plane (measured)
                               
                                [at(-0.6, -0.6), at(run + 0.6, -0.6), at(run + 0.6, 0.9), at(-0.6, 0.9)]))
        cut, bad_ = send("CreateRoofs", "roofsData", planes, [p["id"] for p in planes], [1] * len(planes))
        bad += bad_
        for n, ((w, g), c) in enumerate(zip(sloped, cut)):
            if c:
                answer = t.tapir("TrimElements", {"elements": [{"elementId": {"guid": g}}], "trimmingElement": {"guid": c}, "trimType": "KeepInside"})
                if not answer.get("success", True):
                    bad += 1
                    say("FAILED trim", w["id"], answer.get("error"))
            if (n + 1) % 200 == 0:
                say("trimmed", n + 1, "of", len(sloped))
        made_all.update(zip([p["id"] for p in planes], cut))
    faults += bad + check("walls", guids, [(w["id"], w["foot"], max(w["za"], w["zb"])) for w in data["walls"]], 0.02)
    made_all.update(zip([w["id"] for w in data["walls"]], guids))

if "plates" in parts and data.get("plates"):
    items = []
    for p in data["plates"]:
        one = plane(p["id"], p["layer"], p["at"], p["dir"], p["z"] - p["thickness"] * math.hypot(1, p["slope"]), p["slope"], p["thickness"], p["outline"], p["holes"])
        one["buildingMaterialId"] = materials[p["material"]]["attributeId"]
        items.append(one)
    guids, bad = send("CreateRoofs", "roofsData", items, [p["id"] for p in items], [1] * len(items))
    top = [max(p["z"] + ((x - p["at"][0]) * p["dir"][0] + (y - p["at"][1]) * p["dir"][1]) * p["slope"] for x, y in p["outline"]) for p in data["plates"]]
    faults += bad + check("plates", guids, [(p["id"], None, z) for p, z in zip(data["plates"], top)], 0.03)
    made_all.update(zip([p["id"] for p in items], guids))

def flight_end(p):
    """Archicad counts the arrival as a tread: the line runs one tread on into the paving, so every tread keeps its depth"""
    length = math.dist(p["a"], p["b"])
    return [round(b + (b - a) / length * p["going"], 4) for a, b in zip(p["a"], p["b"])]


if "stairs" in parts and data.get("stairs"):
    items = [{"id": p["id"], "layerIndex": layers[p["layer"]]["index"], "floorIndex": 0, "zCoordinate": p["z"], "totalHeight": p["height"], "relativeTopStory": 0,
              "flightWidth": p["width"], "stepNum": p["steps"], "treadDepth": p["going"], "baselinePosition": "Left", "baselineOffset": 0.0,
              "baseLinePoints": [dict(zip("xy", p["a"])), dict(zip("xy", flight_end(p)))]} for p in data["stairs"]]
    guids, bad = send("CreateStairs", "stairsData", items, [p["id"] for p in items], [1] * len(items))
    faults += bad + check("stairs", guids, [(p["id"], None, p["z"] + p["height"]) for p in data["stairs"]], 0.2)
    kept = [(p, g) for p, g in zip(data["stairs"], guids) if g]
    details = t.tapir("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for _, g in kept]})["detailsOfElements"]
    for (p, _), d in zip(kept, details):
        d = d.get("details", {})
        if d.get("stepNum") != p["steps"] or abs(d.get("treadDepth", 0) - p["going"]) > 0.005 or abs(d.get("totalHeight", 0) - p["height"]) > 0.005:
            faults += 1
            say("STAIR DIFFERS", p["id"], "asked", p["steps"], p["going"], p["height"], "is", d.get("stepNum"), d.get("treadDepth"), d.get("totalHeight"))
    made_all.update(zip([p["id"] for p in items], guids))
    for p, g in kept:                                      # GROUND-UP FILE: steps in the listed material, no timber finish
        mat = materials[p["material"]]["attributeId"]
        r = t.tapir("ModifyStairs", {"stairsWithDetails": [{"elementId": {"guid": g}, **{k: [{"role": r, "visible": False} for r in ("Run", "Landing")] for k in ("treads", "risers")}, "structures": [{"role": k, "side": "UnderSide", "structureType": "Monolith", "monolith": {"buildingMaterialId": mat}} for k in STAIR_ROLES]}]})
        if "error" in json.dumps(r).lower() or "false" in json.dumps(r).lower():
            faults += 1
            say("FAILED stair material", p["id"], json.dumps(r)[:3000])

if "railings" in parts and data.get("railings"):
    items = [{"favoriteName": "Frameless Glass Railing", "id": p["id"], "layerIndex": layers[p["layer"]]["index"], "floorIndex": 0, "height": p.get("height", 1.1),
              "polylineCoordinates": xyz(p["line"])} for p in data["railings"]]
    for i in items:
        i.pop("layerIndex")                                # this command has no layer field: set right after
    guids, bad = send("CreateRailingsFromPolyline", "railingsData", items, [p["id"] for p in items], [len(p["line"]) * 200 for p in data["railings"]])
    made_all.update(zip([p["id"] for p in items], guids))
    faults += bad
    for p, g in zip(data["railings"], guids):
        if not g:
            continue
        rail = {"elementId": {"guid": g}}
        try:
            t.tapir("SetDetailsOfElements", {"elementsWithDetails": [{**rail, "details": {"layerIndex": layers[p["layer"]]["index"]}}]})
            split = {"pattern": {"distribution": {"type": "BestDivisionByLength", "length": 1.2}}}
            drop = p.get("drop")                               # side of the drop per piece, seen from begin to end: line on the outer edge, railing inward (MOD-15.1.3a)
            side = {"L": {"referenceLineLocation": "Left", "lateralOffset": INWARD}, "R": {"referenceLineLocation": "Left", "lateralOffset": -INWARD}}  # always Left: with Right Archicad reads the offset back with the opposite sign
            segments = [{"index": n, **split, **(side[drop[n]] if drop else {"referenceLineLocation": "Center"})} for n in range(len(p["line"]) - 1)]
            down = {"endType": "Curve", "firstExtrusionLength": 0, "arcRadius": 0, "fixtureConnection": "SegmentPlane", "arcAngleMode": "SetToVertical", "arcAngle": 90,
                    "secondExtrusionMode": "ToReferenceLine"}                # free ends: the rail turns down to the floor (MOD-15.2.7a)
            last = len(p["line"]) - 1
            answer = t.tapir("ModifyRailings", {"railingsWithDetails": [{**rail, "segments": segments,
                                                                         "nodes": [{"index": n, "toprailEnd": down} for n in (0, last)]}]})
            if "false" in json.dumps(answer).lower() or "error" in json.dumps(answer).lower():
                faults += 1
                say("LOOK railing", p["id"], json.dumps(answer)[:3000])
            parts_ = t.tapir("GetSubelementsOfHierarchicalElements", {"elements": [rail]})["subelements"][0]
            tops = parts_.get("railingToprails", [])
            if tops:
                t.tapir("SetGDLParametersOfElements", {"elementsWithGDLParameters": [{**e, "gdlParameters": [{"name": "iProfile", "value": 1}]} for e in tops]})
        except Exception as error:  # noqa: BLE001 - the next railing goes on, the fault is counted
            faults += 1
            say("FAILED railing settings", p["id"], error)

if "objects" in parts and data.get("objects_move"):
    t.tapir("SetSuspendGroupsMode", {"suspendGroups": True})
    faults += delete(data["objects_delete"])
    bad = []
    for i in range(0, len(data["objects_move"]), 200):
        pack = data["objects_move"][i:i + 200]
        answer = t.tapir("ModifyObjects", {"objectsWithDetails": [{"elementId": {"guid": m["guid"]}, "coordinates": {k: m[k] for k in "xyz"}} for m in pack]})
        bad += [(m["id"], a.get("error")) for m, a in zip(pack, answer["executionResults"]) if not a.get("success")]
    say("objects moved", len(data["objects_move"]) - len(bad), "of", len(data["objects_move"]), bad[:5])
    faults += len(bad)
    new = data["objects_add"]
    guids, bad = send("CreateObjects", "objectsData", [{"libraryPartName": o["part"], "coordinates": {k: o[k] for k in "xyz"}, "dimensions": dict(zip("xyz", o["dim"])),
                                                         "angle": o["angle"], "pen": 61} for o in new], [o["id"] for o in new], [1] * len(new))
    faults += bad
    t.tapir("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": {"guid": g}, "details": {"id": o["id"], "layerIndex": layers[o["layer"]]["index"]}}
                                                               for o, g in zip(new, guids) if g]})
    made_all.update(zip([o["id"] for o in new], guids))

(OUT / f"{src.stem}_made.json").write_text(json.dumps(made_all), encoding="utf-8")
say("made", sum(1 for g in made_all.values() if g), "faults", faults, "ALL RIGHT" if not faults else "LOOK AT THE LINES ABOVE")
