# -*- coding: utf-8 -*-
"""Trees, plants and furniture of the Bergama site as one Archicad file, through Tapir.
Run:   python bergama_site_objects_v1.py SITE_objects23.json PROJECTNAME [port]
Needs beside it: tapir_build.py, library_parts.json, folder pictures.
Makes the library parts, the furniture pieces (morphs) and one object per place. Coordinates are model coordinates, z is absolute.
It works when the last line says "ALL RIGHT". Nothing is saved here. Work on an emptied copy of the site file."""
import collections
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tapir_build as t  # noqa: E402

data = json.loads((HERE / sys.argv[1]).read_text(encoding="utf-8"))
lib = json.loads((HERE / "library_parts.json").read_text(encoding="utf-8"))
t.open_project(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 19723)
log = open(HERE / (data["name"] + "_log.txt"), "a", encoding="utf-8")
faults = 0


def say(*words):
    line = time.strftime("%H:%M:%S ") + " ".join(str(w) for w in words)
    print(line, flush=True)
    log.write(line + "\n")
    log.flush()


def names(kind):
    return {a["name"]: a for a in t.tapir("GetAttributesByType", {"attributeType": kind})["attributes"]}


# surfaces
white = {"red": 1.0, "green": 1.0, "blue": 1.0}
rgb = lambda h: {"red": int(h[:2], 16) / 255, "green": int(h[2:4], 16) / 255, "blue": int(h[4:], 16) / 255}
have = names("Surface")
new = {n: h for n, h in lib["surfaces"].items() if n not in have}
if new:
    t.tapir("CreateSurfaces", {"overwriteExisting": False, "surfaceDataArray": [
        {"name": n, "materialType": "Matte", "ambientReflection": 70, "diffuseReflection": 80, "specularReflection": 5, "transparency": 0, "shine": 5,
         "transparencyAttenuation": 0, "emissionAttenuation": 0, "surfaceColor": rgb(h), "specularColor": white,
         "emissionColor": {"red": 0.0, "green": 0.0, "blue": 0.0}} for n, h in new.items()]})

# library parts
parts = {p.get("documentName") for p in t.tapir("GetAvailableLibraryParts")["libraryParts"]}
missing = [n for n in lib["need"] if n not in parts]
if missing:
    say("FAILED not in the loaded Archicad library:", missing)
    faults += len(missing)
parent = next((n for n in ("Model Element", "General Object") if n in parts), "Model Element")
for name, p in lib["parts"].items():
    if name in parts:
        continue
    if p.get("picture"):
        t.tapir("AddFilesToEmbeddedLibrary", {"overwriteExisting": True, "files": [
            {"inputPath": str(HERE / "pictures" / p["picture"]), "outputPath": "Aras/" + p["picture"], "type": "Pict"}]})
    part = {"name": name, "parentName": parent, "path": p["path"], "script3D": p["script3D"], "script2D": p["script2D"]}
    if p.get("a"):
        part.update(a=p["a"], b=p["b"], parameters=[{"name": "ZZYZX", "type": "Length", "value": p["zzyzx"]}])
    answer = (t.tapir("CreateLibraryParts", {"libraryParts": [part], "overwriteExisting": True}).get("libraryParts") or [{"error": "no answer"}])[0]
    if answer.get("error"):
        faults += 1
        say("FAILED library part", name, answer["error"])
say("library parts ready:", len(lib["parts"]), "own,", len(lib["need"]), "of Archicad")

# CORRECTION 1 (Desktop, 27 Dec): the start file has no layer "BGA Greenery"; make every listed layer that is missing
want = sorted({o["layer"] for o in data["objects"]} | {w["layer"] for w in data["wall_morphs"]})
lack = [n for n in want if n not in names("Layer")]
if lack:
    t.tapir("CreateLayers", {"layerDataArray": [{"name": n, "isHidden": False, "isLocked": False, "isWireframe": False, "intersectionGroupNr": 1} for n in lack]})
    say("layers made:", lack)
layers, materials = names("Layer"), names("BuildingMaterial")

# furniture pieces
pack = []
for w in data["wall_morphs"]:
    ox, oy, oz = w["vertices"][0]
    pack.append({"id": w["id"], "layerIndex": layers[w["layer"]]["index"], "floorIndex": 0, "basePoint": {"x": ox, "y": oy, "z": oz},
                 "buildingMaterialId": materials[w["material"]]["attributeId"],
                 "body": {"vertices": [{"x": x - ox, "y": y - oy, "z": z - oz} for x, y, z in w["vertices"]],
                          "polygons": [{"vertexIds": p} for p in w["polygons"]], "bodyType": "Solid"}})
made = [e.get("elementId", {}).get("guid") for e in t.tapir("CreateMorphs", {"morphsData": pack})["elements"]] if pack else []
faults += made.count(None)
say("furniture pieces", len(made) - made.count(None), "of", len(pack))

# objects
count = collections.Counter()
objects = data["objects"]
for i in range(0, len(objects), 200):
    some = objects[i:i + 200]
    answers = t.tapir("CreateObjects", {"objectsData": [
        {"libraryPartName": o["part"], "coordinates": {k: o[k] for k in "xyz"}, "dimensions": dict(zip("xyz", o["dim"])), "angle": o["angle"], "pen": 61}
        for o in some]})["elements"]
    good = [(o, a["elementId"]["guid"]) for o, a in zip(some, answers) if "elementId" in a]
    if good:
        t.tapir("SetDetailsOfElements", {"elementsWithDetails": [
            {"elementId": {"guid": g}, "details": {"id": o["id"], "layerIndex": layers[o["layer"]]["index"]}} for o, g in good]})
    for o, a in zip(some, answers):
        count[o["part"] + ("" if "elementId" in a else " FAILED")] += 1
        if "elementId" not in a:
            faults += 1
            if count[o["part"] + " FAILED"] == 1:
                say("FAILED", o["id"], o["part"], a.get("error"))
    if i % 2000 == 0:
        say("objects", i + len(some), "of", len(objects))
say(dict(count))
say("faults", faults, "ALL RIGHT" if not faults else "LOOK AT THE LINES ABOVE")
