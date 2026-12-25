# -*- coding: utf-8 -*-
"""Bergama: takes Begum's export with the glass gallery railing for the inside pictures.  v1, 25 Dec 2026.  Same steps as prepare_court_v2.py, under its own name begum_glass; begum_paved stays as it is.
Run: python -X utf8 prepare_glass_v1.py <folder with begum_glass.glb and begum_glass.rooms.json>
Writes  cached/bergama_ue5/ifc/begum_glass.*  (post 0.90 m aside, indoor benches, lowered stools as in begum_paved; the narrow sides of the 15 panes as a mesh of their own, RAILING__Edge green)"""
import json, math, os, re, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_ue5_library_shelves_v1 as L
import bergama_ue5_begum_changes_v2 as C
import bergama_ue5_begum_stools_v1 as S
SRC, OLD, DST = os.path.join(sys.argv[1], "begum_glass"), os.path.join(L.IFC, "begum_paved"), os.path.join(L.IFC, "begum_glass")
N, O = (json.load(open(p + ".rooms.json", encoding="utf-8")) for p in (SRC, OLD))
if N["offset"] != O["offset"]:
    raise SystemExit("FLAG offset %s, begum_paved has %s: nothing written" % (N["offset"], O["offset"]))
left, out = list(N["furniture"]), []
for q in O["furniture"]:                                     # same seat numbers as before
    r = 0.3 if q["lib"] == "Bar Stool" else 0.02
    i = next((i for i, f in enumerate(left) if f["lib"] == q["lib"] and math.dist(f["at"], q["at"]) < r and abs(f["z"] - q["z"]) < 0.02), None)
    if i is not None:
        out.append(left.pop(i))
N["furniture"] = out + left
print("furniture: %d as before, %d other, %d gone" % (len(out), len(left), len(O["furniture"]) - len(out)))

g, bb = L.read(SRC + ".glb")
gl = next(m for m in g["meshes"] if m["name"] == "RAILING__Glass")
if len(gl["primitives"]) != 1:
    raise SystemExit("FLAG glass with several parts: not expected")
pr = gl["primitives"][0]
P, ac = L.arr(g, bb, pr["attributes"]["POSITION"]), g["accessors"][pr["indices"]]
F = L.arr(g, bb, pr["indices"]).reshape(-1, 3).copy()
n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
n /= np.linalg.norm(n, axis=1, keepdims=True)
broad = np.abs(n[:, 2]) > 0.9                                # the gallery edge runs along x: broad faces look north or south
if (int(broad.sum()), int((~broad).sum())) != (60, 120):
    raise SystemExit("FLAG panes: %d broad and %d narrow triangles, 60 and 120 expected" % (broad.sum(), (~broad).sum()))
v = g["bufferViews"][ac["bufferView"]]
at = v.get("byteOffset", 0) + ac.get("byteOffset", 0)
F2 = np.concatenate([F[broad], F[~broad]])                   # one index list, two parts of it
bb[at:at + F2.nbytes] = F2.tobytes()
ac.pop("min", None), ac.pop("max", None)
edge = dict(ac, byteOffset=ac.get("byteOffset", 0) + int(broad.sum()) * 3 * F.itemsize, count=int((~broad).sum()) * 3)
ac["count"] = int(broad.sum()) * 3
g["accessors"].append(edge)
g["meshes"].append({"name": "RAILING__Edge green", "primitives": [dict(pr, indices=len(g["accessors"]) - 1)]})
old = next(i for i, nd in enumerate(g["nodes"]) if nd.get("mesh") == g["meshes"].index(gl))
parent = next((nd for nd in g["nodes"] if old in nd.get("children", [])), None)
g["nodes"].append(dict({k: w for k, w in g["nodes"][old].items() if k != "children"}, name="RAILING__Edge green", mesh=len(g["meshes"]) - 1))
(parent["children"] if parent else g["scenes"][g.get("scene", 0)]["nodes"]).append(len(g["nodes"]) - 1)
L.write(DST + ".glb", g, bb)
json.dump(N, open(DST + ".rooms.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump({"size": os.path.getsize(DST + ".glb"), "rows": []}, open(DST + "_doors.json", "w"))
if os.path.isfile(DST + "_as_in_file.glb"):                  # a second run starts from the export again
    os.remove(DST + "_as_in_file.glb")
C.KEY = S.KEY = "begum_glass"
L.OUT = os.path.join(L.OUT, "begum_glass")                   # list of the changes beside, not over, the one of begum_paved
C.main()
S.main()
for f in sorted(os.listdir(L.IFC)):                          # people, court, ground lists: the building is the same
    m = re.match(r"begum_paved_(people|court|clear|lane|ground|site|depth)\.(json|png)$", f)
    if m:
        shutil.copy2(os.path.join(L.IFC, f), os.path.join(L.IFC, f.replace("begum_paved", "begum_glass")))
print("ready: begum_glass.glb %d bytes" % os.path.getsize(DST + ".glb"))
