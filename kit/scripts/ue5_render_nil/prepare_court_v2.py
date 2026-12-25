# -*- coding: utf-8 -*-
"""Bergama: takes Begum's railing-ends export for the court picture.  25 Dec 2026.  v2: uses begum_changes_v2.  Run once: python -X utf8 prepare_court_v2.py
Reads   Project Files/output/hub_export_2026-12-25/begum_ends.glb + .rooms.json (sources stay as they are)
Writes  cached/bergama_ue5/ifc/begum_paved.glb + .rooms.json; the files before are kept as begum_paved_before_ends.*
Then the two agreed changes of the render model: post at the balcony door 0.90 m aside, indoor benches (bergama_ue5_begum_changes_v2), stools (bergama_ue5_begum_stools_v1)."""
import json, math, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bergama_ue5_library_shelves_v1 as L
SRC = os.path.join(L.B, "Project Files", "output", "hub_export_2026-12-25", "begum_ends")
DST = os.path.join(L.IFC, "begum_paved")
g, bb = L.read(SRC + ".glb")
N, O = (json.load(open(p + ".rooms.json", encoding="utf-8")) for p in (SRC, DST))
if N["offset"] != O["offset"]:
    raise SystemExit("FLAG offset %s, the older model has %s: nothing written" % (N["offset"], O["offset"]))
if any(re.match("DOOR__.*(Glass|Cam)", m["name"]) for m in g["meshes"]):
    print("FLAG glazed doors in the new model: handles are not drawn on them")
old = DST + "_before_ends"
if not os.path.isfile(old + ".glb"):
    for e in (".glb", ".rooms.json"):
        shutil.copy2(DST + e, old + e)
if os.path.isfile(DST + "_as_in_file.glb"):
    os.replace(DST + "_as_in_file.glb", old + "_as_in_file.glb")
O = json.load(open(old + ".rooms.json", encoding="utf-8"))
left, out = list(N["furniture"]), []
for q in O["furniture"]:                                     # same seat numbers as before; the lowered stools are found by their place, 0.3 m
    r = 0.3 if q["lib"] == "Bar Stool" else 0.02
    i = next((i for i, f in enumerate(left) if f["lib"] == q["lib"] and math.dist(f["at"], q["at"]) < r and abs(f["z"] - q["z"]) < 0.02), None)
    if i is not None:
        out.append(left.pop(i))
N["furniture"] = out + left
print("furniture: %d as before, %d other, %d gone" % (len(out), len(left), len(O["furniture"]) - len(out)))
shutil.copy2(SRC + ".glb", DST + ".glb")
json.dump(N, open(DST + ".rooms.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump({"size": os.path.getsize(DST + ".glb"), "rows": []}, open(DST + "_doors.json", "w"))
for s in ("bergama_ue5_begum_changes_v2.py", "bergama_ue5_begum_stools_v1.py"):
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(HERE, s)], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip(), r.stderr.strip()[-600:])
    if r.returncode:
        for e in (".glb", ".rooms.json"):
            shutil.copy2(old + e, DST + e)
        json.dump({"size": os.path.getsize(DST + ".glb"), "rows": []}, open(DST + "_doors.json", "w"))
        raise SystemExit("FLAG %s stopped: the older model is back in place" % s)
print("ready: begum_paved.glb %d bytes" % os.path.getsize(DST + ".glb"))
