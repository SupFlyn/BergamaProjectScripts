# -*- coding: utf-8 -*-
"""Bergama: brings the hub model hub_final2 into the pictures.  v1, 25 Dec 2026.  Run once: python -P -X utf8 prepare_hub.py
Reads   Project Files/output/hub_export_2026-12-25/hub_final2.glb + .rooms.json (sources stay as they are)
Writes  cached/bergama_ue5/ifc/hub.glb + hub.rooms.json, moved +10, -3 m into the frame that the people, shelf and camera lists use
Keeps   the files used until now in cached/bergama_ue5/ifc_before_hub_final2/ (copy them back to undo)
Checks  furniture places against the old list, seats of the people, box of the model."""
import json, os, shutil, struct
import numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IFC, OLD = os.path.join(B, *(("Assets",) if os.path.isdir(os.path.join(B, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc"), os.path.join(B, *(("Assets",) if os.path.isdir(os.path.join(B, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc_before_hub_final2")
SRC = os.path.join(B, "output", "hub_export_2026-12-25", "hub_final2")
DX, DY = 10.0, -3.0
os.makedirs(OLD, exist_ok=True)
for n in ("hub.glb", "hub.rooms.json"):
    if not os.path.isfile(os.path.join(OLD, n)):
        shutil.copy2(os.path.join(IFC, n), os.path.join(OLD, n))

b = bytearray(open(SRC + ".glb", "rb").read())
n = struct.unpack("<I", b[12:16])[0]
g = json.loads(bytes(b[20:20 + n]))
start = 28 + n
if any(k in q for q in g["nodes"] for k in ("translation", "rotation", "scale", "matrix")):
    raise SystemExit("FLAG the model has moved nodes: the shift below would be wrong")
done = set()
for m in g["meshes"]:
    for q in m["primitives"]:
        i = q["attributes"]["POSITION"]
        if i in done:
            continue
        done.add(i)
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        if a["componentType"] != 5126 or v.get("byteStride", 12) != 12:
            raise SystemExit("FLAG unexpected vertex layout")
        p = np.frombuffer(b, dtype="<f4", count=a["count"] * 3, offset=start + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3)      # x, up, -y; writes into b
        p[:, 0] += DX
        p[:, 2] -= DY
        a["min"], a["max"] = [float(t) for t in p.min(0)], [float(t) for t in p.max(0)]
        del p
j = json.dumps(g, separators=(",", ":")).encode("utf-8")
j += b" " * (-len(j) % 4)
body = bytes(b[start - 8:])
out = struct.pack("<III", 0x46546C67, 2, 20 + len(j) + len(body)) + struct.pack("<II", len(j), 0x4E4F534A) + j + body

R = json.load(open(SRC + ".rooms.json", encoding="utf-8"))
O = json.load(open(os.path.join(OLD, "hub.rooms.json"), encoding="utf-8"))
mv = lambda p: [round(p[0] + DX, 3), round(p[1] + DY, 3)] + list(p[2:])
for f in R["furniture"]:
    f["at"] = mv(f["at"])
for r in R["rooms"]:
    r["poly"] = [mv(p) for p in r["poly"]]
R["pave"] = [[mv(p) for p in q] for q in R["pave"]]
R["lo"], R["hi"] = mv(R["lo"]), mv(R["hi"])
R["offset"] = [R["offset"][0] - DX, R["offset"][1] - DY] + R["offset"][2:]
R["source"] = os.path.basename(R["source"].replace("\\", "/"))
if [round(t, 3) for t in R["offset"]] != [round(t, 3) for t in O["offset"]]:
    raise SystemExit("FLAG offset %s is not that of the lists %s" % (R["offset"], O["offset"]))

open(os.path.join(IFC, "hub.glb.new"), "wb").write(out)
os.replace(os.path.join(IFC, "hub.glb.new"), os.path.join(IFC, "hub.glb"))
json.dump(R, open(os.path.join(IFC, "hub.rooms.json"), "w", encoding="utf-8"), ensure_ascii=False)

far = 0
for f in R["furniture"]:
    d = min([np.hypot(f["at"][0] - o["at"][0], f["at"][1] - o["at"][1]) for o in O["furniture"] if o["lib"] == f["lib"] and abs(o["z"] - f["z"]) < 0.05] or [99.0])
    if d > 0.05:
        far += 1
        print("moved or new:", f["lib"], f["at"], round(float(d), 2))
print("furniture %d, before %d, moved %d; box %s to %s; offset %s" % (len(R["furniture"]), len(O["furniture"]), far, R["lo"], R["hi"], R["offset"]))
for v, L in json.load(open(os.path.join(IFC, "hub_people.json"), encoding="utf-8"))["views"].items():
    bad = [q["id"] for q in L if q["on"] != "floor" and min(np.hypot(f["at"][0] - q["x"], f["at"][1] - q["y"]) for f in R["furniture"] if abs(f["z"] - q["z"]) < 0.6) > 0.6]
    print(v, len(L), "people,", "FLAG no seat near " + ", ".join(bad) if bad else "all seats found")
